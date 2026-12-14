#!/usr/bin/env python3
"""Verdigris & Ivory theme for ELFOS pageMulti (MultiSync). Writes multi_base.png, multi_normal.png,
multi_pressed.png. Rectangles from RE314.HMI.

The five rows (Z, X, M3, M4, Spindle) sit in a brass-framed ledger. Ed marks the row the sliders control by showing
one of the bars t2..t6 behind it; those bars crop from multi_pressed, where the row bands are drawn lit, so the chosen
row glows gold in the gaps between its cells."""
import sys
from gen_main import SVG, lg, rg, plate, text, rivet, mottle, W, H, INK, BRASS, BRASS_DN, RIM, IVORY, OX, GREEN, ENGRAVE
from page_kit import (patina, topbar, rule, nav, big, dial, slider_column, engraved, save_set, LIT, rosette)

OUT = sys.argv[1] if len(sys.argv) > 1 else 'out'

NAV = {'b110': (0, 2, 80, 70, 'Home'), 'b100': (140, 2, 100, 70, 'Main'), 'b101': (240, 2, 100, 70, 'One'),
       'b102': (340, 2, 100, 70, 'Index'), 'b103': (440, 2, 100, 70, 'Move'), 'b203': (540, 2, 125, 70, 'MultiSync'),
       'b2': (720, 2, 80, 70, 'More')}
ACTIVE = 'b203'
GAPS = ((80, 140), (665, 720))
BIG = {'bt1': (96, 375, 150, 105), 'bt0': (552, 375, 150, 105)}
STOP = {'bt1'}
WIDE = (248, 375, 302, 105)                      # bt2 "Synchronized"
NUMS = {'n51': (0, 75, 80, 33), 'n53': (720, 75, 80, 33), 'n52': (0, 447, 80, 33), 'n54': (720, 447, 80, 33)}
SLIDERS = {'h1': (0, 135, 80, 285), 'h0': (720, 135, 80, 285)}
PM = {'bPlus_1': (0, 108, 80, 27), 'bMinus_1': (0, 420, 80, 27), 'bPlus_0': (720, 108, 80, 27), 'bMinus_0': (720, 420, 80, 27)}
LEDGER = (94, 80, 617, 282)
HEAD = {'t1': (100, 88, 90, 20, 'Run Single'), 't66': (239, 88, 55, 20, 'Dir'), 't400': (300, 88, 100, 20, 'Target'),
        't8': (407, 88, 60, 20, 'Waves'), 't11': (579, 88, 76, 20, 'MaxSpd'), 't0': (658, 88, 47, 20, '%')}
T7 = (195, 86, 37, 30)                            # 'P' in Ed's symbol font: keeps its text
ROWS = [('1', 'Z', 109), ('2', 'X', 160), ('3', 'M3', 211), ('4', 'M4', 262), ('0', 'Spindle', 313)]
BAND_X, BAND_W, BAND_H = 100, 605, 45
NOT_SPINDLE = ('MAX', 'PCT')
# Ed's 62 xstr lines paint the % label on a solid 63253 box at these spots; the slots get a matching window, so
# none of those lines needs editing
PCT_WIN = [(23, 266, 50, 24), (728, 266, 50, 24)]
BEIGE = (247, 227, 173)                           # 63253 exactly                      # spindle row has no MaxSpd / % (Ed hides n1400, n0a)


def cells(y):
    yy = y + 4
    return {'AX': (105, yy, 85, 37), 'CHK': (195, yy, 37, 37), 'DIR': (239, yy, 55, 37), 'TGT': (300, yy, 100, 37),
            'WAV': (406, yy, 61, 37), 'ENA': (473, yy, 100, 37), 'MAX': (579, yy, 76, 37), 'PCT': (658, yy, 44, 37)}


CHECKS = [cells(y)['CHK'] for _, _, y in ROWS]


def band(s, y, lit):
    if lit:
        s.add(f'<rect x="{BAND_X}" y="{y}" width="{BAND_W}" height="{BAND_H}" rx="6" fill="{s.grad(lg([(0, "#fff0b8"), (.5, "#ffc94a"), (1, "#c88a1e")]))}" stroke="#7a4e08" stroke-width="1.5"/>')
    else:
        s.add(f'<rect x="{BAND_X}" y="{y}" width="{BAND_W}" height="{BAND_H}" rx="6" fill="{s.grad(lg([(0, "#2c5a4e"), (1, "#1a3d35")]))}" stroke="#0e241f" stroke-width="1.5"/>')
        s.add(f'<path d="M{BAND_X+6} {y+1.5}h{BAND_W-12}" stroke="#4f8a7a" stroke-width="1" opacity=".7"/>')


