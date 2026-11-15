"""Tests for the walk skeleton (src/redworlds/jobs/walk_baseline.py).

The electricity steps need EXIOBASE's electricity products and energy account, so on
pymrio's test world only the two final-demand steps are walked, and the use step only in
its held form, with factors given. The rest of the file covers the pieces around them:
step names, held rows, the CO2 curve, the version stamp and the snapshot on disk.
"""

import json
from pathlib import Path

import pandas as pd
import pymrio
import pytest

from redworlds.jobs.walk_baseline import (
    ECONOMY_SIZE,
    ELECTRICITY_MIX,
    ELECTRICITY_USE,
    HELD_STEPS,
    INPUT_FILES,
    SPENDING_MIX,
    STEPS,
    WalkInputs,
    curve_rows,
    held_year,
    input_files,
    input_year,
    load_held_steps,
    save_snapshot,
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

HELD_COLUMNS = ["step", "region", "year", "variable", "value", "unit", "status", "kind", "tier", "source", "licence"]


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
) -> WalkInputs:
    empty = pd.DataFrame()
    return WalkInputs(
        economy=ECONOMY,
        elasticities=elasticities or {},
        generation=generation if generation is not None else empty,
        capacity=empty,
        technology_costs=empty,
        technology_class=technology_class or {},
        held=HELD,
    )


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


def test_committed_held_table_holds_both_electricity_steps_at_2025() -> None:
    """The committed table has the fixed columns and holds the mix and use steps from 2026."""
    held = load_held_steps(HELD_STEPS)

    assert list(held.columns) == HELD_COLUMNS
    assert set(held["status"]) == {"held"}
    for step in (ELECTRICITY_MIX, ELECTRICITY_USE):
        assert held_year(held, step, 2025) is None
        assert held_year(held, step, 2100) == 2025


def test_curve_rows_give_each_region_and_the_world() -> None:
    """One row per region and one for the world, which is their sum."""
    rows = pd.DataFrame(curve_rows("walk", 2050, {"North": 1.5, "South": 2.0}))

    assert list(rows.columns) == ["run", "year", "region", "co2_gt"]
    assert list(rows["region"]) == ["North", "South", "World"]
    assert rows.set_index("region").loc["World", "co2_gt"] == pytest.approx(3.5)
    assert set(rows["run"]) == {"walk"} and set(rows["year"]) == {2050}


def test_stamp_covers_the_held_table_and_the_gdp_source(tmp_path: Path) -> None:
    """The held table is an input; a run on the fetched GDP path has a different stamp from the fallback."""
    assert HELD_STEPS in INPUT_FILES
    fetched = tmp_path / "economy_gdp.csv"
    fetched.write_text("country,year,variable,value\nAAA,2030,GDP,1\n")

    assert input_files(force_fallback_gdp=True, fetched=fetched) == INPUT_FILES
    assert input_files(force_fallback_gdp=False, fetched=fetched) == (*INPUT_FILES, fetched)
    assert input_files(force_fallback_gdp=False, fetched=tmp_path / "absent.csv") == INPUT_FILES
    on_fetched = walk_stamp(STEPS, input_files(False, fetched))
    assert on_fetched != walk_stamp(STEPS, input_files(True, fetched))

    held = tmp_path / "held_steps.csv"
    held.write_text(HELD_STEPS.read_text())
    before = walk_stamp(STEPS, (held,))
    held.write_text(HELD_STEPS.read_text().replace(",2025,year,", ",2024,year,", 1))
    assert walk_stamp(STEPS, (held,)) != before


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
