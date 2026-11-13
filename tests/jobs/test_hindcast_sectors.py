"""Tests for the sector hindcast job (src/redworlds/jobs/hindcast_sectors.py).

The run needs the cached baseline and a local download, so these tests cover the grouping
of the observed record, the comparison arithmetic, and the committed concordance.
"""

import pandas as pd
import pytest

from redworlds.jobs.hindcast_sectors import (
    END_USE,
    INDUSTRY,
    MODEL_GROUPS,
    POWER,
    compare,
    load_sector_concordance,
    observed_co2_by_group,
)

RAW = pd.DataFrame(
    [
        ("CO2", "Power Industry", "AAA", 1000.0, 800.0),
        ("CO2", "Power Industry", "BBB", 500.0, 500.0),
        ("CO2", "Industrial Combustion", "AAA", 300.0, 300.0),
        ("CO2", "Processes", "AAA", 100.0, 200.0),
        ("CO2", "Transport", "CCC", 400.0, 500.0),
        ("CO2", "Buildings", "CCC", 100.0, 100.0),
        ("CO2", "Agriculture", "AAA", 50.0, 50.0),
        ("GWP_100_AR5_CH4", "Power Industry", "AAA", 9.0, 9.0),
        ("CO2", "Power Industry", "EU27", 7000.0, 7000.0),
    ],
    columns=["Substance", "Sector", "EDGAR Country Code", 2011, 2024],
)
COUNTRY_REGIONS = {"AAA": "North", "BBB": "North", "CCC": "South"}


def test_observed_record_is_grouped_by_region_and_sector_in_gigatonnes() -> None:
    """Countries sum into regions and sectors into groups; other gases and aggregates drop out."""
    observed = observed_co2_by_group(RAW, COUNTRY_REGIONS, (2011, 2024))

    assert observed.loc[("North", POWER), 2011] == pytest.approx(1.5)
    assert observed.loc[("North", INDUSTRY), 2024] == pytest.approx(0.5)
    assert observed.loc[("South", END_USE), 2024] == pytest.approx(0.6)
    assert len(observed) == 3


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
    """Each product has one sector, and every sector the job groups is present."""
    product_sector = load_sector_concordance()

    assert len(product_sector) == 200
    sectors = set(product_sector.values())
    assert {"Power and heat", "Industry", "Fuel supply", "Transport", "Buildings and services"} <= sectors
    assert sectors - set(MODEL_GROUPS) == {"Agriculture", "Waste"}
    assert product_sector["Steam and hot water supply services"] == "Power and heat"
    assert product_sector["Cement, lime and plaster"] == "Industry"
