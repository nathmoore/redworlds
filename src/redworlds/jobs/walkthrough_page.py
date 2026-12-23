"""Build the walkthrough as a web page from ``docs/walkthrough.md`` and the last full walk.

The Markdown page is the source: its parts, their levels, what feeds what, and the progress table. This job reads it,
adds the CO2 curve and the sensitivity report from the last walk, and writes one self-contained HTML file. So keeping
the page current keeps the picture current.

:func:`read_walkthrough` refuses a page whose shape it cannot follow (a part with no label it needs, a link to
a part that does not exist), and a test runs it on the committed page.

Run with ``just walkthrough``. Needs the files a full walk and the sensitivity report leave in ``<worlds_path>``.

References:
  - docs/walkthrough.md
"""

import json
import re
from dataclasses import asdict, dataclass
from datetime import date
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from redworlds.config import load_config
from redworlds.jobs.prepare_electricity import REPO_ROOT
from redworlds.jobs.sensitivity import FOSSIL_MEETS_IT, NOT_A_NEED, SENSITIVITY_FILE, YEARS
from redworlds.jobs.technology_recipes import WORLD
from redworlds.jobs.walk_baseline import walk_stamp

WALKTHROUGH = REPO_ROOT / "docs" / "walkthrough.md"
TEMPLATE = Path(__file__).parent / "templates" / "walkthrough.html"
DESTINATION = REPO_ROOT / "data" / "exports" / "walkthrough.html"
REPOSITORY: str = "https://github.com/nathmoore/redworlds/blob/main/docs/"
PLACEHOLDER: str = "/*DATA*/"

PARTS, PROGRESS, LEFT_OUT = "The parts", "Progress", "What is left out"
STATES: tuple[str, ...] = ("Done", "Now", "Next", "Later")
LABELS: tuple[str, ...] = ("What it does", "Rests on", "Leans", "Next")
MOST_LEVEL: int = 3

# The named assumptions the page draws, with a line on what their two cases are.
ASSUMPTIONS: dict[str, str] = {
    "Solar and wind": "How far storage and building take them, and how fast",
    "Data centres": "2.5 or 12% of the world's electricity in the end",
    "Electric cars and trucks": "Sales stop at 40%, or reach 80% by 2035 and then all",
    "Heating off fuel": "0.3 or 1.5% a year moves to electricity, from 2051",
    "Fusion": "None this century, or 350 GW by 2100",
    "Solar and wind: how fast they get cheaper": "The error band on the published learning rates",
    "Capture at plants": "0.01 or 1.8 Gt a year by 2100",
    "Removal from the air": "0.01 or 0.8 Gt a year by 2100",
}
# Van Vuuren et al. 2026: the marker run, and the range of the seven models (data/baseline/comparison.csv).
MEDIUM: list[list[float]] = [[2030, 39.1], [2050, 33.9], [2100, 32.9]]
MEDIUM_RANGE: list[list[float]] = [[2050, 29.3, 38.4], [2100, 25.7, 43.6]]


@dataclass(frozen=True)
class Part:
    """One part of the engine, as the page describes it."""

    name: str
    layer: str
    level: int | None
    fed_by: tuple[str, ...]
    does: str
    rests: str
    leans: str
    next: str
    step: str | None


@dataclass(frozen=True)
class Walkthrough:
    """The page's parts, progress rows (state, what, where) and what is left out (thing, cost)."""

    parts: tuple[Part, ...]
    progress: tuple[tuple[str, str, str], ...]
    left_out: tuple[tuple[str, str], ...]


def _sections(text: str, mark: str) -> dict[str, str]:
    """Return {heading: the text under it} for headings of one depth, in order."""
    pieces = re.split(rf"^{mark} (.+)$", text, flags=re.MULTILINE)
    return dict(zip(pieces[1::2], pieces[2::2], strict=True))


def _table(text: str) -> list[list[str]]:
    """Return the rows of the first table in a text, without its header."""
    rows = [line.strip().strip("|").split("|") for line in text.splitlines() if line.startswith("|")]
    return [[cell.strip() for cell in row] for row in rows[2:]]


def _part(name: str, layer: str, text: str) -> Part:
    """Read one part from its labelled lines."""
    said = dict(re.findall(r"^- \*\*(.+?):\*\* (.+)$", text, flags=re.MULTILINE))
    missing = [label for label in LABELS if label not in said]
    if missing:
        raise ValueError(f"{name!r} has no line for {missing}")
    level = int(said["Level"]) if "Level" in said else None
    if level is not None and not 0 <= level <= MOST_LEVEL:
        raise ValueError(f"{name!r} has level {level}; levels run from 0 to {MOST_LEVEL}")
    does, rests, leans, following = (said[label] for label in LABELS)
    fed_by = tuple(said["Fed by"].split("; ")) if "Fed by" in said else ()
    step = said["Step"].strip("`") if "Step" in said else None
    return Part(name, layer, level, fed_by, does, rests, leans, following, step)


def read_walkthrough(text: str) -> Walkthrough:
    """Read the page's parts and tables.

    Raises:
        ValueError: If a section is missing, a part lacks a line, a part is fed by one that does not exist, or a
            progress row has an unknown state.
    """
    sections = _sections(text, "##")
    absent = [name for name in (PARTS, PROGRESS, LEFT_OUT) if name not in sections]
    if absent:
        raise ValueError(f"the walkthrough has no section {absent}")
    parts = tuple(
        _part(name, layer, block)
        for layer, under in _sections(sections[PARTS], "###").items()
        for name, block in _sections(under, "####").items()
    )
    names = {part.name for part in parts}
    unknown = sorted({source for part in parts for source in part.fed_by} - names)
    if unknown:
        raise ValueError(f"parts are fed by {unknown}, which the page does not describe")
    progress = tuple((row[0], row[1], row[2]) for row in _table(sections[PROGRESS]))
    odd = sorted({state for state, _, _ in progress} - set(STATES))
    if odd:
        raise ValueError(f"progress rows have the states {odd}; the states are {list(STATES)}")
    return Walkthrough(parts, progress, tuple((row[0], row[1]) for row in _table(sections[LEFT_OUT])))


