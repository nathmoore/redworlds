"""The electricity mix after the record: clean supply given, fossil plants filling the gap.

The electricity steps of the walk (``jobs/walk_baseline.py``) read generation by region,
year and source, and the record stops in 2025. This module makes the rows they read for the
years after, from the parameters in ``data/baseline/electricity_forward.csv`` and the 2025
record. Nothing it makes is stored: change a ledger row and the next walk sees it.

**The need** for electricity comes from ``jobs/electricity_demand.py``, as TWh by region and
year. **The supply** is worked out here, per game region and year from 2026:

- *Solar and wind* take a share of what the other clean sources leave, on an S-curve toward a
  ceiling. The ceiling is what they can supply with that year's hours of battery
  (:func:`usable_share`), so it rises as storage is built. The speed is part shared by all and part the
  region's own (:func:`solar_wind_rate`). A region rich in hydro and nuclear has less
  left for them, and the rest is firm power.
- *Nuclear* is a world path. Half of what is added goes where nuclear plants already are, and half where the
  need for electricity grows by the path's last year (:func:`nuclear_twh`).
- *Hydro, bioenergy and geothermal* each go on growing at their region's own pace of the last ten
  years, and add a little less each year (:func:`steady_clean_twh`). Where one has shrunk it stays level.
- *Fusion*, a named assumption, starts small in its first year. The table has no fusion plant, so
  its electricity is carried by the nuclear product.
- *Coal, gas and oil* make what remains: first plants still standing (``engine/plant_stock.py``),
  at the hours they ran in 2025, then new ones like those the region has been building.

Clean supply is set by the walk's central need. Hand :func:`forward_generation` another need
beside it and only fossil generation moves, which is what a change in demand does to a grid
whose clean plants run whenever they can.

**Wind and solar capacity** follow from their generation at each region's 2025 capacity factor.
The recipes read it for the fleet's age, and its world total drives learning in cost
(``jobs/technology_recipes.py``).

References:
  - docs/plans/03-baseline-walk.md — tasks 6 and 10
  - docs/plans/04-power-pathways.md — the ceiling from storage, and the other clean sources
  - docs/plans/03-research.md — R27 (the S-curve and its rates), R29 (the ceiling), R9 (plant life),
    R28 (fusion)
"""

from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd

from redworlds.engine.electricity import (
    fading_growth,
    fitted_logistic_speed,
    forward_generation_mix,
    logistic_share,
)
from redworlds.engine.plant_stock import standing_capacity
from redworlds.jobs.electricity_demand import DataCentreRule
from redworlds.jobs.prepare_electricity import BASELINE_DATA
from redworlds.jobs.prepare_usable_solar_wind import UsableShares, load_usable_solar_wind
from redworlds.jobs.technology_recipes import WORLD, with_world

FORWARD_LEDGER = BASELINE_DATA / "electricity_forward.csv"
FOSSIL_CAPACITY = BASELINE_DATA / "fossil_capacity.csv"
LEDGER_COLUMNS: list[str] = [
    "step",
    "region",
    "year",
    "variable",
    "value",
    "unit",
    "status",
    "kind",
    "tier",
    "source",
    "licence",
]

RECORD_LAST_YEAR: int = 2025
LAST_YEAR: int = 2100
CASES: tuple[str, ...] = ("low", "central", "high")
CENTRAL: str = "central"

SOLAR: str = "Electricity by solar photovoltaic"
WIND: str = "Electricity by wind"
NUCLEAR: str = "Electricity by nuclear"
HYDRO: str = "Electricity by hydro"
COAL: str = "Electricity by coal"
GAS: str = "Electricity by gas"
OIL: str = "Electricity by petroleum and other oil derivatives"
SOLAR_WIND: tuple[str, ...] = (SOLAR, WIND)
FOSSIL: tuple[str, ...] = (COAL, GAS, OIL)
FOSSIL_CLASS: str = "fossil"

# A dry or a wet year moves hydro by more than a year's building does, so a pace is read between two averages.
PACE_AVERAGE_YEARS: int = 5
HOURS_PER_YEAR_THOUSANDS: float = 8.76  # TWh per GW-year
# Fusion's capacity grows with the cube of the years since its first plant: with 100 GW in 2100
# from a start in 2060 that is 5 GW in 2075, the path research note R28 gives.
FUSION_GROWTH_POWER: float = 3.0
FORWARD_STATUS: str = "provisional"
FORWARD_SOURCE: str = "Forward rule, data/baseline/electricity_forward.csv, from the 2025 record (Ember, CC BY 4.0)"


