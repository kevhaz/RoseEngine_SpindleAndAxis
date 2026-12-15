#!/usr/bin/env python3
"""Rule-driven Verdigris & Ivory theming for any ELFOS page, straight from the RE314 layout data (re314/*.json).

For a page it
  * works out each component's role from its type, place, colours and the page code
    (navigation plate, big button, enable plate, value dial, read-out, label, header, radio group, slider ...),
  * draws <prefix>_base / _normal / _pressed pictures (plus slider levers / progress-bar pictures it needs),
  * scans the page code, the other pages' code and Ed's Teensy firmware for things the theme affects
    (text set at run time, components hidden at run time, colour signals, xstr boxes),
  * writes a step-by-step guide and a run-time preview.

The hand-made pages (Main, One, Index, Move, Sync, MultiSync, Home, Number pad) keep their own generators; this one
is for the rest. Per-page touches (titles, decorations, special cases) live in PAGES at the bottom.

Usage: python3 gen_auto.py OUTDIR page [page ...]   e.g.  python3 gen_auto.py out pageRose pageZ
"""
import glob, html, json, math, os, re, sys
from gen_main import (SVG, lg, rg, plate, text as _text, icon, ICON, gear, rivet, mottle, to565,
                      W, H, INK, BRASS, BRASS_DN, RIM, IVORY, OX, GREEN, REDEN, REDEN_ON, TOPBAR, ENGRAVE)
import gen_home  # noqa: F401  (registers the second-level menu icons)
from page_kit import LIT, SMOKED, FONT_DIR, GLYPHS, rosette

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, 're314')
FIRMWARE = os.path.join(HERE, '..', '..', '..', '..', 'Teensy')

INK565, IVORYTXT565, ENGRAVE565, GREYTXT565, DARKRED565 = 10433, 65468, 63153, 33808, 43008
SOLID_IVORY, SOLID_BRASS, SOLID_BRASS_DN = 63387, 58761, 41926
PLAYFAIR = os.path.join(FONT_DIR, 'PlayfairDisplaySC-Bold.ttf')
OSWALD = os.path.join(FONT_DIR, 'Oswald-Medium.ttf')

NAV_ICONS = {'Home': 'Home', 'Main': 'Main', 'One': 'One', 'Index': 'Index', 'Move': 'Move', 'MultiSync': 'MultiSync',
             'Sync': 'Sync', 'Recip': 'Recip', 'Rose': 'Rose', 'Greek Key': 'Greek Key', 'Program': 'Program',
             '...': 'More', 'More': 'More', 'Geo': 'Geo'}


def esc(t):
    return html.escape(t, quote=False)


def text(s, x, y, t, size, color, **kw):
    _text(s, x, y, esc(t), size, color, **kw)


def rgb565(v):
    v = int(v or 0)
    return ((v >> 11) & 31) * 255 // 31, ((v >> 5) & 63) * 255 // 63, (v & 31) * 255 // 31


def colour_class(v):
    r, g, b = rgb565(v)
    if max(r, g, b) - min(r, g, b) < 18:
        if r > 238:
            return 'white'
        if r > 120:
            return 'grey'
        return 'dark'
    if r > 225 and g > 225 and b > 190:
        return 'white'            # cream / page colour
    if r > 230 and g > 200 and b < 200:
        return 'gold' if b < 90 else 'ivory'
    if r > 190 and g < 120 and b < 120:
        return 'red'
    if r > 220 and r - g >= 50 and r - b >= 50 and not (g > 200 and b < 90):
        return 'warn'             # pinks / salmons: Ed's warning shades
    if g > r + 30 and g > b:
        return 'green'
    if r > 200 and 120 <= g <= 200 and b < 140:
        return 'orange'
    return 'colour'


def fit_size(t, font_path, max_w, max_size, min_size=9):
    from PIL import ImageFont
    size = max_size
    while size > min_size:
        f = ImageFont.truetype(font_path, int(size))
        if f.getlength(t) <= max_w:
            return size
        size -= 0.5
    return min_size


