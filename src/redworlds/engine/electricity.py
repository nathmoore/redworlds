"""The electricity step of the baseline walk: change a region's generation mix.

EXIOBASE splits electricity into one product per generation technology ("Electricity by
coal", "... by wind" and so on). A region's grid mix is therefore the mix of those products
that everybody buys from it. Moving the mix means changing which of them each buyer
purchases — in the coefficient matrix ``A`` for industries and in ``Y`` for final consumers.

**The step conserves kilowatt-hours, not money.** Each buyer keeps the amount of electricity
it bought; only the sources change. This matters because the table's money per kWh differs
several-fold between technologies in the same region (2011, Europe and Central Asia: about
122 million EUR per TWh for coal, 73 for nuclear, 16 for solar PV). Moving a euro of
purchases from coal to solar would silently multiply the kWh delivered. So purchases are
converted to physical units at each technology's own 2011 price, reallocated, and converted
back. A column's total spend changes as a result; the electricity it receives does not.

Using each technology's *own* price keeps that technology as the 2011 table describes it:
the same inputs and the same emissions per kWh. That is a limit as much as a feature — the
table's picture of a small technology can be badly wrong, and where it is, the technology
cannot be scaled up from it. ``reliable_technologies`` decides which ones can be trusted
and ``substitute_unreliable`` says what happens to the rest.

Wind and solar are the case that matters. The 2011 table prices solar PV anywhere from
under 1 to 194 million EUR per TWh and gives it up to 214 g of direct CO2 per kWh, so its
columns describe neither the money nor the physics. ``install_recipe`` replaces such a
column with one built from outside the table (``engine/technology.py``): stated purchases
per kWh, a stated price, and no direct emissions. A technology with a recipe is reliable
by construction and needs no stand-in.

Nothing here re-solves the system. Apply the step to as many regions as needed, then call
``engine.io_tables.recalculate_from_technical_coefficients`` once.

**After the record** (2026 on) the step has no observed mix to walk to, so a forward one is
made from rules: ``logistic_share`` for solar and wind's share, ``fading_growth`` for hydro,
bioenergy and geothermal, and
``forward_generation_mix`` for the whole mix of a region in a year, with fossil generation
as what remains of the region's need.
The parameters are rows of ``data/baseline/electricity_forward.csv``, read by
``jobs/electricity_forward.py``.

References:
  - docs/design/baseline_walk.md — the walk this is step 5 of
  - docs/plans/03-baseline-walk.md — build order; results in 03-history.md
  - docs/design/assumptions.md — "The baseline walk: electricity"
  - actions/build.py — the BUILD operating phase, the single-technology ancestor of this
"""

import math
from collections.abc import Collection, Mapping

import numpy as np
import pandas as pd
import pymrio

from redworlds.engine.plant_stock import fossil_by_fuel
from redworlds.engine.technology import TechnologyRecipe

# EXIOBASE-specific: the extension and row holding physical energy supplied, in TJ.
ENERGY_EXTENSION: str = "satellite"
ENERGY_SUPPLY_STRESSOR: str = "Energy Carrier Supply: Total"
TJ_PER_TWH: float = 3_600.0

# A technology is trusted only if the 2011 table holds enough of it to describe it, and
# prices it within a plausible band of the region's average. All three are judgements, not
# measurements: they are set to exclude the cases where a technology's money and its
# physical output plainly do not describe the same thing (solar PV at one-eighth of the
# regional price per kWh; biomass at a hundred times it on a rounding-error of output).
MIN_SUPPLY_TWH: float = 1.0
MIN_SUPPLY_SHARE: float = 0.001
PRICE_BAND: float = 4.0

SHARE_TOLERANCE: float = 1e-9


def electricity_supply_twh(
    mrio: pymrio.IOSystem,
    region: str,
    products: list[str],
    energy_extension: str = ENERGY_EXTENSION,
    energy_stressor: str | tuple[str, ...] = ENERGY_SUPPLY_STRESSOR,
) -> dict[str, float]:
    """Return the physical electricity each product supplies in ``region``, in TWh."""
    account = getattr(mrio, energy_extension)
    supplied_tj = account.F.loc[energy_stressor]
    return {product: float(supplied_tj[(region, product)]) / TJ_PER_TWH for product in products}


