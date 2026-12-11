"""One report on a table: why values are missing, which codes are not allowed, and how many links are approved."""

from collections import Counter
from typing import Any

from .condition import blank
from .frames import Frame, table_of
from .infer import code_of
from .missingness import Data, answers_of, column_report, declared_codes, is_declared, rows_of
from .types import Column, Mapping, Profile

LINKS = ("approved", "draft", "none")


def link_state(mappings: list[Mapping]) -> str:
    """`approved` if a link has a reviewer, `draft` if there are only links without one, else `none`."""
    if any(mapping.get("reviewer_id") for mapping in mappings):
        return "approved"
    return "draft" if mappings else "none"


def mapping_of(column: Column) -> dict[str, Any]:
    """The state of the links of a column, and of its values except the codes that mean no value."""
    values = [value for value in column.get("values", []) if not value.get("missing")]
    states = Counter(link_state(value.get("mappings", [])) for value in values)
    found: dict[str, Any] = {"column": link_state(column.get("mappings", []))}
    if values:
        found["values"] = {"total": len(values), **{state: states[state] for state in LINKS}}
    return found


def invalid_codes(column: Column, rows: list[dict[str, Any]]) -> dict[str, int]:
    """The values of a closed column that are not among its codes, by code. Blanks and declared codes do not count."""
    allowed = {value["code"] for value in column.get("values", [])}
    declared = (declared_codes(column), column)
    cells = (row[column["name"]] for row in rows)
    return dict(
        Counter(
            code_of(c) for c in cells if not blank(c) and not is_declared(c, *declared) and code_of(c) not in allowed
        )
    )


def sum_of(reports: list[dict[str, Any]], key: str) -> int:
    return sum(report.get(key, 0) for report in reports)


def summary_of(columns: dict[str, dict[str, Any]]) -> dict[str, Any]:
    """The totals over all columns. The blanks of a column without a rule count as `blank_unknown`."""
    counts = [column["missingness"] for column in columns.values()]
    decided = sum_of(counts, "blank_applicable") + sum_of(counts, "blank_not_applicable")
    links = [column["mapping"] for column in columns.values()]
    values = [link["values"] for link in links if "values" in link]
    return {
        "present": sum_of(counts, "present"),
        "declared": sum(sum(count.get("declared", {}).values()) for count in counts),
        "blank": sum_of(counts, "blank"),
        "blank_not_applicable": sum_of(counts, "blank_not_applicable"),
        "blank_applicable": sum_of(counts, "blank_applicable"),
        "blank_unknown": sum_of(counts, "blank") - decided,
        "invalid": sum(sum(column.get("invalid", {}).values()) for column in columns.values()),
        "mapping": {
            "columns": {state: sum(link["column"] == state for link in links) for state in LINKS},
            "values": {key: sum_of(values, key) for key in ("total", *LINKS)},
        },
    }


def report(profile: Profile, data: Data | Frame, *, blank: str = "value") -> dict[str, Any]:
    """One report on the table: why values are missing, which codes are not allowed and how many links are approved.

    `data` is `{name: [cells]}` or a data frame, see `Frame`. For each column of the profile that the data has,
    `missingness` holds the counts that the function `missingness` gives, `mapping` says whether the column and its
    values have an approved link, a link that awaits a reviewer (`draft`) or none, and a closed column also has
    `invalid`, the values that are not among its codes. `summary` adds the columns up. The argument `blank` is as in
    `missingness`.
    """
    table = table_of(data)[0]
    rows = rows_of(table)
    answers = rows if blank == "value" else answers_of(profile, rows)

    def column_of(column: Column) -> dict[str, Any]:
        checked = {"invalid": invalid_codes(column, rows)} if column.get("closed") else {}
        return {"missingness": column_report(column, rows, answers, blank), "mapping": mapping_of(column), **checked}

    columns = {column["name"]: column_of(column) for column in profile["columns"] if column["name"] in table}
    return {"rows": len(rows), "summary": summary_of(columns), "columns": columns}
