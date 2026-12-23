"""Tests for the scoreboard job (src/redworlds/jobs/scoreboard.py).

Everything runs on a tiny made-up curve; no walk output or download is needed.
"""

import pandas as pd
import pytest

from redworlds.jobs.scoreboard import (
    COMPARISON_COLUMNS,
    COMPARISON_CSV,
    MEDIUM_REGIONS_CSV,
    PLACEHOLDER_STEPS,
    annual_rate,
    band_lines,
    changed_lines,
    crude_lines,
    cumulative_co2_gt,
    growth_lines,
    iea_gdp_rate,
    intensity_rate,
    kwh_per_person_day,
    load_comparison,
    load_medium_regions,
    load_walk_curve,
    load_walk_table,
    materials_lines,
    past_lines,
    past_table,
    path_table,
    physical_lines,
    placeholder_share,
    regions_lines,
    run_line,
    run_lines,
    scoreboard_report,
    step_weights,
    total_fall,
    verdict,
    warming_co2_only,
    weights_lines,
    world_totals,
    yearly_curve,
)
from redworlds.jobs.sector_groups import INDUSTRY, POWER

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


# The walk in 2023 and the record, in a world of two regions. Record in Mt, walk in Gt.
WALK_SECTORS = pd.DataFrame(
    {
        "run": ["walk"] * 5 + ["walk_fallback_gdp"],
        "year": [2023] * 5 + [2023],
        "region": ["North", "North", "South", "South", "Tiny", "North"],
        "sector": [POWER, INDUSTRY, POWER, INDUSTRY, POWER, POWER],
        "co2_gt": [4.0, 2.0, 3.0, 0.9, 0.2, 99.0],
    }
)
SECTOR_RECORD = pd.DataFrame(
    [
        ("North", "Power and heat", 2023, 4000.0),
        ("North", "Industry, fuel use", 2023, 1000.0),
        ("North", "Industry, processes", 2023, 1000.0),
        ("South", "Power and heat", 2023, 3000.0),
        ("South", "Industry, fuel use", 2023, 1000.0),
        ("Tiny", "Power and heat", 2023, 100.0),
        ("World", "International shipping", 2023, 800.0),
        ("North", "Power and heat", 2011, 1.0),
    ],
    columns=["region", "sector_group", "year", "co2_mt"],
)

# walk_x at 2050 and 2100: each without_ run is the walk plus the step's weight (the walk is 10 then 5).
LEAVE_ONE_OUT = pd.DataFrame(
    [
        {"run": f"without_{step}", "year": year, "region": "World", "co2_gt": base + weight}
        for step, weights in {
            "economy_size": (-20.0, -5.0),
            "spending_mix": (1.0, 1.0),
            "electricity_mix": (5.0, 4.0),
            "electricity_use": (10.0, 6.0),
            "crude_intensity": (2.0, 3.0),
        }.items()
        for year, base, weight in ((2050, 10.0, weights[0]), (2100, 0.0, weights[1]))
    ]
)

ELECTRICITY = pd.DataFrame(
    {
        "run": ["walk"] * 6,
        "year": [2011, 2011, 2011, 2025, 2025, 2025],
        "region": ["North", "South", "World", "North", "South", "World"],
        "twh": [365.0, 730.0, 1095.0, 730.0, 730.0, 1460.0],
    }
)

