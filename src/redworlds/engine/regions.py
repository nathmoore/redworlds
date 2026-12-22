"""
Region aggregation: EXIOBASE 49 regions → 7 Red Worlds game regions.

EXIOBASE 3.8.2 (pxp) uses 49 country and rest-of-world region codes (ISO-2 for
countries; WA/WL/WE/WF/WM for rest-of-world blocks). Red Worlds aggregates these
into 7 game regions for legibility.

Game regions:
    1 — USA and Canada
    2 — Latin America and the Caribbean
    3 — Europe and Central Asia
    4 — Africa and Middle East
    5 — South Asia
    6 — Mainland East Asia
    7 — South East Asia and Pacific Ocean

The concordance lives in data/concordances/region_mapping.csv. Any region code not
present in the concordance raises a KeyError — this is intentional so that missing
mappings surface during development rather than silently producing wrong results.

Tests pass their own concordance (tests/fixtures/test_world_regions.csv) so the pymrio
test world can exercise the same code path.

One EXIOBASE code can cover countries in several game regions: the rest-of-Asia block holds
Pakistan, Kazakhstan, Hong Kong and Thailand. ``split_blocks`` divides such a block between
regions by a set of shares.

Aggregation approach follows the pymrio documentation:
    https://pymrio.readthedocs.io/en/latest/notebooks/aggregation_examples.html
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd
import pymrio

# EXIOBASE-specific: this concordance maps EXIOBASE 3.8.2 (pxp) region codes to 7 game regions.
# A different MRIO database (WIOD, Eora, Gloria) would need its own concordance CSV.
DEFAULT_CONCORDANCE_PATH = Path(__file__).parents[3] / "data" / "concordances" / "region_mapping.csv"


def load_region_concordance(path: Path | None = None) -> dict[str, str]:
    """
    Return {region_code: game_region_name} from a concordance CSV.

    The CSV has a header row and columns ``region, game_region_id, game_region_name``.
    Lines beginning with '#' are comments and skipped.

    Args:
        path: CSV to read. Defaults to the EXIOBASE concordance in data/concordances/.
    """
    df = pd.read_csv(
        path or DEFAULT_CONCORDANCE_PATH,
        comment="#",
        names=["region", "game_region_id", "game_region_name"],
        skiprows=1,  # skip the header row
    )
    return dict(zip(df["region"], df["game_region_name"], strict=True))


def load_region_names(path: Path | None = None) -> dict[int, str]:
    """Return {game_region_id: game_region_name} from a concordance CSV.

    Tape records name their region by id, because the game does; the table names it by
    label. This is the one place that translation lives.

    Args:
        path: CSV to read. Defaults to the EXIOBASE concordance in data/concordances/.
    """
    df = pd.read_csv(
        path or DEFAULT_CONCORDANCE_PATH,
        comment="#",
        names=["region", "game_region_id", "game_region_name"],
        skiprows=1,
    )
    return dict(zip(df["game_region_id"].astype(int), df["game_region_name"], strict=True))


def _build_region_agg(regions: list[str], concordance: dict[str, str]) -> list[str]:
    """
    Return the aggregation vector pymrio.IOSystem.aggregate() expects: the new region name
    for each existing region, in the order of ``regions``.

    Raises KeyError for any region code not in the concordance.
    """
    return [concordance[code] for code in regions]  # intentional KeyError if missing


def split_blocks(table: pd.DataFrame, block_shares: dict[str, dict[str, float]]) -> pd.DataFrame:
    """Divide each block's flows between regions, on whichever axes of ``table`` carry regions.

    Every part is a scaled copy of the block: the same recipe, spending and emissions per
    unit of output, at a different size. What the block sells to itself stays inside each
    part (Pakistan buys from Pakistan). Multiplying by the shares on both axes would instead
    make each part import most of what it uses from the others.

    Only flows may be split. Coefficients are the same for every part and do not add up.

    Args:
        table: Flows with a ``region`` level on its columns, its rows, or both.
        block_shares: {block: {region that receives a part: share}}. Each block's shares
            sum to one, and each receiving region is already in the table.

    Returns:
        A new table without the blocks. Its total is unchanged.

    Raises:
        ValueError: If a block's shares do not sum to one.
    """
    result = table.copy()
    axes = [axis for axis in (0, 1) if "region" in result.axes[axis].names]
    for block, shares in block_shares.items():
        if abs(sum(shares.values()) - 1) > 1e-9:
            raise ValueError(f"the shares of block {block} sum to {sum(shares.values())}, not 1")
        own = None
        if axes == [0, 1]:
            own = result.loc[[block], [block]].to_numpy(copy=True)
            result.loc[[block], [block]] = 0.0
        for axis in axes:
            result = _share_out(result if axis == 0 else result.T, block, shares)
            result = result if axis == 0 else result.T
        if own is not None:
            for region, share in shares.items():
                result.loc[[region], [region]] += own * share
    return result


def _share_out(table: pd.DataFrame, block: str, shares: dict[str, float]) -> pd.DataFrame:
    """Add ``block``'s rows to other regions' rows by share, and drop the block."""
    rows = table.loc[[block]]
    result = table.drop(index=block, level="region")
    labels = rows.index.droplevel("region")
    for region, share in shares.items():
        if not result.loc[[region]].index.droplevel("region").equals(labels):
            raise ValueError(f"{block} and {region} do not list the same rows in the same order")
        result.loc[[region]] += rows.to_numpy() * share
    return result


def aggregate_regions(
    mrio: pymrio.IOSystem,
    concordance: dict[str, str] | None = None,
    block_shares: dict[str, dict[str, float]] | None = None,
) -> pymrio.IOSystem:
    """
    Return a copy of mrio with regions aggregated to game regions.

    The original mrio is not modified (pure function — uses mrio.copy()
    before calling aggregate(), which mutates in place).

    Args:
        mrio: The IO system to aggregate.
        concordance: {region_code: game_region_name}. Defaults to the EXIOBASE concordance.
        block_shares: {region_code: {game_region_name: share}} for codes whose countries sit
            in more than one game region; these override the concordance. The split happens
            after the other regions are summed, on a table a thirtieth of the size.

    Raises:
        KeyError: if any region code in mrio is not present in the concordance.
    """
    if concordance is None:
        concordance = load_region_concordance()
    block_shares = block_shares or {}
    regions = list(mrio.get_regions())
    region_agg = _build_region_agg(regions, concordance | {block: block for block in block_shares})

    result = mrio.copy()
    result.aggregate(region_agg=region_agg)
    if block_shares:
        _split_system(result, block_shares)
    return result


def _split_system(mrio: pymrio.IOSystem, block_shares: dict[str, dict[str, float]]) -> None:
    """Split blocks in every flow table of ``mrio``, in place, and drop its coefficients."""
    mrio.reset_all_to_flows()
    for name in ("Z", "Y", "x"):
        if getattr(mrio, name) is not None:
            setattr(mrio, name, split_blocks(getattr(mrio, name), block_shares))
    if mrio.unit is not None:
        mrio.unit = mrio.unit.drop(index=list(block_shares), level="region")
    for extension in mrio.get_extensions(data=True):
        for name in ("F", "F_Y"):
            if getattr(extension, name, None) is not None:
                setattr(extension, name, split_blocks(getattr(extension, name), block_shares))
