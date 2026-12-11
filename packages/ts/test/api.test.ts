import assert from 'node:assert/strict';
import { test } from 'node:test';
import { vocabulary } from '../src/constants.ts';
import { readdirSync, readFileSync } from 'node:fs';
import {
  build,
  fromTables,
  inferColumn,
  merge,
  parse,
  report,
  tableWarnings,
  toTables,
  unmatchedSssom,
  validate,
  type Profile,
} from '../src/index.ts';

const profile: Profile = {
  title: 'Example',
  columns: [
    {
      name: 'sex',
      label: 'Sex',
      datatype: 'string',
      level: 'nominal',
      values: [
        { code: '1', label: 'Male' },
        { code: '9', label: 'Unknown', missing: true },
      ],
      closed: true,
    },
  ],
};

test('a profile survives being written as JSON-LD and read back', () => {
  assert.deepEqual(parse(build(profile)), profile);
});

test('a written profile uses only defined terms', () => {
  assert.deepEqual(validate(build(profile)), []);
});

test('merging into itself changes nothing', () => {
  assert.deepEqual(merge(profile, profile), profile);
});

test('value labels make a column categorical', () => {
  const codes = Array.from({ length: 60 }, (_unused, index) => index % 30);
  assert.equal(inferColumn(codes).level, 'numerical');
  assert.equal(inferColumn(codes, { labelled: true }).level, 'categorical');
});

test('identifier names are not categories', () => {
  assert.equal(inferColumn(['a', 'b', 'a', 'b', 'a', 'b'], { name: 'patient_id' }).level, undefined);
});

test('every term is in its vocabulary', () => {
  assert.deepEqual(vocabulary.unverified, []);
});

test('limits can be raised', () => {
  const codes = Array.from({ length: 120 }, (_unused, index) => index % 12);
  assert.equal(inferColumn(codes).level, 'numerical');
  assert.equal(inferColumn(codes, { limits: { number: 12 } }).level, 'categorical');
});

test('unmatched rows are listed', () => {
  const tsv =
    'subject_id\tsubject_label\tpredicate_id\tobject_id\nx:1\tnope\tskos:exactMatch\thttp://e/1\nx:2\tsex\tskos:exactMatch\thttp://e/2\n';
  assert.deepEqual(unmatchedSssom(tsv, profile), ['nope']);
});

test('a known identifier overrides the name', () => {
  const codes = [1, 2, 1, 2, 1, 2];
  assert.equal(inferColumn(codes, { name: 'id', identifier: false }).level, 'categorical');
  assert.equal(inferColumn(codes, { name: 'group', identifier: true }).level, 'numerical');
});

test('statistics survive JSON-LD', () => {
  const counted: Profile = { rows: 3, columns: [{ name: 'a', completeness: 0.5 }] };
  assert.deepEqual(parse(build(counted)), counted);
  assert.deepEqual(validate(counted), []);
  assert.notDeepEqual(validate({ rows: 1.5, columns: [] }), []);
});

test('explicit keeps the variable IRIs that the library would write', () => {
  const written = build({ identifier: 'urn:x:1', columns: [{ name: 'a' }] });
  assert.equal(parse(written).columns[0]?.variable, undefined);
  assert.equal(parse(written, { explicit: true }).columns[0]?.variable, 'urn:x:1#variable-a');
});

const tabled = JSON.parse(
  readFileSync(new URL('../../../conformance/to-tables/basic/in1.json', import.meta.url), 'utf8'),
) as Profile;

test('a profile survives being written as tables and read back', () => {
  assert.deepEqual(fromTables(toTables(tabled)), tabled);
  assert.deepEqual(tableWarnings(toTables(tabled)), []);
});

test('a table cell that does not fit is reported with its sheet, row and header', () => {
  const tables = {
    Columns: [
      ['name', 'minimum'],
      ['a', 'low'],
    ],
  };
  assert.throws(() => fromTables(tables), /Columns row 2, minimum: 'low' is not a number/);
  assert.throws(
    () =>
      fromTables({
        Columns: [['name'], ['a']],
        Values: [
          ['column', 'code'],
          ['b', '1'],
        ],
      }),
    /Values row 2/,
  );
});

test('no module declares a name that CommonJS needs (a function called require breaks a package compiled to CJS)', () => {
  const dir = new URL('../src/', import.meta.url);
  for (const file of readdirSync(dir).filter((name) => name.endsWith('.ts'))) {
    const source = readFileSync(new URL(file, dir), 'utf8');
    assert.doesNotMatch(
      source,
      /^(?:export )?(?:async )?(?:function|const|let|var|class)\s+(?:require|module|exports|__dirname|__filename)\b/m,
      file,
    );
  }
});

test('a date cell is reported and read as a day', () => {
  const tables = {
    Columns: [
      ['name', 'label'],
      ['a', new Date('2024-01-02T00:00:00Z')],
    ],
  };
  assert.deepEqual(tableWarnings(tables), ['Columns row 2, label: 2024-01-02 is a date; write it as text']);
  assert.equal(fromTables(tables).columns[0]?.label, '2024-01-02');
});

test('a column without a rule has blanks that the report cannot decide', () => {
  const found = report({ columns: [{ name: 'a' }] }, { a: ['x', '', null] }) as {
    summary: { blank_unknown: number };
    columns: Record<string, { missingness: unknown }>;
  };
  assert.equal(found.summary.blank_unknown, 2);
  assert.deepEqual(found.columns.a?.missingness, { present: 1, blank: 2 });
});

test('a closed column ignores blanks and declared codes, and an open one is not checked', () => {
  const profile: Profile = {
    columns: [
      { name: 'a', values: [{ code: '1' }] },
      { name: 'b', closed: true, missing_values: ['9'] },
    ],
  };
  const found = report(profile, { a: ['2'], b: ['1', '9', '', ' '] }) as {
    columns: Record<string, { invalid?: unknown }>;
  };
  assert.equal(found.columns.a && 'invalid' in found.columns.a, false);
  assert.deepEqual(found.columns.b?.invalid, { '1': 1 });
});
