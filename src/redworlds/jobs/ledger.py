"""The ledger: one shape for every input table of the baseline walk, and a report of what it holds.

Every table the walk reads as an input carries the same core columns (``CORE_COLUMNS``):
what the value is, its unit, where it came from, and three labels that say how far to trust
it. ``status`` says how settled the value is, ``kind`` whether it is background or one of
this project's named assumptions, and ``tier`` whether it is committed here or restated
from a published report. ``load_ledger_table`` reads one table and checks its shape;
``load_ledger`` does so for every table and checks that the thirteen steps of the walk are
each named by some row.

A named assumption with a curve carries three dials, each in three cases:
``<name>_start_<case>``, ``<name>_speed_<case>``, ``<name>_ceiling_<case>``, where case is
``central``, ``low`` or ``high``. A table that has any of a name's dials must have all nine.

This is a shape check, not a framework: it reads no values into the walk. Run it with
``just ledger`` to print, for each step, the tables that hold rows for it, and the table of
named assumptions.

References:
  - docs/plans/03-baseline-walk.md — task 7
  - docs/design/technology_change.md — named assumptions, dials and cases
"""

import re
from collections.abc import Mapping
from pathlib import Path

import pandas as pd

from redworlds.jobs.prepare_electricity import BASELINE_DATA

CORE_COLUMNS: tuple[str, ...] = ("variable", "value", "unit", "status", "kind", "tier", "source", "licence")

# status: how settled a value is.
STATUSES: tuple[str, ...] = (
    "ready",  # a published or observed figure, used as published
    "provisional",  # a published figure chosen from a range or derived from one, or a fit
    "placeholder",  # this project's crude assumption, to be replaced
    "held",  # a step held at a past year
    "stated",  # written down and read by no step yet
    "open",  # a dial named, value not yet set
)
# kind: what sort of value it is.
KINDS: tuple[str, ...] = (
    "background",  # follows a published path, or the table as it stands
    "named assumption",  # this project's own, stated with low and high values either side
)
# tier: where the value comes from.
TIERS: tuple[str, ...] = (
    "committed",  # this project's own row, or computed from data committed here
    "read off",  # restated from a published report
    "fetched",  # from a file fetched, not committed
)

# Not in the list, and why:
#   comparison.csv           a comparison, never an input
#   sector_co2.csv and
#   electricity_observed.csv the record the walk is checked against
#   technology_cards.csv     read by no step
#   gdp_growth_outlook.csv   the fallback GDP source, read by prepare_economy into economy.csv
#   intensity_outliers.csv   a diagnostic
#   usable_solar_wind_world.csv   six figures in one column, sourced in its header
#   the concordances         maps, not values
# The stated rows: steps not yet built and named assumptions no built step reads yet.
STATED_LEDGER: Path = BASELINE_DATA / "ledger.csv"
LEDGER_TABLES: tuple[Path, ...] = tuple(
    BASELINE_DATA / name
    for name in (
        "economy.csv",
        "income_elasticities.csv",
        "electricity_generation.csv",
        "electricity_capacity.csv",
        "technology_costs.csv",
        "electricity_forward.csv",
        "electricity_demand.csv",
        "fossil_capacity.csv",
        "held_steps.csv",
        "materials.csv",
        "road_need.csv",
        "road_transport.csv",
        "buildings_need.csv",
        "buildings.csv",
        "aviation_shipping_need.csv",
        "aviation_shipping.csv",
        "other_fuel_need.csv",
        "intensity_rates.csv",
        "ledger.csv",
    )
)

THIRTEEN_STEPS: dict[int, str] = {
    1: "Economy size",
    2: "Spending mix",
    3: "Food and diet",
    4: "General productivity",
    5: "Clean electricity supply",
    6: "Road transport",
    7: "Heating and buildings",
    8: "Industry energy",
    9: "Aviation and shipping",
    10: "Methane and nitrous oxide",
    11: "Data centres",
    12: "Capital",
    13: "Trade",
}

