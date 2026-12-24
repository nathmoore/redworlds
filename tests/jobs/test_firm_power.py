"""Tests for the report on plants kept and plants run (src/redworlds/jobs/firm_power.py)."""

from dataclasses import replace

import pandas as pd
import pytest

from redworlds.jobs.electricity_forward import (
    COAL,
    GAS,
    HYDRO,
    OIL,
    SOLAR,
    ForwardRule,
    forward_rule,
    load_forward_ledger,
)
from redworlds.jobs.firm_power import battery_gw, firm_table, fossil_fleet_gw, load_clean_firm_capacity

# One region using 10 GW on average (87.6 TWh). In 2025: 5 GW of coal, all built in 2020, makes 43.8 TWh; 10 GW of
# hydro makes the rest. In 2050 it uses the same, and solar has taken 21.9 TWh of the coal's.
GENERATION = pd.DataFrame(
    [
        ("North", 2025, COAL, 43.8),
        ("North", 2025, HYDRO, 43.8),
        ("North", 2025, SOLAR, 0.0),
        ("North", 2050, COAL, 21.9),
        ("North", 2050, HYDRO, 43.8),
        ("North", 2050, SOLAR, 21.9),
        ("North", 2070, COAL, 21.9),
        ("North", 2070, HYDRO, 43.8),
        ("North", 2070, SOLAR, 21.9),
    ],
    columns=["region", "year", "variable", "value"],
)
FOSSIL_GW = pd.DataFrame(
    [
        {"region": "North", "year": year, "variable": product, "value": gw}
        for year in range(2000, 2026)
        for product, gw in ((COAL, 5.0 if year >= 2020 else 0.0), (GAS, 0.0), (OIL, 0.0))
    ]
)
CLEAN_GW = pd.DataFrame([{"region": "North", "year": 2025, "variable": HYDRO, "value": 10.0}])


def _rule() -> ForwardRule:
    """The central rule with 0.3 hours of battery in 2025 and 1.5 from 2050, at 3 hours a GW."""
    return replace(forward_rule(load_forward_ledger()), battery_hours={2025: 0.3, 2050: 1.5}, battery_hours_per_gw=3.0)


def test_battery_gw_is_energy_over_hours() -> None:
    """1.5 hours of a 10 GW use is 15 GWh, and 5 GW at three hours each."""
    assert battery_gw(_rule(), 10.0, 2050) == pytest.approx(5.0)


def test_a_plant_kept_is_not_a_plant_that_runs() -> None:
    """The region keeps its 15 GW of firm plant: all the coal stands, and runs half as much."""
    table = firm_table(GENERATION, _rule(), FOSSIL_GW, CLEAN_GW, (2050, 2070)).loc["North"]

    assert table.loc[2025, "needed"] == pytest.approx(15.0)
    assert table.loc[2025, "runs_without"] == pytest.approx(1.0)
    assert table.loc[2050, "fleet"] == pytest.approx(5.0)
    assert table.loc[2050, "runs_without"] == pytest.approx(0.5)
    # By 2070 the coal is 50 years old and gone. The walk builds 2.5 GW for what it makes, and the rest is backup.
    assert table.loc[2070, "fleet"] == pytest.approx(2.5)
    assert table.loc[2070, "kept_without"] == pytest.approx(5.0)
    assert table.loc[2070, "kept_with_batteries"] == pytest.approx(2.5)


def test_the_fleet_in_2025_is_the_record() -> None:
    """Nothing has retired and nothing is new in the record's last year."""
    made = GENERATION[GENERATION["year"] == 2025].set_index("variable")["value"].rename("2025")

    assert fossil_fleet_gw(_rule(), FOSSIL_GW, {COAL: 43.8}, made) == pytest.approx(5.0)


def test_the_committed_table_covers_every_region() -> None:
    """Seven regions, four sources, 2000 to 2025, nothing negative."""
    capacity = load_clean_firm_capacity()

    assert len(capacity) == 7 * 4 * 26
    assert (capacity["value"] >= 0.0).all()
