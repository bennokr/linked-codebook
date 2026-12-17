# Changelog

## Unreleased

- New command `report` (`report` in both libraries, section 14.1): one report on a table with the `missingness` of each column, the values of a closed column that are not among its codes (`invalid`), and how many columns and values have an approved mapping, with totals. A blank in a column without `applies_when` is reported as unknown and not as missing.
- Python only: `infer`, `missingness` and `report` take a pandas or Polars data frame in place of `{name: [cells]}` (type `Frame`). `NaN`, `pd.NA`, `NaT` and `None` are blank, NumPy numbers become Python numbers, dates become `YYYY-MM-DD` (or a date with time if a column has a time other than midnight), and a category column is `categorical` (`ordinal` if ordered) with its `observed` codes. The package imports neither pandas nor Polars, so there is no new dependency.
- Python only: `from_pyreadstat(meta)` reads the metadata that `pyreadstat` returns, in place of the 15 lines that the Python page showed. Full reads preserve Stata tagged missing values and their labels. The report counts bare tags and whole-number SPSS missing values under their codebook spelling.
- The statement budgets rise by the report and the adapters (Python 1110 to 1209, TypeScript 988 to 1040).

## 0.12.0

- `check-tables`, `tableWarnings` and `table_warnings` also report cells that a spreadsheet may have changed: a date anywhere, and a number or boolean where a header takes text (section 12). Applications that checked this themselves can drop their own code.
- A date cell given to `from-tables` as a date object is read as `YYYY-MM-DD`.
- The statement budgets rise by these checks (Python 1086 to 1110, TypeScript 972 to 988).

## 0.11.0