@dataclass(frozen=True)
class FusionRule:
    """Fusion for one case: its first year, GW in 2100, most of world electricity, and hours."""

    first_year: int
    gw_2100: float
    ceiling: float
    capacity_factor: float


@dataclass(frozen=True)
class CleanPace:
    """How hydro, bioenergy and geothermal grow: at the record's pace, less each year.

    Attributes:
        early: The middle year of the record's first five-year average.
        late: The middle year of its last one.
        halves_every: Years in which the yearly addition halves.
    """

    early: int
    late: int
    halves_every: float


@dataclass(frozen=True)
class ForwardRule:
    """The parameters of the forward rule for one case, read from the ledger.

    Attributes:
        case: ``low``, ``central`` or ``high``: solar and wind's ceiling and rate, and the battery hours.
        ceiling: The most that is built, as a share of what the other clean sources leave, however
            much storage there is. 1 where nothing but storage holds solar and wind back.
        rate: The logistic rate per year that every region shares.
        own_pace: Weight on the region's own rate, fitted to its record; the shared one has the rest.
        own_pace_since: The first year of the record that rate is fitted to.
        battery_hours: {year: hours of average use the world's batteries hold}.
        battery_hours_per_gw: Hours a battery gives at full power; read by the report in ``jobs/firm_power.py``.
        usable: {region: {battery hours: share of the need solar and wind can meet}}.
        nuclear_multipliers: {year: world nuclear generation over 2025}; 2025 is 1.
        nuclear_to_plants: Share of the added nuclear that goes where plants are; the rest follows need.
        clean_pace: How hydro, bioenergy and geothermal grow.
        plant_life: {fossil product: years a plant lasts}.
        new_plant_since: New fossil plant is divided as the capacity added since this year.
        fusion: The fusion assumption.
        data_centres: The data-centre assumption, read by ``jobs/electricity_demand.py``.
    """

    case: str
    ceiling: float
    rate: float
    own_pace: float
    own_pace_since: int
    battery_hours: dict[int, float]
    battery_hours_per_gw: float
    usable: UsableShares
    nuclear_multipliers: dict[int, float]
    nuclear_to_plants: float
    clean_pace: CleanPace
    plant_life: dict[str, int]
    new_plant_since: int
    fusion: FusionRule
    data_centres: DataCentreRule


def load_forward_ledger(path: Path = FORWARD_LEDGER) -> pd.DataFrame:
    """Load the forward rule's ledger, checking its columns."""
    ledger = pd.read_csv(path, comment="#")
    if list(ledger.columns) != LEDGER_COLUMNS:
        raise ValueError(f"{path.name} must have the columns {LEDGER_COLUMNS}; found {list(ledger.columns)}")
    return ledger


def load_fossil_capacity(path: Path = FOSSIL_CAPACITY) -> pd.DataFrame:
    """Load installed coal, gas and oil capacity: ``region, year, variable, value`` in GW."""
    return pd.read_csv(path, comment="#")[["region", "year", "variable", "value"]]


def _value(ledger: pd.DataFrame, variable: str) -> float:
    """Return the one world value of a ledger variable."""
    rows = ledger[(ledger["variable"] == variable) & (ledger["region"] == WORLD)]
    if len(rows) != 1:
        raise ValueError(f"expected one {variable!r} row in the forward ledger, found {len(rows)}")
    return float(rows["value"].iloc[0])


def _by_year(ledger: pd.DataFrame, variable: str) -> dict[int, float]:
    """Return {year: value} of a ledger variable."""
    rows = ledger[ledger["variable"] == variable]
    return {int(year): float(value) for year, value in zip(rows["year"], rows["value"], strict=True)}


def _check_case(case: str) -> None:
    """Refuse a case that does not exist."""
    if case not in CASES:
        raise ValueError(f"unknown case {case!r}; the cases are {list(CASES)}")


