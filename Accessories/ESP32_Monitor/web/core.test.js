// Tests for the Program Builder core. Run:  node core.test.js
// Each rule here was checked against Ed's firmware (GetGreekKeyDataFromSD / Program_FromFile).
'use strict';
const assert = require('assert');
const C = require('./core.js');

let n = 0;
const t = (name, fn) => { fn(); n++; console.log('ok', n, '-', name); };
const prog = (text, extra) => ({ settings: Object.assign({ filename: 'TEST.TXT', mode: 'radial', units: 'seg', axis: 'Z', length: 1, count: 12, patterns: 12 }, extra || {}), steps: C.parse(text).steps });
const errors = r => r.problems.filter(p => p.level === 'error');

t("Ed's manual example round-trips exactly", () => {
  const ed = ';Pattern 2a\nWS3\nWA2\nA2\nS-2\nA-1\nS1\nA-1\nS-2\nE\n';
  const r = C.emit(prog(ed));
  assert.strictEqual(r.text, ed);
  assert.strictEqual(errors(r).length, 0);
});

t('segment counts: WS = advance in S, WA = span in A when A returns', () => {
  const c = C.segmentCounts(C.parse('A3\nS3\nA-2\nS-2\nA-1\nS3\nE').steps);
  assert.strictEqual(c.wsFile, 4); assert.strictEqual(c.waFile, 3);
});

t('segment counts are never 0 (the firmware divides by them)', () => {
  const r = C.emit(prog('A2\nA-2\nE'));
  assert.ok(r.text.includes('WS1\n'));
});

t('every line ends with a newline and there are no blank lines', () => {
  const r = C.emit(prog(';x\nS1\nE'));
  assert.ok(!r.text.split('\n').slice(0, -1).includes(''));
  assert.ok(r.text.endsWith('E\n'));
});

t('blank lines in a file are removed on reading, with a note', () => {
  const p = C.parse('S1\n\nA1\nE\n');
  assert.strictEqual(p.steps.length, 2);
  assert.ok(p.notes.some(s => /blank/.test(s)));
});

t('lines after E are dropped, with a note', () => {
  const p = C.parse('S1\nE\nA5\n');
  assert.strictEqual(p.steps.length, 1);
  assert.ok(p.notes.some(s => /after E/.test(s)));
});

t('every command family reads and writes back unchanged', () => {
  const lines = ['NJ2', 'NT1', 'ND15', 'NN-1', 'FZ1', 'FD2.5', 'FF1', 'GH1', 'GD10', 'GR2', 'GG-1', 'VT0', 'VK2', 'VW6', 'VS10', 'VA1', 'VV1',
    'RN3', 'RD2', 'RS1', 'RA1.5', 'RR1', 'QA10', 'QB2', 'QC2', 'QD1', 'QQ1', 'KS0', 'KA1', 'JR12.5', 'LR8', 'TZ2S-1', 'TB1D-1', 'H0.5V-0.5',
    'P3', 'O1', 'I1', 'C90', 'Z-1', 'X2', 'B1', 'D-1'];
  const text = lines.join('\n') + '\nE\n';
  const p = C.parse(text);
  assert.ok(p.notes.length === 1 && /NT1/.test(p.notes[0]), 'only the NT reminder');
  assert.ok(!p.steps.some(s => s.kind === 'raw'), 'nothing fell back to raw');
  const out = C.emit({ settings: { filename: 'A.TXT' }, steps: p.steps }).text.trim().split('\n');
  assert.deepStrictEqual(out.filter(l => !/^W[SA]/.test(l)), lines.concat('E'));
});

t('page commands group into one card, and a run ends the card', () => {
  const p = C.parse('NJ1\nNT0\nND24\nNN1\nND12\nNN1\nE');
  assert.strictEqual(p.steps.length, 2);
  assert.deepStrictEqual(p.steps[0], { kind: 'index', id: '1', type: '0', size: 24, run: 1 });
  assert.deepStrictEqual(p.steps[1], { kind: 'index', size: 12, run: 1 });
});

t('Index type uses the firmware values: 0 = Divisions, 1 = Degrees', () => {
  const type = C.PAGES.index.fields.find(f => f.k === 'type');
  assert.deepStrictEqual(type.options.slice(1), [['0', 'Divisions'], ['1', 'Degrees']]);
  const p = C.parse('NT2\nE');   // the manual's value for Degrees is not valid
  assert.strictEqual(p.steps[0].kind, 'raw');
});

t('blank card fields are left out (page keeps its own setting)', () => {
  const r = C.emit({ settings: { filename: 'A.TXT' }, steps: [{ kind: 'sync', helix: '', dist: 5, revs: '', run: -1 }] });
  assert.strictEqual(r.text, 'GD5\nGG-1\nE\n');
});

