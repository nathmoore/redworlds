"""Tests for the scoreboard job (src/redworlds/jobs/scoreboard.py).

Everything runs on a tiny made-up curve; no walk output or download is needed.
"""

import pandas as pd
import pytest

from redworlds.jobs.scoreboard import (
    COMPARISON_COLUMNS,
    COMPARISON_CSV,
    annual_rate,
    band_lines,
    cumulative_co2_gt,
    growth_lines,
    iea_gdp_rate,
    intensity_rate,
    load_comparison,
    load_walk_curve,
    path_table,
    run_line,
    run_lines,
    scoreboard_report,
    warming_co2_only,
    world_totals,
    yearly_curve,
)

CURVE = pd.DataFrame(
    {
        "run": ["walk", "walk", "walk", "walk", "walk", "walk", "without_x", "walk"],
        "year": [2019, 2025, 2030, 2035, 2050, 2100, 2030, 2030],
        "region": ["World", "World", "World", "World", "World", "World", "World", "North"],
        "co2_gt": [38.0, 40.0, 30.0, 25.0, 10.0, 0.0, 99.0, 5.0],
    }
)

FALLBACK = pd.DataFrame(
    {
        "run": ["walk_fallback_gdp"] * 4,
        "year": [2025, 2030, 2050, 2100],
        "region": ["World"] * 4,
        "co2_gt": [40.0, 41.0, 50.0, 60.0],
    }
)

GROWTH = FALLBACK.assign(run="growth_only", co2_gt=[47.0, 55.0, 84.0, 155.0])

# Two regions; world GDP doubles 2030-2050 and again 2050-2100, population is 4 then 5 billion.
ECONOMY = pd.DataFrame(
    [
        {"region": region, "year": year, "variable": variable, "value": value}
        for region in ("North", "South")
        for year, gdp, people in (
            (2025, 40.0, 2.0e9),
            (2030, 50.0, 2.0e9),
            (2035, 60.0, 2.1e9),
            (2050, 100.0, 2.4e9),
            (2100, 200.0, 2.5e9),
        )
        for variable, value in (("GDP", gdp), ("Population", people))
    ]
)

RECORD = {
    "steps": ["economy_size"],
    "runs": {
        "walk": {"stamp": "aaa111", "gdp_source": "OECD EO117 BAU1 (fetched)"},
        "walk_fallback_gdp": {"stamp": "bbb222", "gdp_source": "IEA WEO 2025 Table 2.2 (fallback)"},
    },
}

COMPARISON = pd.DataFrame(
    {
        "scenario": ["CMIP7 Medium", "CMIP7 Medium", "IEA CPS 2025"],
        "variable": ["co2_fossil_industrial", "co2_fossil_industrial", "co2_energy_related"],
        "region": ["World"] * 3,
        "year": [2030, 2030, 2035],
        "value": [39.0, 38.0, 39.0],
        "series": ["harmonised", "native", None],
    }
)


def test_yearly_curve_interpolates_world_walk_only() -> None:
    """Linear between snapshots, for the world and the named run only."""
    yearly = yearly_curve(CURVE)

    assert yearly.loc[2025] == pytest.approx(40.0)
    assert yearly.loc[2027] == pytest.approx(36.0)
    assert yearly.loc[2030] == pytest.approx(30.0)
    assert yearly.loc[2040] == pytest.approx(20.0)
    assert yearly_curve(CURVE, run="without_x").loc[2030] == pytest.approx(99.0)
    assert yearly_curve(CURVE, region="North").loc[2030] == pytest.approx(5.0)


def test_yearly_curve_names_a_missing_run() -> None:
    """Asking for a run the file does not hold is a clear error."""
    with pytest.raises(ValueError, match="nothing"):
        yearly_curve(CURVE, run="nothing")


def test_cumulative_counts_both_end_years() -> None:
    """2025 to 2027 on the 40, 38, 36 slope is 114 Gt."""
    yearly = yearly_curve(CURVE)

    assert cumulative_co2_gt(yearly, 2025, 2027) == pytest.approx(40.0 + 38.0 + 36.0)
    with pytest.raises(ValueError):
        cumulative_co2_gt(yearly, 2010, 2027)


def test_warming_rule_gives_medium_about_one_point_two_six_plus_one_point_one_nine() -> None:
    """Medium's 2,646 Gt adds 1.19 C to 1.27 C in 2023."""
    warming = warming_co2_only(2646.0)

    assert warming - 1.27 == pytest.approx(1.19, abs=0.005)
    assert warming == pytest.approx(2.46, abs=0.01)
    assert warming_co2_only(0.0) == pytest.approx(1.27)


def test_intensity_rate_is_a_percentage_and_negative_for_a_fall() -> None:
    """CO2 flat while GDP grows 1.7% a year is a fall of about 1.7% a year."""
    flat_co2_rate = intensity_rate(10.0, 10.0, 100.0, 100.0 * 1.017**50, 50)
    assert flat_co2_rate == pytest.approx(-1.67, abs=0.01)
    assert intensity_rate(10.0, 5.0, 100.0, 100.0, 10) == pytest.approx(-6.70, abs=0.01)
    assert intensity_rate(10.0, 10.0, 100.0, 100.0, 10) == pytest.approx(0.0)


