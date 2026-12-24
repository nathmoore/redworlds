"""Solve the committed tapes and write the deterministic table consumed by Red Carbon.

**The game opens in 2040, and this job can price a 2050 opening too.** The opening year is one argument
(``just export-tapes 2050``). Every tape is solved on the baseline walk's world of that year, and
again in the later worlds of ``opening_world.solve_years``, so that its effect can change between the
opening and 2100. Every figure in the table is in the walked worlds' own tonnes.

All nine records are executable. A provisional result is usable for the MVP but carries a
named material limitation. BUILD and grid operating shocks are sampled at four deployment
fractions because changing ``A`` and re-inverting the Leontief matrix is non-linear.

References:
  - docs/design/red_carbon_contract.md §4.4 — the table's shape
  - docs/design/assumptions.md — "The tapes are solved on the walked world"
"""

import argparse
import json
import math
import subprocess
from collections.abc import Mapping
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path
from typing import Any

import pandas as pd
import pymrio

from redworlds.config import load_config
from redworlds.engine.io_tables import CO2_STRESSOR, GHG_EXTENSION, GHG_STRESSOR, emissions_to_tonnes
from redworlds.engine.regions import load_region_names
from redworlds.engine.scoring import (
    BUILD_OPERATION_RAMP_YEARS,
    DEFAULT_RAMP_YEARS,
    JCURVE_STEP_YEARS,
    WINDOW_END,
    WINDOW_START,
)
from redworlds.jobs.hindcast_sectors import CHECK_YEAR
from redworlds.jobs.opening_world import (
    check_same_walk,
    load_walked_world,
    real_world_factors,
    record_in_world,
    solve_years,
)
from redworlds.jobs.prepare_sector_co2 import load_sector_co2
from redworlds.jobs.prepare_spending import product_elasticities
from redworlds.jobs.run_tapes import (
    BUILD_DEPLOYMENT_SAMPLES,
    TapeResult,
    across_window,
    run_build_tape,
    run_grid_tape,
    run_lifetime_tape,
    run_reduce_tape,
    run_swap_tape,
)
from redworlds.jobs.scoreboard import SECTORS_FILE, WALK_RUN, WORLD, load_walk_record
from redworlds.jobs.tape_records import (
    load_scenario_lifetimes,
    load_scenario_weights,
    load_tape_records,
    validate_baskets,
)
from redworlds.jobs.walk_baseline import load_walk_base, walk_stamp

_REPO_ROOT = Path(__file__).parents[3]
DEFAULT_EXPORT_DIR = _REPO_ROOT / "data" / "exports"
SCHEMA_PATH = _REPO_ROOT / "data" / "tech_choices" / "tape_table.schema.json"
SCHEMA_VERSION: int = 2
# A brick is what the peg delivers, not a round billion.
#
# eca_nuclear's cover, one reactor, is the peg (red_carbon_contract.md §2): brick-calibrated
# covers are sized to match it, so the unit has to *be* it. What a reactor delivers depends on
# the grid it joins, so there is one brick for each year the game may open in. A record may
# instead name a physical-ceiling cover when one brick is not physically available.
#
# Declared rather than derived from nuclear's solve, to keep the unit from moving underfoot
# whenever the walk is re-run: a brick that silently re-based itself would re-scale every
# other tape's copies with nothing failing. `test_the_brick_is_the_peg` asserts the two agree,
# so a genuine change to nuclear breaks the build and the constant is updated deliberately.
BRICK_TONNES: dict[int, float] = {2040: 2.309e8, 2050: 1.785e8}
SOLVABLE_STATUSES: tuple[str, ...] = ("ready", "provisional")
# An intensity scalar turned 2011 tonnes into 2050 tonnes until the tapes were solved on the walked world.
# The field stays, at 1.0, so that a reader which still multiplies by it gets the right answer.
RETIRED_INTENSITY_SCALAR: float = 1.0