- The packages are published on PyPI and npm (`pip install linked-codebook`, `npm install linked-codebook`) from a tag, by the Release workflow, with the same files that `releases/` keeps for pinning by checksum. npm packages carry provenance.
- The JSON-LD context is published as a file for each version (`context-<version>.jsonld`, immutable once released) and for the current sources (`context.jsonld`), next to the test page. `build` still embeds it.
- The documentation is a [VitePress](https://vitepress.dev) site at `/docs/` of the test page. New page: [Language detectors](language.md) (which detector to use with `infer`, and snippets). The TypeScript and Python pages list every exported type and name (`Cell`, `Condition`, `Data`, `Detector`, `EvaluateOptions`, `FoundLanguage`, `Inferred`, `Options`, `Result`, `StatVariable`, `Tables`). The README shows the commands by task and mentions REDCap, tables, conditions, missingness and language. The rationale drops the comparison of earlier projects and gains the language protocol and visions.
- The keys that no vocabulary defined (`missingRange`, `codeBookClosed`, `appliesWhen`, `minimumValue`, `maximumValue`, `columnGroup`, `columnFormat`, `identifying`) now have IRIs, so they stay in the RDF when the document is loaded as JSON-LD. Before, JSON-LD dropped them: skip rules, missing ranges and limits could not be queried. `minimumValue`, `maximumValue` and the `low` and `high` of a missing range are `csvw:minInclusive` and `csvw:maxInclusive` (CSVW puts these facets on a datatype description; here they sit on the column, as `csvw:datatype` already does), and `columnFormat` is `csvw:format`. `appliesWhen`, `codeBookClosed`, `columnGroup`, `identifying` and `missingRange` are slots of this project's own data model, `lc:applies_when`, `lc:closed`, `lc:group`, `lc:identifying` and `lc:missing_range` (`lc` is `https://bennokr.github.io/linked-codebook/profile#`, the namespace of `spec/profile.yaml`, which the test page now serves as `profile.yaml`). `make pin` checks the slots against the model and the others against their vocabularies.
- The prefix of the DSV ontology in the context and the documents is now `dsvo`, because `dsv` is also the preferred prefix of the Data Specification Vocabulary (`https://w3id.org/dsv#`). The IRIs are the same.
- A float `NaN` is blank in conditions and in `missingness` (a data frame holds a missing number as `NaN`). JSON cannot contain `NaN`, so the TypeScript library and the conformance cases are unchanged.

## 0.10.0

- Added the slot `language` (language of the text in a free-text column, a lower-case BCP 47 tag; JSON-LD `dct:language`). Validation checks the tag against the pattern in the model; the validators of both libraries now apply a `pattern` rule.
- Added language detection as a protocol that leaves the detector to the application: `infer_language` / `inferLanguage` take a function from a text to a language tag and decide when it is asked and when its answers are accepted (section 7.1 of the specification, limits in `spec/language.yaml`, cases in `spec/cases/language.json`, run by both libraries). `infer` takes an optional detector and then adds `language` to text columns.
- Added `is_identifier_name` / `isIdentifierName`: the identifier-name test of the inference rule, so applications can drop their own copies.
- The statement budgets rise by the language protocol and the pattern check (Python 1060 to 1086, TypeScript 948 to 972).

## 0.9.0

- Added the slots `format` (how dates or numbers are written, in the notation of the source; Frictionless `format`), `minimum` and `maximum` (limits of a numeric column), `group` (the form of a REDCap field, or any named group of columns) and `identifying` (true if the values identify a person or a record). JSON-LD keys `minimumValue`, `maximumValue`, `columnGroup`, `identifying`; Frictionless `constraints.minimum` and `maximum`; `group` and `identifying` in `x-linked-codebook`.
- `from-redcap` reads Form Name (`group`), Identifier? (`identifying`) and numeric Text Validation Min and Max.
- Added tables: `from-tables`, `to-tables` and `check-tables`, with `fromTables`, `toTables`, `tableWarnings` and the Python equivalents. A set of sheets (Columns, Values, Mappings, Dataset) is read and written with the headers of the model. `closed` is only on `Columns`; missing codes only on `Values`. Workbook files are opened by the application; see section 12 of the specification.
- `from-redcap` reads CSV as Python's `csv` module does (a quote inside an unquoted field is text; text after a closing quote continues the field). The TypeScript reader used to reject a PhenX dictionary that Python read; with the change, both libraries print identical output for all 985 PhenX REDCap dictionaries (35,541 columns).
- Conditions are evaluated as REDCap does by default (`blank: value`): a blank is the empty value, so `[a] <> 1` is true when `a` is blank. `blank: unknown` gives the SQL reading (every comparison with a blank is unknown). The REDCap behaviour follows university guides and a community knowledge base. REDCap's own documentation was not consulted.
- Fixed: the tables module had a function called `require`, which broke the package when a tool compiled it to CommonJS (ts-jest did). A test now guards against it.
- Added conditions: `parse-condition` and `conditions` (`parse_condition`, `parseCondition`, `evaluate_condition`, `evaluateCondition`). One syntax reads REDCap branching logic and a subset of SQL `WHERE` into a JsonLogic-shaped tree and evaluates it in three values (true, false, unknown). 2,649 of the 2,650 different rules of the PhenX REDCap dictionaries parse, identically in both libraries.
- Added `missingness`: for a profile and data, how values divide into present values, declared missing codes and blanks, and the blanks into skipped by design, missing although applicable, and unknown.
- Added `from-readstat`: the variables of an SPSS, Stata or SAS file (as ReadStat-based readers deliver them) become columns, with variable and value labels, measure, format, and user-defined and extended missing values.
- The statement budgets rise by the size of the tables module (Python 563 to 1060, TypeScript 499 to 948; conditions, missingness and statistical files are about 300 statements in each library).

## 0.8.0

- Added the command `from-redcap`, `fromRedcap` and `from_redcap`: a REDCap data dictionary (CSV) becomes a profile. Dropdown, radio, yes/no, true/false and checkbox fields get closed value lists; text validation types give datatypes; the rules are in `spec/redcap.yaml`.
- Added the slot `applies_when`: the condition under which a column has a value, as the source writes it (REDCap branching logic). Written to JSON-LD as `appliesWhen`.

## 0.7.0

- Added the slot `source`: the IRI of a web page that documents the column. It is written as `dct:source` on the variable concept, and read from there or from the column property.
- For ordinal columns, the code concepts carry `schema:position`, and readers order the codes by it, because RDF has no order. Closed ordinal lists also set the Frictionless `categoriesOrdered`.

## 0.6.2

- Validation of JSON-LD skips keys whose term is null or a keyword such as `@nest`, as JSON-LD does, instead of failing.

## 0.6.1

- Python: `rows` read from JSON-LD is an integer, not a float.

## 0.6.0

- Added the slot `closed`: the values of a column are all the codes it may hold. Only closed lists become Frictionless `categories`; written to JSON-LD as `codeBookClosed`.
- Added the slot `observed`: codes found in the data with their counts, separate from the declared `values`. `infer` fills it for categorical columns, and `observe` computes it for one column.
- Validation reports observed codes outside a closed list.

## 0.5.0

- Added the option `explicit` of reading, which keeps variable IRIs that the library would write itself.

## 0.4.0

- Added the slots `rows` and `completeness`, which are written as DSV summary statistics.
- Integers are checked in profiles.

## 0.3.1

- Times may end in ` UTC`.

## 0.3.0

- Added the option `identifier` of the inference.

## 0.2.1

- Rows of SSSOM files are also matched to columns by the end of the subject IRI.

## 0.2.0

- Added the Frictionless Table Schema projection and the command `to-frictionless`.
- Added the option `limits` of the inference, `unmatchedSssom` and `isNumeric`.
- Written documents no longer contain empty objects.

## 0.1.0

First version of the specification, the TypeScript library, the Python library, the conformance suite and the test page.
