// ELFOS Program Builder - user interface. Needs Core (core.js).
(function () {
  'use strict';
  const C = window.Core;
  const $ = id => document.getElementById(id);
  const esc = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  const clone = o => JSON.parse(JSON.stringify(o));

  // ---- storage (may be unavailable: private mode, some embedded views) ----------------------------
  const store = {
    get(k, d) { try { const v = localStorage.getItem(k); return v ? JSON.parse(v) : d; } catch (e) { return d; } },
    set(k, v) { try { localStorage.setItem(k, JSON.stringify(v)); return true; } catch (e) { return false; } },
  };
  const KEY_CUR = 'elfos-builder-current', KEY_LIB = 'elfos-builder-library';

  // ---- state -------------------------------------------------------------------------------------
  let prog = store.get(KEY_CUR, null) || clone(C.TEMPLATES[1].prog);
  let sel = -1;              // selected step index
  let grid = 1;              // draw grid step
  let tab = 'draw';
  const undoStack = [];
  let lastEmit = null;

  function snapshot() {
    const s = JSON.stringify(prog);
    if (undoStack[undoStack.length - 1] !== s) { undoStack.push(s); if (undoStack.length > 80) undoStack.shift(); }
    $('bUndo').disabled = $('dUndo').disabled = false;
  }
  function undo() {
    if (!undoStack.length) return;
    let s = undoStack.pop();
    if (s === JSON.stringify(prog) && undoStack.length) s = undoStack.pop();
    prog = JSON.parse(s);
    if (sel >= prog.steps.length) sel = -1;
    renderAll();
    $('bUndo').disabled = $('dUndo').disabled = !undoStack.length;
  }

  let saveTimer = 0;
  function changed(structural) {
    if (structural) renderSteps();
    renderSettingsSummary();
    renderScale();
    renderFile();
    drawGrid();
    renderPreview(true);
    clearTimeout(saveTimer);
    saveTimer = setTimeout(() => store.set(KEY_CUR, prog), 300);
  }
  function renderAll() { renderSettings(); changed(true); }

  function toast(msg) {
    const t = $('toast'); t.textContent = msg; t.style.display = 'block';
    clearTimeout(toast.t); toast.t = setTimeout(() => t.style.display = 'none', 2600);
  }

  // ---- settings ----------------------------------------------------------------------------------
  function segButtons(id, get, set) {
    const box = $(id);
    box.addEventListener('click', e => {
      const b = e.target.closest('button'); if (!b) return;
      set(b.dataset.v);
      [...box.children].forEach(x => x.classList.toggle('on', x === b));
    });
    box.sync = () => [...box.children].forEach(x => x.classList.toggle('on', x.dataset.v === String(get())));
  }
  const st = () => prog.settings;
  segButtons('sMode', () => st().mode, v => { snapshot(); st().mode = v; changed(true); });
  segButtons('sUnits', () => st().units, v => { snapshot(); st().units = v; renderSettings(); changed(false); });
  segButtons('sAxis', () => st().axis, v => { snapshot(); st().axis = v; changed(true); });
  // Switching units keeps the same physical sizes: Length and Work diameter are converted (25.4 mm to the inch).
  segButtons('sLU', () => st().lunit || 'mm', v => {
    const from = st().lunit === 'in' ? 'in' : 'mm';
    if (v === from) return;
    snapshot();
    const f = v === 'in' ? 1 / 25.4 : 25.4, dp = v === 'in' ? 5 : 3;   // 5 places in inches, so mm → in → mm comes back exact
    const conv = x => +(C.num(x) * f).toFixed(dp);
    if (C.num(st().length) > 0) st().length = conv(st().length);
    if (C.num(st().diam) > 0) st().diam = conv(st().diam);
    st().lunit = v;
    renderSettings(); changed(false);
    toast(`Length and diameter converted to ${v === 'in' ? 'inches' : 'mm'}.`);
  });
  segButtons('pView', () => st().view, v => { st().view = v; changed(false); });
  segButtons('dGrid', () => grid, v => { grid = +v; drawGrid(); });

  function renderSettings() {
    const s = st();
    $('sFile').value = s.filename || '';
    $('sLen').value = s.length; $('sCount').value = s.count; $('sPat').value = s.patterns;
    $('sDiam').value = s.diam > 0 ? s.diam : '';
    document.querySelectorAll('.uName').forEach(e => e.textContent = unitName());
    ['sMode', 'sUnits', 'sAxis', 'sLU', 'pView', 'dGrid'].forEach(id => $(id).sync());
    $('lLen').classList.toggle('hidden', s.units === 'act');
    $('sFile').classList.toggle('bad', !C.validFilename(s.filename));
    renderSettingsSummary();
  }
  function renderSettingsSummary() {
    const s = st();
    const ax = { Z: 'Z', X: 'X', B: 'M3', D: 'M4' }[s.axis] || s.axis;
    $('setSum').textContent = `${s.filename || '(no name)'} · ${s.mode === 'axial' ? 'Axial' : 'Radial'} · ${s.units === 'act' ? 'Actual' : 'Segments'} · ${ax}`;
  }
  $('sFile').addEventListener('focus', snapshot);
  $('sFile').addEventListener('input', e => {
    st().filename = e.target.value.toUpperCase().replace(/\s/g, '');
    if (e.target.value !== st().filename) e.target.value = st().filename;
    e.target.classList.toggle('bad', !C.validFilename(st().filename));
    changed(false);
  });
  for (const [id, k] of [['sLen', 'length'], ['sCount', 'count'], ['sPat', 'patterns']]) {
    $(id).addEventListener('focus', snapshot);
    $(id).addEventListener('input', e => { if (e.target.value !== '') { st()[k] = +e.target.value; changed(false); } });
  }
  // Work diameter: only for the preview and the square-shape check, never written to the file. Blank = unknown.
  $('sDiam').addEventListener('focus', snapshot);
  $('sDiam').addEventListener('input', e => { st().diam = e.target.value === '' ? 0 : Math.max(0, +e.target.value); changed(false); });

  // ---- scale: what one grid square means on the work --------------------------------------------------------
  const unitName = () => (st().lunit === 'in' ? 'in' : 'mm');
  function scale() {
    const s = st(), seg = s.units !== 'act', axial = s.mode === 'axial';
    const c = C.segmentCounts(prog.steps);
    const w = Math.max(1, Math.round(axial ? c.wa : c.ws) || 1);
    const deg = seg ? 360 / (Math.max(1, C.num(s.count) || 12) * w) : 1;   // one square of turn
    const len = seg ? C.num(s.length) || 0 : 1;                            // one square of axis travel
    const D = C.num(s.diam) > 0 ? C.num(s.diam) : 0;
    const arc = D ? Math.PI * D * deg / 360 : 0;                            // that turn, measured on the surface
    return { seg, axial, deg, len, D, arc };
  }
  const fmtL = v => C.fmt(+v.toFixed(unitName() === 'in' ? 4 : 3));
  // One line saying what a square is, plus how far from square it comes out, and the fix.
  function renderScale() {
    const k = scale(), u = unitName();
    const turn = `${C.fmt(+k.deg.toFixed(4))}° around` + (k.D ? ` (${fmtL(k.arc)} ${u} on Ø${C.fmt(k.D)} ${u})` : '');
    const along = `${fmtL(k.len)} ${u} along`;
    let line = `One square = ${k.axial ? along + ' × ' + turn : turn + ' × ' + along}.`;
    let extra = '', btn = '';
    if (!k.D) extra = ' Enter the work diameter to see the true shape.';
    else if (k.len > 0 && k.arc > 0) {
      const r = k.len / k.arc;                 // how much longer the axis side is than the turn side
      // Radial: across = turn, up = axis. Axial: across = axis, up = turn.
      const tall = k.axial ? r < 1 : r > 1, f = r > 1 ? r : 1 / r;
      if (Math.abs(r - 1) > 0.02) extra = ` <span class="warnTxt">Squares come out ${C.fmt(+f.toFixed(2))}× ${tall ? 'taller than wide' : 'wider than tall'}.</span>`;
      else extra = ' Squares come out square.';
      if (k.seg && Math.abs(r - 1) > 0.02) btn = `<button class="btn small" id="bSquare">Make squares square (Length ${fmtL(k.arc)} ${u})</button>`;
    }
    $('sqBox').innerHTML = `<span style="flex:1;min-width:200px">${line}${extra}</span>${btn}`;
  }
  $('sqBox').addEventListener('click', e => {
    if (!e.target.closest('#bSquare')) return;
    const k = scale(); if (!k.arc) return;
    snapshot(); st().length = +k.arc.toFixed(unitName() === 'in' ? 4 : 3);
    renderSettings(); changed(false);
    toast(`Length set to ${C.fmt(st().length)} ${unitName()}. Set the same on the Program page.`);
  });

  // ---- tabs --------------------------------------------------------------------------------------
  $('tabs').addEventListener('click', e => {
    const b = e.target.closest('button'); if (!b) return;
    tab = b.dataset.t;
    [...$('tabs').children].forEach(x => x.classList.toggle('on', x === b));
    ['draw', 'steps', 'file'].forEach(t => $('t-' + t).classList.toggle('hidden', t !== tab));
    if (tab === 'draw') drawGrid();
    if (tab === 'steps' && sel >= 0) scrollToStep(sel);
  });
  function showTab(t) { $('tabs').querySelector(`[data-t="${t}"]`).click(); }

  // ---- steps list --------------------------------------------------------------------------------
  const MOVE_AXES = [['S', 'S'], ['A', 'A'], ['C', 'C (spindle)'], ['Z', 'Z'], ['X', 'X'], ['B', 'M3 (B)'], ['D', 'M4 (D)']];
  const TWO_IDS = [['S', 'Spindle'], ['Z', 'Z'], ['X', 'X'], ['B', 'M3'], ['D', 'M4']];
  const RUN_OPTS = kind => kind === 'index'
    ? [['', "Don't run"], ['1', 'Run CW'], ['-1', 'Run CCW']]
    : [['', "Don't run"], ['1', 'Run + (away from headstock)'], ['-1', 'Run − (towards headstock)']];

  function chipFor(s) {
    if (s.kind === 'comment') return ['note', ';'];
    if (s.kind === 'move') return ['', s.axis];
    if (s.kind === 'diag') return ['', 'H'];
    if (s.kind === 'two') return ['', 'T'];
    if (s.kind === 'cutter') return ['', s.dir];
    if (s.kind === 'pause') return ['', 'P'];
    if (s.kind === 'enable') return ['', 'K'];
    if (s.kind === 'radius') return ['', s.m === 'L' ? 'L' : 'J'];
    if (s.kind === 'raw') return ['note', '?'];
    return ['page', (C.PAGES[s.kind] || {}).letter || '?'];
  }

  const numField = (k, label, v, extra = '', cls = '') => `<label class="fl ${cls}">${esc(label)}<input type="number" step="any" data-k="${k}" value="${v === '' || v == null ? '' : esc(v)}" ${extra}></label>`;
  const selField = (k, label, opts, v, cls = '') => `<label class="fl ${cls}">${esc(label)}<select data-k="${k}">${opts.map(([o, t]) => `<option value="${esc(o)}"${String(v ?? '') === o ? ' selected' : ''}>${esc(t)}</option>`).join('')}</select></label>`;
  const txtField = (k, label, v, max) => `<label class="fl wide">${esc(label)}<input type="text" data-k="${k}" value="${esc(v || '')}" ${max ? `maxlength="${max}"` : ''} spellcheck="false"></label>`;

  function fieldsFor(s) {
    switch (s.kind) {
      case 'comment': return txtField('text', `Comment (up to ${C.MAX_COMMENT} characters)`, s.text, C.MAX_COMMENT);
      case 'move': return selField('axis', 'Motor', MOVE_AXES, s.axis, 'motor') + numField('v', 'Amount', s.v, '', 'amt');
      case 'diag': return numField('h', 'H: A part', s.h) + numField('v', 'V: S part', s.v);
      case 'two': return selField('p', 'First motor', TWO_IDS, s.p) + numField('pv', 'Amount', s.pv) + selField('s', 'Second motor', TWO_IDS, s.s) + numField('sv', 'Amount', s.sv);
      case 'cutter': return selField('dir', 'Cutter', [['I', 'In (into the work)'], ['O', 'Out (away from the work)']], s.dir) + numField('v', 'Amount', s.v);
      case 'pause': return numField('v', 'Seconds', s.v, 'min="0"');
      case 'enable': return selField('m', 'Motor', Object.entries(C.ENABLE_NAMES), s.m) + selField('on', 'Set to', [['1', 'Enabled'], ['0', 'Disabled']], String(s.on ?? 1));
      case 'radius': return selField('m', 'Motor', [['J', 'M3'], ['L', 'M4']], s.m) + numField('v', 'Radius', s.v);
      case 'raw': return txtField('text', 'Line, exactly as written', s.text);
      case 'multi': {
        const p = C.PAGES.multi;
        let h = '<table class="mtab"><tr><th></th><th>Selected</th><th>Direction</th><th>Target</th><th>Waves</th></tr>';
        for (const [name] of p.rows) {
          h += `<tr><th>${name}</th>`;
          for (const col of ['on', 'dir', 'target', 'waves']) {
            const f = p.fields.find(f => f.row === name && f.col === col);
            const v = s[f.k];
            h += '<td>' + (f.type === 'select'
              ? `<select data-k="${f.k}">${f.options.map(([o, t]) => `<option value="${o}"${String(v ?? '') === o ? ' selected' : ''}>${esc(t)}</option>`).join('')}</select>`
              : `<input type="number" step="any" data-k="${f.k}" value="${v === '' || v == null ? '' : esc(v)}" placeholder="as set">`) + '</td>';
          }
          h += '</tr>';
        }
        return h + '</table>' + selField('run', 'Then', RUN_OPTS('multi'), s.run);
      }
      default: {
        const p = C.PAGES[s.kind]; if (!p) return '';
        return p.fields.map(f => f.type === 'select' ? selField(f.k, f.label, f.options, s[f.k])
          : numField(f.k, f.label, s[f.k], 'placeholder="as set"')).join('') + selField('run', 'Then', RUN_OPTS(s.kind), s.run == null ? '' : String(s.run));
      }
    }
  }

  function stepErrors() {
    const bad = new Set();
    if (lastEmit) for (const p of lastEmit.problems) if (p.level === 'error' && p.step >= 0) bad.add(p.step);
    return bad;
  }

  function renderSteps() {
    const list = $('stepList');
    const bad = stepErrors();
    list.innerHTML = prog.steps.map((s, i) => {
      const [cls, ch] = chipFor(s);
      const desc = s.kind === 'comment' ? esc(s.text || 'Comment') : esc(C.describe(s, st()));
      return `<div class="step${i === sel ? ' sel' : ''}${bad.has(i) ? ' err' : ''}" data-i="${i}">
        <div class="chip ${cls}">${esc(ch)}</div>
        <div><div class="desc" data-act="sel">${desc}</div><div class="fields">${fieldsFor(s)}</div></div>
        <div class="ops"><button data-act="up" title="Move up">↑</button><button data-act="down" title="Move down">↓</button><button data-act="del" title="Delete">✕</button></div></div>`;
    }).join('') || '<div class="hint">No steps yet. Draw a pattern on the Draw tab, or add a step below.</div>';
    $('addWhere').textContent = sel >= 0 ? `Adds after step ${sel + 1}.` : 'Adds at the end.';
  }

  function updateDesc(i) {
    const el = $('stepList').querySelector(`.step[data-i="${i}"] .desc`);
    const s = prog.steps[i];
    if (el) el.textContent = s.kind === 'comment' ? (s.text || 'Comment') : C.describe(s, st());
  }

  $('stepList').addEventListener('click', e => {
    const card = e.target.closest('.step'); if (!card) return;
    const i = +card.dataset.i, act = (e.target.closest('[data-act]') || {}).dataset?.act;
    if (act === 'up' && i > 0) { snapshot(); [prog.steps[i - 1], prog.steps[i]] = [prog.steps[i], prog.steps[i - 1]]; sel = i - 1; changed(true); }
    else if (act === 'down' && i < prog.steps.length - 1) { snapshot(); [prog.steps[i + 1], prog.steps[i]] = [prog.steps[i], prog.steps[i + 1]]; sel = i + 1; changed(true); }
    else if (act === 'del') { snapshot(); prog.steps.splice(i, 1); if (sel >= prog.steps.length) sel = prog.steps.length - 1; if (sel === i) sel = -1; changed(true); }
    else if (act === 'sel' || !e.target.closest('input,select,button')) select(i === sel ? -1 : i, false);
  });
  $('stepList').addEventListener('focusin', e => {
    if (e.target.matches('[data-k]')) { snapshot(); const i = +e.target.closest('.step').dataset.i; if (i !== sel) select(i, false, true); }
  });
  const onField = e => {
    const el = e.target; if (!el.matches('[data-k]')) return;
    const i = +el.closest('.step').dataset.i, s = prog.steps[i], k = el.dataset.k;
    let v = el.value;
    if (el.type === 'number') { if (v === '' || v === '-') { v = ''; } else v = +v; }
    if (s.kind === 'move' || s.kind === 'diag' || s.kind === 'two' || s.kind === 'cutter' || s.kind === 'pause' || s.kind === 'radius') if (v === '' && el.type === 'number') v = 0;
    if (k === 'run') v = v === '' ? '' : +v;
    if (s.kind === 'enable' && k === 'on') v = +v;
    s[k] = v;
    updateDesc(i);
    changed(el.tagName === 'SELECT' && (s.kind === 'move'));
  };
  $('stepList').addEventListener('input', onField);
  $('stepList').addEventListener('change', e => { if (e.target.tagName === 'SELECT') onField(e); });

  function select(i, scroll, quiet) {
    sel = i;
    $('stepList').querySelectorAll('.step').forEach(el => el.classList.toggle('sel', +el.dataset.i === sel));
    $('addWhere').textContent = sel >= 0 ? `Adds after step ${sel + 1}.` : 'Adds at the end.';
    if (scroll && sel >= 0) scrollToStep(sel);
    renderFile(); drawGrid(); renderPreview(false);
    if (!quiet && sel >= 0) $('pRead').textContent = `Step ${sel + 1}: ${C.describe(prog.steps[sel], st())}`;
  }
  function scrollToStep(i) {
    const el = $('stepList').querySelector(`.step[data-i="${i}"]`);
    if (el) el.scrollIntoView({ block: 'nearest', behavior: 'smooth' });
  }

  // ---- add-step palette --------------------------------------------------------------------------
  const PALETTE = [
    ['Pattern moves', [
      ['S move', 'Along the pattern: spindle in Radial, axis in Axial', () => ({ kind: 'move', axis: 'S', v: 1 })],
      ['A move', 'Across the pattern: axis in Radial, spindle in Axial', () => ({ kind: 'move', axis: 'A', v: 1 })],
      ['Diagonal (H/V)', 'A and S together, in a straight line', () => ({ kind: 'diag', h: 1, v: 1 })],
      ['Two motors (T)', 'Any two motors together', () => ({ kind: 'two', p: 'Z', pv: 1, s: 'S', sv: 1 })],
      ['One motor', 'Z, X, M3, M4 or the spindle (C) on its own', () => ({ kind: 'move', axis: 'Z', v: 1 })],
    ]],
    ['Cutter and timing', [
      ['Cutter in', 'Feed the cutter into the work', () => ({ kind: 'cutter', dir: 'I', v: 1 })],
      ['Cutter out', 'Withdraw the cutter', () => ({ kind: 'cutter', dir: 'O', v: 1 })],
      ['Pause', 'Wait a number of seconds', () => ({ kind: 'pause', v: 2 })],
    ]],
    ['Run another page', [
      ['Index', 'Set up the Index page and/or index', () => ({ kind: 'index', id: '1', type: '0', size: 24, run: 1 })],
      ['Move', 'Set up the Move page and/or move', () => ({ kind: 'movepage', axis: 'Z', dist: 1, run: 1 })],
      ['Sync', 'Set up the Sync page and/or cut a helix', () => ({ kind: 'sync', helix: '1', dist: 10, revs: 1, run: 1 })],
      ['Recip', 'Set up the Recip page and/or reciprocate', () => ({ kind: 'recip', ra: '0', style: '1', waves: 6, spindle: 10, axisAmp: 1, run: 1 })],
      ['Rose', 'Set up the Rose page and/or cut a rose', () => ({ kind: 'rose', n: 3, d: 1, revs: 1, amp: 1, run: 1 })],
      ['MultiSync', 'Set up the MultiSync page and/or run it', () => ({ kind: 'multi', run: 1 })],
    ]],
    ['Settings and notes', [
      ['Enable / disable motor', 'Switch a stepper on or off', () => ({ kind: 'enable', m: 'S', on: 0 })],
      ['M3 / M4 radius', 'Set the radius used for a radial M3 or M4', () => ({ kind: 'radius', m: 'J', v: 10 })],
      ['Comment', 'A note, shown on the Program page as it runs', () => ({ kind: 'comment', text: 'Note' })],
      ['Line as written', 'Type any line yourself', () => ({ kind: 'raw', text: '' })],
    ]],
  ];
  $('palBody').innerHTML = PALETTE.map(([g, items], gi) => `<h3>${g}</h3><div class="grid">${items.map(([n, d], ii) => `<button data-g="${gi}" data-i="${ii}"><b>${n}</b><span>${d}</span></button>`).join('')}</div>`).join('');
  $('palBody').addEventListener('click', e => {
    const b = e.target.closest('button'); if (!b) return;
    insertStep(PALETTE[+b.dataset.g][1][+b.dataset.i][2]());
    close('shAdd');
  });
  function insertStep(step) {
    snapshot();
    const at = sel >= 0 ? sel + 1 : prog.steps.length;
    prog.steps.splice(at, 0, step);
    sel = at;
    changed(true);
    showTab('steps');
    setTimeout(() => scrollToStep(at), 30);
  }
  $('bAdd').onclick = () => open('shAdd');

  // ---- sheets ------------------------------------------------------------------------------------
  function open(id) { $(id).classList.add('on'); }
  function close(id) { $(id).classList.remove('on'); }
  document.querySelectorAll('.sheet').forEach(sh => sh.addEventListener('click', e => {
    if (e.target === sh || e.target.closest('[data-close]')) close(sh.id);
  }));
  document.addEventListener('keydown', e => {
    if (e.key === 'Escape') document.querySelectorAll('.sheet.on').forEach(s => close(s.id));
    if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'z' && !e.target.matches('input,textarea')) { e.preventDefault(); undo(); }
  });

  // ---- file view ---------------------------------------------------------------------------------
  function renderFile() {
    lastEmit = C.emit(normalised());
    const r = lastEmit;
    const errs = r.problems.filter(p => p.level === 'error'), warns = r.problems.filter(p => p.level === 'warn');
    $('fBadge').innerHTML = errs.length ? `<span class="badge">${errs.length}</span>` : warns.length ? `<span class="badge w">${warns.length}</span>` : '';
    $('probs').innerHTML = r.problems.length
      ? r.problems.map((p, n) => `<li class="${p.level}" data-n="${n}">${p.level === 'error' ? '✖' : '⚠'} ${p.line ? `Line ${p.line}: ` : ''}${esc(p.msg)}</li>`).join('')
      : `<li class="ok">✔ Ready to cut: ${r.lines.length} lines, no problems found.</li>`;
    const badLines = new Set(errs.map(p => p.line));
    $('fileView').innerHTML = r.lines.map((l, n) =>
      `<div data-s="${l.step}" class="${l.step < 0 ? 'auto' : ''}${l.step === sel && sel >= 0 ? ' sel' : ''}${badLines.has(n + 1) ? ' err' : ''}">${esc(l.text) || ' '}</div>`).join('');
  }
  const normalised = () => prog;
  $('fileView').addEventListener('click', e => {
    const d = e.target.closest('div[data-s]'); if (!d) return;
    const i = +d.dataset.s; if (i >= 0) select(i, true);
  });
  $('probs').addEventListener('click', e => {
    const li = e.target.closest('li[data-n]'); if (!li) return;
    const p = lastEmit.problems[+li.dataset.n];
    if (p.step >= 0) { select(p.step, false); showTab('steps'); setTimeout(() => scrollToStep(p.step), 30); }
    else if (/File name/.test(p.msg)) { $('setBox').open = true; $('sFile').focus(); }
  });

  // In-page yes/no (window.confirm is blocked inside some hosts).
  function ask(title, body, yes) {
    $('askTitle').textContent = title; $('askBody').textContent = body; $('askYes').textContent = yes || 'OK';
    open('shAsk');
    return new Promise(res => {
      const done = v => { close('shAsk'); $('askYes').onclick = $('askNo').onclick = null; res(v); };
      $('askYes').onclick = () => done(true); $('askNo').onclick = () => done(false);
    });
  }
  // Inside a Claude artifact, files are saved through the host's downloads capability; elsewhere (the ESP32,
  // a local file) a normal browser download works.
  let hostDownloads;   // undefined: not in a host; null: host without downloads; object: use it
  if (window.claude && typeof window.claude.use === 'function') {
    hostDownloads = null;
    try { window.claude.use('downloads').then(d => { hostDownloads = d; }, () => {}); } catch (e) {}
  }
  async function download() {
    const r = C.emit(normalised());
    const errs = r.problems.filter(p => p.level === 'error');
    if (errs.length && !await ask('Download anyway?', `There ${errs.length === 1 ? 'is 1 problem' : `are ${errs.length} problems`} the firmware will stop on:\n\n${errs.map(p => '• ' + p.msg).join('\n')}`, 'Download anyway')) return;
    const name = st().filename || 'PROGRAM.TXT';
    if (hostDownloads !== undefined) {
      if (!hostDownloads) { toast('Saving files isn’t available here: use Copy text instead.'); return; }
      // The host only saves known extensions, so a name without .TXT gets one.
      const saveName = /\.txt$/i.test(name) ? name : name.replace(/\.[^.]*$/, '') + '.TXT';
      try {
        await hostDownloads.save({ filename: saveName, data: r.text });
        toast(`Saved ${saveName}. Copy it to the microSD card.` + (saveName !== name ? ` (Rename it ${name} if you need that name.)` : ''));
      } catch (e) {
        if (e && e.code === 'declined') return;
        toast('Couldn’t save the file here: use Copy text instead.');
      }
      return;
    }
    const blob = new Blob([r.text], { type: 'text/plain' });
    const a = document.createElement('a');
    a.href = URL.createObjectURL(blob); a.download = name;
    document.body.appendChild(a); a.click(); a.remove();
    setTimeout(() => URL.revokeObjectURL(a.href), 4000);
    toast(`Downloaded ${name}. Copy it to the microSD card.`);
  }
  $('bDown').onclick = $('bDown2').onclick = download;

  // ---- send straight to the rose engine (only when served by the Wi-Fi monitor) -------------------------------
  const onMonitor = /^\/builder/.test(location.pathname);
  const SEND_ERRORS = [
    [/^busy$/, 'A cut is running. Send the file when it has finished.'],
    [/^no answer$/, 'The rose engine didn’t answer. Check that the controller is switched on, that the J20 lead is connected, and that the Teensy has the firmware with file receiving. It also won’t answer while a cut is running.'],
    [/^ERR name$/, 'The rose engine won’t accept that file name. Use an 8.3 name (like KEY2A.TXT), and not a .INI file.'],
    [/^ERR size$/, 'The file is too big for the rose engine to receive (48 KB at most).'],
    [/^ERR memory$/, 'The rose engine didn’t have enough memory free for the file. Try again; if it keeps happening, restart the controller.'],
    [/^ERR sd$/, 'The rose engine couldn’t open its microSD card. Is the card in?'],
    [/^(ERR crc|ERR timeout|no answer after sending)$/, 'The file was damaged on the way, so the rose engine didn’t save it. Nothing on the card was changed. Try again.'],
    [/^ERR (write|verify|replace|rename)$/, 'The microSD card wouldn’t save the file. Nothing on the card was changed. Check the card isn’t full or locked.'],
    [/^empty$/, 'There’s nothing to send.'],
  ];
  function sendError(code) {
    for (const [re, msg] of SEND_ERRORS) if (re.test(code || '')) return msg;
    return `The rose engine reported a problem (${code || 'unknown'}).`;
  }
  function showSendProblem(msg) {
    $('notesTitle').textContent = 'Couldn’t send';
    $('notesList').innerHTML = `<li class="error">${esc(msg)}</li>`;
    open('shNotes');
  }
  async function api(url, opts) {
    let res;
    try { res = await fetch(url, Object.assign({ cache: 'no-store' }, opts || {})); }
    catch (e) { return { ok: false, error: 'network' }; }
    try { return await res.json(); } catch (e) { return { ok: false, error: 'HTTP ' + res.status }; }
  }
  let sending = false;
  async function sendToEngine() {
    if (sending) return;
    const r = C.emit(normalised());
    const errs = r.problems.filter(p => p.level === 'error');
    if (errs.length && !await ask('Send anyway?', `There ${errs.length === 1 ? 'is 1 problem' : `are ${errs.length} problems`} the firmware will stop on:\n\n${errs.map(p => '• ' + p.msg).join('\n')}`, 'Send anyway')) return;
    const name = st().filename;
    if (!C.validFilename(name)) { $('setBox').open = true; $('sFile').focus(); return showSendProblem('Give the program an 8.3 file name first (like KEY2A.TXT).'); }
    sending = true;
    $('bSend').disabled = $('bSend2').disabled = true;
    try {
      toast('Checking the rose engine…');
      const ex = await api('/api/exists?name=' + encodeURIComponent(name));
      if (!ex.ok) return showSendProblem(ex.error === 'network' ? 'Lost touch with the monitor. Is your phone still on the same Wi-Fi?' : sendError(ex.error));
      if (ex.exists && !await ask('Replace the file?', `The rose engine’s card already has ${name} (${ex.size} bytes). Replace it with this one?`, 'Replace')) return;
      toast(`Sending ${name}…`);
      const res = await api('/api/send?name=' + encodeURIComponent(name), { method: 'POST', headers: { 'Content-Type': 'text/plain' }, body: r.text });
      if (!res.ok) return showSendProblem(res.error === 'network' ? 'Lost touch with the monitor while sending. Check the card before cutting: send again to be sure.' : sendError(res.error));
      toast(`Saved ${name} on the rose engine’s card. Pick it on the Program page.`);
    } finally {
      sending = false;
      $('bSend').disabled = $('bSend2').disabled = false;
    }
  }
  if (onMonitor) {
    $('bSend').classList.remove('hidden'); $('bSend2').classList.remove('hidden');
    $('bSend').onclick = $('bSend2').onclick = sendToEngine;
    $('sdHint').textContent = 'Send to rose engine saves it straight to the controller’s microSD card (the Teensy must be idle). Or download it and copy it to the card yourself.';
  } else {
    // This copy can't reach the rose engine (it isn't served by the monitor), but show the button anyway, so it's
    // clear the feature exists and where to find it.
    for (const id of ['bSend', 'bSend2']) { $(id).classList.remove('hidden'); $(id).classList.add('ghost', 'off'); }
    $('bSend').onclick = $('bSend2').onclick = () => {
      $('notesTitle').textContent = 'Sending to the rose engine';
      $('notesList').innerHTML = `<li>Only the copy of this page on the Wi-Fi monitor can send files to the rose engine. This copy can’t reach your workshop network.</li>
        <li>On a phone or computer on the same Wi-Fi as the monitor, open <b>http://elfos-monitor.local/builder</b> (or the monitor’s IP address followed by <b>/builder</b>), or tap <b>Program Builder</b> at the bottom of the monitor page.</li>
        <li>To take this program with you: <b>File → Copy text</b> here, then <b>Edit as text…</b> there and paste it in. Or use <b>Download</b> and copy the file to the microSD card yourself.</li>`;
      open('shNotes');
    };
    $('sdHint').textContent = 'Copy the file to the microSD card, then choose it from the Program page’s file list. To send it over Wi-Fi instead, use the copy of this page on the monitor (press Send to rose engine for how).';
  }
  $('bCopy').onclick = async () => {
    const t = C.emit(normalised()).text;
    try { await navigator.clipboard.writeText(t); toast('Copied.'); }
    catch (e) { $('txt').value = t; open('shText'); $('txt').select(); toast('Select and copy the text.'); }
  };
  $('bEdit').onclick = () => { $('txt').value = C.emit(normalised()).text; open('shText'); };
  $('bApply').onclick = () => { snapshot(); loadText($('txt').value, null); close('shText'); };

  function loadText(text, filename) {
    const r = C.parse(text);
    prog.steps = r.steps;
    if (filename) {
      const up = filename.toUpperCase();
      if (C.validFilename(up)) prog.settings.filename = up;
    }
    sel = -1;
    renderAll();
    if (r.notes.length) {
      $('notesTitle').textContent = filename ? `Opened ${filename}` : 'Read the text';
      $('notesList').innerHTML = r.notes.map(n => `<li class="warn">${esc(n)}</li>`).join('');
      open('shNotes');
    } else toast(`Read ${r.steps.length} steps.`);
  }

  // ---- open / new / library ----------------------------------------------------------------------
  $('bOpen').onclick = () => $('fileIn').click();
  $('fileIn').onchange = async e => {
    const f = e.target.files[0]; if (!f) return;
    snapshot();
    loadText(await f.text(), f.name);
    e.target.value = '';
  };
  $('tplList').innerHTML = C.TEMPLATES.map((t, i) => `<button data-i="${i}"><b>${esc(t.name)}</b><span>${esc(t.prog.settings.filename)}</span></button>`).join('');
  $('tplList').addEventListener('click', e => {
    const b = e.target.closest('button'); if (!b) return;
    snapshot();
    prog = clone(C.TEMPLATES[+b.dataset.i].prog);
    sel = -1; renderAll(); close('shNew');
  });
  $('bNew').onclick = () => open('shNew');

  function renderLib() {
    const lib = store.get(KEY_LIB, {});
    const names = Object.keys(lib).sort();
    $('libList').innerHTML = names.length ? names.map(n => `<li><b>${esc(n)}</b><span class="hint">${new Date(lib[n].saved).toLocaleDateString()}</span><button class="btn small" data-load="${esc(n)}">Open</button><button class="btn small ghost" data-del="${esc(n)}">Delete</button></li>`).join('')
      : '<li class="hint">Nothing saved yet.</li>';
  }
  $('bLib').onclick = () => { renderLib(); open('shLib'); };
  $('bSave').onclick = () => {
    const lib = store.get(KEY_LIB, {});
    const n = st().filename || 'UNTITLED';
    lib[n] = { saved: Date.now(), prog };
    if (store.set(KEY_LIB, lib)) { renderLib(); toast(`Saved ${n}.`); } else toast("This browser won't let the page save. Use Download instead.");
  };
  $('libList').addEventListener('click', e => {
    const lib = store.get(KEY_LIB, {});
    const l = e.target.dataset.load, d = e.target.dataset.del;
    if (l && lib[l]) { snapshot(); prog = clone(lib[l].prog); sel = -1; renderAll(); close('shLib'); toast(`Opened ${l}.`); }
    if (d) ask('Delete from the library?', `${d} will be removed from this browser's library.`, 'Delete').then(ok => {
      if (!ok) return; const l2 = store.get(KEY_LIB, {}); delete l2[d]; store.set(KEY_LIB, l2); renderLib();
    });
  });

  // ---- canvas helpers ----------------------------------------------------------------------------
  function fitCanvas(cv, cssH) {
    const dpr = Math.min(window.devicePixelRatio || 1, 2.5);
    const w = cv.clientWidth || 300, h = cssH || cv.clientHeight || 200;
    if (cssH) cv.style.height = cssH + 'px';
    if (cv.width !== Math.round(w * dpr) || cv.height !== Math.round(h * dpr)) { cv.width = Math.round(w * dpr); cv.height = Math.round(h * dpr); }
    const g = cv.getContext('2d'); g.setTransform(dpr, 0, 0, dpr, 0, 0);
    return { g, w, h };
  }

  // ---- draw tab ----------------------------------------------------------------------------------
  const dv = { hover: null, down: false, view: null };
  function drawView() {
    const tr = C.traceFile(prog.steps);
    let minX = 0, maxX = 0, minY = 0, maxY = 0;
    const take = (x, y) => { minX = Math.min(minX, x); maxX = Math.max(maxX, x); minY = Math.min(minY, y); maxY = Math.max(maxY, y); };
    for (const s of tr.segs) { take(s.x0, s.y0); take(s.x1, s.y1); take(s.x1 + tr.x, s.y1 + tr.y); take(s.x0 - tr.x, s.y0 - tr.y); }
    const pad = 2;
    minX -= pad; maxX += pad; minY -= pad; maxY += pad;
    // At least a comfortable working area, centred on the drawing.
    const wantW = Math.max(maxX - minX, 12), wantH = Math.max(maxY - minY, 7);
    const cx = (minX + maxX) / 2, cy = (minY + maxY) / 2;
    return { tr, minX: cx - wantW / 2, maxX: cx + wantW / 2, minY: cy - wantH / 2, maxY: cy + wantH / 2 };
  }
  function drawGrid() {
    if (tab !== 'draw') return;
    const cv = $('draw'), { g, w, h } = fitCanvas(cv);
    const v = drawView();
    // Keep the aspect: one unit is the same size both ways.
    let sc = Math.min(w / (v.maxX - v.minX), h / (v.maxY - v.minY));
    const ox = w / 2 - sc * (v.minX + v.maxX) / 2, oy = h / 2 + sc * (v.minY + v.maxY) / 2;
    const X = x => ox + x * sc, Y = y => oy - y * sc;
    dv.view = { sc, ox, oy, X, Y, tr: v.tr };
    g.clearRect(0, 0, w, h);
    // grid
    const x0 = Math.floor((0 - ox) / sc / grid) * grid, x1 = Math.ceil((w - ox) / sc / grid) * grid;
    const y0 = Math.floor((oy - h) / sc / grid) * grid, y1 = Math.ceil(oy / sc / grid) * grid;
    for (let x = x0; x <= x1 + 1e-9; x += grid) {
      const major = Math.abs(x - Math.round(x)) < 1e-9;
      g.strokeStyle = Math.abs(x) < 1e-9 ? '#5f9c8c' : major ? '#2f6458' : '#244f46'; g.lineWidth = 1;
      g.beginPath(); g.moveTo(X(x), 0); g.lineTo(X(x), h); g.stroke();
    }
    for (let y = y0; y <= y1 + 1e-9; y += grid) {
      const major = Math.abs(y - Math.round(y)) < 1e-9;
      g.strokeStyle = Math.abs(y) < 1e-9 ? '#5f9c8c' : major ? '#2f6458' : '#244f46';
      g.beginPath(); g.moveTo(0, Y(y)); g.lineTo(w, Y(y)); g.stroke();
    }
    // axis labels
    const axial = st().mode === 'axial';
    g.fillStyle = '#9cc7b8'; g.font = '12px system-ui';
    g.fillText(`S →  (${axial ? 'axis' : 'spindle'})`, w - 120, h - 8);
    g.save(); g.translate(14, 110); g.rotate(-Math.PI / 2); g.fillText(`A →  (${axial ? 'spindle' : 'axis'})`, 0, 0); g.restore();
    // ghosts of the neighbouring repeats
    const tr = v.tr;
    const path = (dx, dy, style, width, dash) => {
      g.strokeStyle = style; g.lineWidth = width; g.setLineDash(dash || []); g.lineCap = 'round'; g.lineJoin = 'round';
      g.beginPath();
      tr.segs.forEach((s, n) => { if (n === 0) g.moveTo(X(s.x0 + dx), Y(s.y0 + dy)); g.lineTo(X(s.x1 + dx), Y(s.y1 + dy)); });
      g.stroke(); g.setLineDash([]);
    };
    if (tr.segs.length && (Math.abs(tr.x) > 1e-9 || Math.abs(tr.y) > 1e-9)) {
      path(tr.x, tr.y, '#f7e3ad44', 3, [6, 5]);
      path(-tr.x, -tr.y, '#f7e3ad33', 3, [6, 5]);
    }
    path(0, 0, '#f7e3ad', 4);
    // selected step
    for (const s of tr.segs) if (s.step === sel) {
      g.strokeStyle = '#ff6a3d'; g.lineWidth = 5; g.beginPath(); g.moveTo(X(s.x0), Y(s.y0)); g.lineTo(X(s.x1), Y(s.y1)); g.stroke();
    }
    // start and pen
    g.fillStyle = '#9cc7b8'; g.beginPath(); g.arc(X(0), Y(0), 4, 0, 7); g.fill();
    // rubber band
    if (dv.hover) {
      const [hx, hy] = dv.hover;
      if (Math.abs(hx - tr.x) > 1e-9 || Math.abs(hy - tr.y) > 1e-9) {
        g.strokeStyle = '#ffd36a'; g.lineWidth = 3; g.setLineDash([4, 4]);
        g.beginPath(); g.moveTo(X(tr.x), Y(tr.y)); g.lineTo(X(hx), Y(hy)); g.stroke(); g.setLineDash([]);
        g.fillStyle = '#ffd36a'; g.beginPath(); g.arc(X(hx), Y(hy), 5, 0, 7); g.fill();
        const lbl = moveLabel(hx - tr.x, hy - tr.y);
        g.font = '600 13px system-ui'; const tw = g.measureText(lbl).width;
        const lx = Math.min(w - tw - 10, X(hx) + 10), ly = Math.max(18, Y(hy) - 10);
        g.fillStyle = '#0e1f19dd'; g.fillRect(lx - 5, ly - 14, tw + 10, 19);
        g.fillStyle = '#ffd36a'; g.fillText(lbl, lx, ly);
      }
    }
    // pen
    g.fillStyle = '#e0b048'; g.strokeStyle = '#4a3208'; g.lineWidth = 2;
    g.beginPath(); g.arc(X(tr.x), Y(tr.y), 7, 0, 7); g.fill(); g.stroke();
    const net = `This repeat ends at S ${C.fmt(tr.x)}, A ${C.fmt(tr.y)}.`;
    const c = C.segmentCounts(prog.steps);
    $('dRead').textContent = tr.segs.length ? `${net} Segment counts: WS${c.wsFile}, WA${c.waFile}.` : 'Nothing drawn yet: start from the brass pen.';
    drawSummary();
  }
  // Under the drawing: make it plain that the drawing already IS the program, and where to see it.
  function drawSummary() {
    const drawn = prog.steps.filter(s => s.kind === 'move' && 'SAC'.includes(s.axis) || s.kind === 'diag').length;
    const all = prog.steps.length, others = all - drawn;
    const box = $('dSum');
    if (!all) { box.innerHTML = ''; return; }
    const what = drawn
      ? `Your drawing is <b>${drawn} step${drawn === 1 ? '' : 's'}</b> of the program${others ? `, plus ${others} other step${others === 1 ? '' : 's'} (cutter, pauses, pages…)` : ''}. Nothing to convert: the program updates as you draw.`
      : `The program has ${others} step${others === 1 ? '' : 's'} but no drawn moves yet.`;
    box.innerHTML = `<span style="flex:1;min-width:180px">${what}</span>
      <button class="btn small ghost" data-go="steps">Steps ▸</button><button class="btn small" data-go="file">View the file ▸</button>`;
  }
  $('dSum').addEventListener('click', e => { const b = e.target.closest('[data-go]'); if (b) showTab(b.dataset.go); });
  function moveLabel(dx, dy) {
    const f = C.fmt;
    if (Math.abs(dy) < 1e-9) return `S${f(dx)}`;
    if (Math.abs(dx) < 1e-9) return `A${f(dy)}`;
    return `H${f(dy)}V${f(dx)}`;
  }
  function nodeAt(e) {
    const cv = $('draw'), r = cv.getBoundingClientRect(), v = dv.view; if (!v) return null;
    const x = (e.clientX - r.left - v.ox) / v.sc, y = (v.oy - (e.clientY - r.top)) / v.sc;
    return [Math.round(x / grid) * grid, Math.round(y / grid) * grid];
  }
  const cvD = $('draw');
  cvD.addEventListener('pointerdown', e => { dv.down = true; cvD.setPointerCapture(e.pointerId); dv.hover = nodeAt(e); drawGrid(); });
  cvD.addEventListener('pointermove', e => { const n = nodeAt(e); if (!dv.hover || !n || n[0] !== dv.hover[0] || n[1] !== dv.hover[1]) { dv.hover = n; drawGrid(); } });
  cvD.addEventListener('pointerup', e => {
    if (!dv.down) return; dv.down = false;
    const n = nodeAt(e), tr = dv.view.tr;
    if (n) {
      const dx = +(n[0] - tr.x).toFixed(4), dy = +(n[1] - tr.y).toFixed(4);
      if (Math.abs(dx) > 1e-9 || Math.abs(dy) > 1e-9) {
        snapshot();
        const step = Math.abs(dy) < 1e-9 ? { kind: 'move', axis: 'S', v: dx } : Math.abs(dx) < 1e-9 ? { kind: 'move', axis: 'A', v: dy } : { kind: 'diag', h: dy, v: dx };
        // Merge with the previous move if it continues in the same direction.
        const last = prog.steps[prog.steps.length - 1];
        if (last && step.kind === 'move' && last.kind === 'move' && last.axis === step.axis && Math.sign(last.v) === Math.sign(step.v)) last.v = +(C.num(last.v) + step.v).toFixed(4);
        else prog.steps.push(step);
        sel = -1;
        changed(true);
      }
    }
    if (e.pointerType !== 'mouse') dv.hover = null;
    drawGrid();
  });
  cvD.addEventListener('pointerleave', () => { if (!dv.down) { dv.hover = null; drawGrid(); } });
  $('dUndo').onclick = $('bUndo').onclick = undo;
  $('dClear').onclick = () => {
    if (!prog.steps.some(s => s.kind === 'move' && 'SAC'.includes(s.axis) || s.kind === 'diag')) return;
    snapshot();
    prog.steps = prog.steps.filter(s => !(s.kind === 'move' && 'SAC'.includes(s.axis) || s.kind === 'diag'));
    sel = -1; changed(true); toast('Drawing cleared (Undo brings it back).');
  };

  // ---- preview -----------------------------------------------------------------------------------
  const pv = { t: 1, playing: false, raf: 0, trace: null };
  function renderPreview(recompute) {
    if (recompute || !pv.trace) pv.trace = C.tracePhysical(normalised());
    const tr = pv.trace;
    const cv = $('prev');
    const face = st().view === 'face';
    const w = cv.clientWidth || 400;
    // Extent
    let cMin = 0, cMax = 0;
    for (const s of tr.segs) { cMin = Math.min(cMin, s.c0, s.c1); cMax = Math.max(cMax, s.c0, s.c1); }
    if (cMax - cMin < 1e-9) { cMin -= 1; cMax += 1; }
    let H;
    const D = C.num(st().diam) > 0 ? C.num(st().diam) : 0;
    const unitsPerDeg = D ? Math.PI * D / 360 : 0;    // surface distance per degree of turn, in axis units
    if (face) H = Math.min(w, 460);
    else {
      const sx = (w - 38) / 360;
      const natural = D ? (cMax - cMin) * sx / unitsPerDeg + 36 : st().units === 'act' ? 220 : (cMax - cMin) * sx * tr.degPerSeg / tr.len + 36;
      H = Math.max(110, Math.min(D ? 420 : 320, natural + 24));
    }
    const { g, h } = fitCanvas(cv, H);
    g.clearRect(0, 0, w, h);
    const nTotal = tr.segs.length;
    const upto = pv.t * nTotal;
    let cur = null;
    const colour = (s, k) => s.step === sel && sel >= 0 ? '#ff6a3d' : (k > upto ? '#f7e3ad30' : (s.pen ? '#f7e3ad' : '#9cc7b8'));
    if (!face) {
      const m = 28, top = 14, bot = 22;
      let sx = (w - m - 10) / 360;
      const fit = (h - top - bot) / (cMax - cMin);
      let sy;
      if (D) {
        // Diameter known: draw in real units both ways (the true shape). If it's too tall to fit, shrink both,
        // so the 360° band gets narrower rather than the pattern squashed.
        sy = Math.min(fit, sx / unitsPerDeg);
        sx = sy * unitsPerDeg;
      } else {
        // No diameter: draw a segment the same size both ways, so the pattern keeps its drawn shape.
        sy = st().units === 'act' ? fit : Math.min(fit, sx * tr.degPerSeg / tr.len);
      }
      const cMid = (cMin + cMax) / 2, yMid = (h - bot + top) / 2;
      const X = a => m + a * sx, Y = c => yMid - (c - cMid) * sy;
      // ruler
      g.strokeStyle = '#2f6458'; g.fillStyle = '#9cc7b8'; g.font = '11px system-ui'; g.lineWidth = 1;
      for (let d = 0; d <= 360; d += 45) { g.beginPath(); g.moveTo(X(d), top); g.lineTo(X(d), h - bot); g.stroke(); g.fillText(d + '°', X(d) - 8, h - 6); }
      g.save(); g.beginPath(); g.rect(m, 0, w - m - 10, h); g.clip();
      let aMin = 0, aMax = 0; for (const s of tr.segs) { aMin = Math.min(aMin, s.a0, s.a1); aMax = Math.max(aMax, s.a0, s.a1); }
      const k0 = Math.floor(aMin / 360) - 1, k1 = Math.ceil(aMax / 360);
      g.lineCap = 'round'; g.lineJoin = 'round';
      tr.segs.forEach((s, k) => {
        const frac = Math.max(0, Math.min(1, upto - k));
        if (frac <= 0 && k > upto) { /* still draw dim */ }
        g.strokeStyle = colour(s, k + 1); g.lineWidth = s.step === sel ? 3.5 : 2.2; g.setLineDash(s.pen ? [] : [4, 3]);
        for (let kk = k0; kk <= k1; kk++) {
          const off = -kk * 360;
          g.beginPath(); g.moveTo(X(s.a0 + off), Y(s.c0)); g.lineTo(X(s.a1 + off), Y(s.c1)); g.stroke();
        }
        if (k < upto && k + 1 >= upto) cur = [s.a0 + (s.a1 - s.a0) * frac, s.c0 + (s.c1 - s.c0) * frac];
      });
      g.setLineDash([]); g.restore();
      if (pv.t >= 1 && tr.segs.length) { const s = tr.segs[tr.segs.length - 1]; cur = [s.a1, s.c1]; }
      if (cur) { const a = ((cur[0] % 360) + 360) % 360; dot(g, X(a), Y(cur[1])); }
      if (h >= 170) { g.fillStyle = '#9cc7b8'; g.save(); g.translate(11, h / 2 + 30); g.rotate(-Math.PI / 2);
      g.fillText(D ? `along the axis (${unitName()}, true shape)` : st().units === 'act' ? 'along the axis' : `along the axis (×${C.fmt(tr.len)})`, 0, 0); g.restore(); }
    } else {
      const cx = w / 2, cy = h / 2, R = Math.min(w, h) / 2 - 12, r0 = R * 0.38;
      const rr = c => r0 + (c - cMin) / (cMax - cMin) * (R - r0);
      const P = (a, c) => { const t = (a - 90) * Math.PI / 180; return [cx + rr(c) * Math.cos(t), cy + rr(c) * Math.sin(t)]; };
      g.strokeStyle = '#2f6458'; g.lineWidth = 1;
      for (const r of [r0, R]) { g.beginPath(); g.arc(cx, cy, r, 0, 7); g.stroke(); }
      g.lineCap = 'round'; g.lineJoin = 'round';
      tr.segs.forEach((s, k) => {
        g.strokeStyle = colour(s, k + 1); g.lineWidth = s.step === sel ? 3.5 : 2; g.setLineDash(s.pen ? [] : [4, 3]);
        const n = Math.max(1, Math.ceil(Math.abs(s.a1 - s.a0) / 2));
        g.beginPath();
        for (let j = 0; j <= n; j++) { const f = j / n; const [x, y] = P(s.a0 + (s.a1 - s.a0) * f, s.c0 + (s.c1 - s.c0) * f); j ? g.lineTo(x, y) : g.moveTo(x, y); }
        g.stroke();
        const frac = Math.max(0, Math.min(1, upto - k));
        if (k < upto && k + 1 >= upto) cur = [s.a0 + (s.a1 - s.a0) * frac, s.c0 + (s.c1 - s.c0) * frac];
      });
      g.setLineDash([]);
      if (pv.t >= 1 && tr.segs.length) { const s = tr.segs[tr.segs.length - 1]; cur = [s.a1, s.c1]; }
      if (cur) { const [x, y] = P(cur[0], cur[1]); dot(g, x, y); }
    }
    // markers for page commands etc. (first repeat only)
    const notes = [];
    if (tr.unknownRuns) notes.push('Some page runs (Move, Sync, Recip, MultiSync, or a Rose/Index without all its values) aren’t drawn.');
    if (!tr.segs.length) notes.push('No pattern moves to draw.');
    $('pNote').textContent = notes.join(' ');
    if (!pv.playing && sel < 0) {
      const c = lastEmit ? lastEmit.counts : C.segmentCounts(prog.steps);
      $('pRead').textContent = tr.segs.length
        ? `${tr.passes} repeat${tr.passes === 1 ? '' : 's'}` + (st().units === 'act' ? '.' : `; one segment = ${C.fmt(tr.degPerSeg)}° around and ${C.fmt(tr.len)} ${unitName()} along.`)
          + (D ? '' : ' Shape shown as drawn: enter the work diameter for the true shape.')
        : '';
    }
  }
  function dot(g, x, y) {
    g.fillStyle = '#e0b048'; g.strokeStyle = '#4a3208'; g.lineWidth = 2;
    g.beginPath(); g.arc(x, y, 6, 0, 7); g.fill(); g.stroke();
  }
  $('pScrub').addEventListener('input', e => {
    stopPlay(); pv.t = +e.target.value / 1000; renderPreview(false);
    const tr = pv.trace, k = Math.min(tr.segs.length - 1, Math.floor(pv.t * tr.segs.length));
    if (k >= 0 && pv.t < 1) { const s = tr.segs[k]; $('pRead').textContent = `Repeat ${s.pass + 1}, step ${s.step + 1}: ${C.describe(prog.steps[s.step], st())}`; }
  });
  function stopPlay() { pv.playing = false; cancelAnimationFrame(pv.raf); $('pPlay').textContent = '▶ Play'; }
  $('pPlay').onclick = () => {
    if (pv.playing) return stopPlay();
    pv.playing = true; $('pPlay').textContent = '❚❚ Pause';
    if (pv.t >= 1) pv.t = 0;
    const n = Math.max(1, pv.trace.segs.length);
    const dur = Math.min(20000, Math.max(5000, n * 120));
    let last = performance.now();
    const tick = now => {
      pv.t = Math.min(1, pv.t + (now - last) / dur); last = now;
      $('pScrub').value = Math.round(pv.t * 1000);
      renderPreview(false);
      const k = Math.min(n - 1, Math.floor(pv.t * n)), s = pv.trace.segs[k];
      if (s) $('pRead').textContent = `Repeat ${s.pass + 1}, step ${s.step + 1}: ${C.describe(prog.steps[s.step], st())}`;
      if (pv.t < 1 && pv.playing) pv.raf = requestAnimationFrame(tick); else stopPlay();
    };
    pv.raf = requestAnimationFrame(tick);
  };

  // ---- start ------------------------------------------------------------------------------------
  if (/^\/builder/.test(location.pathname)) $('monLink').classList.remove('hidden');
  if (!prog.settings) prog = clone(C.TEMPLATES[1].prog);
  $('bUndo').disabled = $('dUndo').disabled = true;
  let rz = 0;
  window.addEventListener('resize', () => { clearTimeout(rz); rz = setTimeout(() => { drawGrid(); renderPreview(false); }, 80); });
  if (window.matchMedia && matchMedia('(max-width:699px)').matches) $('setBox').open = false;
  renderAll();
})();
