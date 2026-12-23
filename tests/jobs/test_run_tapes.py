"""Tests for the tape runner (src/redworlds/jobs/run_tapes.py).

Unit tests build their own records against the pymrio test world, so they check the
record-to-engine translation rather than the committed numbers. The integration tests run
the three real REDUCE tapes against the cached baseline.

The load-bearing Y-side test here is ``test_annual_delta_is_linear_in_the_fraction``. The
precomputed-table design (contract §4.4) rests on solving each linear tape once at full
deployment and letting the game multiply by the realised outcome fraction. BUILD and grid
A-matrix shocks are non-linear and therefore carry four sampled deployment points.
"""

import math
from pathlib import Path
from typing import Any

import pymrio
import pytest

from redworlds.config import load_config
from redworlds.engine.regions import load_region_concordance
from redworlds.engine.scoring import WINDOW_END, WINDOW_START
from redworlds.jobs.build_baseline import build_baseline
from redworlds.jobs.opening_world import load_walked_world, record_in_world
from redworlds.jobs.run_tapes import (
    TapeResult,
    across_window,
    run_build_tape,
    run_grid_tape,
    run_lifetime_tape,
    run_ready_reduce_tapes,
    run_reduce_tape,
    run_swap_tape,
)
from redworlds.jobs.tape_records import load_scenario_lifetimes, load_scenario_weights, load_tape_records
from redworlds.jobs.walk_baseline import load_walk_base

BETA_DAY_REDUCE_TAPES = ("eca_buy_less", "eca_extended_product_lifetimes", "eca_remote_work_commuters")

CONCORDANCE_PATH = Path(__file__).parents[1] / "fixtures" / "test_world_regions.csv"

# pymrio's test world carries an `emissions` extension with two-level row labels, where
# EXIOBASE carries `impacts` with a single characterised GHG row.
TEST_EXTENSION = "emissions"
TEST_STRESSOR = ("emission_type1", "air")


@pytest.fixture
def game_world(test_mrio: pymrio.IOSystem) -> pymrio.IOSystem:
    """The test world aggregated to game regions, so a record's region_id resolves for real.

    Records name their region by id and the real concordance turns that into a label, so a
    world labelled reg1..reg6 would test the translation with the translation removed.
    """
    return build_baseline(test_mrio, capital_use=None, concordance=load_region_concordance(CONCORDANCE_PATH))


@pytest.fixture
def test_baskets(game_world: pymrio.IOSystem) -> dict[str, dict[str, float]]:
    """A two-product basket drawn from the test world's own sectors, flat weights."""
    sectors = list(game_world.get_sectors())
    return {
        "test_basket": {sectors[0]: 1.0, sectors[1]: 1.0},
        "test_replacement": {sectors[2]: 1.0},
    }


def _record(**overrides: Any) -> dict[str, Any]:
    """A complete REDUCE record pointed at the test world."""
    return {
        "key": "test_tape",
        "wing": "reduce",
        "status": "ready",
        "region_id": 1,
        "scenario_category": "test_basket",
        "max_reducible_fraction": 0.2,
        **overrides,
    }


def test_solves_a_reduce_tape_at_its_ceiling(game_world, test_baskets) -> None:
    """The fraction applied is the record's ceiling, and the tape abates."""
    result = run_reduce_tape(game_world, _record(), test_baskets, extension=TEST_EXTENSION, stressor=TEST_STRESSOR)

    assert result.key == "test_tape"
    assert result.region == "USA and Canada"
    assert result.products == 2
    full = run_reduce_tape(
        game_world,
        _record(max_reducible_fraction=1.0),
        test_baskets,
        extension=TEST_EXTENSION,
        stressor=TEST_STRESSOR,
    )
    assert result.annual_delta == pytest.approx(0.2 * full.annual_delta), "solved at the record's own fraction"
    assert result.annual_delta < 0, "cutting demand must not raise emissions"
    assert result.gdp_impact < 0, "REDUCE books a contraction under rule RE2"


