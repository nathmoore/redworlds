"""Tests for a need that rises with income and levels off."""

import pandas as pd
import pytest

from redworlds.engine.need import NeedCurve, need_path, need_per_head

CURVE = NeedCurve(ceiling=10.0, half_income=20.0, steepness=2.0, gap_fade=0.5)


def test_need_is_half_the_ceiling_at_half_income_and_never_passes_it() -> None:
    need = need_per_head(CURVE, pd.Series([20.0, 60.0, 1e6]))

    assert need.iloc[0] == pytest.approx(5.0)
    assert need.iloc[1] == pytest.approx(9.0)
    assert need.iloc[2] < 10.0


def test_path_starts_at_the_record_and_its_gap_fades_to_the_curve() -> None:
    """Twice the curve at the start; with half the gap closed a year it is 2 ** 0.5 over after one."""
    income = pd.Series(20.0, index=range(2025, 2060))

    path = need_path(CURVE, income, start_need=10.0)

    assert path[2025] == pytest.approx(10.0)
    assert path[2026] == pytest.approx(5.0 * 2**0.5)
    assert path[2059] == pytest.approx(5.0, rel=1e-6)


def test_a_gap_that_does_not_fade_is_kept() -> None:
    curve = NeedCurve(ceiling=10.0, half_income=20.0, steepness=2.0)

    path = need_path(curve, pd.Series({2025: 20.0, 2100: 60.0}), start_need=10.0)

    assert path[2100] == pytest.approx(18.0)


def test_bad_inputs_are_refused() -> None:
    with pytest.raises(ValueError, match="rises and levels off"):
        NeedCurve(ceiling=0.0, half_income=1.0, steepness=1.0)
    with pytest.raises(ValueError, match="positive need"):
        need_path(CURVE, pd.Series({2025: 20.0}), start_need=0.0)