# ---------------------------------------------------------------------------------------------------------------
class Page:
    def __init__(self, name, cfg):
        self.name, self.cfg = name, cfg
        d = json.load(open(os.path.join(DATA, name + '.json')))
        self.attrs = d.get(f'Page {name}', {}).get('Attributes', {})
        self.comps, self.code_by = [], {}
        for k, v in d.items():
            parts = k.split()
            typ, nm = ' '.join(parts[:-1]), parts[-1]
            ev = v.get('Events') or {}
            code = {e: '\n'.join(l for l in c.split('\n') if not l.strip().startswith('//')) for e, c in ev.items()}
            if code:
                self.code_by[(typ, nm)] = code
            a = v.get('Attributes', {})
            if typ.startswith(('Page', 'Variable', 'Timer')) or 'x' not in a:
                continue
            self.comps.append({'type': typ, 'name': nm, 'x': a['x'], 'y': a['y'], 'w': a['w'], 'h': a['h'], 'a': a})
        self.code = '\n'.join(c for cs in self.code_by.values() for c in cs.values())
        # other pages and the firmware, for things set from outside
        self.outside = ''
        for f in glob.glob(os.path.join(DATA, '*.json')):
            if os.path.basename(f) == name + '.json':
                continue
            dd = json.load(open(f))
            for v in dd.values():
                for c in (v.get('Events') or {}).values():
                    self.outside += c + '\n'
        self.firmware = ''
        for f in glob.glob(os.path.join(FIRMWARE, '*.ino')):
            self.firmware += open(f, errors='replace').read()
        self.overlay = self.attrs.get('sta', 1) != 1
        self.by_name = {c['name']: c for c in self.comps}
        self.classify()

    # ---- what the code does -------------------------------------------------------------------------------
    def dyn_txt(self, n):
        p = self.name
        return bool(re.search(rf'(?<![\w.]){re.escape(n)}\.txt=', self.code) or
                    re.search(rf'{p}\.{re.escape(n)}\.txt=', self.outside) or
                    re.search(rf'{p}\.{re.escape(n)}\.txt=', self.firmware))

    def dyn_pco(self, n):
        p = self.name
        return bool(re.search(rf'(?<![\w.]){re.escape(n)}\.pco=', self.code) or
                    re.search(rf'{p}\.{re.escape(n)}\.pco=', self.outside) or
                    re.search(rf'{p}\.{re.escape(n)}\.pco=', self.firmware))

    def hideable(self, n):
        return bool(re.search(rf'vis {re.escape(n)},0', self.code) or re.search(rf'vis {re.escape(n)},0', self.firmware))

    # ---- roles --------------------------------------------------------------------------------------------
    def classify(self):
        cs = self.comps
        page_bco = self.attrs.get('bco', 65501)
        self.topnav = sum(c['type'] in ('Button', 'Dual-state Button') and c['y'] <= 4 and c['h'] >= 60 and c['w'] < 200 for c in cs) >= 4
        for c in cs:
            a, t, n = c['a'], c['type'], c['name']
            x, y, w, h = c['x'], c['y'], c['w'], c['h']
            txt = str(a.get('txt', '') or '').replace('\r', ' ').replace('\n', ' ').strip()
            if txt == 'newtxt':
                txt = ''
            c['txt'] = txt
            c['dyn'] = self.dyn_txt(n)
            c['pco_dyn'] = self.dyn_pco(n)
            # one-character button captions are drawn in Ed's glyph fonts (arrows etc.): keep them as text
            c['glyph'] = t in ('Button', 'Dual-state Button') and 0 < len(txt) <= 2 and not txt.isdigit()
            c['hide'] = self.hideable(n)
            cls = colour_class(a.get('bco', page_bco)) if 'bco' in a else 'none'
            c['cls'] = cls
            role = 'leave'
            if t in ('Button', 'Dual-state Button'):
                if n.startswith(('bPlus', 'bMinus')):
                    role = 'pm'
                elif self.topnav and y <= 4 and h >= 60:
                    role = 'nav'
                elif h >= 95 and y >= 330:
                    role = 'big'
                elif t == 'Dual-state Button' and (txt in ('Disabled', 'Enabled') or a.get('bco') == 64430):
                    role = 'enable'
                elif (x <= 5 or x + w >= 795) and 45 <= h <= 80 and w >= 85 and not self.topnav:
                    role = 'side'
                elif t == 'Dual-state Button':
                    role = 'toggle'
                else:
                    role = 'button'
            elif t in ('Radio', 'Checkbox'):
                role = 'radio'
            elif t == 'Slider':
                role = 'slider'
            elif t == 'Progress Bar':
                role = 'progress'
            elif t in ('Picture', 'Hotspot', 'Crop'):
                role = 'leave'
            elif t in ('Text', 'Number', 'XFloat', 'Scrolling Text'):
                if t == 'Text' and y <= 2 and w >= 700 and h >= 60:
                    role = 'topbg'
                elif t == 'Text' and (h <= 8 or w <= 8):
                    role = 'sep'
                elif t == 'Text' and not txt and not c['dyn'] and w * h >= 9000:
                    role = 'group'
                elif t == 'Text' and w >= 450 and y <= 20 and h <= 60:
                    role = 'title'
                elif cls == 'gold' or (t == 'Text' and cls in ('colour', 'orange') and txt):
                    role = 'header'
                elif cls == 'ivory' or (t != 'Text' and cls in ('white', 'colour', 'orange', 'red')):
                    role = 'value'
                elif cls in ('grey', 'dark'):
                    role = 'readout'
                else:
                    role = 'label' if (txt or c['dyn']) else 'blank'
            c['role'] = role
            # draw the label into the picture, or keep the Nextion's text?
            c['draw_label'] = role in ('nav', 'side', 'button', 'toggle', 'label', 'header', 'title', 'big') \
                and bool(txt) and not c['dyn'] and not c['pco_dyn'] and not c['glyph']
            c['inverted'] = (t == 'Dual-state Button' and role == 'toggle' and colour_class(a.get('bco')) == 'green'
                             and colour_class(a.get('bco2')) != 'green')
            c['active'] = role in ('nav', 'side') and colour_class(a.get('bco')) == 'green'
        # radio groups: a radio/checkbox plus the small labels touching it on the same row -> one enamel plate
        self.groups = []
        for c in cs:
            if c['role'] != 'radio':
                continue
            r = [c['x'], c['y'], c['x'] + c['w'], c['y'] + c['h']]
            members = [c]
            changed = True
            while changed:
                changed = False
                for o in cs:
                    if o in members or o['role'] not in ('label', 'radio'):
                        continue
                    if o['role'] == 'label' and o['w'] > 140:
                        continue
                    ox0, oy0, ox1, oy1 = o['x'], o['y'], o['x'] + o['w'], o['y'] + o['h']
                    vy = min(oy1, r[3]) - max(oy0, r[1])
                    if vy < 0.5 * min(o['h'], r[3] - r[1]):
                        continue
                    gap = max(ox0 - r[2], r[0] - ox1)
                    if gap <= 8:
                        r = [min(r[0], ox0), min(r[1], oy0), max(r[2], ox1), max(r[3], oy1)]
                        members.append(o)
                        changed = True
            # merge with an existing group that overlaps
            merged = False
            for g in self.groups:
                gr = g['rect']
                vo = min(r[3], gr[3]) - max(r[1], gr[1])
                if vo >= 0.5 * min(r[3] - r[1], gr[3] - gr[1]) and not (r[2] + 6 < gr[0] or gr[2] + 6 < r[0]):
                    g['rect'] = [min(r[0], gr[0]), min(r[1], gr[1]), max(r[2], gr[2]), max(r[3], gr[3])]
                    g['members'] += [m for m in members if m not in g['members']]
                    merged = True
                    break
            if not merged:
                self.groups.append({'rect': r, 'members': members})
        for g in self.groups:
            for m in g['members']:
                m['in_group'] = True
        # a hideable part lying over a part that is always shown (e.g. a spare Geo button on the top bar) gets no art
        for c in cs:
            c['skip'] = False
            if not c['hide'] or c['role'] in ('leave', 'radio'):
                continue
            for o in cs:
                if o is c or o['hide'] or o['role'] in ('leave', 'topbg', 'group', 'blank'):
                    continue
                ix = max(0, min(c['x'] + c['w'], o['x'] + o['w']) - max(c['x'], o['x']))
                iy = max(0, min(c['y'] + c['h'], o['y'] + o['h']) - max(c['y'], o['y']))
                if ix * iy > 0.3 * min(c['w'] * c['h'], o['w'] * o['h']):
                    c['skip'] = True
                    break
        # xstr boxes painted on a solid colour (sta 1): give each a matching window in the pictures
        self.xstr = {}
        for (typ, nm), evs in self.code_by.items():
            for ev, code in evs.items():
                for l in code.split('\n'):
                    l = l.strip()
                    if not l.startswith('xstr '):
                        continue
                    p = [q.strip() for q in l[5:].split(',')]
                    if len(p) < 11:
                        continue
                    try:
                        x, y, w, h, font, pco, bco, xc, yc, sta = [int(q) for q in p[:10]]
                    except ValueError:
                        continue
                    if sta != 1:
                        continue
                    k = (x, y, w, h)
                    self.xstr.setdefault(k, {}).setdefault(bco, []).append((nm, ev))

    # ---- helpers for drawing ------------------------------------------------------------------------------
    def visible_in_base(self, c):
        return not c['hide']


