"""Run a tape record against a world and return its numbers.

This is the layer between a tape record and the engine. `apply_reduce` takes a region
label, a list of product labels and a fraction; a record carries a region *id*, a scenario
category and a ceiling. Translating one into the other is deliberately not the engine's
job — engine functions stay pure and know nothing about the game's tape ids.

Y-side REDUCE and SWAP shocks are solved once at full deployment. BUILD operation changes
``A`` and is not linear after the Leontief inverse is rebuilt, so it is solved at 0.25,
0.5, 0.75 and 1.0. The export gives the game those four points for interpolation.

Each runner solves a tape in one world and scores it as if that world lasted the whole window.
:func:`across_window` takes the same tape solved in the worlds of several years and scores it with
its effect moving in straight lines from one to the next.

References:
  - docs/design/red_carbon_contract.md §4.4 — the precomputed table and why one solve is enough
  - docs/design/assumptions.md — "The tapes are solved on the walked world"
"""

from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field, replace
from typing import Any

import pymrio

from redworlds.actions.build import (
    DEFAULT_CAPEX_SPLIT,
    FOSSIL_ELECTRICITY,
    apply_build_construction,
    apply_build_operation,
    fossil_share_displaced,
)
from redworlds.actions.grid import ELECTRICITY_DELIVERY, ELECTRICITY_GENERATION, apply_grid_efficiency
from redworlds.actions.reduce import apply_reduce
from redworlds.actions.swap import apply_swap
from redworlds.engine.io_tables import (
    CO2_STRESSOR,
    CONSUMPTION_CATEGORIES,
    GFCF,
    GHG_EXTENSION,
    GHG_STRESSOR,
    HOUSEHOLDS,
    emissions_to_tonnes,
)
from redworlds.engine.regions import load_region_names
from redworlds.engine.scoring import (
    WINDOW_END,
    WINDOW_START,
    annual_delta,
    build_deployment_curves,
    change_over_window,
    combine_jcurves,
    cumulative_delta,
    deployment_curve,
    gdp_impact,
)
from redworlds.jobs.tape_records import lifetime_weights, weights_for

BUILD_DEPLOYMENT_SAMPLES: tuple[float, ...] = (0.25, 0.5, 0.75, 1.0)


def _direct_emissions_shares(record: dict[str, Any]) -> dict[str | tuple[str, ...], float] | None:
    """Translate optional record fields into the two characterised impact rows."""
    co2e_share = record.get("direct_emissions_share_co2e")
    co2_share = record.get("direct_emissions_share_co2")
    if co2e_share is None and co2_share is None:
        return None
    if co2e_share is None or co2_share is None:
        raise ValueError(f"{record['key']!r} must provide both direct-emissions shares")
    return {GHG_STRESSOR: float(co2e_share), CO2_STRESSOR: float(co2_share)}


@dataclass(frozen=True)
class TapeResult:
    """One tape solved at full deployment and scored over the window.

    CO2-equivalent figures are in the table's own unit (kg for EXIOBASE); fields ending
    ``_co2_t`` are tonnes of CO2 alone, and None where the CO2 row was not asked for. Every
    delta is signed: negative means the tape abates.

    Attributes:
        key: The tape id the game sends.
        region: The region label the shock was applied to.
        annual_delta: The change per year, fully deployed, in the opening year's world.
        annual_delta_co2_t: The same for CO2 alone.
        gdp_impact: Change in world final demand, in the table's monetary unit. Negative
            means the economy contracted, which under rule RE2 is what REDUCE does.
        products: How many products the basket held, for a sanity check at export.
        build_years: Years of construction; 0 for a tape that is not built.
        annual_delta_construction: The change per year while it is being built.
        annual_delta_construction_co2_t: The same for CO2 alone.
        deltas_by_deployment: For a tape that changes ``A``, the operating change at each
            deployment sampled.
        deltas_by_deployment_co2_t: The same for CO2 alone.
        fossil_share_displaced: For a power station, the share of the fossil electricity its
            region buys that one cover replaces.
        change: One multiplier per year on ``annual_delta``, 1.0 in the opening year.
        change_co2: The same for CO2 alone.
        cumulative_full_flat: The sum over the window if fully deployed from the first year.
        cumulative_curve: The sum over the window on the tape's real deployment curve.
        jcurve: Five-yearly points across the window, as the game charts them.
    """

    key: str
    region: str
    annual_delta: float
    annual_delta_co2_t: float | None
    gdp_impact: float
    products: int = 0
    build_years: int = 0
    annual_delta_construction: float = 0.0
    annual_delta_construction_co2_t: float | None = 0.0
    deltas_by_deployment: dict[str, float] | None = None
    deltas_by_deployment_co2_t: dict[str, float] | None = None
    fossil_share_displaced: float | None = None
    change: tuple[float, ...] = ()
    change_co2: tuple[float, ...] = ()
    cumulative_full_flat: float = 0.0
    cumulative_full_flat_co2_t: float | None = None
    cumulative_curve: float = 0.0
    cumulative_curve_co2_t: float | None = None
    jcurve: list[dict[str, float]] = field(default_factory=list)


