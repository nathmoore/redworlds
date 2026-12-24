"""Tests for the sensitivity report (src/redworlds/jobs/sensitivity.py).

The tables are tested on made-up numbers, and the settings on the committed ledgers. No world is solved.
"""

import pandas as pd
import pytest

from redworlds.jobs.electricity_forward import CENTRAL, SOLAR, WIND, forward_rule, load_forward_ledger
from redworlds.jobs.sensitivity import (
    EXPERIENCE_BAND,
    EXPERIENCE_EXPONENT,
    FOSSIL_MEETS_IT,
    NEED_MOVERS,
    PLANNED,
    WORLD,
    capture_removal_rows,
    data_centres_moved,
    fusion_moved,
    most_added_in_a_year,
    outside_view,
    region_table,
    settings,
    shifted_learning,
    solar_wind_moved,
    variants,
    with_change,
    world_table,
)
from redworlds.jobs.technology_recipes import load_technology_costs
from redworlds.jobs.walk_baseline import load_walk_inputs


def _rows(assumption: str, case: str, world_2050: float, met_by: str = "-") -> list[dict]:
    return [
        {"assumption": assumption, "case": case, "met_by": met_by, "year": year, "region": region, "co2_gt": value}
        for year, scale in ((2040, 1.0), (2050, 1.0), (2100, 2.0))
        for region, value in (("North", world_2050 * scale), (WORLD, world_2050 * scale))
    ]


WALKED = with_change(
    pd.DataFrame(
        _rows(CENTRAL, CENTRAL, 30.0)
        + _rows("Small", "low", 29.0)
        + _rows("Small", "high", 31.0)
        + _rows("Large", "low", 35.0)
        + _rows("Large", "high", 25.0)
    )
)


def test_change_is_measured_from_the_central_walk() -> None:
    """The central walk changes by nothing; a low case at 35 against 30 is 5 up, and 10 up where all is doubled."""
    assert WALKED[WALKED["assumption"] == CENTRAL]["change_gt"].eq(0.0).all()
    low = WALKED[(WALKED["assumption"] == "Large") & (WALKED["case"] == "low") & (WALKED["region"] == WORLD)]
    assert low.set_index("year")["change_gt"].to_dict() == {2040: 5.0, 2050: 5.0, 2100: 10.0}


def test_world_table_puts_the_largest_first() -> None:
    """Assumptions are ranked by their larger effect in 2050, whichever way it goes."""
    table = world_table(WALKED)

    assert [name for name, _ in table.index] == ["Large", "Small"]
    assert table.loc[("Large", "-"), (2050, "high")] == pytest.approx(-5.0)


def test_region_table_leaves_out_the_world_and_the_central_walk() -> None:
    """One column a region, one row an assumption and case."""
    table = region_table(WALKED, 2050)

    assert list(table.columns) == ["North"]
    assert len(table) == 4


def test_every_need_mover_is_run_both_ways() -> None:
    """Six rows of each: low and high, met by fossil plants and by a planned grid."""
    found = [(v.assumption, v.case, v.met_by) for v in variants() if v.assumption in NEED_MOVERS]

    assert len(found) == len(set(found)) == len(NEED_MOVERS) * 2 * 2
    assert {met_by for _, _, met_by in found} == {FOSSIL_MEETS_IT, PLANNED}


def test_each_mover_moves_its_own_dial_only() -> None:
    """Storage and the ceiling move without the speed; fusion and data centres leave solar and wind where they were."""
    inputs = load_walk_inputs()
    rule = forward_rule(load_forward_ledger())

    _, storage = solar_wind_moved(inputs, rule, "low", ("ceiling", "battery_hours"))
    assert (storage.ceiling, storage.rate, max(storage.battery_hours.values())) == (0.60, rule.rate, 0.9)
    _, speed = solar_wind_moved(inputs, rule, "low", ("rate", "own_pace"))
    assert (speed.rate, speed.own_pace, speed.ceiling) == (0.10, 0.0, rule.ceiling)
    _, fusion = fusion_moved(inputs, rule, "high")
    assert (fusion.fusion.gw_2100, fusion.ceiling, fusion.data_centres) == (350.0, rule.ceiling, rule.data_centres)
    _, centres = data_centres_moved(inputs, rule, "high")
    assert (centres.data_centres.ceiling, centres.fusion) == (0.12, rule.fusion)


def test_a_need_nobody_planned_for_is_met_by_fossil_plants() -> None:
    """High data centres raise fossil generation; planned for, clean supply takes most of the rise."""
    inputs = load_walk_inputs()
    central, _ = settings(None, inputs)
    high = {v.met_by: v for v in variants() if v.assumption == "Data centres" and v.case == "high"}

    def solar_wind_2100(ahead) -> float:
        rows = ahead.generation[(ahead.generation["year"] == 2100) & ahead.generation["variable"].isin([SOLAR, WIND])]
        return float(rows["value"].sum())

    surprised, _ = settings(high[FOSSIL_MEETS_IT], inputs)
    planned, _ = settings(high[PLANNED], inputs)
    assert solar_wind_2100(surprised) == pytest.approx(solar_wind_2100(central))
    assert solar_wind_2100(planned) > solar_wind_2100(central)


def test_learning_moves_by_its_published_band() -> None:
    """Each exponent moves by its error and nothing else in the table does."""
    costs = load_technology_costs()
    high = shifted_learning(costs, "high")
    moved = costs["value"].ne(high["value"]) & costs["value"].notna()

    assert set(costs[moved]["variable"]) == {EXPERIENCE_EXPONENT}
    assert (high["value"] - costs["value"])[moved].sum() == pytest.approx(sum(EXPERIENCE_BAND.values()))
    with pytest.raises(ValueError, match="low"):
        shifted_learning(costs, CENTRAL)


def test_capture_and_removal_change_nothing_by_2050_and_high_lowers_2100() -> None:
    """High capture is 1.8 Gt against 0.47 in 2100, so CO2 is 1.33 lower."""
    rows = capture_removal_rows(pd.Series({2050: 30.0, 2100: 30.0}))
    capture = rows[(rows["assumption"] == "Capture at plants") & (rows["case"] == "high")].set_index("year")

    assert capture.loc[2050, "change_gt"] == pytest.approx(0.0)
    assert capture.loc[2100, "change_gt"] == pytest.approx(-1.33)


def test_most_added_in_a_year_reads_one_span() -> None:
    """The largest step up inside the span, not outside it."""
    assert most_added_in_a_year(pd.Series({2020: 0.0, 2021: 5.0, 2022: 6.0, 2023: 30.0}), 2020, 2022) == 5.0


def test_outside_view_covers_the_record_and_each_path() -> None:
    """Solar and wind have grown every year on record, and the high path asks for more than the low."""
    table = outside_view()

    assert (table["most in a year on record"] > 0.0).all()
    solar_wind = table.loc["Solar and wind"]
    assert solar_wind["high path, to 2050"] > solar_wind["low path, to 2050"]