def test_annual_delta_is_linear_in_the_fraction(game_world, test_baskets) -> None:
    """One solve at full deployment must be enough — the contract §4.4 assumption.

    The game multiplies a tape's full-deployment delta by the realised outcome fraction.
    That is only sound if the delta is exactly proportional to the fraction, so halving the
    fraction must halve the delta to floating-point precision, not merely approximately.
    """
    full = run_reduce_tape(
        game_world, _record(max_reducible_fraction=0.4), test_baskets, extension=TEST_EXTENSION, stressor=TEST_STRESSOR
    )
    half = run_reduce_tape(
        game_world, _record(max_reducible_fraction=0.2), test_baskets, extension=TEST_EXTENSION, stressor=TEST_STRESSOR
    )

    assert half.annual_delta == pytest.approx(full.annual_delta / 2, rel=1e-9)
    assert half.gdp_impact == pytest.approx(full.gdp_impact / 2, rel=1e-9)
    assert half.cumulative_full_flat == pytest.approx(full.cumulative_full_flat / 2, rel=1e-9)


def test_linearity_holds_with_the_direct_emissions_correction(game_world, test_baskets) -> None:
    """The F_Y correction scales a column, so it must not break linearity either."""
    kwargs = {"direct_emissions_extension": "emissions"}
    full = run_reduce_tape(
        game_world,
        _record(max_reducible_fraction=0.4, **kwargs),
        test_baskets,
        extension=TEST_EXTENSION,
        stressor=TEST_STRESSOR,
    )
    half = run_reduce_tape(
        game_world,
        _record(max_reducible_fraction=0.2, **kwargs),
        test_baskets,
        extension=TEST_EXTENSION,
        stressor=TEST_STRESSOR,
    )

    assert half.annual_delta == pytest.approx(full.annual_delta / 2, rel=1e-9)
    # And the correction must actually change the answer, or the test above proves nothing.
    plain = run_reduce_tape(
        game_world, _record(max_reducible_fraction=0.4), test_baskets, extension=TEST_EXTENSION, stressor=TEST_STRESSOR
    )
    assert full.annual_delta != pytest.approx(plain.annual_delta)


def test_final_demand_categories_are_honoured(game_world, test_baskets) -> None:
    """A tape can narrow the columns it cuts; remote work cuts households only."""
    households = ["Final consumption expenditure by households"]
    narrow = run_reduce_tape(
        game_world,
        _record(final_demand_categories=households),
        test_baskets,
        extension=TEST_EXTENSION,
        stressor=TEST_STRESSOR,
    )
    wide = run_reduce_tape(game_world, _record(), test_baskets, extension=TEST_EXTENSION, stressor=TEST_STRESSOR)

    assert abs(narrow.gdp_impact) < abs(wide.gdp_impact), "cutting fewer columns must remove less spend"


def test_build_record_is_refused(game_world, test_baskets) -> None:
    """A BUILD tape needs machinery this function does not have; failing loudly is right."""
    with pytest.raises(ValueError, match="is a build tape"):
        run_reduce_tape(
            game_world, _record(wing="build"), test_baskets, extension=TEST_EXTENSION, stressor=TEST_STRESSOR
        )


def test_pending_tapes_are_skipped(game_world, test_baskets) -> None:
    """Sprint 2 solves the ready records and leaves the other six alone."""
    records = {
        "ready_one": _record(key="ready_one"),
        "not_yet": _record(key="not_yet", status="pending"),
        "a_build": _record(key="a_build", wing="build", status="pending"),
    }

    results = run_ready_reduce_tapes(
        game_world, records, test_baskets, extension=TEST_EXTENSION, stressor=TEST_STRESSOR
    )

    assert set(results) == {"ready_one"}


def _solved(annual_delta: float, **more: Any) -> TapeResult:
    return TapeResult("tape", "reg", annual_delta, annual_delta / 2.0, gdp_impact=0.0, **more)


def test_one_solve_is_scored_as_if_its_world_lasted_the_window() -> None:
    result = across_window({2050: _solved(-2.0)})

    assert set(result.change) == {1.0}
    assert result.cumulative_full_flat == pytest.approx(-2.0 * 51)
    assert result.cumulative_curve == pytest.approx(-2.0 * 46.5)
    assert result.cumulative_curve_co2_t == pytest.approx(-1.0 * 46.5)


