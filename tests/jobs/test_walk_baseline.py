"""Tests for the walk skeleton (src/redworlds/jobs/walk_baseline.py).

The electricity steps need EXIOBASE's electricity products and energy account, so on
pymrio's test world only the two final-demand steps are walked, the use step only with
factors given (held), and the intensity step on a copy of the test
world whose emissions account is relabelled as EXIOBASE's. The rest of the file covers the
pieces around them: step names, held rows, the runs, the CO2 curve, the version stamp and
the snapshot on disk.
"""

import json
from dataclasses import replace
from pathlib import Path

import pandas as pd
import pymrio
import pytest

from redworlds.engine.io_tables import CO2_STRESSOR, GHG_EXTENSION
from redworlds.jobs import materials
from redworlds.jobs.aviation_shipping import AVIATION_SHIPPING
from redworlds.jobs.buildings import BUILDINGS_STEP, HEATING_ELECTRICITY
from redworlds.jobs.electricity_demand import total_demand
from redworlds.jobs.electricity_forward import FORWARD_LEDGER, forward_rule, load_forward_ledger
from redworlds.jobs.materials import MATERIALS, MaterialsInputs
from redworlds.jobs.prepare_usable_solar_wind import usable_file
from redworlds.jobs.road_transport import ROAD_ELECTRICITY, ROAD_TRANSPORT
from redworlds.jobs.sector_groups import CRUDE_INTENSITY, INTENSITY_RATES, SECTOR_CONCORDANCE
from redworlds.jobs.walk_baseline import (
    ECONOMY_SIZE,
    ELECTRICITY_MIX,
    ELECTRICITY_USE,
    HELD_COLUMNS,
    HELD_STEPS,
    INPUT_FILES,
    RUNS,
    SECTOR_YEARS,
    SNAPSHOT_YEARS,
    SPENDING_MIX,
    STEPS,
    WalkInputs,
    curve_rows,
    electricity_need,
    electricity_rows,
    grid_inputs,
    held_rows,
    held_year,
    input_files,
    input_year,
    load_held_steps,
    load_walk_inputs,
    run_held_rows,
    run_inputs,
    save_snapshot,
    sector_rows,
    snapshot_name,
    walk_stamp,
    walk_to,
)

ECONOMY = pd.DataFrame(
    {
        "region": ["reg1"] * 6,
        "year": [2011, 2025, 2030, 2011, 2025, 2030],
        "variable": ["GDP", "GDP", "GDP", "Population", "Population", "Population"],
        "value": [100.0, 150.0, 180.0, 10.0, 12.0, 12.5],
    }
)

NO_HELD = pd.DataFrame(columns=HELD_COLUMNS)


def _held_row(step: str, from_year: int, held_at: int) -> dict:
    return {
        "step": step,
        "region": "World",
        "year": from_year,
        "variable": "held_at_year",
        "value": held_at,
        "unit": "year",
        "status": "held",
        "kind": "background",
        "tier": "committed",
        "source": "test",
        "licence": "CC BY-SA 4.0",
    }


HELD = pd.DataFrame([_held_row(ELECTRICITY_MIX, 2026, 2025), _held_row(ELECTRICITY_USE, 2026, 2025)])


def _inputs(
    elasticities: dict[str, dict[str, float]] | None = None,
    generation: pd.DataFrame | None = None,
    technology_class: dict[str, str] | None = None,
    held: pd.DataFrame = HELD,
    intensity_rates: pd.DataFrame | None = None,
    product_groups: dict[str, str] | None = None,
) -> WalkInputs:
    empty = pd.DataFrame()
    return WalkInputs(
        economy=ECONOMY,
        elasticities=elasticities or {},
        generation=generation if generation is not None else empty,
        capacity=empty,
        technology_costs=empty,
        technology_class=technology_class or {},
        held=held,
        intensity_rates=intensity_rates if intensity_rates is not None else empty,
        product_groups=product_groups or {},
    )


def _electricity_inputs(held: pd.DataFrame) -> WalkInputs:
    """Inputs where reg1's "electricity" has a record to 2025 and a forward row for 2030."""
    generation = pd.DataFrame(
        {"region": ["reg1"] * 3, "year": [2011, 2025, 2030], "variable": ["electricity"] * 3, "value": [1.0] * 3}
    )
    return _inputs(generation=generation, technology_class={"electricity": "clean"}, held=held)


