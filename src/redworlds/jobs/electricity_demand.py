"""How much electricity each region needs after the record, as a sum of named parts.

Each part answers for one kind of use and gives TWh by year (down) and region (across):

- **Other uses** (:func:`other_uses`): everything not named below. Electricity per person
  rises with income and levels off (``engine/need.py``), each region leaving from its observed
  2025 and keeping its own distance from the common curve, which fades. The curve is fitted
  on countries by ``jobs/fit_electricity_demand.py``.
- **Data centres** (:func:`data_centres`): a named assumption. A published path to 2030, then a
  share of world electricity on an S-curve to a ceiling, split between regions by fixed shares.

Electric vehicles and heating that moves off fuel come from the road and buildings steps, which hand them to
:func:`demand_parts` as extra parts. Cooling is in the curve: it was fitted on hot countries too.

The walk makes each region generate the sum. How hard that is to reach (the factor on every
buyer's electricity) is a result, printed by ``just forward-electricity``.

References:
  - docs/plans/03-baseline-walk.md — task 10
  - docs/plans/03-research.md — R14 (data centres)
"""

from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd

from redworlds.engine.electricity import logistic_share
from redworlds.engine.need import NeedCurve, need_path
from redworlds.jobs.materials import region_drivers
from redworlds.jobs.prepare_electricity import BASELINE_DATA
from redworlds.jobs.prepare_materials import INCOME, POPULATION

DEMAND_LEDGER = BASELINE_DATA / "electricity_demand.csv"
OTHER_USES: str = "other_uses"
DATA_CENTRES: str = "data_centres"

KWH_PER_TWH: float = 1e9
PEOPLE_PER_MILLION: float = 1e6


@dataclass(frozen=True)
class DataCentreRule:
    """The data-centre assumption for one case.

    Attributes:
        twh: {year: world TWh} on the published path; straight lines between.
        share_from: The first year the share of world electricity rules.
        start_share: Data centres' share of world electricity in that year.
        speed: The logistic rate per year.
        ceiling: The share it approaches.
        region_shares: {region: share of the world's data-centre electricity}. Regions not named
            divide what is left by the electricity they made in the record's last year.
    """

    twh: dict[int, float]
    share_from: int
    start_share: float
    speed: float
    ceiling: float
    region_shares: dict[str, float]


def load_need_curve(path: Path = DEMAND_LEDGER) -> NeedCurve:
    """Return the fitted curve of electricity per head (kWh a year) against income."""
    value = pd.read_csv(path, comment="#").set_index("variable")["value"].astype(float)
    return NeedCurve(
        ceiling=value["demand_ceiling"],
        half_income=value["demand_half_income"],
        steepness=value["demand_steepness"],
        gap_fade=value["demand_gap_fade"],
    )


def region_shares(rule: DataCentreRule, start_twh: pd.Series) -> pd.Series:
    """Return every region's share of the world's data-centre electricity, summing to one."""
    named = pd.Series(rule.region_shares, dtype=float).reindex(start_twh.index)
    rest = start_twh[named.isna()]
    left = 1.0 - float(named.sum())
    if left < 0.0 or (rest.empty and left > 1e-9):
        raise ValueError(f"data-centre region shares must sum to one or leave some for the rest; {left:.3f} is left")
    return named.fillna(left * rest / rest.sum())


def other_uses(start_twh: pd.Series, drivers: Mapping[str, pd.DataFrame], curve: NeedCurve) -> pd.DataFrame:
    """Return TWh for every use not named as a part of its own, by year and region.

    Args:
        start_twh: {region: TWh in the first year}, without the parts named separately.
        drivers: {region: ``income`` and ``population`` (millions) by year}, from the first year.
        curve: Electricity per head against income.
    """
    columns = {}
    for region, table in drivers.items():
        people = table[POPULATION] * PEOPLE_PER_MILLION
        per_head = need_path(curve, table[INCOME], start_twh[region] * KWH_PER_TWH / float(people.iloc[0]))
        columns[region] = per_head * people / KWH_PER_TWH
    return pd.DataFrame(columns)


def data_centre_world_twh(rule: DataCentreRule, rest_of_world: pd.Series) -> pd.Series:
    """Return the world's data-centre TWh by year.

    To the last published year the path is the published one. From ``share_from`` data centres
    take a share of world electricity, themselves included. Between the two, a straight line.

    Args:
        rule: The assumption.
        rest_of_world: Every other use of electricity in the world, by year.
    """
    years = rest_of_world.index
    from_share = {
        year: rest_of_world[year] * share / (1.0 - share)
        for year in years
        if year >= rule.share_from
        for share in [logistic_share(rule.start_share, rule.ceiling, rule.speed, year - rule.share_from)]
    }
    known = {year: twh for year, twh in rule.twh.items() if year < rule.share_from} | from_share
    points = sorted(known)
    return pd.Series(np.interp(years, points, [known[year] for year in points]), index=years)


def demand_parts(
    start_twh: pd.Series,
    drivers: Mapping[str, pd.DataFrame],
    curve: NeedCurve,
    centres: DataCentreRule,
    extra: Mapping[str, pd.DataFrame] | None = None,
) -> dict[str, pd.DataFrame]:
    """Return {part: TWh by year and region}; the parts sum to the region's whole need.

    Args:
        start_twh: {region: TWh generated in the record's last year}, every use together.
        drivers: {region: income and population by year}, from the record's last year.
        curve: Electricity per head against income.
        centres: The data-centre assumption.
        extra: Parts worked out by other steps (cars, heating), in the same shape. They are
            added on top: a part here must be electricity the record's last year does not hold.
    """
    shares = region_shares(centres, start_twh)
    first_year = next(iter(drivers.values())).index[0]
    published = sorted(centres.twh)
    centres_now = shares * float(np.interp(first_year, published, [centres.twh[year] for year in published]))
    rest = other_uses(start_twh - centres_now, drivers, curve)
    added = dict(extra or {})
    world = rest.sum(axis="columns") + sum((part.sum(axis="columns") for part in added.values()), 0.0)
    centre_twh = data_centre_world_twh(centres, world)
    return {OTHER_USES: rest, DATA_CENTRES: pd.DataFrame({r: centre_twh * shares[r] for r in rest.columns})} | added


def total_demand(parts: Mapping[str, pd.DataFrame]) -> pd.DataFrame:
    """Return the sum of the parts: TWh by year and region."""
    tables = list(parts.values())
    return sum(tables[1:], tables[0])


def demand_drivers(history: pd.DataFrame, economy: pd.DataFrame, first_year: int) -> dict[str, pd.DataFrame]:
    """Return {region: income and population by year} from ``first_year`` to the walk's end."""
    return {
        str(region): region_drivers(history, economy, str(region)).loc[first_year:]
        for region in economy["region"].unique()
    }