def implied_prices(mrio: pymrio.IOSystem, region: str, supply_twh: Mapping[str, float]) -> dict[str, float]:
    """Return each technology's money output per TWh: the table's own basic price.

    Technologies with no physical supply have no price and are left out of the result.
    """
    if mrio.x is None:
        raise ValueError("implied_prices needs a calculated system")
    prices: dict[str, float] = {}
    for product, twh in supply_twh.items():
        if twh > 0.0:
            prices[product] = float(mrio.x.loc[(region, product), "indout"]) / twh
    return prices


def reliable_technologies(
    supply_twh: Mapping[str, float],
    prices: Mapping[str, float],
    min_supply_twh: float = MIN_SUPPLY_TWH,
    min_supply_share: float = MIN_SUPPLY_SHARE,
    price_band: float = PRICE_BAND,
) -> set[str]:
    """Return the technologies the table describes well enough to scale up.

    A technology qualifies when it supplies at least ``min_supply_twh`` and
    ``min_supply_share`` of the region's electricity, and its price lies within a factor of
    ``price_band`` of the region's generation-weighted mean price.
    """
    total_twh = sum(supply_twh.values())
    priced = {product: twh for product, twh in supply_twh.items() if product in prices and twh > 0.0}
    if total_twh <= 0.0 or not priced:
        return set()
    mean_price = sum(prices[product] * twh for product, twh in priced.items()) / sum(priced.values())

    reliable: set[str] = set()
    for product, twh in priced.items():
        large_enough = twh >= min_supply_twh and twh / total_twh >= min_supply_share
        plausibly_priced = mean_price / price_band <= prices[product] <= mean_price * price_band
        if large_enough and plausibly_priced:
            reliable.add(product)
    return reliable


def mix_from_change_ratios(
    base_supply: Mapping[str, float],
    observed_base: Mapping[str, float],
    observed_target: Mapping[str, float],
    absolute: set[str] | frozenset[str] = frozenset(),
    min_twh: float = MIN_SUPPLY_TWH,
) -> dict[str, float]:
    """Return target shares in which each source has moved by its observed change.

    The table's base-year mix is not the observed base-year mix. In several countries most
    fossil generation is booked under another product (combined heat-and-power plants under
    *Steam and hot water*), so the table's electricity products show too little coal and
    gas. Imposing the observed mix on them would add that generation a second time. So
    each source the table holds keeps its own base-year amount and moves by the ratio of
    observed generation in the target year to the base year: the change-ratio method of
    De Koning et al. 2016.

    A source has no usable ratio when it is new (little or none in the base year, in the
    table or in the record) or is listed in ``absolute``. It then enters at its observed
    amount, scaled by the share of the region's base-year generation that the table's
    products show, so a new source is not weighed against a system the table shows only
    part of.

    Args:
        base_supply: {product: TWh in the table's base year}.
        observed_base: {product: TWh observed in the base year}.
        observed_target: {product: TWh observed in the target year}.
        absolute: Products to enter at their observed amount whatever their base.
        min_twh: Below this, in the table or the record, a base is too small for a ratio.

    Returns:
        {product: share of generation}, over the products of ``observed_target``, summing
        to one.

    Raises:
        ValueError: If the base year or the target has no generation.
    """
    products = list(observed_target)
    table_total = sum(base_supply.get(product, 0.0) for product in products)
    observed_total = sum(observed_base.get(product, 0.0) for product in products)
    if table_total <= 0.0 or observed_total <= 0.0:
        raise ValueError("a change-ratio mix needs base-year generation in the table and in the record")
    coverage = table_total / observed_total

    twh: dict[str, float] = {}
    for product in products:
        in_table = base_supply.get(product, 0.0)
        in_record = observed_base.get(product, 0.0)
        if product not in absolute and in_table >= min_twh and in_record >= min_twh:
            twh[product] = in_table * observed_target[product] / in_record
        else:
            twh[product] = coverage * observed_target[product]
    total = sum(twh.values())
    if total <= 0.0:
        raise ValueError("a change-ratio mix needs generation in the target year")
    return {product: amount / total for product, amount in twh.items()}


