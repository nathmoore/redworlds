"""Checks on the committed technology cards (data/baseline/technology_cards.csv).

The table is entered by hand from a published report, so the test guards its shape: every
row uses a known scenario, status and precision, and no technology-metric-year-scenario is
entered twice.
"""

import pandas as pd

from redworlds.jobs.prepare_electricity import BASELINE_DATA

STATUSES = {"pre-commercial", "awaiting adoption", "building momentum", "strong growth", "consolidation"}


def test_technology_cards_are_well_formed() -> None:
    cards = pd.read_csv(BASELINE_DATA / "technology_cards.csv", comment="#")

    assert set(cards["scenario"]) <= {"observed", "announced", "CPS", "STEPS", "NZE"}
    assert set(cards["precision"]) <= {"exact", "approximate", "derived"}
    for status in cards["market_status"]:
        assert set(status.split(" / ")) <= STATUSES, status
    assert not cards.duplicated(["technology", "metric", "year", "scenario"]).any()
    assert cards["value"].notna().all() and (cards["value"] >= 0).all()
    assert cards["page"].between(1, 300).all()
