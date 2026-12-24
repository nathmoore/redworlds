"""Tests for what a steady plant's TWh replaces (src/redworlds/jobs/prepare_plant_worth.py)."""

from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from redworlds.jobs.electricity_forward import COAL, SOLAR, forward_rule, load_forward_ledger
from redworlds.jobs.prepare_plant_worth import (
    fossil_replaced,
    load_plant_worth,
    met_grid,
    plant_worth,
    read_grid,
    worth_by_share,
    worth_in_walk,
)
from redworlds.jobs.technology_recipes import WORLD


def _runs() -> pd.DataFrame:
    """One place with sun half the hours and no wind: solar meets half the need at most, and battery does nothing.

    One GW of solar makes 0.25 of the need. Two make 0.5 and waste nothing; every GW after that is wasted.
    """
    return pd.DataFrame(
        [
            {
                "location_id": 7,
                "solar_gw": solar,
                "wind_gw": wind,
                "batt_gwh": battery,
                "annual_cf": min(0.25 * solar, 0.5),
            }
            for solar in range(11)
            for wind in range(7)
            for battery in (0, 2, 4)
            if solar + wind > 0
        ]
    )


def test_a_plant_beside_no_sun_or_wind_replaces_one_for_one() -> None:
    """It meets a tenth of the need and nothing else does, before or after."""
    assert fossil_replaced(0.0, 0.0, 0.1) == pytest.approx(1.0)


def test_what_the_plant_pushes_out_saves_no_fuel() -> None:
    """Sun meets 0.5. Beside a tenth of steady power it meets half of nine tenths, so 0.05 of the 0.1 saves nothing."""
    assert fossil_replaced(0.5, 0.5, 0.1) == pytest.approx(0.5)
    with pytest.raises(ValueError, match="part of the need"):
        fossil_replaced(0.5, 0.5, 0.0)


def test_the_grid_is_read_on_straight_lines_and_held_at_its_edges() -> None:
    grid, levels = met_grid(_runs(), np.array([7]))

    assert levels.tolist() == [0, 2, 4]
    assert read_grid(grid, levels, np.array([1.5]), np.array([0.0]), 1.0)[0] == pytest.approx(0.375)
    assert read_grid(grid, levels, np.array([30.0]), np.array([0.0]), 9.0)[0] == pytest.approx(0.5)


def test_worth_falls_as_sun_and_wind_grow() -> None:
    """While nothing is wasted a steady plant saves all it makes; at the most the sun can do, half."""
    grid, levels = met_grid(_runs(), np.array([7]))

    worth = worth_by_share(grid, levels, np.array([1.0]), 0.0)

    assert worth[0.0] == 1.0
    assert worth[0.2] == pytest.approx(1.0)
    assert worth[0.5] == pytest.approx(0.5)
    assert 0.6 not in worth  # out of the sun's reach


def test_the_committed_average_starts_at_one_and_falls() -> None:
    """At each level of battery the value starts at 1 and falls with solar and wind; battery raises it."""
    table = load_plant_worth(fetched=Path("not there"))

    assert set(table) == {WORLD}
    for by_share in table[WORLD].values():
        values = [by_share[share] for share in sorted(by_share)]
        assert values[0] == 1.0
        assert values == sorted(values, reverse=True)
    assert plant_worth(table, "a region it does not name", 0.7, 2.0) == pytest.approx(0.52)
    assert plant_worth(table, WORLD, 0.7, 12.0) > plant_worth(table, WORLD, 0.7, 2.0)


def test_the_walk_gives_the_share_and_the_hours() -> None:
    """Half solar and half coal in 2050, with the rule's 1.8 hours of battery."""
    table = load_plant_worth(fetched=Path("not there"))
    rule = forward_rule(load_forward_ledger())
    generation = pd.DataFrame(
        [("North", 2050, SOLAR, 50.0), ("North", 2050, COAL, 50.0)], columns=["region", "year", "variable", "value"]
    )

    assert worth_in_walk(table, generation, rule, "North", 2050) == pytest.approx(plant_worth(table, WORLD, 0.5, 1.8))
    with pytest.raises(ValueError, match="starts in 2025"):
        worth_in_walk(table, generation, rule, "North", 2020)
