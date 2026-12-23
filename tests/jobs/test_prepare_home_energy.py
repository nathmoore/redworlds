"""Tests for the table of what homes use energy for."""

import pytest

from redworlds.jobs.prepare_home_energy import (
    AMBIENT,
    COAL,
    FUEL_FACTORS,
    GAS,
    energy_by_use,
    fuel_share_of_home_co2,
    load_home_energy,
    read_survey,
    reporting_countries,
)

HEAT, WATER = "FC_OTH_HH_E_SH", "FC_OTH_HH_E_WH"


def _payload(values: dict[tuple[str, str, str], float]) -> dict:
    """A Eurostat JSON-stat file with the given {(use, fuel, country): TJ}."""
    axes = [["A"], *(sorted({key[i] for key in values}) for i in range(3))]
    sizes = [len(axis) for axis in axes]

    def place(key: tuple[str, str, str]) -> int:
        at = 0
        for size, axis, code in zip(sizes, axes, ("A", *key), strict=True):
            at = at * size + axis.index(code)
        return at

    names = ["freq", "nrg_bal", "siec", "geo"]
    return {
        "id": names,
        "size": sizes,
        "dimension": {
            name: {"category": {"index": {code: i for i, code in enumerate(axis)}}}
            for name, axis in zip(names, axes, strict=True)
        },
        "value": {str(place(key)): value for key, value in values.items()},
    }


SURVEY = {
    (HEAT, "TOTAL", "AA"): 7_200.0,
    (HEAT, "G3000", "AA"): 3_600.0,
    (HEAT, "RA600", "AA"): 1_800.0,
    (WATER, "TOTAL", "AA"): 3_600.0,
    (WATER, "G3000", "AA"): 3_600.0,
    (HEAT, "TOTAL", "EU27_2020"): 99_999.0,
    (HEAT, "TOTAL", "XK"): 3_600.0,
    (WATER, "TOTAL", "BB"): 3_600.0,
}


def test_survey_is_read_into_labelled_rows() -> None:
    survey = read_survey(_payload(SURVEY))
    found = survey.set_index(["use", "fuel", "country"])["tj"].to_dict()
    assert found == SURVEY


def test_only_countries_that_split_their_heating_are_counted() -> None:
    """The union's own total would count everyone twice, and a country with no split says nothing."""
    assert reporting_countries(read_survey(_payload(SURVEY))) == ["AA"]


def test_energy_by_use_averages_years_and_keeps_what_is_unnamed() -> None:
    half = {key: value / 2.0 for key, value in SURVEY.items()}
    table = energy_by_use([read_survey(_payload(SURVEY)), read_survey(_payload(half))])
    twh = table.set_index(["use", "fuel"])["twh"]

    assert twh[("heating rooms", GAS)] == pytest.approx(0.8)  # 0.75, to one place
    assert twh[("heating rooms", AMBIENT)] == pytest.approx(0.4)
    assert twh[("heating rooms", "other")] == pytest.approx(0.4)
    assert ("hot water", "other") not in twh.index


def test_a_fuels_share_counts_only_what_is_burnt_at_home() -> None:
    table = energy_by_use([read_survey(_payload({**SURVEY, (HEAT, "SFF_P1000_S2000", "AA"): 1_800.0}))])
    gas, coal = 2.0 * FUEL_FACTORS[GAS]["co2"], 0.5 * FUEL_FACTORS[COAL]["co2"]

    assert fuel_share_of_home_co2(table, GAS) == pytest.approx(gas / (gas + coal))
    assert fuel_share_of_home_co2(table, GAS, ["heating rooms"]) == pytest.approx(gas / 2.0 / (gas + coal))


def test_the_committed_table_says_gas_is_about_two_thirds() -> None:
    table = load_home_energy()
    assert fuel_share_of_home_co2(table, GAS) == pytest.approx(0.672, abs=0.001)
    assert table.groupby("use")["twh"].sum().idxmax() == "heating rooms"
