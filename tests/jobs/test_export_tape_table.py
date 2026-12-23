"""Tests for the deterministic precomputed tape-table export."""

import json
from functools import cache
from pathlib import Path
from typing import Any

import pymrio
import pytest

from redworlds.config import load_config
from redworlds.engine.emission_rates import scale_emission_rates
from redworlds.engine.io_tables import recalculate_from_final_demand
from redworlds.engine.scoring import WINDOW_START
from redworlds.jobs.export_tape_table import (
    BRICK_TONNES,
    DEPLOYMENT_CURVES,
    SCHEMA_PATH,
    SCHEMA_VERSION,
    TapeInputs,
    _copies,
    _cover_reading,
    build_tape_table,
    load_table_inputs,
    magnitude_between,
    one_brick,
    solve_over_window,
    solve_tape,
    summary_lines,
    write_tape_table,
)
from redworlds.jobs.tape_records import DEFAULT_OPTIONS_PATH, lifetime_weights, load_tape_records


@cache
def _real_table(opening_year: int) -> dict[str, Any]:
    """The table on the saved worlds, solved once for all the tests here; skips if the walk has not been run."""
    try:
        return build_tape_table(**load_table_inputs(opening_year, Path(load_config()["data"]["worlds_path"])))
    except FileNotFoundError as missing:
        pytest.skip(str(missing))


TEST_EXTENSION = "emissions"
TEST_STRESSOR = ("emission_type1", "air")


def _common(key: str, wing: str, status: str = "ready") -> dict[str, Any]:
    return {
        "key": key,
        "label": key,
        "wing": wing,
        "status": status,
        "region_id": 1,
        "scenario_category": "source",
        "matrix_target": ["Y"],
        "regional_ceiling": 1.0,
        "regional_ceiling_unit": "test units",
        "regional_ceiling_basis": "test",
        "beta_day_assumption": "held for a test" if status == "held" else "test",
        "build_years_reference": 0,
        "deployment_curve": f"{wing}_default",
        "cover_magnitude": {"things": 1},
        "ceiling_cover_key": "things",
    }


def _inputs(baskets: dict[str, dict[str, float]], **more: Any) -> TapeInputs:
    """Tape inputs pointed at the test world's own emissions account."""
    return TapeInputs(
        baskets,
        region_names={1: "reg1"},
        extension=TEST_EXTENSION,
        stressor=TEST_STRESSOR,
        co2_stressor=TEST_STRESSOR,
        **more,
    )


