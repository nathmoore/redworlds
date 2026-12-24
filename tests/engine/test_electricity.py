"""Tests for the electricity step of the baseline walk (src/redworlds/engine/electricity.py).

pymrio's test world has one electricity sector, so these tests treat two of its sectors,
``electricity`` and ``mining``, as two generation technologies of ``reg1`` with made-up
prices. The function only needs a list of products and a price for each, which is what
lets it be tested without EXIOBASE.
"""

import numpy as np
import pymrio
import pytest

from redworlds.engine.electricity import (
    electricity_use_factor,
    fading_growth,
    fitted_logistic_speed,
    forward_generation_mix,
    implied_prices,
    install_recipe,
    logistic_share,
    logistic_speed,
    mix_from_change_ratios,
    reliable_technologies,
    scale_electricity_use,
    shift_electricity_mix,
    sourcing_shares,
    substitute_unreliable,
)
from redworlds.engine.io_tables import recalculate_from_technical_coefficients
from redworlds.engine.technology import TechnologyRecipe

REGION = "reg1"
PRICES = {"electricity": 2.0, "mining": 0.5}


def _physical_output(mrio: pymrio.IOSystem) -> dict[str, float]:
    """Each stand-in technology's output in physical units: money output over its price."""
    assert mrio.x is not None
    return {product: float(mrio.x.loc[(REGION, product), "indout"]) / price for product, price in PRICES.items()}


def _kwh_bought(mrio: pymrio.IOSystem) -> np.ndarray:
    """Physical units of the two technologies bought by each column of A."""
    assert mrio.A is not None
    rows = [(REGION, product) for product in PRICES]
    return mrio.A.loc[rows, :].div(list(PRICES.values()), axis="index").sum(axis="index").to_numpy()


def test_shift_gives_the_target_physical_shares(test_mrio: pymrio.IOSystem) -> None:
    """After re-solving, physical output of the technologies is in exactly the target shares."""
    shifted = shift_electricity_mix(test_mrio, REGION, {"electricity": 0.3, "mining": 0.7}, PRICES)
    solved = recalculate_from_technical_coefficients(shifted)

    output = _physical_output(solved)
    total = sum(output.values())
    assert output["electricity"] / total == pytest.approx(0.3)
    assert output["mining"] / total == pytest.approx(0.7)


def test_shift_conserves_each_buyers_kilowatt_hours(test_mrio: pymrio.IOSystem) -> None:
    """Every column buys the same physical amount as before; only its sources change."""
    shifted = shift_electricity_mix(test_mrio, REGION, {"electricity": 0.3, "mining": 0.7}, PRICES)

    np.testing.assert_allclose(_kwh_bought(shifted), _kwh_bought(test_mrio))


def test_shift_to_the_current_mix_changes_nothing(test_mrio: pymrio.IOSystem) -> None:
    """Asking for the shares a region already has leaves its physical output where it was."""
    before = _physical_output(test_mrio)
    total = sum(before.values())
    current = {product: amount / total for product, amount in before.items()}

    solved = recalculate_from_technical_coefficients(shift_electricity_mix(test_mrio, REGION, current, PRICES))

    after = _physical_output(solved)
    assert sum(after.values()) == pytest.approx(total)
    assert after["electricity"] == pytest.approx(before["electricity"])


def test_shift_leaves_other_rows_and_the_original_alone(test_mrio: pymrio.IOSystem) -> None:
    """Only the listed products' rows in the named region move, and the input is not mutated."""
    assert test_mrio.A is not None
    original = test_mrio.A.copy()

    shifted = shift_electricity_mix(test_mrio, REGION, {"electricity": 0.3, "mining": 0.7}, PRICES)

    assert shifted.A is not None
    np.testing.assert_allclose(test_mrio.A.to_numpy(), original.to_numpy())
    untouched = [row for row in original.index if row not in [(REGION, product) for product in PRICES]]
    np.testing.assert_allclose(shifted.A.loc[untouched, :].to_numpy(), original.loc[untouched, :].to_numpy())


