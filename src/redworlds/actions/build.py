"""BUILD action: construction capex and the post-build electricity-mix change.

The game's finale resolves a tape into an outcome fraction; the job handler derives
from the tape record:
  - A build budget (basic prices, 2026 constant MUSD)
  - A build period (years), including any modifier time delta

Red Worlds then:
1. Injects the CapEx into gross fixed capital formation, split across construction,
   machinery, electrical equipment and business services, over the build period.
2. After the build period, changes the electricity sector's technology mix (A and S).
3. Optionally rebalances (the reallocation flag) so the injection crowds out other
   investment instead of adding to it.

References:
  - docs/design/game_mechanics.md — BUILD input/output contract
  - docs/design/assumptions.md — where the money goes; capital endogenised in the baseline
  - data/tech_choices/options.toml — compatible technologies and scenario tags
"""

from collections.abc import Mapping, Sequence

import pandas as pd
import pymrio

from redworlds.engine.balancing import rebalance_economy
from redworlds.engine.currency import CONVERSION_FACTOR
from redworlds.engine.io_tables import GFCF, recalculate_from_final_demand, recalculate_from_technical_coefficients
from redworlds.engine.prices import purchaser_to_basic

# Wood/Wiebe et al. (2018), SI Table SI1: nuclear's capital expenditure split.
DEFAULT_CAPEX_SPLIT: dict[str, float] = {
    "Construction work (45)": 0.40,
    "Machinery and equipment n.e.c. (29)": 0.42,
    "Electrical machinery and apparatus n.e.c. (31)": 0.09,
    "Other business services (74)": 0.09,
}

FOSSIL_ELECTRICITY: tuple[str, ...] = (
    "Electricity by coal",
    "Electricity by gas",
    "Electricity by petroleum and other oil derivatives",
)
ENERGY_SUPPLY_STRESSOR: str = "Energy Carrier Supply: Total"
ENERGY_EXTENSION: str = "satellite"
TJ_PER_TWH: float = 3_600.0


def apply_build(
    mrio: pymrio.IOSystem,
    region: str,
    technology: str,
    budget: float,
    build_years: int,
    current_year: int,
    capex_split: Mapping[str, float] = DEFAULT_CAPEX_SPLIT,
    reallocate: bool = False,
) -> pymrio.IOSystem:
    """Apply one annual construction-phase injection.

    This compatibility entry point models the Y-side phase only. The operating phase needs
    a physical generation quantity as well as a technology and is handled separately by
    :func:`apply_build_operation`.

    Args:
        mrio: The player's current IO system (will not be mutated; a copy is returned).
        region: Amalgamated game region (e.g. "Europe and Central Asia").
        technology: Technology key from data/tech_choices/options.toml (e.g. "offshore_wind").
        budget: Total build budget in the IO system's currency unit.
        build_years: Number of years the construction runs (derived from the tape record).
        current_year: One-indexed year of construction. Values after ``build_years`` return
            an unchanged copy.
        capex_split: Product shares of total capex; defaults to Wood/Wiebe's nuclear split.
        reallocate: If true, crowd the injection out of other GFCF instead of adding it.

    Returns:
        Calculated IO system with one year's construction spending applied.

    Raises:
        ValueError: If the time, budget, or split is invalid.
    """
    del technology  # the record supplies a technology-specific split when it differs
    if build_years <= 0:
        raise ValueError(f"build_years must be positive; got {build_years}")
    if current_year <= 0:
        raise ValueError(f"current_year must be one-indexed and positive; got {current_year}")
    if budget < 0.0:
        raise ValueError(f"budget must be non-negative; got {budget}")
    if current_year > build_years or budget == 0.0:
        return recalculate_from_final_demand(mrio)
    return apply_build_construction(mrio, region, budget / build_years, capex_split, reallocate)