t('unknown lines are kept as written and flagged', () => {
  const p = C.parse('M5\nE');
  assert.strictEqual(p.steps[0].kind, 'raw');
  const r = C.emit({ settings: { filename: 'A.TXT' }, steps: p.steps });
  assert.ok(r.problems.some(x => /isn't a command/.test(x.msg)));
});

t('H and T lines over the firmware buffer are errors', () => {
  const r = C.emit({ settings: { filename: 'A.TXT' }, steps: [{ kind: 'diag', h: 1.23456789, v: -9876.5432 }, { kind: 'two', p: 'Z', pv: 12345.6789, s: 'S', sv: -1234.5678 }] });
  assert.strictEqual(r.lines[2].text, 'H1.2346V-9876.5432');   // rounded to 4 places
  assert.ok(errors(r).some(e => /9 characters/.test(e.msg)));
});

t('comments: empty is an error, over 25 characters a warning', () => {
  const r = C.emit({ settings: { filename: 'A.TXT' }, steps: [{ kind: 'comment', text: '' }, { kind: 'comment', text: 'x'.repeat(26) }] });
  assert.ok(errors(r).some(e => /at least one character/.test(e.msg)));
  assert.ok(r.problems.some(e => e.level === 'warn' && /26 characters/.test(e.msg)));
});

t('8.3 file names', () => {
  for (const ok of ['KEY2A.TXT', 'A', 'ROSE_1.PRG']) assert.ok(C.validFilename(ok), ok);
  for (const bad of ['TOOLONGNAME.TXT', 'A.TEXT', 'MY KEY.TXT', '', 'A.B.C']) assert.ok(!C.validFilename(bad), bad);
});

t('line limit: over 2100 is an error, over 300 a warning', () => {
  const many = k => ({ settings: { filename: 'A.TXT' }, steps: Array.from({ length: k }, () => ({ kind: 'pause', v: 1 })) });
  assert.ok(errors(C.emit(many(2100))).length === 1);
  assert.ok(C.emit(many(400)).problems.some(p => /re-reads/.test(p.msg)));
});

t("Axial mode warns when the pattern doesn't advance in A", () => {
  const r = C.emit(prog(';x\nA1\nS1\nA-1\nS1\nE', { mode: 'axial' }));
  assert.ok(r.problems.some(p => /did you mean Radial/.test(p.msg)));
  assert.ok(!C.emit(prog(';x\nA1\nS1\nA-1\nS1\nE')).problems.some(p => /did you mean/.test(p.msg)));
});

t('preview: segments map to degrees using count per 360 and WS', () => {
  const tr = C.tracePhysical(prog('A2\nS-2\nA-1\nS1\nA-1\nS-2\nE', { count: 12, patterns: 1, length: 2 }));
  assert.strictEqual(tr.degPerSeg, 10);            // 360 / (12 * WS3)
  const end = tr.segs[tr.segs.length - 1];
  assert.strictEqual(end.a1, -30); assert.strictEqual(end.c1, 0);
  assert.strictEqual(Math.max(...tr.segs.map(s => s.c1)), 4);   // A2 * 2 mm
});

t('preview: axial mode swaps the axes', () => {
  const tr = C.tracePhysical(prog('S1\nA2\nS-1\nA2\nE', { mode: 'axial', count: 9, patterns: 1, length: 1 }));
  const end = tr.segs[tr.segs.length - 1];
  assert.strictEqual(end.a1, 360 / 9);   // A advances around the work: WA4 -> 10 deg per segment, 4 segments
  assert.strictEqual(end.c1, 0);
});

t('preview: index runs turn the spindle by the set size', () => {
  const tr = C.tracePhysical(prog('NJ1\nNT0\nND24\nNN1\nS0.0001\nE', { units: 'act', patterns: 1 }));
  assert.ok(Math.abs(tr.segs[0].a1 - 15) < 1e-9 && tr.segs[0].c1 === 0);   // the index itself is a 15-degree move
  assert.ok(Math.abs(tr.segs[1].a0 - 15) < 1e-9);
});

t('preview: a rose follows the firmware formula', () => {
  const tr = C.tracePhysical(prog('RN3\nRD1\nRS1\nRA2\nRR1\nE', { units: 'act', patterns: 1 }));
  const last = tr.segs[tr.segs.length - 1];
  assert.ok(Math.abs(last.a1 - 360) < 1e-9);
  assert.ok(Math.abs(last.c1) < 1e-9);                        // back to the top of the wave after whole revolutions
  assert.ok(Math.abs(Math.min(...tr.segs.map(s => s.c1)) + 2) < 1e-3);   // trough is one full amplitude below
});

t('every template is valid', () => {
  for (const tpl of C.TEMPLATES) assert.strictEqual(errors(C.emit(tpl.prog)).length, 0, tpl.name);
});

console.log(`\nAll ${n} tests passed.`);
