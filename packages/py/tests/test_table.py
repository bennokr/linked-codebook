"""Tables: a profile survives being written and read back, and bad cells are named."""

import json
from datetime import datetime
from pathlib import Path

import pytest
from linked_codebook import from_tables, table_warnings, to_tables

ROOT = Path(__file__).resolve().parents[3]
PROFILE = json.loads((ROOT / "conformance/to-tables/basic/in1.json").read_text())


def test_profile_survives_being_written_as_tables_and_read_back() -> None:
    tables = to_tables(PROFILE)
    assert from_tables(tables) == PROFILE
    assert table_warnings(tables) == []


def test_cell_that_does_not_fit_is_reported_with_its_sheet_row_and_header() -> None:
    with pytest.raises(ValueError, match="Columns row 2, minimum: 'low' is not a number"):
        from_tables({"Columns": [["name", "minimum"], ["a", "low"]]})
    with pytest.raises(ValueError, match="Values row 2"):
        from_tables({"Columns": [["name"], ["a"]], "Values": [["column", "code"], ["b", "1"]]})


def test_a_date_cell_is_reported_and_read_as_a_day() -> None:
    rows: list[list[object]] = [["name", "label"], ["a", datetime(2024, 1, 2)]]  # noqa: DTZ001
    tables = {"Columns": rows}
    assert table_warnings(tables) == ["Columns row 2, label: 2024-01-02 is a date; write it as text"]
    assert from_tables(tables)["columns"][0]["label"] == "2024-01-02"
