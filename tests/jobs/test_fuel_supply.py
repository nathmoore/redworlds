"""Test that refineries emit for the fuel that is burnt (the chain itself: tests/engine/test_fuel_chain.py)."""

import pandas as pd
import pymrio
import pytest

from redworlds.engine.emission_rates import scale_emission_rates
from redworlds.engine.io_tables import CO2_STRESSOR, GHG_EXTENSION
from redworlds.jobs.fuel_supply import follow_fuel_burnt
from redworlds.jobs.prepare_sector_co2 import FUEL_SUPPLY
from redworlds.jobs.sector_groups import products_co2_gt


@pytest.fixture
def world(test_mrio: pymrio.IOSystem) -> pymrio.IOSystem:
    result = test_mrio.copy()
    co2 = pymrio.Extension(name=GHG_EXTENSION, unit=pd.DataFrame({"unit": ["Gg"]}, index=pd.Index([CO2_STRESSOR])))
    for name in ("F", "F_Y", "S", "S_Y"):
        setattr(co2, name, getattr(result.emissions, name).iloc[[0]].astype(float).set_axis(pd.Index([CO2_STRESSOR])))
    setattr(result, GHG_EXTENSION, co2)
    return result


def test_fuel_supply_emits_as_before_while_nothing_else_changes(world: pymrio.IOSystem) -> None:
    result = follow_fuel_burnt(world, world, {"mining": FUEL_SUPPLY})

    assert products_co2_gt(result, ["mining"]).to_numpy() == pytest.approx(
        products_co2_gt(world, ["mining"]).to_numpy()
    )


def test_fuel_supply_emits_less_when_factories_burn_less(world: pymrio.IOSystem) -> None:
    cells = {(region, "manufactoring"): 0.5 for region in world.get_regions()}
    cleaner = scale_emission_rates(world, cells)

    result = follow_fuel_burnt(cleaner, world, {"mining": FUEL_SUPPLY})

    assert (products_co2_gt(result, ["mining"]) < products_co2_gt(world, ["mining"])).all()
    assert products_co2_gt(result, ["food"]).to_numpy() == pytest.approx(products_co2_gt(world, ["food"]).to_numpy())
