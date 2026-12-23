"""How much of something each person needs, against income: a curve that rises and levels off.

One shape serves every need that saturates (electricity per head here; cars and floor area
can use it too). People buy little of it when poor, more as they get richer, and then stop
wanting more. The curve is::

    need = ceiling / (1 + (half_income / income) ** steepness)

**A country's own gap.** Countries sit above or below the common curve for reasons income does
not hold: climate, industry, habit. A place's gap is what it uses over what the curve says.
The gap carries forward and fades by a constant share a year, toward the curve.

References:
  - docs/design/technology_change.md — "Need: how much each person uses"
"""

from dataclasses import dataclass

import numpy as np
import pandas as pd


@dataclass(frozen=True)
class NeedCurve:
    """A need per head against income.

    Attributes:
        ceiling: The level it approaches, in the need's own unit per head.
        half_income: The income per head at which it is half the ceiling.
        steepness: How sharply it climbs around that income.
        gap_fade: The share of a place's gap to the curve that closes each year (in logs).
    """

    ceiling: float
    half_income: float
    steepness: float
    gap_fade: float = 0.0

    def __post_init__(self) -> None:
        """Refuse a curve that cannot rise and level off."""
        if min(self.ceiling, self.half_income, self.steepness) <= 0.0 or not 0.0 <= self.gap_fade <= 1.0:
            raise ValueError(f"not a curve that rises and levels off: {self}")


def need_per_head(curve: NeedCurve, income: pd.Series) -> pd.Series:
    """Return the need the curve gives at each income per head."""
    return curve.ceiling / (1.0 + (curve.half_income / income) ** curve.steepness)


def need_path(curve: NeedCurve, income: pd.Series, start_need: float) -> pd.Series:
    """Return the need per head in each year, leaving from an observed level.

    The first year is ``start_need`` exactly. After it the need is the curve's times the
    place's gap, and the gap fades toward 1.

    Args:
        curve: The curve and the fade.
        income: Income per head by year, the first year being the observed one.
        start_need: The need per head observed in the first year.

    Raises:
        ValueError: If the observed need is not positive.
    """
    if start_need <= 0.0:
        raise ValueError(f"need_path starts from an observed, positive need; got {start_need}")
    on_curve = need_per_head(curve, income)
    years_on = income.index.to_numpy(dtype=float) - float(income.index[0])
    gap = start_need / float(on_curve.iloc[0])
    return on_curve * np.power(gap, (1.0 - curve.gap_fade) ** years_on)
