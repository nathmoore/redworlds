"""Tests for the sector CO2 preparation job (src/redworlds/jobs/prepare_sector_co2.py).

The arithmetic is tested on a few hand-written rows in CEDS's column layout, so no download
is needed. The committed concordance and table are checked for what the walk relies on.
"""

import pandas as pd
import pytest

from redworlds.jobs.prepare_sector_co2 import (
    FUEL_SUPPLY,
    INDUSTRY_PROCESSES,
    INTERNATIONAL_SHIPPING,
    NOT_COUNTED,
    WORLD,
    dropped_co2_mt,
    iso3_codes,
    load_ceds_concordance,
    load_sector_co2,
    regional_sector_co2,
)

SECTOR_GROUPS = {
    "1A1bc_Other-transformation": FUEL_SUPPLY,
    "2A1_Cement-production": INDUSTRY_PROCESSES,
    "1A3di_International-shipping": INTERNATIONAL_SHIPPING,
    "7A_Fossil-fuel-fires": NOT_COUNTED,
}
COUNTRY_REGIONS = {"AAA": "North", "BBB": "North", "XKX": "South"}
CEDS = pd.DataFrame(
    [
        ("aaa", "1A1bc_Other-transformation", 1000.0, 2000.0),
        ("bbb", "1A1bc_Other-transformation", 500.0, 500.0),
        ("srb (kosovo)", "2A1_Cement-production", 100.0, 300.0),
        ("aaa", "7A_Fossil-fuel-fires", 50.0, 50.0),
        ("aaa", "1A3di_International-shipping", 0.0, 0.0),
        ("zzz", "2A1_Cement-production", 40.0, 70.0),
        ("global", "1A3di_International-shipping", 800.0, 900.0),
    ],
    columns=["country", "sector", "X2011", "X2012"],
)


def _table() -> pd.DataFrame:
    return regional_sector_co2(CEDS, SECTOR_GROUPS, COUNTRY_REGIONS, range(2011, 2013)).set_index(
        ["region", "sector_group", "year"]
    )


def test_ceds_rows_sum_into_regions_and_groups_in_megatonnes() -> None:
    """Kilotonnes become Mt; countries sum into their region; Kosovo is found under CEDS's own code."""
    table = _table()

    assert table.loc[("North", FUEL_SUPPLY, 2011), "co2_mt"] == pytest.approx(1.5)
    assert table.loc[("North", FUEL_SUPPLY, 2012), "co2_mt"] == pytest.approx(2.5)
    assert table.loc[("South", INDUSTRY_PROCESSES, 2012), "co2_mt"] == pytest.approx(0.3)


def test_international_rows_are_world_only_and_fires_are_not_counted() -> None:
    """Shipping appears once, under World; the zero country row and the coal-seam fires do not appear."""
    table = _table()

    groups = set(table.index.get_level_values("sector_group"))
    assert NOT_COUNTED not in groups
    assert table.loc[(WORLD, INTERNATIONAL_SHIPPING, 2012), "co2_mt"] == pytest.approx(0.9)
    shipping_regions = table.xs(INTERNATIONAL_SHIPPING, level="sector_group").index.get_level_values("region")
    assert set(shipping_regions) == {WORLD}
    assert len(table) == 3 * 2


def test_countries_outside_the_table_are_dropped_and_counted() -> None:
    """A country the walk does not have is left out, and the amount is reported."""
    assert dropped_co2_mt(CEDS, SECTOR_GROUPS, COUNTRY_REGIONS, 2012) == pytest.approx(0.07)


def test_an_unmapped_sector_is_an_error() -> None:
    """Every CEDS sector must have a row in the concordance."""
    with pytest.raises(ValueError, match="missing"):
        regional_sector_co2(CEDS, {"2A1_Cement-production": INDUSTRY_PROCESSES}, COUNTRY_REGIONS, range(2011, 2013))


def test_iso3_codes_upper_case_and_keep_the_world_row() -> None:
    """CEDS's lower-case codes become ISO3; the world row keeps its name."""
    codes = iso3_codes(pd.Series(["chn", "srb (kosovo)", "global"]))

    assert codes.tolist() == ["CHN", "XKX", "global"]


def test_committed_concordance_places_other_transformation_with_fuel_supply() -> None:
    """The 62 CEDS sectors are mapped; refineries and coke ovens sit with fuel supply, as in EXIOBASE."""
    groups = load_ceds_concordance()

    assert len(groups) == 62
    assert groups["1A1bc_Other-transformation"] == FUEL_SUPPLY
    assert groups["2A1_Cement-production"] == INDUSTRY_PROCESSES


def test_committed_table_has_every_region_group_and_year() -> None:
    """Seven regions times twelve groups times thirteen years, and two world-only groups."""
    table = load_sector_co2()

    assert len(table) == 7 * 12 * 13 + 2 * 13
    assert table["year"].min() == 2011
    assert table["year"].max() == 2023
    world_2019 = table[table["year"] == 2019]["co2_mt"].sum() / 1e3
    assert world_2019 == pytest.approx(37.4, abs=0.1)
