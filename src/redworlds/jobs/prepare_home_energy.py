"""Build the table of what homes use energy for, and in which fuel: a concordance from a use to its fuels.

A tape about heating starts from the use: how much energy keeps homes warm, and in what. The input-output
table has only products, with no word of what a euro of gas was for. This job turns Eurostat's survey of
household energy into one small committed table, and says how much of the CO2 from fuel burnt in homes each
fuel is responsible for.

The table is meant for more than one tape. What a home needs to stay warm is, in MacKay's terms (2008,
ch. 21), temperature gap x how leaky the home is / how efficient the heater is. A lower thermostat moves the first term,
insulation the second, a heat pump or a gas ban the third and the fuel.

Coverage: the countries of Eurostat's survey, 2017 to 2019, the last three years with the United Kingdom.
Nothing for Russia, Belarus or Central Asia, which are in the same game region.

References:
  - docs/design/assumptions.md — "Home heating starts from the use"
  - data/README.md — how to get the Eurostat files
"""

import json
from collections.abc import Collection, Mapping
from pathlib import Path
from typing import Any

import pandas as pd

_DATA = Path(__file__).parents[3] / "data"
EUROSTAT_DIR = _DATA / "eurostat"
HOME_ENERGY = _DATA / "concordances" / "home_energy_by_use.csv"

REGION: str = "Europe and Central Asia"
YEARS: tuple[int, ...] = (2017, 2018, 2019)
# Not an EU, EFTA or candidate country, so outside what Eurostat's notice clears for any reuse.
LEFT_OUT: tuple[str, ...] = ("XK",)
TJ_PER_TWH: float = 3_600.0

USES: dict[str, str] = {
    "FC_OTH_HH_E_SH": "heating rooms",
    "FC_OTH_HH_E_WH": "hot water",
    "FC_OTH_HH_E_CK": "cooking",
    "FC_OTH_HH_E_SC": "cooling",
    "FC_OTH_HH_E_LE": "lights and appliances",
    "FC_OTH_HH_E_OE": "other",
}
GAS, LPG, KEROSENE, GAS_OIL, COAL = "gas", "bottled gas", "kerosene", "heating oil", "coal"
AMBIENT: str = "heat pumps, from outside"
FUELS: dict[str, str] = {
    "G3000": GAS,
    "O4630": LPG,
    "O4669": KEROSENE,
    "O4671": GAS_OIL,
    "SFF_P1000_S2000": COAL,
    "E7000": "electricity",
    "H8000": "district heat",
    "R5110-5150_W6000RI": "wood",
    "RA600": AMBIENT,
}
OTHER_FUEL: str = "other"

# IPCC 2006 Guidelines, volume 2, table 2.5 (fuel burnt in homes): kg per TJ. Coal is "other bituminous".
FUEL_FACTORS: dict[str, dict[str, float]] = {
    GAS: {"co2": 56_100.0, "ch4": 5.0, "n2o": 0.1},
    LPG: {"co2": 63_100.0, "ch4": 5.0, "n2o": 0.1},
    KEROSENE: {"co2": 71_900.0, "ch4": 10.0, "n2o": 0.6},
    GAS_OIL: {"co2": 74_100.0, "ch4": 10.0, "n2o": 0.6},
    COAL: {"co2": 94_600.0, "ch4": 300.0, "n2o": 1.5},
}

HEADER: str = """\
# What homes in Europe and Central Asia use energy for, by fuel: TWh a year, the mean of 2017 to 2019.
# Made by redworlds.jobs.prepare_home_energy from Eurostat, "Disaggregated final energy consumption in households -
# quantities" (nrg_d_hhq), downloaded 2026-12-23. (c) European Union; reuse authorised with credit. Changed by
# this project: summed over the countries that report, averaged, and turned from TJ to TWh. Eurostat is not
# responsible for the result.
# Covers 37 countries with the United Kingdom. Not in it: Russia, Belarus, Central Asia, Turkiye.
# "heat pumps, from outside" is the heat they draw from air or ground; the electricity they draw is under electricity.
"""