# ---------------------------------------------------------------------------------------------------------------
def label_text(s, c, color, family=None, maxsize=None, engraved_=False):
    x, y, w, h, t = c['x'], c['y'], c['w'], c['h'], c['txt']
    short = len(t) <= 2 or (len(t) <= 3 and any(ch.isdigit() for ch in t)) or c.get('in_group')
    fam = 'Oswald' if (family == 'osw' or (family is None and short)) else 'Playfair Display SC'
    path = OSWALD if fam == 'Oswald' else PLAYFAIR
    size = fit_size(t, path, w - 8, maxsize or min(h * (0.62 if fam == 'Oswald' else 0.5), 26))
    kw = {'family': fam, 'weight': '500' if fam == 'Oswald' else 'bold'}
    if engraved_:
        kw.update(shadow='#0b1a16', spacing=0.5)
    text(s, x + w / 2, y + h / 2 + size * 0.36, t, size, color, **kw)


def draw(pg, kind):
    """kind: base / normal / pressed"""
    s = SVG()
    p = kind == 'pressed'
    full = kind != 'base'
    cfg = pg.cfg
    # background
    s.add(f'<rect width="{W}" height="{H}" fill="{s.grad(lg([(0, "#3a7266"), (1, "#20443d")]))}"/>')
    for cx, cy, r, n in cfg.get('gears', [(395, 500, 46, 14), (90, 520, 70, 18), (720, 520, 64, 16)]):
        s.add(f'<path d="{gear(cx, cy, r*0.82, r, n, r*0.35)}" fill="#163530" opacity=".35" fill-rule="evenodd"/>')
    if pg.topnav:
        s.add(f'<rect x="0" y="0" width="{W}" height="74" fill="{s.grad(lg([(0, TOPBAR[0]), (1, TOPBAR[1])]))}"/>')
        s.add(f'<rect x="0" y="72" width="{W}" height="3" fill="{s.grad(lg([(0, "#7d5a1c"), (.5, "#f6dc92"), (1, "#7d5a1c")], False))}"/>')
        # fill the gaps between nav plates with cogs / the ELFOS plaque
        navs = sorted([c for c in pg.comps if c['role'] == 'nav'], key=lambda c: c['x'])
        edges = [0] + [v for c in navs for v in (c['x'], c['x'] + c['w'])] + [W]
        gaps = [(edges[i], edges[i + 1]) for i in range(0, len(edges) - 1, 2) if edges[i + 1] - edges[i] >= 30]
        for i, (x0, x1) in enumerate(gaps):
            if i == 0 and x1 - x0 >= 50:
                plate(s, x0 + 3, 14, x1 - x0 - 6, 46, BRASS, rx=6, rivets=True, inset=0)
                text(s, (x0 + x1) / 2, 43, 'ELFOS', 12 if x1 - x0 >= 56 else 10, INK, spacing=0.5)
            else:
                cx, r = (x0 + x1) / 2, min(21, (x1 - x0) / 2 - 4)
                s.add(f'<path d="{gear(cx, 37, r*0.7, r, 12, r*0.3)}" fill="{s.grad(lg([(0, BRASS[0]), (1, BRASS[2])]))}" stroke="{RIM}" stroke-width="1.2" fill-rule="evenodd"/>')
    sides = [c for c in pg.comps if c['role'] == 'side']
    if sides:
        for col in ({'l': [c for c in sides if c['x'] <= 5], 'r': [c for c in sides if c['x'] > 5]}).values():
            if not col:
                continue
            x0 = min(c['x'] for c in col); x1 = max(c['x'] + c['w'] for c in col)
            s.add(f'<rect x="{x0}" y="0" width="{x1-x0}" height="{H}" fill="{s.grad(lg([(0, "#173a32"), (1, "#0e241f")]))}"/>')
            edge = x1 if x0 <= 5 else x0
            s.add(f'<rect x="{edge-2}" y="0" width="4" height="{H}" fill="{s.grad(lg([(0, "#7d5a1c"), (.5, "#f6dc92"), (1, "#7d5a1c")]))}"/>')
    for deco in cfg.get('decor', []):
        deco(s)

    def show(c):
        return (full or not c['hide']) and not c.get('skip')

    # group boxes and enamel plates first (things sit on them)
    for c in pg.comps:
        if c['role'] == 'group' and show(c):
            x, y, w, h = c['x'], c['y'], c['w'], c['h']
            s.add(f'<rect x="{x+2}" y="{y+2}" width="{w-4}" height="{h-4}" rx="8" fill="#173a32" stroke="{BRASS[1]}" stroke-width="3"/>')
    for g in pg.groups:
        if not full and all(m['hide'] for m in g['members']):
            continue
        x0, y0, x1, y1 = g['rect']
        s.add(f'<rect x="{x0-3}" y="{y0-3}" width="{x1-x0+6}" height="{y1-y0+6}" rx="8" fill="#ffffff" stroke="{BRASS[1]}" stroke-width="3"/>')
    for c in pg.comps:
        if not show(c):
            continue
        r, x, y, w, h = c['role'], c['x'], c['y'], c['w'], c['h']
        lab = c['draw_label']
        if r == 'nav':
            cols = BRASS_DN if p else (LIT if c['active'] else BRASS)
            plate(s, x, y, w, h, cols, pressed=p)
            off = 1 if p else 0
            nm = c['txt'] if c['txt'] else ''
            key = NAV_ICONS.get(nm)
            if key and key in ICON:
                s.add(icon(key, x + w / 2 - 15 + off, y + 9 + off, 30, INK, 1.9))
                text(s, x + w / 2 + off, y + 58 + off, 'More' if nm == '...' else nm, 11 if len(nm) > 7 else 12, INK, spacing=0.3)
            elif nm:
                size = fit_size(nm, PLAYFAIR, w - 14, 17)
                text(s, x + w / 2 + off, y + h / 2 + size * 0.36 + off, nm, size, INK)
        elif r == 'side':
            cols = BRASS_DN if p else (LIT if c['active'] else BRASS)
            plate(s, x + 2, y + 2, w - 4, h - 4, cols, pressed=p, rx=8)
            if lab:
                off = 1 if p else 0
                size = fit_size(c['txt'], PLAYFAIR, w - 22, 16)
                text(s, x + w / 2 + off, y + h / 2 + size * 0.36 + off, c['txt'], size, INK)
        elif r == 'big':
            stop = c['txt'].strip() == 'X'
            plate(s, x, y, w, h, BRASS_DN if p else BRASS, rx=14, pressed=p, rivets=True)
            cx, cy = x + w / 2, y + h / 2
            if stop:
                well = REDEN_ON if p else REDEN
            else:
                well = ('#8fd07a', '#2f6a22') if p else ('#a07a34', '#6a4a12')
            if w > 200 or lab:
                ww = w - 50
                s.add(f'<rect x="{cx-ww/2-3}" y="{cy-24}" width="{ww+6}" height="48" rx="24" fill="{RIM}"/>')
                s.add(f'<rect x="{cx-ww/2}" y="{cy-21}" width="{ww}" height="42" rx="21" fill="{s.grad(rg([(0, well[0]), (1, well[1])], .5, .35, .9))}"/>')
                if lab:
                    size = fit_size(c['txt'], PLAYFAIR, ww - 20, 24)
                    text(s, cx, cy + size * 0.36, c['txt'], size, '#fff6e0' if p else '#2a1a06')
            else:
                rr = min(40, h / 2 - 10)
                s.add(f'<circle cx="{cx}" cy="{cy}" r="{rr+3}" fill="{RIM}"/>')
                s.add(f'<circle cx="{cx}" cy="{cy}" r="{rr}" fill="{s.grad(rg([(0, well[0]), (1, well[1])], .5, .35, .75))}"/>')
        elif r == 'enable':
            plate(s, x, y, w, h, GREEN if p else OX, rx=8, rim=BRASS[1], inset=2 if h < 45 else 3)
        elif r in ('button', 'toggle', 'pm'):
            lit = p and r == 'toggle'
            if c.get('inverted'):
                lit = p   # drawn the same; the guide swaps picc / picc2
            green = r == 'toggle' and colour_class(c['a'].get('bco2')) == 'green' or c.get('inverted')
            cols = (GREEN if green else LIT) if lit else (BRASS_DN if p else BRASS)
            plate(s, x, y, w, h, cols, rx=6 if h < 45 else 8, pressed=p and not lit, inset=2 if h < 40 else 3)
            if lab:
                off = 1 if p and not lit else 0
                ink = '#fff6e0' if (lit and green) else INK
                tmp = dict(c, x=c['x'] + off, y=c['y'] + off, w=c['w'] - 6)
                tmp['x'] += 3
                label_text(s, tmp, ink, maxsize=min(h * 0.5, 22))
        elif r == 'title':
            plate(s, x, y, w, h, BRASS, rx=8, rivets=True, inset=2)
            if lab:
                label_text(s, c, INK, family='play', maxsize=min(h * 0.55, 24))
        elif r == 'header':
            plate(s, x, y, w, h, ('#f6dc92', '#c99a3c', '#8a6216'), rx=5, inset=1)
            if lab:
                label_text(s, c, INK, maxsize=min(h * 0.55, 18))
        elif r == 'value':
            s.add(f'<rect x="{x+2}" y="{y+2}" width="{w-4}" height="{h-4}" rx="{min(8, h/4)}" fill="{s.grad(rg([(0, IVORY[0]), (1, IVORY[1])], .5, .3, .8))}" stroke="{BRASS[1]}" stroke-width="{3 if h >= 30 else 2}"/>')
        elif r == 'readout':
            s.add(f'<rect x="{x+2}" y="{y+2}" width="{w-4}" height="{h-4}" rx="{min(8, h/4)}" fill="{s.grad(rg([(0, SMOKED[0]), (1, SMOKED[1])], .5, .3, .8))}" stroke="{BRASS[1]}" stroke-width="{3 if h >= 30 else 2}"/>')
        elif r == 'label':
            if lab:
                if c.get('in_group'):
                    label_text(s, c, '#111111', maxsize=min(c['h'] * 0.6, 22))
                elif pg.cfg.get('style') == 'setup':
                    s.add(f'<rect x="{x+2}" y="{y+3}" width="{w-4}" height="{h-6}" rx="4" fill="{s.grad(lg([(0, "#3d6f62"), (1, "#24493f")]))}" stroke="{BRASS[2]}" stroke-width="1.2"/>')
                    label_text(s, dict(c, w=w - 6, x=x + 3), ENGRAVE, maxsize=min(h * 0.5, 18), engraved_=True)
                else:
                    label_text(s, c, ENGRAVE, maxsize=min(h * 0.55, 20), engraved_=True)
        elif r == 'sep':
            vertical = h > w
            s.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{s.grad(lg([(0, "#7d5a1c"), (.5, "#f6dc92"), (1, "#7d5a1c")], not vertical))}"/>')
        elif r == 'slider':
            horizontal = w > h
            if horizontal:
                s.add(f'<rect x="{x+1}" y="{y+4}" width="{w-2}" height="{h-8}" rx="8" fill="{s.grad(lg([(0, "#d8ccac"), (.5, "#fffaf0"), (1, "#d8ccac")]))}" stroke="{BRASS[1]}" stroke-width="4"/>')
                for k in range(1, 10):
                    tx = x + 8 + k * (w - 16) / 10
                    s.add(f'<path d="M{tx:.1f} {y+8}v6M{tx:.1f} {y+h-14}v6" stroke="#8a7a5a" stroke-width="1.2"/>')
            else:
                s.add(f'<rect x="{x+4}" y="{y+1}" width="{w-8}" height="{h-2}" rx="8" fill="{s.grad(lg([(0, "#d8ccac"), (.5, "#fffaf0"), (1, "#d8ccac")], False))}" stroke="{BRASS[1]}" stroke-width="4"/>')
                for k in range(1, 10):
                    ty = y + 8 + k * (h - 16) / 10
                    s.add(f'<path d="M{x+12} {ty:.1f}h10M{x+w-22} {ty:.1f}h10" stroke="#8a7a5a" stroke-width="1.2"/>')
        elif r == 'progress':
            s.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{h/2}" fill="#0e1f19" stroke="{RIM}" stroke-width="1"/>')
    # xstr windows
    for (x, y, w, h), cols in pg.xstr.items():
        if len(cols) != 1:
            continue
        inside_hidden = any(c['hide'] and c['x'] <= x and c['y'] <= y and x + w <= c['x'] + c['w'] and y + h <= c['y'] + c['h'] for c in pg.comps)
        if inside_hidden and not full:
            continue
        s.add(f'<rect x="{x-2}" y="{y-2}" width="{w+4}" height="{h+4}" rx="3" fill="{BRASS[1]}" stroke="{RIM}" stroke-width="1"/>')
    return mottle(s.render())


