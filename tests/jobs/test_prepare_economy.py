"""Tests for the economy data-preparation job (src/redworlds/jobs/prepare_economy.py)."""

from pathlib import Path

import pandas as pd
import pytest

from redworlds.jobs.prepare_economy import (
    ECONOMY_TABLE,
    FORWARD_YEARS,
    GDP_SOURCE_FALLBACK,
    GDP_SOURCE_FETCHED,
    GROWTH_OUTLOOK,
    LEDGER_COLUMNS,
    block_shares,
    compound_path,
    country_series,
    extend_by_income_per_head,
    fallback_gdp_forward,
    gdp_source,
    group_growth,
    growth_factors,
    kc_country_population,
    ledger_rows,
    level_in,
    load_economy,
    load_outlook_regions,
    observed_rows,
    oecd_country_paths,
    oecd_gdp_forward,
    outlook_country_paths,
    population_forward,
    print_published_world,
    rebase,
    regional_economy,
    remainder_path,
    replace_forward_gdp,
    summary,
    wide_to_rows,
)
from redworlds.jobs.prepare_electricity import load_country_regions

COUNTRY_REGIONS = {"AAA": "North", "BBB": "North", "CCC": "South"}


def _indicator(rows: list[tuple[str, int, float]]) -> pd.DataFrame:
    return pd.DataFrame(rows, columns=["iso3", "year", "value"])


def _series(indicator: pd.DataFrame) -> pd.DataFrame:
    return country_series(indicator, COUNTRY_REGIONS, first_year=2020, last_year=2021)


def _regional(rows: list[tuple[str, int, str, float]]) -> pd.DataFrame:
    return pd.DataFrame(rows, columns=["region", "year", "variable", "value"])


def _country_ledger(rows: list[tuple[str, int, str, float]]) -> pd.DataFrame:
    return pd.DataFrame(rows, columns=["country", "year", "variable", "value"])


# --- The record -------------------------------------------------------------------------------


def test_country_series_keeps_mapped_countries_only() -> None:
    """An aggregate code that is not a mapped country is dropped."""
    series = _series(_indicator([("AAA", 2020, 10.0), ("WLD", 2020, 999.0), ("AAA", 2021, 11.0)]))

    assert set(series["iso3"]) == {"AAA"}
    assert level_in(series, 2021).to_dict() == {"AAA": 11.0}


def test_a_missing_year_is_carried_and_marks_the_row_provisional() -> None:
    """A country with no latest figure keeps its last one, and the ledger says so."""
    series = _series(_indicator([("AAA", 2020, 10.0), ("AAA", 2021, 12.0), ("BBB", 2020, 4.0)]))
    rows = observed_rows(series, "GDP").set_index(["country", "year"])

    assert rows.loc[("BBB", 2021), "value"] == 4
    assert rows.loc[("BBB", 2021), "status"] == "provisional"
    assert rows.loc[("AAA", 2021), "status"] == "ready"
    assert rows.loc[("AAA", 2021), "tier"] == "committed"


def test_ledger_rows_have_the_ledger_columns() -> None:
    """Every row carries the fixed columns, background kind, and a whole-number value."""
    values = pd.DataFrame({"iso3": ["AAA"], "year": [2030], "value": [1.6], "status": ["ready"], "source": ["x"]})

    rows = ledger_rows(values, "Population", tier="committed")

    assert list(rows.columns) == LEDGER_COLUMNS
    assert rows.loc[0, "value"] == 2
    assert rows.loc[0, "kind"] == "background"


# --- Paths after 2025 ---------------------------------------------------------------------------


def test_rebase_keeps_the_seam_level_and_the_paths_growth() -> None:
    """A path twice as high in 2030 as in 2025 doubles the seam level."""
    paths = pd.DataFrame({2025: [5.0, 1.0], 2030: [10.0, 1.5]}, index=["AAA", "ZZZ"])

    rebased = rebase(pd.Series({"AAA": 100.0, "BBB": 7.0}), paths)

    assert list(rebased.index) == ["AAA"]
    assert rebased.loc["AAA", 2030] == pytest.approx(200.0)


def test_group_growth_is_the_summed_level_over_its_base() -> None:
    """Two countries of 10 and 30 growing to 20 and 30 give their group 50/40."""
    levels = pd.DataFrame({2025: [10.0, 30.0], 2030: [20.0, 30.0]}, index=["AAA", "BBB"])

    growth = group_growth(levels, COUNTRY_REGIONS)

    assert growth.loc["North", 2030] == pytest.approx(1.25)


