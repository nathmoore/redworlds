"""Tests for the record of steel and cement (src/redworlds/jobs/prepare_materials.py). No downloads needed."""

import pandas as pd
import pytest

from redworlds.jobs.prepare_materials import (
    CEMENT,
    CEMENT_PROCESS_CO2,
    INCOME,
    MINERALS_FUEL_CO2,
    POPULATION,
    STEEL,
    STEEL_CO2,
    country_codes,
    estimate_early_steel,
    load_material_history,
    read_usgs_table,
    regional_history,
    usgs_country,
    usgs_number,
)

CODES = {"brazil": "BRA", "ukraine": "UKR", "greece": "GRC", "bangladesh": "BGD", "peru": "PER"}


def test_usgs_names_lose_footnote_numbers_and_the_estimated_mark() -> None:
    assert usgs_country("Brazil5", CODES) == "BRA"
    assert usgs_country("Bangladeshe, 2", CODES) == "BGD"
    assert usgs_country("Ukraine", CODES) == "UKR"  # ends in e by right
    assert usgs_country("Atlantis", CODES) is None


def test_usgs_cells_dashes_are_zero_and_na_is_missing() -> None:
    assert usgs_number("--") == 0.0
    assert usgs_number("35,220") == 35220.0
    assert usgs_number("NA") is None
    assert usgs_number(None) is None


def test_a_row_of_round_figures_is_not_read_as_a_row_of_years() -> None:
    """Greece made 2,000 kt three years running; the countries after it must still be read."""
    rows = [
        ("TABLE 10", None, None, None),
        ("Country or locality3", 2012, 2013, 2014),
        ("Greece", 2000, 2000, 2000),
        ("Peru", 981, "NA", "--"),
        ("Country or locality3", 2012, 2013, 2014),
        ("Ukraine", 32975, 32771, 27170),
        ("Total", 1, 2, 3),
        ("Brazil", 9, 9, 9),
    ]
    table = read_usgs_table(rows, CODES)

    assert table[("GRC", 2013)] == 2000.0
    assert table[("UKR", 2014)] == 27170.0
    assert table[("PER", 2014)] == 0.0
    assert ("PER", 2013) not in table.index
    assert "BRA" not in table.index.get_level_values(0)  # below the total


def test_an_unknown_country_with_figures_is_an_error() -> None:
    with pytest.raises(ValueError, match="Atlantis"):
        read_usgs_table([("Country", 2012, 2013, 2014), ("Atlantis", 1, 2, 3)], CODES)


def test_early_steel_follows_each_countrys_co2_and_sums_to_the_world() -> None:
    co2 = pd.DataFrame({"AAA": [5.0, 10.0], "BBB": [10.0, 10.0], "CCC": [1.0, 0.0]}, index=[2010, 2011])
    steel = pd.DataFrame({"AAA": [20.0], "BBB": [10.0], "CCC": [0.0]}, index=[2011])

    early = estimate_early_steel(co2, steel, pd.Series({2010: 40.0, 2011: 30.0}))

    assert list(early.index) == [2010]
    assert early.loc[2010].to_dict() == pytest.approx({"AAA": 20.0, "BBB": 20.0})


def test_regional_income_is_taken_over_the_countries_that_have_one() -> None:
    def table(a: float, b: float | None) -> pd.DataFrame:
        return pd.DataFrame({"AAA": [a], "BBB": [b]}, index=pd.Index([2011], name="year"), dtype=float)

    countries = {name: table(1.0, 2.0) for name in (CEMENT, CEMENT_PROCESS_CO2, STEEL, STEEL_CO2, MINERALS_FUEL_CO2)}
    countries |= {POPULATION: table(10.0, 90.0), INCOME: table(50000.0, None)}

    row = regional_history(countries, {"AAA": "North", "BBB": "North"}).iloc[0]

    assert row[CEMENT] == 3.0
    assert row[POPULATION] == 100.0
    assert row[INCOME] == 5000.0


def test_committed_history_has_every_region_and_the_published_world_totals() -> None:
    history = load_material_history()
    world = history.groupby("year")[[CEMENT, STEEL]].sum()

    assert history["region"].nunique() == 7
    # USGS's own rounded world totals for crude steel, and the usual figure for cement.
    assert world.loc[2011, STEEL] == pytest.approx(1540, rel=0.01)
    assert world.loc[2023, STEEL] == pytest.approx(1890, rel=0.01)
    assert world.loc[2023, CEMENT] == pytest.approx(4060, rel=0.01)


def test_usgs_spellings_point_at_countries_the_walk_knows() -> None:
    codes = country_codes()
    assert codes["korea, republic of"] == "KOR"
    assert codes["india"] == "IND"