def _with_impacts(mrio: pymrio.IOSystem) -> pymrio.IOSystem:
    """A copy of the test world whose emissions account is named and labelled as EXIOBASE's CO2 row."""
    world = mrio.copy()
    account = world.emissions.copy("impacts")
    labels = pd.Index([CO2_STRESSOR, "other"])
    for name in list(account.get_DataFrame()):
        table = getattr(account, name)
        if len(table.index) == len(labels):
            table = table.copy()
            table.index = labels
            setattr(account, name, table)
    world.impacts = account
    return world


def _co2_flows(mrio: pymrio.IOSystem) -> pd.DataFrame:
    """The ``F`` table of the relabelled account; pymrio does not type a dynamic extension."""
    return getattr(mrio, GHG_EXTENSION).F


def test_walk_with_economy_size_scales_the_regions_final_demand(test_mrio: pymrio.IOSystem) -> None:
    """One step, one region: its final demand grows by the GDP ratio and the world is solved."""
    assert test_mrio.Y is not None and test_mrio.x is not None
    world = walk_to(test_mrio, 2025, _inputs(), steps=(ECONOMY_SIZE,))

    assert world.Y is not None and world.x is not None
    assert float(world.Y["reg1"].to_numpy().sum()) == pytest.approx(1.5 * float(test_mrio.Y["reg1"].to_numpy().sum()))
    assert float(world.Y["reg2"].to_numpy().sum()) == pytest.approx(float(test_mrio.Y["reg2"].to_numpy().sum()))
    assert float(world.x["indout"].sum()) > float(test_mrio.x["indout"].sum())


def test_spending_step_moves_the_basket_and_keeps_its_total(test_mrio: pymrio.IOSystem) -> None:
    """With the spending step added, the household total is as after growth; the shape is not."""
    households = ("reg1", "Final consumption expenditure by households")
    grown = walk_to(test_mrio, 2025, _inputs(), steps=(ECONOMY_SIZE,))
    shifted = walk_to(test_mrio, 2025, _inputs({"reg1": {"food": 0.2}}), steps=(SPENDING_MIX, ECONOMY_SIZE))

    assert grown.Y is not None and shifted.Y is not None
    assert float(shifted.Y[households].sum()) == pytest.approx(float(grown.Y[households].sum()))
    food = (slice(None), "food")
    assert float(shifted.Y.loc[food, households].sum()) < float(grown.Y.loc[food, households].sum())


def test_walk_with_no_steps_returns_the_base(test_mrio: pymrio.IOSystem) -> None:
    """Naming no steps changes nothing, and an unknown step is an error."""
    assert walk_to(test_mrio, 2025, _inputs(), steps=()) is test_mrio
    with pytest.raises(ValueError, match="unknown steps"):
        walk_to(test_mrio, 2025, _inputs(), steps=("teleportation",))


def test_walk_builds_a_year_after_2025_from_the_forward_economy_rows(test_mrio: pymrio.IOSystem) -> None:
    """2030 is built from the base table with the 2030 GDP row: 1.8 times 2011's final demand."""
    assert test_mrio.Y is not None
    world = walk_to(test_mrio, 2030, _inputs(), steps=(ECONOMY_SIZE,))

    assert world.Y is not None
    assert float(world.Y["reg1"].to_numpy().sum()) == pytest.approx(1.8 * float(test_mrio.Y["reg1"].to_numpy().sum()))


def test_held_use_step_applies_the_factors_it_is_given(test_mrio: pymrio.IOSystem) -> None:
    """After 2025 the use step applies the held year's factors to the year being built."""
    assert test_mrio.A is not None
    generation = pd.DataFrame({"region": ["reg1"], "year": [2025], "variable": ["electricity"], "value": [1.0]})
    inputs = _inputs(generation=generation, technology_class={"electricity": "clean"})
    world = walk_to(test_mrio, 2030, inputs, steps=(ECONOMY_SIZE, ELECTRICITY_USE), use_factors={"reg1": 0.5})

    assert world.A is not None
    row = ("reg1", "electricity")
    assert world.A.loc[row].to_numpy() == pytest.approx(0.5 * test_mrio.A.loc[row].to_numpy())
    other = ("reg2", "electricity")
    assert world.A.loc[other].to_numpy() == pytest.approx(test_mrio.A.loc[other].to_numpy())


