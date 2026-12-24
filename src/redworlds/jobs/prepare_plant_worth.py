"""What one TWh from a plant that runs all year replaces, read from Ember's hourly model.

A tape that builds power replaces fossil power, but not always one TWh for one. A nuclear or geothermal plant
runs day and night, all year. On a grid with little solar and wind every TWh of it saves a TWh of fossil power. Where
solar and wind already meet much of the need, part of what the plant makes comes when they have it covered. That part
pushes *them* out, and saves no fuel.

**How it is worked out.** The model behind ``prepare_usable_solar_wind`` gives the share of a steady need that each
mix of solar, wind and battery meets at 4,465 places, through ten years of weather. A steady plant that meets a tenth
of the need leaves the same solar, wind and battery beside nine tenths of it. The fossil power before, less the
fossil power after, over what the plant made, is what a TWh of it replaces. Each place builds the mix that meets
most of its need for what it makes, as in ``best_share``. Places are averaged by electricity use.

**Limits.** No power lines between places, so more is thrown away than in life: leans low. A steady need, and no hydro
that waits its turn: leans low too. Solar and wind already built are taken to stay. A planner who sees the plant coming
might build less of them, and then it replaces less fossil power still: leans high.

``just prepare-plant-worth`` writes the regional table, which stays out of git (the atlas's code repository states no
licence). ``data/baseline/plant_worth_world.csv`` is the committed stand-in: the world's average, rounded.

References:
  - docs/plans/04-power-pathways.md — task 14
  - Walter et al. 2026, *Harnessing the winds*, Ember
"""

from pathlib import Path

import numpy as np
import pandas as pd

from redworlds.jobs.electricity_forward import RECORD_LAST_YEAR, ForwardRule, solar_wind_share_of_room
from redworlds.jobs.prepare_electricity import BASELINE_DATA, load_country_regions, write_with_header
from redworlds.jobs.prepare_usable_solar_wind import ATLAS_RAW, load_places
from redworlds.jobs.technology_recipes import WORLD

FETCHED_TABLE = ATLAS_RAW / "plant_worth.csv"
STAND_IN = BASELINE_DATA / "plant_worth_world.csv"

# The part of the need the plant meets. A single reactor meets far less; a tenth is wide enough for the model's grid.
STEADY_PART: float = 0.1
BATTERY_HOURS: tuple[float, ...] = (0.0, 1.0, 2.0, 4.0, 8.0, 12.0)
SHARES: tuple[float, ...] = tuple(round(0.1 * tenth, 1) for tenth in range(10))
MADE_OVER_NEED = np.arange(0.05, 2.01, 0.05)
SOLAR_GW, WIND_GW = np.arange(11), np.arange(7)

# {region: {hours of battery: {solar and wind's share: TWh of fossil power replaced for each TWh}}}
type PlantWorth = dict[str, dict[float, dict[float, float]]]


def fossil_replaced(met: float, met_after: float, steady: float) -> float:
    """Return the fossil power a steady plant replaces for each unit it makes.

    Args:
        met: Share of the need that solar and wind meet without the plant.
        met_after: Share of what the plant leaves that the same solar and wind then meet.
        steady: The plant's output over the need.
    """
    if not 0.0 < steady < 1.0:
        raise ValueError(f"the plant must meet part of the need; got {steady}")
    return ((1.0 - met) - (1.0 - steady) * (1.0 - met_after)) / steady


