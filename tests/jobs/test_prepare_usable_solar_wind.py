"""Tests for how much of the need solar and wind can meet (src/redworlds/jobs/prepare_usable_solar_wind.py).

The arithmetic is tested on two places written by hand. No download is needed.
"""

from pathlib import Path

import pandas as pd
import pytest

from redworlds.jobs.prepare_usable_solar_wind import (
    BATTERY_HOURS,
    SOURCE_FETCHED,
    SOURCE_STAND_IN,
    best_share,
    load_places,
    load_usable_solar_wind,
    made_over_need,
    regional_shares,
    usable_file,
    usable_source,
)
from redworlds.jobs.technology_recipes import WORLD

# (place, solar GW, wind GW, battery hours, share of a one-GW load met)
RUNS = pd.DataFrame(
    [
        ("sunny", 1, 0, 0, 0.25),
        ("sunny", 0, 1, 0, 0.10),
        ("sunny", 4, 0, 0, 0.45),  # makes 1.0 times the load
        ("sunny", 4, 0, 4, 0.80),
        ("sunny", 8, 0, 4, 0.99),  # makes 2.0 times the load: more than is allowed
        ("windy", 1, 0, 0, 0.10),
        ("windy", 0, 1, 0, 0.50),
        ("windy", 0, 2, 0, 0.70),  # 1.0
        ("windy", 1, 2, 0, 0.75),  # 1.1
        ("windy", 1, 2, 4, 0.85),
    ],
    columns=["location_id", "solar_gw", "wind_gw", "batt_gwh", "annual_cf"],
)


def test_what_is_made_counts_the_part_thrown_away() -> None:
    """Four GW of solar at a quarter of the hours makes the whole load, though it meets under half of it."""
    assert made_over_need(RUNS).tolist() == pytest.approx([0.25, 0.10, 1.0, 1.0, 2.0, 0.10, 0.50, 1.0, 1.1, 1.1])


def test_the_best_share_leaves_out_what_makes_too_much() -> None:
    best = best_share(RUNS, hours=(0, 4))

    assert best.loc["sunny"].tolist() == [0.45, 0.80]
    assert best.loc["windy"].tolist() == [0.75, 0.85]


def test_regions_are_averaged_by_the_electricity_used_and_a_place_in_no_region_is_left_out() -> None:
    best = pd.DataFrame({0: [0.4, 0.8, 0.0], 4: [0.6, 1.0, 0.0]}, index=["a", "b", "sea"])
    places = pd.DataFrame(
        {"location_id": ["a", "b", "sea"], "region": ["North", "North", None], "annual_demand_kwh": [3.0, 1.0, 9.0]}
    )

    table = regional_shares(best, places).set_index(["region", "battery_hours"])["share"]

    assert table["North", 0] == table[WORLD, 0] == pytest.approx(0.5)
    assert table["North", 4] == pytest.approx(0.7)


def test_places_take_their_country_region(tmp_path: Path) -> None:
    (tmp_path / "voronoi_electricity_demand.csv").write_text("location_id,annual_demand_kwh,x\n1,5.0,0\n2,7.0,0\n")
    (tmp_path / "voronoi_overlapping_countries.csv").write_text("location_id,country_iso3\n1,FRA\n2,ZZZ\n")

    places = load_places(tmp_path, {"FRA": "Europe"}).set_index("location_id")

    assert places.loc[1, "region"] == "Europe"
    assert pd.isna(places.loc[2, "region"])


def test_the_fetched_table_is_read_where_there_is_one(tmp_path: Path) -> None:
    fetched = tmp_path / "usable.csv"
    assert usable_source(fetched) == SOURCE_STAND_IN
    assert usable_file(fetched) != fetched

    fetched.write_text("region,battery_hours,share\nNorth,4,0.8\nNorth,0,0.6\n")

    assert usable_source(fetched) == SOURCE_FETCHED
    assert load_usable_solar_wind(fetched) == {"North": {0.0: 0.6, 4.0: 0.8}}


def test_a_share_that_falls_with_more_battery_is_refused(tmp_path: Path) -> None:
    bad = tmp_path / "usable.csv"
    bad.write_text("region,battery_hours,share\nNorth,0,0.8\nNorth,4,0.6\n")

    with pytest.raises(ValueError, match="never fall"):
        load_usable_solar_wind(bad)


def test_the_stand_in_is_the_world_alone(tmp_path: Path) -> None:
    usable = load_usable_solar_wind(tmp_path / "not there")

    assert list(usable) == [WORLD]
    assert tuple(usable[WORLD]) == BATTERY_HOURS
