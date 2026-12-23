"""The sector groups the walk's CO2 is checked and fitted by, and the crude intensity step's inputs.

The walk's emissions are sorted into a few groups (power and heat, industry, fuel supply,
road transport, aviation, shipping, rail and pipelines, buildings, agriculture, waste) so they can be set
beside the sector record and so the crude intensity step can give each group its own rate. This module says
which EXIOBASE products, and which groups of the record, make each one. It reads two small
committed tables and imports nothing from the walk, so the walk, the sector check
(``jobs/hindcast_sectors.py``) and the fit (``jobs/fit_intensity.py``) can all use it.

**Road transport is a group of its own**, wherever the fuel is burnt: households' cars, a
builder's vans, a haulier's trucks. The table says how much road fuel each industry and each
region's households use, and :func:`split_road_co2` puts the CO2 of it in an account of its own.

**The rest of households' own fuel** (gas in boilers) joins services in the buildings group.

**Aviation and shipping** hold domestic and international trips together. The record gives the
international ones for the world only; ``jobs/aviation_shipping.py`` shares them out between regions.
"""

from collections.abc import Collection
from pathlib import Path

import pandas as pd
import pymrio

from redworlds.engine.emission_rates import add_part, scale_emission_rates
from redworlds.engine.io_tables import CO2_STRESSOR, GHG_EXTENSION
from redworlds.jobs.prepare_electricity import BASELINE_DATA, REPO_ROOT
from redworlds.jobs.prepare_sector_co2 import (
    AGRICULTURE,
    AVIATION,
    BUILDINGS,
    FUEL_SUPPLY,
    HEAT_PLANTS,
    INDUSTRY_FUEL,
    INDUSTRY_PROCESSES,
    POWER_AND_HEAT,
    ROAD,
    SHIPPING,
    TRANSPORT,
    WASTE,
)

SECTOR_CONCORDANCE = REPO_ROOT / "data" / "concordances" / "exiobase_to_emission_sector.csv"
INTENSITY_RATES = BASELINE_DATA / "intensity_rates.csv"

# The crude intensity step's name in the walk.
CRUDE_INTENSITY: str = "crude_intensity"

HOUSEHOLDS: str = "Households' own fuel"
POWER: str = POWER_AND_HEAT
INDUSTRY: str = "Industry"
RAIL_AND_PIPELINES: str = "Rail and pipelines"

# How the model's sectors and the record's sectors are grouped.
MODEL_GROUPS: dict[str, str] = {
    "Power and heat": POWER,
    HEAT_PLANTS: POWER,
    "Industry": INDUSTRY,
    "Fuel supply": FUEL_SUPPLY,
    "Transport": RAIL_AND_PIPELINES,
    "Aviation": AVIATION,
    "Shipping": SHIPPING,
    "Buildings and services": BUILDINGS,
    HOUSEHOLDS: BUILDINGS,
    "Agriculture": AGRICULTURE,
    "Waste": WASTE,
}
OBSERVED_GROUPS: dict[str, str] = {
    POWER_AND_HEAT: POWER,
    HEAT_PLANTS: POWER,
    INDUSTRY_FUEL: INDUSTRY,
    INDUSTRY_PROCESSES: INDUSTRY,
    FUEL_SUPPLY: FUEL_SUPPLY,
    ROAD: ROAD,
    TRANSPORT: RAIL_AND_PIPELINES,
    AVIATION: AVIATION,
    SHIPPING: SHIPPING,
    BUILDINGS: BUILDINGS,
    AGRICULTURE: AGRICULTURE,
    WASTE: WASTE,
}
# The group households' own fuel belongs to.
HOUSEHOLD_GROUP: str = MODEL_GROUPS[HOUSEHOLDS]
GT_PER_GG: float = 1e-6

# EXIOBASE-specific: the two products made by tonnes, and the group whose rate each takes in the
# crude intensity step. Their CO2 per tonne is measured, so they do not take Industry's rate.
CEMENT_PRODUCT: str = "Cement, lime and plaster"
STEEL_PRODUCT: str = "Basic iron and steel and of ferro-alloys and first products thereof"
STEEL_RATE: str = "Steel"
CEMENT_RATE: str = "Cement, fuel"
TONNE_RATES: dict[str, str] = {STEEL_PRODUCT: STEEL_RATE, CEMENT_PRODUCT: CEMENT_RATE}

