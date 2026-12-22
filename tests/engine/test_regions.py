"""Tests for region aggregation (src/redworlds/engine/regions.py).

Unit tests use the pymrio test world with a test-only concordance in
tests/fixtures/test_world_regions.csv. The integration test uses real EXIOBASE data via the
``exiobase_mrio`` fixture and runs only with ``just test -m integration``.
"""

from pathlib import Path

import pandas as pd
import pymrio
import pytest

from redworlds.engine.regions import (
    DEFAULT_CONCORDANCE_PATH,
    aggregate_regions,
    load_region_concordance,
    split_blocks,
)

FIXTURE_PATH = Path(__file__).parents[1] / "fixtures" / "test_world_regions.csv"


@pytest.fixture
def test_concordance() -> dict[str, str]:
    return load_region_concordance(FIXTURE_PATH)


def test_default_concordance_loads_and_names_seven_regions() -> None:
    """The committed EXIOBASE concordance should parse and cover exactly the 7 game regions."""
    concordance = load_region_concordance(DEFAULT_CONCORDANCE_PATH)
    assert len(concordance) == 49
    assert len(set(concordance.values())) == 7


def test_fixture_concordance_loads(test_concordance: dict[str, str]) -> None:
    """The test-world concordance should map all six test regions."""
    assert set(test_concordance) == {"reg1", "reg2", "reg3", "reg4", "reg5", "reg6"}


def test_aggregate_regions_reduces_count(test_mrio: pymrio.IOSystem, test_concordance: dict[str, str]) -> None:
    """Aggregated mrio should have five game regions, down from six test regions."""
    result = aggregate_regions(test_mrio, concordance=test_concordance)
    assert len(list(result.get_regions())) == 5
    assert set(result.get_regions()) == set(test_concordance.values())


def test_aggregate_regions_is_pure(test_mrio: pymrio.IOSystem, test_concordance: dict[str, str]) -> None:
    """aggregate_regions should not mutate the input mrio."""
    original_regions = list(test_mrio.get_regions())
    aggregate_regions(test_mrio, concordance=test_concordance)
    assert list(test_mrio.get_regions()) == original_regions


def test_aggregate_regions_conserves_total_final_demand(
    test_mrio: pymrio.IOSystem, test_concordance: dict[str, str]
) -> None:
    """Summing regions together must not create or destroy final demand."""
    result = aggregate_regions(test_mrio, concordance=test_concordance)
    assert result.Y is not None and test_mrio.Y is not None
    assert result.Y.to_numpy().sum() == pytest.approx(test_mrio.Y.to_numpy().sum())


# reg6 goes a quarter to reg1's game region and the rest to reg5's.
def _shares(concordance: dict[str, str]) -> dict[str, dict[str, float]]:
    return {"reg6": {concordance["reg1"]: 0.25, concordance["reg5"]: 0.75}}


def _two_by_two() -> pd.DataFrame:
    """Flows between a block and two regions, one sector each."""
    labels = pd.MultiIndex.from_product([["A", "B", "Block"], ["s"]], names=["region", "sector"])
    return pd.DataFrame([[1.0, 2.0, 10.0], [3.0, 4.0, 20.0], [30.0, 40.0, 100.0]], index=labels, columns=labels)


def test_a_split_block_keeps_its_own_trade_at_home() -> None:
    """Trade with others follows the shares; what the block sells itself stays within each part."""
    result = split_blocks(_two_by_two(), {"Block": {"A": 0.25, "B": 0.75}})

    # A to A: its own 1, its sales to its part (2.5), its part's sales to it (7.5), a quarter of 100
    assert result.to_numpy().tolist() == [[1 + 2.5 + 7.5 + 25, 2 + 7.5 + 10], [3 + 5 + 22.5, 4 + 15 + 30 + 75]]


def test_shares_that_do_not_sum_to_one_raise() -> None:
    """A part of a block with no destination would vanish from the world."""
    with pytest.raises(ValueError, match="not 1"):
        split_blocks(_two_by_two(), {"Block": {"A": 0.25, "B": 0.5}})


def test_splitting_conserves_the_world(test_mrio: pymrio.IOSystem, test_concordance: dict[str, str]) -> None:
    """Output, final demand, emissions and their footprint are the same with and without a split."""
    whole = aggregate_regions(test_mrio, test_concordance)
    split = aggregate_regions(test_mrio, test_concordance, _shares(test_concordance))
    whole.calc_all()
    split.calc_all()

    assert set(split.get_regions()) == {name for code, name in test_concordance.items() if code != "reg6"}
    for table in ("Z", "Y", "x"):
        assert getattr(split, table).to_numpy().sum() == pytest.approx(getattr(whole, table).to_numpy().sum())
    for account in ("F", "F_Y", "D_cba"):
        before = getattr(getattr(whole, "emissions"), account).sum(axis="columns")  # noqa: B009
        after = getattr(getattr(split, "emissions"), account).sum(axis="columns")  # noqa: B009
        pd.testing.assert_series_equal(after, before)
    # What is made is what is used, in every part.
    assert split.Z is not None and split.Y is not None and split.x is not None
    assert (split.Z.sum(axis=1) + split.Y.sum(axis=1)).to_numpy() == pytest.approx(split.x["indout"].to_numpy())


def test_a_block_split_one_way_is_the_plain_aggregation(
    test_mrio: pymrio.IOSystem, test_concordance: dict[str, str]
) -> None:
    """Sending all of a block to one region gives the table the concordance alone would."""
    target = test_concordance["reg5"]
    plain = aggregate_regions(test_mrio, test_concordance | {"reg6": target})
    split = aggregate_regions(test_mrio, test_concordance, {"reg6": {target: 1.0}})

    assert plain.Z is not None and split.Z is not None
    pd.testing.assert_frame_equal(split.Z, plain.Z.reindex(index=split.Z.index, columns=split.Z.columns))


def test_missing_region_raises(test_mrio: pymrio.IOSystem, test_concordance: dict[str, str]) -> None:
    """A region code absent from the concordance must fail loudly, not silently drop."""
    incomplete = {k: v for k, v in test_concordance.items() if k != "reg6"}
    with pytest.raises(KeyError):
        aggregate_regions(test_mrio, concordance=incomplete)


@pytest.mark.integration
def test_aggregate_regions_integration(exiobase_mrio: pymrio.IOSystem) -> None:
    """Against real EXIOBASE data, the committed concordance should yield exactly 7 regions."""
    result = aggregate_regions(exiobase_mrio)
    assert len(list(result.get_regions())) == 7


@pytest.mark.integration
def test_concordance_covers_exactly_the_exiobase_regions(exiobase_mrio: pymrio.IOSystem) -> None:
    """Every code in the real table is mapped and the CSV carries no code the table lacks."""
    concordance = load_region_concordance(DEFAULT_CONCORDANCE_PATH)
    assert set(concordance) == set(exiobase_mrio.get_regions())


def test_taiwan_sits_in_mainland_east_asia() -> None:
    """Settled 2026-09-17 against the game's regions doc: TW joins CN and KR in region 6."""
    concordance = load_region_concordance(DEFAULT_CONCORDANCE_PATH)
    assert concordance["TW"] == concordance["CN"] == "Mainland East Asia"