def substitute_unreliable(
    target_shares: Mapping[str, float],
    reliable: set[str],
    technology_class: Mapping[str, str],
) -> tuple[dict[str, float], float]:
    """Move the share of unreliable technologies to reliable ones of the same class.

    A region whose 2011 table cannot represent solar PV still has to end up with the right
    amount of *clean* electricity, or the fossil share — which is what drives emissions —
    would be wrong. So an unreliable technology's share is handed to the region's reliable
    technologies of the same class (clean or fossil), in proportion to their own targets.
    Direct emissions come out right; the supply chain behind the substituted share is that
    of the stand-in technologies, which is the approximation.

    Args:
        target_shares: {product: share of the region's generation}. Sums to one.
        reliable: Products the table can represent, from :func:`reliable_technologies`.
        technology_class: {product: class label}, for example "clean" or "fossil".

    Returns:
        ``(shares, substituted)``: shares over the reliable products only, summing to one,
        and the fraction of generation that had to be represented by a stand-in.

    Raises:
        ValueError: If a class has an unreliable share to place and no reliable member.
    """
    shares = {product: share for product, share in target_shares.items() if product in reliable}
    substituted = 0.0
    for label in sorted(set(technology_class.values())):
        members = [product for product in target_shares if technology_class[product] == label]
        homeless = sum(target_shares[product] for product in members if product not in reliable)
        if homeless <= 0.0:
            continue
        hosts = [product for product in members if product in reliable]
        if not hosts:
            raise ValueError(f"no reliable {label!r} technology to stand in for a {homeless:.1%} share")
        host_total = sum(target_shares[product] for product in hosts)
        for product in hosts:
            weight = target_shares[product] / host_total if host_total > 0.0 else 1.0 / len(hosts)
            shares[product] += homeless * weight
        substituted += homeless
    return shares, substituted


def shift_electricity_mix(
    mrio: pymrio.IOSystem,
    region: str,
    target_shares: Mapping[str, float],
    prices: Mapping[str, float],
    prices_after: Mapping[str, float] | None = None,
) -> pymrio.IOSystem:
    """Return a copy of ``mrio`` in which ``region`` generates electricity in new shares.

    Every buyer, anywhere, of the listed electricity products from ``region`` keeps the
    kilowatt-hours it bought and takes them in the target shares instead. Products not
    listed are left as they are. After the system is re-solved, the listed products'
    physical output is in exactly the target shares.

    The system is **not** recalculated: ``A`` and ``Y`` are changed and the caller re-solves
    once, after shifting every region it means to.

    Args:
        mrio: A calculated system. Not mutated.
        region: The generating region.
        target_shares: {product: share of the listed products' combined kWh}. Sums to one.
        prices: {product: money per kWh, in any consistent unit}, covering every listed
            product. Normally :func:`implied_prices` on the base-year table. These are the
            prices existing purchases are read at.
        prices_after: Prices the reallocated purchases are written at, where they differ
            for some products because :func:`install_recipe` has given them a new one.
            Products absent from it keep their price in ``prices``.

    Returns:
        An uncalculated copy with new ``A`` and ``Y``.

    Raises:
        ValueError: If shares are negative or do not sum to one, or a price is missing or
            not positive.
    """
    if mrio.A is None or mrio.Y is None:
        raise ValueError("shift_electricity_mix needs a system with A and Y")
    products = list(target_shares)
    share = np.array([target_shares[product] for product in products], dtype=float)
    if (share < 0.0).any() or abs(share.sum() - 1.0) > SHARE_TOLERANCE:
        raise ValueError(f"target shares must be non-negative and sum to one; got a total of {share.sum()}")
    missing = [product for product in products if prices.get(product, 0.0) <= 0.0]
    if missing:
        raise ValueError(f"no positive price for {missing}")
    price = np.array([prices[product] for product in products], dtype=float)
    written = {**prices, **(prices_after or {})}
    price_after = np.array([written[product] for product in products], dtype=float)
    if (price_after <= 0.0).any():
        raise ValueError("prices_after must be positive")

    rows = [(region, product) for product in products]
    result = mrio.copy()
    assert result.A is not None and result.Y is not None
    for frame in (result.A, result.Y):
        purchases = frame.loc[rows, :]
        kwh_per_column = purchases.div(price, axis="index").sum(axis="index")
        reallocated = np.outer(share * price_after, kwh_per_column.to_numpy())
        frame.loc[rows, :] = pd.DataFrame(reallocated, index=purchases.index, columns=purchases.columns)
    return result