def apply_build_construction(
    mrio: pymrio.IOSystem,
    region: str,
    annual_budget_purchaser: float,
    capex_split: Mapping[str, float] = DEFAULT_CAPEX_SPLIT,
    reallocate: bool = False,
    reallocate_from: Sequence[str] = (GFCF,),
    reallocation_weights: Mapping[str, float] | None = None,
) -> pymrio.IOSystem:
    """Inject one build year's capex into the region's GFCF column.

    Player-facing budgets are 2026 MUSD at purchaser prices; cached-table money is at basic
    prices. The universal 1.20 conversion is the documented temporary approximation until
    EXIOBASE's sector-specific tax and margin matrices are wired.

    With ``reallocate`` the same amount is withdrawn elsewhere, so the build is paid for
    and not added on top. Who pays is ``reallocate_from``: other investment by default, or
    the household column, which describes a build funded from bills or taxes. Household
    crowd-out can be weighted by income elasticity (``reallocation_weights``), so that
    the spending given up is what a household drops first when it has less. Elasticities
    describe households; they say nothing about which investment is displaced, so leave
    the weights out when reallocating from investment.
    """
    if annual_budget_purchaser < 0.0:
        raise ValueError(f"annual_budget_purchaser must be non-negative; got {annual_budget_purchaser}")
    if not capex_split or abs(sum(capex_split.values()) - 1.0) > 1e-9 or any(v < 0.0 for v in capex_split.values()):
        raise ValueError("capex_split must contain non-negative shares summing to 1.0")

    result = mrio.copy()
    assert result.Y is not None
    annual_budget_basic = purchaser_to_basic(annual_budget_purchaser) / CONVERSION_FACTOR
    for sector, share in capex_split.items():
        result.Y.loc[(region, sector), (region, GFCF)] += annual_budget_basic * share

    if reallocate and annual_budget_basic:
        result = rebalance_economy(
            result,
            region,
            -annual_budget_basic,
            categories=tuple(reallocate_from),
            excluded_sectors=tuple(capex_split) if GFCF in reallocate_from else (),
            weights=reallocation_weights,
        )
    return recalculate_from_final_demand(result)


def generation_twh_to_basic_output(
    mrio: pymrio.IOSystem,
    region: str,
    technology_sector: str,
    generation_twh: float,
    energy_extension: str = ENERGY_EXTENSION,
    energy_stressor: str | tuple[str, ...] = ENERGY_SUPPLY_STRESSOR,
) -> float:
    """Price a physical electricity quantity using the table's own technology row.

    EXIOBASE's energy-carrier-supply row reports TJ supplied by each generation product.
    Dividing the sector's monetary output by that physical output gives its basic price,
    preserving the table's own technology-specific valuation.
    """
    if generation_twh < 0.0:
        raise ValueError(f"generation_twh must be non-negative; got {generation_twh}")
    if mrio.x is None:
        raise ValueError("generation_twh_to_basic_output needs a calculated system")
    account = getattr(mrio, energy_extension)
    supplied_tj = float(account.F.loc[energy_stressor, (region, technology_sector)])
    if supplied_tj <= 0.0:
        raise ValueError(f"{region}/{technology_sector} has no positive {energy_stressor!r} value")
    output = float(mrio.x.loc[(region, technology_sector), "indout"])
    return generation_twh * TJ_PER_TWH * output / supplied_tj


def _prices(
    mrio: pymrio.IOSystem,
    products: Sequence[str],
    energy_extension: str,
    energy_stressor: str | tuple[str, ...],
) -> pd.Series:
    """Return money per TWh for each region's supply of the products, leaving out any the table gives no energy for."""
    assert mrio.x is not None
    rows = (slice(None), list(products))
    supplied_twh = getattr(mrio, energy_extension).F.loc[energy_stressor].loc[rows].astype(float) / TJ_PER_TWH
    prices = mrio.x.loc[rows, "indout"].astype(float) / supplied_twh.where(supplied_twh > 0.0)
    return prices[prices > 0.0]


def fossil_purchases_twh(
    mrio: pymrio.IOSystem,
    region: str,
    fossil_sectors: Sequence[str] = FOSSIL_ELECTRICITY,
    energy_extension: str = ENERGY_EXTENSION,
    energy_stressor: str | tuple[str, ...] = ENERGY_SUPPLY_STRESSOR,
) -> float:
    """Return the fossil electricity a region's industries and final consumers buy, in TWh.

    Each purchase is read at the price of the region and fuel it comes from.
    """
    assert mrio.A is not None and mrio.Y is not None and mrio.x is not None
    prices = _prices(mrio, fossil_sectors, energy_extension, energy_stressor)
    columns = (region, slice(None))
    industry = mrio.A.loc[prices.index, columns].mul(mrio.x.loc[columns, "indout"], axis="columns").sum(axis="columns")
    final = mrio.Y.loc[prices.index, columns].sum(axis="columns")
    return float(((industry + final) / prices).sum())


