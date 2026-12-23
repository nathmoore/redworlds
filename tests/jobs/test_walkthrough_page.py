"""Tests for the walkthrough page's builder (src/redworlds/jobs/walkthrough_page.py).

The committed page is read, so a part that loses a line or names a part that is gone fails here and not in the picture.
"""

from datetime import date

import pandas as pd
import pytest

from redworlds.jobs.walk_baseline import STEPS
from redworlds.jobs.walkthrough_page import (
    ASSUMPTIONS,
    PLACEHOLDER,
    TEMPLATE,
    WALKTHROUGH,
    page_data,
    read_walkthrough,
    render,
    to_html,
)

LINES = "- **What it does:** a\n- **Rests on:** b\n- **Leans:** c\n- **Next:** d\n"
TABLES = (
    "\n## Progress\n\n| State | What | Where |\n|---|---|---|\n| Now | x | y |\n"
    "\n## What is left out\n\n| L | W |\n|---|---|\n| p | q |\n"
)
PAGE = (
    "# Title\n\n## The parts\n\n### Top\n\n#### Source\n\n"
    + LINES
    + "\n### Below\n\n#### Use, with a comma\n\n- **Level:** 2\n- **Fed by:** Source\n"
    + LINES
    + "- **Step:** `road`\n"
    + TABLES
)
CURVE = pd.DataFrame(
    [
        (run, year, "World", gt)
        for run, gts in {
            "walk": (30.0, 34.0, 31.0),
            "growth_only": (30.0, 80.0, 150.0),
            "without_road": (30.0, 37.5, 40.0),
        }.items()
        for year, gt in zip((2011, 2050, 2100), gts, strict=True)
    ],
    columns=["run", "year", "region", "co2_gt"],
)
SENSITIVITY = pd.DataFrame(
    [
        (name, case, "-", year, "World", 1.0 if case == "high" else -1.0)
        for name in list(ASSUMPTIONS)[:2]
        for case in ("low", "high")
        for year in (2040, 2050, 2100)
    ],
    columns=["assumption", "case", "met_by", "year", "region", "change_gt"],
)


def test_parts_and_tables_are_read_from_the_markdown() -> None:
    page = read_walkthrough(PAGE)

    source, use = page.parts
    assert (source.name, source.layer, source.level, source.fed_by) == ("Source", "Top", None, ())
    assert (use.name, use.layer, use.level, use.fed_by, use.step) == (
        "Use, with a comma",
        "Below",
        2,
        ("Source",),
        "road",
    )
    assert (use.does, use.rests, use.leans, use.next) == ("a", "b", "c", "d")
    assert page.progress == (("Now", "x", "y"),)
    assert page.left_out == (("p", "q"),)


@pytest.mark.parametrize(
    ("old", "new", "said"),
    [
        ("- **Leans:** c\n", "", "has no line for"),
        ("**Fed by:** Source", "**Fed by:** Nobody", "does not describe"),
        ("**Level:** 2", "**Level:** 7", "levels run from"),
        ("| Now |", "| Soon |", "the states are"),
        ("## What is left out", "## Something else", "has no section"),
    ],
)
def test_a_page_it_cannot_follow_is_refused(old: str, new: str, said: str) -> None:
    with pytest.raises(ValueError, match=said):
        read_walkthrough(PAGE.replace(old, new, 1))


def test_the_committed_page_can_be_read_and_names_real_steps() -> None:
    page = read_walkthrough(WALKTHROUGH.read_text(encoding="utf-8"))

    assert {part.step for part in page.parts if part.step} <= set(STEPS)
    assert "Now" in {state for state, _, _ in page.progress}


def test_the_page_says_when_its_figures_are_older_than_its_rules() -> None:
    page = read_walkthrough(PAGE)

    data = page_data(page, CURVE, SENSITIVITY, "aaa", "bbb", date(2026, 12, 3))

    assert data["stale"] is True
    assert data["date"] == "3 December 2026"
    assert data["figures"][0][0] == "34.0 Gt"
    assert [part["weight"] for part in data["parts"]] == [None, 3.5]
    assert [bar["name"] for bar in data["bars"]] == list(ASSUMPTIONS)[:2]
    assert page_data(page, CURVE, SENSITIVITY, "aaa", "aaa", date(2026, 12, 3))["stale"] is False


def test_links_bold_and_code_become_html_and_nothing_else_does() -> None:
    made = to_html("**A** < [plan](plans/04.md) and `x`")

    assert made.startswith('<b>A</b> &lt; <a href="https://github.com/')
    assert made.endswith('docs/plans/04.md">plan</a> and <code>x</code>')


def test_the_template_takes_the_data_once() -> None:
    page = render({"a": "</script>"}, TEMPLATE.read_text(encoding="utf-8"))

    assert PLACEHOLDER not in page
    assert '{"a": "<\\/script>"}' in page
    with pytest.raises(ValueError, match="once"):
        render({}, "nothing")
