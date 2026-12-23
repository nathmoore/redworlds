"""Build the table of how much of the need solar and wind can meet, by hours of battery and by region.

The electricity step lets solar and wind take a share of what other clean supply leaves, and storage is what
limits that share. Ember's Wind + Solar + Battery Atlas ran ten years of hourly weather at 4,465 places against a
load that never changes. This job averages its places over the seven game regions, weighted by the electricity used
near each.

**What is asked of each place.** With so many hours of battery, and solar and wind that make at most
``MOST_MADE`` times the need over a year, what is the most of the load it can meet? Making 1.15 times the
need and throwing 13% away is about what the IEA has in 2050 under Current Policies.

**What leans which way.** Each place stands alone, with no power lines between them, and its load is flat: low.
Each takes its best mix of solar and wind, whatever it costs: high. Onshore wind only.

**Kept out of git.** The atlas's site states CC BY 4.0 and its code repository states no licence, so the
download and the table made from it are treated as not open (``AGENTS.md`` § Sources, rule 2). The repository
carries a stand-in: the world's average alone, six rounded figures
(``data/baseline/usable_solar_wind_world.csv``). :func:`load_usable_solar_wind` reads the full table where
it has been built.

References:
  - docs/plans/04-power-pathways.md — task 1
  - Walter et al. 2026, *Harnessing the winds*, Ember
"""

from collections.abc import Iterable, Mapping
from pathlib import Path

import pandas as pd

from redworlds.jobs.prepare_electricity import BASELINE_DATA, REPO_ROOT, load_country_regions, write_with_header
from redworlds.jobs.technology_recipes import WORLD

ATLAS_RAW = REPO_ROOT / "data" / "ember_atlas"
# Built from the atlas when it has been fetched; gitignored, never committed.
FETCHED_TABLE = ATLAS_RAW / "usable_solar_wind.csv"
STAND_IN = BASELINE_DATA / "usable_solar_wind_world.csv"
SOURCE_FETCHED: str = "Ember's atlas, by region"
SOURCE_STAND_IN: str = "the committed world average"

MOST_MADE: float = 1.15
BATTERY_HOURS: tuple[int, ...] = (0, 2, 4, 8, 12, 24)

# {region: {hours of battery: share of the need solar and wind can meet}}
type UsableShares = dict[str, dict[float, float]]


def made_over_need(runs: pd.DataFrame) -> pd.Series:
    """Return what each run's solar and wind make in a year over the load, before any is thrown away.

    The atlas gives the share of the load met. One GW of solar alone, or of wind alone, against a load of one GW
    wastes nothing, so its share met is its capacity factor.
    """
    bare = runs[runs["batt_gwh"] == 0]
    solar = bare[(bare["solar_gw"] == 1) & (bare["wind_gw"] == 0)].set_index("location_id")["annual_cf"]
    wind = bare[(bare["solar_gw"] == 0) & (bare["wind_gw"] == 1)].set_index("location_id")["annual_cf"]
    place = runs["location_id"]
    return runs["solar_gw"] * place.map(solar) + runs["wind_gw"] * place.map(wind).fillna(0.0)


def best_share(runs: pd.DataFrame, hours: Iterable[int] = BATTERY_HOURS, most_made: float = MOST_MADE) -> pd.DataFrame:
    """Return the most of the load each place can meet: a row per place, a column per hours of battery."""
    allowed = runs[made_over_need(runs) <= most_made]
    best = allowed.groupby(["location_id", "batt_gwh"])["annual_cf"].max().unstack("batt_gwh")
    return best.reindex(index=runs["location_id"].unique(), columns=list(hours)).fillna(0.0)