def sourcing_shares(mrio: pymrio.IOSystem, region: str, products: list[str]) -> dict[str, pd.Series]:
    """Return, for each product, the shares in which ``region`` buys it from each region.

    A recipe says what a technology buys (so much electrical machinery per kWh) but not
    from where. This answers with the region's own habit: every purchase of the product by
    any industry or final consumer in ``region``, split by the region that supplied it.

    Args:
        mrio: A calculated system with ``Z`` and ``Y``.
        region: The buying region.
        products: Products to report.

    Returns:
        {product: shares indexed by supplying region, summing to one}.

    Raises:
        ValueError: If the region buys none of a product, so it has no habit to follow.
    """
    if mrio.Z is None or mrio.Y is None:
        raise ValueError("sourcing_shares needs a system with Z and Y")
    shares: dict[str, pd.Series] = {}
    for product in products:
        rows = (slice(None), product)
        bought = mrio.Z.loc[rows, region].sum(axis="columns") + mrio.Y.loc[rows, region].sum(axis="columns")
        by_supplier = bought.groupby(level=0).sum().clip(lower=0.0)
        total = float(by_supplier.sum())
        if total <= 0.0:
            raise ValueError(f"{region!r} buys no {product!r}, so there is no sourcing pattern to follow")
        shares[product] = by_supplier / total
    return shares


def install_recipe(
    mrio: pymrio.IOSystem,
    region: str,
    product: str,
    recipe: TechnologyRecipe,
    sourcing: Mapping[str, pd.Series],
    energy_extension: str = ENERGY_EXTENSION,
    energy_stressor: str | tuple[str, ...] = ENERGY_SUPPLY_STRESSOR,
) -> pymrio.IOSystem:
    """Return a copy of ``mrio`` in which one region's electricity product follows a recipe.

    The product's column of ``A`` is replaced outright: it buys what the recipe says, from
    the regions ``sourcing`` names, and nothing else. Every account of what the product
    emits or uses directly is set to zero, which is right for wind and solar generation.
    The one exception is the physical energy it supplies, which is set so that a euro of
    output is exactly ``1 / recipe.price`` of electricity. So the column's footprint in
    labour, land, water and materials is no longer described, and should not be read.

    Only coefficients change. The caller re-solves, after any mix shift that uses the new
    price.

    Args:
        mrio: A calculated system. Not mutated.
        region: The generating region.
        product: The electricity product to replace.
        recipe: Purchases and price in million EUR per TWh.
        sourcing: {input product: shares by supplying region}, from :func:`sourcing_shares`.
        energy_extension: Extension holding physical energy supplied.
        energy_stressor: Its row, in TJ.

    Returns:
        An uncalculated copy with new ``A`` and ``S``.

    Raises:
        ValueError: If the price does not cover the purchases, or sourcing is missing.
    """
    if mrio.A is None:
        raise ValueError("install_recipe needs a system with A")
    bought = sum(recipe.inputs.values())
    if recipe.price <= 0.0 or bought > recipe.price * (1.0 + SHARE_TOLERANCE):
        raise ValueError(f"recipe price {recipe.price:g} does not cover its purchases of {bought:g}")
    missing = sorted(set(recipe.inputs) - set(sourcing))
    if missing:
        raise ValueError(f"no sourcing shares for {missing}")

    result = mrio.copy()
    assert result.A is not None
    column = (region, product)
    result.A[column] = 0.0
    for input_product, per_twh in recipe.inputs.items():
        for supplier, share in sourcing[input_product].items():
            result.A.loc[(supplier, input_product), column] = per_twh / recipe.price * float(share)

    for extension in result.get_extensions(data=True):
        if extension.S is not None:
            extension.S[column] = 0.0
    getattr(result, energy_extension).S.loc[energy_stressor, column] = TJ_PER_TWH / recipe.price
    return result