def across_window(solved: Mapping[int, TapeResult], end_year: int = WINDOW_END) -> TapeResult:
    """Score a tape over the window from its solves in the worlds of one or more years.

    Its effect at full deployment moves in straight lines between those years and holds after the
    last, and the tape's deployment curve is laid over that. Construction keeps its
    opening-year figure: it is over within twenty years and is a few per cent of the total.

    Args:
        solved: {year: the tape solved in that year's world}. The earliest is the window's
            first year, and the result carries its annual figures.
        end_year: Last year of the window.
    """
    start_year = min(solved)
    opening = solved[start_year]
    length = end_year - start_year + 1
    if opening.build_years:
        building, operating = build_deployment_curves(opening.build_years, start_year=start_year, end_year=end_year)
    else:
        building, operating = (0.0,) * length, deployment_curve(start_year=start_year, end_year=end_year)

    def spread(delta: float, curve: Sequence[float]) -> dict:
        return cumulative_delta(delta, curve, start_year, end_year)

    def score(
        deltas: dict[int, float], construction: float
    ) -> tuple[tuple[float, ...], float, float, list[dict[str, float]]]:
        """Return the yearly change, the flat sum, the real-curve sum and the J-curve."""
        delta = deltas[start_year]
        change = change_over_window(deltas, end_year)
        running = spread(delta, [deployed * factor for deployed, factor in zip(operating, change, strict=True)])
        being_built = spread(construction, building)
        curve = running["co2_delta_cumulative"] + being_built["co2_delta_cumulative"]
        jcurve = combine_jcurves(being_built["jcurve"], running["jcurve"])
        return change, spread(delta, change)["co2_delta_cumulative"], curve, jcurve

    change, flat, curve, jcurve = score(
        {year: result.annual_delta for year, result in solved.items()}, opening.annual_delta_construction
    )
    scored = replace(opening, change=change, cumulative_full_flat=flat, cumulative_curve=curve, jcurve=jcurve)
    co2 = {year: result.annual_delta_co2_t for year, result in solved.items() if result.annual_delta_co2_t is not None}
    if len(co2) < len(solved) or opening.annual_delta_construction_co2_t is None:
        return scored
    change, flat, curve, _ = score(co2, opening.annual_delta_construction_co2_t)
    return replace(scored, change_co2=change, cumulative_full_flat_co2_t=flat, cumulative_curve_co2_t=curve)


def _scored_alone(result: TapeResult) -> TapeResult:
    """Score a tape on one world, as if that world lasted the default window."""
    return across_window({WINDOW_START: result})


def _deltas(
    world: pymrio.IOSystem,
    shocked: pymrio.IOSystem,
    extension: str,
    stressor: str | tuple[str, ...],
    co2_stressor: str | tuple[str, ...] | None,
) -> tuple[float, float | None]:
    """Return the annual change in CO2-equivalent (the table's unit) and in CO2 (tonnes, if asked for)."""
    delta = annual_delta(world, shocked, extension, stressor)
    if co2_stressor is None:
        return delta, None
    co2 = annual_delta(world, shocked, extension, co2_stressor)
    return delta, emissions_to_tonnes(world, co2, extension, co2_stressor)


def _by_deployment(
    deltas: Mapping[float, tuple[float, float | None]],
) -> tuple[dict[str, float], dict[str, float] | None]:
    """Split {deployment: (CO2e, CO2)} into the two tables the export carries."""
    co2e = {str(fraction): delta for fraction, (delta, _) in deltas.items()}
    co2 = {str(fraction): delta for fraction, (_, delta) in deltas.items() if delta is not None}
    return co2e, co2 or None