def protect_list(pg, full):
    out = []
    for c in pg.comps:
        if c['role'] == 'radio' and (full or not c['hide']):
            out.append((c['x'], c['y'], c['w'], c['h'], (255, 255, 255)))
    for (x, y, w, h), cols in pg.xstr.items():
        if len(cols) == 1:
            out.append((x, y, w, h, rgb565(next(iter(cols)))))
    return out


def write_pictures(pg, out, prefix):
    from PIL import ImageDraw
    os.makedirs(out, exist_ok=True)
    for kind in ('base', 'normal', 'pressed'):
        im = draw(pg, kind)
        d = ImageDraw.Draw(im)
        rects = []
        for (x, y, w, h, col) in protect_list(pg, kind != 'base'):
            d.rectangle((x, y, x + w - 1, y + h - 1), fill=col)
            rects.append((x, y, w, h))
        to565(im, rects).save(f'{out}/{prefix}_{kind}.png')
    # slider levers / progress pictures this page needs
    extra = []
    for c in pg.comps:
        if c['role'] == 'slider':
            horizontal = c['w'] > c['h']
            lw, lh = (22, c['h']) if horizontal else (c['w'], 22)
            nm = 'thumb' if (lw, lh) == (80, 22) else f'thumb_{lw}x{lh}'
            if not os.path.exists(f'{out}/{nm}.png') and nm != 'thumb':
                s = SVG()
                if horizontal:
                    s.add(f'<rect x="1" y="0" width="{lw-2}" height="{lh}" rx="3" fill="{s.grad(lg([(0, "#fff0b8"), (.5, "#c99a3c"), (1, "#7d5a1c")], False))}" stroke="{RIM}" stroke-width="1.5"/>')
                    for k in range(3):
                        s.add(f'<path d="M{lw/2-3+k*3} 6v{lh-12}" stroke="#4a3208" stroke-width="1"/>')
                else:
                    s.add(f'<rect x="0" y="1" width="{lw}" height="{lh-2}" rx="3" fill="{s.grad(lg([(0, "#fff0b8"), (.5, "#c99a3c"), (1, "#7d5a1c")]))}" stroke="{RIM}" stroke-width="1.5"/>')
                    for k in range(3):
                        s.add(f'<path d="M6 {lh/2-3+k*3}h{lw-12}" stroke="#4a3208" stroke-width="1"/>')
                im = s.render().crop((0, 0, lw, lh)).convert('RGB')
                to565(im).save(f'{out}/{nm}.png')
            c['thumb'] = (nm.upper(), lw, lh)
        if c['role'] == 'progress':
            if (c['w'], c['h']) == (605, 10):
                c['prog'] = ('PROG_EMPTY', 'PROG_FULL')
            else:
                c['prog'] = (f'PROG_EMPTY_{c["w"]}X{c["h"]}', f'PROG_FULL_{c["w"]}X{c["h"]}')
    return extra


