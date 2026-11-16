"""Tests for the ledger loader: the committed tables pass, and each kind of bad table is refused."""

from pathlib import Path

import pandas as pd
import pytest

from redworlds.jobs.ledger import (
    CORE_COLUMNS,
    LEDGER_TABLES,
    THIRTEEN_STEPS,
    check_all_steps_named,
    ledger_report,
    load_ledger,
    load_ledger_table,
    main,
    named_assumptions,
    steps_named,
)

HEADER = "step,region,year,variable,value,unit,status,kind,tier,source,licence"


def _row(variable: str = "x", value: str = "1", status: str = "stated", step: str = "trade") -> str:
    return f"{step},World,2026,{variable},{value},unit,{status},background,committed,src,CC BY-SA 4.0"


def _table(tmp_path: Path, *rows: str, header: str = HEADER, name: str = "t.csv") -> Path:
    path = tmp_path / name
    path.write_text("\n".join([header, "# a comment", *rows]) + "\n")
    return path


def _dials(name: str, skip: str | None = None) -> list[str]:
    return [
        _row(f"{name}_{dial}_{case}", "1", "stated", "road_transport")
        for dial in ("start", "speed", "ceiling")
        for case in ("central", "low", "high")
        if f"{dial}_{case}" != skip
    ]


def test_committed_tables_all_load_and_name_all_thirteen_steps() -> None:
    tables = load_ledger()
    assert set(tables) == {path.name for path in LEDGER_TABLES}
    assert steps_named(tables) == set(THIRTEEN_STEPS)
    check_all_steps_named(tables)
    for table in tables.values():
        assert set(CORE_COLUMNS) <= set(table.columns)


def test_bad_status_is_refused_with_the_file_name(tmp_path: Path) -> None:
    path = _table(tmp_path, _row(status="done"))
    with pytest.raises(ValueError, match=r"t\.csv.*status.*done"):
        load_ledger_table(path)


def test_bad_kind_and_tier_are_refused(tmp_path: Path) -> None:
    kind = _table(tmp_path, _row().replace("background", "guess"), name="k.csv")
    tier = _table(tmp_path, _row().replace("committed", "rumour"), name="r.csv")
    with pytest.raises(ValueError, match=r"k\.csv.*kind.*guess"):
        load_ledger_table(kind)
    with pytest.raises(ValueError, match=r"r\.csv.*tier.*rumour"):
        load_ledger_table(tier)


def test_missing_core_column_is_refused(tmp_path: Path) -> None:
    path = _table(
        tmp_path,
        "trade,World,2026,x,1,unit,stated,background,src",
        header="step,region,year,variable,value,unit,status,kind,source",
    )
    with pytest.raises(ValueError, match=r"t\.csv.*missing core columns.*tier"):
        load_ledger_table(path)


def test_blank_value_on_a_row_that_is_not_open_is_refused(tmp_path: Path) -> None:
    path = _table(tmp_path, _row(value=""), _row("y"))
    with pytest.raises(ValueError, match=r"t\.csv.*blank.*\[1\]"):
        load_ledger_table(path)


def test_open_row_with_blank_value_passes(tmp_path: Path) -> None:
    table = load_ledger_table(_table(tmp_path, _row(value="", status="open")))
    assert len(table) == 1


def test_error_names_at_most_five_rows(tmp_path: Path) -> None:
    path = _table(tmp_path, *[_row(value="") for _ in range(8)])
    with pytest.raises(ValueError, match=r"\[1, 2, 3, 4, 5\]\)"):
        load_ledger_table(path)


def test_missing_dial_case_is_refused_and_listed(tmp_path: Path) -> None:
    path = _table(tmp_path, *_dials("cars", skip="speed_low"))
    with pytest.raises(ValueError, match=r"t\.csv.*cars.*cars_speed_low"):
        load_ledger_table(path)


def test_full_set_of_dials_passes(tmp_path: Path) -> None:
    assert len(load_ledger_table(_table(tmp_path, *_dials("cars")))) == 9


def test_table_with_no_data_rows_is_allowed(tmp_path: Path) -> None:
    assert load_ledger_table(_table(tmp_path)).empty


def test_unknown_step_id_is_refused(tmp_path: Path) -> None:
    path = _table(tmp_path, _row(step="warp_drive"))
    with pytest.raises(ValueError, match=r"t\.csv.*warp_drive"):
        load_ledger_table(path)
    with pytest.raises(ValueError, match=r"t\.csv.*warp_drive"):
        steps_named({"t.csv": pd.DataFrame({"step": ["warp_drive"]})})


def test_steps_named_counts_crude_intensity_and_ignores_capture_removal() -> None:
    tables = {"a.csv": pd.DataFrame({"step": ["crude_intensity", "capture_removal"]})}
    assert steps_named(tables) == {4, 6, 7, 8, 9}


def test_steps_named_uses_the_default_step_when_a_table_has_no_step_column() -> None:
    assert steps_named({"technology_costs.csv": pd.DataFrame({"variable": ["a"]})}) == {5}


def test_load_ledger_refuses_a_set_that_leaves_a_step_out(tmp_path: Path) -> None:
    path = _table(tmp_path, _row())
    with pytest.raises(ValueError, match="no table names step"):
        load_ledger((path,))


def test_named_assumptions_has_nine_dial_rows_per_name() -> None:
    table = named_assumptions(load_ledger())
    assert list(table.columns) == ["name", "dial", "central", "low", "high", "unit", "status", "table"]
    assert (table.groupby("name").size() == 3).all()
    assert set(table["dial"]) == {"start", "speed", "ceiling"}
    solar = table[(table["name"] == "solar_wind") & (table["dial"] == "ceiling")].iloc[0]
    assert (solar["central"], solar["low"], solar["high"]) == (0.75, 0.60, 0.90)
    assert solar["table"] == "electricity_forward.csv"


def test_named_assumptions_keeps_an_open_dial_as_missing(tmp_path: Path) -> None:
    rows = [r.replace(",1,unit,stated", ",,unit,open") if "speed" in r else r for r in _dials("cars")]
    table = named_assumptions({"t.csv": load_ledger_table(_table(tmp_path, *rows))})
    speed = table[table["dial"] == "speed"].iloc[0]
    assert pd.isna(speed["central"]) and speed["status"] == "open"


def test_report_lists_each_step_capture_and_the_assumptions() -> None:
    report = ledger_report(load_ledger())
    for number, title in THIRTEEN_STEPS.items():
        assert f"{number}. {title}" in report
    assert "crude intensity, stands in for it" in report
    assert "Capture and removal: outside the table" in report
    assert "solar_wind ceiling: 0.75 (low 0.6, high 0.9)" in report


def test_main_prints_the_report(capsys: pytest.CaptureFixture[str]) -> None:
    main()
    assert "Named assumptions" in capsys.readouterr().out