# What each record's deployment_curve means, so that a reader can rebuild a J-curve from the table alone.
DEPLOYMENT_CURVES: dict[str, dict[str, Any]] = {
    "reduce_default": {"starts": "first year of the window", "ramp_years": DEFAULT_RAMP_YEARS},
    "swap_default": {"starts": "first year of the window", "ramp_years": DEFAULT_RAMP_YEARS},
    "build_default": {
        "starts": "after build_years_reference years of construction",
        "ramp_years": BUILD_OPERATION_RAMP_YEARS,
    },
}
SCORING_RULE: str = (
    "A year's CO2e = annual_delta_operating_co2e_t x deployed share x effect_profile, plus "
    "annual_delta_construction_co2e_t in each year of construction. The deployed share rises in equal "
    "yearly steps from 1/ramp_years in the year its curve starts, to 1. effect_profile is five-yearly; "
    "read the years between off a straight line. The cumulative is the sum over the window, both ends included."
)


@dataclass(frozen=True)
class TapeInputs:
    """What every tape reads beside its record and its world."""

    baskets: dict[str, dict[str, float]]
    mean_lives: dict[str, dict[str, float]] = field(default_factory=dict)
    respend_weights: dict[str, dict[str, float]] | None = None
    region_names: dict[int, str] = field(default_factory=load_region_names)
    extension: str = GHG_EXTENSION
    stressor: str | tuple[str, ...] = GHG_STRESSOR
    co2_stressor: str | tuple[str, ...] = CO2_STRESSOR


def _provenance() -> str:
    """Return a stable source identifier without making export depend on Git being present."""
    try:
        commit = subprocess.run(
            ["git", "rev-parse", "--short", "HEAD"],
            cwd=_REPO_ROOT,
            check=True,
            capture_output=True,
            text=True,
        ).stdout.strip()
        dirty = subprocess.run(
            ["git", "status", "--porcelain", "--untracked-files=no"],
            cwd=_REPO_ROOT,
            check=True,
            capture_output=True,
            text=True,
        ).stdout
        if dirty:
            commit += "+dirty"
    except (FileNotFoundError, subprocess.CalledProcessError):
        commit = "unknown"
    return f"jobs/export_tape_table.py @ {commit}"


def solve_tape(
    world: pymrio.IOSystem,
    record: dict[str, Any],
    inputs: TapeInputs,
    samples: tuple[float, ...] = BUILD_DEPLOYMENT_SAMPLES,
) -> tuple[TapeResult, TapeResult | None]:
    """Solve one tape in one world with the runner its record calls for.

    Returns:
        The tape's result, at its cover for a BUILD tape and at its ceiling for any other; and
        its cover solved apart, for a tape whose cover is not a plain share of its ceiling.
    """
    common: dict[str, Any] = {
        "region_names": inputs.region_names,
        "extension": inputs.extension,
        "stressor": inputs.stressor,
        "co2_stressor": inputs.co2_stressor,
    }
    if record.get("mechanism") == "grid_efficiency":
        return run_grid_tape(world, record, samples=samples, **common), None
    if record.get("mechanism") == "product_lifetime_extension":
        return run_lifetime_tape(world, record, inputs.baskets, inputs.mean_lives, **common)
    if record["wing"] == "reduce":
        return run_reduce_tape(world, record, inputs.baskets, **common), None
    if record["wing"] == "swap":
        return run_swap_tape(world, record, inputs.baskets, respend_weights=inputs.respend_weights, **common), None
    return run_build_tape(world, record, samples=samples, respend_weights=inputs.respend_weights, **common), None