def test_shift_rejects_bad_shares_and_missing_prices(test_mrio: pymrio.IOSystem) -> None:
    """Shares must be a proper split and every listed product needs a positive price."""
    with pytest.raises(ValueError, match="sum to one"):
        shift_electricity_mix(test_mrio, REGION, {"electricity": 0.3, "mining": 0.3}, PRICES)
    with pytest.raises(ValueError, match="sum to one"):
        shift_electricity_mix(test_mrio, REGION, {"electricity": 1.2, "mining": -0.2}, PRICES)
    with pytest.raises(ValueError, match="no positive price"):
        shift_electricity_mix(test_mrio, REGION, {"electricity": 0.3, "mining": 0.7}, {"electricity": 2.0})


def test_implied_prices_are_output_over_supply(test_mrio: pymrio.IOSystem) -> None:
    """A technology's price is its money output per physical unit; no supply means no price."""
    assert test_mrio.x is not None
    output = float(test_mrio.x.loc[(REGION, "electricity"), "indout"])

    prices = implied_prices(test_mrio, REGION, {"electricity": 50.0, "mining": 0.0})

    assert prices == {"electricity": pytest.approx(output / 50.0)}


def test_reliable_technologies_need_size_and_a_plausible_price() -> None:
    """Too little supply, or a price far from the regional mean, rules a technology out."""
    supply = {"coal": 600.0, "gas": 400.0, "solar": 50.0, "tide": 0.2}
    prices = {"coal": 100.0, "gas": 120.0, "solar": 10.0, "tide": 110.0}

    assert reliable_technologies(supply, prices) == {"coal", "gas"}


def test_substitute_unreliable_keeps_the_class_totals() -> None:
    """An unreliable technology's share goes to reliable ones of its class, pro rata."""
    targets = {"coal": 0.4, "gas": 0.2, "hydro": 0.1, "nuclear": 0.2, "solar": 0.1}
    classes = {"coal": "fossil", "gas": "fossil", "hydro": "clean", "nuclear": "clean", "solar": "clean"}

    shares, substituted = substitute_unreliable(targets, {"coal", "gas", "hydro", "nuclear"}, classes)

    assert substituted == pytest.approx(0.1)
    assert sum(shares.values()) == pytest.approx(1.0)
    assert shares["coal"] == pytest.approx(0.4)
    assert shares["hydro"] == pytest.approx(0.1 + 0.1 / 3)
    assert shares["nuclear"] == pytest.approx(0.2 + 0.2 / 3)


def test_substitute_unreliable_needs_a_host_in_the_class() -> None:
    """With no reliable technology of the class, there is nowhere honest to put the share."""
    targets = {"coal": 0.9, "solar": 0.1}
    classes = {"coal": "fossil", "solar": "clean"}

    with pytest.raises(ValueError, match="no reliable 'clean' technology"):
        substitute_unreliable(targets, {"coal"}, classes)


# --- Recipes from outside the table -------------------------------------------------------

# pymrio's test world has no energy account, so its Value Added row stands in for "physical
# energy supplied": the test only needs a row the function can write a quantity into.
ENERGY = {"energy_extension": "factor_inputs", "energy_stressor": "Value Added"}
RECIPE = TechnologyRecipe(inputs={"manufactoring": 30.0, "construction": 10.0}, price=80.0)


def test_sourcing_shares_follow_the_regions_own_purchases(test_mrio: pymrio.IOSystem) -> None:
    """Shares are the region's purchases of a product by supplier, and sum to one."""
    assert test_mrio.Z is not None and test_mrio.Y is not None
    shares = sourcing_shares(test_mrio, REGION, ["manufactoring"])["manufactoring"]

    rows = (slice(None), "manufactoring")
    bought = test_mrio.Z.loc[rows, REGION].sum(axis="columns") + test_mrio.Y.loc[rows, REGION].sum(axis="columns")
    assert shares.sum() == pytest.approx(1.0)
    assert shares["reg2"] == pytest.approx(float(bought.loc["reg2"].sum()) / float(bought.sum()))