# The account that holds road transport's part of the CO2 row, in the same unit.
ROAD_PART: tuple[str, str] = ("road_transport", "CO2 from road transport")
# EXIOBASE-specific: the energy account's row for fuel burnt in road vehicles, in TJ.
ROAD_ENERGY_ROW: tuple[str, str] = ("satellite", "Energy Carrier Net TROA")
# Between petrol (69.3 t of CO2 per TJ) and diesel (74.1): IPCC 2006 Guidelines, vol. 2, table 3.2.1.
ROAD_CO2_GG_PER_TJ: float = 72.0e-3


def load_sector_concordance(path: Path = SECTOR_CONCORDANCE) -> dict[str, str]:
    """Return {EXIOBASE product: emitting sector}."""
    table = pd.read_csv(path, comment="#")
    return dict(zip(table["exiobase_product"], table["emission_sector"], strict=True))


def product_groups(product_sector: dict[str, str]) -> dict[str, str]:
    """Return {EXIOBASE product: group}, from {product: emitting sector}."""
    return {product: MODEL_GROUPS[sector] for product, sector in product_sector.items()}


def load_product_groups(path: Path = SECTOR_CONCORDANCE) -> dict[str, str]:
    """Return {EXIOBASE product: group} from the committed sector concordance."""
    return product_groups(load_sector_concordance(path))


def load_rate_groups(path: Path = SECTOR_CONCORDANCE) -> dict[str, str]:
    """Return {EXIOBASE product: whose rate it takes in the crude intensity step}.

    Its sector group, except steel and cement, which each have a rate of their own.
    """
    return load_product_groups(path) | TONNE_RATES


def load_intensity_rates(path: Path = INTENSITY_RATES) -> pd.DataFrame:
    """Load the committed rates ledger of the crude intensity step (written by ``jobs/fit_intensity.py``)."""
    return pd.read_csv(path, comment="#")


def split_road_co2(mrio: pymrio.IOSystem, product_sector: dict[str, str] | None = None) -> pymrio.IOSystem:
    """Return the base table with road transport's CO2 in an account of its own beside the total.

    The CO2 row itself is unchanged: the new account says how much of it is road fuel, from the
    road energy each industry and each region's households use, at one emission factor. It is
    never more than the industry's CO2. Power plants are left out: the electricity steps give
    them new recipes, and their vans are 3% of the road fuel.

    Args:
        mrio: The calculated base-year table. Not mutated.
        product_sector: {EXIOBASE product: emitting sector}; the committed concordance if not given.
    """
    sectors = product_sector or load_sector_concordance()
    result = mrio.copy()
    total, energy = getattr(result, GHG_EXTENSION), getattr(result, ROAD_ENERGY_ROW[0])
    flows = {}
    for name in ("F", "F_Y"):
        burnt = getattr(energy, name).loc[ROAD_ENERGY_ROW[1]] * ROAD_CO2_GG_PER_TJ
        flows[name] = burnt.clip(lower=0.0, upper=getattr(total, name).loc[CO2_STRESSOR].clip(lower=0.0))
    power = flows["F"].index.get_level_values(1).map(sectors).isin([POWER, HEAT_PLANTS])
    flows["F"] = flows["F"].where(~power, 0.0)
    account = pymrio.Extension(
        name=ROAD_PART[0],
        F=flows["F"].to_frame(ROAD_PART[1]).T,
        F_Y=flows["F_Y"].to_frame(ROAD_PART[1]).T,
        unit=pd.DataFrame({"unit": ["Gg"]}, index=pd.Index([ROAD_PART[1]])),
    )
    assert result.Y is not None
    account.S = pymrio.calc_S(account.F, result.x)
    account.S_Y = pymrio.calc_S_Y(account.F_Y, result.Y.sum(axis="index"))
    setattr(result, ROAD_PART[0], account)
    return result


def road_part(mrio: pymrio.IOSystem) -> tuple[str, str] | None:
    """Return the road account's (extension, row) where the table carries one (:func:`split_road_co2`)."""
    return ROAD_PART if hasattr(mrio, ROAD_PART[0]) else None


def road_co2_gt(mrio: pymrio.IOSystem) -> pd.Series:
    """Return {region: CO2 in Gt from road transport}, its industries and its households together."""
    account = getattr(mrio, ROAD_PART[0])
    burnt = [getattr(account, name).loc[ROAD_PART[1]].groupby(level=0).sum() for name in ("F", "F_Y")]
    return (burnt[0] + burnt[1]) * GT_PER_GG