def data_centre_rule(ledger: pd.DataFrame, case: str = CENTRAL) -> DataCentreRule:
    """Return the data-centre assumption for one case."""
    _check_case(case)
    shares = ledger[ledger["variable"] == "data_centre_region_share"]
    return DataCentreRule(
        twh=_by_year(ledger, "data_centre_electricity"),
        share_from=int(_value(ledger, "data_centre_share_from")),
        start_share=_value(ledger, f"data_centres_start_{case}"),
        speed=_value(ledger, f"data_centres_speed_{case}"),
        ceiling=_value(ledger, f"data_centres_ceiling_{case}"),
        region_shares=shares.set_index("region")["value"].astype(float).to_dict(),
    )


def fusion_rule(ledger: pd.DataFrame, case: str = CENTRAL) -> FusionRule:
    """Return the fusion assumption for one case."""
    _check_case(case)
    return FusionRule(
        first_year=int(_value(ledger, f"fusion_start_{case}")),
        gw_2100=_value(ledger, f"fusion_speed_{case}"),
        ceiling=_value(ledger, f"fusion_ceiling_{case}"),
        capacity_factor=_value(ledger, "fusion_capacity_factor"),
    )


def forward_rule(
    ledger: pd.DataFrame,
    case: str = CENTRAL,
    data_centres: str = CENTRAL,
    fusion: str = CENTRAL,
    usable: UsableShares | None = None,
) -> ForwardRule:
    """Return the rule's parameters: a case each for solar and wind, data centres and fusion.

    ``usable`` is what solar and wind can supply by hours of battery; the table on file if not given.
    """
    _check_case(case)
    return ForwardRule(
        case=case,
        ceiling=_value(ledger, f"solar_wind_ceiling_{case}"),
        rate=_value(ledger, f"solar_wind_speed_{case}"),
        own_pace=_value(ledger, f"solar_wind_own_pace_{case}"),
        own_pace_since=int(_value(ledger, "solar_wind_own_pace_since")),
        battery_hours=_by_year(ledger, f"battery_hours_{case}"),
        battery_hours_per_gw=_value(ledger, "battery_hours_per_gw"),
        usable=load_usable_solar_wind() if usable is None else usable,
        nuclear_multipliers={RECORD_LAST_YEAR: 1.0} | _by_year(ledger, "nuclear_multiplier"),
        nuclear_to_plants=_value(ledger, "new_nuclear_where_plants_are"),
        clean_pace=CleanPace(
            early=int(_value(ledger, "other_clean_pace_from")),
            late=int(_value(ledger, "other_clean_pace_to")),
            halves_every=_value(ledger, "other_clean_pace_halves_every"),
        ),
        plant_life={
            COAL: int(_value(ledger, "coal_plant_life")),
            GAS: int(_value(ledger, "gas_plant_life")),
            OIL: int(_value(ledger, "oil_plant_life")),
        },
        new_plant_since=int(_value(ledger, "new_fossil_plant_like_that_built_since")),
        fusion=fusion_rule(ledger, fusion),
        data_centres=data_centre_rule(ledger, data_centres),
    )


def usable_share(rule: ForwardRule, region: str, year: int) -> float:
    """Return the share of what other clean supply leaves that solar and wind can reach in one region and year.

    The year's hours of battery, on straight lines between the ledger's years, set how much of a steady need
    they can meet there. The world's average stands in for a region the table does not name.
    """
    years = sorted(rule.battery_hours)
    hours = float(np.interp(year, years, [rule.battery_hours[y] for y in years]))
    shares = rule.usable.get(region, rule.usable[WORLD])
    levels = sorted(shares)
    return min(rule.ceiling, float(np.interp(hours, levels, [shares[level] for level in levels])))