# The step column's values, and the steps of the thirteen each one belongs to.
CRUDE_INTENSITY: str = "crude_intensity"
CAPTURE_REMOVAL: str = "capture_removal"
STEP_IDS: dict[str, tuple[int, ...]] = {
    "economy": (1,),
    "spending": (2,),
    "spending_mix": (2,),
    "food_diet": (3,),
    "general_productivity": (4,),
    "electricity": (5,),
    "electricity_mix": (5,),
    "electricity_use": (5,),
    "road_transport": (6,),
    "buildings": (7,),
    "industry": (8,),
    "materials": (8,),
    "aviation_shipping": (9,),
    "other_fuel": (4, 8),  # the rest of industry, heat plants, farms, rail and waste
    "other_gases": (10,),
    "data_centres": (11,),
    "capital": (12,),
    "trade": (13,),
    CAPTURE_REMOVAL: (),  # outside the table: not one of the thirteen
    CRUDE_INTENSITY: (4, 8),  # the placeholder that stands in for them
}

# technology_costs.csv has no step column: its rows are the cost of building clean electricity.
DEFAULT_STEPS: dict[str, str] = {"technology_costs.csv": "electricity"}

DIAL_PATTERN = re.compile(r"^(?P<name>.+)_(?P<dial>start|speed|ceiling)_(?P<case>central|low|high)$")
DIALS: tuple[str, ...] = ("start", "speed", "ceiling")
CASES: tuple[str, ...] = ("central", "low", "high")
MAX_ROWS_SHOWN: int = 5


def _problem(path: Path, what: str, bad: pd.Series) -> ValueError:
    """Return the error for rows marked ``True`` in ``bad``: the file, the problem, and up to five row numbers."""
    rows = [int(i) + 1 for i in bad.index[bad]][:MAX_ROWS_SHOWN]
    return ValueError(f"{path.name}: {what} (data rows {rows})")


def _check_allowed(table: pd.DataFrame, path: Path, column: str, allowed: tuple[str, ...]) -> None:
    """Raise if any value of ``column`` is not one of ``allowed``."""
    bad = ~table[column].isin(allowed)
    if bad.any():
        found = sorted({str(v) for v in table.loc[bad, column]})
        raise _problem(path, f"{column} has values {found}; allowed are {list(allowed)}", bad)


def _check_dials(table: pd.DataFrame, path: Path) -> None:
    """Raise if a named assumption has some of its nine dials but not all."""
    present: dict[str, set[tuple[str, str]]] = {}
    for variable in table["variable"].astype(str):
        match = DIAL_PATTERN.match(variable)
        if match:
            present.setdefault(match["name"], set()).add((match["dial"], match["case"]))
    for name, found in present.items():
        missing = [f"{name}_{dial}_{case}" for dial in DIALS for case in CASES if (dial, case) not in found]
        if missing:
            raise ValueError(f"{path.name}: named assumption {name!r} is missing dial rows {missing}")


def _check_step_ids(table: pd.DataFrame, path: Path) -> None:
    """Raise if the step column holds a step id the ledger does not know."""
    if "step" not in table.columns:
        return
    bad = ~table["step"].isin(list(STEP_IDS))
    if bad.any():
        found = sorted({str(v) for v in table.loc[bad, "step"]})
        raise _problem(path, f"step has unknown ids {found}; known are {sorted(STEP_IDS)}", bad)


def load_ledger_table(path: Path) -> pd.DataFrame:
    """Read one input table and check its shape.

    Checks the core columns, the allowed status, kind and tier values, that every row has a
    value unless its status is ``open``, that each named assumption has all nine dial rows,
    and that any step ids are known. A table with no data rows is allowed.

    Raises:
        ValueError: Naming the file, the problem, the bad values and up to five row numbers.
    """
    table = pd.read_csv(path, comment="#")
    missing = [column for column in CORE_COLUMNS if column not in table.columns]
    if missing:
        raise ValueError(f"{path.name}: missing core columns {missing}; found {list(table.columns)}")
    _check_allowed(table, path, "status", STATUSES)
    _check_allowed(table, path, "kind", KINDS)
    _check_allowed(table, path, "tier", TIERS)
    blank = table["value"].isna() & (table["status"] != "open")
    if blank.any():
        raise _problem(path, "value is blank on a row whose status is not open", blank)
    _check_dials(table, path)
    _check_step_ids(table, path)
    return table


def _step_ids_of(table: pd.DataFrame, name: str) -> pd.Series:
    """Return each row's step id: its step column, or the table's default step when it has none."""
    if "step" in table.columns:
        return table["step"].astype(str)
    return pd.Series(DEFAULT_STEPS[name], index=table.index)