def solve_over_window(
    worlds: Mapping[int, pymrio.IOSystem],
    record: dict[str, Any],
    inputs: TapeInputs,
    base: pymrio.IOSystem | None = None,
    end_year: int = WINDOW_END,
    replaced_per_twh: Mapping[int, float] | None = None,
) -> tuple[TapeResult, TapeResult | None, dict[int, float]]:
    """Solve one tape in each world and score it over the window.

    Args:
        worlds: {year: world}. The earliest is the year the game opens in.
        record: The tape's record.
        inputs: What every tape reads.
        base: The 2011 table the walk started from, to restate a fuel tape's figures for each world
            (``opening_world.record_in_world``). Left out, records are used as they stand.
        end_year: Last year of the window.
        replaced_per_twh: For a power station, {year: TWh of fossil power each TWh it makes replaces} in
            each world (``jobs/plant_worth_report.py``). Left out, the record's own figure, or one for one.

    Returns:
        The scored result and the scored cover, as :func:`solve_tape`; and for a power station,
        {year: share of the region's fossil-power purchases one cover replaces}.
    """
    opening_year = min(worlds)
    region = inputs.region_names[record["region_id"]]
    fuels = record.get("energy_source_products") or list(inputs.baskets.get(record["scenario_category"], {}))
    results: dict[int, TapeResult] = {}
    covers: dict[int, TapeResult] = {}
    for year, world in worlds.items():
        restated = record if base is None else record_in_world(record, world, base, region, fuels)
        if replaced_per_twh is not None:
            restated = {**restated, "fossil_replaced_per_twh": replaced_per_twh[year]}
        samples = BUILD_DEPLOYMENT_SAMPLES if year == opening_year else (1.0,)
        results[year], cover = solve_tape(world, restated, inputs, samples)
        if cover is not None:
            covers[year] = cover
    displaced = {
        year: result.fossil_share_displaced
        for year, result in results.items()
        if result.fossil_share_displaced is not None
    }
    return across_window(results, end_year), across_window(covers, end_year) if covers else None, displaced


def _common(record: dict[str, Any], provenance: str) -> dict[str, Any]:
    common = {
        "status": record["status"],
        "region_id": record["region_id"],
        "wing": record["wing"],
        "build_years_reference": record.get("build_years_reference", 0),
        "deployment_curve": record["deployment_curve"],
        "cover_magnitude": record["cover_magnitude"],
        "regional_ceiling": record["regional_ceiling"],
        "regional_ceiling_unit": record["regional_ceiling_unit"],
        "provenance": provenance,
    }
    if record["status"] == "provisional":
        common["limitation"] = record["beta_day_assumption"].strip()
    return common


def _copies(cumulative_t: float, brick_t: float) -> int:
    """Whole abatement bricks delivered; a backfire cannot become positive via ``abs``."""
    return max(0, math.floor(-cumulative_t / brick_t))


def _cover_reading(
    record: dict[str, Any], cumulative_t: float, brick_t: float, cover_cumulative_t: float | None = None
) -> dict[str, Any]:
    """State a tape's value at its *cover* magnitude, which is what covers are calibrated on.

    Two different quantities have been called "the brick reading". ``cumulative_curve_co2e_t``
    is whatever deployment the tape was solved at, and that differs by wing: a BUILD tape is
    solved at its cover, a Y-side tape at its ceiling. Reporting both under one name is how a
    calibration pass ends up comparing a cover against a ceiling without noticing.

    So this emits the cover figure explicitly, plus the scale between cover and ceiling, plus
    a sentence naming which is which.

    ``cover_calibration`` is emitted as its own field rather than only as prose inside
    ``cover_basis``, because a caller has to branch on it. A consumer checking that every cover
    lands on the peg must skip the ones that are not calibrated to it: a physical-ceiling cover
    is everything the region could do, and no magnitude beyond that exists.

    Args:
        record: The tape's record.
        cumulative_t: ``cumulative_curve_co2e_t``, in tonnes.
        brick_t: The opening year's brick, in tonnes.
        cover_cumulative_t: The cover's own cumulative, for a tape whose cover is not a plain
            share of its ceiling.
    """
    calibration = record.get("cover_calibration", "brick")
    if cover_cumulative_t is not None:
        return {
            "cumulative_at_cover_co2e_t": cover_cumulative_t,
            "bricks_at_cover": -cover_cumulative_t / brick_t,
            "regional_ceiling_scale": None,
            "cover_calibration": calibration,
            "cover_basis": "cover and ceiling solved separately from N / (mean life + N); not linearly scaled",
        }
    cover_key = record["ceiling_cover_key"]
    cover = record["cover_magnitude"][cover_key]
    scale = record["regional_ceiling"] / cover
    solved_at = "cover" if record["wing"] == "build" else "ceiling"
    at_cover = cumulative_t if solved_at == "cover" else cumulative_t / scale
    basis = f"solved at {solved_at}; ceiling is {scale:g}x the cover of {cover:g} {cover_key}"
    if calibration == "physical_ceiling":
        basis += "; cover is the full physical programme, not calibrated to one brick"
    return {
        "cumulative_at_cover_co2e_t": at_cover,
        "bricks_at_cover": -at_cover / brick_t,
        "regional_ceiling_scale": scale,
        "cover_calibration": calibration,
        "cover_basis": basis,
    }


