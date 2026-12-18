"""Data frames of pandas and Polars as plain data. Neither library is imported: a frame is recognised by its type."""

import math
from collections.abc import Mapping, Sequence
from datetime import date, datetime, time
from typing import Any

Frame = Any
"""A pandas or Polars data frame. The functions that take one read it as `{name: [cells]}`; neither library is imported.

A missing value (`None`, `NaN`, `pd.NA`, `NaT`) is a blank and a number of NumPy is a Python number. A date is written
as `YYYY-MM-DD`, or as a date with time if a column has a time other than midnight. A pandas category column is
`categorical` (`ordinal` if it is ordered) and a Polars `Categorical` or `Enum` is `categorical`, whatever the values.
"""

FRAMES = {"pandas", "polars"}
MISSING_TYPES = {"NAType", "NaTType"}


def is_frame(data: object) -> bool:
    return type(data).__module__.partition(".")[0] in FRAMES


def cell_of(cell: Any) -> Any:  # noqa: ANN401
    """A cell as plain data: None for a missing value, and a Python value for a number of NumPy."""
    if cell is None or type(cell).__name__ in MISSING_TYPES:
        return None
    plain = cell.item() if hasattr(cell, "item") and not isinstance(cell, str) else cell
    return None if isinstance(plain, float) and math.isnan(plain) else plain


def text_of(cell: Any, *, midnight: bool) -> Any:  # noqa: ANN401
    """A date or time as ISO 8601 text; a time at midnight is a date if the whole column is."""
    if isinstance(cell, datetime):
        return cell.date().isoformat() if midnight else cell.isoformat()
    return cell.isoformat() if isinstance(cell, date) else cell


def column_cells(series: Any) -> list[Any]:  # noqa: ANN401
    """The cells of a pandas or Polars column as plain data."""
    plain = [cell_of(cell) for cell in (series.to_list if hasattr(series, "to_list") else series.tolist)()]
    midnight = all(cell.time() == time() for cell in plain if isinstance(cell, datetime))
    return [text_of(cell, midnight=midnight) for cell in plain]


def levels(frame: Frame) -> dict[str, str]:
    """The measurement level that the type of a column gives, for the categorical columns."""
    found: dict[str, str] = {}
    for name in frame.columns:
        kind = frame[name].dtype
        if str(kind) == "category":
            found[str(name)] = "ordinal" if kind.ordered else "categorical"
        elif str(kind).startswith(("Categorical", "Enum")):
            found[str(name)] = "categorical"
    return found


def table_of(data: Any) -> tuple[Mapping[str, Sequence[Any]], dict[str, str]]:  # noqa: ANN401
    """The table `{name: [cells]}` that a mapping or a data frame holds, and the levels that its column types give."""
    if not is_frame(data):
        return data, {}
    return {str(name): column_cells(data[name]) for name in data.columns}, levels(data)
