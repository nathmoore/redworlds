"""Tests for the materials step (src/redworlds/jobs/materials.py)."""

import pandas as pd
import pytest

from redworlds.engine.materials import flat_build_speed
from redworlds.jobs import materials
from redworlds.jobs.materials import (
    EAST_ASIAN,
    LATIN_AMERICAN,
    PRODUCTS,
    build_speeds,
    load_materials_inputs,
    load_parameters,
    material_tonnes,
    parameter,
    process_co2_per_tonne,
    process_shares,
    region_drivers,
)
from redworlds.jobs.prepare_economy import load_economy
from redworlds.jobs.prepare_materials import CEMENT, INCOME, POPULATION, STEEL, load_material_history

SOUTH_ASIA = "South Asia"


@pytest.fixture(scope="module")
def economy() -> pd.DataFrame:
    return load_economy(force_fallback=True)


@pytest.fixture(scope="module")
def inputs(economy: pd.DataFrame) -> materials.MaterialsInputs:
    return load_materials_inputs(economy)


def test_a_region_without_its_own_row_takes_the_worlds() -> None:
    rows = pd.DataFrame({"variable": ["x", "x"], "region": ["World", "North"], "value": [1.0, 2.0]})
    assert parameter(rows, "x", "North") == 2.0
    assert parameter(rows, "x", "South") == 1.0


def test_drivers_run_from_the_record_into_the_walks_economy(economy: pd.DataFrame) -> None:
    history = load_material_history()
    drivers = region_drivers(history, economy, SOUTH_ASIA)
    record = history[history["region"] == SOUTH_ASIA].set_index("year")

    assert list(drivers.index) == list(range(2011, 2101))
    assert drivers.notna().all().all()
    assert drivers.loc[2022, INCOME] == record.loc[2022, INCOME]
    assert drivers.loc[2023, POPULATION] == record.loc[2023, POPULATION]
    assert drivers[INCOME].pct_change().abs().max() < 0.12  # no jump where the sources join


def test_tonnes_are_the_record_to_2023_and_meet_the_rule_without_a_jump(inputs: materials.MaterialsInputs) -> None:
    record = inputs.history.set_index(["region", "year"])
    for region, material in inputs.tonnes.index.tolist():
        row = inputs.tonnes.loc[(region, material)]
        assert row[2015] == pytest.approx(record.loc[(region, 2015), material])
        assert abs(row[2024] / row[2023] - 1.0) < 0.20
    assert (inputs.tonnes >= 0.0).all().all()


def test_south_asia_builds_between_the_two_patterns(economy: pd.DataFrame) -> None:
    """The designer's central path: India between Latin America's low plateau and East Asia's high peak."""
    parameters = load_parameters()
    history = load_material_history()
    for material in (CEMENT, STEEL):
        slow = parameter(parameters, f"{material}_build_speed_{LATIN_AMERICAN}")
        fast = parameter(parameters, f"{material}_build_speed_{EAST_ASIAN}")
        assert slow < parameter(parameters, f"{material}_build_speed", SOUTH_ASIA) < fast

    peaks = {
        case: material_tonnes(history, parameters, economy, {SOUTH_ASIA: case}).loc[(SOUTH_ASIA, CEMENT)].max()
        for case in (LATIN_AMERICAN, materials.CENTRAL, EAST_ASIAN)
    }
    assert peaks[LATIN_AMERICAN] < peaks[materials.CENTRAL] < peaks[EAST_ASIAN]


def test_the_build_speed_can_be_swapped_for_one_that_reads_the_drivers(
    monkeypatch: pytest.MonkeyPatch, economy: pd.DataFrame
) -> None:
    """The seam: a rule that slows building by half after 2050 changes the tonnes, and nothing else is touched."""

    def slowing(parameters, material, region, drivers, case="central"):  # noqa: ANN001, ANN202
        speeds = flat_build_speed(parameter(parameters, f"{material}_build_speed", region), drivers)
        return speeds.where(speeds.index <= 2050, speeds / 2.0)

    history, parameters = load_material_history(), load_parameters()
    before = material_tonnes(history, parameters, economy)
    monkeypatch.setattr(materials, "build_speeds", slowing)
    after = material_tonnes(history, parameters, economy)

    pd.testing.assert_series_equal(before[2050], after[2050])
    assert after.loc[(SOUTH_ASIA, CEMENT), 2060] < before.loc[(SOUTH_ASIA, CEMENT), 2060]


def test_cases_name_a_pattern_and_the_central_case_is_the_regions_own(economy: pd.DataFrame) -> None:
    parameters = load_parameters()
    drivers = region_drivers(load_material_history(), economy, SOUTH_ASIA)
    own = build_speeds(parameters, CEMENT, SOUTH_ASIA, drivers)
    fast = build_speeds(parameters, CEMENT, SOUTH_ASIA, drivers, EAST_ASIAN)
    assert own.nunique() == fast.nunique() == 1
    assert own.iloc[0] < fast.iloc[0]


def test_cements_chemistry_is_the_record_then_level(inputs: materials.MaterialsInputs) -> None:
    level = process_co2_per_tonne(inputs.history, SOUTH_ASIA, 2050)
    assert 0.25 < level < 0.55  # clinker's 0.52 t of CO2 a tonne is the most cement can give
    assert level == process_co2_per_tonne(inputs.history, SOUTH_ASIA, 2100)
    shares = process_shares(inputs, 2050)
    assert set(product for _, product in shares) == {PRODUCTS[CEMENT]}
    assert all(0.4 < share < 0.8 for share in shares.values())