# ---------------------------------------------------------------------------------------------------------------
def recolour(v, role):
    """the text colour that carries the same signal as Ed's background colour v"""
    cl = colour_class(v)
    if cl == 'red':
        return v
    if cl in ('orange', 'warn'):
        return DARKRED565
    if cl == 'grey':
        return GREYTXT565
    if cl == 'green':
        return 2016 if role in ('value', 'readout') else INK565
    return ENGRAVE565 if role == 'label' else INK565


ESTOP_NOTE = "**E-stop and limit warnings:** build the Teensy firmware with `ESTOP_TEXT_COLOUR` switched on (in `5Rose_C_Defines.h`; it's already on in the `esp32-monitor` build). The big buttons' text then turns red during an E-stop or limit warning, since a picture button can't show a red background, and pressing Stop sets it back."


def theme_pco(c):
    """The text colour a picture button is given in the guide, or None if it shows no text of its own.
    A crop-image button has no bco/bco2, so Ed's lines that set them must become pco (or go)."""
    r = c['role']
    keep = not c['draw_label'] and (c['txt'] or c['dyn'])
    if not keep or (r == 'nav' and c['txt'] in NAV_ICONS):
        return None
    if r == 'big':
        return 65468 if (c['txt'].strip() == 'X') else INK565
    if r == 'enable':
        return 65468
    if r in ('button', 'pm') or (r == 'toggle' and not c['inverted']):
        return INK565
    return None


