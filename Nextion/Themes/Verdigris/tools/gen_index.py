#!/usr/bin/env python3
"""Verdigris & Ivory theme for ELFOS pageIndex. Writes index_base.png, index_normal.png, index_pressed.png,
prog_empty.png and prog_full.png (progress bar). Rectangles from RE313c.HMI, with the +/- slider buttons
(layout A) added."""
import math, sys
from gen_main import (SVG, lg, rg, plate, text, icon, gear, rivet, mottle, to565,
                      W, H, INK, BRASS, BRASS_DN, RIM, IVORY, OX, GREEN, REDEN, REDEN_ON, TOPBAR, ENGRAVE)

OUT = sys.argv[1] if len(sys.argv) > 1 else 'out'

NAV = {'b110': (0, 2, 80, 70, 'Home'), 'b100': (140, 2, 100, 70, 'Main'), 'b101': (240, 2, 100, 70, 'One'),
       'b102': (340, 2, 100, 70, 'Index'), 'b103': (440, 2, 100, 70, 'Move'), 'b203': (540, 2, 125, 70, 'MultiSync'),
       'b2': (720, 2, 80, 70, 'More')}
ACTIVE = 'b102'
BIG = {'bt2': (96, 375, 150, 105), 'bt1': (248, 375, 150, 105), 'bt0': (400, 375, 150, 105), 'bt3': (552, 375, 150, 105)}
STOP = {'bt1'}
ENABLE = {'bt10': (0, 78, 105, 50), 'bt11': (695, 78, 105, 50)}
SYNC = (220, 78, 105, 50)
T2 = (110, 78, 105, 50)
NUMS = {'n51': (0, 134, 80, 33), 'n53': (720, 134, 80, 33), 'n52': (0, 447, 80, 33), 'n54': (720, 447, 80, 33)}
SLIDERS = {'h1': (0, 194, 80, 226), 'h0': (720, 194, 80, 226)}
PM = {'bPlus_1': (0, 167, 80, 27), 'bMinus_1': (0, 420, 80, 27), 'bPlus_0': (720, 167, 80, 27), 'bMinus_0': (720, 420, 80, 27)}
STRIP = (323, 75, 353, 56)                       # white enamel: Spindle / M3 / M4 selector
SET_PLATE = (93, 139, 341, 48)                   # white enamel: index sets 1-5
DIV_PLATE = (111, 196, 187, 48)                  # Div / Deg
FIX_PLATE = (473, 196, 214, 48)                  # Fixed / File
RADIOS = {'r0': (428, 78, 50, 50), 'r3': (527, 78, 50, 50), 'r4': (622, 78, 50, 50),
          'r11': (113, 142, 42, 42), 'r12': (182, 142, 42, 42), 'r13': (251, 142, 42, 42), 'r14': (320, 142, 42, 42),
          'r15': (389, 142, 42, 42), 'r20': (155, 199, 42, 42), 'r21': (252, 199, 42, 42),
          'r31': (530, 199, 42, 42), 'r32': (635, 199, 42, 42)}
# labels drawn into the pictures (their txt is emptied in the editor)
STATIC_LBL = {'t16': (325, 78, 103, 50, 'Spindle', 'serif'),
              't12': (97, 142, 15, 42, '1', 'osw'), 't4': (166, 142, 15, 42, '2', 'osw'), 't10': (235, 142, 15, 42, '3', 'osw'),
              't13': (304, 142, 15, 42, '4', 'osw'), 't14': (373, 142, 15, 42, '5', 'osw'),
              't11': (115, 199, 35, 42, 'Div', 'small'), 't20': (213, 199, 35, 42, 'Deg', 'small'),
              't6': (477, 199, 50, 42, 'Fixed', 'small'), 't8': (582, 199, 50, 42, 'File', 'small'),
              't15': (178, 256, 120, 30, 'Index', 'engr'), 't5': (472, 256, 120, 30, 'Next Index', 'engr')}