def test_path_table_puts_the_walk_beside_medium_and_the_iea() -> None:
    """One row per year and quantity, with missing comparison figures left empty."""
    table = path_table(CURVE, COMPARISON).set_index(["year", "quantity"])
    row_2030 = table.loc[2030].iloc[0]
    iea_2035 = table.loc[2035].iloc[0]

    assert row_2030["walk"] == pytest.approx(30.0)
    assert row_2030["medium_harmonised"] == pytest.approx(39.0)
    assert row_2030["medium_native"] == pytest.approx(38.0)
    assert pd.isna(row_2030["medium_low"])
    assert iea_2035["walk"] == pytest.approx(25.0)
    assert iea_2035["iea_cps"] == pytest.approx(39.0)
    assert len(table) == 6
    assert any("total 2024-2100" in quantity for _, quantity in table.index)


def test_report_has_six_sections_and_labels_the_iea_boundary() -> None:
    """Section 2 is printed, the other five say they are not built yet."""
    report = scoreboard_report(pd.concat([CURVE, FALLBACK, GROWTH]), load_comparison(), ECONOMY, RECORD)

    assert "2. The path" in report
    assert report.count("not built yet (task 8)") == 5
    assert "energy-related CO2" in report
    assert "CO2-only warming" in report
    assert "purchasing power parity" in report
    assert "aaa111" in report and "bbb222" in report
    assert "walk_fallback_gdp (committed fallback GDP)" in report
    assert "Run growth_only (growth alone" in report and "2030 55.0, 2050 84.0, 2100 155.0" in report


def test_world_totals_sum_the_regions() -> None:
    """World GDP and population are the sums over the game regions."""
    assert world_totals(ECONOMY, "GDP")[2050] == pytest.approx(200.0)
    assert world_totals(ECONOMY, "Population")[2100] == pytest.approx(5.0e9)


def test_growth_lines_compare_growth_not_levels() -> None:
    """Factors and rates beside Medium's, rates beside the IEA's, population in billions."""
    comparison = load_comparison()
    lines = "\n".join(growth_lines(ECONOMY, comparison))

    assert "2030-2050: walk x2.00 (3.53% a year); Medium x1.63" in lines
    assert "2050-2100: walk x2.00 (1.40% a year); Medium x2.30" in lines
    assert "2025-2035: walk 4.14% a year; IEA CPS 3.0% a year (2024-35)" in lines
    assert "2035-2050: walk" in lines and "IEA CPS 2.4% a year (2035-50)" in lines
    assert "2050 walk 4.80, Medium 9.65, IEA 9.57" in lines
    assert "market exchange rates" in lines
    assert annual_rate(100.0, 200.0, 50) == pytest.approx(1.396, abs=0.001)


def test_iea_rate_is_chosen_by_its_period() -> None:
    """The table has two IEA rates dated 2050; the period picks the right one."""
    comparison = load_comparison()

    assert iea_gdp_rate(comparison, "2035-50") == pytest.approx(2.4)
    assert iea_gdp_rate(comparison, "2024-50") == pytest.approx(2.6)


def test_band_line_gives_the_walks_rate_of_fall_after_2050() -> None:
    """CO2 halving while world GDP doubles over fifty years is a fall of 2.73% a year."""
    curve = pd.DataFrame({"run": ["walk"] * 2, "year": [2050, 2100], "region": ["World"] * 2, "co2_gt": [20.0, 10.0]})
    lines = band_lines(curve, ECONOMY, load_comparison())

    assert "band -1.85% to -1.4% a year" in lines[0]
    assert "walk: -2.73% a year" in lines[1]


def test_run_lines_and_the_other_runs_line() -> None:
    """Each run's stamp and GDP source; another run's world CO2 at 2030, 2050 and 2100."""
    runs = run_lines(RECORD)

    assert runs[0] == "  Run walk: stamp aaa111, GDP after 2025 from OECD EO117 BAU1 (fetched)"
    assert "bbb222" in runs[1]
    assert run_line(FALLBACK, "walk_fallback_gdp").endswith("2030 41.0, 2050 50.0, 2100 60.0")


def test_missing_curve_file_gives_a_clear_message(tmp_path) -> None:
    """No walk output yet: the message says what to run."""
    with pytest.raises(SystemExit, match="walk"):
        load_walk_curve(tmp_path)


def test_committed_comparison_loads_with_a_source_and_licence_on_every_row() -> None:
    """The hand-entered table has its columns and every figure says where it is from."""
    comparison = load_comparison(COMPARISON_CSV)

    assert list(comparison.columns) == list(COMPARISON_COLUMNS)
    assert len(comparison) > 0
    assert comparison["source"].notna().all()
    assert comparison["licence"].notna().all()
    assert comparison["value"].notna().all()
    iea = comparison[comparison["scenario"] == "IEA CPS 2025"]
    assert iea["note"].str.contains("re-read after the 2026 outlook of 19 November 2026").all()
    medium_emissions = comparison[
        (comparison["scenario"] == "CMIP7 Medium") & comparison["variable"].str.startswith("co2_fossil")
    ]
    assert medium_emissions["series"].isin(["harmonised", "native"]).all()