def test_held_year_applies_from_the_rows_year_and_the_latest_row_wins() -> None:
    """Before the row's first year a step is not held; after, it reads the held year."""
    held = pd.DataFrame([_held_row(ELECTRICITY_MIX, 2026, 2025), _held_row(ELECTRICITY_MIX, 2060, 2050)])

    assert held_year(held, ELECTRICITY_MIX, 2025) is None
    assert held_year(held, ELECTRICITY_MIX, 2026) == 2025
    assert held_year(held, ELECTRICITY_MIX, 2055) == 2025
    assert held_year(held, ELECTRICITY_MIX, 2100) == 2050
    assert held_year(held, ECONOMY_SIZE, 2100) is None


def test_input_year_reads_the_year_itself_a_held_year_or_fails_clearly() -> None:
    """A step reads its own year where it has one, its held year where held, and otherwise stops."""
    assert input_year(ECONOMY_SIZE, 2030, {2011, 2030}, HELD) == 2030
    assert input_year(ELECTRICITY_MIX, 2030, {2011, 2025}, HELD) == 2025
    assert input_year(ELECTRICITY_MIX, 2019, {2011, 2019, 2025}, HELD) == 2019
    with pytest.raises(ValueError, match=r"'economy_size' has no input for 2040"):
        input_year(ECONOMY_SIZE, 2040, {2011, 2030}, HELD)


def test_walk_names_the_step_and_year_it_has_no_input_for(test_mrio: pymrio.IOSystem) -> None:
    """Asking for a year the economy table does not reach, with no held row, is a clear error."""
    with pytest.raises(ValueError, match=r"'economy_size' has no input for 2040"):
        walk_to(test_mrio, 2040, _inputs(), steps=(ECONOMY_SIZE,))


def test_committed_held_table_loads_with_its_columns_and_holds_nothing() -> None:
    """The committed table keeps its header; with no rows, no step is held in any year."""
    held = load_held_steps(HELD_STEPS)

    assert list(held.columns) == HELD_COLUMNS
    assert held.empty
    for step in STEPS:
        assert held_year(held, step, 2100) is None


def test_held_table_with_the_wrong_columns_is_refused(tmp_path: Path) -> None:
    """A held table must keep the fixed columns."""
    path = tmp_path / "held_steps.csv"
    path.write_text("step,year,value\n")
    with pytest.raises(ValueError, match="must have the columns"):
        load_held_steps(path)


def test_use_step_after_the_record_needs_a_generation_row_for_the_year(test_mrio: pymrio.IOSystem) -> None:
    """Unless the step is held, a year the generation table does not reach is an error."""
    inputs = _electricity_inputs(NO_HELD)
    with pytest.raises(ValueError, match="'electricity_use' has no input for 2035"):
        walk_to(test_mrio, 2035, inputs, steps=(ELECTRICITY_USE,))


def test_electricity_after_the_record_asks_for_its_inputs() -> None:
    """A walk loaded without the grid inputs says so."""
    with pytest.raises(ValueError, match="hold no grid"):
        grid_inputs(_electricity_inputs(NO_HELD))


def test_a_held_row_wins_over_a_forward_input() -> None:
    """With forward rows in the table, a held step still reads its held year."""
    held = held_rows([ELECTRICITY_MIX])

    assert input_year(ELECTRICITY_MIX, 2030, {2011, 2025, 2030}, held) == 2025
    assert input_year(ELECTRICITY_MIX, 2030, {2011, 2025, 2030}, NO_HELD) == 2030