def test_wide_to_rows_labels_each_country() -> None:
    """Rows carry the status given and each country's own source."""
    wide = pd.DataFrame({2030: [1.0, 2.0]}, index=["AAA", "BBB"])

    rows = wide_to_rows(wide, (2030,), "ready", {"AAA": "a", "BBB": "b"})

    assert rows.set_index("iso3")["source"].to_dict() == {"AAA": "a", "BBB": "b"}
    assert set(rows["status"]) == {"ready"}


def test_kc_population_is_summed_by_country_with_iso_codes() -> None:
    """Only country rows count, the newborn placeholder is dropped, and thousands become people."""
    raw = pd.DataFrame(
        {
            "region": ["reg840", "reg840", "reg840", "reg900"],
            "region_level": ["country", "country", "country", "world"],
            "Time": [2025, 2025, 2025, 2025],
            "agest": [-5, 0, 5, 0],
            "pop": [99.0, 1.0, 2.0, 50.0],
        }
    )

    population = kc_country_population(raw)

    assert population.loc["USA", 2025] == pytest.approx(3000.0)
    assert list(population.index) == ["USA"]


def test_population_forward_fills_a_missing_territory_from_its_region() -> None:
    """A country with no KC row grows with the rest of its game region and is provisional."""
    kc = pd.DataFrame({2025: [10.0, 50.0], 2030: [12.0, 50.0]}, index=["AAA", "CCC"])
    levels = pd.Series({"AAA": 20.0, "BBB": 1.0, "CCC": 100.0})

    rows = population_forward(kc, levels, COUNTRY_REGIONS, years=(2030,)).set_index("iso3")

    assert rows.loc["AAA", "value"] == pytest.approx(24.0)
    assert rows.loc["AAA", "status"] == "ready"
    assert rows.loc["BBB", "value"] == pytest.approx(1.2)
    assert rows.loc["BBB", "status"] == "provisional"


def test_compound_path_chains_the_periods() -> None:
    """10% a year for one year, then 0%, then 100%: the index at each year compounds them."""
    periods = pd.DataFrame(
        {"start_year": [2024, 2025], "end_year": [2025, 2027], "annual_growth_percent": [10.0, 100.0]}
    )

    path = compound_path(periods, [2024, 2025, 2026, 2027])

    assert path.to_list() == pytest.approx([1.0, 1.1, 2.2, 4.4])


def test_remainder_path_is_the_region_less_its_named_members() -> None:
    """A region of 10 growing to 16, with a member of 5 growing to 6, leaves 5 growing to 10."""
    path = remainder_path(pd.Series([10.0, 16.0]), pd.Series([5.0, 6.0]))

    assert path.to_list() == pytest.approx([1.0, 2.0])


def test_a_vanishing_remainder_takes_the_regions_path() -> None:
    """When the named members are the whole region, the region's own growth is used."""
    path = remainder_path(pd.Series([10.0, 16.0]), pd.Series([10.0, 15.0]))

    assert path.to_list() == pytest.approx([1.0, 1.6])


def _outlook() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "outlook_row": ["Region", "Region", "Alpha", "Alpha"],
            "start_year": [2024, 2035, 2024, 2035],
            "end_year": [2035, 2050, 2035, 2050],
            "annual_growth_percent": [2.0, 2.0, 0.0, 0.0],
        }
    )


def _outlook_regions() -> pd.DataFrame:
    return pd.DataFrame({"iso3": ["AAA", "BBB"], "iea_region": ["Region"] * 2, "iea_named_row": ["Alpha", ""]})


def test_outlook_paths_give_named_rows_their_rate_and_the_rest_the_remainder() -> None:
    """A flat named member pushes the rest of its region above the region's own rate."""
    paths, row_of = outlook_country_paths(
        _outlook(), _outlook_regions(), pd.Series({"AAA": 50.0, "BBB": 50.0}), [2024, 2035]
    )

    assert paths.loc["AAA", 2035] == pytest.approx(1.0)
    assert paths.loc["BBB", 2035] == pytest.approx(2 * 1.02**11 - 1)
    assert row_of == {"AAA": "Alpha", "BBB": "Region less named rows"}


def test_income_per_head_extension_follows_population_and_the_rate() -> None:
    """GDP per head grows at the rate; population changes scale the total."""
    gdp = pd.DataFrame({2050: [100.0]}, index=["AAA"])
    population = pd.DataFrame({2050: [10.0], 2060: [5.0]}, index=["AAA"])

    extended = extend_by_income_per_head(gdp, population, 2050, [2060], 0.02)

    assert extended.loc["AAA", 2060] == pytest.approx(50.0 * 1.02**10)