def to_html(text: str) -> str:
    """Turn a line's links, bold and code into HTML, with links to other pages pointed at the repository."""
    safe = text.replace("&", "&amp;").replace("<", "&lt;")

    def link(found: re.Match[str]) -> str:
        words, target = found.groups()
        return f'<a href="{target if target.startswith("http") else REPOSITORY + target}">{words}</a>'

    safe = re.sub(r"\[(.+?)\]\((.+?)\)", link, safe)
    safe = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", safe)
    return re.sub(r"`(.+?)`", r"<code>\1</code>", safe)


def world_curve(curve: pd.DataFrame, run: str) -> list[tuple[int, float]]:
    """Return (year, world CO2 in Gt) for one run of the walk."""
    rows = curve[(curve["run"] == run) & (curve["region"] == WORLD)].sort_values("year")
    return [(int(year), round(float(gt), 2)) for year, gt in zip(rows["year"], rows["co2_gt"], strict=True)]


def taken_off(curve: pd.DataFrame, step: str, year: int = 2050) -> float | None:
    """Return how much CO2 a step takes off the world in a year, where the walk was also run without it."""
    without = dict(world_curve(curve, f"without_{step}"))
    return round(without[year] - dict(world_curve(curve, "walk"))[year], 1) if year in without else None


def assumption_bars(sensitivity: pd.DataFrame) -> list[dict[str, Any]]:
    """Return each named assumption's change in world CO2, low and high, by year. One the report lacks is left out."""
    world = sensitivity[
        (sensitivity["region"] == WORLD) & sensitivity["met_by"].isin([NOT_A_NEED, FOSSIL_MEETS_IT])
    ].set_index(["assumption", "case", "year"])["change_gt"]
    return [
        {
            "name": name,
            "note": note,
            **{
                case: {str(year): round(float(world[name, case, year]), 3) for year in YEARS}
                for case in ("low", "high")
            },
        }
        for name, note in ASSUMPTIONS.items()
        if (name, "low", YEARS[0]) in world.index
    ]


def page_data(
    page: Walkthrough, curve: pd.DataFrame, sensitivity: pd.DataFrame, stamp: str, current: str, made: date
) -> dict[str, Any]:
    """Return everything the template draws.

    Args:
        page: The walkthrough.
        curve: The walk's CO2 by run, year and region.
        sensitivity: The sensitivity report's rows.
        stamp: The stamp of the walk behind both.
        current: The stamp a walk would have now; where it differs, the page says its figures are older than its rules.
        made: The day the page is built.
    """
    walk = world_curve(curve, "walk")
    years, gt = zip(*walk, strict=True)
    by_year = dict(walk)
    total = float(np.interp(range(2024, 2101), years, gt).sum())
    parts = []
    for part in page.parts:
        weight = taken_off(curve, part.step) if part.step else None
        parts.append(
            {key: to_html(v) if isinstance(v, str) and key != "name" else v for key, v in asdict(part).items()}
        )
        parts[-1]["weight"] = weight
    return {
        "stamp": stamp,
        "stale": stamp != current,
        "date": f"{made.day} {made:%B %Y}",
        "figures": [
            [f"{by_year[2050]:.1f} Gt", "in 2050"],
            [f"{by_year[2100]:.1f} Gt", "in 2100"],
            [f"{total:,.0f} Gt", "in all, 2024 to 2100"],
        ],
        "walk": walk,
        "growth": world_curve(curve, "growth_only"),
        "medium": MEDIUM,
        "range": MEDIUM_RANGE,
        "years": list(YEARS),
        "bars": assumption_bars(sensitivity),
        "parts": parts,
        "states": list(STATES),
        "progress": [[state, to_html(what), to_html(where)] for state, what, where in page.progress],
        "left_out": [[to_html(thing), to_html(cost)] for thing, cost in page.left_out],
    }


def render(data: dict[str, Any], template: str) -> str:
    """Put the data into the template."""
    if template.count(PLACEHOLDER) != 1:
        raise ValueError(f"the template must hold {PLACEHOLDER} once")
    return template.replace(PLACEHOLDER, json.dumps(data, ensure_ascii=False).replace("</", "<\\/"))


def main() -> None:
    """Write the page to ``data/exports/walkthrough.html``."""
    worlds = Path(load_config()["data"]["worlds_path"])
    stamp = json.loads((worlds / "walk_co2.json").read_text())["runs"]["walk"]["stamp"]
    data = page_data(
        read_walkthrough(WALKTHROUGH.read_text(encoding="utf-8")),
        pd.read_csv(worlds / "walk_co2.csv"),
        pd.read_csv(worlds / SENSITIVITY_FILE),
        stamp,
        walk_stamp(),
        date.today(),
    )
    DESTINATION.parent.mkdir(parents=True, exist_ok=True)
    DESTINATION.write_text(render(data, TEMPLATE.read_text(encoding="utf-8")), encoding="utf-8")
    note = " (the rules have changed since that walk)" if data["stale"] else ""
    print(f"Wrote {DESTINATION}: {len(data['parts'])} parts, figures from walk {stamp}{note}")


if __name__ == "__main__":
    main()