def solar_wind_rate(rule: ForwardRule, generation: pd.DataFrame, region: str) -> float:
    """Return a region's yearly rate toward solar and wind's ceiling: part its own record's, part the shared one.

    Early growth looks faster than it lasts, so a region's own rate overshoots when it is carried on, and the shared
    one hides real differences. ``rule.own_pace`` is the weight between them. A region with no solar and wind in some
    year of the record, or one already past what its batteries allow, has no rate to fit and takes the shared one.
    """
    if rule.own_pace == 0.0:
        return rule.rate
    ceiling = usable_share(rule, region, RECORD_LAST_YEAR)
    record = generation[
        (generation["region"] == region) & generation["year"].between(rule.own_pace_since, RECORD_LAST_YEAR)
    ]
    shares = {
        int(year): solar_wind_share_of_room(rows.set_index("variable")["value"].astype(float).to_dict())
        for year, rows in record.groupby("year")
    }
    if not all(0.0 < share < ceiling for share in shares.values()):
        return rule.rate
    return rule.own_pace * fitted_logistic_speed(shares, ceiling) + (1.0 - rule.own_pace) * rule.rate


def nuclear_multiplier(rule: ForwardRule, year: int) -> float:
    """Return world nuclear generation over 2025: straight lines between the ledger's years, level after the last."""
    years = sorted(rule.nuclear_multipliers)
    return float(np.interp(year, years, [rule.nuclear_multipliers[y] for y in years]))


def nuclear_twh(rule: ForwardRule, start_twh: pd.Series, demand: pd.DataFrame) -> pd.DataFrame:
    """Return nuclear TWh by year and region: today's plants kept up, and the world's new ones shared out.

    A country with plants has the sites, the trained people and the rules to build more; a country that needs
    more electricity has the reason to. ``rule.nuclear_to_plants`` is the weight on the first.

    Args:
        rule: The forward rule.
        start_twh: {region: nuclear TWh in 2025}.
        demand: TWh needed by year and region, from 2025.
    """
    growth = (demand.loc[max(rule.nuclear_multipliers)] - demand.loc[RECORD_LAST_YEAR]).clip(lower=0.0)
    by_plants = start_twh / start_twh.sum() if start_twh.sum() > 0.0 else start_twh
    by_need = growth / growth.sum() if growth.sum() > 0.0 else by_plants
    shares = rule.nuclear_to_plants * by_plants + (1.0 - rule.nuclear_to_plants) * by_need
    added = {year: float(start_twh.sum()) * (nuclear_multiplier(rule, year) - 1.0) for year in demand.index}
    return pd.DataFrame({region: start_twh[region] + pd.Series(added) * shares[region] for region in demand.columns})


def record_pace(record: pd.DataFrame, pace: CleanPace) -> pd.Series:
    """Return TWh added a year by region, between two five-year averages of the record; zero where it fell.

    Args:
        record: One source's TWh by year and region.
        pace: The middle years of the two averages.
    """
    half = PACE_AVERAGE_YEARS // 2
    early, late = (record.reindex(range(year - half, year + half + 1)) for year in (pace.early, pace.late))
    if early.isna().any(axis=None) or late.isna().any(axis=None):
        raise ValueError(f"the record does not cover five years around {pace.early} and {pace.late}")
    return ((late.mean() - early.mean()) / (pace.late - pace.early)).clip(lower=0.0)


def steady_clean_twh(generation: pd.DataFrame, product: str, pace: CleanPace, years: list[int]) -> pd.DataFrame:
    """Return one clean source's TWh by year and region: 2025's, and growth that fades (``fading_growth``)."""
    rows = generation[generation["variable"] == product]
    record = rows.pivot_table(index="year", columns="region", values="value", aggfunc="sum", fill_value=0.0)
    yearly = record_pace(record, pace)
    added = [fading_growth(1.0, pace.halves_every, year - RECORD_LAST_YEAR) for year in years]
    return pd.DataFrame(
        {region: record.loc[RECORD_LAST_YEAR, region] + yearly[region] * np.array(added) for region in record.columns},
        index=years,
    )


def fusion_twh(rule: FusionRule, world_demand: pd.Series) -> pd.Series:
    """Return the world's fusion generation by year, never above its ceiling share of electricity."""
    since_start = np.clip(world_demand.index.to_numpy(dtype=float) - rule.first_year, 0.0, None)
    span = max(LAST_YEAR - rule.first_year, 1)
    gw = rule.gw_2100 * (since_start / span) ** FUSION_GROWTH_POWER
    made = pd.Series(gw * rule.capacity_factor * HOURS_PER_YEAR_THOUSANDS, index=world_demand.index)
    return made.clip(upper=rule.ceiling * world_demand)