def test_an_effect_that_shrinks_after_the_opening_scores_less() -> None:
    """Half the effect by 2100, on a straight line: the last year counts half and the flat sum three quarters."""
    result = across_window({2050: _solved(-2.0), 2100: _solved(-1.0)})

    assert result.annual_delta == -2.0, "the annual figure stays the opening year's"
    assert result.change[-1] == pytest.approx(0.5)
    assert result.cumulative_full_flat == pytest.approx(-2.0 * 51 * 0.75)
    assert result.jcurve[-1] == {"year": 2100, "value": pytest.approx(-1.0)}


def test_construction_keeps_its_opening_figure_while_operation_changes() -> None:
    built = {"build_years": 10, "annual_delta_construction": 0.5, "annual_delta_construction_co2_t": 0.25}
    result = across_window({2050: _solved(-2.0, **built), 2100: _solved(0.0, **built)})

    assert [point["value"] for point in result.jcurve[:2]] == pytest.approx([0.5, 0.5])
    assert result.jcurve[-1]["value"] == pytest.approx(0.0)
    held = across_window({2050: _solved(-2.0, **built)})
    assert held.cumulative_curve == pytest.approx(0.5 * 10 - 2.0 * 39)


def test_the_window_opens_in_the_earliest_solved_year() -> None:
    result = across_window({2050: _solved(-1.0), 2040: _solved(-2.0)})

    assert (result.jcurve[0]["year"], result.jcurve[-1]["year"], len(result.jcurve)) == (2040, 2100, 13)
    assert len(result.change) == 61
    assert result.annual_delta == -2.0


def test_jcurve_runs_the_window_in_five_year_blocks(game_world, test_baskets) -> None:
    """The game charts these points, so the first and last years must be the window's."""
    result = run_reduce_tape(game_world, _record(), test_baskets, extension=TEST_EXTENSION, stressor=TEST_STRESSOR)

    assert result.jcurve[0]["year"] == WINDOW_START
    assert result.jcurve[-1]["year"] == WINDOW_END
    assert result.jcurve[0]["value"] == pytest.approx(0.1 * result.annual_delta)
    assert result.jcurve[-1]["value"] == pytest.approx(result.annual_delta)


def test_solves_a_swap_tape_with_a_closed_budget(game_world, test_baskets) -> None:
    record = {
        **_record(wing="swap"),
        "max_replaceable_fraction": 0.2,
        "replacement_category": "test_replacement",
        "service_energy_ratio": 1 / 3,
        "energy_extension": TEST_EXTENSION,
        "energy_stressor": TEST_STRESSOR,
    }
    result = run_swap_tape(
        game_world,
        record,
        test_baskets,
        extension=TEST_EXTENSION,
        stressor=TEST_STRESSOR,
    )
    assert result.gdp_impact == pytest.approx(0.0, abs=1e-9)
    assert result.cumulative_curve == pytest.approx(result.annual_delta * 46.5)


def test_a_swap_record_can_keep_the_flat_respend_and_rejects_an_unknown_rule(game_world, test_baskets) -> None:
    """Elasticity weights apply by default when supplied; a record can opt out by name."""
    record = {
        **_record(wing="swap"),
        "max_replaceable_fraction": 0.2,
        "replacement_category": "test_replacement",
        "service_energy_ratio": 1 / 3,
        "energy_extension": TEST_EXTENSION,
        "energy_stressor": TEST_STRESSOR,
    }
    sectors = list(game_world.get_sectors())
    weights = {region: {sectors[-1]: 5.0} for region in game_world.get_regions()}

    def solve(tape: dict[str, Any], respend_weights: dict[str, dict[str, float]] | None) -> float:
        result = run_swap_tape(
            game_world,
            tape,
            test_baskets,
            extension=TEST_EXTENSION,
            stressor=TEST_STRESSOR,
            respend_weights=respend_weights,
        )
        assert result.gdp_impact == pytest.approx(0.0, abs=1e-9)
        return result.annual_delta

    unweighted = solve(record, None)
    assert solve(record, weights) != pytest.approx(unweighted)
    assert solve({**record, "respend_weighting": "flat"}, weights) == pytest.approx(unweighted)
    with pytest.raises(ValueError, match="respend_weighting"):
        solve({**record, "respend_weighting": "by_guesswork"}, weights)