def test_install_recipe_replaces_the_column_and_its_emissions(test_mrio: pymrio.IOSystem) -> None:
    """The column buys what the recipe says per euro, emits nothing, and supplies 1/price."""
    sourcing = sourcing_shares(test_mrio, REGION, list(RECIPE.inputs))

    result = install_recipe(test_mrio, REGION, "electricity", RECIPE, sourcing, **ENERGY)

    assert result.A is not None
    column = result.A[(REGION, "electricity")]
    by_product = column.groupby(level=1).sum()
    assert by_product["manufactoring"] == pytest.approx(30.0 / 80.0)
    assert by_product["construction"] == pytest.approx(10.0 / 80.0)
    assert column.sum() == pytest.approx(40.0 / 80.0)
    extensions = {extension.name: extension for extension in result.get_extensions(data=True)}
    assert (extensions["Emissions"].S[(REGION, "electricity")] == 0.0).all()
    supplied = extensions["Factor Inputs"].S.loc["Value Added", (REGION, "electricity")]
    assert supplied == pytest.approx(3_600.0 / 80.0)


def test_install_recipe_leaves_other_columns_and_the_original_alone(test_mrio: pymrio.IOSystem) -> None:
    """Only the one column changes, and the input system is not mutated."""
    assert test_mrio.A is not None
    original = test_mrio.A.copy()
    sourcing = sourcing_shares(test_mrio, REGION, list(RECIPE.inputs))

    result = install_recipe(test_mrio, REGION, "electricity", RECIPE, sourcing, **ENERGY)

    assert result.A is not None
    np.testing.assert_allclose(test_mrio.A.to_numpy(), original.to_numpy())
    others = [column for column in original.columns if column != (REGION, "electricity")]
    np.testing.assert_allclose(result.A[others].to_numpy(), original[others].to_numpy())


def test_install_recipe_rejects_a_price_below_its_purchases(test_mrio: pymrio.IOSystem) -> None:
    """A technology cannot buy more than it earns, and every input needs sourcing."""
    sourcing = sourcing_shares(test_mrio, REGION, list(RECIPE.inputs))

    with pytest.raises(ValueError, match="does not cover"):
        install_recipe(test_mrio, REGION, "electricity", TechnologyRecipe(RECIPE.inputs, 30.0), sourcing, **ENERGY)
    with pytest.raises(ValueError, match="no sourcing shares"):
        install_recipe(test_mrio, REGION, "electricity", RECIPE, {}, **ENERGY)


def test_shift_writes_purchases_at_the_new_price(test_mrio: pymrio.IOSystem) -> None:
    """With a new price for one technology, buyers keep their kWh and pay the new price."""
    after = {"mining": 4.0}
    shifted = shift_electricity_mix(test_mrio, REGION, {"electricity": 0.3, "mining": 0.7}, PRICES, after)

    assert shifted.A is not None
    kwh_before = _kwh_bought(test_mrio)
    mining_kwh = shifted.A.loc[(REGION, "mining"), :].to_numpy() / 4.0
    electricity_kwh = shifted.A.loc[(REGION, "electricity"), :].to_numpy() / PRICES["electricity"]
    np.testing.assert_allclose(mining_kwh, 0.7 * kwh_before)
    np.testing.assert_allclose(electricity_kwh, 0.3 * kwh_before)


# --- Change ratios, and electricity use ---------------------------------------------------


def test_change_ratio_mix_moves_each_source_from_the_tables_own_base() -> None:
    """A source the table shows half of still halves when the record halves."""
    table = {"coal": 50.0, "hydro": 100.0}
    record_base = {"coal": 100.0, "hydro": 100.0}
    record_target = {"coal": 50.0, "hydro": 100.0}

    shares = mix_from_change_ratios(table, record_base, record_target)

    # Coal goes from 50 to 25 in the table's terms; hydro stays at 100.
    assert shares["coal"] == pytest.approx(25.0 / 125.0)
    assert shares["hydro"] == pytest.approx(100.0 / 125.0)


def test_change_ratio_mix_with_no_change_returns_the_tables_mix() -> None:
    """Walking to the base year leaves the table as it is, whatever the record's mix."""
    table = {"coal": 50.0, "hydro": 100.0}
    record = {"coal": 100.0, "hydro": 100.0}

    shares = mix_from_change_ratios(table, record, record)

    assert shares == {"coal": pytest.approx(1 / 3), "hydro": pytest.approx(2 / 3)}