def fossil_fleet(
    rule: ForwardRule, capacity: pd.DataFrame, start_twh: Mapping[str, float], last_year: int = LAST_YEAR
) -> tuple[pd.DataFrame, dict[str, float]]:
    """Return what one region's fossil plants can make, and what its new plants are.

    Args:
        rule: The forward rule.
        capacity: The region's installed capacity rows.
        start_twh: {product: TWh the region made in 2025}.
        last_year: The last year to give.

    Returns:
        TWh that plants still standing would make at 2025's hours, by year and fossil product;
        and {fossil product: its share of what new plants make}, from the capacity added since
        ``new_plant_since`` (from 2025's fossil mix where none was).
    """
    wide = capacity.pivot(index="year", columns="variable", values="value").loc[:RECORD_LAST_YEAR]
    standing, added = {}, {}
    for product in FOSSIL:
        twh, gw = start_twh.get(product, 0.0), wide[product]
        per_gw = twh / float(gw.iloc[-1]) if gw.iloc[-1] > 0.0 else 0.0
        standing[product] = standing_capacity(gw, rule.plant_life[product], last_year) * per_gw
        added[product] = max(float(gw.iloc[-1] - gw[rule.new_plant_since]), 0.0) * per_gw
    weights = added if sum(added.values()) > 0.0 else {p: start_twh.get(p, 0.0) for p in FOSSIL}
    total = sum(weights.values())
    shares = {p: weight / total for p, weight in weights.items()} if total > 0.0 else {COAL: 0.0, GAS: 1.0, OIL: 0.0}
    return pd.DataFrame(standing), shares


def _start_mix(generation: pd.DataFrame) -> dict[str, dict[str, float]]:
    """Return {region: {product: TWh}} in the record's last year."""
    start = generation[generation["year"] == RECORD_LAST_YEAR]
    return {
        str(region): rows.set_index("variable")["value"].astype(float).to_dict()
        for region, rows in start.groupby("region")
    }


def start_totals(generation: pd.DataFrame) -> pd.Series:
    """Return {region: TWh generated in the record's last year}."""
    return pd.Series({region: sum(mix.values()) for region, mix in _start_mix(generation).items()})


def solar_wind_share_of_room(twh: Mapping[str, float]) -> float:
    """Return solar and wind's share of what the other clean sources leave: of solar, wind and fossil together."""
    solar_wind = sum(twh.get(product, 0.0) for product in SOLAR_WIND)
    room = solar_wind + sum(twh.get(product, 0.0) for product in FOSSIL)
    return solar_wind / room if room > 0.0 else 0.0


def forward_generation(
    generation: pd.DataFrame,
    technology_class: Mapping[str, str],
    rule: ForwardRule,
    demand: pd.DataFrame,
    fossil_capacity: pd.DataFrame,
    clean_planned_for: pd.DataFrame | None = None,
) -> pd.DataFrame:
    """Return generation rows by region, year and source for every year after the record.

    Args:
        generation: Observed generation (``hindcast_electricity.load_generation_targets``).
        technology_class: {electricity product: "clean" or "fossil"}.
        rule: The forward rule.
        demand: TWh each region needs, by year and region, from 2025.
        fossil_capacity: Installed fossil capacity (:func:`load_fossil_capacity`).
        clean_planned_for: The need clean supply was planned for, where that is not ``demand``.
            Clean supply then stays where the plan puts it and fossil generation takes the
            difference.

    Returns:
        Rows with the columns ``region, year, variable, value, unit, status, source``, in
        TWh. Each region's sources sum to its need.
    """
    _check_fossil(technology_class)
    planned = demand if clean_planned_for is None else clean_planned_for
    years = [year for year in demand.index if year > RECORD_LAST_YEAR]
    mixes = _start_mix(generation)
    nuclear = nuclear_twh(rule, pd.Series({r: mix.get(NUCLEAR, 0.0) for r, mix in mixes.items()}), planned)
    fusion = fusion_twh(rule.fusion, planned.sum(axis="columns"))

    others = sorted({p for mix in mixes.values() for p in mix} - {*SOLAR_WIND, NUCLEAR, *FOSSIL})
    steady = {product: steady_clean_twh(generation, product, rule.clean_pace, years) for product in others}

    rows = []
    for region, start_twh in mixes.items():
        start_share = solar_wind_share_of_room(start_twh)
        rate = solar_wind_rate(rule, generation, region)
        region_capacity = fossil_capacity[fossil_capacity["region"] == region]
        standing, new_plant = fossil_fleet(rule, region_capacity, start_twh, max(years))
        for year in years:
            fusion_here = fusion[year] * planned.loc[year, region] / planned.loc[year].sum()
            set_twh = {NUCLEAR: float(nuclear.loc[year, region]) + fusion_here} | {
                product: float(steady[product].loc[year, region]) for product in others if product in start_twh
            }
            share = logistic_share(start_share, usable_share(rule, region, year), rate, year - RECORD_LAST_YEAR)
            mix = forward_generation_mix(
                start_twh,
                float(demand.loc[year, region]),
                share * max(float(planned.loc[year, region]) - sum(set_twh.values()), 0.0),
                set_twh,
                SOLAR_WIND,
                standing.loc[year].to_dict(),
                new_plant,
            )
            rows += [{"region": region, "year": year, "variable": p, "value": twh} for p, twh in mix.items()]
    return pd.DataFrame(rows).assign(unit="TWh", status=FORWARD_STATUS, source=FORWARD_SOURCE)