def magnitude_between(cover: float, cover_bricks: float, ceiling: float, ceiling_bricks: float) -> float | None:
    """Return the magnitude worth one brick on the curve ``bricks = a x N / (b + N)`` through two solved points.

    Extra years of life remove N / (life + N) of what is bought, a different share for each product. One
    curve of the same shape through the cover and the ceiling stands for the basket. None where no
    magnitude reaches one brick.
    """
    bend = cover * ceiling * (ceiling_bricks - cover_bricks) / (cover_bricks * ceiling - ceiling_bricks * cover)
    most = cover_bricks * (bend + cover) / cover
    return bend / (most - 1.0) if most > 1.0 else None


def one_brick(record: dict[str, Any], bricks_at_cover: float, bricks_at_ceiling: float | None = None) -> dict[str, Any]:
    """Return the magnitude that would deliver exactly one brick, and whether the region could do it.

    How much of a thing makes a brick is an output of the engine, not an input to it
    (red_carbon_contract.md §2). It is worked out in proportion from the solved cover, or for
    extra years of life from the curve through the cover and the ceiling
    (:func:`magnitude_between`).

    Args:
        record: The tape's record.
        bricks_at_cover: What its cover delivers, in bricks of the opening year.
        bricks_at_ceiling: What its ceiling delivers, given for extra years of life alone.
    """
    if bricks_at_ceiling is not None:
        unit = "extra_years_of_life"
        cover = record["cover_magnitude"][unit]
        magnitude = magnitude_between(cover, bricks_at_cover, record["regional_ceiling"], bricks_at_ceiling)
    else:
        unit = record["ceiling_cover_key"]
        cover = record["cover_magnitude"][unit]
        magnitude = cover / bricks_at_cover if bricks_at_cover > 0.0 else None
    within = magnitude is not None and magnitude <= record["regional_ceiling"]
    return {"magnitude": magnitude, "unit": unit, "within_regional_ceiling": within}


def effect_profile(result: TapeResult, opening_year: int) -> list[dict[str, float]]:
    """Return the tape's effect at full deployment against its opening year's, every five years."""
    return [
        {"year": opening_year + offset, "co2e": co2e, "co2": co2}
        for offset, (co2e, co2) in enumerate(zip(result.change, result.change_co2, strict=True))
        if offset % JCURVE_STEP_YEARS == 0
    ]


def tape_payload(
    record: dict[str, Any],
    result: TapeResult,
    provenance: str,
    co2e_to_tonnes: float,
    opening_year: int,
    brick_t: float,
    cover_result: TapeResult | None = None,
    displaced: Mapping[int, float] | None = None,
) -> dict[str, Any]:
    """Return one tape's entry in the table, in tonnes.

    Args:
        record: The tape's record.
        result: The tape scored over the window.
        provenance: Which code wrote it.
        co2e_to_tonnes: Tonnes per unit of the table's CO2-equivalent row.
        opening_year: First year of the window.
        brick_t: The opening year's brick, in tonnes.
        cover_result: The cover scored apart, where it is not a plain share of the ceiling.
        displaced: For a power station, {year: share of the region's fossil-power purchases one cover replaces}.
    """
    cumulative_t = result.cumulative_curve * co2e_to_tonnes
    cover_t = None if cover_result is None else cover_result.cumulative_curve * co2e_to_tonnes
    reading = _cover_reading(record, cumulative_t, brick_t, cover_t)
    payload = {
        **_common(record, provenance),
        # The years the engine scored with. Smart Grid's record names a five-year programme, and it is
        # scored on a ramp from the first year; a reader takes any other number here as a BUILD curve.
        "build_years_reference": result.build_years,
        "annual_delta_construction_co2e_t": result.annual_delta_construction * co2e_to_tonnes,
        "annual_delta_operating_co2e_t": result.annual_delta * co2e_to_tonnes,
        "annual_delta_construction_co2_t": result.annual_delta_construction_co2_t,
        "annual_delta_operating_co2_t": result.annual_delta_co2_t,
        "effect_profile": effect_profile(result, opening_year),
        "gdp_impact_full": result.gdp_impact,
        "cumulative_full_flat_co2e_t": result.cumulative_full_flat * co2e_to_tonnes,
        "cumulative_full_flat_co2_t": result.cumulative_full_flat_co2_t,
        "cumulative_curve_co2e_t": cumulative_t,
        "cumulative_curve_co2_t": result.cumulative_curve_co2_t,
        **reading,
        "one_brick": one_brick(
            record, reading["bricks_at_cover"], None if cover_t is None else -cumulative_t / brick_t
        ),
        "copies": _copies(cumulative_t, brick_t),
        "copies_basis": "max(0, floor(-cumulative_curve_co2e_t / brick_co2e_t))",
        "jcurve_co2e_t": [
            {"year": int(point["year"]), "value": point["value"] * co2e_to_tonnes} for point in result.jcurve
        ],
    }
    if result.deltas_by_deployment is not None:
        payload["deltas_by_deployment_co2e_t"] = {
            fraction: value * co2e_to_tonnes for fraction, value in result.deltas_by_deployment.items()
        }
        payload["deltas_by_deployment_co2_t"] = result.deltas_by_deployment_co2_t
    if displaced:
        covers = min(reading["regional_ceiling_scale"], 1.0 / max(displaced.values()))
        payload["fossil_power_share_displaced"] = {str(year): share for year, share in displaced.items()}
        payload["copies"] = _copies(cumulative_t * covers, brick_t)
        payload["copies_basis"] = (
            "max(0, floor(-cumulative_curve_co2e_t * covers / brick_co2e_t)), where covers is the smaller of "
            "regional_ceiling_scale and 1 / the largest fossil_power_share_displaced: a power station can "
            "only replace the fossil power that is there"
        )
    return payload


