"""Data frames and pyreadstat metadata are read without being imported by the library."""

import subprocess
import sys
from datetime import date
from pathlib import Path
from typing import Any

import pytest
from linked_codebook import from_pyreadstat, from_readstat, infer, missingness, report

pandas = pytest.importorskip("pandas")
polars = pytest.importorskip("polars")
pyreadstat = pytest.importorskip("pyreadstat")


def frames() -> dict[str, Any]:
    cells = {"n": [1, 2, None, 4], "t": ["x", None, "y", "x"], "d": [date(2020, 1, 2), date(2020, 1, 3), None, None]}
    return {"pandas": pandas.DataFrame(cells), "polars": polars.DataFrame(cells)}


@pytest.mark.parametrize("kind", ["pandas", "polars"])
def test_missing_cells_of_a_frame_are_blank(kind: str) -> None:
    profile = {"columns": [{"name": "n"}, {"name": "t"}, {"name": "d"}]}
    counts = missingness(profile, frames()[kind])["columns"]  # type: ignore[arg-type]
    assert [counts[name]["blank"] for name in "ntd"] == [1, 1, 2]


@pytest.mark.parametrize("kind", ["pandas", "polars"])
def test_frame_is_inferred_like_the_table_of_its_cells(kind: str) -> None:
    found = {column["name"]: column for column in infer(frames()[kind])["columns"]}
    assert found["n"]["datatype"] == "integer"
    assert found["d"]["datatype"] == "date"
    assert infer({"d": ["2020-01-02", "2020-01-03", None, None]})["columns"][0]["datatype"] == "date"


def test_dates_with_a_time_stay_dates_with_a_time() -> None:
    stamps = pandas.DataFrame({"when": pandas.to_datetime(["2020-01-02 10:30", None])})
    assert infer(stamps)["columns"][0]["datatype"] == "datetime"
    assert (
        infer(pandas.DataFrame({"when": pandas.to_datetime(["2020-01-02", None])}))["columns"][0]["datatype"] == "date"
    )


def test_category_type_gives_the_level_and_the_observed_codes() -> None:
    kinds = pandas.CategoricalDtype(["low", "high"], ordered=True)
    frame = pandas.DataFrame({"a": pandas.Categorical(["low", "high", "low"], dtype=kinds), "b": ["x", "y", "z"]})
    found = infer(frame)["columns"]
    assert (found[0]["level"], found[0]["observed"]) == (
        "ordinal",
        [{"code": "low", "count": 2}, {"code": "high", "count": 1}],
    )
    assert "level" not in found[1]
    assert (
        infer(polars.DataFrame({"a": ["x", "y"]}, schema={"a": polars.Categorical}))["columns"][0]["level"]
        == "categorical"
    )


def test_report_accepts_a_frame() -> None:
    summary = report({"columns": [{"name": "t"}]}, frames()["pandas"])["summary"]
    assert (summary["present"], summary["blank"]) == (3, 1)


def test_library_does_not_import_pandas_or_polars() -> None:
    code = "import sys, linked_codebook; assert not {'pandas', 'polars', 'pyreadstat'} & set(sys.modules)"
    done = subprocess.run([sys.executable, "-I", "-c", code], check=False)  # noqa: S603
    assert done.returncode == 0


def test_pyreadstat_metadata_gives_the_profile_of_the_manual_conversion(tmp_path: Path) -> None:
    frame = pandas.DataFrame({"a": [1.0, -99.0, 9.0], "b": ["x", "y", "x"], "c": [1.0, 2.0, 1.0]})
    path = str(tmp_path / "t.sav")
    pyreadstat.write_sav(
        frame,
        path,
        column_labels=["Alpha", "Beta", "Gamma"],
        variable_value_labels={"c": {1: "one", 2: "two"}},
        missing_ranges={"a": [{"lo": -99, "hi": -99}, {"lo": 9, "hi": 9}]},
        variable_measure={"a": "scale", "b": "nominal", "c": "ordinal"},
    )
    _, meta = pyreadstat.read_sav(path, metadataonly=True, user_missing=True)
    profile = from_pyreadstat(meta)
    by_name = {column["name"]: column for column in profile["columns"]}
    assert by_name["a"]["level"] == "numerical"
    assert by_name["b"]["datatype"] == "string"
    assert by_name["c"]["values"] == [{"code": "1", "label": "one"}, {"code": "2", "label": "two"}]
    assert from_readstat([{"name": "a", "type": 5, "missingRanges": [{"lo": -99, "hi": -99}]}])["columns"][0][
        "missing_values"
    ] == ["-99"]


def test_spss_report_counts_discrete_float_codes_and_ranges(tmp_path: Path) -> None:
    path = tmp_path / "declared.sav"
    pyreadstat.write_sav(
        pandas.DataFrame({"q": [1.0, 97.0, 99.0]}),
        path,
        variable_value_labels={"q": {99: "Refused"}},
        missing_ranges={"q": [{"lo": 96, "hi": 98}, 99]},
    )
    data, meta = pyreadstat.read_sav(path, user_missing=True)
    found = report(from_pyreadstat(meta), data)
    assert found["columns"]["q"]["missingness"] == {"present": 1, "blank": 0, "declared": {"97": 1, "99": 1}}


def test_stata_report_preserves_labelled_and_unlabelled_tags(tmp_path: Path) -> None:
    path = tmp_path / "tagged.dta"
    pyreadstat.write_dta(
        pandas.DataFrame({"q": [1, "a", "z"]}),
        path,
        missing_user_values={"q": ["a", "z"]},
        variable_value_labels={"q": {1: "Yes", "a": "Refused"}},
    )
    data, meta = pyreadstat.read_dta(path, user_missing=True)
    profile = from_pyreadstat(meta)
    assert profile["columns"][0]["values"] == [
        {"code": "1", "label": "Yes"},
        {"code": ".a", "label": "Refused", "missing": True},
    ]
    assert profile["columns"][0]["missing_values"] == [".z"]
    found = report(profile, data)
    assert found["columns"]["q"]["missingness"] == {"present": 1, "blank": 0, "declared": {".a": 1, ".z": 1}}