def guide(pg, prefix, title):
    P = prefix.upper()
    rows, notes = [], []
    pc = lambda c: c['role'] in ('big',) and c['txt'].strip() == 'X'
    def addrow(names, sta, picc, picc2, other):
        rows.append((names, sta, picc, picc2, other))
    groups = {}
    for c in pg.comps:
        r = c['role']
        if r in ('leave',) or c['type'] in ('Hotspot',) or c.get('skip'):
            continue
        key = None
        keep = not c['draw_label'] and (c['txt'] or c['dyn'])
        tx = '**txt = empty**' if c['draw_label'] else ('Keep txt and font.' if keep else '')
        if r == 'nav':
            key = ('crop image', f'{P}_NORMAL', f'{P}_PRESSED', '**txt = empty**' if c['txt'] in NAV_ICONS else tx, 'Navigation plates')
        elif r == 'side':
            key = ('crop image', f'{P}_NORMAL', f'{P}_PRESSED', tx, 'Menu plates')
        elif r == 'big':
            col = 65468 if pc(c) else INK565
            key = ('crop image', f'{P}_NORMAL', f'{P}_PRESSED', (f'pco = {col}, pco2 = {col}. ' + tx).strip(), 'Big buttons')
        elif r == 'enable':
            key = ('crop image', f'{P}_NORMAL', f'{P}_PRESSED', 'pco = 65468, pco2 = 65468. Keep txt.', 'Enable')
        elif r in ('button', 'pm'):
            key = ('crop image', f'{P}_NORMAL', f'{P}_PRESSED', (f'pco = {INK565}, pco2 = {INK565}. ' + tx).strip() if keep else tx, 'Buttons')
        elif r == 'toggle':
            if c['inverted']:
                key = ('crop image', f'**{P}_PRESSED**', f'**{P}_NORMAL**', (tx + ' Pictures swapped on purpose: Ed lights this one at val 0.').strip(), 'Toggles (lit at val 0)')
            else:
                key = ('crop image', f'{P}_NORMAL', f'{P}_PRESSED', (f'pco = {INK565}, pco2 = {INK565}. ' + tx).strip() if keep else tx, 'Toggles')
        elif r in ('value', 'readout'):
            key = ('crop image', f'{P}_NORMAL', 'n/a', f'pco = {INK565}', 'Values' if r == 'value' else 'Read-outs')
        elif r == 'label':
            if c['draw_label']:
                key = ('crop image', f'{P}_NORMAL', 'n/a', '**txt = empty**', 'Labels')
            else:
                col = 4226 if c.get('in_group') else ENGRAVE565
                key = ('crop image', f'{P}_NORMAL', 'n/a', f'pco = **{col}**. Keep txt and font (the code sets it).', 'Labels set by the code')
        elif r in ('header', 'title'):
            key = ('crop image', f'{P}_NORMAL', 'n/a', '**txt = empty**' if c['draw_label'] else f'pco = {INK565}. Keep txt.', 'Headings')
        elif r in ('sep', 'topbg', 'group', 'blank'):
            key = ('crop image', f'{P}_NORMAL', 'n/a', '**txt = empty**' if c['txt'] else 'none', 'Panels and dividers')
        elif r == 'slider':
            nm, lw, lh = c['thumb']
            key = ('crop image', f'{P}_NORMAL', 'n/a', f'psta = image, cursor picture = {nm}, wid {lw}, hig {lh}', 'Sliders')
        elif r == 'progress':
            e, f = c['prog']
            key = ('**image**', 'n/a', 'n/a', f'bpic = {e}, ppic = {f}', 'Progress bar')
        elif r == 'radio':
            if c['a'].get('bco') != 65535:
                key = ('*radio*', '', '', '**bco = 65535** (white), so it sits cleanly on its enamel plate', 'Radios / checkboxes to whiten')
            else:
                key = ('*leave*', '', '', 'Already white; sits on its enamel plate', 'Radios / checkboxes')
        if key:
            groups.setdefault(key, []).append(c['name'])
    # code changes
    changes = {}
    crop_roles = {'nav', 'side', 'big', 'enable', 'button', 'pm', 'toggle', 'value', 'readout', 'label', 'header', 'title', 'sep', 'group', 'blank', 'topbg'}
    for (typ, owner), evs in pg.code_by.items():
        for ev, code in evs.items():
            for m in re.finditer(r'(?<![\w.])(\w+)\.bco=(\d+)', code):
                n, v = m.group(1), int(m.group(2))
                c = pg.by_name.get(n)
                if not c or c['role'] not in crop_roles:
                    continue
                changes.setdefault((n, v), []).append(f'{owner} {ev.replace(" Event", "")}')
    crows = []
    for (n, v), where in sorted(changes.items()):
        c = pg.by_name[n]
        if c['role'] == 'big':
            to = f'`{n}.pco={65468 if pc(c) else INK565}`' if colour_class(v) not in ('red', 'orange') or v != 55715 else f'`{n}.pco=55715`'
            if v == 55715:
                to = f'`{n}.pco=55715`'
        elif c['role'] in ('button', 'nav', 'side', 'enable', 'toggle', 'pm'):
            col = theme_pco(c)
            to = (f'`{n}.pco={col}`' if col is not None else
                  '**delete the line** (its label is in the picture, and a picture button has no bco)')
        else:
            to = f'`{n}.pco={recolour(v, c["role"])}`'
        uniq = sorted(set(where))
        crows.append((f'`{n}.bco={v}`', to, ', '.join(uniq) + (f' ({len(where)} lines)' if len(where) > 1 else '')))
    # xstr conflicts
    xconf = [(k, v) for k, v in pg.xstr.items() if len(v) > 1]
    # firmware colour writes
    fw = sorted(set(re.findall(rf'{pg.name}\.(\w+)\.(bco|pco)=', pg.firmware)))
    L = []
    L.append(f'# Verdigris & Ivory theme: {title} ({pg.name})\n')
    L.append("For Ed's `RE314.HMI` (ELFOS v314). Work in your themed copy, e.g. `RE314_Verdigris.HMI`.\n")
    if pg.cfg.get('intro'):
        L.append(pg.cfg['intro'] + '\n')
    L.append('## 1. Import the pictures\n')
    L.append('| Picture | ID |\n|---|---|')
    for k in ('base', 'normal', 'pressed'):
        L.append(f'| `{prefix}_{k}.png` → {P}_{k.upper()} | ___ |')
    extra_pics = sorted({c['thumb'][0] for c in pg.comps if c.get('thumb') and c['thumb'][0] != 'THUMB'})
    for e in extra_pics:
        L.append(f'| `{e.lower()}.png` → {e} | ___ |')
    L.append('')
    shared = []
    if any(c.get('thumb') and c['thumb'][0] == 'THUMB' for c in pg.comps):
        shared.append('THUMB')
    if any(c.get('prog') == ('PROG_EMPTY', 'PROG_FULL') for c in pg.comps):
        shared += ['PROG_EMPTY', 'PROG_FULL']
    if shared:
        L.append(f'{", ".join(shared)} {"is" if len(shared) == 1 else "are"} already in the project from the other pages. Reuse '
                 f'{"its ID" if len(shared) == 1 else "their IDs"}.\n')
    L.append(f'## 2. Attributes on {pg.name}\n')
    L.append(f'**The page:** sta = **image**, pic = **{P}_BASE**.\n')
    L.append('| Components | sta | picc | picc2 | Other changes |\n|---|---|---|---|---|')
    order = ['Navigation plates', 'Menu plates', 'Big buttons', 'Enable', 'Toggles', 'Toggles (lit at val 0)', 'Buttons',
             'Values', 'Read-outs', 'Headings', 'Labels', 'Labels set by the code', 'Panels and dividers', 'Sliders',
             'Progress bar', 'Radios / checkboxes to whiten', 'Radios / checkboxes']
    for o in order:
        for (sta, picc, picc2, other, cat), names in groups.items():
            if cat != o:
                continue
            L.append(f'| **{" ".join(names)}** ({cat.lower()}) | {sta} | {picc} | {picc2} | {other} |')
    left = [c['name'] for c in pg.comps if (c['role'] == 'leave' or c.get('skip')) and c['type'] not in ('Hotspot',)]
    if left:
        L.append(f'| **{" ".join(left)}** | *leave* | | | Pictures, and parts the page keeps hidden, keep their own look |')
    L.append('')
    L.append(f'## 3. Code changes on {pg.name}\n')
    if crows:
        L.append('Background colours used as signals become text colours.\n')
        L.append('| Change | To | Where |\n|---|---|---|')
        for a, b, wh in crows:
            L.append(f'| {a} | {b} | {wh} |')
        L.append('')
    else:
        L.append('None: nothing on this page changes a themed component\'s background colour.\n')
    if pg.xstr:
        if xconf:
            L.append('**Value boxes painted by `xstr`:** most have a matching window drawn in the pictures, so their lines need no '
                     'change. These positions are painted in more than one colour, so their lines need editing: replace the colour '
                     f'number with `{P}_NORMAL` and the last number before the text (`1`) with `0`:\n')
            for (x, y, w, h), cols in xconf:
                L.append(f'- `xstr {x},{y},{w},{h},…`: ' + '; '.join(f'colour {v} in {", ".join(sorted({f"{o} {e}" for o, e in ws}))}' for v, ws in cols.items()))
            L.append('')
        else:
            L.append(f'**No `xstr` changes:** the pictures have a window drawn exactly where each of this page\'s `xstr` lines paints its box, in the same colour.\n')
    L.append('## 4. Teensy firmware\n')
    if fw:
        L.append('The firmware writes these colours to this page: ' + ', '.join(f'`{n}.{a}`' for n, a in fw) +
                 '. The Nextion rejects a `bco` write to a picture-backed component at run time (it has no effect).\n')
        if any(c['role'] == 'big' for c in pg.comps):
            L.append(ESTOP_NOTE + '\n')
    elif any(c['role'] == 'big' for c in pg.comps):
        L.append(ESTOP_NOTE + '\n')
    else:
        L.append('No firmware changes needed for this page.\n')
    L.append('## 5. Check in Debug\n')
    L.append('- [ ] Every button shows its plate; pressing one shows the pressed plate.')
    L.append('- [ ] Values show on ivory, read-outs on smoked parchment; nothing has a leftover coloured box.')
    if pg.groups:
        L.append('- [ ] Radios and checkboxes sit cleanly on their white enamel plates.')
    if any(c['hide'] for c in pg.comps):
        L.append('- [ ] Things the page hides (' + ', '.join(sorted({c["name"] for c in pg.comps if c["hide"]})[:12]) +
                 ('…' if sum(c['hide'] for c in pg.comps) > 12 else '') + ') leave clean patina or enamel when hidden.')
    for extra in pg.cfg.get('checks', []):
        L.append(f'- [ ] {extra}')
    return '\n'.join(L) + '\n'