def build_tape_table(
    worlds: Mapping[int, pymrio.IOSystem],
    records: dict[str, dict[str, Any]],
    inputs: TapeInputs,
    base: pymrio.IOSystem | None = None,
    stamp: str = "unknown",
    provenance: str | None = None,
    end_year: int = WINDOW_END,
    brick_t: float | None = None,
    real_world: dict[str, float] | None = None,
) -> dict[str, Any]:
    """Solve ready and provisional tapes; retain held records without assigning a score.

    Args:
        worlds: {year: walked world}. The earliest is the year the game opens in.
        records: As ``tape_records.load_tape_records`` returns.
        inputs: What every tape reads beside its record.
        base: The 2011 table the walk started from (:func:`solve_over_window`).
        stamp: The fingerprint of the walk that built the worlds.
        provenance: Which code wrote the table; read from Git if not given.
        end_year: Last year of the window.
        brick_t: The brick, in tonnes; the declared one for the opening year if not given.
        real_world: {World and each region: recorded CO2 over walked CO2}
            (``opening_world.real_world_factors``). Carried in the table and applied to nothing.
    """
    opening_year = min(worlds)
    if brick_t is None:
        brick_t = BRICK_TONNES[opening_year]
    provenance = provenance or _provenance()
    co2e_to_tonnes = emissions_to_tonnes(worlds[opening_year], 1.0, inputs.extension, inputs.stressor)
    tapes: dict[str, Any] = {}
    for key, record in records.items():
        if record["status"] not in SOLVABLE_STATUSES:
            tapes[key] = {**_common(record, provenance), "held_reason": record["beta_day_assumption"].strip()}
            continue
        result, cover, displaced = solve_over_window(worlds, record, inputs, base, end_year)
        tapes[key] = tape_payload(record, result, provenance, co2e_to_tonnes, opening_year, brick_t, cover, displaced)

    return {
        "$schema": str(SCHEMA_PATH.relative_to(_REPO_ROOT)),
        "schema_version": SCHEMA_VERSION,
        "opening_year": opening_year,
        "window_end_year": end_year,
        "baseline": {
            "stamp": stamp,
            "solved_years": sorted(worlds),
            "note": "Worlds of the baseline walk (docs/design/baseline_walk.md). Two tables with the same stamp "
            "were solved on the same worlds.",
        },
        "intensity_scalar_2050": RETIRED_INTENSITY_SCALAR,
        "brick_co2e_t": brick_t,
        "units": {
            "co2e": "tonnes CO2-eq",
            "co2": "tonnes CO2",
            "money": "2011 million EUR, basic prices",
        },
        "deployment_curves": DEPLOYMENT_CURVES,
        "scoring_rule": SCORING_RULE,
        "real_world_factor": {
            "year": CHECK_YEAR,
            "gas": "co2",
            "applied": False,
            "world": (real_world or {}).get(WORLD),
            "regions": {region: factor for region, factor in (real_world or {}).items() if region != WORLD},
            "note": "Recorded CO2 over the walk's CO2 in the same year. Multiply a figure by it to state it at the "
            "real world's level. No figure in this table has been multiplied by it.",
        },
        "tapes": tapes,
    }


