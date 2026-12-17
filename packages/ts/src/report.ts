import { isBlank, type EvaluateOptions } from './condition.ts';
import type { Column, Mapping, Profile } from './generated/types.ts';
import { codeOf } from './infer.ts';
import { answersOf, columnReport, declaredCodes, isDeclared, rowsOf, type Data, type Declared } from './missingness.ts';

type Counts = Record<string, number>;
interface ColumnReport {
  missingness: Counts & { declared?: Counts };
  mapping: ColumnLinks;
  invalid?: Counts;
}
interface ColumnLinks {
  column: string;
  values?: Counts;
}

const LINKS = ['approved', 'draft', 'none'];

/** `approved` if a link has a reviewer, `draft` if there are only links without one, else `none`. */
function linkState(mappings: Mapping[] = []): string {
  if (mappings.some((mapping) => mapping.reviewer_id)) return 'approved';
  return mappings.length ? 'draft' : 'none';
}

const count = (items: string[], key: string): number => items.filter((item) => item === key).length;

/** The state of the links of a column, and of its values except the codes that mean no value. */
function mappingOf(column: Column): ColumnLinks {
  const values = (column.values ?? []).filter((value) => !value.missing);
  const states = values.map((value) => linkState(value.mappings));
  const found: ColumnLinks = { column: linkState(column.mappings) };
  if (values.length) {
    found.values = { total: values.length, ...Object.fromEntries(LINKS.map((state) => [state, count(states, state)])) };
  }
  return found;
}

/** The values of a closed column that are not among its codes, by code. Blanks and declared codes do not count. */
function invalidCodes(column: Column, rows: Record<string, unknown>[]): Counts {
  const allowed = new Set((column.values ?? []).map((value) => value.code));
  const declared: Declared = [declaredCodes(column), column];
  const found = new Map<string, number>();
  for (const cell of rows.map((row) => row[column.name])) {
    const code = codeOf(cell as string);
    if (isBlank(cell) || isDeclared(cell, declared) || allowed.has(code)) continue;
    found.set(code, (found.get(code) ?? 0) + 1);
  }
  return Object.fromEntries(found);
}

const total = (items: Counts[], key: string): number => items.reduce((sum, item) => sum + (item[key] ?? 0), 0);
const sumOf = (counts: Counts | undefined): number => Object.values(counts ?? {}).reduce((sum, n) => sum + n, 0);

/** The totals over all columns. The blanks of a column without a rule count as `blank_unknown`. */
function summaryOf(columns: ColumnReport[]): Record<string, unknown> {
  const counts = columns.map((column) => column.missingness);
  const decided = total(counts, 'blank_applicable') + total(counts, 'blank_not_applicable');
  const states = columns.map((column) => column.mapping.column);
  const values = columns.flatMap((column) => (column.mapping.values ? [column.mapping.values] : []));
  return {
    present: total(counts, 'present'),
    declared: counts.reduce((sum, item) => sum + sumOf(item.declared), 0),
    blank: total(counts, 'blank'),
    blank_not_applicable: total(counts, 'blank_not_applicable'),
    blank_applicable: total(counts, 'blank_applicable'),
    blank_unknown: total(counts, 'blank') - decided,
    invalid: columns.reduce((sum, column) => sum + sumOf(column.invalid), 0),
    mapping: {
      columns: Object.fromEntries(LINKS.map((state) => [state, count(states, state)])),
      values: Object.fromEntries(['total', ...LINKS].map((key) => [key, total(values, key)])),
    },
  };
}

/**
 * One report on the table: why values are missing, which codes are not allowed and how many links are approved.
 *
 * `data` is `{ name: cells }`. For each column of the profile that the data has, `missingness` holds the counts that
 * the function `missingness` gives, `mapping` says whether the column and its values have an approved link, a link that
 * awaits a reviewer (`draft`) or none, and a closed column also has `invalid`, the values that are not among its
 * codes. `summary` adds the columns up. `options` is as in `missingness`.
 */
export function report(profile: Profile, data: Data, options: EvaluateOptions = {}): Record<string, unknown> {
  const rows = rowsOf(data);
  const answers = (options.blank ?? 'value') === 'value' ? rows : answersOf(profile, rows);
  const columnOf = (column: Column): ColumnReport => ({
    missingness: columnReport(column, rows, answers, options) as ColumnReport['missingness'],
    mapping: mappingOf(column),
    ...(column.closed ? { invalid: invalidCodes(column, rows) } : {}),
  });
  const columns = profile.columns.filter((column) => Object.hasOwn(data, column.name));
  const reports = columns.map(columnOf);
  return {
    rows: rows.length,
    summary: summaryOf(reports),
    columns: Object.fromEntries(columns.map((column, index) => [column.name, reports[index]])),
  };
}