def run_grid_tape(
    world: pymrio.IOSystem,
    record: dict[str, Any],
    region_names: dict[int, str] | None = None,
    extension: str = GHG_EXTENSION,
    stressor: str | tuple[str, ...] = GHG_STRESSOR,
    co2_stressor: str | tuple[str, ...] | None = None,
    samples: Sequence[float] = BUILD_DEPLOYMENT_SAMPLES,
) -> TapeResult:
    """Solve the Smart Grid coefficient shock at each deployment in ``samples``; the last must be 1.0."""
    if record.get("mechanism") != "grid_efficiency":
        raise ValueError(f"{record['key']!r} is not a grid-efficiency tape")
    region_names = load_region_names() if region_names is None else region_names
    region = region_names[record["region_id"]]
    deltas = {}
    contraction = 0.0
    for fraction in samples:
        shocked = apply_grid_efficiency(
            world,
            region,
            fraction,
            baseline_loss_fraction=record["baseline_loss_fraction"],
            target_loss_fraction=record["target_loss_fraction"],
            demand_response_fraction=record["demand_response_fraction"],
            generation_sectors=record.get("generation_sectors", None) or ELECTRICITY_GENERATION,
            delivery_sectors=record.get("delivery_sectors", None) or ELECTRICITY_DELIVERY,
        )
        deltas[fraction] = _deltas(world, shocked, extension, stressor, co2_stressor)
        contraction = gdp_impact(world, shocked)
    by_deployment, by_deployment_co2_t = _by_deployment(deltas)
    delta, delta_co2_t = deltas[1.0]
    return _scored_alone(
        TapeResult(
            key=record["key"],
            region=region,
            annual_delta=delta,
            annual_delta_co2_t=delta_co2_t,
            gdp_impact=contraction,
            deltas_by_deployment=by_deployment,
            deltas_by_deployment_co2_t=by_deployment_co2_t,
        )
    )


def run_lifetime_tape(
    world: pymrio.IOSystem,
    record: dict[str, Any],
    baskets: dict[str, dict[str, float]],
    mean_lives: dict[str, dict[str, float]],
    region_names: dict[int, str] | None = None,
    extension: str = GHG_EXTENSION,
    stressor: str | tuple[str, ...] = GHG_STRESSOR,
    co2_stressor: str | tuple[str, ...] | None = None,
) -> tuple[TapeResult, TapeResult]:
    """Solve a product-lifetime tape independently at its ceiling and stated cover."""
    if record.get("mechanism") != "product_lifetime_extension":
        raise ValueError(f"{record['key']!r} is not a product-lifetime tape")
    category = record["scenario_category"]
    category_lives = mean_lives.get(category)
    if category_lives is None:
        raise ValueError(f"{record['key']!r} has no mean product lives for {category!r}")
    if set(category_lives) != set(baskets[category]):
        raise ValueError(f"{record['key']!r} mean product lives do not cover its basket exactly")

    def solve(extra_years: float) -> TapeResult:
        weighted_baskets = {**baskets, category: lifetime_weights(category_lives, extra_years)}
        return run_reduce_tape(
            world,
            record,
            weighted_baskets,
            region_names=region_names,
            extension=extension,
            stressor=stressor,
            co2_stressor=co2_stressor,
        )

    ceiling = solve(float(record["regional_ceiling"]))
    cover = solve(float(record["cover_magnitude"]["extra_years_of_life"]))
    return ceiling, cover