def test_new_sources_enter_at_the_tables_coverage_of_the_record() -> None:
    """A source with no base, or named as absolute, enters scaled by what the table shows."""
    table = {"coal": 50.0, "hydro": 100.0, "solar": 0.0, "wind": 10.0}
    record_base = {"coal": 100.0, "hydro": 100.0, "solar": 0.0, "wind": 10.0}
    record_target = {"coal": 100.0, "hydro": 100.0, "solar": 42.0, "wind": 21.0}

    shares = mix_from_change_ratios(table, record_base, record_target, absolute={"wind"})

    coverage = 160.0 / 210.0
    total = 50.0 + 100.0 + coverage * 42.0 + coverage * 21.0
    assert shares["solar"] == pytest.approx(coverage * 42.0 / total)
    assert shares["wind"] == pytest.approx(coverage * 21.0 / total)
    assert sum(shares.values()) == pytest.approx(1.0)


def test_change_ratio_mix_needs_a_base() -> None:
    """With nothing generated in the base year there is no ratio to take."""
    with pytest.raises(ValueError, match="base-year generation"):
        mix_from_change_ratios({"coal": 0.0}, {"coal": 0.0}, {"coal": 5.0})


def test_electricity_use_factor_is_target_over_model() -> None:
    """The target is the table's base moved by the observed change; the factor reaches it."""
    # The record grew 10%; the table's 80 TWh should become 88; the model says 110.
    assert electricity_use_factor(110.0, 80.0, 100.0, 110.0) == pytest.approx(0.8)
    with pytest.raises(ValueError, match="positive generation"):
        electricity_use_factor(0.0, 80.0, 100.0, 110.0)


def test_scale_electricity_use_scales_every_buyers_purchases(test_mrio: pymrio.IOSystem) -> None:
    """Purchases of the listed products fall by the factor in A and Y; nothing else moves."""
    assert test_mrio.A is not None and test_mrio.Y is not None
    scaled = scale_electricity_use(test_mrio, REGION, ["electricity"], 0.8)

    assert scaled.A is not None and scaled.Y is not None
    row = (REGION, "electricity")
    np.testing.assert_allclose(scaled.A.loc[row].to_numpy(), 0.8 * test_mrio.A.loc[row].to_numpy())
    np.testing.assert_allclose(scaled.Y.loc[row].to_numpy(), 0.8 * test_mrio.Y.loc[row].to_numpy())
    others = [index for index in test_mrio.A.index if index != row]
    np.testing.assert_allclose(scaled.A.loc[others].to_numpy(), test_mrio.A.loc[others].to_numpy())
    with pytest.raises(ValueError, match="non-negative"):
        scale_electricity_use(test_mrio, REGION, ["electricity"], -1.0)


def test_logistic_share_starts_at_the_start_and_rises_toward_the_ceiling() -> None:
    """The S-curve passes through the start, rises every year and never passes the ceiling."""
    path = [logistic_share(0.17, 0.75, 0.12, years) for years in range(0, 76)]

    assert path[0] == pytest.approx(0.17)
    assert all(later > earlier for earlier, later in zip(path, path[1:], strict=False))
    assert max(path) < 0.75
    assert path[-1] == pytest.approx(0.75, abs=0.001)


def test_fading_growth_halves_and_levels_off() -> None:
    """At 2 a year halving every 10, the second ten years add half the first's; the total nears 2 x 10 / ln 2."""
    first, second = fading_growth(2.0, 10.0, 10.0), fading_growth(2.0, 10.0, 20.0)

    assert fading_growth(2.0, 10.0, 0.0) == 0.0
    assert second - first == pytest.approx(first / 2.0)
    assert fading_growth(2.0, 10.0, 1000.0) == pytest.approx(20.0 / 0.693147, rel=1e-5)
    with pytest.raises(ValueError, match="half-life"):
        fading_growth(2.0, 0.0, 10.0)


def test_a_fitted_speed_recovers_the_curve_it_was_drawn_from() -> None:
    """Shares on a curve at 0.2 a year give 0.2 back; a share at the ceiling has no speed."""
    shares = {2015 + years: logistic_share(0.05, 0.75, 0.2, years) for years in range(11)}

    assert fitted_logistic_speed(shares, 0.75) == pytest.approx(0.2)
    with pytest.raises(ValueError, match="between 0 and the ceiling"):
        fitted_logistic_speed(shares | {2026: 0.75}, 0.75)