# ---------------------------------------------------------------------------------------------------------------
def preview(pg, out, prefix):
    from PIL import Image, ImageDraw, ImageFont
    import io, cairosvg
    B = Image.open(f'{out}/{prefix}_base.png').convert('RGBA')
    N = Image.open(f'{out}/{prefix}_normal.png').convert('RGBA')
    Pp = Image.open(f'{out}/{prefix}_pressed.png').convert('RGBA')
    im = B.copy()
    for c in pg.comps:
        if c['role'] in ('leave', 'radio') or c['type'] == 'Hotspot':
            continue
        x, y, w, h = c['x'], c['y'], c['w'], c['h']
        src = N
        if c.get('inverted'):
            src = Pp
        if c['role'] == 'progress':
            continue
        im.paste(src.crop((x, y, x + w, y + h)), (x, y))
    d = ImageDraw.Draw(im)
    F = lambda sz: ImageFont.truetype(os.path.join(FONT_DIR, 'DejaVuSans-Bold.ttf'), int(sz))
    glyph_svg = ''
    for c in pg.comps:
        x, y, w, h = c['x'], c['y'], c['w'], c['h']
        r = c['role']
        if r == 'radio':
            cx, cy = x + w / 2, y + h / 2
            rr = min(w, h) / 2 - 8
            if c['type'] == 'Checkbox':
                d.rectangle((cx - rr, cy - rr, cx + rr, cy + rr), outline=(30, 30, 30), width=2)
            else:
                d.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), outline=(30, 30, 30), width=3)
            continue
        if r == 'progress':
            from PIL import Image as I
            d.rounded_rectangle((x, y, x + w, y + h), radius=h / 2, fill=(14, 31, 25))
            d.rounded_rectangle((x, y, x + int(w * 0.4), y + h), radius=h / 2, fill=(224, 176, 72))
            continue
        if r == 'slider':
            th = Image.new('RGBA', (w, 22) if h > w else (22, h), (201, 154, 60, 255))
            if h > w:
                im.paste(th, (x, y + int(h * 0.45)))
            else:
                im.paste(th, (x + int(w * 0.6), y))
            continue
        if c.get('glyph') and r != 'big' and c['txt'] in GLYPHS:
            sc = min(w, h) / 40
            glyph_svg += (f'<g transform="translate({x+w/2-12*sc},{y+h/2-12*sc}) scale({sc})" fill="none" stroke="{INK}" stroke-width="2.6" '
                          f'stroke-linecap="round" stroke-linejoin="round"><path d="{GLYPHS[c["txt"]]}"/></g>')
            continue
        if r == 'big' and len(c['txt']) <= 2 and c['txt'] in GLYPHS:
            col = '#fff3e0' if c['txt'] == 'X' else INK
            glyph_svg += (f'<g transform="translate({x+w/2-24},{y+h/2-24}) scale(2)" fill="none" stroke="{col}" stroke-width="2.6" '
                          f'stroke-linecap="round" stroke-linejoin="round"><path d="{GLYPHS[c["txt"]]}"/></g>')
            continue
        keep = not c['draw_label'] and (c['txt'] or c['dyn'] or c['type'] in ('Number', 'XFloat')) and r not in ('leave', 'topbg', 'sep', 'group')
        if not keep:
            continue
        t = c['txt'] or ('0' if r in ('value', 'readout') else '')
        if c['type'] in ('Number', 'XFloat'):
            t = str(c['a'].get('val', 0))
        if not t:
            continue
        if r == 'enable':
            colr = (255, 248, 232)
        elif r == 'label':
            colr = (17, 17, 17) if c.get('in_group') else (243, 215, 138)
        else:
            colr = (20, 12, 4)
        size = max(10, min(h * 0.45, 20))
        d.text((x + w / 2, y + h / 2), t[:24], font=F(size), fill=colr, anchor='mm')
    if glyph_svg:
        png = cairosvg.svg2png(bytestring=f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}">{glyph_svg}</svg>'.encode())
        im = Image.alpha_composite(im, Image.open(io.BytesIO(png)).convert('RGBA'))
    im.convert('RGB').save(f'{out}/preview_{prefix}.png')


