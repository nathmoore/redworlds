"""Refineries, mines and gas networks in the baseline walk: they emit for the fuel that is burnt.

The walk's other steps make cars, homes and factories burn less fuel for what they do. Their purchases stay as
they were, so left alone the table would go on refining fuel for cars that have gone electric.
:func:`follow_fuel_burnt` scales what each fuel product emits by the share of its output still needed
(``engine/fuel_chain.py``).

A buyer's fuel is read from its CO2 per unit of output against 2011, all fuels together. So it does not
see a buyer that moves from coal to gas, and it counts naphtha and bitumen, which are
bought and not burnt, as if they fell with the rest.

It is part of the last step of the walk, ``crude_intensity``, once every other rate is set.
"""

from collections.abc import Mapping

import pymrio

from redworlds.engine.emission_rates import scale_emission_rates
from redworlds.engine.fuel_chain import burnt_per_unit, fuel_still_needed
from redworlds.engine.io_tables import CO2_STRESSOR, GHG_EXTENSION, recalculate_from_final_demand
from redworlds.jobs.prepare_sector_co2 import FUEL_SUPPLY


def fuel_needed_shares(
    world: pymrio.IOSystem, base: pymrio.IOSystem, product_groups: Mapping[str, str]
) -> dict[tuple[str, str], float]:
    """Return {(region, fuel product): share of its output that its burners still need}.

    The answer is the same before and after :func:`follow_fuel_burnt`, which moves only the fuel products'
    own rates, so it can be read from a finished walk.

    Args:
        world: A calculated world with every other emission rate set. Not mutated.
        base: The calculated base-year table.
        product_groups: {product: group}. The products of the fuel supply group are the fuels.
    """
    fuels = [product for product, group in product_groups.items() if group == FUEL_SUPPLY]
    now, then = getattr(world, GHG_EXTENSION), getattr(base, GHG_EXTENSION)
    final_then = then.S_Y.loc[CO2_STRESSOR]
    final_burners = final_then[final_then > 0.0]
    return fuel_still_needed(
        world,
        burnt_per_unit(now.S.loc[CO2_STRESSOR], then.S.loc[CO2_STRESSOR]),
        burnt_per_unit(now.S_Y.loc[CO2_STRESSOR].reindex(final_burners.index), final_burners),
        fuels,
    )


def follow_fuel_burnt(
    world: pymrio.IOSystem, base: pymrio.IOSystem, product_groups: Mapping[str, str]
) -> pymrio.IOSystem:
    """Return the world with every fuel product's CO2 scaled by the share of its output still needed; re-solved.

    The arguments are those of :func:`fuel_needed_shares`.
    """
    return recalculate_from_final_demand(scale_emission_rates(world, fuel_needed_shares(world, base, product_groups)))