def test_build_samples_the_non_linear_operating_solve(game_world) -> None:
    sectors = list(game_world.get_sectors())
    record = {
        **_record(wing="build"),
        "build_years_reference": 10,
        "budget_musd_2026_purchaser": 100.0,
        "technology_sector": sectors[1],
        "cover_magnitude": {"twh_per_year": 0.001},
        "capex_split": {sectors[0]: 1.0},
        "fossil_sectors": [sectors[0]],
        "energy_extension": TEST_EXTENSION,
        "energy_stressor": TEST_STRESSOR,
    }
    result = run_build_tape(
        game_world,
        record,
        extension=TEST_EXTENSION,
        stressor=TEST_STRESSOR,
    )
    assert result.deltas_by_deployment is not None and result.fossil_share_displaced is not None
    assert set(result.deltas_by_deployment) == {"0.25", "0.5", "0.75", "1.0"}
    assert 0.0 < result.fossil_share_displaced < 1.0
    assert result.annual_delta_construction > 0.0
    assert result.jcurve[0]["value"] == pytest.approx(result.annual_delta_construction)


def test_grid_samples_the_coefficient_solve(game_world) -> None:
    sectors = list(game_world.get_sectors())
    record = {
        **_record(wing="swap", mechanism="grid_efficiency"),
        "baseline_loss_fraction": 0.062,
        "target_loss_fraction": 0.04,
        "demand_response_fraction": 0.02,
        "generation_sectors": [sectors[0]],
        "delivery_sectors": [sectors[1]],
    }
    result = run_grid_tape(game_world, record, extension=TEST_EXTENSION, stressor=TEST_STRESSOR)
    assert result.deltas_by_deployment is not None
    assert set(result.deltas_by_deployment) == {"0.25", "0.5", "0.75", "1.0"}
    assert result.gdp_impact == pytest.approx(0.0)
    assert result.annual_delta < 0.0


def test_lifetime_cover_is_solved_from_years_not_scaled_from_ceiling(game_world, test_baskets) -> None:
    sectors = list(game_world.get_sectors())
    record = {
        **_record(mechanism="product_lifetime_extension"),
        "regional_ceiling": 4.0,
        "cover_magnitude": {"extra_years_of_life": 1.0},
    }
    lives = {"test_basket": {sectors[0]: 4.0, sectors[1]: 12.0}}

    ceiling, cover = run_lifetime_tape(
        game_world,
        record,
        test_baskets,
        lives,
        extension=TEST_EXTENSION,
        stressor=TEST_STRESSOR,
    )

    assert ceiling.annual_delta < cover.annual_delta < 0.0
    assert abs(cover.annual_delta) > abs(ceiling.annual_delta) / 4


def _walked(*tapes: str) -> tuple[pymrio.IOSystem, dict[str, dict[str, Any]]]:
    """The walked 2050 world and the named records restated for it; skips if the walk has not been run."""
    worlds_path = Path(load_config()["data"]["worlds_path"])
    try:
        base = load_walk_base(worlds_path)
        world = load_walked_world(WINDOW_START, worlds_path, base).world
    except FileNotFoundError as missing:
        pytest.skip(str(missing))
    baskets, records = load_scenario_weights(), load_tape_records()
    restated = {}
    for key in tapes:
        fuels = records[key].get("energy_source_products") or list(baskets[records[key]["scenario_category"]])
        restated[key] = record_in_world(records[key], world, base, "Europe and Central Asia", fuels)
    return world, restated


@pytest.mark.integration
def test_smart_grid_abates_without_changing_final_demand() -> None:
    """The committed coefficient shock produces a finite, beneficial real-world result."""
    world, records = _walked("eca_smart_grid")

    result = run_grid_tape(world, records["eca_smart_grid"])

    assert result.region == "Europe and Central Asia"
    assert result.annual_delta < 0.0
    assert result.gdp_impact == pytest.approx(0.0, abs=1e-6)
    assert result.deltas_by_deployment is not None
    assert all(math.isfinite(delta) for delta in result.deltas_by_deployment.values())