def write_tape_table(table: dict[str, Any], destination: Path) -> None:
    """Write a table with stable key ordering and formatting."""
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(json.dumps(table, indent=2, sort_keys=True, ensure_ascii=False) + "\n", encoding="utf-8")


def summary_lines(table: dict[str, Any]) -> list[str]:
    """Return one line per solved tape: what its cover delivers and how much of it makes a brick."""
    lines = [f"One brick is {table['brick_co2e_t'] / 1e9:.3f} Gt CO2e, {table['opening_year']} to 2100"]
    for key, tape in table["tapes"].items():
        if "one_brick" not in tape:
            lines.append(f"  {key}: held")
            continue
        brick = tape["one_brick"]
        needed = "nothing reaches a brick"
        if brick["magnitude"] is not None:
            needed = f"one brick = {brick['magnitude']:,.4g} {brick['unit']}"
            needed += "" if brick["within_regional_ceiling"] else ", more than the region's ceiling"
        last = tape["effect_profile"][-1]["co2e"]
        lines.append(
            f"  {key}: cover {tape['cumulative_at_cover_co2e_t'] / 1e9:.3f} Gt, {tape['bricks_at_cover']:.3f} bricks; "
            f"{needed}; effect in 2100 x{last:.2f}; copies {tape['copies']}"
        )
    return lines


def load_table_inputs(opening_year: int, worlds_path: Path) -> dict[str, Any]:
    """Load everything :func:`build_tape_table` takes for one opening year, checked to be of one walk.

    Raises:
        FileNotFoundError: If a walked world has not been built.
        ValueError: If the worlds, or the walk's CO2 by sector, come from different walks.
    """
    base = load_walk_base(worlds_path)
    walked = [load_walked_world(year, worlds_path, base) for year in solve_years(opening_year)]
    stamps = {world.name: world.stamp for world in walked}
    stamps[SECTORS_FILE] = load_walk_record(worlds_path)["runs"][WALK_RUN]["stamp"]
    walk_sectors = pd.read_csv(worlds_path / SECTORS_FILE)
    return {
        "worlds": {world.year: world.world for world in walked},
        "records": load_tape_records(),
        "inputs": TapeInputs(load_scenario_weights(), load_scenario_lifetimes(), product_elasticities()),
        "base": base,
        "stamp": check_same_walk(stamps),
        "real_world": real_world_factors(walk_sectors, load_sector_co2(), CHECK_YEAR),
    }


def main(arguments: list[str] | None = None) -> None:
    """Export ``tape_table_<opening year>_<date>.json`` for one opening year."""
    parser = argparse.ArgumentParser(description="Solve the tapes and write the table the game reads.")
    parser.add_argument("opening_year", nargs="?", type=int, choices=sorted(BRICK_TONNES), default=WINDOW_START)
    opening_year = parser.parse_args(arguments).opening_year

    loaded = load_table_inputs(opening_year, Path(load_config()["data"]["worlds_path"]))
    check_same_walk({"the saved worlds": loaded["stamp"]}, current=walk_stamp())
    baskets = {category: list(weights) for category, weights in loaded["inputs"].baskets.items()}
    validate_baskets(loaded["worlds"][opening_year], baskets, loaded["records"])
    table = build_tape_table(**loaded)
    destination = DEFAULT_EXPORT_DIR / f"tape_table_{opening_year}_{date.today().isoformat()}.json"
    write_tape_table(table, destination)
    print("\n".join(summary_lines(table)))
    print(f"Exported {len(table['tapes'])} tapes to {destination}")


if __name__ == "__main__":
    main()
