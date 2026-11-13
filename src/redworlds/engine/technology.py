"""Technology maturity: what a kilowatt-hour from a fleet of wind or solar plant costs to make.

A technology that is still getting cheaper has no single recipe. A solar farm built in 2011
cost several times what one built in 2024 did, and both are generating in 2025. So the
inputs behind a region's solar kilowatt-hour in a given year are those of its *fleet*: every
unit still in service, each at the cost of the year it was built.

This module holds that arithmetic and nothing else. It works in whatever money unit the
caller supplies and knows nothing about input-output tables; ``engine/electricity.py``
turns its result into a column of the table.

Three ideas, each one function:

- **An experience curve** (Wright's law): cost falls by a fixed share each time the amount
  ever built doubles. Fitted through two observed costs it gives a cost for every build
  year in between, and outside them, from the capacity path alone.
- **A fleet's capital consumption**: each year a fleet uses up one ``1 / life`` share of what
  every unit in it cost to build. This is straight-line depreciation, the same convention
  as the capital the baseline already holds (Södersten et al. 2018 endogenise the
  *consumption* of fixed capital, not investment).
- **A price**: what a kilowatt-hour has to earn to pay for the plant, which is depreciation
  plus a return on the money tied up, plus running costs. The return is income to the
  owner, so in the table it is value added, not a purchase.

References:
  - docs/design/baseline_walk.md — "Technology maturity"
  - docs/design/how_we_predict_the_future.md — the inputs and what they assume
  - Way et al. 2022 — experience curves tested by backcasting on some fifty technologies
"""

import math
from collections.abc import Mapping
from dataclasses import dataclass

HOURS_PER_YEAR: float = 8_760.0
KW_PER_GW: float = 1e6
KWH_PER_TWH: float = 1e9

# The share of its first calendar year that a newly built unit is in service.
BUILD_YEAR_SERVICE: float = 0.5


@dataclass(frozen=True)
class TechnologyRecipe:
    """What one unit of a technology's output needs, in money per unit of output.

    Attributes:
        inputs: {product: money bought from that product per unit of output}. Capital
            consumed and running costs together.
        price: Money earned per unit of output. At least the sum of ``inputs``; the rest is
            value added.
    """

    inputs: dict[str, float]
    price: float


def experience_exponent(cost_then: float, cost_now: float, built_then: float, built_now: float) -> float:
    """Return the experience exponent ``b`` in ``cost ∝ built^(-b)`` through two observations.

    Args:
        cost_then: Cost at the earlier observation.
        cost_now: Cost at the later observation, in the same unit.
        built_then: Cumulative amount built by the earlier observation.
        built_now: Cumulative amount built by the later one. Must exceed ``built_then``.

    Returns:
        The exponent. 0.32 means cost falls 20% per doubling, since ``2 ** -0.32 ≈ 0.80``.
    """
    if min(cost_then, cost_now, built_then) <= 0.0 or built_now <= built_then:
        raise ValueError("costs and amounts built must be positive, and the amount built must have grown")
    return -math.log(cost_now / cost_then) / math.log(built_now / built_then)


def cost_per_doubling(exponent: float) -> float:
    """Return the share by which cost falls each time the amount built doubles."""
    return 1.0 - 2.0 ** (-exponent)


def experience_curve_cost(built: float, anchor_built: float, anchor_cost: float, exponent: float) -> float:
    """Return the cost of a unit built when ``built`` had been built in total.

    Args:
        built: Cumulative amount built at the time in question. Must be positive.
        anchor_built: Cumulative amount built at a time whose cost is known.
        anchor_cost: The cost known at that time.
        exponent: Experience exponent, from :func:`experience_exponent` or a published fit.
    """
    if built <= 0.0 or anchor_built <= 0.0:
        raise ValueError("an experience curve needs a positive amount built")
    return anchor_cost * (built / anchor_built) ** (-exponent)