def run_reduce_tape(
    world: pymrio.IOSystem,
    record: dict[str, Any],
    baskets: dict[str, dict[str, float]],
    region_names: dict[int, str] | None = None,
    extension: str = GHG_EXTENSION,
    stressor: str | tuple[str, ...] = GHG_STRESSOR,
    co2_stressor: str | tuple[str, ...] | None = None,
) -> TapeResult:
    """Solve one REDUCE tape against the baseline at its full ceiling.

    Args:
        world: The calculated baseline — a cached aggregated world in practice.
        record: One record from ``tape_records.load_tape_records``, wing ``reduce``.
        baskets: As ``tape_records.load_scenario_weights`` returns.
        region_names: {game_region_id: label}. Loaded from the concordance if omitted.
        extension: Name of the satellite account to score on. EXIOBASE: ``"impacts"``.
        stressor: Row label within the account. A tuple for multi-level indices, as in
            pymrio's test world.
        co2_stressor: The row holding CO2 alone, to score that beside it.

    Returns:
        The tape's numbers at full deployment.

    Raises:
        ValueError: If the record is not a REDUCE record.
    """
    if record["wing"] != "reduce":
        raise ValueError(f"{record['key']!r} is a {record['wing']} tape; run_reduce_tape takes reduce tapes")

    region_names = load_region_names() if region_names is None else region_names
    region = region_names[record["region_id"]]
    weights = weights_for(record, baskets)
    shocked = apply_reduce(
        world,
        region,
        list(weights),
        record["max_reducible_fraction"],
        categories=record.get("final_demand_categories", CONSUMPTION_CATEGORIES),
        direct_emissions_extension=record.get("direct_emissions_extension"),
        weights=weights,
        direct_emissions_driver=record.get("direct_emissions_driver"),
        direct_emissions_share=record.get("direct_emissions_share", 1.0),
        direct_emissions_shares=_direct_emissions_shares(record),
    )
    delta, delta_co2_t = _deltas(world, shocked, extension, stressor, co2_stressor)
    return _scored_alone(
        TapeResult(
            key=record["key"],
            region=region,
            products=len(weights),
            annual_delta=delta,
            annual_delta_co2_t=delta_co2_t,
            gdp_impact=gdp_impact(world, shocked),
        )
    )


RESPEND_WEIGHTINGS: tuple[str, ...] = ("income_elasticity", "flat")


def _respend_weights(
    record: dict[str, Any],
    region: str,
    respend_weights: Mapping[str, Mapping[str, float]] | None,
) -> Mapping[str, float] | None:
    """Return the region's re-spend weights, or None where the record or caller asks for flat."""
    weighting = record.get("respend_weighting", "income_elasticity")
    if weighting not in RESPEND_WEIGHTINGS:
        raise ValueError(f"{record['key']!r}: respend_weighting must be one of {RESPEND_WEIGHTINGS}; got {weighting!r}")
    if respend_weights is None or weighting == "flat":
        return None
    return respend_weights[region]


def run_swap_tape(
    world: pymrio.IOSystem,
    record: dict[str, Any],
    baskets: dict[str, dict[str, float]],
    region_names: dict[int, str] | None = None,
    extension: str = GHG_EXTENSION,
    stressor: str | tuple[str, ...] = GHG_STRESSOR,
    co2_stressor: str | tuple[str, ...] | None = None,
    respend_weights: Mapping[str, Mapping[str, float]] | None = None,
) -> TapeResult:
    """Solve one consumer-side SWAP tape at its full ceiling.

    ``respend_weights`` is {region: {product: income elasticity}}. When given, the money
    the swap leaves over is re-spent where extra income goes (Bjelle et al. 2021) and not
    in proportion to the existing basket. A record can keep the flat rule by setting
    ``respend_weighting = "flat"``.
    """
    if record["wing"] != "swap":
        raise ValueError(f"{record['key']!r} is a {record['wing']} tape; run_swap_tape takes swap tapes")
    region_names = load_region_names() if region_names is None else region_names
    region = region_names[record["region_id"]]
    weights = weights_for(record, baskets)
    replacement_weights = baskets[record["replacement_category"]]
    shocked = apply_swap(
        world,
        region,
        list(weights),
        list(replacement_weights),
        record["max_replaceable_fraction"],
        service_energy_ratio=record["service_energy_ratio"],
        categories=record.get("final_demand_categories", (HOUSEHOLDS,)),
        delivery_sector=record.get("delivery_sector"),
        energy_source_products=record.get("energy_source_products"),
        direct_emissions_extension=record.get("direct_emissions_extension"),
        weights=weights,
        direct_emissions_driver=record.get("direct_emissions_driver"),
        direct_emissions_share=record.get("direct_emissions_share", 1.0),
        direct_emissions_shares=_direct_emissions_shares(record),
        energy_extension=record.get("energy_extension", "satellite"),
        energy_stressor=record.get("energy_stressor", "Energy Carrier Supply: Total"),
        respend_weights=_respend_weights(record, region, respend_weights),
    )
    delta, delta_co2_t = _deltas(world, shocked, extension, stressor, co2_stressor)
    return _scored_alone(
        TapeResult(
            key=record["key"],
            region=region,
            products=len(weights),
            annual_delta=delta,
            annual_delta_co2_t=delta_co2_t,
            gdp_impact=gdp_impact(world, shocked),
        )
    )