def ledger(s, lit_all):
    x, y, w, h = LEDGER
    s.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="{s.grad(lg([(0, "#173a32"), (1, "#10302a")]))}" stroke="{BRASS[1]}" stroke-width="4"/>')
    for rx_ in (x + 8, x + w - 8):
        for ry_ in (y + 8, y + h - 8):
            rivet(s, rx_, ry_, 2.6)
    s.add(f'<path d="M{x+4} 107.5h{w-8}" stroke="{BRASS[1]}" stroke-width="1.5" opacity=".8"/>')
    for k, (hx, hy, hw, hh, t) in HEAD.items():
        text(s, hx + hw / 2, hy + 15, t, 13, ENGRAVE, shadow='#0b1a16', spacing=0.5)
    for _, _, ry in ROWS:
        band(s, ry, lit_all)


def cell_art(s, key, r, name, p):
    x, y, w, h = r
    if key == 'AX':
        if p:
            plate(s, x, y, w, h, GREEN, rx=6, rim=BRASS[1], inset=1)
            text(s, x + w / 2, y + h / 2 + 7, name, 20 if len(name) < 4 else 15, '#fff6e0', family='Oswald', weight='500')
        else:
            plate(s, x, y, w, h, BRASS, rx=6, inset=1)
            text(s, x + w / 2, y + h / 2 + 7, name, 20 if len(name) < 4 else 15, INK, family='Oswald', weight='500')
    elif key == 'CHK':
        s.add(f'<rect x="{x-3}" y="{y-3}" width="{w+6}" height="{h+6}" rx="4" fill="{BRASS[1]}" stroke="{RIM}" stroke-width="1.5"/>')
    elif key == 'DIR':
        plate(s, x, y, w, h, LIT if p else BRASS, rx=6, inset=1)
    elif key in ('TGT', 'MAX', 'PCT'):
        dial(s, r)
    elif key == 'WAV':
        # Waves stays a solid colour box (it copies the direction button's colours); give it a brass bezel
        s.add(f'<rect x="{x-2}" y="{y-2}" width="{w+4}" height="{h+4}" rx="3" fill="none" stroke="{BRASS[1]}" stroke-width="3"/>')
    elif key == 'ENA':
        plate(s, x, y, w, h, GREEN if p else OX, rx=6, rim=BRASS[1], inset=1)


def wide_button(s, p):
    x, y, w, h = WIDE
    plate(s, x, y, w, h, BRASS_DN if p else BRASS, rx=14, pressed=p, rivets=True)
    cx, cy = x + w / 2, y + h / 2
    s.add(f'<rect x="{x+22}" y="{cy-24}" width="{w-44}" height="48" rx="24" fill="{RIM}"/>')
    well = ('#8fd07a', '#2f6a22') if p else ('#a07a34', '#6a4a12')
    s.add(f'<rect x="{x+25}" y="{cy-21}" width="{w-50}" height="42" rx="21" fill="{s.grad(rg([(0, well[0]), (1, well[1])], .5, .35, .9))}"/>')
    text(s, cx, cy + 8, 'Synchronized', 24, '#fff6e0' if p else '#2a1a06')


def build(kind):
    s = SVG()
    patina(s)
    topbar(s, GAPS)
    p = kind == 'pressed'
    ledger(s, lit_all=p)                           # pressed picture: every row band lit (the t2..t6 bars crop it)
    x, y, w, h = (96, 364, 605, 10)
    s.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="5" fill="#0e1f19" stroke="{RIM}" stroke-width="1"/>')
    nav(s, NAV, ACTIVE, p and kind != 'base')
    big(s, BIG, STOP, p)
    wide_button(s, p)
    if kind == 'base':
        for _, name, ry in ROWS:                   # checkbox bezels live on the page (the checkbox covers only its square)
            cell_art(s, 'CHK', cells(ry)['CHK'], name, False)
        return mottle(s.render())
    for _, name, ry in ROWS:
        for key, r in cells(ry).items():
            if name == 'Spindle' and key in NOT_SPINDLE:
                continue
            cell_art(s, key, r, name, p)
    slider_column(s, NUMS, SLIDERS, PM, p)
    for (x, y, w, h) in PCT_WIN:
        s.add(f'<rect x="{x-2}" y="{y-2}" width="{w+4}" height="{h+4}" rx="3" fill="{BRASS[1]}" stroke="{RIM}" stroke-width="1"/>')
    return mottle(s.render())


if __name__ == '__main__':
    save_set('multi', build, list(CHECKS) + [r + (BEIGE,) for r in PCT_WIN], OUT)