MEDIUM_REGIONS = pd.DataFrame(
    {
        "region": ["North", "North", "South"],
        "year": [2025, 2050, 2050],
        "co2_gt": [4.0, 2.5, 3.5],
        "line_up": ["clean", "clean", "not clean"],
        "r10_pieces": ["N", "N", "S"],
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


def test_report_has_seven_sections_and_labels_the_iea_boundary() -> None:
    """Every section is printed; the ones whose files are missing say so plainly."""
    report = scoreboard_report(
        pd.concat([CURVE, FALLBACK, GROWTH]), load_comparison(), ECONOMY, RECORD, sector_record=SECTOR_RECORD
    )

    for heading in (
        "1. The past",
        "2. The path",
        "3. The regions",
        "4. Each step's weight",
        "5. How much is still crude",
    ):
        assert heading in report
    assert "6. What changed since the last scoreboard" in report and "7. The physical check" in report
    assert "not built yet" not in report
    assert report.count("just walk-baseline") >= 3
    assert "energy-related CO2" in report
    assert "CO2-only warming" in report
    assert "purchasing power parity" in report
    assert "aaa111" in report and "bbb222" in report
    assert "walk_fallback_gdp (committed fallback GDP)" in report
    assert "Run growth_only (growth alone" in report and "2030 55.0, 2050 84.0, 2100 155.0" in report


def test_report_with_every_input_prints_the_filled_sections() -> None:
    """Given the sector, electricity and Medium files, sections 1, 3 and 7 print figures."""
    report = scoreboard_report(
        pd.concat([CURVE, FALLBACK, GROWTH, LEAVE_ONE_OUT]),
        load_comparison(),
        ECONOMY,
        RECORD,
        walk_sectors=WALK_SECTORS,
        sector_record=SECTOR_RECORD,
        electricity=ELECTRICITY[ELECTRICITY["year"] == 2025],
        medium_regions=MEDIUM_REGIONS,
    )

    assert "World: walk 10.10, record 10.10" in report
    assert "Medium 4.00" in report
    assert "MacKay" in report
    assert "electricity_use: 2050 +10.0" in report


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


def test_materials_lines_give_kg_per_person_and_world_tonnes_beside_medium() -> None:
    """400 Mt over 2 billion people is 200 kg each; world tonnes sit beside Medium's committed figure."""
    index = pd.MultiIndex.from_product([["North", "South"], ["steel", "cement"]], names=["region", "material"])
    tonnes = pd.DataFrame(400.0, index=index, columns=[2025, 2030, 2050, 2100])

    text = "\n".join(materials_lines(tonnes, ECONOMY, load_comparison(), years=(2025, 2100)))

    assert "Steel made" in text and "Cement made" in text
    assert "North: 2025 200, 2100 160" in text
    assert "World: 2025 200, 2100 160" in text
    assert "2050 walk 800, Medium 2,478" in text
    assert "2050 walk 800, Medium 4,586" in text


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


def test_verdict_passes_within_the_mark_and_has_a_look_again_band_when_given_one() -> None:
    """Inside the mark passes either way; the band applies only where it is asked for."""
    assert verdict(-9.0, 10.0, 15.0) == "pass"
    assert verdict(12.0, 10.0, 15.0) == "look again"
    assert verdict(16.0, 10.0, 15.0) == "fail"
    assert verdict(12.0, 10.0) == "fail"


def test_past_table_gates_the_world_the_groups_and_the_large_regions() -> None:
    """Walk 10.1 against a record of 10.0 passes; Tiny holds 1% of the record and is only reported."""
    table = past_table(WALK_SECTORS, SECTOR_RECORD).set_index(["level", "name"])

    world = table.loc[("world", "World")]
    assert world["walk_gt"] == pytest.approx(10.1) and world["record_gt"] == pytest.approx(10.1)
    assert world["verdict"] == "pass" and world["mark_pct"] == 10.0
    assert table.loc[("group", POWER), "difference_pct"] == pytest.approx((7.2 / 7.1 - 1) * 100)
    assert table.loc[("group", INDUSTRY), "mark_pct"] == 20.0
    assert table.loc[("group", INDUSTRY), "verdict"] == "pass"
    assert table.loc[("region", "North"), "mark_pct"] == 25.0
    assert table.loc[("region", "South"), "verdict"] == "pass"
    assert table.loc[("region", "Tiny"), "verdict"] == "reported"
    assert pd.isna(table.loc[("region", "Tiny"), "mark_pct"])


def test_past_table_leaves_the_international_rows_out_of_the_record_world() -> None:
    """Shipping is in the record only for the world and is not part of its total."""
    table = past_table(WALK_SECTORS, SECTOR_RECORD).set_index(["level", "name"])

    assert table.loc[("world", "World"), "record_gt"] == pytest.approx(10.1)


def test_past_lines_say_where_the_files_are_missing_and_name_the_marks() -> None:
    """No sector file: one plain line. With it: the world, the groups and the regions."""
    missing = past_lines(None, SECTOR_RECORD)
    lines = "\n".join(past_lines(WALK_SECTORS, SECTOR_RECORD))

    assert len(missing) == 2 and "just walk-baseline" in missing[1]
    assert "proposal (plan 03, R18), not decided (Q2)" in lines
    assert "excludes international aviation and shipping" in lines
    assert "Tiny: walk 0.20, record 0.10" in lines and "reported" in lines


def test_regions_lines_print_medium_and_whether_the_region_lines_up() -> None:
    """Medium's figure and the line-up beside each region; a missing year is a dash."""
    curve = pd.DataFrame(
        {
            "run": ["walk"] * 4,
            "year": [2025, 2050, 2025, 2050],
            "region": ["North", "North", "South", "South"],
            "co2_gt": [4.5, 2.0, 3.0, 3.2],
        }
    )

    lines = "\n".join(regions_lines(curve, MEDIUM_REGIONS))

    assert (
        "North (line up: clean): 2025 walk 4.50, Medium 4.00; 2050 walk 2.00, Medium 2.50; 2100 walk -, Medium -"
        in lines
    )
    assert "South (line up: not clean): 2025 walk 3.00, Medium -; 2050 walk 3.20, Medium 3.50" in lines


def test_regions_lines_without_the_medium_file_say_it_is_not_committed() -> None:
    """The walk's figures are still printed, with the one explanatory line."""
    curve = pd.DataFrame({"run": ["walk"], "year": [2050], "region": ["North"], "co2_gt": [2.0]})

    lines = regions_lines(curve, None)

    assert "not committed (plan 03, Q21)" in lines[1]
    assert "data/research/medium_regions.csv" in lines[1]
    assert lines[2].startswith("  North: 2025 walk -; 2050 walk 2.00")


def test_medium_regions_file_is_optional_and_skips_comment_lines(tmp_path) -> None:
    """Absent file is None; a file with # lines loads; a file missing columns is refused."""
    path = tmp_path / "medium.csv"
    assert load_medium_regions(path) is None
    path.write_text("region,year,co2_gt,line_up,r10_pieces\n# a comment\nNorth,2050,2.5,clean,N\n")
    loaded = load_medium_regions(path)
    assert loaded is not None and len(loaded) == 1
    path.write_text("region,year\nNorth,2050\n")
    with pytest.raises(SystemExit, match="missing the columns"):
        load_medium_regions(path)
    assert MEDIUM_REGIONS_CSV.name == "medium_regions.csv"


def test_step_weights_are_the_leave_one_out_run_minus_the_walk() -> None:
    """Positive means the step lowers CO2; a step missing from the curve is NaN."""
    curve = pd.concat([_walk_at_2050_and_2100(), LEAVE_ONE_OUT])
    weights = step_weights(curve).set_index(["step", "year"])["weight_gt"]

    assert weights[("electricity_use", 2050)] == pytest.approx(10.0)
    assert weights[("economy_size", 2100)] == pytest.approx(-5.0)
    assert step_weights(_walk_at_2050_and_2100())["weight_gt"].isna().all()


def _walk_at_2050_and_2100() -> pd.DataFrame:
    """World walk at 10 and 0, growth_only at 40 and 20."""
    return pd.DataFrame(
        {
            "run": ["walk", "walk", "growth_only", "growth_only"],
            "year": [2050, 2100, 2050, 2100],
            "region": ["World"] * 4,
            "co2_gt": [10.0, 0.0, 40.0, 20.0],
        }
    )


def test_total_fall_is_growth_only_minus_walk() -> None:
    """40 - 10 at 2050 and 20 - 0 at 2100."""
    curve = _walk_at_2050_and_2100()

    assert total_fall(curve, 2050) == pytest.approx(30.0)
    assert total_fall(curve, 2100) == pytest.approx(20.0)


def test_weights_lines_show_each_step_the_sum_and_the_total_fall() -> None:
    """The five weights, their sum and the fall differ by the interaction, which the report says."""
    curve = pd.concat([_walk_at_2050_and_2100(), LEAVE_ONE_OUT])

    lines = "\n".join(weights_lines(curve))

    assert "electricity_use: 2050 +10.0, 2100 +6.0" in lines
    assert "Sum of the steps: 2050 -2.0, 2100 +9.0" in lines
    assert "Total fall (growth only minus walk): 2050 +30.0, 2100 +20.0" in lines
    assert "not in the curve" not in lines


def test_weights_and_crude_lines_without_the_runs_say_to_run_the_walk() -> None:
    """A curve from before the leave-one-out runs gives one plain line."""
    curve = _walk_at_2050_and_2100()

    assert "just walk-baseline" in weights_lines(curve)[1]
    assert "just walk-baseline" in crude_lines(curve)[1]


def test_placeholder_share_is_the_placeholder_steps_weight_over_the_total_fall() -> None:
    """Crude intensity (2) and electricity use (10) of a 30 Gt fall at 2050: 12 over 30."""
    curve = pd.concat([_walk_at_2050_and_2100(), LEAVE_ONE_OUT])

    assert PLACEHOLDER_STEPS == ("crude_intensity", "electricity_use")
    assert placeholder_share(curve, 2050) == pytest.approx(12.0 / 30.0)
    assert placeholder_share(curve, 2100) == pytest.approx(9.0 / 20.0)


def test_crude_lines_label_the_electricity_mix_on_its_own_line() -> None:
    """The mix is shown with its named assumption and its placeholder rules."""
    curve = pd.concat([_walk_at_2050_and_2100(), LEAVE_ONE_OUT])

    lines = "\n".join(crude_lines(curve))

    assert "2050: total fall 30.0 Gt" in lines and "40%" in lines
    assert "electricity_mix +5.0 Gt: named assumption (the solar and wind ceiling)" in lines
    assert "placeholder rules for hydro and the fossil split" in lines


def test_changed_lines_point_at_the_plan() -> None:
    """Section 6 is one line naming where it is written."""
    lines = changed_lines()

    assert len(lines) == 1 and "docs/plans/03-baseline-walk.md" in lines[0]


def test_kwh_per_person_day_is_twh_over_people_and_days() -> None:
    """365 TWh among 2 billion people is 0.5 kWh each a day; the world uses the regions' summed people."""
    table = kwh_per_person_day(ELECTRICITY, ECONOMY, (2025,)).set_index("region")

    assert table.loc["North", "kwh_per_person_day"] == pytest.approx(730e9 / (2.0e9 * 365))
    assert table.loc["World", "people"] == pytest.approx(4.0e9)
    assert table.loc["World", "kwh_per_person_day"] == pytest.approx(1460e9 / (4.0e9 * 365))


def test_physical_lines_set_the_figures_beside_mackay_and_flag_the_forward_rule() -> None:
    """Regions then the world, MacKay's 18 and 48, and the note that after 2025 it is an estimate."""
    lines = "\n".join(physical_lines(ELECTRICITY, ECONOMY, (2025,)))

    assert "North: 2025 1.0" in lines and "World: 2025 1.0" in lines
    assert "Britain's electricity 18" in lines and "electrified Britain 48" in lines
    assert "after 2025 it is the forward rule's estimate" in lines
    assert "just walk-baseline" in physical_lines(None, ECONOMY)[1]


def test_walk_extra_files_are_none_when_absent_and_read_when_present(tmp_path) -> None:
    """The scoreboard asks for the file; a missing one is None, not an error."""
    assert load_walk_table("walk_sectors.csv", tmp_path) is None
    (tmp_path / "walk_sectors.csv").write_text("run,year\nwalk,2023\n")
    loaded = load_walk_table("walk_sectors.csv", tmp_path)
    assert loaded is not None and len(loaded) == 1
