"""Tests for the need for electricity after the record (src/redworlds/jobs/electricity_demand.py).

Two regions and four years written by hand, then the committed curve and drivers. No EXIOBASE
download is needed.
"""

import pandas as pd
import pytest

from redworlds.engine.need import NeedCurve, need_per_head
from redworlds.jobs.electricity_demand import (
    DATA_CENTRES,
    OTHER_USES,
    DataCentreRule,
    data_centre_world_twh,
    demand_parts,
    load_need_curve,
    other_uses,
    region_shares,
    total_demand,
)
from redworlds.jobs.prepare_materials import INCOME, POPULATION

YEARS = [2025, 2030, 2035, 2040]
CURVE = NeedCurve(ceiling=8000.0, half_income=20000.0, steepness=1.75, gap_fade=0.0)
CENTRES = DataCentreRule(
    twh={2025: 10.0, 2030: 20.0},
    share_from=2035,
    start_share=0.05,
    speed=0.05,
    ceiling=0.10,
    region_shares={"Rich": 0.8},
)
DRIVERS = {
    "Rich": pd.DataFrame({INCOME: [50e3, 55e3, 60e3, 65e3], POPULATION: [100.0] * 4}, index=YEARS),
    "Poor": pd.DataFrame({INCOME: [5e3, 7e3, 10e3, 14e3], POPULATION: [200.0, 220.0, 240.0, 260.0]}, index=YEARS),
}
START = pd.Series({"Rich": 900.0, "Poor": 200.0})


def test_other_uses_leave_from_the_observed_year_and_follow_the_curve() -> None:
    """With a gap that never fades, need is today's level times the curve's growth times population's."""
    need = other_uses(START, DRIVERS, CURVE)
    at_income = need_per_head(CURVE, pd.Series([5e3, 14e3]))
    curve_growth = at_income[1] / at_income[0]

    assert need.loc[2025].to_dict() == pytest.approx(START.to_dict())
    assert need.loc[2040, "Poor"] == pytest.approx(200.0 * curve_growth * 260.0 / 200.0)


def test_region_shares_give_unnamed_regions_the_rest() -> None:
    """Named shares are kept; what is left goes by today's electricity; over one is refused."""
    shares = region_shares(CENTRES, pd.Series({"Rich": 900.0, "Poor": 200.0, "Middle": 300.0}))

    assert shares.to_dict() == pytest.approx({"Rich": 0.8, "Poor": 0.08, "Middle": 0.12})
    too_much = DataCentreRule(CENTRES.twh, 2035, 0.05, 0.05, 0.10, {"Rich": 1.2})
    with pytest.raises(ValueError, match="must sum to one"):
        region_shares(too_much, START)


def test_data_centres_follow_the_published_path_then_a_share_of_all_electricity() -> None:
    """20 TWh in 2030; from 2035 the share counts data centres in the whole; between, a line."""
    rest = pd.Series(1000.0, index=range(2025, 2041))
    centres = data_centre_world_twh(CENTRES, rest)

    assert centres[2030] == pytest.approx(20.0)
    assert centres[2035] / (centres[2035] + 1000.0) == pytest.approx(0.05)
    assert 20.0 < centres[2032] < centres[2035]
    assert 0.05 < centres[2040] / (centres[2040] + 1000.0) < 0.10


def test_parts_sum_to_the_record_and_an_extra_part_is_added_on_top() -> None:
    """In 2025 the parts are the electricity made; an extra part adds itself and a little data-centre share."""
    parts = demand_parts(START, DRIVERS, CURVE, CENTRES)
    cars = pd.DataFrame({"Rich": [0.0, 0.0, 0.0, 50.0], "Poor": [0.0] * 4}, index=YEARS)
    with_cars = demand_parts(START, DRIVERS, CURVE, CENTRES, {"cars": cars})
    change = total_demand(with_cars) - total_demand(parts)

    assert set(parts) == {OTHER_USES, DATA_CENTRES}
    assert total_demand(parts).loc[2025].to_dict() == pytest.approx(START.to_dict())
    assert with_cars[OTHER_USES].equals(parts[OTHER_USES])
    assert change.loc[2030].abs().max() < 1e-9
    assert 50.0 < change.loc[2040].sum() < 55.0


def test_committed_curve_levels_off() -> None:
    """The fitted curve flattens: doubling a rich country's income adds little beside a poor one's."""
    curve = load_need_curve()

    need = need_per_head(curve, pd.Series([5e3, 10e3, 60e3, 120e3, 1e6]))

    assert need[3] / need[2] < 1.25
    assert need[1] / need[0] > 2.0
    assert need[4] < curve.ceiling