def test_intensity_step_moves_co2_rates_and_leaves_output_alone(test_mrio: pymrio.IOSystem) -> None:
    """Last in the walk: one group's CO2 per unit of output falls at its rate; output is as without it."""
    world = _with_impacts(test_mrio)
    rates = pd.DataFrame(
        {"region": ["reg1", "reg1"], "variable": ["Industry", "Industry"], "year": [2011, 2025], "value": [-0.1, 0.0]}
    )
    inputs = _inputs(intensity_rates=rates, product_groups={"mining": "Industry", "food": "Agriculture"})
    without = walk_to(world, 2030, inputs, steps=(ECONOMY_SIZE,))
    with_step = walk_to(world, 2030, inputs, steps=(CRUDE_INTENSITY, ECONOMY_SIZE))

    assert with_step.x is not None and without.x is not None
    assert with_step.x.to_numpy() == pytest.approx(without.x.to_numpy())
    flows_with, flows_without = _co2_flows(with_step), _co2_flows(without)
    co2_with, co2_without = flows_with.loc[CO2_STRESSOR], flows_without.loc[CO2_STRESSOR]
    assert co2_with[("reg1", "mining")] == pytest.approx(0.9**14 * co2_without[("reg1", "mining")])
    assert co2_with[("reg1", "food")] == pytest.approx(co2_without[("reg1", "food")])
    assert co2_with[("reg2", "mining")] == pytest.approx(co2_without[("reg2", "mining")])
    other_with, other_without = flows_with.loc["other"], flows_without.loc["other"]
    assert other_with.to_numpy() == pytest.approx(other_without.to_numpy())


def _two_materials(mrio: pymrio.IOSystem) -> MaterialsInputs:
    """Cement and steel for every region of the test world: tonnes halve and double by 2030; chemistry falls a fifth."""
    regions = list(mrio.get_regions())
    history = pd.DataFrame(
        [
            {"region": region, "year": year, "cement": 1.0, "cement_process_co2": 0.4 if year < 2021 else 0.32}
            for region in regions
            for year in range(2011, 2024)
        ]
    )
    index = pd.MultiIndex.from_product([regions, ["cement", "steel"]], names=["region", "material"])
    tonnes = pd.DataFrame({2011: 1.0, 2030: [0.5, 2.0] * len(regions)}, index=index)
    parameters = pd.DataFrame({"variable": ["cement_process_share"], "region": ["World"], "value": [0.6]})
    return MaterialsInputs(history, parameters, tonnes)