def met_grid(runs: pd.DataFrame, places: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Return the share of the need met, by place, GW of solar, GW of wind and level of battery; and the levels."""
    levels = np.sort(runs["batt_gwh"].unique())
    kept = runs[runs["location_id"].isin(places) & (runs["solar_gw"] <= SOLAR_GW[-1])]
    grid = np.zeros((len(places), len(SOLAR_GW), len(WIND_GW), len(levels)), dtype=np.float32)
    at = (np.searchsorted(places, kept["location_id"]), kept["solar_gw"], kept["wind_gw"])
    grid[(*at, np.searchsorted(levels, kept["batt_gwh"]))] = kept["annual_cf"]
    return grid, levels


def read_grid(grid: np.ndarray, levels: np.ndarray, solar: np.ndarray, wind: np.ndarray, battery: float) -> np.ndarray:
    """Return each place's share met at its own solar and wind and one level of battery, on straight lines between."""
    place = np.arange(len(grid))
    corners = []
    for axis, value in ((SOLAR_GW, solar), (WIND_GW, wind), (levels, np.full(len(grid), battery))):
        held = np.clip(value, axis[0], axis[-1]).astype(float)
        below = np.clip(np.searchsorted(axis, held, side="right") - 1, 0, len(axis) - 2)
        corners.append((below, (held - axis[below]) / (axis[below + 1] - axis[below])))
    met = np.zeros(len(grid))
    for corner in np.ndindex(2, 2, 2):
        weight = np.ones(len(grid))
        for (_, part), upper in zip(corners, corner, strict=True):
            weight = weight * (part if upper else 1.0 - part)
        index = [below + upper for (below, _), upper in zip(corners, corner, strict=True)]
        met += weight * grid[place, index[0], index[1], index[2]]
    return met


def worth_by_share(grid: np.ndarray, levels: np.ndarray, weight: np.ndarray, battery: float) -> dict[float, float]:
    """Return {solar and wind's share of the need: fossil power replaced for each TWh} over a region's places.

    Args:
        grid: From :func:`met_grid`, for the region's places.
        levels: The levels of battery in it.
        weight: Each place's weight, summing to one.
        battery: Hours of battery.
    """
    solar, wind = (axis.ravel() for axis in np.meshgrid(SOLAR_GW, WIND_GW, indexing="ij"))
    made = grid[:, 1, 0, 0][:, None] * solar + grid[:, 0, 1, 0][:, None] * wind
    met = np.stack(
        [
            read_grid(grid, levels, np.full(len(grid), s), np.full(len(grid), w), battery)
            for s, w in zip(solar, wind, strict=True)
        ],
        axis=1,
    )
    place = np.arange(len(grid))
    left = 1.0 / (1.0 - STEADY_PART)
    shares, worth = [0.0], [1.0]
    for most in MADE_OVER_NEED:
        chosen = np.where(made <= most, met, -1.0).argmax(axis=1)
        before = float(weight @ met[place, chosen])
        after = float(weight @ read_grid(grid, levels, solar[chosen] * left, wind[chosen] * left, battery * left))
        if before > shares[-1]:
            shares.append(before)
            worth.append(fossil_replaced(before, after, STEADY_PART))
    return {share: float(np.interp(share, shares, worth)) for share in SHARES if share <= shares[-1]}


def load_plant_worth(fetched: Path = FETCHED_TABLE, stand_in: Path = STAND_IN) -> PlantWorth:
    """Return the table by region where it has been built, and the committed world average where not."""
    table = pd.read_csv(fetched if fetched.exists() else stand_in, comment="#")
    worth: PlantWorth = {}
    for _, rows in table.groupby(["region", "battery_hours"]):
        region, hours = rows["region"].iloc[0], rows["battery_hours"].iloc[0]
        shares = zip(rows["share"].astype(float), rows["replaced"].astype(float), strict=True)
        worth.setdefault(str(region), {})[float(str(hours))] = dict(shares)
    return worth


def plant_worth(table: PlantWorth, region: str, share: float, battery: float) -> float:
    """Return what a TWh from a steady plant replaces, on straight lines between the table's hours and shares."""
    by_hours = table.get(region, table[WORLD])
    hours = sorted(by_hours)
    at_hours = [np.interp(share, sorted(by_hours[h]), [by_hours[h][s] for s in sorted(by_hours[h])]) for h in hours]
    return float(np.interp(battery, hours, at_hours))


def worth_in_walk(table: PlantWorth, generation: pd.DataFrame, rule: ForwardRule, region: str, year: int) -> float:
    """Return what a steady plant's TWh replaces in one region and year of the walk.

    Args:
        table: From :func:`load_plant_worth`.
        generation: TWh by region, year and source, the record with the forward years after it.
        rule: The forward rule that made them.
        region: The region.
        year: The year, from the record's last on.
    """
    if year < RECORD_LAST_YEAR:
        raise ValueError(f"the rule starts in {RECORD_LAST_YEAR}; got {year}")
    rows = generation[(generation["region"] == region) & (generation["year"] == year)]
    share = solar_wind_share_of_room(rows.set_index("variable")["value"].astype(float).to_dict())
    years = sorted(rule.battery_hours)
    battery = float(np.interp(year, years, [rule.battery_hours[y] for y in years]))
    return plant_worth(table, region, share, battery)


def main() -> None:
    """Write the regional table from the fetched atlas, beside it and out of git, and print the world's."""
    summaries = sorted(ATLAS_RAW.glob("summary_w*.parquet"))
    if not summaries:
        raise SystemExit(f"Ember's atlas not found in {ATLAS_RAW} — see data/README.md")
    columns = ["location_id", "solar_gw", "wind_gw", "batt_gwh", "annual_cf"]
    runs = pd.concat([pd.read_parquet(path, columns=columns) for path in summaries], ignore_index=True)
    places = load_places(ATLAS_RAW, load_country_regions()).dropna(subset=["region"])
    places = places[places["location_id"].isin(runs["location_id"]) & (places["annual_demand_kwh"] > 0.0)]
    rows = []
    for region, here in [*places.groupby("region"), (WORLD, places)]:
        use = here.groupby("location_id")["annual_demand_kwh"].sum().sort_index()
        grid, levels = met_grid(runs, use.index.to_numpy())
        weight = (use / use.sum()).to_numpy()
        rows += [
            {"region": region, "battery_hours": hours, "share": share, "replaced": round(worth, 4)}
            for hours in BATTERY_HOURS
            for share, worth in worth_by_share(grid, levels, weight, hours).items()
        ]
    table = pd.DataFrame(rows)
    write_with_header(
        table,
        FETCHED_TABLE,
        "TWh of fossil power that one TWh from a steady plant replaces, by hours of battery and by the share of\n"
        "the need that solar and wind already meet (of what other clean supply leaves). Places averaged by\n"
        "electricity use.\n"
        "Built from Ember's Wind + Solar + Battery Atlas by redworlds.jobs.prepare_plant_worth.\n"
        "Not committed: the atlas's code repository states no licence.",
    )
    world = table[table["region"] == WORLD].pivot(index="battery_hours", columns="share", values="replaced")
    print(world.round(2).to_string())
    print(f"\nWrote {len(table)} rows to {FETCHED_TABLE}")


if __name__ == "__main__":
    main()