def read_survey(payload: Mapping[str, Any]) -> pd.DataFrame:
    """Return one Eurostat JSON-stat file as rows of country, use code, fuel code and TJ."""
    names, sizes = payload["id"], payload["size"]
    codes = [{place: code for code, place in payload["dimension"][name]["category"]["index"].items()} for name in names]
    rows = []
    for key, value in payload["value"].items():
        place, at = int(key), []
        for size in reversed(sizes):
            at.append(place % size)
            place //= size
        labels = {name: codes[i][j] for i, (name, j) in enumerate(zip(names, reversed(at), strict=True))}
        rows.append({"country": labels["geo"], "use": labels["nrg_bal"], "fuel": labels["siec"], "tj": float(value)})
    return pd.DataFrame(rows)


def reporting_countries(survey: pd.DataFrame, left_out: Collection[str] = LEFT_OUT) -> list[str]:
    """Return the countries that split their homes' energy by use: those that report any for heating rooms."""
    heated = survey[(survey["use"] == "FC_OTH_HH_E_SH") & (survey["fuel"] == "TOTAL") & (survey["tj"] > 0.0)]
    return sorted(code for code in heated["country"].unique() if len(code) == 2 and code not in left_out)


def energy_by_use(surveys: Collection[pd.DataFrame]) -> pd.DataFrame:
    """Return TWh a year by use and fuel, summed over the countries reporting each year and averaged over the years.

    What a use's total holds beyond the named fuels goes to ``other``.
    """
    years = []
    for survey in surveys:
        kept = survey[survey["country"].isin(reporting_countries(survey)) & survey["use"].isin(USES)]
        table = kept.pivot_table(index="use", columns="fuel", values="tj", aggfunc="sum", fill_value=0.0)
        named = table.reindex(columns=list(FUELS), fill_value=0.0).rename(columns=FUELS)
        named[OTHER_FUEL] = (table["TOTAL"] - named.sum(axis="columns")).clip(lower=0.0)
        years.append(named.reindex(list(USES), fill_value=0.0).rename(index=USES) / TJ_PER_TWH)
    mean = sum(years[1:], years[0]) / len(years)
    long = mean.rename_axis(index="use", columns="fuel").stack().rename("twh").reset_index()
    return long[long["twh"] >= 0.05].round(1).reset_index(drop=True)


def load_home_energy(path: Path = HOME_ENERGY) -> pd.DataFrame:
    """Read the committed table."""
    return pd.read_csv(path, comment="#")


def fuel_share_of_home_co2(home_energy: pd.DataFrame, fuel: str, uses: Collection[str] | None = None) -> float:
    """Return the share of the CO2 from fuel burnt in homes that is one fuel's, for some of its uses or all.

    Electricity and district heat are burnt elsewhere, and wood's CO2 is not fossil, so none of them is counted.
    """
    burnt = home_energy[home_energy["fuel"].isin(FUEL_FACTORS)]
    co2 = burnt["twh"] * burnt["fuel"].map(lambda name: FUEL_FACTORS[name]["co2"])
    wanted = burnt["fuel"] == fuel
    if uses is not None:
        wanted &= burnt["use"].isin(uses)
    return float(co2[wanted].sum() / co2.sum())


def main() -> None:
    """Write the committed table from the downloaded Eurostat files."""
    surveys = [read_survey(json.loads((EUROSTAT_DIR / f"nrg_d_hhq_{year}.json").read_text())) for year in YEARS]
    table = energy_by_use(surveys)
    table.insert(0, "region", REGION)
    # The column header comes first and the comments after it, as in the other committed tables.
    header, _, rows = table.to_csv(index=False).partition("\n")
    HOME_ENERGY.write_text(f"{header}\n{HEADER}{rows}")
    counts = ", ".join(str(len(reporting_countries(survey))) for survey in surveys)
    print(f"Wrote {len(table)} rows to {HOME_ENERGY}; countries each year: {counts}")
    print(f"Gas is {fuel_share_of_home_co2(table, GAS):.1%} of the CO2 from fuel burnt in homes")


if __name__ == "__main__":
    main()
