"""Tests for the walk skeleton (src/redworlds/jobs/walk_baseline.py).

The electricity steps need EXIOBASE's electricity products and energy account, so on
pymrio's test world only the two final-demand steps are walked. The rest of the file
covers the pieces around them: step names, the version stamp and the snapshot on disk.
"""

import json
from pathlib import Path

import pandas as pd
import pymrio
import pytest

from redworlds.jobs.walk_baseline import (
    ECONOMY_SIZE,
    SPENDING_MIX,
    STEPS,
    WalkInputs,
    save_snapshot,
    snapshot_name,
    walk_stamp,
    walk_to,
)

ECONOMY = pd.DataFrame(
    {
        "region": ["reg1"] * 4,
        "year": [2011, 2025, 2011, 2025],
        "variable": ["GDP", "GDP", "Population", "Population"],
        "value": [100.0, 150.0, 10.0, 12.0],
    }
)


def _inputs(elasticities: dict[str, dict[str, float]] | None = None) -> WalkInputs:
    empty = pd.DataFrame()
    return WalkInputs(
        economy=ECONOMY,
        elasticities=elasticities or {},
        generation=empty,
        capacity=empty,
        technology_costs=empty,
        technology_class={},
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