def fossil_share_displaced(
    mrio: pymrio.IOSystem,
    region: str,
    generation_twh: float,
    replaced_per_twh: float = 1.0,
    fossil_sectors: Sequence[str] = FOSSIL_ELECTRICITY,
    energy_extension: str = ENERGY_EXTENSION,
    energy_stressor: str | tuple[str, ...] = ENERGY_SUPPLY_STRESSOR,
) -> float:
    """Return the share of the fossil electricity a region buys, in TWh, that a build replaces.

    Above 1.0 the region has too little fossil power left for the build to replace, and
    :func:`apply_build_operation` refuses it.
    """
    bought = fossil_purchases_twh(mrio, region, fossil_sectors, energy_extension, energy_stressor)
    return generation_twh * replaced_per_twh / bought if bought > 0.0 else float("inf")


def apply_build_operation(
    mrio: pymrio.IOSystem,
    region: str,
    technology_sector: str,
    generation_twh: float,
    deployment_fraction: float = 1.0,
    replaced_per_twh: float = 1.0,
    fossil_sectors: Sequence[str] = FOSSIL_ELECTRICITY,
    energy_extension: str = ENERGY_EXTENSION,
    energy_stressor: str | tuple[str, ...] = ENERGY_SUPPLY_STRESSOR,
) -> pymrio.IOSystem:
    """Replace fossil electricity with a built technology's, TWh for TWh, and re-solve ``A``.

    Every industry and final consumer in the region gives up the same share of the fossil electricity it
    buys and takes the built technology's in its place. Energy is what is conserved, not money: what
    is given up is read at the price of the fuel and region it came from, and what is taken is written at the
    built technology's own price. A buyer's spending on electricity therefore changes, as it does in
    the walk's own electricity step (``engine/electricity.py``).

    ``replaced_per_twh`` is how many TWh of fossil power each built TWh replaces. It is 1.0 unless a
    caller says otherwise. Below 1.0 the rest of what is built is still made and bought, and replaces
    nothing: power thrown away, or other clean power pushed out.

    ``deployment_fraction`` is explicit because the Leontief solve is non-linear in an
    A-matrix change. Export samples 0.25, 0.5, 0.75 and 1.0 rather than pretending the full
    result scales linearly.
    """
    if not 0.0 <= deployment_fraction <= 1.0:
        raise ValueError(f"deployment_fraction must be in [0, 1]; got {deployment_fraction}")
    if mrio.A is None or mrio.Y is None or mrio.x is None:
        raise ValueError("apply_build_operation needs a calculated system")

    if replaced_per_twh <= 0.0:
        raise ValueError(f"replaced_per_twh must be positive; got {replaced_per_twh}")

    built_price = generation_twh_to_basic_output(
        mrio, region, technology_sector, 1.0, energy_extension, energy_stressor
    )
    if generation_twh == 0.0 or deployment_fraction == 0.0:
        return recalculate_from_technical_coefficients(mrio)
    share = fossil_share_displaced(
        mrio, region, generation_twh, replaced_per_twh, fossil_sectors, energy_extension, energy_stressor
    )
    fraction = share * deployment_fraction
    if fraction > 1.0:
        raise ValueError(f"the build exceeds {region}'s fossil-electricity purchases, {fraction:.2f} times over")

    prices = _prices(mrio, fossil_sectors, energy_extension, energy_stressor)
    columns = (region, slice(None))
    result = mrio.copy()
    assert result.A is not None and result.Y is not None
    for table in (result.A, result.Y):
        removed = table.loc[prices.index, columns] * fraction
        replaced_twh = removed.div(prices, axis="index").sum(axis="index")
        table.loc[prices.index, columns] -= removed
        table.loc[(region, technology_sector), columns] += replaced_twh / replaced_per_twh * built_price
    return recalculate_from_technical_coefficients(result)