def run_build_tape(
    world: pymrio.IOSystem,
    record: dict[str, Any],
    region_names: dict[int, str] | None = None,
    extension: str = GHG_EXTENSION,
    stressor: str | tuple[str, ...] = GHG_STRESSOR,
    co2_stressor: str | tuple[str, ...] | None = None,
    respend_weights: Mapping[str, Mapping[str, float]] | None = None,
    samples: Sequence[float] = BUILD_DEPLOYMENT_SAMPLES,
) -> TapeResult:
    """Solve one BUILD tape's construction phase, and its operation at each deployment in ``samples``.

    ``samples`` must hold 1.0. A record with ``reallocate = true`` pays for the build by
    withdrawing the same amount elsewhere: from other investment by default, or from
    households with ``reallocate_from = "households"``, in which case ``respend_weights``
    (see :func:`run_swap_tape`) decide which household spending gives way.
    """
    if record["wing"] != "build":
        raise ValueError(f"{record['key']!r} is a {record['wing']} tape; run_build_tape takes build tapes")
    region_names = load_region_names() if region_names is None else region_names
    region = region_names[record["region_id"]]
    build_years = record["build_years_reference"]
    from_households = record.get("reallocate_from", "investment") == "households"
    construction = apply_build_construction(
        world,
        region,
        record["budget_musd_2026_purchaser"] / build_years,
        capex_split=record.get("capex_split") or DEFAULT_CAPEX_SPLIT,
        reallocate=record.get("reallocate", False),
        reallocate_from=(HOUSEHOLDS,) if from_households else (GFCF,),
        reallocation_weights=_respend_weights(record, region, respend_weights) if from_households else None,
    )
    construction_delta, construction_co2_t = _deltas(world, construction, extension, stressor, co2_stressor)

    technology = record["technology_sector"]
    generation_twh = record["cover_magnitude"]["twh_per_year"]
    fossil_sectors = record.get("fossil_sectors") or FOSSIL_ELECTRICITY
    energy_extension = record.get("energy_extension", "satellite")
    energy_stressor = record.get("energy_stressor", "Energy Carrier Supply: Total")
    replaced_per_twh = record.get("fossil_replaced_per_twh", 1.0)
    deltas = {}
    for fraction in samples:
        operating = apply_build_operation(
            world,
            region,
            technology,
            generation_twh,
            fraction,
            replaced_per_twh=replaced_per_twh,
            fossil_sectors=fossil_sectors,
            energy_extension=energy_extension,
            energy_stressor=energy_stressor,
        )
        deltas[fraction] = _deltas(world, operating, extension, stressor, co2_stressor)
    by_deployment, by_deployment_co2_t = _by_deployment(deltas)
    delta, delta_co2_t = deltas[1.0]
    return _scored_alone(
        TapeResult(
            key=record["key"],
            region=region,
            build_years=build_years,
            annual_delta=delta,
            annual_delta_co2_t=delta_co2_t,
            annual_delta_construction=construction_delta,
            annual_delta_construction_co2_t=construction_co2_t,
            deltas_by_deployment=by_deployment,
            deltas_by_deployment_co2_t=by_deployment_co2_t,
            gdp_impact=gdp_impact(world, construction),
            fossil_share_displaced=fossil_share_displaced(
                world, region, generation_twh, replaced_per_twh, fossil_sectors, energy_extension, energy_stressor
            ),
        )
    )


def run_ready_reduce_tapes(
    world: pymrio.IOSystem,
    records: dict[str, dict[str, Any]],
    baskets: dict[str, dict[str, float]],
    extension: str = GHG_EXTENSION,
    stressor: str | tuple[str, ...] = GHG_STRESSOR,
) -> dict[str, TapeResult]:
    """Solve every usable REDUCE tape, keyed by tape id.

    This compatibility helper remains REDUCE-only. The full export dispatches ready and
    provisional records to the appropriate REDUCE, SWAP, BUILD or grid runner and retains
    held records without assigning them a score.

    Args:
        world: The calculated baseline.
        records: As ``tape_records.load_tape_records`` returns.
        baskets: As ``tape_records.load_scenario_weights`` returns.
        extension: Name of the satellite account to score on. EXIOBASE: ``"impacts"``.
        stressor: Row label within the account.

    Returns:
        One result per ready or provisional REDUCE tape.
    """
    region_names = load_region_names()
    return {
        key: run_reduce_tape(world, record, baskets, region_names, extension, stressor)
        for key, record in records.items()
        if record["wing"] == "reduce" and record["status"] in ("ready", "provisional")
    }
