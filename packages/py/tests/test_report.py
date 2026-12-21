"""The report adds up, and says what it cannot decide."""

import json
from pathlib import Path
from typing import TYPE_CHECKING

from linked_codebook import report

if TYPE_CHECKING:
    from linked_codebook.types import Profile

CASE = Path(__file__).resolve().parents[3] / "conformance/report/mixed"
PROFILE = json.loads((CASE / "in1.json").read_text())
DATA = json.loads((CASE / "in2.json").read_text())


def test_every_cell_is_counted_once() -> None:
    summary = report(PROFILE, DATA)["summary"]
    assert summary["present"] + summary["declared"] + summary["blank"] == len(DATA["smoker"]) * len(DATA)
    assert summary["blank"] == sum(
        summary[key] for key in ("blank_applicable", "blank_not_applicable", "blank_unknown")
    )


def test_blanks_of_a_column_without_a_rule_are_unknown() -> None:
    columns = report({"columns": [{"name": "a"}]}, {"a": ["x", "", None]})
    assert columns["summary"]["blank_unknown"] == 2
    assert columns["columns"]["a"]["missingness"] == {"present": 1, "blank": 2}


def test_open_column_is_not_checked_and_a_closed_one_ignores_blanks_and_declared_codes() -> None:
    profile: Profile = {
        "columns": [{"name": "a", "values": [{"code": "1"}]}, {"name": "b", "closed": True, "missing_values": ["9"]}]
    }
    columns = report(profile, {"a": ["2"], "b": ["1", "9", "", " "]})["columns"]
    assert "invalid" not in columns["a"]
    assert columns["b"]["invalid"] == {"1": 1}
