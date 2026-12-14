// ELFOS Program Builder - core logic (no DOM).
// Turns a list of friendly "steps" into an ELFOS Program file, reads files back into steps,
// checks them against the firmware's rules, and traces the cutter path for the preview.
// Everything here was checked against Ed's firmware (5Rose_C_Methods.ino: GetGreekKeyDataFromSD and
// Program_FromFile), not just the manual. Where they disagree the firmware wins; see NOTES below.
//
// NOTES (firmware behaviour the builder relies on)
//  - The file is the file: Radial/Axial and Segments/Actual are chosen on the Program page, not in the file.
//    In Axial mode the firmware swaps A<->S and H<->V, so "S" moves the axis and "A" turns the spindle.
//  - WS/WA are stored in an int, so they must be whole numbers.
//  - H and T lines are parsed through a 20-byte buffer: at most 19 characters after the letter.
//  - A blank line is a Bad Command. The file must end with E. At most 2100 lines are read.
//  - NT (Index type) is 0 = Divisions, 1 = Degrees (the manual's 1/2 is wrong: BY_DEGREES is 1).
//  - The firmware re-opens the file and reads from the top for every line, so long files run slowly.
(function (root) {
  'use strict';

  const MAX_LINES = 2100;
  const MAX_COMMENT = 25;
  const SLOW_LINES = 300;

  // ---- numbers -----------------------------------------------------------------------------------
  function fmt(n) {
    if (n === '' || n === null || n === undefined || !isFinite(+n)) return '0';
    let v = Math.round(+n * 10000) / 10000;
    if (Object.is(v, -0) || v === 0) return '0';
    return String(v);
  }
  const num = (v, d = 0) => (v === '' || v === null || v === undefined || !isFinite(+v)) ? d : +v;
  const blank = v => v === '' || v === null || v === undefined;

  // ---- step catalogue ----------------------------------------------------------------------------
  // Page cards: each field maps to one sub-command letter. A blank field means "leave the page as it is".
  const PAGES = {
    index: {
      letter: 'N', title: 'Index page', run: 'N',
      fields: [
        { k: 'id', sub: 'J', label: 'Index set', type: 'select', options: [['', 'as set'], ['1', '1'], ['2', '2'], ['3', '3'], ['4', '4'], ['5', '5']] },
        { k: 'type', sub: 'T', label: 'Type', type: 'select', options: [['', 'as set'], ['0', 'Divisions'], ['1', 'Degrees']] },
        { k: 'size', sub: 'D', label: 'Divisions / degrees', type: 'num' },
      ]
    },
    movepage: {
      letter: 'F', title: 'Move page', run: 'F',
      fields: [
        { k: 'axis', sub: '*', label: 'Axis', type: 'select', options: [['', 'as set'], ['Z', 'Z 1'], ['Y', 'Z 2'], ['X', 'X 1'], ['W', 'X 2'], ['B', 'M3 1'], ['A', 'M3 2'], ['M', 'M4 1'], ['L', 'M4 2']] },
        { k: 'dist', sub: 'D', label: 'Distance', type: 'num' },
      ]
    },
    sync: {
      letter: 'G', title: 'Sync page', run: 'G',
      fields: [
        { k: 'helix', sub: 'H', label: 'Helix', type: 'select', options: [['', 'as set'], ['0', 'Left hand'], ['1', 'Right hand']] },
        { k: 'dist', sub: 'D', label: 'Distance', type: 'num' },
        { k: 'revs', sub: 'R', label: 'Spindle revolutions', type: 'num' },
      ]
    },
    recip: {
      letter: 'V', title: 'Recip page', run: 'V',
      fields: [
        { k: 'ra', sub: 'T', label: 'Radial / Axial', type: 'select', options: [['', 'as set'], ['0', 'Radial'], ['1', 'Axial']] },
        { k: 'style', sub: 'K', label: 'Style', type: 'select', options: [['', 'as set'], ['1', 'V'], ['2', 'Sawtooth'], ['3', 'Square']] },
        { k: 'waves', sub: 'W', label: 'Waves', type: 'num' },
        { k: 'spindle', sub: 'S', label: 'Spindle (amplitude)', type: 'num' },
        { k: 'axisAmp', sub: 'A', label: 'Axis (amplitude)', type: 'num' },
      ]
    },
    rose: {
      letter: 'R', title: 'Rose page', run: 'R',
      fields: [
        { k: 'n', sub: 'N', label: 'n', type: 'num' },
        { k: 'd', sub: 'D', label: 'd', type: 'num' },
        { k: 'revs', sub: 'S', label: 'Spindle revolutions', type: 'num' },
        { k: 'amp', sub: 'A', label: 'Axis amplitude', type: 'num' },
      ]
    },
    multi: {
      letter: 'Q', title: 'MultiSync page', run: 'Q',
      // rows: [name, target, waves, dir, checked] sub-letters
      rows: [['X', 'A', 'B', 'C', 'D'], ['Z', 'E', 'F', 'G', 'H'], ['M3', 'I', 'J', 'K', 'L'], ['M4', 'M', 'N', 'O', 'P'], ['Spindle', 'S', 'T', 'U', 'V']],
      fields: []
    },
  };
  (function buildMultiFields() {
    for (const [name, t, w, d, c] of PAGES.multi.rows) {
      PAGES.multi.fields.push(   // in the manual's order: target, waves, direction, selected
        { k: name + 'target', sub: t, label: name + ' target', type: 'num', row: name, col: 'target' },
        { k: name + 'waves', sub: w, label: name + ' waves', type: 'num', row: name, col: 'waves' },
        { k: name + 'dir', sub: d, label: name + ' direction', type: 'select', options: [['', 'as set'], ['2', name === 'Spindle' ? 'CW' : 'Right / CW'], ['3', name === 'Spindle' ? 'CCW' : 'Left / CCW']], row: name, col: 'dir' },
        { k: name + 'on', sub: c, label: name + ' selected', type: 'select', options: [['', 'as set'], ['1', 'Yes'], ['0', 'No']], row: name, col: 'on' },
      );
    }
  })();
  const PAGE_BY_LETTER = {};
  for (const [kind, p] of Object.entries(PAGES)) PAGE_BY_LETTER[p.letter] = kind;

  const MOTOR_NAMES = { Z: 'Z axis', X: 'X axis', B: 'M3', C: 'Spindle (C)', D: 'M4', S: 'Spindle' };
  const ENABLE_NAMES = { S: 'Spindle', X: 'X axis', Z: 'Z axis', B: 'M3', D: 'M4', A: 'Program axis' };

  // ---- emit --------------------------------------------------------------------------------------
  // Pattern extent in file space (x = S, y = A), from the moves that make up the pattern.
  function patternExtent(steps) {
    let x = 0, y = 0, minX = 0, maxX = 0, minY = 0, maxY = 0, any = false;
    for (const s of steps) {
      let dx = 0, dy = 0;
      if (s.kind === 'move') { if (s.axis === 'S' || s.axis === 'C') dx = num(s.v); else if (s.axis === 'A') dy = num(s.v); else continue; }
      else if (s.kind === 'diag') { dx = num(s.v); dy = num(s.h); }
      else continue;
      any = true; x += dx; y += dy;
      minX = Math.min(minX, x); maxX = Math.max(maxX, x); minY = Math.min(minY, y); maxY = Math.max(maxY, y);
    }
    return { any, netX: x, netY: y, spanX: maxX - minX, spanY: maxY - minY, minX, maxX, minY, maxY };
  }

  // WS = how far one repeat advances in S (its span if it doesn't advance); WA likewise in A.
  function segmentCounts(steps) {
    const e = patternExtent(steps);
    const r = v => Math.round(v * 10000) / 10000;
    const ws = r(Math.abs(e.netX) > 1e-9 ? Math.abs(e.netX) : e.spanX);
    const wa = r(Math.abs(e.netY) > 1e-9 ? Math.abs(e.netY) : e.spanY);
    // What goes in the file: whole numbers, and never 0 (the firmware divides by them).
    return { any: e.any, ws, wa, wsFile: Math.max(1, Math.round(ws)), waFile: Math.max(1, Math.round(wa)), extent: e };
  }

  function stepLines(s) {
    switch (s.kind) {
      case 'comment': return [';' + (s.text || '')];
      case 'move': return [s.axis + fmt(s.v)];
      case 'diag': return ['H' + fmt(s.h) + 'V' + fmt(s.v)];
      case 'two': return ['T' + s.p + fmt(s.pv) + s.s + fmt(s.sv)];
      case 'cutter': return [(s.dir === 'I' ? 'I' : 'O') + fmt(s.v)];
      case 'pause': return ['P' + fmt(s.v)];
      case 'enable': return ['K' + s.m + (num(s.on) ? '1' : '0')];
      case 'radius': return [(s.m === 'L' ? 'LR' : 'JR') + fmt(s.v)];
      case 'raw': return [s.text || ''];
      default: {
        const p = PAGES[s.kind];
        if (!p) return [];
        const out = [];
        for (const f of p.fields) {
          if (blank(s[f.k])) continue;
          if (f.sub === '*') out.push(p.letter + s[f.k] + '1');
          else out.push(p.letter + f.sub + (f.type === 'num' ? fmt(s[f.k]) : s[f.k]));
        }
        if (!blank(s.run) && num(s.run) !== 0) out.push(p.letter + p.run + (num(s.run) < 0 ? '-1' : '1'));
        return out;
      }
    }
  }

  // Returns { text, lines:[{text, step}], problems:[{level, msg, step, line}], counts }
  function emit(prog) {
    const st = prog.settings || {};
    const steps = prog.steps || [];
    const lines = [];
    const problems = [];
    const add = (text, step) => lines.push({ text, step });
    const counts = segmentCounts(steps);

    // Leading comments stay at the top; the segment counts go straight after them.
    let i = 0;
    while (i < steps.length && steps[i].kind === 'comment') { add(stepLines(steps[i])[0], i); i++; }
    if (counts.any) {
      add('WS' + counts.wsFile, -1);
      add('WA' + counts.waFile, -1);
    }
    for (; i < steps.length; i++) for (const l of stepLines(steps[i])) { add(l, i); if (steps[i].kind === 'raw') lines[lines.length - 1].raw = true; }
    add('E', -1);

    checkLines(lines, problems);
    checkPattern(prog, counts, problems);
    if (!validFilename(st.filename)) problems.push({ level: 'error', msg: 'File name must be 8.3: up to 8 letters or digits, a dot, then up to 3 (e.g. KEY2A.TXT).', step: -1 });

    return { text: lines.map(l => l.text).join('\n') + '\n', lines, problems, counts };
  }

  function checkLines(lines, problems) {
    lines.forEach((l, n) => {
      const t = l.text, line = n + 1, step = l.step;
      if (t === '') problems.push({ level: 'error', msg: 'Blank line: the firmware treats it as a Bad Command.', step, line });
      if (t[0] === ';') {
        if (t.length < 2) problems.push({ level: 'error', msg: 'A comment needs at least one character after the ";".', step, line });
        if (t.length - 1 > MAX_COMMENT) problems.push({ level: 'warn', msg: `Comment is ${t.length - 1} characters; the Program page shows up to ${MAX_COMMENT}.`, step, line });
      }
      if ((t[0] === 'H' || t[0] === 'T') && t.length - (t[0] === 'T' ? 2 : 1) > 19) problems.push({ level: 'error', msg: 'Line too long for the firmware (19 characters after the command). Use fewer decimal places.', step, line });
      if (t[0] === 'T') {
        const m = /^T([BDSXZ])(-?[\d.]+)([BDSXZ])(-?[\d.]+)$/.exec(t);
        if (!m) problems.push({ level: 'error', msg: 'Two-motor move must look like TZ2S-1 (motors B, D, S, X or Z).', step, line });
        else if (m[1] === m[3]) problems.push({ level: 'warn', msg: 'Two-motor move uses the same motor twice.', step, line });
        else if (m[2].length > 9 || m[4].length > 9) problems.push({ level: 'error', msg: 'Two-motor move: each number must be 9 characters or fewer.', step, line });
      }
      if (t[0] === 'H' && !/^H-?[\d.]+V-?[\d.]+$/.test(t)) problems.push({ level: 'error', msg: 'Diagonal move must look like H1V-2.', step, line });
      if (t[0] === 'K' && !/^K[SXZBDA][01]$/.test(t)) problems.push({ level: 'error', msg: 'Enable/disable must be K plus S, X, Z, B, D or A, then 0 or 1.', step, line });
      if (l.raw && t !== '') problems.push({ level: 'warn', msg: `"${t}" is written as-is; the builder can't check it.`, step, line });
      if (t[0] !== ';' && t !== '' && !'ABCDEFGHIJKLNOPQRSTVWXZ'.includes(t[0])) problems.push({ level: 'error', msg: `"${t[0]}" isn't a command the firmware knows.`, step, line });
    });
    if (lines.length > MAX_LINES) problems.push({ level: 'error', msg: `${lines.length} lines: the firmware reads at most ${MAX_LINES}.`, step: -1 });
    else if (lines.length > SLOW_LINES) problems.push({ level: 'warn', msg: `${lines.length} lines. The firmware re-reads the file from the top for every line, so it will pause between moves.`, step: -1 });
  }

  function checkPattern(prog, counts, problems) {
    const st = prog.settings || {};
    if (!counts.any) return;
    const seg = st.units !== 'act';
    const axial = st.mode === 'axial';
    const e = counts.extent;
    const along = axial ? e.netY : e.netX, alongName = axial ? 'A' : 'S';
    const across = axial ? e.netX : e.netY, acrossName = axial ? 'S' : 'A';
    if (seg && Math.abs(along) < 1e-9)
      problems.push({ level: 'warn', msg: `In ${axial ? 'Axial' : 'Radial'} mode the pattern repeats around the work in ${alongName}, but this pattern doesn't advance in ${alongName}: every repeat will cut over the first.` + (Math.abs(across) > 1e-9 ? ` (It does advance in ${acrossName}: did you mean ${axial ? 'Radial' : 'Axial'}?)` : ''), step: -1 });
    if (Math.abs(across) > 1e-9)
      problems.push({ level: 'warn', msg: `Each repeat ends ${fmt(Math.abs(across))} ${acrossName} ${across > 0 ? 'above' : 'below'} where it started, so the pattern climbs as a spiral. Fine if that's intended.`, step: -1 });
    const w = axial ? counts.wa : counts.ws, wName = axial ? 'WA' : 'WS';
    if (seg && Math.abs(w - Math.round(w)) > 1e-6)
      problems.push({ level: 'warn', msg: `${wName} must be a whole number but the pattern advances ${fmt(w)}. The file says ${wName}${Math.max(1, Math.round(w))}, so repeats won't line up exactly.`, step: -1 });
  }

  function validFilename(n) {
    return typeof n === 'string' && /^[A-Za-z0-9_\-~!#$%&'(){}^@`]{1,8}(\.[A-Za-z0-9_\-~!#$%&'(){}^@`]{1,3})?$/.test(n);
  }

  // ---- parse -------------------------------------------------------------------------------------
  // Returns { steps, notes:[string], fileCounts:{ws,wa} }
  function parse(text) {
    const notes = [];
    const raw = String(text).replace(/\r/g, '').split('\n');
    const steps = [];
    const fileCounts = {};
    let ended = false;
    for (let n = 0; n < raw.length; n++) {
      const t = raw[n];
      if (ended) { if (t.trim()) notes.push(`Line ${n + 1} is after E; the firmware ignores it, so it was left out.`); continue; }
      if (t === '') { if (n < raw.length - 1) notes.push(`Line ${n + 1} was blank (a Bad Command for the firmware) and was removed.`); continue; }
      const c = t[0], rest = t.slice(1);
      const numRe = /^-?(\d+\.?\d*|\.\d+)$/;
      if (c === ';') { steps.push({ kind: 'comment', text: rest }); continue; }
      if (c === 'E' || c === 'e') { ended = true; continue; }
      if (c === 'W' && 'SABD'.includes(t[1])) {
        if (t[1] === 'S' || t[1] === 'A') { fileCounts[t[1] === 'S' ? 'ws' : 'wa'] = +t.slice(2); continue; }
        steps.push({ kind: 'raw', text: t }); continue;
      }
      if ('ASCZXBD'.includes(c) && numRe.test(rest)) { steps.push({ kind: 'move', axis: c, v: +rest }); continue; }
      if ((c === 'I' || c === 'O') && numRe.test(rest)) { steps.push({ kind: 'cutter', dir: c, v: +rest }); continue; }
      if (c === 'P' && numRe.test(rest)) { steps.push({ kind: 'pause', v: +rest }); continue; }
      let m;
      if (c === 'H' && (m = /^H(-?[\d.]+)V(-?[\d.]+)$/.exec(t))) { steps.push({ kind: 'diag', h: +m[1], v: +m[2] }); continue; }
      if (c === 'T' && (m = /^T([BDSXZ])(-?[\d.]+)([BDSXZ])(-?[\d.]+)$/.exec(t))) { steps.push({ kind: 'two', p: m[1], pv: +m[2], s: m[3], sv: +m[4] }); continue; }
      if (c === 'K' && (m = /^K([SXZBDA])(-?[\d.]+)$/.exec(t))) { steps.push({ kind: 'enable', m: m[1], on: +m[2] ? 1 : 0 }); continue; }
      if ((c === 'J' || c === 'L') && t[1] === 'R' && numRe.test(t.slice(2))) { steps.push({ kind: 'radius', m: c, v: +t.slice(2) }); continue; }
      if (PAGE_BY_LETTER[c]) {
        const kind = PAGE_BY_LETTER[c], p = PAGES[kind], sub = t[1], val = t.slice(2);
        if (c === 'N' && sub === 'T') notes.push(`Line ${n + 1} "${t}": the firmware reads NT0 as Divisions and NT1 as Degrees. Ed's manual says 1 and 2, so check this is what you meant.`);
        let card = steps[steps.length - 1];
        const fresh = !card || card.kind !== kind || !blank(card.run);
        if (sub === p.run && numRe.test(val || '1')) {
          if (fresh) { card = { kind }; steps.push(card); }
          card.run = num(val, 1) < 0 ? -1 : 1; continue;
        }
        let f = p.fields.find(f => f.sub === sub);
        if (kind === 'movepage' && !f && 'ZYXWBAML'.includes(sub)) f = p.fields[0];
        if (f) {
          const value = f.sub === '*' ? sub : (f.type === 'num' ? (numRe.test(val) ? +val : null) : String(num(val)));
          if (value !== null && (f.type !== 'select' || f.options.some(o => o[0] === value))) {
            if (fresh || !blank(card[f.k])) { card = { kind }; steps.push(card); }
            card[f.k] = value; continue;
          }
        }
      }
      steps.push({ kind: 'raw', text: t });
      notes.push(`Line ${n + 1} "${t}" isn't something the builder understands; it was kept as written.`);
    }
    if (!ended) notes.push('The file had no E line. The builder adds it.');
    const c = segmentCounts(steps);
    if (c.any) {
      if ('ws' in fileCounts && fileCounts.ws !== c.wsFile) notes.push(`The file said WS${fileCounts.ws}; from its moves the builder works out WS${c.wsFile}.`);
      if ('wa' in fileCounts && fileCounts.wa !== c.waFile) notes.push(`The file said WA${fileCounts.wa}; from its moves the builder works out WA${c.waFile}.`);
    }
    return { steps, notes, fileCounts };
  }

  // ---- trace -------------------------------------------------------------------------------------
  // File-space path (x = S, y = A) of the pattern moves only: what the Draw grid shows.
  function traceFile(steps) {
    let x = 0, y = 0;
    const segs = [];
    steps.forEach((s, i) => {
      let dx = 0, dy = 0;
      if (s.kind === 'move') { if (s.axis === 'S' || s.axis === 'C') dx = num(s.v); else if (s.axis === 'A') dy = num(s.v); else return; }
      else if (s.kind === 'diag') { dx = num(s.v); dy = num(s.h); }
      else return;
      segs.push({ x0: x, y0: y, x1: x + dx, y1: y + dy, step: i });
      x += dx; y += dy;
    });
    return { segs, x, y };
  }

  // Physical path for the preview: a = degrees around the work, c = mm across (along the axis
  // for a cylinder, out from the centre for a face). Repeats the file `patterns` times, as the
  // firmware does, each repeat starting where the last ended.
  function tracePhysical(prog) {
    const st = prog.settings || {};
    const steps = prog.steps || [];
    const axial = st.mode === 'axial', seg = st.units !== 'act';
    const counts = segmentCounts(steps);
    const per360 = Math.max(1, num(st.count, 12));
    const w = Math.max(1, Math.round(axial ? counts.wa : counts.ws) || 1);
    const degPerSeg = seg ? 360 / (per360 * w) : 1;
    const len = seg ? num(st.length, 1) : 1;
    const active = st.axis || 'Z';
    // Convert a file-space move (dS, dA) into (degrees, mm).
    const fileToPhys = (dS, dA) => axial ? [dA * degPerSeg, dS * len] : [dS * degPerSeg, dA * len];
    const passes = Math.max(1, Math.min(400, Math.round(num(st.patterns, per360))));
    const segs = [], marks = [];
    let a = 0, c = 0, pen = true, indexSize = null, indexType = null;
    const rose = { n: null, d: null, revs: null, amp: null };
    let unknownRuns = false;
    for (let p = 0; p < passes; p++) {
      steps.forEach((s, i) => {
        let d = null;
        switch (s.kind) {
          case 'move':
            if (s.axis === 'S' || s.axis === 'C') d = fileToPhys(num(s.v), 0);
            else if (s.axis === 'A') d = fileToPhys(0, num(s.v));
            else if (s.axis === active) d = [0, num(s.v) * len];
            else if (p === 0) marks.push({ a, c, step: i, label: s.axis });
            break;
          case 'diag': d = fileToPhys(num(s.v), num(s.h)); break;
          case 'two': {
            let da = 0, dc = 0, ok = false;
            for (const [m, v] of [[s.p, num(s.pv)], [s.s, num(s.sv)]]) {
              if (m === 'S') { da += v * degPerSeg; ok = true; } else if (m === active) { dc += v * len; ok = true; }
            }
            if (ok) d = [da, dc]; else if (p === 0) marks.push({ a, c, step: i, label: 'T' });
            break;
          }
          case 'cutter': pen = s.dir === 'I'; if (p === 0) marks.push({ a, c, step: i, label: s.dir === 'I' ? 'In' : 'Out' }); break;
          case 'pause': if (p === 0) marks.push({ a, c, step: i, label: 'P' }); break;
          case 'index':
            if (!blank(s.type)) indexType = num(s.type);
            if (!blank(s.size)) indexSize = num(s.size);
            if (!blank(s.run) && num(s.run) !== 0) {
              if (indexSize && indexType !== null) {
                // The spindle turns with the cutter where it is: if it's still in the work, this cuts an arc.
                const deg = (indexType === 1 ? indexSize : 360 / indexSize) * (num(s.run) < 0 ? -1 : 1);
                segs.push({ a0: a, c0: c, a1: a + deg, c1: c, step: i, pen, pass: p });
                a += deg;
              } else unknownRuns = true;
            }
            if (p === 0) marks.push({ a, c, step: i, label: 'N' });
            break;
          case 'rose':
            for (const k of ['n', 'd', 'revs', 'amp']) if (!blank(s[k])) rose[k] = num(s[k]);
            if (p === 0) marks.push({ a, c, step: i, label: 'R' });
            if (!blank(s.run) && num(s.run) !== 0) {
              // Firmware (SlideFunc_Axis): axis = amp/2 * cos(n/d * spindle angle), starting at the top of the wave.
              if (rose.n && rose.d && rose.revs && rose.amp !== null) {
                const dir = num(s.run) < 0 ? -1 : 1, k = rose.n / rose.d, half = rose.amp / 2;
                const total = rose.revs * 360, n = Math.max(8, Math.min(4000, Math.ceil(total / 3)));
                const a0 = a, c0 = c;
                let pa = a, pc = c;
                for (let j = 1; j <= n; j++) {
                  const th = total * j / n;
                  const na = a0 + dir * th, nc = c0 + dir * half * (Math.cos(k * th * Math.PI / 180) - 1);
                  segs.push({ a0: pa, c0: pc, a1: na, c1: nc, step: i, pen, pass: p });
                  pa = na; pc = nc;
                }
                a = pa; c = pc;
              } else unknownRuns = true;
            }
            break;
          default:
            if (PAGES[s.kind] && !blank(s.run) && num(s.run) !== 0) unknownRuns = true;
            if (p === 0 && s.kind !== 'comment') marks.push({ a, c, step: i, label: (PAGES[s.kind] || {}).letter || s.kind[0].toUpperCase() });
        }
        if (d) {
          segs.push({ a0: a, c0: c, a1: a + d[0], c1: c + d[1], step: i, pen, pass: p });
          a += d[0]; c += d[1];
        }
      });
    }
    return { segs, marks, degPerSeg, len, passes, unknownRuns, unknownIndex: unknownRuns };
  }

  // ---- describe (for the step list) --------------------------------------------------------------
  function describe(s, st) {
    const axial = (st || {}).mode === 'axial';
    const sp = axial ? 'axis' : 'spindle', ax = axial ? 'spindle' : 'axis';
    const sg = v => (num(v) < 0 ? '−' : '+') + fmt(Math.abs(num(v)));
    switch (s.kind) {
      case 'comment': return 'Comment';
      case 'move':
        if (s.axis === 'S') return `S ${sg(s.v)} (${sp})`;
        if (s.axis === 'A') return `A ${sg(s.v)} (${ax})`;
        return `${MOTOR_NAMES[s.axis] || s.axis} ${sg(s.v)}`;
      case 'diag': return `Diagonal: A ${sg(s.h)}, S ${sg(s.v)}`;
      case 'two': return `Two motors: ${MOTOR_NAMES[s.p] || s.p} ${sg(s.pv)} with ${MOTOR_NAMES[s.s] || s.s} ${sg(s.sv)}`;
      case 'cutter': return s.dir === 'I' ? `Cutter in ${fmt(s.v)}` : `Cutter out ${fmt(s.v)}`;
      case 'pause': return `Pause ${fmt(s.v)} s`;
      case 'enable': return `${num(s.on) ? 'Enable' : 'Disable'} ${ENABLE_NAMES[s.m] || s.m}`;
      case 'radius': return `${s.m === 'L' ? 'M4' : 'M3'} radius ${fmt(s.v)}`;
      case 'raw': return 'As written';
      default: {
        const p = PAGES[s.kind];
        if (!p) return s.kind;
        const run = blank(s.run) || num(s.run) === 0 ? 'settings only' : (num(s.run) < 0 ? 'run −' : 'run +');
        return `${p.title}: ${run}`;
      }
    }
  }

  // ---- templates ---------------------------------------------------------------------------------
  const base = (filename, extra) => Object.assign({ filename, mode: 'radial', units: 'seg', axis: 'Z', length: 2, count: 12, patterns: 12, view: 'cyl' }, extra || {});
  const TEMPLATES = [
    { name: 'Blank', prog: { settings: base('NEW.TXT'), steps: [{ kind: 'comment', text: 'New pattern' }] } },
    {
      name: "Ed's pattern 2a (from the manual)",
      prog: { settings: base('KEY2A.TXT'), steps: parse(';Pattern 2a\nWS3\nWA2\nA2\nS-2\nA-1\nS1\nA-1\nS-2\nE\n').steps }
    },
    {
      name: 'Square wave',
      prog: { settings: base('SQUARE.TXT', { count: 18, patterns: 18 }), steps: parse(';Square wave\nA1\nS1\nA-1\nS1\nE\n').steps }
    },
    {
      name: 'Deep hook (three levels)',
      prog: { settings: base('HOOK3.TXT', { count: 9, patterns: 9 }), steps: parse(';Deep hook\nA3\nS3\nA-2\nS-2\nA-1\nS3\nE\n').steps }
    },
    {
      name: 'Zigzag (diagonal moves)',
      prog: { settings: base('ZIGZAG.TXT', { count: 16, patterns: 16 }), steps: parse(';Zigzag\nH1V1\nH-1V1\nE\n').steps }
    },
    {
      name: 'Rose, then index (page commands)',
      prog: {
        settings: base('ROSEIDX.TXT', { units: 'act', count: 24, patterns: 24, view: 'face' }),
        steps: parse(';Rose then index 15 deg\n;Check values first\nRN3\nRD1\nRS1\nRA1\nRR1\nO1\nNJ1\nNT1\nND15\nNN1\nI1\nE\n').steps
      }
    },
  ];

  const Core = { fmt, num, blank, emit, parse, traceFile, tracePhysical, segmentCounts, describe, validFilename, stepLines, PAGES, MOTOR_NAMES, ENABLE_NAMES, TEMPLATES, MAX_COMMENT };
  if (typeof module !== 'undefined' && module.exports) module.exports = Core;
  else root.Core = Core;
})(typeof window !== 'undefined' ? window : this);