def test_logistic_share_holds_a_start_it_cannot_move() -> None:
    """Zero stays zero; a start above the ceiling is held, not pulled down."""
    assert logistic_share(0.0, 0.75, 0.12, 10) == 0.0
    assert logistic_share(0.80, 0.75, 0.12, 10) == pytest.approx(0.80)
    with pytest.raises(ValueError, match="years"):
        logistic_share(0.2, 0.75, 0.12, -1)


START = {"solar": 30.0, "wind": 10.0, "nuclear": 20.0, "hydro": 20.0, "coal": 60.0, "gas": 20.0}


def _mix_ahead(
    total: float, solar_wind: float, set_twh: dict[str, float], start: dict[str, float] | None = None
) -> dict[str, float]:
    """The mix for a need of ``total``: coal and gas stand at 60 and 20 TWh, and new plants burn gas."""
    standing, new = {"coal": 60.0, "gas": 20.0}, {"coal": 0.0, "gas": 1.0}
    return forward_generation_mix(start or START, total, solar_wind, set_twh, ("solar", "wind"), standing, new)


def test_forward_mix_fills_fossil_with_what_remains() -> None:
    """Set sources first, solar and wind their share, fossil the rest, each group split as at the start."""
    mix = _mix_ahead(200.0, 100.0, {"nuclear": 30.0, "hydro": 20.0})

    assert sum(mix.values()) == pytest.approx(200.0)
    assert mix["solar"] == pytest.approx(75.0) and mix["wind"] == pytest.approx(25.0)
    assert mix["coal"] == pytest.approx(37.5) and mix["gas"] == pytest.approx(12.5)
    assert min(mix.values()) >= 0.0


def test_a_change_in_need_moves_fossil_generation_and_nothing_else() -> None:
    """Ten more TWh needed is ten more from fossil plants; past what stands, new gas plants make it."""
    clean = {"nuclear": 30.0, "hydro": 20.0}
    before = _mix_ahead(200.0, 100.0, clean)
    after = _mix_ahead(210.0, 100.0, clean)
    beyond = _mix_ahead(240.0, 100.0, clean)

    assert after["coal"] + after["gas"] == pytest.approx(before["coal"] + before["gas"] + 10.0)
    assert all(after[source] == pytest.approx(before[source]) for source in ("solar", "wind", "nuclear", "hydro"))
    assert beyond["coal"] == pytest.approx(60.0) and beyond["gas"] == pytest.approx(30.0)


def test_forward_mix_solar_and_wind_give_way_when_clean_exceeds_the_total() -> None:
    """With too little room, fossil goes to zero and solar and wind take only what is left."""
    mix = _mix_ahead(100.0, 80.0, {"nuclear": 30.0, "hydro": 20.0})

    assert mix["coal"] == 0.0 and mix["gas"] == 0.0
    assert mix["solar"] + mix["wind"] == pytest.approx(50.0)
    assert sum(mix.values()) == pytest.approx(100.0)


def test_forward_mix_scales_set_sources_down_to_the_total() -> None:
    """If the set sources alone pass the total they shrink to it; nothing is negative."""
    mix = _mix_ahead(40.0, 20.0, {"nuclear": 30.0, "hydro": 20.0})

    assert mix["nuclear"] == pytest.approx(24.0) and mix["hydro"] == pytest.approx(16.0)
    assert min(mix.values()) == 0.0
    assert sum(mix.values()) == pytest.approx(40.0)


def test_forward_mix_needs_a_rule_for_every_source() -> None:
    """A source in no group is an error, not silently dropped."""
    with pytest.raises(ValueError, match="no forward rule"):
        _mix_ahead(100.0, 30.0, {"nuclear": 20.0, "hydro": 20.0}, START | {"tidal": 1.0})


def test_logistic_speed_is_the_rate_that_joins_two_shares() -> None:
    speed = logistic_speed(0.26, 0.80, ceiling=0.95, years=10)

    assert logistic_share(0.26, 0.95, speed, 10) == pytest.approx(0.80)
    with pytest.raises(ValueError, match="between 0 and the ceiling"):
        logistic_speed(0.26, 0.96, ceiling=0.95, years=10)