def test_fallback_gdp_is_provisional_to_2050_and_placeholder_after() -> None:
    """Rows to 2050 come from the outlook's rates; rows after rest on the stated rule."""
    population = pd.DataFrame({year: [1.0, 1.0] for year in FORWARD_YEARS}, index=["AAA", "BBB"])
    levels = pd.Series({"AAA": 50.0, "BBB": 50.0})

    rows = fallback_gdp_forward(_outlook(), _outlook_regions(), levels, levels, population)
    aaa = rows[rows["iso3"] == "AAA"].set_index("year")

    assert aaa.loc[2050, "value"] == pytest.approx(50.0)
    assert aaa.loc[2050, "status"] == "provisional"
    assert aaa.loc[2100, "value"] == pytest.approx(50.0 * 1.016**50)
    assert aaa.loc[2100, "status"] == "placeholder"
    assert set(rows["year"]) == set(FORWARD_YEARS)


def _oecd() -> pd.DataFrame:
    rows = []
    for year, values in {2025: {"R1": 10.0, "AAA": 4.0}, 2030: {"R1": 15.0, "AAA": 4.0}}.items():
        rows += [(area, year, value) for area, value in values.items()]
    return pd.DataFrame(rows, columns=["REF_AREA", "TIME_PERIOD", "OBS_VALUE"])


def test_oecd_paths_use_a_named_country_and_the_regions_remainder() -> None:
    """A country the file names keeps its path; the others take the region less it."""
    paths, own = oecd_country_paths(_oecd(), {"AAA": "R1", "BBB": "R1"})

    assert own == {"AAA"}
    assert paths.loc["BBB", 2030] / paths.loc["BBB", 2025] == pytest.approx(11.0 / 6.0)


def test_oecd_gdp_forward_rebases_and_marks_the_remainder_provisional() -> None:
    """Growth is applied to the World Bank's 2025 level, and the borrowed path is flagged."""
    rows = oecd_gdp_forward(_oecd(), {"AAA": "R1", "BBB": "R1"}, pd.Series({"AAA": 2.0, "BBB": 6.0}), years=(2030,))
    rows = rows.set_index("iso3")

    assert rows.loc["AAA", "value"] == pytest.approx(2.0)
    assert rows.loc["BBB", "value"] == pytest.approx(11.0)
    assert rows.loc["AAA", "status"] == "ready"
    assert rows.loc["BBB", "status"] == "provisional"


# --- Loading ---------------------------------------------------------------------------------


def test_replace_forward_gdp_keeps_the_record_and_population() -> None:
    """Only GDP after the seam is swapped."""
    committed = _country_ledger(
        [("AAA", 2025, "GDP", 1.0), ("AAA", 2030, "GDP", 2.0), ("AAA", 2030, "Population", 3.0)]
    )
    fetched = _country_ledger([("AAA", 2030, "GDP", 9.0)])

    merged = replace_forward_gdp(committed, fetched).set_index(["year", "variable"])["value"]

    assert merged.to_dict() == {(2025, "GDP"): 1.0, (2030, "Population"): 3.0, (2030, "GDP"): 9.0}


def test_regional_economy_sums_countries_into_regions() -> None:
    """Countries add up by region; an unmapped code is ignored."""
    countries = _country_ledger(
        [("AAA", 2020, "GDP", 10.0), ("BBB", 2020, "GDP", 5.0), ("WLD", 2020, "GDP", 999.0), ("CCC", 2020, "GDP", 1.0)]
    )

    regional = regional_economy(countries, COUNTRY_REGIONS).set_index("region")["value"]

    assert regional.to_dict() == {"North": 15.0, "South": 1.0}


def _write_ledger(path: Path, rows: list[tuple[str, int, str, float]]) -> Path:
    _country_ledger(rows).to_csv(path, index=False)
    return path


def test_load_economy_uses_the_fetched_gdp_unless_told_not_to(tmp_path: Path) -> None:
    """The fetched table replaces the fallback's GDP; forcing the fallback keeps it."""
    committed = _write_ledger(tmp_path / "economy.csv", [("AAA", 2025, "GDP", 1.0), ("AAA", 2030, "GDP", 2.0)])
    fetched = _write_ledger(tmp_path / "economy_gdp.csv", [("AAA", 2030, "GDP", 3.0)])

    def value_2030(force_fallback: bool) -> float:
        frame = load_economy(force_fallback, committed, fetched, COUNTRY_REGIONS)
        return float(frame.set_index("year").loc[2030, "value"])

    assert value_2030(False) == pytest.approx(3.0)
    assert value_2030(True) == pytest.approx(2.0)
    assert gdp_source(False, fetched) == GDP_SOURCE_FETCHED
    assert gdp_source(True, fetched) == GDP_SOURCE_FALLBACK
    assert gdp_source(False, tmp_path / "absent.csv") == GDP_SOURCE_FALLBACK


