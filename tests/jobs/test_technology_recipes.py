"""Tests for the recipe-building job (src/redworlds/jobs/technology_recipes.py).

The arithmetic is tested on a small hand-written ledger. The committed ledger is then
checked for the properties the job relies on and for the published figures it restates.
"""

import pandas as pd
import pytest

from redworlds.engine.currency import usd_2024_to_eur_2011
from redworlds.engine.technology import cost_per_doubling, experience_exponent
from redworlds.jobs.technology_recipes import (
    WORLD,
    build_recipe,
    build_recipes,
    forward_exponent,
    installed_cost_by_build_year,
    load_capacity,
    load_technology_costs,
    running_cost_in,
    with_world,
)

SOLAR = "Electricity by solar photovoltaic"
WIND = "Electricity by wind"

COSTS = pd.DataFrame(
    [
        ("sun", "installed_cost", None, 2010, 4000.0),
        ("sun", "installed_cost", None, 2020, 1000.0),
        ("sun", "running_cost", None, 2010, 30.0),
        ("sun", "running_cost", None, 2020, 10.0),
        ("sun", "life_years", None, None, 20.0),
        ("sun", "cost_of_capital", None, None, 0.0),
        ("sun", "capital_split", "machinery", None, 0.6),
        ("sun", "capital_split", "construction", None, 0.2),
        ("sun", "running_split", "services", None, 0.5),
    ],
    columns=["technology", "variable", "item", "year", "value"],
)


def _table(values: dict[tuple[str, int], float]) -> pd.DataFrame:
    """Build a region-year table for the one test technology, with world rows."""
    rows = [
        {"region": region, "year": year, "variable": "sun", "value": value} for (region, year), value in values.items()
    ]
    return with_world(pd.DataFrame(rows))


CAPACITY = _table({("North", 2010): 10.0, ("North", 2015): 20.0, ("North", 2020): 40.0, ("South", 2020): 0.1})
GENERATION = _table({("North", 2010): 15.0, ("North", 2015): 30.0, ("North", 2020): 60.0, ("South", 2020): 0.2})


def test_with_world_sums_the_regions() -> None:
    """The world row for a year is the sum of that year's regions."""
    world = CAPACITY[(CAPACITY["region"] == WORLD) & (CAPACITY["year"] == 2020)]

    assert float(world["value"].iloc[0]) == pytest.approx(40.1)


def test_installed_cost_passes_through_both_published_years() -> None:
    """The curve returns each published cost in its own year and lies between them in between."""
    by_year = installed_cost_by_build_year(COSTS, "sun", {2010: 10.0, 2015: 20.0, 2020: 40.0})

    assert by_year[2010] == pytest.approx(usd_2024_to_eur_2011(4000.0))
    assert by_year[2020] == pytest.approx(usd_2024_to_eur_2011(1000.0))
    # Two doublings quarter the cost, so one doubling halves it.
    assert by_year[2015] == pytest.approx(usd_2024_to_eur_2011(2000.0))


def test_installed_cost_after_the_last_published_year_follows_the_stated_rate() -> None:
    """After the last published cost, the ledger's exponent replaces the fitted one, from that cost."""
    capacity = {2010: 10.0, 2015: 20.0, 2020: 40.0, 2025: 80.0}
    with_rate = pd.concat(
        [COSTS, pd.DataFrame([("sun", "experience_exponent", None, None, 0.32)], columns=COSTS.columns)]
    )

    fitted = installed_cost_by_build_year(COSTS, "sun", capacity)
    stated = installed_cost_by_build_year(with_rate, "sun", capacity)

    assert fitted[2025] == pytest.approx(usd_2024_to_eur_2011(500.0))
    assert stated[2025] == pytest.approx(usd_2024_to_eur_2011(1000.0) * 2.0**-0.32)
    for year in (2010, 2015, 2020):
        assert stated[year] == pytest.approx(fitted[year])