def electricity_use_factor(model_twh: float, base_twh: float, observed_base: float, observed_target: float) -> float:
    """Return the factor that brings a region's modelled generation to its observed change.

    The economy-size step makes every buyer larger without changing how much electricity
    it uses per unit of output, so modelled generation grows with GDP. Observed generation
    grew more slowly in most regions: output became less electricity-hungry. The target is
    the table's own base-year generation moved by the observed change (not the observed
    level, which the table's electricity products only partly show), and the factor is
    that target over what the model generates before this step.

    Args:
        model_twh: Generation the walk gives for the target year before this step.
        base_twh: Generation in the table's base year.
        observed_base: Observed generation in the base year.
        observed_target: Observed generation in the target year.
    """
    if min(model_twh, base_twh, observed_base) <= 0.0 or observed_target < 0.0:
        raise ValueError("electricity_use_factor needs positive generation in the model, the table and the record")
    return base_twh * observed_target / observed_base / model_twh


def logistic_speed(start_share: float, end_share: float, ceiling: float, years: float) -> float:
    """Return the yearly rate at which :func:`logistic_share` goes from one share to another in ``years``."""
    if not 0.0 < start_share < ceiling or not 0.0 < end_share < ceiling or years <= 0.0:
        raise ValueError(f"both shares must lie between 0 and the ceiling, {ceiling}, and years be positive")
    start_gap, end_gap = ceiling / start_share - 1.0, ceiling / end_share - 1.0
    return float(np.log(start_gap / end_gap)) / years


def fitted_logistic_speed(shares: Mapping[int, float], ceiling: float) -> float:
    """Return the yearly rate of the S-curve toward ``ceiling`` that best fits {year: share}.

    Least squares on ``log(share / (ceiling - share))``, which is a straight line in time on such a curve. Every
    year counts, where :func:`logistic_speed` reads only the two ends.
    """
    if len(shares) < 2 or not all(0.0 < share < ceiling for share in shares.values()):
        raise ValueError(f"a speed needs two or more shares, each between 0 and the ceiling, {ceiling}")
    years = np.array(sorted(shares), dtype=float)
    share = np.array([shares[int(year)] for year in years])
    return float(np.polyfit(years - years[0], np.log(share / (ceiling - share)), 1)[0])


def logistic_share(start_share: float, ceiling: float, rate: float, years: float) -> float:
    """Return a share ``years`` after a start, on an S-curve (logistic) toward a ceiling.

    ``share(t) = ceiling / (1 + exp(-(x0 + rate * t)))``, with ``x0`` set so that the curve
    passes through ``start_share`` at ``t = 0``. This is the form R27 proposes for the
    solar-and-wind share of generation, after Way et al. 2022 (Document S1, eq. 1-2), whose
    deployment paths grow by a percentage each year until a cap on the share bends them.

    A start of zero stays at zero: a logistic cannot leave it. A start at or above the
    ceiling is held where it is, not pulled down to the ceiling.

    Args:
        start_share: The share at the start, between zero and one.
        ceiling: The share approached in the long run, between zero and one.
        rate: Logistic rate per year. Larger is faster.
        years: Years since the start. Must not be negative.
    """
    if years < 0.0:
        raise ValueError("a forward share needs years since the start, not before it")
    if not 0.0 <= start_share <= 1.0 or not 0.0 < ceiling <= 1.0:
        raise ValueError("shares and the ceiling must lie between zero and one")
    if start_share <= 0.0 or start_share >= ceiling:
        return start_share
    x0 = math.log(start_share / (ceiling - start_share))
    return ceiling / (1.0 + math.exp(-(x0 + rate * years)))


def fading_growth(yearly: float, halves_every: float, years: float) -> float:
    """Return what has been added ``years`` after a start, when each year adds a little less than the last.

    The yearly addition begins at ``yearly`` and halves every ``halves_every`` years, so the total levels
    off at ``yearly * halves_every / ln 2``. It is for a source whose best sites are used first, such as hydro.
    """
    if years < 0.0 or halves_every <= 0.0:
        raise ValueError("fading growth needs years since the start and a positive half-life")
    fade = math.log(2.0) / halves_every
    return yearly * -math.expm1(-fade * years) / fade