# ---------------------------------------------------------------------------------------------------------------
from page_auto_cfg import PAGES  # noqa: E402


def build(name, out):
    cfg = PAGES[name]
    pg = Page(name, cfg)
    prefix = cfg['prefix']
    if pg.overlay:
        md = overlay_guide(pg, cfg)
        open(f'{out}/THEME_{prefix.upper()}_GUIDE.md', 'w').write(md)
        return pg
    write_pictures(pg, out, prefix)
    open(f'{out}/THEME_{prefix.upper()}_GUIDE.md', 'w').write(guide(pg, prefix, cfg['title']))
    preview(pg, out, prefix)
    return pg


def overlay_guide(pg, cfg):
    L = [f'# Verdigris & Ivory theme: {cfg["title"]} ({pg.name})\n',
         "For Ed's `RE314.HMI` (ELFOS v314).\n",
         'This page is a pop-up: it has no background of its own (page sta is not "solid colour"), so the page '
         'underneath stays visible. A full-page picture would hide that, so here the theme is colours only.\n',
         '| Components | Change |\n|---|---|']
    for c in pg.comps:
        r = c['role']
        if c['type'] in ('Button', 'Dual-state Button'):
            L.append(f'| **{c["name"]}** | bco = **{SOLID_BRASS}** (brass), bco2 = **{SOLID_BRASS_DN}**, pco = {INK565}, pco2 = {IVORYTXT565} |')
        elif c['type'] in ('Text', 'Number', 'Scrolling Text', 'XFloat'):
            if colour_class(c['a'].get('bco')) == 'gold' or r == 'header':
                L.append(f'| **{c["name"]}** | bco = **{SOLID_BRASS}**, pco = {INK565} |')
            else:
                L.append(f'| **{c["name"]}** | bco = **{SOLID_IVORY}** (ivory), pco = {INK565} |')
    L.append('\nNo code or firmware changes.\n')
    return '\n'.join(L) + '\n'


if __name__ == '__main__':
    out = sys.argv[1]
    for name in sys.argv[2:]:
        pg = build(name, out)
        roles = {}
        for c in pg.comps:
            roles.setdefault(c['role'], []).append(c['name'])
        print(name, {k: len(v) for k, v in roles.items()}, 'groups', len(pg.groups), 'xstr', len(pg.xstr))