@pytest.mark.integration
def test_product_lifetime_cover_is_solved_independently_on_the_cached_world() -> None:
    """N / (life + N) bends, so a cover delivers more than its plain share of the four-year ceiling."""
    world, records = _walked("eca_extended_product_lifetimes")
    record = records["eca_extended_product_lifetimes"]

    ceiling, cover = run_lifetime_tape(world, record, load_scenario_weights(), load_scenario_lifetimes())

    plain_share = record["cover_magnitude"]["extra_years_of_life"] / record["regional_ceiling"]
    assert abs(cover.cumulative_curve) > 1.2 * plain_share * abs(ceiling.cumulative_curve)


@pytest.mark.integration
def test_the_three_beta_day_tapes_all_solve() -> None:
    """T3's done condition: three real tapes, three plausible numbers."""
    world, records = _walked(*BETA_DAY_REDUCE_TAPES)
    results = run_ready_reduce_tapes(world, records, load_scenario_weights())

    assert set(results) == set(BETA_DAY_REDUCE_TAPES)
    for key, result in results.items():
        assert result.region == "Europe and Central Asia", key
        assert result.annual_delta < 0, f"{key} must abate"
        assert result.gdp_impact < 0, f"{key} must book a contraction"
        # A tape worth less than a tenth of a gigatonne at its ceiling, or more than the region's
        # entire footprint over the window, would mean the basket or the ceiling is wrong.
        gigatonnes = -result.cumulative_full_flat / 1e12
        assert 0.1 < gigatonnes < 500, f"{key} is {gigatonnes:.2f} Gt, which is not a game tape"


@pytest.mark.integration
def test_remote_work_is_far_more_carbon_intense_than_buying_less() -> None:
    """A basket of nothing but burnt fuel must behave like one.

    This is the clearest evidence the F_Y correction and the tight basket are both working:
    per euro removed, commuting fuel should be several times basket A, which is mostly
    manufactured goods whose emissions sit in supply chains abroad.
    """
    world, records = _walked(*BETA_DAY_REDUCE_TAPES)
    results = run_ready_reduce_tapes(world, records, load_scenario_weights())

    def intensity(key: str) -> float:
        result = results[key]
        return result.annual_delta / result.gdp_impact

    assert intensity("eca_remote_work_commuters") > 3 * intensity("eca_buy_less")


@pytest.mark.integration
def test_the_two_consumer_swaps_solve_with_closed_budgets() -> None:
    keys = ("eca_electric_vehicle_transition", "eca_ban_gas_supply")
    world, records = _walked(*keys)
    for key in keys:
        result = run_swap_tape(world, records[key], load_scenario_weights())
        assert math.isfinite(result.annual_delta), key
        assert result.gdp_impact == pytest.approx(0.0, abs=1e-6), key


@pytest.mark.integration
def test_nuclear_cover_meets_the_build_done_conditions() -> None:
    """Each MWh saves what a fossil plant would have emitted, and construction is a few percent.

    The range runs from an efficient gas plant's stack to a coal plant's with its supply chain. The contract's own
    range is for the score over the window, checked in ``test_the_brick_is_the_peg``.
    """
    world, records = _walked("eca_nuclear")
    result = run_build_tape(world, records["eca_nuclear"])
    construction_total = result.annual_delta_construction * result.build_years
    operating_abatement = -result.cumulative_curve + construction_total

    saved_t_per_mwh = -result.annual_delta / 1e3 / (records["eca_nuclear"]["cover_magnitude"]["twh_per_year"] * 1e6)
    assert 0.35 <= saved_t_per_mwh <= 1.15
    assert 0.002 <= construction_total / operating_abatement <= 0.05
    assert result.deltas_by_deployment is not None
    assert set(result.deltas_by_deployment) == {"0.25", "0.5", "0.75", "1.0"}
