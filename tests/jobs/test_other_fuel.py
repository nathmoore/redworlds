"""Tests for the other-fuel step: industry against income, and four uses of fuel that follow people."""

import pandas as pd
import pymrio
import pytest

from redworlds.engine.io_tables import CO2_STRESSOR, GHG_EXTENSION, recalculate_from_final_demand
from redworlds.jobs.other_fuel import (
    PER_PERSON,
    apply_other_fuel,
    fuel_per_person,
    industry_fuel,
    load_other_fuel_ledger,
    load_other_fuel_path,
    other_fuel_path,
    rest_of_industry,
)
from redworlds.jobs.prepare_economy import load_economy
from redworlds.jobs.prepare_materials import INCOME, POPULATION, load_material_history
from redworlds.jobs.sector_groups import INDUSTRY, STEEL_PRODUCT, products_co2_gt

LEDGER = pd.DataFrame(
    [
        ("World", 2024, "industry_need_half_income", 40000.0),
        ("World", 2024, "industry_need_steepness", 1.0),
        ("World", 2023, "industry_fuel_rate", -0.02),
        ("World", 2050, "industry_fuel_rate", -0.01),
    ],
    columns=["region", "year", "variable", "value"],
)
YEARS = pd.Index(range(2023, 2101))


def _drivers(growth: float = 0.0) -> pd.DataFrame:
    income = [10000.0 * (1.0 + growth) ** (year - 2023) for year in YEARS]
    return pd.DataFrame({INCOME: income, POPULATION: 100.0}, index=YEARS)


def test_industry_takes_less_fuel_each_year_and_the_fall_halves_after_2050() -> None:
    fuel = industry_fuel(LEDGER, _drivers(), 50.0)

    assert fuel[2023] == pytest.approx(50.0)
    assert fuel[2050] == pytest.approx(50.0 * 0.98**27)
    assert fuel[2060] == pytest.approx(50.0 * 0.98**27 * 0.99**10)


def test_industry_rises_with_income_and_by_less_than_income() -> None:
    steady, growing = industry_fuel(LEDGER, _drivers(), 50.0), industry_fuel(LEDGER, _drivers(0.03), 50.0)

    assert 1.0 < growing[2050] / steady[2050] < 1.03**27


def test_fuel_per_person_is_the_record_then_the_last_level_a_head() -> None:
    record = pd.Series({year: 20.0 if year < 2023 else 30.0 for year in range(2011, 2024)})
    people = pd.Series({year: 100.0 if year <= 2023 else 110.0 for year in range(2011, 2031)})

    fuel = fuel_per_person(record, people)

    assert fuel[2022] == 20.0
    assert fuel[2030] == pytest.approx(33.0)


def test_a_use_the_record_hardly_has_follows_people_from_the_start() -> None:
    people = pd.Series({year: 100.0 + (year - 2011) for year in range(2011, 2031)})

    fuel = fuel_per_person(pd.Series(0.0, index=range(2011, 2024)), people)

    assert fuel[2023] / fuel[2011] == pytest.approx(1.12)
    assert fuel[2030] / fuel[2011] == pytest.approx(1.19)


def _record() -> pd.DataFrame:
    figures = {"Industry, fuel use": 80.0, "Industry, processes": 20.0} | dict.fromkeys(PER_PERSON, 10.0)
    rows = [("North", group, year, mt) for year in range(2011, 2024) for group, mt in figures.items()]
    return pd.DataFrame(rows, columns=["region", "sector_group", "year", "co2_mt"])


def _history() -> pd.DataFrame:
    figures = {"steel_co2": 30.0, "cement_process_co2": 15.0, "minerals_fuel_co2": 5.0, "population": 100.0}
    return pd.DataFrame([{"region": "North", "year": year} | figures for year in range(2011, 2024)])


def test_the_rest_of_industry_is_the_record_less_steel_and_cement() -> None:
    assert rest_of_industry(_record(), _history())["North"].tolist() == pytest.approx([50.0] * 13)


def test_the_path_holds_every_use_from_the_base_year_to_the_end() -> None:
    path = other_fuel_path(LEDGER, _record(), _history(), {"North": _drivers()})

    assert set(path) == {INDUSTRY, *PER_PERSON}
    assert all(co2.index.tolist() == list(range(2011, 2101)) for co2 in path.values())
    assert path["Waste"].loc[2100, "North"] == pytest.approx(10.0)
    assert path[INDUSTRY].loc[2050, "North"] == pytest.approx(50.0 * 0.98**27)


def test_the_step_sets_its_uses_and_leaves_steel_and_the_rest_alone(test_mrio: pymrio.IOSystem) -> None:
    base = test_mrio.copy()
    co2 = pymrio.Extension(name=GHG_EXTENSION, unit=pd.DataFrame({"unit": ["Gg"]}, index=pd.Index([CO2_STRESSOR])))
    for name in ("F", "F_Y", "S", "S_Y"):
        setattr(co2, name, getattr(base.emissions, name).iloc[[0]].astype(float).set_axis(pd.Index([CO2_STRESSOR])))
    setattr(base, GHG_EXTENSION, co2)
    grown = base.copy()
    assert grown.Y is not None
    grown.Y = grown.Y * 2.0
    grown = recalculate_from_final_demand(grown)
    sectors = {"manufactoring": INDUSTRY, STEEL_PRODUCT: INDUSTRY, "food": "Agriculture", "trade": "Shipping"}
    regions = list(base.get_regions())
    path = {
        INDUSTRY: pd.DataFrame({region: [10.0, 11.0] for region in regions}, index=[2011, 2030]),
        "Agriculture": pd.DataFrame({region: [10.0, 9.0] for region in regions}, index=[2011, 2030]),
    }

    result = apply_other_fuel(grown, base, path, 2030, sectors)

    for product, change in (("manufactoring", 1.1), ("food", 0.9), ("trade", 2.0)):
        wanted = change * products_co2_gt(base, [product])
        assert products_co2_gt(result, [product]).to_numpy() == pytest.approx(wanted.to_numpy())


def test_the_committed_path_starts_from_the_record_and_never_goes_negative() -> None:
    """Industry other than steel and cement is 4.5 Gt in 2023, and heat plants 4.5."""
    path = load_other_fuel_path(load_material_history(), load_economy(force_fallback=True))

    assert path[INDUSTRY].loc[2023].sum() == pytest.approx(4535.0, abs=10.0)
    assert path["Heat plants"].loc[2023].sum() == pytest.approx(4515.0, abs=15.0)
    assert all((co2 >= 0.0).all().all() for co2 in path.values())
    assert set(load_other_fuel_ledger()["step"]) == {"other_fuel"}