def test_materials_step_sets_output_to_the_tonnes_and_cements_chemistry(
    test_mrio: pymrio.IOSystem, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Output of the two products is 2011's times the change in tonnes, whatever GDP did."""
    monkeypatch.setattr(materials, "PRODUCTS", {"cement": "mining", "steel": "manufactoring"})
    world = _with_impacts(test_mrio)
    inputs = replace(_inputs(), materials=_two_materials(world))

    result = walk_to(world, 2030, inputs, steps=(ECONOMY_SIZE, MATERIALS))

    assert result.x is not None and world.x is not None
    ratio = result.x.iloc[:, 0] / world.x.iloc[:, 0]
    assert ratio[("reg1", "mining")] == pytest.approx(0.5)
    assert ratio[("reg3", "manufactoring")] == pytest.approx(2.0)
    before, after = _co2_flows(world).loc[CO2_STRESSOR], _co2_flows(result).loc[CO2_STRESSOR]
    per_unit = 0.6 * 0.8 + 0.4  # three fifths of the CO2 is chemistry, and it falls by a fifth
    assert after[("reg1", "mining")] == pytest.approx(0.5 * per_unit * before[("reg1", "mining")])
    assert after[("reg1", "manufactoring")] == pytest.approx(2.0 * before[("reg1", "manufactoring")])


def test_materials_step_without_its_inputs_fails_clearly(test_mrio: pymrio.IOSystem) -> None:
    with pytest.raises(ValueError, match="hold no materials"):
        walk_to(test_mrio, 2030, _inputs(), steps=(MATERIALS,))


def test_road_step_without_its_path_fails_clearly(test_mrio: pymrio.IOSystem) -> None:
    with pytest.raises(ValueError, match="no road path"):
        walk_to(test_mrio, 2030, _inputs(), steps=(ROAD_TRANSPORT,))


def test_buildings_step_without_its_path_fails_clearly(test_mrio: pymrio.IOSystem) -> None:
    with pytest.raises(ValueError, match="no buildings path"):
        walk_to(test_mrio, 2030, _inputs(), steps=(BUILDINGS_STEP,))


def test_aviation_and_shipping_step_without_its_path_fails_clearly(test_mrio: pymrio.IOSystem) -> None:
    with pytest.raises(ValueError, match="no aviation and shipping path"):
        walk_to(test_mrio, 2030, _inputs(), steps=(AVIATION_SHIPPING,))


def test_electric_heating_joins_the_need_after_2050_only_in_a_run_with_the_buildings_step() -> None:
    inputs, rule = load_walk_inputs(force_fallback_gdp=True), forward_rule(load_forward_ledger())

    with_heating = electricity_need(inputs, rule, STEPS)
    without = electricity_need(inputs, rule, tuple(step for step in STEPS if step != BUILDINGS_STEP))

    assert set(with_heating) - set(without) == {HEATING_ELECTRICITY}
    assert (with_heating[HEATING_ELECTRICITY].loc[2050] == 0.0).all()
    assert (with_heating[HEATING_ELECTRICITY].loc[2100] > 0.0).all()


def test_electric_vehicles_join_the_need_for_electricity_only_in_a_run_with_the_road_step() -> None:
    """The committed inputs: vehicles add a part in 2050 where the step is walked, and none where it is not."""
    inputs, rule = load_walk_inputs(force_fallback_gdp=True), forward_rule(load_forward_ledger())

    with_road = electricity_need(inputs, rule, STEPS)
    without = electricity_need(inputs, rule, tuple(step for step in STEPS if step != ROAD_TRANSPORT))

    assert set(with_road) - set(without) == {ROAD_ELECTRICITY}
    assert (with_road[ROAD_ELECTRICITY].loc[2025] == 0.0).all()
    added = total_demand(with_road).loc[2050].sum() - total_demand(without).loc[2050].sum()
    assert added >= with_road[ROAD_ELECTRICITY].loc[2050].sum() > 0.0


def test_the_three_runs_and_the_growth_only_runs_held_rows() -> None:
    """growth_only has the economy and electricity steps, the second pair held at 2025; the others hold nothing."""
    runs = {run.name: run for run in RUNS}

    assert list(runs)[:3] == ["walk", "walk_fallback_gdp", "growth_only"]
    assert runs["walk"].steps == STEPS and CRUDE_INTENSITY in STEPS
    assert runs["walk_fallback_gdp"].force_fallback_gdp
    growth = runs["growth_only"]
    assert CRUDE_INTENSITY not in growth.steps
    held = run_inputs(growth, _inputs(held=NO_HELD)).held
    for step in (ELECTRICITY_MIX, ELECTRICITY_USE):
        assert held_year(held, step, 2025) is None
        assert held_year(held, step, 2100) == 2025
    assert run_inputs(runs["walk"], _inputs(held=NO_HELD)).held.empty
    assert run_held_rows(runs["walk"]).empty


def test_the_walk_run_adds_the_last_sector_record_year_and_the_others_keep_the_snapshot_years() -> None:
    """Run walk also builds 2023, once; the fallback and growth runs build the snapshot years as before."""
    runs = {run.name: run for run in RUNS}

    assert runs["walk"].years == tuple(sorted({*SNAPSHOT_YEARS, 2023}))
    assert runs["walk_fallback_gdp"].years == SNAPSHOT_YEARS
    assert runs["growth_only"].years == SNAPSHOT_YEARS
    assert 2023 in SECTOR_YEARS and 2011 in SECTOR_YEARS


def test_each_step_has_a_leave_one_out_run_with_the_other_steps_and_three_years() -> None:
    """without_<step> applies every step but that one, on the default GDP, at 2025, 2050 and 2100."""
    runs = {run.name: run for run in RUNS}

    for step in STEPS:
        run = runs[f"without_{step}"]
        assert set(run.steps) == set(STEPS) - {step}
        assert list(run.steps) == [other for other in STEPS if other != step]
        assert run.years == (2025, 2050, 2100)
        assert not run.force_fallback_gdp and run.held_at_2025 == ()
    assert len(RUNS) == 3 + len(STEPS)


def test_sector_rows_name_the_run_year_region_and_group() -> None:
    """One row per region and group, in the order of the series."""
    series = pd.Series(
        [1.0, 2.0],
        index=pd.MultiIndex.from_tuples([("North", "Industry"), ("South", "Power")], names=["region", "sector"]),
    )

    rows = pd.DataFrame(sector_rows("walk", 2023, series))

    assert list(rows.columns) == ["run", "year", "region", "sector", "co2_gt"]
    assert list(rows["region"]) == ["North", "South"] and list(rows["sector"]) == ["Industry", "Power"]
    assert list(rows["co2_gt"]) == [1.0, 2.0] and set(rows["year"]) == {2023}


def test_electricity_rows_sum_the_products_by_region_and_add_the_world() -> None:
    """Products are summed within a region and year; years not asked for are left out."""
    generation = pd.DataFrame(
        {
            "region": ["North", "North", "South", "North"],
            "year": [2025, 2025, 2025, 2030],
            "variable": ["coal", "solar", "coal", "coal"],
            "value": [3.0, 1.0, 2.0, 9.0],
        }
    )

    rows = pd.DataFrame(electricity_rows("walk", generation, (2025,))).set_index("region")

    assert list(rows.columns) == ["run", "year", "twh"]
    assert rows["twh"].to_dict() == {"North": 4.0, "South": 2.0, "World": 6.0}
    assert set(rows["year"]) == {2025}


def test_curve_rows_give_each_region_and_the_world() -> None:
    """One row per region and one for the world, which is their sum."""
    rows = pd.DataFrame(curve_rows("walk", 2050, {"North": 1.5, "South": 2.0}))

    assert list(rows.columns) == ["run", "year", "region", "co2_gt"]
    assert list(rows["region"]) == ["North", "South", "World"]
    assert rows.set_index("region").loc["World", "co2_gt"] == pytest.approx(3.5)
    assert set(rows["run"]) == {"walk"} and set(rows["year"]) == {2050}


def test_stamp_covers_the_held_table_and_the_gdp_source(tmp_path: Path) -> None:
    """The held table is an input; a run on the fetched GDP path has a different stamp from the fallback."""
    for table in (HELD_STEPS, FORWARD_LEDGER, INTENSITY_RATES, SECTOR_CONCORDANCE):
        assert table in INPUT_FILES
    fetched = tmp_path / "economy_gdp.csv"
    fetched.write_text("country,year,variable,value\nAAA,2030,GDP,1\n")

    always = (*INPUT_FILES, usable_file())
    assert input_files(force_fallback_gdp=True, fetched=fetched) == always
    assert input_files(force_fallback_gdp=False, fetched=fetched) == (*always, fetched)
    assert input_files(force_fallback_gdp=False, fetched=tmp_path / "absent.csv") == always
    on_fetched = walk_stamp(STEPS, input_files(False, fetched))
    assert on_fetched != walk_stamp(STEPS, input_files(True, fetched))

    held = tmp_path / "held_steps.csv"
    held.write_text(HELD_STEPS.read_text())
    before = walk_stamp(STEPS, (held,))
    held.write_text(HELD_STEPS.read_text() + "electricity_use,World,2026,held_at_year,2025,year,held,,,,\n")
    assert walk_stamp(STEPS, (held,)) != before


def test_stamp_covers_held_rows_made_in_code(tmp_path: Path) -> None:
    """A run's own held rows change its stamp, as a held row in the file would."""
    ledger = tmp_path / "ledger.csv"
    ledger.write_text("a,b\n1,2\n")

    assert walk_stamp(STEPS, (ledger,), NO_HELD) == walk_stamp(STEPS, (ledger,))
    assert walk_stamp(STEPS, (ledger,), held_rows([ELECTRICITY_MIX])) != walk_stamp(STEPS, (ledger,))


def test_stamp_changes_with_an_input_and_with_the_steps(tmp_path: Path) -> None:
    """The stamp is a fingerprint of the input tables and the steps applied."""
    ledger = tmp_path / "ledger.csv"
    ledger.write_text("a,b\n1,2\n")
    first = walk_stamp(STEPS, (ledger,))

    assert walk_stamp(STEPS, (ledger,)) == first
    assert walk_stamp(STEPS[:1], (ledger,)) != first
    ledger.write_text("a,b\n1,3\n")
    assert walk_stamp(STEPS, (ledger,)) != first


def test_snapshot_is_saved_with_a_record_of_what_built_it(test_mrio: pymrio.IOSystem, tmp_path: Path) -> None:
    """A snapshot sits in a folder named for its year and regions, with its stamp beside it."""
    destination = save_snapshot(test_mrio, 2025, tmp_path, "abc123", (ECONOMY_SIZE,))

    assert destination.name == snapshot_name(2025, 6) == "baseline_2025_agg6"
    record = json.loads((destination / "walk.json").read_text())
    assert record == {"year": 2025, "stamp": "abc123", "steps": [ECONOMY_SIZE]}
    assert pymrio.load_all(destination).Y is not None
