"""Tests for the sector hindcast job (src/redworlds/jobs/hindcast_sectors.py).

The run needs the cached baseline, so these tests cover the grouping of the observed
record, the comparison arithmetic, and the committed concordance and record.
"""

import pandas as pd
import pytest

from redworlds.jobs.hindcast_sectors import CHECK_YEAR, compare, observed_co2_by_group
from redworlds.jobs.prepare_sector_co2 import BUILDINGS, ROAD, SHIPPING, load_sector_co2
from redworlds.jobs.sector_groups import (
    FUEL_SUPPLY,
    INDUSTRY,
    MODEL_GROUPS,
    OBSERVED_GROUPS,
    POWER,
    RAIL_AND_PIPELINES,
    load_sector_concordance,
    product_groups,
)

RECORD = pd.DataFrame(
    [
        ("North", "Power and heat", 2011, 1500.0),
        ("North", "Power and heat", 2023, 1300.0),
        ("North", "Industry, fuel use", 2011, 300.0),
        ("North", "Industry, fuel use", 2023, 300.0),
        ("North", "Industry, processes", 2011, 100.0),
        ("North", "Industry, processes", 2023, 200.0),
        ("South", "Transport", 2011, 400.0),
        ("South", "Transport", 2023, 500.0),
        ("South", "Buildings", 2011, 100.0),
        ("South", "Buildings", 2023, 100.0),
        ("South", "Fuel supply", 2015, 80.0),
        ("World", "International shipping", 2011, 900.0),
        ("World", "International shipping", 2023, 800.0),
    ],
    columns=["region", "sector_group", "year", "co2_mt"],
)

SHARES = pd.DataFrame(
    [
        ("North", "international_shipping_share", 0.25),
        ("South", "international_shipping_share", 0.75),
    ],
    columns=["region", "variable", "value"],
)


def test_observed_record_is_grouped_by_region_and_comparison_group_in_gigatonnes() -> None:
    """Fuel use and processes join as industry, transport and buildings stay apart; world-only rows are shared out."""
    observed = observed_co2_by_group(RECORD, (2011, 2023), SHARES)

    assert observed.loc[("North", POWER), 2011] == pytest.approx(1.5)
    assert observed.loc[("North", INDUSTRY), 2023] == pytest.approx(0.5)
    assert observed.loc[("South", RAIL_AND_PIPELINES), 2023] == pytest.approx(0.5)
    assert observed.loc[("South", BUILDINGS), 2023] == pytest.approx(0.1)
    assert observed.loc[("South", SHIPPING), 2023] == pytest.approx(0.6)
    assert "World" not in observed.index.get_level_values("region")
    assert list(observed.columns) == [2011, 2023]


def test_compare_reports_each_sides_change_and_the_models_excess() -> None:
    """Excess is the model's figure less what it would be had it changed as observed."""
    index = pd.MultiIndex.from_tuples([("North", POWER)], names=["region", "sector"])
    observed = pd.DataFrame({2011: [2.0], 2024: [1.6]}, index=index)

    table = compare(pd.Series([1.0], index=index), pd.Series([1.1], index=index), observed, 2024)

    row = table.iloc[0]
    assert row["model_change"] == pytest.approx(0.1)
    assert row["observed_change"] == pytest.approx(-0.2)
    assert row["excess_gt"] == pytest.approx(1.1 - 0.8)


def test_committed_concordance_names_every_group_the_job_uses() -> None:
    """Each product has one sector, and every sector maps to a comparison group."""
    product_sector = load_sector_concordance()

    assert len(product_sector) == 200
    sectors = set(product_sector.values())
    assert sectors == set(MODEL_GROUPS) - {"Households' own fuel"}
    assert product_sector["Steam and hot water supply services"] == "Power and heat"
    assert product_sector["Cement, lime and plaster"] == "Industry"


def test_model_and_record_have_the_same_comparison_groups() -> None:
    """Every group has a counterpart on the other side; the model's road group comes from its road account."""
    assert set(MODEL_GROUPS.values()) | {ROAD} == set(OBSERVED_GROUPS.values())


def test_committed_record_covers_the_check_years_for_every_region_and_group() -> None:
    """The committed record gives each region every comparison group in the base year and the last."""
    observed = observed_co2_by_group(load_sector_co2(), (2011, CHECK_YEAR))

    assert CHECK_YEAR == 2023
    assert observed.notna().all().all()
    assert len(observed.index.get_level_values("region").unique()) == 7
    world_fuel_supply = observed.xs(FUEL_SUPPLY, level="sector")[2011].sum()
    assert world_fuel_supply == pytest.approx(2.3, abs=0.1)


def test_product_groups_send_each_product_to_its_comparison_group() -> None:
    """Railways are transport and hotels are buildings; cement stays in industry."""
    groups = product_groups(load_sector_concordance())

    assert groups["Railway transportation services"] == RAIL_AND_PIPELINES
    assert groups["Hotel and restaurant services (55)"] == BUILDINGS
    assert groups["Cement, lime and plaster"] == INDUSTRY
