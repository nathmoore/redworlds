"""Tests for the forward electricity rule's inputs (src/redworlds/jobs/electricity_forward.py).

The arithmetic is tested on a two-region world written by hand; the committed ledger is then
checked for its shape and for the figures it restates. No EXIOBASE download is needed.
"""

import pandas as pd
import pytest

from redworlds.jobs.electricity_forward import (
    CASES,
    HYDRO,
    LEDGER_COLUMNS,
    NUCLEAR,
    SOLAR,
    WIND,
    ForwardRule,
    forward_capacity,
    forward_generation,
    forward_rule,
    load_forward_ledger,
    nuclear_multiplier,
    use_factor,
)
from redworlds.jobs.technology_recipes import WORLD, with_world

COAL = "Electricity by coal"
GAS = "Electricity by gas"
BIOMASS = "Electricity by biomass and waste"
CLASSES = {
    COAL: "fossil",
    GAS: "fossil",
    NUCLEAR: "clean",
    HYDRO: "clean",
    SOLAR: "clean",
    WIND: "clean",
    BIOMASS: "clean",
}

RULE = ForwardRule(
    case="central",
    ceiling=0.75,
    rate=0.12,
    nuclear_multipliers={2025: 1.0, 2035: 1.35, 2050: 1.80},
    use_measured_from=2011,
    use_full_until=2050,
    use_fraction_after=0.5,
)

START_2025 = {
    "North": {COAL: 40.0, GAS: 20.0, NUCLEAR: 10.0, HYDRO: 10.0, SOLAR: 10.0, WIND: 5.0, BIOMASS: 5.0},
    "South": {COAL: 60.0, GAS: 0.0, NUCLEAR: 0.0, HYDRO: 20.0, SOLAR: 15.0, WIND: 0.0, BIOMASS: 5.0},
}
GENERATION = pd.DataFrame(
    [
        {"region": region, "year": 2025, "variable": product, "value": twh}
        for region, mix in START_2025.items()
        for product, twh in mix.items()
    ]
)
ECONOMY = pd.DataFrame(
    [
        {"region": region, "year": year, "variable": variable, "value": value}
        for region in START_2025
        for variable, values in {"GDP": (100.0, 150.0, 300.0), "Population": (10.0, 11.0, 12.0)}.items()
        for year, value in zip((2025, 2050, 2100), values, strict=True)
    ]
)
FACTORS_2025 = {"North": 0.8, "South": 1.1}


def _forward() -> pd.DataFrame:
    return forward_generation(GENERATION, ECONOMY, CLASSES, RULE, FACTORS_2025, last_year=2100)


def test_forward_generation_covers_every_year_and_source_without_negatives() -> None:
    """One row per region, year after 2025 and source; nothing negative."""
    forward = _forward()

    assert sorted(forward["year"].unique()) == list(range(2026, 2101))
    assert len(forward) == 2 * 75 * len(CLASSES)
    assert (forward["value"] >= 0.0).all()


def test_forward_total_is_2025_moved_by_gdp_and_use() -> None:
    """The total is the estimate: 2025 generation times GDP growth times the use path."""
    forward = _forward()
    total_2050 = forward[(forward["region"] == "North") & (forward["year"] == 2050)]["value"].sum()

    assert total_2050 == pytest.approx(100.0 * 1.5 * use_factor(RULE, 0.8, 2050) / 0.8)


def test_forward_shares_follow_the_rule() -> None:
    """Solar and wind keep their 2025 split, hydro follows population, nuclear its multiplier, fossil remains."""
    forward = _forward()
    north = forward[(forward["region"] == "North") & (forward["year"] == 2050)].set_index("variable")["value"]
    south = forward[(forward["region"] == "South") & (forward["year"] == 2100)].set_index("variable")["value"]

    assert north[SOLAR] / north[WIND] == pytest.approx(2.0)
    assert north[NUCLEAR] == pytest.approx(18.0)
    assert north[HYDRO] == pytest.approx(11.0)
    assert north[BIOMASS] == pytest.approx(5.0)
    assert north[COAL] / north[GAS] == pytest.approx(2.0)
    assert south[GAS] == 0.0
    assert south[SOLAR] / south.sum() == pytest.approx(0.75, abs=0.01)


def test_use_factor_runs_at_the_measured_rate_to_2050_then_half() -> None:
    """The yearly log-change over 2011-2025 continues to 2050 and at half of it after."""
    yearly = 0.8 ** (1 / 14)

    assert use_factor(RULE, 0.8, 2025) == pytest.approx(0.8)
    assert use_factor(RULE, 0.8, 2050) == pytest.approx(0.8 * yearly**25)
    assert use_factor(RULE, 0.8, 2060) == pytest.approx(0.8 * yearly**25 * yearly**5)
    with pytest.raises(ValueError, match="starts after"):
        use_factor(RULE, 0.8, 2020)


def test_nuclear_multiplier_is_a_straight_line_then_level() -> None:
    """Between the ledger's years nuclear moves in a straight line; after the last it is level."""
    assert nuclear_multiplier(RULE, 2030) == pytest.approx(1.175)
    assert nuclear_multiplier(RULE, 2100) == pytest.approx(1.80)


def test_forward_capacity_keeps_the_2025_capacity_factor() -> None:
    """Capacity is generation over the region's 2025 output per GW."""
    capacity = with_world(
        pd.DataFrame(
            [
                {"region": "North", "year": 2025, "variable": SOLAR, "value": 10.0 / 8.76 / 0.2},
                {"region": "North", "year": 2025, "variable": WIND, "value": 5.0 / 8.76 / 0.3},
            ]
        )
    )
    forward = _forward()
    north = forward[forward["region"] == "North"]

    capacity_ahead = forward_capacity(GENERATION[GENERATION["region"] == "North"], north, capacity)
    solar_2050 = capacity_ahead[(capacity_ahead["year"] == 2050) & (capacity_ahead["variable"] == SOLAR)]
    generated = north[(north["year"] == 2050) & (north["variable"] == SOLAR)]["value"].iloc[0]

    assert float(solar_2050["value"].iloc[0]) == pytest.approx(generated / 8.76 / 0.2)
    assert WORLD not in set(capacity_ahead["region"])


def test_committed_ledger_has_its_shape_and_its_cases() -> None:
    """The committed ledger has the agreed columns, three ordered ceilings, and the stated figures."""
    ledger = load_forward_ledger()

    assert list(ledger.columns) == LEDGER_COLUMNS
    assert set(ledger["status"]) <= {"ready", "provisional", "placeholder"}
    assert set(ledger["tier"]) <= {"committed", "read off"}
    assert set(ledger["kind"]) <= {"background", "named assumption"}
    assert ledger[["source", "licence"]].notna().all().all()
    rules = [forward_rule(ledger, case) for case in CASES]
    assert [rule.ceiling for rule in rules] == [0.60, 0.75, 0.90]
    central = forward_rule(ledger)
    assert central.rate == pytest.approx(0.12)
    assert central.nuclear_multipliers == {2025: 1.0, 2035: 1.35, 2050: 1.80}
    assert (central.use_measured_from, central.use_full_until, central.use_fraction_after) == (2011, 2050, 0.5)


def test_forward_rule_rejects_an_unknown_case() -> None:
    """Only the three cases exist."""
    with pytest.raises(ValueError, match="unknown case"):
        forward_rule(load_forward_ledger(), "extreme")
