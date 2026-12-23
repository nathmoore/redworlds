"""Tests for capture and removal (src/redworlds/jobs/capture_removal.py)."""

import pandas as pd
import pytest

from redworlds.jobs.capture_removal import CASES, after_capture_and_removal, rising_from, taken_out
from redworlds.jobs.ledger import STATED_LEDGER, load_ledger_table

YEARS = pd.RangeIndex(2024, 2101, name="year")


def test_rising_from_is_zero_to_the_start_and_straight_after() -> None:
    """Nothing in 2050, half the amount in 2075, all of it in 2100."""
    path = rising_from(2050, 0.4, YEARS)

    assert path.loc[:2050].eq(0.0).all()
    assert path.loc[2075] == pytest.approx(0.2)
    assert path.loc[2100] == pytest.approx(0.4)


def test_rising_from_refuses_a_start_at_the_end() -> None:
    """A start in 2100 has no years to grow in."""
    with pytest.raises(ValueError, match="before 2100"):
        rising_from(2100, 0.4, YEARS)


def test_committed_rows_take_nothing_out_before_2050_in_any_case() -> None:
    """No capture and no removal before 2050 (decided 2026-11-15)."""
    for case in CASES:
        assert taken_out(YEARS, case).loc[:2050].eq(0.0).all().all()


def test_committed_central_totals_are_the_ledgers() -> None:
    """About 12 Gt captured and 10 Gt removed by 2100, as the ledger rows say, and the cases are in order."""
    central = taken_out(YEARS).sum()

    assert central["capture"] == pytest.approx(12.0, abs=0.1)
    assert central["removal"] == pytest.approx(10.2, abs=0.1)
    totals = [taken_out(YEARS, case).sum().sum() for case in CASES]
    assert totals == sorted(totals)


def test_no_case_reaches_the_capture_ceiling() -> None:
    """The ledger's precedent cap (600 Gt in total) binds in no case, which is why no code applies it."""
    ledger = load_ledger_table(STATED_LEDGER).set_index("variable")["value"]
    for case in CASES:
        assert taken_out(YEARS, case)["capture"].sum() < ledger[f"capture_ceiling_{case}"]


def test_the_curve_after_is_lower_by_what_was_taken_out() -> None:
    """A flat 30 Gt world has 29.13 Gt left in 2100 and is untouched in 2050."""
    after = after_capture_and_removal(pd.Series(30.0, index=YEARS))

    assert after.loc[2050] == pytest.approx(30.0)
    assert after.loc[2100] == pytest.approx(30.0 - 0.47 - 0.40)


def test_an_unknown_case_is_refused() -> None:
    """Only the three cases exist."""
    with pytest.raises(ValueError, match="unknown case"):
        taken_out(YEARS, "extreme")
