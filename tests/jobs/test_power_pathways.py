"""Tests for the report of the electricity rule's mix (src/redworlds/jobs/power_pathways.py)."""

import pandas as pd
import pytest

from redworlds.jobs.electricity_forward import COAL, GAS, HYDRO, SOLAR, WIND, forward_rule, load_forward_ledger
from redworlds.jobs.power_pathways import (
    OTHER_CLEAN,
    TOTAL,
    case_generation,
    ceiling_table,
    load_pathways,
    mix_table,
    pace_table,
    pathway_rule,
)
from redworlds.jobs.technology_recipes import WORLD
from redworlds.jobs.walk_baseline import load_walk_inputs


def test_the_mix_groups_sources_and_the_world_is_weighted_by_generation() -> None:
    rows = [
        ("North", SOLAR, 20.0),
        ("North", WIND, 20.0),
        ("North", COAL, 60.0),
        ("South", HYDRO, 100.0),
        ("South", GAS, 180.0),
        ("South", "Electricity by Geothermal", 20.0),
    ]
    generation = pd.DataFrame(rows, columns=["region", "variable", "value"]).assign(year=2050)

    mix = mix_table(generation, (2050,))

    assert mix.loc[(2050, "North"), "Solar and wind"] == pytest.approx(0.4)
    assert mix.loc[(2050, "South"), OTHER_CLEAN] == pytest.approx(20.0 / 300.0)
    assert mix.loc[(2050, WORLD), "Fossil"] == pytest.approx(240.0 / 400.0)
    assert mix.loc[(2050, WORLD), TOTAL] == pytest.approx(400.0)
    assert mix.index[-1] == (2050, WORLD)


def test_the_ceiling_table_names_the_hours_of_battery_behind_it() -> None:
    rule = forward_rule(load_forward_ledger(), usable={WORLD: {0.0: 0.5, 4.0: 0.9}})

    table = ceiling_table(rule, [WORLD], (2050, 2100))

    assert table.loc["Battery hours"].tolist() == [1.8, 4.0]
    assert table.loc[WORLD].tolist() == pytest.approx([0.68, 0.9])


def test_the_pace_used_sits_halfway_and_a_faster_one_leaves_less_fossil() -> None:
    """Every region's speed is the mean of the shared one and its own, and so its fossil share lies between theirs."""
    table = pace_table(load_walk_inputs(), forward_rule(load_forward_ledger()))
    regions = table.drop(WORLD)
    speed, fossil = regions["speed"], table["fossil 2050"]

    assert speed["shared"].tolist() == pytest.approx([0.12] * 7)
    assert speed["used"].tolist() == pytest.approx(((speed["shared"] + speed["own"]) / 2.0).tolist())
    assert (fossil["own"] < fossil["used"]).all()
    assert (fossil["used"] < fossil["shared"]).all()


def test_the_first_pathway_is_the_rule_the_walk_uses() -> None:
    ledger = load_forward_ledger()

    assert pathway_rule(ledger, load_pathways().iloc[0]) == forward_rule(ledger)


def test_each_pathway_moves_what_its_name_says() -> None:
    """Fossil power in 2050: least with fast storage, most where gas stays, and more nuclear where that is the point."""
    inputs, ledger, pathways = load_walk_inputs(), load_forward_ledger(), load_pathways()
    mixes = {
        name: mix_table(case_generation(inputs, pathway_rule(ledger, pathways.loc[name])), (2050,)).loc[(2050, WORLD)]
        for name in pathways.index
    }
    fossil = {name: mix["Fossil"] for name, mix in mixes.items()}

    assert len(pathways) >= 4
    assert min(fossil, key=lambda name: fossil[name]) == "Fast storage"
    assert max(fossil, key=lambda name: fossil[name]) == "Gas stays"
    assert fossil["Keeps climbing"] < fossil["Frozen policy"]
    assert mixes["Nuclear-heavy"]["Nuclear"] > 1.3 * mixes["Keeps climbing"]["Nuclear"]
