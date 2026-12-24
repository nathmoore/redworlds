"""Tests for how long today's power plants stand, and what fills the gap."""

import pandas as pd
import pytest

from redworlds.engine.plant_stock import fossil_by_fuel, plants_kept, standing_capacity


def test_plants_of_unknown_age_retire_evenly_over_one_life() -> None:
    standing = standing_capacity(pd.Series({2000: 100.0}), life=10, last_year=2010)

    assert standing[2000] == pytest.approx(100.0)
    assert standing[2005] == pytest.approx(50.0)
    assert standing[2010] == pytest.approx(0.0)


def test_a_plant_built_in_the_record_stands_for_its_whole_life() -> None:
    """Ten are due to retire each year; the record holds level for a year, then rises by 50."""
    record = pd.Series({2000: 100.0, 2001: 100.0, 2002: 150.0})

    standing = standing_capacity(record, life=10, last_year=2012)

    assert standing[2002] == pytest.approx(150.0)
    assert standing[2009] == pytest.approx(80.0)  # built in 2000 (10), 2001 (10) and 2002 (60)
    assert standing[2011] == pytest.approx(60.0)  # only what was built in 2002
    assert standing[2012] == pytest.approx(0.0)


def test_a_fall_faster_than_retirement_closes_the_oldest_first() -> None:
    record = pd.Series({2000: 100.0, 2001: 40.0})

    standing = standing_capacity(record, life=10, last_year=2010)

    assert standing[2001] == pytest.approx(40.0)
    assert standing[2006] == pytest.approx(40.0)  # the four youngest years are what is left
    assert standing[2010] == pytest.approx(0.0)


def test_a_record_with_a_missing_year_is_refused() -> None:
    with pytest.raises(ValueError, match="no year missing"):
        standing_capacity(pd.Series({2000: 1.0, 2002: 1.0}), life=10, last_year=2010)


def test_less_needed_runs_every_plant_less_and_more_needed_builds_new() -> None:
    standing = {"coal": 60.0, "gas": 40.0}
    new = {"coal": 0.25, "gas": 0.75}

    assert fossil_by_fuel(50.0, standing, new) == pytest.approx({"coal": 30.0, "gas": 20.0})
    assert fossil_by_fuel(140.0, standing, new) == pytest.approx({"coal": 70.0, "gas": 70.0})
    assert fossil_by_fuel(0.0, standing, new) == pytest.approx({"coal": 0.0, "gas": 0.0})


def test_new_plant_shares_must_sum_to_one() -> None:
    with pytest.raises(ValueError, match="sum to one"):
        fossil_by_fuel(1.0, {"coal": 1.0}, {"gas": 0.5})


def test_plants_are_kept_for_the_hardest_hours_or_for_what_they_make() -> None:
    """15 GW needed and 10 from elsewhere keeps 5 GW standing, unless 7 are running anyway."""
    assert plants_kept(15.0, 10.0, fleet=3.0) == pytest.approx(5.0)
    assert plants_kept(15.0, 10.0, fleet=7.0) == pytest.approx(7.0)