def _check_fossil(technology_class: Mapping[str, str]) -> None:
    """Refuse a fossil product the plant rule has no life for."""
    unknown = {product for product, label in technology_class.items() if label == FOSSIL_CLASS} - set(FOSSIL)
    if unknown:
        raise ValueError(f"no plant life for the fossil products {sorted(unknown)}")


def forward_capacity(generation: pd.DataFrame, forward: pd.DataFrame, capacity: pd.DataFrame) -> pd.DataFrame:
    """Return wind and solar capacity rows for the forward years, at each region's 2025 capacity factor.

    Args:
        generation: Observed generation, with 2025 rows.
        forward: Forward generation, from :func:`forward_generation`.
        capacity: Installed capacity by region, year and product (world rows are ignored).
    """
    rows = []
    for technology in SOLAR_WIND:
        built = capacity[(capacity["variable"] == technology) & (capacity["year"] == RECORD_LAST_YEAR)]
        generated = generation[(generation["variable"] == technology) & (generation["year"] == RECORD_LAST_YEAR)]
        factor = (
            generated.set_index("region")["value"] / (built.set_index("region")["value"] * HOURS_PER_YEAR_THOUSANDS)
        ).drop(WORLD, errors="ignore")
        ahead = forward[forward["variable"] == technology]
        for region, year, twh in zip(ahead["region"], ahead["year"], ahead["value"], strict=True):
            rows.append(
                {
                    "region": region,
                    "year": year,
                    "variable": technology,
                    "value": twh / (factor[region] * HOURS_PER_YEAR_THOUSANDS),
                }
            )
    return pd.DataFrame(rows)


def extended_capacity(capacity: pd.DataFrame, forward: pd.DataFrame) -> pd.DataFrame:
    """Return the capacity table with the forward rows added and the world rows summed again."""
    regional = capacity[capacity["region"] != WORLD][["region", "year", "variable", "value"]]
    return with_world(pd.concat([regional, forward], ignore_index=True))


def extended_generation(generation: pd.DataFrame, forward: pd.DataFrame) -> pd.DataFrame:
    """Return the observed generation table with the forward rows appended."""
    return pd.concat([generation, forward], ignore_index=True)


def forward_electricity_tables(
    generation: pd.DataFrame,
    capacity: pd.DataFrame,
    technology_class: Mapping[str, str],
    rule: ForwardRule,
    demand: pd.DataFrame,
    fossil_capacity: pd.DataFrame,
    clean_planned_for: pd.DataFrame | None = None,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Return (generation, capacity) extended past the record, ready for ``WalkInputs``.

    The generation table is regional (the walk adds the world itself); the capacity table
    carries world rows, as ``technology_recipes.load_capacity`` returns it. ``clean_planned_for``
    is passed to :func:`forward_generation`.
    """
    forward = forward_generation(generation, technology_class, rule, demand, fossil_capacity, clean_planned_for)
    capacity_ahead = forward_capacity(generation, forward, capacity)
    return extended_generation(generation, forward), extended_capacity(capacity, capacity_ahead)
