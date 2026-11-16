"""The electricity steps after the record: forward generation, capacity and use, from a ledger.

The two electricity steps of the walk (``jobs/walk_baseline.py``) read observed generation
by region, year and source, and stop where the record stops, in 2025. This module makes the
rows they read for the years after, from the parameters in
``data/baseline/electricity_forward.csv`` and the 2025 record. Nothing it makes is stored:
change a ledger row and the next walk sees it.

What it makes, per game region and year from 2026:

- **Generation by source**, in the shape of ``electricity_generation.csv``. Solar and
  wind's share follows an S-curve toward a ceiling; nuclear, hydro and the other clean
  sources are set in TWh; fossil is what remains (``engine.electricity.forward_generation_mix``).
- **Wind and solar capacity**, from that generation at each region's 2025 capacity factor.
  The recipes read it for the fleet's age, and its world total drives learning in cost
  (``jobs/technology_recipes.py``).
- **The factor on electricity bought**, its 2011–2025 trend carried on
  (``engine.electricity.electricity_use_path``).

**The total is an estimate.** Nuclear and hydro are set in TWh, so turning them into shares
needs each region's generation in the year. That is something the walk itself produces,
after the economy and use steps. Here it is estimated before the walk: the region's 2025
generation moved by its GDP growth and by the use path. The report job
(``jobs/forward_electricity.py``) says how far the walk's own generation ends up from it.

References:
  - docs/plans/03-baseline-walk.md — task 6
  - docs/plans/03-research.md — R27 (the S-curve and its rates), R29 (the ceiling)
"""

from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd

from redworlds.engine.electricity import electricity_use_path, forward_generation_mix, logistic_share
from redworlds.jobs.prepare_electricity import BASELINE_DATA
from redworlds.jobs.technology_recipes import WORLD, with_world

FORWARD_LEDGER = BASELINE_DATA / "electricity_forward.csv"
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
SOLAR_WIND: tuple[str, ...] = (SOLAR, WIND)
FOSSIL_CLASS: str = "fossil"

HOURS_PER_YEAR_THOUSANDS: float = 8.76  # TWh per GW-year
FORWARD_STATUS: str = "placeholder"
FORWARD_SOURCE: str = "Forward rule, data/baseline/electricity_forward.csv, from the 2025 record (Ember, CC BY 4.0)"


@dataclass(frozen=True)
class ForwardRule:
    """The parameters of the forward rule for one case, read from the ledger.

    Attributes:
        case: ``low``, ``central`` or ``high``.
        ceiling: Solar and wind's long-run share of generation.
        rate: The logistic rate per year.
        nuclear_multipliers: {year: nuclear generation over 2025}; 2025 is 1.
        use_measured_from: The year the use factor's trend is measured from.
        use_full_until: The last year the measured rate runs at full strength.
        use_fraction_after: The share of the measured rate kept after that.
    """

    case: str
    ceiling: float
    rate: float
    nuclear_multipliers: dict[int, float]
    use_measured_from: int
    use_full_until: int
    use_fraction_after: float


def load_forward_ledger(path: Path = FORWARD_LEDGER) -> pd.DataFrame:
    """Load the forward rule's ledger, checking its columns."""
    ledger = pd.read_csv(path, comment="#")
    if list(ledger.columns) != LEDGER_COLUMNS:
        raise ValueError(f"{path.name} must have the columns {LEDGER_COLUMNS}; found {list(ledger.columns)}")
    return ledger


def _value(ledger: pd.DataFrame, variable: str) -> float:
    """Return the one world value of a ledger variable."""
    rows = ledger[(ledger["variable"] == variable) & (ledger["region"] == WORLD)]
    if len(rows) != 1:
        raise ValueError(f"expected one {variable!r} row in the forward ledger, found {len(rows)}")
    return float(rows["value"].iloc[0])


def forward_rule(ledger: pd.DataFrame, case: str = CENTRAL) -> ForwardRule:
    """Return the rule's parameters for one case of the ceiling and its rate."""
    if case not in CASES:
        raise ValueError(f"unknown case {case!r}; the cases are {list(CASES)}")
    nuclear = ledger[ledger["variable"] == "nuclear_multiplier"]
    multipliers = {RECORD_LAST_YEAR: 1.0} | {
        int(y): float(v) for y, v in zip(nuclear["year"], nuclear["value"], strict=True)
    }
    return ForwardRule(
        case=case,
        ceiling=_value(ledger, f"solar_wind_ceiling_{case}"),
        rate=_value(ledger, f"solar_wind_speed_{case}"),
        nuclear_multipliers=multipliers,
        use_measured_from=int(_value(ledger, "use_rate_measured_from")),
        use_full_until=int(_value(ledger, "use_rate_full_until")),
        use_fraction_after=_value(ledger, "use_rate_fraction_after"),
    )


def nuclear_multiplier(rule: ForwardRule, year: int) -> float:
    """Return nuclear generation over 2025: straight lines between the ledger's years, level after the last."""
    years = sorted(rule.nuclear_multipliers)
    return float(np.interp(year, years, [rule.nuclear_multipliers[y] for y in years]))