def rebuilt_jcurve(table: dict[str, Any], tape: dict[str, Any]) -> tuple[list[float], float]:
    """Rebuild a tape's five-yearly J-curve and its cumulative from the table alone, by its scoring rule."""
    opening, end = table["opening_year"], table["window_end_year"]
    curve = table["deployment_curves"][tape["deployment_curve"]]
    building = tape["build_years_reference"] if tape["deployment_curve"] == "build_default" else 0
    profile = tape["effect_profile"]
    values = []
    for year in range(opening, end + 1):
        step = min((year - opening) // 5, len(profile) - 2)
        along = (year - profile[step]["year"]) / 5
        effect = profile[step]["co2e"] * (1 - along) + profile[step + 1]["co2e"] * along
        deployed = min(max(year - opening - building + 1, 0) / curve["ramp_years"], 1.0)
        value = tape["annual_delta_operating_co2e_t"] * deployed * effect
        value += tape["annual_delta_construction_co2e_t"] if year - opening < building else 0.0
        values.append(value)
    return values[::5], sum(values)


def test_build_table_solves_ready_y_side_tapes_and_keeps_held_record(test_mrio: pymrio.IOSystem) -> None:
    sectors = list(test_mrio.get_sectors())
    baskets = {"source": {sectors[0]: 1.0}, "replacement": {sectors[1]: 1.0}}
    reduce = {**_common("reduce", "reduce"), "max_reducible_fraction": 0.1}
    swap = {
        **_common("swap", "swap", "provisional"),
        "max_replaceable_fraction": 0.1,
        "replacement_category": "replacement",
        "service_energy_ratio": 1 / 3,
        "energy_extension": TEST_EXTENSION,
        "energy_stressor": TEST_STRESSOR,
    }
    build = {
        **_common("build", "build"),
        "build_years_reference": 5,
        "budget_musd_2026_purchaser": 100.0,
        "technology_sector": sectors[1],
        "cover_magnitude": {"things": 1, "twh_per_year": 0.001},
        "ceiling_cover_key": "things",
        "regional_ceiling": 10.0,
        "capex_split": {sectors[0]: 1.0},
        "fossil_sectors": [sectors[0]],
        "energy_extension": TEST_EXTENSION,
        "energy_stressor": TEST_STRESSOR,
    }
    held = _common("held", "swap", "held")

    table = build_tape_table(
        {2050: test_mrio},
        {"reduce": reduce, "swap": swap, "build": build, "held": held},
        _inputs(baskets),
        stamp="abc",
        provenance="test @ abc123",
    )

    assert table["baseline"]["stamp"] == "abc"
    assert table["schema_version"] == SCHEMA_VERSION
    assert table["brick_co2e_t"] == BRICK_TONNES[2050]
    assert table["tapes"]["held"]["status"] == "held"
    assert "annual_delta_operating_co2e_t" not in table["tapes"]["held"]
    assert table["tapes"]["reduce"]["annual_delta_operating_co2e_t"] < 0.0
    assert abs(table["tapes"]["swap"]["gdp_impact_full"]) < 1e-9
    assert table["tapes"]["swap"]["status"] == "provisional"
    assert table["tapes"]["swap"]["limitation"] == "test"
    assert set(table["tapes"]["build"]["deltas_by_deployment_co2e_t"]) == {"0.25", "0.5", "0.75", "1.0"}
    assert table["tapes"]["build"]["regional_ceiling_scale"] == 10.0


def test_build_table_dispatches_a_provisional_grid_record(test_mrio: pymrio.IOSystem) -> None:
    sectors = list(test_mrio.get_sectors())
    grid = {
        **_common("grid", "swap", "provisional"),
        "mechanism": "grid_efficiency",
        "matrix_target": ["A"],
        "baseline_loss_fraction": 0.062,
        "target_loss_fraction": 0.04,
        "demand_response_fraction": 0.02,
        "generation_sectors": [sectors[0]],
        "delivery_sectors": [sectors[1]],
        "build_years_reference": 5,
    }

    table = build_tape_table({2050: test_mrio}, {"grid": grid}, _inputs({}))

    payload = table["tapes"]["grid"]
    assert payload["status"] == "provisional"
    assert payload["annual_delta_operating_co2e_t"] < 0.0
    assert payload["build_years_reference"] == 0, "the years it was scored with, not the record's programme"
    assert set(payload["deltas_by_deployment_co2e_t"]) == {"0.25", "0.5", "0.75", "1.0"}
    assert payload["limitation"] == "test"


def test_build_table_exports_an_exact_non_linear_lifetime_cover(test_mrio: pymrio.IOSystem) -> None:
    sectors = list(test_mrio.get_sectors())
    record = {
        **_common("lifetimes", "reduce"),
        "mechanism": "product_lifetime_extension",
        "scenario_category": "durables",
        "max_reducible_fraction": 1.0,
        "regional_ceiling": 4.0,
        "regional_ceiling_unit": "extra years",
        "cover_magnitude": {"extra_years_of_life": 1.0},
        "cover_scaling": "non-linear",
    }
    baskets = {"durables": {sectors[0]: 0.5, sectors[1]: 0.25}}
    mean_lives = {"durables": {sectors[0]: 4.0, sectors[1]: 12.0}}

    table = build_tape_table({2050: test_mrio}, {"lifetimes": record}, _inputs(baskets, mean_lives=mean_lives))

    payload = table["tapes"]["lifetimes"]
    assert payload["cumulative_at_cover_co2e_t"] is not None
    assert payload["bricks_at_cover"] is not None
    assert payload["cumulative_at_cover_co2e_t"] != pytest.approx(payload["cumulative_curve_co2e_t"] / 4)
    assert "solved separately" in payload["cover_basis"]


def test_write_table_is_byte_identical(tmp_path: Path) -> None:
    table = {"z": 1, "a": {"b": 2}}
    first = tmp_path / "first.json"
    second = tmp_path / "second.json"
    write_tape_table(table, first)
    write_tape_table(table, second)
    assert first.read_bytes() == second.read_bytes()
    assert json.loads(first.read_text()) == table


def test_backfire_never_becomes_a_positive_copy_count() -> None:
    assert _copies(10e9, 5e8) == 0
    assert _copies(-10e9, 5e8) == 20


def _three_tapes(world: pymrio.IOSystem) -> tuple[dict[str, dict[str, Any]], TapeInputs]:
    """A REDUCE, a grid and a BUILD record on the test world, one for each deployment curve."""
    sectors = list(world.get_sectors())
    records = {
        "reduce": {**_common("reduce", "reduce"), "max_reducible_fraction": 0.1},
        "grid": {
            **_common("grid", "swap"),
            "mechanism": "grid_efficiency",
            "baseline_loss_fraction": 0.062,
            "target_loss_fraction": 0.04,
            "demand_response_fraction": 0.02,
            "generation_sectors": [sectors[0]],
            "delivery_sectors": [sectors[1]],
            "build_years_reference": 5,
        },
        "build": {
            **_common("build", "build"),
            "build_years_reference": 10,
            "budget_musd_2026_purchaser": 100.0,
            "technology_sector": sectors[1],
            "cover_magnitude": {"things": 1, "twh_per_year": 0.001},
            "capex_split": {sectors[0]: 1.0},
            "fossil_sectors": [sectors[0]],
            "energy_extension": TEST_EXTENSION,
            "energy_stressor": TEST_STRESSOR,
        },
    }
    return records, _inputs({"source": {sectors[0]: 1.0}})


def _cleaner(world: pymrio.IOSystem) -> pymrio.IOSystem:
    """The same world with every product emitting half as much."""
    cells = {(region, product): 0.5 for region in world.get_regions() for product in world.get_sectors()}
    scaled = scale_emission_rates(world, cells, extension=TEST_EXTENSION, stressor=TEST_STRESSOR)
    return recalculate_from_final_demand(scaled)


@pytest.mark.parametrize("opening_year", [2040, 2050])
def test_a_reader_can_rebuild_every_jcurve_from_the_table_alone(test_mrio: pymrio.IOSystem, opening_year: int) -> None:
    """The table must carry all a consumer needs: no engine, no knowledge of how a tape was solved."""
    records, inputs = _three_tapes(test_mrio)
    worlds = {opening_year: test_mrio, 2060: _cleaner(test_mrio), 2100: _cleaner(test_mrio)}

    table = build_tape_table(worlds, records, inputs, brick_t=1.0)

    assert (table["opening_year"], table["window_end_year"]) == (opening_year, 2100)
    for key, tape in table["tapes"].items():
        assert tape["effect_profile"][0] == {"year": opening_year, "co2e": 1.0, "co2": 1.0}, key
        jcurve, cumulative = rebuilt_jcurve(table, tape)
        assert jcurve == pytest.approx([point["value"] for point in tape["jcurve_co2e_t"]]), key
        assert cumulative == pytest.approx(tape["cumulative_curve_co2e_t"]), key


def test_every_records_deployment_curve_is_described_in_the_table() -> None:
    assert {record["deployment_curve"] for record in load_tape_records().values()} <= set(DEPLOYMENT_CURVES)


def test_a_later_world_changes_a_tapes_score_and_not_its_opening_figures(test_mrio: pymrio.IOSystem) -> None:
    records, inputs = _three_tapes(test_mrio)
    alone, _, _ = solve_over_window({2050: test_mrio}, records["reduce"], inputs)
    both, _, _ = solve_over_window({2050: test_mrio, 2100: _cleaner(test_mrio)}, records["reduce"], inputs)

    assert both.annual_delta == pytest.approx(alone.annual_delta)
    assert alone.cumulative_curve < both.cumulative_curve < 0.0


def test_only_the_opening_world_is_sampled_at_part_deployment(test_mrio: pymrio.IOSystem) -> None:
    records, inputs = _three_tapes(test_mrio)
    sampled, cover = solve_tape(test_mrio, records["build"], inputs, samples=(1.0,))
    result, _, displaced = solve_over_window({2050: test_mrio, 2100: test_mrio}, records["build"], inputs)

    assert cover is None
    assert set(sampled.deltas_by_deployment or {}) == {"1.0"}
    assert set(result.deltas_by_deployment or {}) == {"0.25", "0.5", "0.75", "1.0"}
    assert set(displaced) == {2050, 2100}


def test_a_power_station_has_no_more_copies_than_there_is_fossil_power_to_replace(test_mrio: pymrio.IOSystem) -> None:
    """The regional ceiling is about building; what the plants can replace may run out first."""
    records, inputs = _three_tapes(test_mrio)
    build = {**records["build"], "regional_ceiling": 1e12}
    table = build_tape_table({2050: test_mrio}, {"build": build}, inputs, brick_t=1e-9)

    tape = table["tapes"]["build"]
    covers = 1.0 / tape["fossil_power_share_displaced"]["2050"]
    assert covers < tape["regional_ceiling_scale"]
    assert tape["copies"] == max(0, int(-tape["cumulative_curve_co2e_t"] * covers / 1e-9))


def test_the_retired_scalar_and_the_real_world_factor_change_nothing(test_mrio: pymrio.IOSystem) -> None:
    """A reader that still multiplies by the scalar stays right; the factor is carried and applied to nothing."""
    records, inputs = _three_tapes(test_mrio)
    plain = build_tape_table({2050: test_mrio}, records, inputs, provenance="test")
    factored = build_tape_table(
        {2050: test_mrio}, records, inputs, provenance="test", real_world={"World": 1.05, "reg1": 1.2}
    )

    assert plain["intensity_scalar_2050"] == 1.0
    assert factored["real_world_factor"]["world"] == 1.05
    assert factored["real_world_factor"]["regions"] == {"reg1": 1.2}
    assert factored["real_world_factor"]["applied"] is False
    assert factored["tapes"] == plain["tapes"]


def test_one_brick_is_a_plain_share_of_the_cover() -> None:
    record = {"cover_magnitude": {"cars": 10.0}, "ceiling_cover_key": "cars", "regional_ceiling": 30.0}

    assert one_brick(record, 0.5) == {"magnitude": 20.0, "unit": "cars", "within_regional_ceiling": True}
    assert one_brick(record, 0.25)["within_regional_ceiling"] is False
    assert one_brick(record, -0.5) == {"magnitude": None, "unit": "cars", "within_regional_ceiling": False}


def test_one_brick_of_extra_life_is_read_off_the_bend() -> None:
    """Three products of different lives do not share one curve, and the magnitude read off it is still close."""
    lives = {"phones": 4.0, "watches": 7.0, "chairs": 12.0}
    spend = {"phones": 5.0, "watches": 1.0, "chairs": 3.0}

    def bricks(years: float) -> float:
        return sum(spend[product] * share for product, share in lifetime_weights(lives, years).items())

    magnitude = magnitude_between(1.0, bricks(1.0), 4.0, bricks(4.0))

    assert magnitude is not None
    assert bricks(magnitude) == pytest.approx(1.0, rel=0.01)
    assert magnitude_between(1.0, 0.1, 4.0, 0.3) is None, "a curve that levels off below one brick never reaches it"


def test_the_summary_names_a_tape_that_cannot_reach_a_brick(test_mrio: pymrio.IOSystem) -> None:
    records, inputs = _three_tapes(test_mrio)
    lines = summary_lines(build_tape_table({2050: test_mrio}, {"reduce": records["reduce"]}, inputs))

    assert len(lines) == 2
    assert "more than the region's ceiling" in lines[1]


def test_committed_schema_is_valid_json() -> None:
    schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
    assert schema["$schema"].endswith("2020-12/schema")
    assert schema["properties"]["schema_version"]["const"] == SCHEMA_VERSION
    assert "brick_co2e_t" in schema["required"]
    assert "cover_calibration" in schema["$defs"]["solved"]["allOf"][1]["required"]


def test_the_schema_names_every_field_the_table_writes(test_mrio: pymrio.IOSystem) -> None:
    records, inputs = _three_tapes(test_mrio)
    table = build_tape_table({2050: test_mrio}, records, inputs)
    schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
    common = schema["$defs"]["common"]["properties"]
    solved = schema["$defs"]["solved"]["allOf"][1]

    assert set(schema["required"]) <= set(table)
    assert set(table) - {"$schema"} == set(schema["properties"])
    for tape in table["tapes"].values():
        assert set(solved["required"]) <= set(tape)
        assert set(tape) <= set(common) | set(solved["properties"])


def test_cover_reading_states_which_deployment_it_was_solved_at() -> None:
    """Covers are calibrated against the cover figure, so it must be unambiguous.

    Two quantities have both been called "the brick reading": a BUILD tape is solved at its
    cover and a Y-side tape at its ceiling, and reporting both under ``cumulative_curve`` is
    how a calibration pass ends up comparing one against the other without noticing.
    """
    records = load_tape_records(DEFAULT_OPTIONS_PATH)

    build = _cover_reading(records["eca_nuclear"], -1.0e9, 5e8)
    assert build["cumulative_at_cover_co2e_t"] == -1.0e9, "a BUILD tape is already at its cover"
    assert build["bricks_at_cover"] == pytest.approx(2.0)
    assert build["regional_ceiling_scale"] == pytest.approx(65.0)
    assert "solved at cover" in build["cover_basis"]

    buy_less = records["eca_buy_less"]
    y_side = _cover_reading(buy_less, -1.0e9, 5e8)
    # Derived from the record, not pinned: covers move when they are recalibrated to the peg.
    scale = buy_less["regional_ceiling"] / buy_less["cover_magnitude"][buy_less["ceiling_cover_key"]]
    assert y_side["cumulative_at_cover_co2e_t"] == pytest.approx(-1.0e9 / scale), "scaled down to the cover"
    assert "solved at ceiling" in y_side["cover_basis"]


def test_a_cover_solved_apart_is_reported_and_not_scaled() -> None:
    """Extending a product's life removes N / (life + N) of demand, which is not linear in N."""
    record = load_tape_records(DEFAULT_OPTIONS_PATH)["eca_extended_product_lifetimes"]

    reading = _cover_reading(record, -9.0e9, 5e8, cover_cumulative_t=-1.0e9)

    assert reading["cumulative_at_cover_co2e_t"] == -1.0e9
    assert reading["bricks_at_cover"] == pytest.approx(2.0)
    assert reading["regional_ceiling_scale"] is None
    assert "solved separately" in reading["cover_basis"]


@pytest.mark.integration
@pytest.mark.parametrize("opening_year", sorted(BRICK_TONNES))
def test_the_brick_is_the_peg(opening_year: int) -> None:
    """A brick is what ten reactors deliver, so each opening year's constant must match nuclear's solve.

    The unit is declared rather than derived so it cannot move underfoot when the walk is
    re-run — a brick that silently re-based itself would re-scale every other tape's copies
    with nothing failing. This is the trade for that: if nuclear's number genuinely changes,
    this breaks and ``BRICK_TONNES`` is updated deliberately.
    """
    nuclear = _real_table(opening_year)["tapes"]["eca_nuclear"]

    assert nuclear["bricks_at_cover"] == pytest.approx(1.0, abs=0.02)
    assert nuclear["one_brick"]["magnitude"] == pytest.approx(10.0, abs=0.2)
    if opening_year == WINDOW_START:  # red_carbon_contract.md §2 gives its range for 2050 to 2100
        assert 0.5e9 <= -nuclear["cumulative_at_cover_co2e_t"] <= 1.8e9


@pytest.mark.integration
def test_every_brick_calibrated_cover_lands_on_the_peg() -> None:
    """Covers are sized once, for the default opening, and each should measure one brick.

    A physical-ceiling cover is skipped: it reports what is available, even when that is under a brick.
    """
    tapes = _real_table(2050)["tapes"]
    ceilings = {key for key, tape in tapes.items() if tape["cover_calibration"] == "physical_ceiling"}

    assert ceilings == {"eca_smart_grid"}
    for key, tape in tapes.items():
        if key in ceilings:
            assert "not calibrated to one brick" in tape["cover_basis"]
            assert not tape["one_brick"]["within_regional_ceiling"], f"{key} could reach a brick after all"
        else:
            assert tape["bricks_at_cover"] == pytest.approx(1.0, abs=0.05), key


@pytest.mark.integration
@pytest.mark.parametrize("opening_year", sorted(BRICK_TONNES))
def test_the_real_table_rebuilds_and_leaves_no_tape_on_a_scalar(opening_year: int) -> None:
    table = _real_table(opening_year)

    assert table["intensity_scalar_2050"] == 1.0
    assert 0.9 < table["real_world_factor"]["world"] < 1.1
    for key, tape in table["tapes"].items():
        jcurve, cumulative = rebuilt_jcurve(table, tape)
        assert jcurve == pytest.approx([point["value"] for point in tape["jcurve_co2e_t"]]), key
        assert cumulative == pytest.approx(tape["cumulative_curve_co2e_t"]), key
        assert max(tape.get("fossil_power_share_displaced", {"none": 0.0}).values()) < 1.0, key
