"""Build the wind and solar recipes for a region and year from the committed tables.

The 2011 table cannot describe wind or solar generation (``engine/electricity.py`` says
why), so each gets a recipe from outside it. This job assembles one from three inputs:

- ``data/baseline/technology_costs.csv`` — what a unit costs to build and run, how long it
  lasts, and which products the money goes to. A few cited figures, entered by hand.
- ``data/baseline/electricity_capacity.csv`` — what was built when, by region.
- ``data/baseline/electricity_generation.csv`` — what the fleet generated.

The arithmetic is in ``engine/technology.py``. What this file adds is the reading of the
tables and three choices, each of which is an assumption:

1. **One world cost per build year.** A unit built in 2018 is costed at the world average
   for 2018 wherever it stands. Regions differ in *when* they built and in how much their
   fleets generate, not in what a kilowatt cost them.
2. **Cost between the two published years follows an experience curve** on world installed
   capacity, fitted through them. Before the first published year cost is held at that
   year's level. After the last, cost starts from the last published figure and falls
   with world capacity at the learning rate the ledger states (Way et al. 2022: 20% per
   doubling for solar PV, 13% for wind), not at the steeper rate the two points imply.
3. **A region with almost no generation takes the world's recipe.** Below
   ``MIN_REGION_TWH`` a region's own ratio of cost to output is noise.

Units: capacity in GW times cost in EUR per kW is million EUR, so a recipe comes out in
million EUR per TWh, the unit ``engine.electricity`` prices in.

References:
  - docs/design/baseline_walk.md — "Technology maturity"
  - docs/design/how_we_predict_the_future.md — step 5, and what the recipes assume
"""

from pathlib import Path

import pandas as pd

from redworlds.engine.currency import usd_2024_to_eur_2011
from redworlds.engine.technology import (
    TechnologyRecipe,
    capacity_added,
    experience_curve_cost,
    experience_exponent,
    fleet_capital_consumption,
    fleet_recipe,
)
from redworlds.jobs.prepare_electricity import BASELINE_DATA

TECHNOLOGY_COSTS = BASELINE_DATA / "technology_costs.csv"
CAPACITY = BASELINE_DATA / "electricity_capacity.csv"

# Below this a region's fleet is too small for its own cost per kWh to mean anything.
MIN_REGION_TWH: float = 1.0
WORLD: str = "World"
# The ledger variable holding the learning rate used after the last published cost.
FORWARD_EXPONENT: str = "experience_exponent"


def load_technology_costs(path: Path = TECHNOLOGY_COSTS) -> pd.DataFrame:
    """Load the hand-entered cost and performance ledger."""
    return pd.read_csv(path, comment="#")


def load_capacity(path: Path = CAPACITY) -> pd.DataFrame:
    """Load installed capacity by region, year and product, with a world total added."""
    capacity = pd.read_csv(path, comment="#")[["region", "year", "variable", "value"]]
    return with_world(capacity)


def with_world(table: pd.DataFrame) -> pd.DataFrame:
    """Append rows for the world: each year and variable summed over regions."""
    world = table.groupby(["year", "variable"], as_index=False)["value"].sum().assign(region=WORLD)
    return pd.concat([table, world], ignore_index=True)


def _series(table: pd.DataFrame, region: str, technology: str) -> dict[int, float]:
    """Return {year: value} for one region and technology."""
    rows = table[(table["region"] == region) & (table["variable"] == technology)]
    return {int(year): float(value) for year, value in zip(rows["year"], rows["value"], strict=True)}


def _constant(costs: pd.DataFrame, technology: str, variable: str) -> float:
    """Return a technology's single value for a variable that has no year."""
    rows = costs[(costs["technology"] == technology) & (costs["variable"] == variable)]
    if len(rows) != 1:
        raise ValueError(f"expected one {variable!r} row for {technology!r}, found {len(rows)}")
    return float(rows["value"].iloc[0])


def _by_year(costs: pd.DataFrame, technology: str, variable: str) -> dict[int, float]:
    """Return {year: value in 2011 EUR} for a technology's dated cost rows."""
    rows = costs[(costs["technology"] == technology) & (costs["variable"] == variable)]
    if rows.empty:
        raise ValueError(f"no {variable!r} rows for {technology!r}")
    return {
        int(year): usd_2024_to_eur_2011(float(value)) for year, value in zip(rows["year"], rows["value"], strict=True)
    }


def _split(costs: pd.DataFrame, technology: str, variable: str, rescale: bool) -> dict[str, float]:
    """Return {product: share} for a technology's capital or running split."""
    rows = costs[(costs["technology"] == technology) & (costs["variable"] == variable)]
    shares = {str(item): float(value) for item, value in zip(rows["item"], rows["value"], strict=True)}
    if rescale:
        total = sum(shares.values())
        shares = {product: share / total for product, share in shares.items()}
    return shares