HIDE_LBL = {'t17': (479, 78, 47, 50, 'M3', 'osw'), 't18': (573, 78, 47, 50, 'M4', 'osw'),
            't9': (432, 142, 47, 42, 'File', 'engr')}
T3 = (325, 256, 120, 30)                         # Divisions / Degrees: text set at run time, keeps its font
READ = {'n1': (178, 283, 120, 42), 't7': (325, 283, 120, 42), 'n0': (472, 283, 120, 42)}
FILENAME = (480, 142, 225, 42)
PROG = (96, 364, 605, 10)


def label(s, x, y, w, h, t, kind):
    if kind == 'serif':
        text(s, x + w / 2, y + 33, t, 20, '#111111')
    elif kind == 'osw':
        text(s, x + w / 2, y + h / 2 + 9, t, 26 if len(t) > 1 else 24, '#111111', family='Oswald', weight='500')
    elif kind == 'small':
        text(s, x + w / 2, y + h / 2 + 6, t, 16, '#111111')
    else:
        text(s, x + w / 2, y + h / 2 + 7, t, 18, ENGRAVE, shadow='#0b1a16', spacing=1)


def dial(s, r, cols=IVORY):
    x, y, w, h = r
    s.add(f'<rect x="{x+3}" y="{y+3}" width="{w-6}" height="{h-6}" rx="8" fill="{s.grad(rg([(0, cols[0]), (1, cols[1])], .5, .3, .8))}" stroke="{BRASS[1]}" stroke-width="3"/>')


