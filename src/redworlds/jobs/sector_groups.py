"""The sector groups the walk's CO2 is checked and fitted by, and the crude intensity step's inputs.

The walk's emissions are sorted into a few groups (power and heat, industry, fuel supply,
transport-buildings-households, agriculture, waste) so they can be set beside the sector
record and so the crude intensity step can give each group its own rate. This module says
which EXIOBASE products, and which groups of the record, make each one. It reads two small
committed tables and imports nothing from the walk, so the walk, the sector check
(``jobs/hindcast_sectors.py``) and the fit (``jobs/fit_intensity.py``) can all use it.

**Households' own fuel** is one row in the table (``F_Y``), and petrol in cars and gas in
boilers in the record. It joins transport and buildings in one group, set against the
record's transport plus buildings, because neither side can be split the way the other is.
"""

from pathlib import Path

import pandas as pd
import pymrio

from redworlds.engine.io_tables import CO2_STRESSOR, GHG_EXTENSION
from redworlds.jobs.prepare_electricity import BASELINE_DATA, REPO_ROOT
from redworlds.jobs.prepare_sector_co2 import (
    AGRICULTURE,
    BUILDINGS,
    FUEL_SUPPLY,
    INDUSTRY_FUEL,
    INDUSTRY_PROCESSES,
    POWER_AND_HEAT,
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
END_USE: str = "Transport, buildings and households"

# How the model's sectors and the record's sectors are grouped.
MODEL_GROUPS: dict[str, str] = {
    "Power and heat": POWER,
    "Industry": INDUSTRY,
    "Fuel supply": FUEL_SUPPLY,
    "Transport": END_USE,
    "Buildings and services": END_USE,
    HOUSEHOLDS: END_USE,
    "Agriculture": AGRICULTURE,
    "Waste": WASTE,
}
OBSERVED_GROUPS: dict[str, str] = {
    POWER_AND_HEAT: POWER,
    INDUSTRY_FUEL: INDUSTRY,
    INDUSTRY_PROCESSES: INDUSTRY,
    FUEL_SUPPLY: FUEL_SUPPLY,
    TRANSPORT: END_USE,
    BUILDINGS: END_USE,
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


def model_co2_by_group(mrio: pymrio.IOSystem, product_sector: dict[str, str]) -> pd.Series:
    """Return modelled CO2 in Gt by region and comparison group.

    Industries are grouped by the sector of their product; households' own fuel joins the
    end-use group.
    """
    account = getattr(mrio, GHG_EXTENSION)
    industry = account.F.loc[CO2_STRESSOR]
    regions = industry.index.get_level_values(0)
    groups = industry.index.get_level_values(1).map(product_sector).map(MODEL_GROUPS)
    by_group = industry.groupby([regions, groups]).sum()
    households = account.F_Y.loc[CO2_STRESSOR].groupby(level=0).sum()
    households.index = pd.MultiIndex.from_product([households.index, [END_USE]])
    combined = pd.concat([by_group, households]).groupby(level=[0, 1]).sum() * GT_PER_GG
    return combined.rename_axis(index=["region", "sector"])