def forward_exponent(costs: pd.DataFrame, technology: str) -> float | None:
    """Return the experience exponent the ledger states for costs after the last published year, if any."""
    rows = costs[(costs["technology"] == technology) & (costs["variable"] == FORWARD_EXPONENT)]
    if rows.empty:
        return None
    return _constant(costs, technology, FORWARD_EXPONENT)


def installed_cost_by_build_year(
    costs: pd.DataFrame,
    technology: str,
    world_capacity: dict[int, float],
) -> dict[int, float]:
    """Return {build year: installed cost in 2011 EUR per kW} for every year with capacity.

    Up to the last published year: an experience curve through the first and last
    published costs, read at each year's world installed capacity; before the first
    published year the cost is held level. After the last published year the curve starts
    from the last published cost and falls at the ledger's ``experience_exponent`` (Way et
    al. 2022's rates), read on the same world capacity. A technology with no such row
    continues the fitted curve.
    """
    published = _by_year(costs, technology, "installed_cost")
    first, last = min(published), max(published)
    fitted = experience_exponent(published[first], published[last], world_capacity[first], world_capacity[last])
    after_last = forward_exponent(costs, technology)
    by_year: dict[int, float] = {}
    for year, built in world_capacity.items():
        if year <= first or built <= 0.0:
            by_year[year] = published[first]
        else:
            exponent = after_last if year > last and after_last is not None else fitted
            by_year[year] = experience_curve_cost(built, world_capacity[last], published[last], exponent)
    return by_year


def running_cost_in(costs: pd.DataFrame, technology: str, year: int) -> float:
    """Return running cost in 2011 EUR per kW per year, interpolated between published years."""
    published = pd.Series(_by_year(costs, technology, "running_cost")).sort_index()
    clipped = min(max(year, int(published.index[0])), int(published.index[-1]))
    return float(published.reindex(sorted({*published.index, clipped})).interpolate(method="index").loc[clipped])


def build_recipe(
    costs: pd.DataFrame,
    capacity: pd.DataFrame,
    generation: pd.DataFrame,
    region: str,
    technology: str,
    year: int,
) -> TechnologyRecipe:
    """Return the recipe, in million EUR per TWh, for a region's fleet of one technology.

    Args:
        costs: The cost ledger, from :func:`load_technology_costs`.
        capacity: Installed GW by region, year and product, including ``"World"`` rows.
        generation: Generated TWh in the same shape, including ``"World"`` rows.
        region: The region whose fleet is described.
        technology: The EXIOBASE electricity product.
        year: The year the fleet is standing in.
    """
    fleet_region = region if _series(generation, region, technology).get(year, 0.0) >= MIN_REGION_TWH else WORLD
    standing = _series(capacity, fleet_region, technology)
    life_years = int(_constant(costs, technology, "life_years"))
    cost_by_year = installed_cost_by_build_year(costs, technology, _series(capacity, WORLD, technology))
    consumed = fleet_capital_consumption(capacity_added(standing), cost_by_year, year, life_years)
    return fleet_recipe(
        capital_consumed=consumed,
        running_cost=standing[year] * running_cost_in(costs, technology, year),
        generation=_series(generation, fleet_region, technology)[year],
        capital_split=_split(costs, technology, "capital_split", rescale=True),
        running_split=_split(costs, technology, "running_split", rescale=False),
        life_years=life_years,
        cost_of_capital=_constant(costs, technology, "cost_of_capital"),
    )


def build_recipes(
    costs: pd.DataFrame,
    capacity: pd.DataFrame,
    generation: pd.DataFrame,
    regions: list[str],
    year: int,
) -> dict[str, dict[str, TechnologyRecipe]]:
    """Return {region: {technology: recipe}} for every technology in the cost ledger."""
    technologies = sorted(costs["technology"].unique())
    return {
        region: {
            technology: build_recipe(costs, capacity, generation, region, technology, year)
            for technology in technologies
        }
        for region in regions
    }


def main() -> None:
    """Print each region's wind and solar recipe for the checkpoint years."""
    costs = load_technology_costs()
    capacity = load_capacity()
    generation = with_world(pd.read_csv(BASELINE_DATA / "electricity_generation.csv", comment="#"))
    regions = sorted(set(capacity["region"]))
    rows = []
    for year in (2011, 2015, 2019, 2025):
        for region, recipes in build_recipes(costs, capacity, generation, regions, year).items():
            for technology, recipe in recipes.items():
                rows.append(
                    {
                        "year": year,
                        "region": region,
                        "technology": technology.removeprefix("Electricity by "),
                        "price_meur_per_twh": recipe.price,
                        "bought_meur_per_twh": sum(recipe.inputs.values()),
                    }
                )
    pd.set_option("display.width", 200)
    print("Fleet recipes, million 2011 EUR per TWh (equal to EUR per MWh):")
    print(pd.DataFrame(rows).round(1).to_string(index=False))


if __name__ == "__main__":
    main()