def steps_named(tables: Mapping[str, pd.DataFrame]) -> set[int]:
    """Return the numbers of the thirteen steps that some row of some table names.

    Raises:
        ValueError: If a row names a step id the ledger does not know.
    """
    named: set[int] = set()
    for name, table in tables.items():
        if table.empty:
            continue
        for step in set(_step_ids_of(table, name)):
            if step not in STEP_IDS:
                raise ValueError(f"{name}: unknown step id {step!r}; known are {sorted(STEP_IDS)}")
            named.update(STEP_IDS[step])
    return named


def check_all_steps_named(tables: Mapping[str, pd.DataFrame]) -> None:
    """Raise if any of the thirteen steps has no row in any table."""
    absent = sorted(set(THIRTEEN_STEPS) - steps_named(tables))
    if absent:
        raise ValueError(f"no table names step(s) {[f'{n} {THIRTEEN_STEPS[n]}' for n in absent]}")


def load_ledger(paths: tuple[Path, ...] = LEDGER_TABLES) -> dict[str, pd.DataFrame]:
    """Load every input table, keyed by file name, checking each and that all thirteen steps are named."""
    tables = {path.name: load_ledger_table(path) for path in paths}
    check_all_steps_named(tables)
    return tables


def named_assumptions(tables: Mapping[str, pd.DataFrame]) -> pd.DataFrame:
    """Return one row per named assumption and dial, from every table's dial rows.

    Columns: name, dial, central, low, high, unit (the central row's), status (the central
    row's) and table. A dial whose value is not set has a missing value.
    """
    records: list[dict[str, object]] = []
    for table_name, table in tables.items():
        parsed = table["variable"].astype(str).str.extract(DIAL_PATTERN)
        dial_rows = table[parsed["name"].notna()].join(parsed)
        for (name, dial), group in dial_rows.groupby(["name", "dial"], sort=False):
            by_case = group.set_index("case")
            records.append(
                {
                    "name": name,
                    "dial": dial,
                    **{case: pd.to_numeric(by_case.loc[case, "value"], errors="coerce") for case in CASES},
                    "unit": by_case.loc["central", "unit"],
                    "status": by_case.loc["central", "status"],
                    "table": table_name,
                }
            )
    columns = ["name", "dial", *CASES, "unit", "status", "table"]
    return pd.DataFrame(records, columns=columns)


def _status_counts(rows: pd.DataFrame) -> str:
    """Return row counts by status as one line, e.g. ``3 stated, 1 open``."""
    counts = rows["status"].value_counts()
    return ", ".join(f"{count} {status}" for status, count in counts.items())


def _step_lines(tables: Mapping[str, pd.DataFrame], number: int) -> list[str]:
    """Return the report lines for one of the thirteen steps: each table with rows for it."""
    lines = []
    for name, table in tables.items():
        if table.empty:
            continue
        step_ids = _step_ids_of(table, name)
        belongs = step_ids.map(lambda step: number in STEP_IDS[step])
        crude = step_ids == CRUDE_INTENSITY
        for rows, note in (
            (table[belongs & ~crude], ""),
            (table[belongs & crude], " (crude intensity, stands in for it)"),
        ):
            if not rows.empty:
                lines.append(f"    {name}: {_status_counts(rows)}{note}")
    return lines or ["    no rows"]


def ledger_report(tables: Mapping[str, pd.DataFrame]) -> str:
    """Return the report: the thirteen steps and their tables, capture and removal, the named assumptions."""
    out = ["The thirteen steps and the tables that carry rows for them", ""]
    for number, title in THIRTEEN_STEPS.items():
        out.append(f"  {number}. {title}")
        out.extend(_step_lines(tables, number))
    out.append("")
    outside = [
        f"    {name}: {_status_counts(table[table['step'] == CAPTURE_REMOVAL])}"
        for name, table in tables.items()
        if "step" in table.columns and (table["step"] == CAPTURE_REMOVAL).any()
    ]
    out.extend(["Capture and removal: outside the table", *outside, "", "Named assumptions: central (low, high) unit"])
    for _, row in named_assumptions(tables).iterrows():
        central, low, high = (_show(row[case]) for case in CASES)
        out.append(f"  {row['name']} {row['dial']}: {central} (low {low}, high {high}) {row['unit']}")
    return "\n".join(out)


def _show(value: float) -> str:
    """Return a dial value as text; ``not set`` for a dial left open."""
    return "not set" if pd.isna(value) else f"{value:g}"


def main() -> None:
    """Load every input table, check it, and print the ledger report."""
    print(ledger_report(load_ledger()))


if __name__ == "__main__":
    main()