def test_growth_factors_are_the_ratio_to_the_base_year() -> None:
    """A region's factor is its value in the year over its value in the base year."""
    regional = _regional(
        [
            ("North", 2020, "GDP", 10.0),
            ("North", 2021, "GDP", 15.0),
            ("South", 2020, "GDP", 8.0),
            ("South", 2021, "GDP", 8.0),
        ]
    )

    assert growth_factors(regional, 2021, base_year=2020) == {"North": pytest.approx(1.5), "South": pytest.approx(1.0)}


def test_growth_factors_for_a_year_not_in_the_ledger_is_an_error() -> None:
    """Asking for a year the ledger does not hold must not return an empty answer."""
    regional = _regional([("North", 2020, "GDP", 10.0), ("North", 2021, "GDP", 15.0)])

    with pytest.raises(ValueError, match="no GDP"):
        growth_factors(regional, 2030, base_year=2020)


def test_summary_adds_a_world_row() -> None:
    """The world is the sum of the regions, with its factor and rates."""
    rows = []
    for region in ("North", "South"):
        for year, gdp in {2025: 1e12, 2050: 2e12, 2100: 4e12}.items():
            rows += [(region, year, "GDP", gdp), (region, year, "Population", 1e9)]

    table = summary(_regional(rows))

    assert table.loc["World", "gdp_2050"] == pytest.approx(4.0)
    assert table.loc["World", "factor_2025_2050"] == pytest.approx(2.0)


def test_print_published_world_names_the_oecd_only_when_fetched(capsys: pytest.CaptureFixture[str]) -> None:
    """The comparison lines print with or without the fetched file."""
    print_published_world(pd.read_csv(GROWTH_OUTLOOK, comment="#", keep_default_na=False), None)
    out = capsys.readouterr().out
    assert "OECD" not in out
    assert "Medium" not in out  # Medium's figures are printed by the scoreboard, from comparison.csv

    print_published_world(pd.read_csv(GROWTH_OUTLOOK, comment="#", keep_default_na=False), (1.8, 3.6))
    assert "OECD EO117 BAU1" in capsys.readouterr().out


# --- The committed tables ------------------------------------------------------------------


def test_every_country_has_an_outlook_region_with_a_row_in_the_outlook() -> None:
    """The concordance covers the country list, and every region and named row is in Table 2.2."""
    regions = load_outlook_regions()
    outlook_rows = set(pd.read_csv(GROWTH_OUTLOOK, comment="#")["outlook_row"])

    assert set(regions["iso3"]) == set(load_country_regions())
    assert set(regions["iea_region"]) <= outlook_rows
    assert set(regions["iea_named_row"]) - {""} <= outlook_rows


def test_the_committed_economy_table_runs_to_2100_with_a_status_on_every_row() -> None:
    """The fallback walks from a fresh clone: every country-year has a status and a tier."""
    table = pd.read_csv(ECONOMY_TABLE, comment="#")

    assert list(table.columns) == LEDGER_COLUMNS
    assert table["year"].max() == 2100
    assert set(table["status"]) <= {"ready", "provisional", "placeholder"}
    assert set(table["tier"]) <= {"committed", "read off"}


def test_a_block_is_shared_by_its_members_2011_gdp() -> None:
    """Shares follow GDP; a member with no figure has no weight; a whole block is left alone."""
    countries = pd.DataFrame(
        [("AAA", 2011, "GDP", 30.0), ("BBB", 2011, "GDP", 10.0), ("AAA", 2025, "GDP", 1.0), ("DDD", 2011, "GDP", 5.0)],
        columns=["country", "year", "variable", "value"],
    )
    members = pd.DataFrame({"iso3": ["AAA", "BBB", "CCC", "DDD"], "exiobase_region": ["W1", "W1", "W1", "W2"]})
    regions = {"AAA": "North", "BBB": "South", "CCC": "South", "DDD": "South"}

    assert block_shares(countries, members, regions) == {"W1": {"North": 0.75, "South": 0.25}}
