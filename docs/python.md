# Python

```bash
pip install linked-codebook
```

The package needs Python 3.11, has no dependencies, and also runs in [Pyodide](https://pyodide.org). It installs the command `linked-codebook` (see [Command line](cli.md)). The types of the data model are `TypedDict`s in `linked_codebook.types`.

<!-- api-imports: written by scripts/generate.py from the exports -->
```python
from linked_codebook import (
    build,
    canonical,
    conditions,
    evaluate_condition,
    from_pyreadstat,
    from_readstat,
    from_redcap,
    from_sssom,
    from_tables,
    infer,
    infer_column,
    infer_language,
    is_identifier_name,
    is_numeric,
    merge,
    missingness,
    observe,
    parse,
    parse_condition,
    report,
    run,
    table_warnings,
    to_frictionless,
    to_sssom,
    to_tables,
    unmatched_sssom,
    validate,
    Detector,
    Frame,
    Result,
    TABLE_SPEC,
)
```
<!-- /api-imports -->

<!-- api: written by scripts/generate.py from the docstrings -->
| Function | Description |
| --- | --- |
| `build(profile)` | Writes a profile as JSON-LD with the DSV ontology. |
| `canonical(value)` | JSON with sorted keys and two-space indentation, so that every implementation prints the same text. |
| `conditions(profile)` | The parsed `applies_when` of every column that has one, or the reason it could not be parsed. |
| `evaluate_condition(node, row, *, blank="value")` | Evaluates a condition tree for a row `{name: cell}`: True, False or None (unknown). `node` is a tree from `parse_condition`. `blank` says what a blank value is. With "value" (the default, as in REDCap) a blank is the empty value: it equals another blank and differs from anything else, so `[a] <> 1` is true when `a` is blank; only ordering a blank is unknown. With "unknown" (as in SQL) every comparison with a blank is unknown. |
| `from_pyreadstat(meta)` | Reads the metadata that `pyreadstat` returns for an SPSS, Stata or SAS file into a profile. `meta` is the second value of `read_sav`, `read_dta`, `read_sas7bdat` or `read_xport`. For `read_sav`, `read_dta` and `read_sas7bdat`, use `user_missing=True` to retain declared missing values. Use a full read to discover Stata or SAS7BDAT tags. SPSS ranges are available with `metadataonly=True`. `read_xport` supplies metadata without a `user_missing` option. `pyreadstat` is not imported. See `from_readstat` for the rules. |
| `from_readstat(variables)` | Reads the variables of a statistical file (SPSS, Stata or SAS) into a profile. `variables` is a list of dicts with the keys of ReadStat; see [section 15 of the specification](specification.md#15-statistical-files). Value labels do not make a list closed: SPSS and Stata allow codes without a label. |
| `from_redcap(text)` | Reads a REDCap data dictionary (CSV text) into a profile. |
| `from_sssom(text, profile)` | Reads SSSOM TSV text into a profile that holds only the mappings found in it. The profile has the columns and values of `profile` that the text maps. A subject is found by its IRI or else by the label of the column; rows with other subjects are dropped. |
| `from_tables(tables)` | Reads a profile from tables: sheet name to rows, the first row holding the headers. Cells may be text, numbers, booleans or `None`. Raises `ValueError`, naming the sheet and row, for a cell that does not fit its header or a row that refers to something that does not exist. |
| `infer(data, detect=None)` | Proposes a profile for a table `{name: [cells]}` or a data frame: the datatype and level of every column. Categorical columns also get their `observed` codes. With a `detect` function, text columns also get the `language` that `infer_language` finds. A column of a data frame that has a category type is `categorical` (`ordinal` if it is ordered), see `Frame`. |
| `infer_column(cells, name="", *, labelled=False, identifier=None, limits=None)` | Proposes the datatype and measurement level of one column, as `{"datatype": ..., "level": ...}`. `level` is left out when the column has none. `name` marks identifiers, `identifier` says whether the column is one, `labelled` counts value labels and `limits` replaces the limits on distinct values. |
| `infer_language(cells, detect)` | The language of a column of prose, as `{"language", "share", "cells"}`, or None. `detect` maps a text to a lower-case BCP 47 tag, or to None when it cannot tell. The result is None if the column is not mostly prose or the answers do not agree. Up to `sample` prose cells, evenly spaced, are given to `detect`; the most common answer wins, and counts only when it is the answer for `min_share` of the cells that were asked. A cell that the detector cannot place counts against the share; ties go to the smaller tag. See [section 7.1 of the specification](specification.md#71-language-of-a-text-column). |
| `is_identifier_name(name)` | Whether a column name marks an identifier: `id`, `row number`, `respno` or anything ending in `_id`. |
| `is_numeric(cell)` | True for a number, or for text that is a plain number. |
| `merge(base, incoming)` | Completes `base` with what `incoming` says. Columns, values and mappings are matched by name, code and concept. |
| `missingness(profile, data, *, blank="value")` | Counts, for each column of the profile that the data has, how its values divide. `data` is `{name: [cells]}` or a data frame, see `Frame`. `present` is a value; `declared` counts the codes that mean no value; `blank` is an empty cell, divided by the rule `applies_when` into `blank_not_applicable` (skipped by design), `blank_applicable` (missing although the question applied) and `blank_unknown` (the rule cannot be decided). `answered_not_applicable` counts values in rows where the rule says the question does not apply. The argument `blank` is how rules treat a blank, as in `evaluate_condition`. With "value" (the default, as in REDCap) a declared missing code is an ordinary value in a rule; with "unknown" it is a blank and makes the rule unknown. |
| `observe(cells)` | The codes of a column with how often each occurs, in order of first occurrence. Missing values are left out. |
| `parse(document, *, explicit=False)` | Reads DSV JSON-LD, nested or as a flat graph, into a profile. A variable IRI that is the one this library would write is left out, unless `explicit` is set. |
| `parse_condition(text)` | Parses a condition of skip logic (REDCap branching logic or a SQL `WHERE` subset) into a tree. Raises `ValueError` for text that is not one, or that uses what the language does not have. |
| `report(profile, data, *, blank="value")` | One report on the table: why values are missing, which codes are not allowed and how many links are approved. `data` is `{name: [cells]}` or a data frame, see `Frame`. For each column of the profile that the data has, `missingness` holds the counts that the function `missingness` gives, `mapping` says whether the column and its values have an approved link, a link that awaits a reviewer (`draft`) or none, and a closed column also has `invalid`, the values that are not among its codes. `summary` adds the columns up. The argument `blank` is as in `missingness`. |
| `run(args, texts)` | The command line as a function: runs a command on the texts of the files it names. It returns `(stdout, code)` and does no input or output itself. See [Command line](cli.md). |
| `TABLE_SPEC` | The sheets, headers and kinds of cells of the table format, as in `spec/table.yaml`. An application can use it to check the cells of a workbook before it hands them over. |
| `table_warnings(tables)` | What a reader of tables does not use or may have received changed. These are the sheets and headers `from_tables` does not know (among them the headers of the earlier workbook), dates, and numbers or booleans where a header takes text. |
| `to_frictionless(profile)` | Writes a profile as a Frictionless Table Schema. Slots of the dataset are kept in the extension property. |
| `to_sssom(profile)` | Writes the mappings of a profile as SSSOM TSV text. |
| `to_tables(profile)` | Writes a profile as tables. Observed counts are left out: they describe one copy of the data. |
| `unmatched_sssom(text, profile)` | The labels of the rows of an SSSOM text that match no column, value or match type of the profile. |
| `validate(document)` | Checks a profile against the model, or a JSON-LD document against the vocabularies. Returns a list of errors; it is empty if the document conforms. |
<!-- /api -->

Functions take and return plain dictionaries and lists and do not change their arguments.

## Types

The types of the data model (`Profile`, `Column`, `Value`, `Mapping`, …) are `TypedDict`s in `linked_codebook.types`, generated from `spec/profile.yaml` (see [Data model](data-model.md)). The package also exports two names for the arguments and results of the functions:

<!-- api-types: written by scripts/generate.py from the docstrings -->
| Name | Definition | Description |
| --- | --- | --- |
| `Detector` | `Callable[[str], str \| None]` | A language detector: a function from a text to a lower-case BCP 47 tag, or to None when it cannot tell. `infer` and `infer_language` take one. See [Language detectors](language.md). |
| `Frame` | `Any` | A pandas or Polars data frame. The functions that take one read it as `{name: [cells]}`; neither library is imported. A missing value (`None`, `NaN`, `pd.NA`, `NaT`) is a blank and a number of NumPy is a Python number. A date is written as `YYYY-MM-DD`, or as a date with time if a column has a time other than midnight. A pandas category column is `categorical` (`ordinal` if it is ordered) and a Polars `Categorical` or `Enum` is `categorical`, whatever the values. |
| `Result` | `NamedTuple(stdout: str, code: int)` | What `run` returns: the output text and the exit code. |
<!-- /api-types -->

## Data frames

`infer`, `missingness` and `report` take a pandas or Polars data frame in place of `{name: [cells]}`. The package imports neither library, so there is nothing to install.

```python
import pandas as pd
from linked_codebook import infer, report

frame = pd.read_csv("survey.csv")
profile = infer(frame)  # NaN, pd.NA and NaT are blank; a category column is categorical
print(report(profile, frame)["summary"])
```

## Language of text columns

`infer` takes a detector as a second argument and then adds `language` to the columns of prose. The package does not include a detector. [Language detectors](language.md) lists detectors that work and shows how to connect them.

```python
profile = infer(data, detect)  # detect: Detector
```

## Statistical files

`from_pyreadstat` reads the metadata that `pyreadstat` returns for an SPSS, Stata or SAS file. Use `user_missing=True` with `read_sav`, `read_dta` or `read_sas7bdat` to retain declared missing values. Read the full Stata or SAS7BDAT file to discover tags in the data. SPSS missing ranges are also available from a metadata-only read.

```python
import pyreadstat
from linked_codebook import from_pyreadstat

_, meta = pyreadstat.read_sav("survey.sav", metadataonly=True, user_missing=True)
profile = from_pyreadstat(meta)
```

For SAS transport files, pass the metadata returned by [`pyreadstat.read_xport`](https://ofajardo.github.io/pyreadstat_documentation/_build/html/index.html#pyreadstat.pyreadstat.read_xport) to `from_pyreadstat`. This reader has no `user_missing` option.

For example, Stata’s bare tag `a` becomes code `.a` in the profile. Pass the DataFrame from the same full read to `missingness` or `report` to count the tag under its codebook spelling. `from_readstat` takes the same variables as plain data, which is how the TypeScript package reads them (section 15 of the specification).
