"""Tests for the reproducible household-road emissions apportionment."""

from pathlib import Path

import pymrio
import pytest

from redworlds.config import load_config
from redworlds.jobs.build_baseline import BASELINE_NAME
from redworlds.jobs.derive_direct_emissions import (
    co2e_per_co2,
    derive_gas_direct_emissions,
    derive_road_direct_emissions,
    road_emissions_from_energy,
)
from redworlds.jobs.prepare_home_energy import COAL, GAS, REGION, fuel_share_of_home_co2, load_home_energy
from redworlds.jobs.tape_records import DEFAULT_OPTIONS_PATH, load_tape_records
from redworlds.jobs.walk_baseline import load_walk_base


def test_road_emissions_interpolate_fuel_factors() -> None:
    gasoline_co2, gasoline_co2e = road_emissions_from_energy(1.0, 1.0)
    diesel_co2, diesel_co2e = road_emissions_from_energy(1.0, 0.0)

    assert gasoline_co2 == pytest.approx(69.3)
    assert diesel_co2 == pytest.approx(74.1)
    assert gasoline_co2e > gasoline_co2
    assert diesel_co2e > diesel_co2


@pytest.mark.parametrize("energy,mix", [(-1.0, 0.5), (1.0, -0.1), (1.0, 1.1)])
def test_road_emissions_reject_invalid_activity(energy: float, mix: float) -> None:
    with pytest.raises(ValueError):
        road_emissions_from_energy(energy, mix)


@pytest.mark.integration
def test_region_three_road_shares_reconcile_to_direct_totals() -> None:
    path = Path(load_config()["data"]["worlds_path"]) / BASELINE_NAME
    if not path.exists():
        pytest.skip(f"no cached baseline at {path} — run `just baseline`")
    result = derive_road_direct_emissions(pymrio.load_all(path), "Europe and Central Asia")

    assert result.road_energy_tj == pytest.approx(7_939_653.0)
    assert result.co2_share == pytest.approx(0.5422926887)
    assert result.co2e_share == pytest.approx(0.5365000495)
    assert result.road_co2_t < result.road_co2e_t


def test_gas_gives_off_almost_nothing_but_co2_and_coal_more() -> None:
    assert co2e_per_co2(GAS) == pytest.approx(1.0 + (5.0 * 25.0 + 0.1 * 298.0) / 56_100.0)
    assert 1.0 < co2e_per_co2(GAS) < co2e_per_co2(COAL)


@pytest.mark.integration
def test_the_gas_ban_uses_the_share_the_survey_gives() -> None:
    try:
        world = load_walk_base()
    except FileNotFoundError:
        pytest.skip("no walk base cached: run `just walk-baseline`")
    result = derive_gas_direct_emissions(world, REGION, fuel_share_of_home_co2(load_home_energy(), GAS))
    record = load_tape_records(DEFAULT_OPTIONS_PATH)["eca_ban_gas_supply"]

    assert record["direct_emissions_share_co2"] == pytest.approx(result.co2_share)
    assert record["direct_emissions_share_co2e"] == pytest.approx(result.co2e_share)
    # Against the tape's own anchor: 14,000 kWh of gas a home and 105 million homes.
    assert result.gas_co2_t / 105e6 == pytest.approx(2.8, rel=0.15)