def capacity_added(capacity_by_year: Mapping[int, float]) -> dict[int, float]:
    """Return {year: capacity added that year} from a series of installed capacity.

    The first year's whole capacity counts as added in that year, since nothing earlier is
    known. A year in which capacity fell adds nothing: retirements are not negative
    building.
    """
    years = sorted(capacity_by_year)
    added: dict[int, float] = {}
    previous = 0.0
    for year in years:
        added[year] = max(capacity_by_year[year] - previous, 0.0)
        previous = capacity_by_year[year]
    return added


def fleet_capital_consumption(
    added_by_year: Mapping[int, float],
    cost_by_year: Mapping[int, float],
    year: int,
    life_years: int,
) -> float:
    """Return what a fleet uses up in ``year``: one ``1 / life`` share of each unit's cost.

    Args:
        added_by_year: {build year: capacity added}.
        cost_by_year: {build year: cost per unit of capacity}, covering every build year
            that counts.
        year: The year the fleet is standing in.
        life_years: Service life. A unit built in year ``v`` serves years ``v`` to
            ``v + life_years - 1``.

    Returns:
        Capital consumed in ``year``, in ``cost × capacity`` units. A unit counts for half
        of the year it was built in, since on average it was commissioned mid-year and
        generated for half of it. Without this a fast-growing fleet is charged a full
        year's capital for plant that produced half a year's output.
    """
    if life_years <= 0:
        raise ValueError("life_years must be positive")
    consumed = 0.0
    for built, added in added_by_year.items():
        if built <= year < built + life_years:
            part_of_year = BUILD_YEAR_SERVICE if built == year else 1.0
            consumed += added * cost_by_year[built] * part_of_year
    return consumed / life_years


def capital_recovery_factor(rate: float, life_years: int) -> float:
    """Return the level yearly payment that repays one unit of capital over ``life_years``.

    At a rate of zero this is ``1 / life_years``, which is straight-line depreciation. The
    excess over that is the return on the money tied up.
    """
    if life_years <= 0 or rate < 0.0:
        raise ValueError("life_years must be positive and the rate non-negative")
    if rate == 0.0:
        return 1.0 / life_years
    growth = (1.0 + rate) ** life_years
    return rate * growth / (growth - 1.0)


def fleet_recipe(
    capital_consumed: float,
    running_cost: float,
    generation: float,
    capital_split: Mapping[str, float],
    running_split: Mapping[str, float],
    life_years: int,
    cost_of_capital: float,
) -> TechnologyRecipe:
    """Turn a fleet's yearly costs into purchases and a price per unit generated.

    Args:
        capital_consumed: Capital used up in the year, from :func:`fleet_capital_consumption`.
        running_cost: Operation and maintenance spending in the year, same money unit.
        generation: Output in the year. The result is per unit of this.
        capital_split: {product: share of capital cost bought from it}. Sums to one.
        running_split: {product: share of running cost bought from it}. May sum to less
            than one; the remainder is the fleet's own labour and rents, which is value
            added and not a purchase.
        life_years: Service life, for the return on capital.
        cost_of_capital: Real yearly return the owner requires.

    Returns:
        The recipe per unit generated. Its price is the purchases, plus the unbought part
        of running cost, plus the return on capital.
    """
    if generation <= 0.0:
        raise ValueError("a fleet recipe needs positive generation")
    if abs(sum(capital_split.values()) - 1.0) > 1e-9:
        raise ValueError("capital_split must sum to one")
    if sum(running_split.values()) > 1.0 + 1e-9:
        raise ValueError("running_split cannot sum to more than one")

    inputs: dict[str, float] = {}
    for product, share in capital_split.items():
        inputs[product] = inputs.get(product, 0.0) + capital_consumed * share / generation
    for product, share in running_split.items():
        inputs[product] = inputs.get(product, 0.0) + running_cost * share / generation

    return_on_capital = capital_consumed * (capital_recovery_factor(cost_of_capital, life_years) * life_years - 1.0)
    price = (capital_consumed + running_cost + return_on_capital) / generation
    return TechnologyRecipe(inputs=inputs, price=price)
