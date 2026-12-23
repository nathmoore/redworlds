"""Carbon captured at plants and removed from the air: subtracted from the walk's CO2, outside the table.

Neither is an industry the 2011 table holds, so neither can be a step of the walk. The walk gives
CO2 before them, and this module takes them off afterwards. Both are named assumptions with a low,
a central and a high case in ``data/baseline/ledger.csv``: the year each starts, and the amount a
year it reaches in 2100. It grows in a straight line between the two and is zero before the start.

Both are world figures. Nothing here says which region's CO2 is captured.

References:
  - docs/plans/03-research.md — R28 (the amounts), R30 (the seven models that ran Medium)
  - docs/design/assumptions.md — capture and removal
"""

import numpy as np
import pandas as pd

from redworlds.jobs.ledger import CAPTURE_REMOVAL, STATED_LEDGER, load_ledger_table

CAPTURE: str = "capture"
REMOVAL: str = "removal"
KINDS: tuple[str, ...] = (CAPTURE, REMOVAL)
CASES: tuple[str, ...] = ("low", "central", "high")
CENTRAL: str = "central"
LAST_YEAR: int = 2100


def rising_from(start_year: int, amount_2100: float, years: pd.Index) -> pd.Series:
    """Return Gt a year: zero to ``start_year``, then a straight line to ``amount_2100`` in 2100."""
    if start_year >= LAST_YEAR:
        raise ValueError(f"the start must be before {LAST_YEAR}; got {start_year}")
    share = (years.to_numpy(dtype=float) - start_year) / (LAST_YEAR - start_year)
    return pd.Series(np.clip(share, 0.0, None) * amount_2100, index=years)


def _dial(ledger: pd.DataFrame, name: str) -> float:
    """Return the one value of a dial, such as ``capture_speed_central``."""
    rows = ledger[(ledger["step"] == CAPTURE_REMOVAL) & (ledger["variable"] == name)]
    if len(rows) != 1:
        raise ValueError(f"expected one {name!r} row in the ledger, found {len(rows)}")
    return float(rows["value"].iloc[0])


def taken_out(years: pd.Index, case: str = CENTRAL, ledger: pd.DataFrame | None = None) -> pd.DataFrame:
    """Return Gt of CO2 captured and removed, by year and kind, for one case.

    Args:
        years: The years to give, none after 2100.
        case: ``low``, ``central`` or ``high``.
        ledger: The stated ledger; the committed one if omitted.
    """
    if case not in CASES:
        raise ValueError(f"unknown case {case!r}; the cases are {list(CASES)}")
    rows = load_ledger_table(STATED_LEDGER) if ledger is None else ledger
    return pd.DataFrame(
        {
            kind: rising_from(int(_dial(rows, f"{kind}_start_{case}")), _dial(rows, f"{kind}_speed_{case}"), years)
            for kind in KINDS
        }
    )


def after_capture_and_removal(co2_gt: pd.Series, case: str = CENTRAL, ledger: pd.DataFrame | None = None) -> pd.Series:
    """Return a yearly world CO2 curve less what is captured and removed. ``co2_gt`` is indexed by year."""
    return co2_gt - taken_out(co2_gt.index, case, ledger).sum(axis="columns")
