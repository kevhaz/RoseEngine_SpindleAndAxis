#!/usr/bin/env python3
"""Verdigris & Ivory theme for ELFOS pageSync (helix: spindle and axis synchronised). Writes sync_base.png,
sync_normal.png, sync_pressed.png. Rectangles from RE314.HMI.
The Revolutions / Degrees pair (bt5 / bt4) is lit at val 0, so in the guide its picc is SYNC_PRESSED and its
picc2 SYNC_NORMAL; the pictures simply draw it unlit in 'normal' and lit in 'pressed'."""
import math, sys
from gen_main import SVG, lg, rg, plate, text, gear, rivet, mottle, W, H, INK, BRASS, BRASS_DN, RIM, IVORY, ENGRAVE, GREEN
from page_kit import (patina, topbar, rule, nav, big, dial, enamel, slider_column, enable_plates, engraved,
                      save_set, SMOKED, LIT)

OUT = sys.argv[1] if len(sys.argv) > 1 else 'out'

NAV = {'b110': (0, 2, 80, 70, 'Home'), 'b104': (125, 2, 100, 70, 'Sync'), 'b105': (225, 2, 100, 70, 'Recip'),
       'b200': (325, 2, 100, 70, 'Rose'), 'b201': (425, 2, 125, 70, 'Greek Key'), 'b202': (550, 2, 125, 70, 'Program'),
       'b2': (720, 2, 80, 70, 'More')}
ACTIVE = 'b104'
GAPS = ((80, 125), (675, 720))
BIG = {'bt2': (96, 375, 150, 105), 'bt1': (248, 375, 150, 105), 'bt0': (400, 375, 150, 105), 'bt3': (552, 375, 150, 105)}
STOP = {'bt1'}
ENABLE = {'bt10': (0, 78, 105, 50), 'bt11': (695, 78, 105, 50)}
SYNC = (220, 78, 105, 50)                         # bt8, hidden when M3 is axial
T2 = (110, 78, 105, 50)                           # synchro %, hidden with bt8
NUMS = {'n51': (0, 134, 80, 33), 'n53': (720, 134, 80, 33), 'n52': (0, 447, 80, 33), 'n54': (720, 447, 80, 33)}
SLIDERS = {'h1': (0, 194, 80, 226), 'h0': (720, 194, 80, 226)}
PM = {'bPlus_1': (0, 167, 80, 27), 'bMinus_1': (0, 420, 80, 27), 'bPlus_0': (720, 167, 80, 27), 'bMinus_0': (720, 420, 80, 27)}
STRIP = (323, 75, 353, 56)
RADIO_LBL = {'t19': (327, 78, 20, 50, 'Z'), 't10': (406, 78, 20, 50, 'X'), 't4': (479, 78, 47, 50, 'M3'), 't400': (573, 78, 47, 50, 'M4')}
HELIX_PLATE = (398, 189, 244, 50)
HELIX_LBL = {'t22': (401, 193, 60, 42, 'Left'), 't21': (529, 193, 65, 42, 'Right')}
RADIOS = {'r1': (349, 78, 50, 50), 'r2': (428, 78, 50, 50), 'r3': (527, 78, 50, 50), 'r4': (622, 78, 50, 50),
          'rLeftHand': (466, 193, 40, 40), 'rRightHand': (597, 193, 40, 40)}
DIR = {'b6': (96, 142, 132, 52, 'ccw'), 'b5': (96, 197, 132, 52, 'cw')}
COUNT = (96, 252, 132, 35)                        # n0, read-only
CAPTIONS = {'t0': (255, 193, 154, 42, 'Helix Type'), 't12': (515, 278, 170, 30, 'Distance')}
SEG = {'bt5': (253, 277, 120, 30, 'Revolutions'), 'bt4': (381, 277, 92, 30, 'Degrees')}
READ = {'t13': (253, 310, 225, 50), 't14': (515, 310, 170, 50)}
RADIUS = (534, 140, 100, 42)                      # t40, shown for a radial M3/M4 (with t9, whose text the code sets)
PROG = (96, 364, 605, 10)