def regional_shares(best: pd.DataFrame, places: pd.DataFrame) -> pd.DataFrame:
    """Average places over regions and the world, weighted by electricity use.

    Args:
        best: From :func:`best_share`.
        places: ``location_id, region, annual_demand_kwh``; a place with no region is left out.

    Returns:
        ``region, battery_hours, share``.
    """
    kept = places.dropna(subset=["region"]).set_index("location_id")
    weight = kept["annual_demand_kwh"]
    met = best.reindex(kept.index).fillna(0.0)

    def average(rows: pd.Index) -> pd.Series:
        return met.loc[rows].mul(weight.loc[rows], axis="index").sum() / weight.loc[rows].sum()

    table = pd.DataFrame({region: average(rows.index) for region, rows in kept.groupby("region")})
    table[WORLD] = average(kept.index)
    long = table.rename_axis(index="battery_hours", columns="region").T.stack().rename("share")
    return long.reset_index()


def usable_source(fetched: Path = FETCHED_TABLE) -> str:
    """Name the table :func:`load_usable_solar_wind` reads."""
    return SOURCE_FETCHED if fetched.exists() else SOURCE_STAND_IN


def usable_file(fetched: Path = FETCHED_TABLE, stand_in: Path = STAND_IN) -> Path:
    """Return the table :func:`load_usable_solar_wind` reads."""
    return fetched if fetched.exists() else stand_in


def load_usable_solar_wind(fetched: Path = FETCHED_TABLE, stand_in: Path = STAND_IN) -> UsableShares:
    """Return {region: {battery hours: share}}, from the fetched table where it exists and the world average where not.

    Raises:
        ValueError: If a region's shares are not between zero and one, or fall as the hours of battery rise.
    """
    table = pd.read_csv(usable_file(fetched, stand_in), comment="#").sort_values("battery_hours")
    usable: UsableShares = {}
    for region, rows in table.groupby("region"):
        if not rows["share"].between(0.0, 1.0).all() or not rows["share"].is_monotonic_increasing:
            raise ValueError(f"{region}: shares must lie between 0 and 1 and never fall with more battery")
        usable[str(region)] = dict(zip(rows["battery_hours"].astype(float), rows["share"].astype(float), strict=True))
    return usable


def load_places(folder: Path, country_regions: Mapping[str, str]) -> pd.DataFrame:
    """Return the atlas's places with the electricity used near each and the game region each is in."""
    demand = pd.read_csv(folder / "voronoi_electricity_demand.csv")[["location_id", "annual_demand_kwh"]]
    countries = pd.read_csv(folder / "voronoi_overlapping_countries.csv")[["location_id", "country_iso3"]]
    places = demand.merge(countries, on="location_id")
    return places.assign(region=places["country_iso3"].map(country_regions))[
        ["location_id", "region", "annual_demand_kwh"]
    ]


def main() -> None:
    """Write the regional table from the fetched atlas, beside it and out of git."""
    summaries = sorted(ATLAS_RAW.glob("summary_w*.parquet"))
    if not summaries:
        raise SystemExit(f"Ember's atlas not found in {ATLAS_RAW} — see data/README.md")
    columns = ["location_id", "solar_gw", "wind_gw", "batt_gwh", "annual_cf"]
    runs = pd.concat([pd.read_parquet(path, columns=columns) for path in summaries], ignore_index=True)
    table = regional_shares(best_share(runs), load_places(ATLAS_RAW, load_country_regions()))
    write_with_header(
        table.assign(share=table["share"].round(4)),
        FETCHED_TABLE,
        "The most of a flat load that solar and onshore wind can meet, by hours of battery (hours of average use),\n"
        f"when they make at most {MOST_MADE} times the need over a year. Places averaged by electricity use.\n"
        "Built from Ember's Wind + Solar + Battery Atlas by redworlds.jobs.prepare_usable_solar_wind.\n"
        "Not committed: the atlas's code repository states no licence.",
    )
    print((100 * table.pivot(index="region", columns="battery_hours", values="share")).round(0).to_string())
    print(f"\nWrote {len(table)} rows to {FETCHED_TABLE}")


if __name__ == "__main__":
    main()