def without_road(mrio: pymrio.IOSystem) -> pymrio.IOSystem:
    """Return the table with road transport's CO2 taken out of the total; unchanged where it has no road account."""
    part = road_part(mrio)
    return mrio if part is None else add_part(mrio, part, -1.0)


def model_co2_by_group(mrio: pymrio.IOSystem, product_sector: dict[str, str]) -> pd.Series:
    """Return modelled CO2 in Gt by region and comparison group.

    Industries are grouped by the sector of their product; households' own fuel joins the
    buildings group. Where the table carries road transport's account (:func:`split_road_co2`),
    road fuel is taken out of both and is a group of its own.
    """
    road = road_co2_gt(mrio) if road_part(mrio) else None
    mrio = without_road(mrio)
    account = getattr(mrio, GHG_EXTENSION)
    industry = account.F.loc[CO2_STRESSOR]
    regions = industry.index.get_level_values(0)
    groups = industry.index.get_level_values(1).map(product_sector).map(MODEL_GROUPS)
    by_group = industry.groupby([regions, groups]).sum()
    households = account.F_Y.loc[CO2_STRESSOR].groupby(level=0).sum()
    households.index = pd.MultiIndex.from_product([households.index, [BUILDINGS]])
    combined = pd.concat([by_group, households]).groupby(level=[0, 1]).sum() * GT_PER_GG
    if road is not None:
        road.index = pd.MultiIndex.from_product([road.index, [ROAD]])
        combined = pd.concat([combined, road])
    return combined.rename_axis(index=["region", "sector"])


def group_co2_gt(mrio: pymrio.IOSystem, group: str, product_sector: dict[str, str]) -> pd.Series:
    """Return {region: CO2 in Gt} of one comparison group, without its road fuel."""
    return model_co2_by_group(mrio, product_sector).xs(group, level="sector")


def set_group_co2(
    world: pymrio.IOSystem,
    base: pymrio.IOSystem,
    group: str,
    change: pd.Series,
    product_sector: dict[str, str],
) -> pymrio.IOSystem:
    """Set each region's CO2 of one comparison group to its base-year figure in the table times a change.

    As :func:`set_products_co2`. Households' own fuel moves with the group it belongs to.
    """
    products = [product for product, its_group in product_groups(product_sector).items() if its_group == group]
    return set_products_co2(world, base, products, change, households=group == HOUSEHOLD_GROUP)


def set_products_co2(
    world: pymrio.IOSystem,
    base: pymrio.IOSystem,
    products: Collection[str],
    change: pd.Series,
    households: bool = False,
) -> pymrio.IOSystem:
    """Set each region's CO2 from making some products to its base-year figure in the table times a change.

    Emission rates move, by one factor per region, and output does not. Road fuel burnt in making them is
    left as it is. Call ``recalculate_from_final_demand`` before reading footprints from the result.

    Args:
        world: A calculated world with the earlier steps applied. Not mutated.
        base: The calculated base-year table, with the same road account.
        products: The products. One the table does not have is passed over.
        change: {region: wanted CO2 over the base year's}.
        households: Whether households' own fuel is part of it.
    """
    products = set(products) & set(world.get_sectors())
    plain = without_road(world)
    now, then = (products_co2_gt(mrio, products, households) for mrio in (plain, without_road(base)))
    factors = (then * change / now.where(now > 0.0)).fillna(1.0).to_dict()
    cells = {(region, product): factor for region, factor in factors.items() for product in products}
    scaled = scale_emission_rates(plain, cells, factors if households else None)
    road = road_part(world)
    return scaled if road is None else add_part(scaled, road, 1.0)


def products_co2_gt(mrio: pymrio.IOSystem, products: Collection[str], households: bool = False) -> pd.Series:
    """Return {region: CO2 in Gt} from making some products, and from households' own fuel where asked."""
    account = getattr(mrio, GHG_EXTENSION)
    industry = account.F.loc[CO2_STRESSOR]
    total = industry[industry.index.get_level_values(1).isin(list(products))].groupby(level=0).sum()
    if households:
        total = total.add(account.F_Y.loc[CO2_STRESSOR].groupby(level=0).sum(), fill_value=0.0)
    return total * GT_PER_GG