def greek_band(s, x0, x1, y, h=16, col=ENGRAVE):
    """classic continuous meander: one unbroken line of interlocking spirals (no breaks, no crossings)"""
    u = h / 8
    period = 10 * u
    n = int((x1 - x0) // period)
    x = x0 + ((x1 - x0) - n * period) / 2
    d = f'M{x0} {y+8*u}H{x}'
    for _ in range(n):
        d += (f'V{y}H{x+8*u}V{y+6*u}H{x+4*u}V{y+4*u}H{x+6*u}V{y+2*u}H{x+2*u}V{y+8*u}H{x+period}')
        x += period
    d += f'H{x1}'
    s.add(f'<path d="{d}" fill="none" stroke="#0b1a16" stroke-width="2" stroke-linejoin="miter" transform="translate(1 1.4)" opacity=".7"/>')
    s.add(f'<path d="{d}" fill="none" stroke="{col}" stroke-width="2" stroke-linejoin="miter"/>')


def dividing_plate(s, cx, cy, R):
    """a brass division plate with hole circles and a detent"""
    s.add(f'<circle cx="{cx}" cy="{cy}" r="{R+4}" fill="{RIM}"/>')
    s.add(f'<circle cx="{cx}" cy="{cy}" r="{R}" fill="{s.grad(rg([(0, "#fff0b8"), (.6, "#d8aa4a"), (1, "#9c7428")], .4, .35, .8))}"/>')
    for rr, n in ((R * 0.82, 36), (R * 0.62, 24), (R * 0.42, 12)):
        s.add(f'<circle cx="{cx}" cy="{cy}" r="{rr:.1f}" fill="none" stroke="#a07a34" stroke-width=".6"/>')
        for k in range(n):
            a = 2 * math.pi * k / n
            s.add(f'<circle cx="{cx+rr*math.cos(a):.2f}" cy="{cy+rr*math.sin(a):.2f}" r="{0.9 if n > 24 else 1.1}" fill="#3a2608"/>')
    s.add(f'<circle cx="{cx}" cy="{cy}" r="{R*0.16:.1f}" fill="{RIM}"/>')
    # index arm and detent pin
    a = -math.pi / 2
    s.add(f'<path d="M{cx} {cy}L{cx+R*1.05*math.cos(a):.1f} {cy+R*1.05*math.sin(a):.1f}" stroke="#2a1a06" stroke-width="3" stroke-linecap="round"/>')
    s.add(f'<circle cx="{cx+R*0.82*math.cos(a):.1f}" cy="{cy+R*0.82*math.sin(a):.1f}" r="2.4" fill="#c83a22" stroke="#2a1a06"/>')


def background(s, full):
    s.add(f'<rect width="{W}" height="{H}" fill="{s.grad(lg([(0, "#3a7266"), (1, "#20443d")]))}"/>')
    for cx, cy, r, n in [(395, 500, 46, 14), (90, 520, 70, 18), (720, 520, 64, 16)]:
        s.add(f'<path d="{gear(cx, cy, r*0.82, r, n, r*0.35)}" fill="#163530" opacity=".35" fill-rule="evenodd"/>')
    s.add(f'<rect x="0" y="0" width="{W}" height="74" fill="{s.grad(lg([(0, TOPBAR[0]), (1, TOPBAR[1])]))}"/>')
    s.add(f'<rect x="0" y="72" width="{W}" height="3" fill="{s.grad(lg([(0, "#7d5a1c"), (.5, "#f6dc92"), (1, "#7d5a1c")], False))}"/>')
    plate(s, 82, 14, 56, 46, BRASS, rx=6, rivets=True, inset=0)
    text(s, 110, 43, 'ELFOS', 12, INK, spacing=0.5)
    s.add(f'<path d="{gear(692, 37, 15, 21, 12, 6)}" fill="{s.grad(lg([(0, BRASS[0]), (1, BRASS[2])]))}" stroke="{RIM}" stroke-width="1.2" fill-rule="evenodd"/>')
    # divider t1
    s.add(f'<rect x="0" y="130" width="{W}" height="5" fill="{s.grad(lg([(0, "#7d5a1c"), (.5, "#f6dc92"), (1, "#7d5a1c")], False))}"/>')
    # white enamel plates
    for (x, y, w, h) in (STRIP, SET_PLATE, DIV_PLATE, FIX_PLATE):
        s.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="#ffffff" stroke="{BRASS[1]}" stroke-width="3"/>')
    for xx in (166 - 6, 235 - 6, 304 - 6, 373 - 6):
        s.add(f'<path d="M{xx} 146v34" stroke="#d8cbb0" stroke-width="1"/>')
    dividing_plate(s, 385, 221, 22)
    for k, (x, y, w, h, t, kind) in STATIC_LBL.items():
        label(s, x, y, w, h, t, kind)
    # read-outs never hide: n1 (current index, read-only) on smoked parchment, t7 and n0 on ivory
    dial(s, READ['n1'], ('#e6dcc2', '#b9ab88'))
    dial(s, READ['t7']); dial(s, READ['n0'])
    # Greek key band under the read-outs, and the progress groove
    greek_band(s, 110, 690, 336, 20)
    x, y, w, h = PROG
    s.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="5" fill="#0e1f19" stroke="{RIM}" stroke-width="1"/>')
    if not full:
        return
    for k, (x, y, w, h, t, kind) in HIDE_LBL.items():
        label(s, x, y, w, h, t, kind)
    dial(s, FILENAME)
    for _, r in NUMS.items():
        dial(s, r)
    for _, (x, y, w, h) in SLIDERS.items():
        s.add(f'<rect x="{x+4}" y="{y+1}" width="{w-8}" height="{h-2}" rx="8" fill="{s.grad(lg([(0, "#d8ccac"), (.5, "#fffaf0"), (1, "#d8ccac")], False))}" stroke="{BRASS[1]}" stroke-width="4"/>')
        for k in range(1, 10):
            ty = y + 8 + k * (h - 16) / 10
            s.add(f'<path d="M{x+12} {ty:.1f}h10M{x+w-22} {ty:.1f}h10" stroke="#8a7a5a" stroke-width="1.2"/>')
    dial(s, T2)


def nav_and_big(s, p):
    for k, (x, y, w, h, name) in NAV.items():
        cols = (('#fff0b8', '#ffc94a', '#b8740e') if k == ACTIVE else BRASS)
        plate(s, x, y, w, h, BRASS_DN if p else cols, pressed=p)
        off = 1 if p else 0
        s.add(icon(name, x + w / 2 - 15 + off, y + 9 + off, 30, INK, 1.9))
        text(s, x + w / 2 + off, y + 58 + off, name, 12 if name != 'MultiSync' else 11, INK, spacing=0.3)
    for k, (x, y, w, h) in BIG.items():
        plate(s, x, y, w, h, BRASS_DN if p else BRASS, rx=14, pressed=p, rivets=True)
        if k in STOP:
            well = REDEN_ON if p else REDEN
        else:
            well = ('#8fd07a', '#2f6a22') if p else ('#a07a34', '#6a4a12')
        cx, cy, r = x + w / 2, y + h / 2, 40
        s.add(f'<circle cx="{cx}" cy="{cy}" r="{r+3}" fill="{RIM}"/>')
        s.add(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{s.grad(rg([(0, well[0]), (1, well[1])], .5, .35, .75))}"/>')
        if p and k not in STOP:
            s.add(f'<circle cx="{cx}" cy="{cy}" r="{r-2}" fill="none" stroke="#d8ffc8" stroke-width="2" opacity=".7"/>')


def foreground(s, p):
    nav_and_big(s, p)
    for k, (x, y, w, h) in ENABLE.items():
        plate(s, x, y, w, h, GREEN if p else OX, rx=8, rim=BRASS[1])
    x, y, w, h = SYNC
    # Synchro lit = green, as on the rule-themed pages (Recip, Greek Key, Program, Rose)
    plate(s, x, y, w, h, GREEN if p else BRASS, rx=8)
    text(s, x + w / 2, y + 32, 'Synchro', 16, '#fff6e0' if p else INK)
    for k, (x, y, w, h) in PM.items():
        plate(s, x, y, w, h, BRASS_DN if p else BRASS, rx=6, pressed=p, inset=2)


def build(kind):
    s = SVG()
    background(s, full=(kind != 'base'))
    if kind == 'base':
        nav_and_big(s, False)
    else:
        foreground(s, kind == 'pressed')
    return mottle(s.render())


def progress(full):
    from PIL import Image
    x, y, w, h = PROG
    s = SVG()
    s.add(f'<rect width="{W}" height="{H}" fill="#0e1f19"/>')
    if full:
        s.add(f'<rect x="0" y="0" width="{w}" height="{h}" rx="5" fill="{s.grad(lg([(0, "#fff0b8"), (.5, "#e0b048"), (1, "#8a5a10")]))}" stroke="{RIM}" stroke-width="1"/>')
        for k in range(10, w, 20):
            s.add(f'<path d="M{k} 2v{h-4}" stroke="#7d5a1c" stroke-width="1" opacity=".6"/>')
    else:
        s.add(f'<rect x="0" y="0" width="{w}" height="{h}" rx="5" fill="#0e1f19" stroke="{RIM}" stroke-width="1"/>')
        s.add(f'<path d="M5 {h/2}H{w-5}" stroke="#2c5a4e" stroke-width="2"/>')
    return to565(s.render().crop((0, 0, w, h)).convert('RGB'))


if __name__ == '__main__':
    import os
    from PIL import ImageDraw
    os.makedirs(OUT, exist_ok=True)
    protect = list(RADIOS.values())
    for kind in ('base', 'normal', 'pressed'):
        im = build(kind)
        d = ImageDraw.Draw(im)
        for (x, y, w, h) in protect:
            d.rectangle((x, y, x + w - 1, y + h - 1), fill=(255, 255, 255))
        to565(im, protect).save(f'{OUT}/index_{kind}.png')
        print('wrote', kind)
    progress(False).save(f'{OUT}/prog_empty.png')
    progress(True).save(f'{OUT}/prog_full.png')