def use_factor(rule: ForwardRule, factor_2025: float, year: int) -> float:
    """Return one region's factor on electricity bought in a forward year, from its 2025 factor."""
    if year < RECORD_LAST_YEAR:
        raise ValueError(f"the forward use path starts after {RECORD_LAST_YEAR}; got {year}")
    full_years = min(year, rule.use_full_until) - RECORD_LAST_YEAR
    reduced_years = max(year - rule.use_full_until, 0)
    measured_years = RECORD_LAST_YEAR - rule.use_measured_from
    return electricity_use_path(factor_2025, measured_years, full_years, reduced_years, rule.use_fraction_after)


def use_factors(rule: ForwardRule, factors_2025: Mapping[str, float], year: int) -> dict[str, float]:
    """Return {region: factor on electricity bought} for a forward year.

    Args:
        rule: The forward rule.
        factors_2025: The factors the use step found for 2025, from
            ``walk_baseline.held_use_factors(base, 2025, inputs)``.
        year: The year to build.
    """
    return {region: use_factor(rule, factor, year) for region, factor in factors_2025.items()}


def annual_path(economy: pd.DataFrame, variable: str, years: range) -> pd.DataFrame:
    """Return {region × year} of an economy variable, geometric between the ledger's years."""
    wide = economy[economy["variable"] == variable].pivot(index="year", columns="region", values="value")
    logs = np.log(wide.astype(float)).reindex(sorted({*wide.index, *years})).interpolate(method="index")
    return np.exp(logs).loc[list(years)]


def forward_generation(
    generation: pd.DataFrame,
    economy: pd.DataFrame,
    technology_class: Mapping[str, str],
    rule: ForwardRule,
    factors_2025: Mapping[str, float],
    last_year: int = LAST_YEAR,
) -> pd.DataFrame:
    """Return generation rows by region, year and source for every year after the record.

    Args:
        generation: Observed generation (``hindcast_electricity.load_generation_targets``).
        economy: GDP and population by region and year (``prepare_economy.load_economy``).
        technology_class: {electricity product: "clean" or "fossil"}.
        rule: The forward rule.
        factors_2025: {region: the use step's factor for 2025}.
        last_year: The last year to make.

    Returns:
        Rows with the columns ``region, year, variable, value, unit, status, source``, in
        TWh, for ``RECORD_LAST_YEAR + 1`` to ``last_year``. Each region's total is the
        estimate described in the module docstring.
    """
    years = range(RECORD_LAST_YEAR + 1, last_year + 1)
    path_years = range(RECORD_LAST_YEAR, last_year + 1)
    gdp = annual_path(economy, "GDP", path_years)
    population = annual_path(economy, "Population", path_years)
    start = generation[generation["year"] == RECORD_LAST_YEAR]
    fossil = [product for product, label in technology_class.items() if label == FOSSIL_CLASS]

    rows = []
    for region, region_rows in start.groupby("region"):
        start_twh = region_rows.set_index("variable")["value"].astype(float).to_dict()
        start_total = sum(start_twh.values())
        start_share = sum(start_twh.get(product, 0.0) for product in SOLAR_WIND) / start_total
        others = [p for p in start_twh if p not in (*SOLAR_WIND, NUCLEAR, HYDRO, *fossil)]
        use_2025 = factors_2025[region]
        for year in years:
            total = (
                start_total
                * gdp.loc[year, region]
                / gdp.loc[RECORD_LAST_YEAR, region]
                * use_factor(rule, use_2025, year)
                / use_2025
            )
            set_twh = {
                NUCLEAR: start_twh.get(NUCLEAR, 0.0) * nuclear_multiplier(rule, year),
                HYDRO: start_twh.get(HYDRO, 0.0)
                * population.loc[year, region]
                / population.loc[RECORD_LAST_YEAR, region],
            } | {product: start_twh[product] for product in others}
            share = logistic_share(start_share, rule.ceiling, rule.rate, year - RECORD_LAST_YEAR)
            mix = forward_generation_mix(start_twh, total, share, set_twh, SOLAR_WIND, fossil)
            rows += [{"region": region, "year": year, "variable": p, "value": twh} for p, twh in mix.items()]
    return pd.DataFrame(rows).assign(unit="TWh", status=FORWARD_STATUS, source=FORWARD_SOURCE)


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
    economy: pd.DataFrame,
    technology_class: Mapping[str, str],
    rule: ForwardRule,
    factors_2025: Mapping[str, float],
    last_year: int = LAST_YEAR,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Return (generation, capacity) extended past the record, ready for ``WalkInputs``.

    The generation table is regional (the walk adds the world itself); the capacity table
    carries world rows, as ``technology_recipes.load_capacity`` returns it.
    """
    forward = forward_generation(generation, economy, technology_class, rule, factors_2025, last_year)
    capacity_ahead = forward_capacity(generation, forward, capacity)
    return extended_generation(generation, forward), extended_capacity(capacity, capacity_ahead)