def forward_generation_mix(
    start_twh: Mapping[str, float],
    total_twh: float,
    solar_wind_twh: float,
    set_twh: Mapping[str, float],
    solar_wind: Collection[str],
    fossil_standing: Mapping[str, float],
    new_plant_shares: Mapping[str, float],
) -> dict[str, float]:
    """Return a region's generation by source in a forward year, in TWh summing to ``total_twh``.

    Clean generation is given; fossil generation is what remains of the need. So a change in
    the need moves fossil generation, one for one, until there is none left. If the clean
    sources together exceed the need, solar and wind give way; if the sources set in TWh alone
    exceed it, they are scaled down to it. No source is ever negative.

    Solar and wind are split between themselves in their proportions in ``start_twh``. Fossil
    generation comes from plants still standing, then from new ones
    (``engine.plant_stock.fossil_by_fuel``).

    Args:
        start_twh: {product: TWh in the start year}, covering every product to return.
        total_twh: The electricity the region needs in the forward year.
        solar_wind_twh: What its solar and wind would make, before any giving way.
        set_twh: {product: TWh} for the sources set in TWh (nuclear, hydro, other clean).
        solar_wind: The solar and wind products.
        fossil_standing: {fossil product: TWh its standing plants would make}.
        new_plant_shares: {fossil product: its share of what new plants make}.

    Raises:
        ValueError: If a product of ``start_twh`` belongs to none of the three groups, or
            the total is negative.
    """
    if total_twh < 0.0:
        raise ValueError("total generation cannot be negative")
    unplaced = set(start_twh) - set(set_twh) - set(solar_wind) - set(fossil_standing)
    if unplaced:
        raise ValueError(f"no forward rule for {sorted(unplaced)}")

    set_total = sum(set_twh.values())
    set_scale = min(1.0, total_twh / set_total) if set_total > 0.0 else 1.0
    result = {product: twh * set_scale for product, twh in set_twh.items()}
    room = max(total_twh - set_total * set_scale, 0.0)
    made = min(max(solar_wind_twh, 0.0), room)
    result |= _split_in_proportion(made, {product: start_twh.get(product, 0.0) for product in solar_wind})
    return result | fossil_by_fuel(room - made, fossil_standing, new_plant_shares)


def _split_in_proportion(amount: float, weights: Mapping[str, float]) -> dict[str, float]:
    """Split ``amount`` over the keys of ``weights`` in their proportions; equally if they sum to zero."""
    total = sum(weights.values())
    if total <= 0.0:
        return {key: amount / len(weights) for key in weights}
    return {key: amount * weight / total for key, weight in weights.items()}


def scale_electricity_use(
    mrio: pymrio.IOSystem,
    region: str,
    products: list[str],
    factor: float,
) -> pymrio.IOSystem:
    """Return a copy in which every buyer takes ``factor`` times the electricity from ``region``.

    Each purchase of the listed products from ``region``, by any industry (``A``) or final
    consumer (``Y``) anywhere, is multiplied by ``factor``. The mix is untouched. A factor
    below one says the same output is made, and the same household is run, with less
    electricity. The money a buyer no longer spends is not re-spent: the saving is treated
    as efficiency, not as a change in what is bought.

    Args:
        mrio: A system with ``A`` and ``Y``. Not mutated.
        region: The generating region.
        products: Its electricity products.
        factor: Multiplier on electricity bought. Must not be negative.

    Returns:
        An uncalculated copy with new ``A`` and ``Y``.
    """
    if mrio.A is None or mrio.Y is None:
        raise ValueError("scale_electricity_use needs a system with A and Y")
    if factor < 0.0:
        raise ValueError("factor must be non-negative")
    rows = [(region, product) for product in products]
    result = mrio.copy()
    assert result.A is not None and result.Y is not None
    result.A.loc[rows, :] = result.A.loc[rows, :] * factor
    result.Y.loc[rows, :] = result.Y.loc[rows, :] * factor
    return result
