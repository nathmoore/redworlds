"""Tests for the fit of flying and freight (the curve fitting itself: test_country_need.py)."""

import pandas as pd
import pytest

from redworlds.engine.need import NeedCurve
from redworlds.jobs.country_need import Fitted
from redworlds.jobs.fit_aviation_shipping import (
    Freight,
    fit_freight,
    international_shares,
    ledger_rows,
    world_backtest,
)


def test_freight_fit_finds_the_pair_a_series_was_made_with() -> None:
    """GDP that grows unevenly, freight in step with it, and 1% less fuel a year."""
    years = range(1980, 2020)
    gdp = pd.Series([100.0 * 1.03 ** (year - 1980) * (1.3 if year >= 2000 else 1.0) for year in years], index=years)
    ships = pd.Series([gdp[year] * 0.99 ** (year - 1980) for year in years], index=years)

    best = fit_freight(ships, gdp, ((1980, 1990), (1990, 2000), (2000, 2019)))[0]

    assert (best.elasticity, best.yearly_fall) == (1.0, 0.01)
    assert best.score == pytest.approx(0.0, abs=1e-9)


def test_a_regions_share_is_what_the_table_gives_it_less_its_domestic_trips() -> None:
    """The table's 100 Mt are the record's 200. North's 160 less 60 at home is 100; South's 40 is all abroad."""
    shares = international_shares(
        pd.Series({"North": 80.0, "South": 20.0}), pd.Series({"North": 60.0, "South": 0.0}), 140.0
    )

    assert shares["North"] == pytest.approx(100.0 / 140.0)
    assert shares.sum() == pytest.approx(1.0)


def test_world_backtest_is_one_where_the_curve_made_the_series() -> None:
    fitted = Fitted(0.1, NeedCurve(1.0, 20000.0, 1.0), 0.0)
    income = pd.DataFrame({"North": [20000.0, 60000.0]}, index=[2011, 2019])
    drivers = pd.concat({"income": income, "population": income * 0.0 + 1.0}, axis="columns")

    ratios = world_backtest(fitted, pd.Series({2011: 50.0, 2019: 75.0}), drivers, pd.Series({"North": 1.0}), (2019,))

    assert ratios[2019] == pytest.approx(1.0)


def test_ledger_rows_hold_the_fit_and_a_share_for_each_region() -> None:
    fitted = Fitted(0.26, NeedCurve(1.0, 20000.0, 2.0), 0.015)
    shares = {"international_aviation_share": pd.Series({"North": 0.6, "South": 0.4})}

    rows = ledger_rows(fitted, Freight(0.06, 1.0, 0.015), shares, "a source")

    values = rows.set_index(["region", "variable"])["value"]
    assert values[("World", "aviation_need_half_income")] == 20000.0
    assert values[("World", "shipping_gdp_elasticity")] == 1.0
    assert values[("South", "international_aviation_share")] == 0.4