def helix_art(s, x0, x1, cy, turns=5.5, r=13):
    """a brass helix wound round an ivory shaft: the cut this page makes"""
    s.add(f'<rect x="{x0}" y="{cy-r+3}" width="{x1-x0}" height="{2*r-6}" rx="4" fill="{s.grad(lg([(0, "#fffaf0"), (.6, "#d8ccac"), (1, "#9a8c68")]))}" stroke="{RIM}" stroke-width="1.2"/>')
    n = 400
    back, front = [], []
    for i in range(n + 1):
        t = i / n
        a = 2 * math.pi * turns * t
        x = x0 + 6 + (x1 - x0 - 12) * t
        y = cy - r * math.cos(a)
        (front if math.sin(a) > 0 else back).append((x, y))
    def segs(pts_all, cond):
        out, cur = [], []
        for i in range(n + 1):
            t = i / n; a = 2 * math.pi * turns * t
            x = x0 + 6 + (x1 - x0 - 12) * t; y = cy - r * math.cos(a)
            if cond(math.sin(a)):
                cur.append(f'{x:.1f} {y:.1f}')
            elif cur:
                out.append(cur); cur = []
        if cur:
            out.append(cur)
        return out
    for seg in segs(None, lambda v: v <= 0):
        s.add(f'<path d="M{" L".join(seg)}" fill="none" stroke="#6a4a12" stroke-width="2" opacity=".45"/>')
    for seg in segs(None, lambda v: v > 0):
        s.add(f'<path d="M{" L".join(seg)}" fill="none" stroke="{RIM}" stroke-width="4.5" stroke-linecap="round"/>')
        s.add(f'<path d="M{" L".join(seg)}" fill="none" stroke="{BRASS[0]}" stroke-width="2" stroke-linecap="round"/>')


def dir_icon(s, cx, cy, cw, col=INK):
    """a curved arrow: cw or ccw"""
    r = 11
    if cw:
        s.add(f'<path d="M{cx-r} {cy}a{r} {r} 0 1 1 {r*0.7:.1f} {r*0.71:.1f}" fill="none" stroke="{col}" stroke-width="2.6" stroke-linecap="round"/>'
              f'<path d="M{cx-r-5} {cy-5}l5 6 5-6" fill="none" stroke="{col}" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/>')
    else:
        s.add(f'<path d="M{cx+r} {cy}a{r} {r} 0 1 0 {-r*0.7:.1f} {r*0.71:.1f}" fill="none" stroke="{col}" stroke-width="2.6" stroke-linecap="round"/>'
              f'<path d="M{cx+r-5} {cy-5}l5 6 5-6" fill="none" stroke="{col}" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/>')


def background(s, full):
    patina(s, gears=((395, 500, 46, 14), (90, 520, 70, 18), (720, 520, 64, 16), (660, 255, 26, 11)))
    topbar(s, GAPS)
    rule(s, 130)
    enamel(s, STRIP)
    for k, (x, y, w, h, t) in RADIO_LBL.items():
        text(s, x + w / 2, y + h / 2 + 9, t, 26 if len(t) > 1 else 24, '#111111', family='Oswald', weight='500')
    enamel(s, HELIX_PLATE)
    for k, (x, y, w, h, t) in HELIX_LBL.items():
        text(s, x + w / 2, y + h / 2 + 7, t, 18, '#111111')
    engraved(s, 330, 221, 'Helix Type', 19, 1)
    helix_art(s, 252, 388, 160)
    for k, (x, y, w, h, t) in CAPTIONS.items():
        if k == 't0':
            continue
        engraved(s, x + w / 2, y + 22, t)
    dial(s, COUNT, SMOKED)
    for k, r in READ.items():
        dial(s, r)
    x, y, w, h = PROG
    s.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="5" fill="#0e1f19" stroke="{RIM}" stroke-width="1"/>')
    if full:
        dial(s, RADIUS)


def segments(s, lit):
    for k, (x, y, w, h, t) in SEG.items():
        if lit:
            plate(s, x, y, w, h, GREEN, rx=6, rim=BRASS[1], inset=1)
            text(s, x + w / 2, y + h / 2 + 5, t, 13, '#fff6e0')
        else:
            plate(s, x, y, w, h, BRASS, rx=6, inset=1)
            text(s, x + w / 2, y + h / 2 + 5, t, 13, INK)


def build(kind):
    s = SVG()
    full = kind != 'base'
    background(s, full)
    p = kind == 'pressed'
    if kind == 'base':
        nav(s, NAV, ACTIVE, False)
        big(s, BIG, STOP, False)
        for k, (x, y, w, h, d) in DIR.items():
            plate(s, x, y, w, h, BRASS, rx=8)
        segments(s, False)
        return mottle(s.render())
    nav(s, NAV, ACTIVE, p)
    big(s, BIG, STOP, p)
    enable_plates(s, ENABLE, p)
    x, y, w, h = SYNC
    # Synchro lit = green, as on the rule-themed pages (Recip, Greek Key, Program, Rose)
    plate(s, x, y, w, h, GREEN if p else BRASS, rx=8)
    text(s, x + w / 2, y + 32, 'Synchro', 16, '#fff6e0' if p else INK)
    dial(s, T2)
    slider_column(s, NUMS, SLIDERS, PM, p)
    for k, (x, y, w, h, d) in DIR.items():
        plate(s, x, y, w, h, BRASS_DN if p else BRASS, rx=8, pressed=p)
        dir_icon(s, x + 26 + (1 if p else 0), y + h / 2 + (1 if p else 0), d == 'ccw')  # arcs are drawn mirrored
    segments(s, p)
    return mottle(s.render())


if __name__ == '__main__':
    save_set('sync', build, RADIOS.values(), OUT)