def test_running_cost_is_interpolated_and_held_outside_the_published_years() -> None:
    """Between published years the cost moves in a straight line; outside them it is level."""
    assert running_cost_in(COSTS, "sun", 2015) == pytest.approx(usd_2024_to_eur_2011(20.0))
    assert running_cost_in(COSTS, "sun", 2000) == pytest.approx(usd_2024_to_eur_2011(30.0))
    assert running_cost_in(COSTS, "sun", 2030) == pytest.approx(usd_2024_to_eur_2011(10.0))


def test_build_recipe_adds_up_by_hand() -> None:
    """A fleet's recipe is its yearly capital consumption and running cost over its output."""
    recipe = build_recipe(COSTS, CAPACITY, GENERATION, "North", "sun", 2015)

    euro = usd_2024_to_eur_2011(1.0)
    # 10 GW from 2010 in full, 10 GW added in 2015 for half the year, over a 20-year life.
    world_capacity = {2010: 10.0, 2015: 20.0, 2020: 40.1}
    cost_2015 = installed_cost_by_build_year(COSTS, "sun", world_capacity)[2015]
    capital = (10.0 * 4000.0 * euro + 0.5 * 10.0 * cost_2015) / 20
    running = 20.0 * 20.0 * euro
    assert recipe.inputs["machinery"] == pytest.approx(capital * 0.75 / 30.0)
    assert recipe.inputs["construction"] == pytest.approx(capital * 0.25 / 30.0)
    assert recipe.inputs["services"] == pytest.approx(running * 0.5 / 30.0)
    assert recipe.price == pytest.approx((capital + running) / 30.0)


def test_a_region_with_almost_no_generation_takes_the_world_recipe() -> None:
    """Below the threshold a region's own cost per kWh is noise, so the world's is used."""
    recipes = build_recipes(COSTS, CAPACITY, GENERATION, ["South", WORLD], 2020)

    assert recipes["South"]["sun"] == recipes[WORLD]["sun"]


def test_committed_ledger_restates_the_published_learning() -> None:
    """IRENA's two costs and Ember's capacity imply steep learning for solar, less for wind."""
    costs = load_technology_costs()
    capacity = load_capacity()
    world = capacity[capacity["region"] == WORLD].set_index(["variable", "year"])["value"]

    def published(technology: str, year: int) -> float:
        rows = costs[(costs["technology"] == technology) & (costs["variable"] == "installed_cost")]
        return float(rows.set_index("year").loc[year, "value"])

    solar = experience_exponent(published(SOLAR, 2010), published(SOLAR, 2024), world[SOLAR, 2010], world[SOLAR, 2024])
    wind = experience_exponent(published(WIND, 2010), published(WIND, 2024), world[WIND, 2010], world[WIND, 2024])

    assert 0.25 < cost_per_doubling(solar) < 0.35
    assert 0.15 < cost_per_doubling(wind) < 0.30


def test_committed_ledger_is_complete_for_each_technology() -> None:
    """Every technology has each variable the job reads, and splits that are proper shares."""
    costs = load_technology_costs()

    for technology, rows in costs.groupby("technology"):
        present = set(rows["variable"])
        assert {"installed_cost", "running_cost", "life_years", "cost_of_capital", "capital_split"} <= present, (
            technology
        )
        assert 0.95 <= rows.loc[rows["variable"] == "capital_split", "value"].sum() <= 1.0
        assert rows.loc[rows["variable"] == "running_split", "value"].sum() <= 1.0
    assert set(costs["status"]) <= {"ready", "provisional", "placeholder"}


def test_committed_ledger_states_way_et_al_learning_rates() -> None:
    """Solar falls about 20% and wind about 13% per doubling after 2024 (Way et al. 2022)."""
    costs = load_technology_costs()
    solar, wind = forward_exponent(costs, SOLAR), forward_exponent(costs, WIND)

    assert solar is not None and cost_per_doubling(solar) == pytest.approx(0.20, abs=0.01)
    assert wind is not None and cost_per_doubling(wind) == pytest.approx(0.13, abs=0.01)
