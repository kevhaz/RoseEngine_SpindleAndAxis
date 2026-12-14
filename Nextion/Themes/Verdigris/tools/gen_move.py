#!/usr/bin/env python3
"""Verdigris & Ivory theme for ELFOS pageMove. Writes move_base.png, move_normal.png, move_pressed.png.
Rectangles from RE314.HMI."""
import math, sys
from gen_main import SVG, lg, rg, plate, text, gear, rivet, mottle, W, H, INK, BRASS, RIM, IVORY, ENGRAVE
from page_kit import (patina, topbar, rule, nav, big, dial, enamel, slider_column, enable_plates, engraved,
                      rosette, save_set)

OUT = sys.argv[1] if len(sys.argv) > 1 else 'out'

NAV = {'b110': (0, 2, 80, 70, 'Home'), 'b100': (140, 2, 100, 70, 'Main'), 'b101': (240, 2, 100, 70, 'One'),
       'b102': (340, 2, 100, 70, 'Index'), 'b103': (440, 2, 100, 70, 'Move'), 'b203': (540, 2, 125, 70, 'MultiSync'),
       'b2': (720, 2, 80, 70, 'More')}
ACTIVE = 'b103'
GAPS = ((80, 140), (665, 720))
BIG = {'bt2': (96, 375, 150, 105), 'bt1': (248, 375, 150, 105), 'bt0': (400, 375, 150, 105), 'bt3': (552, 375, 150, 105)}
STOP = {'bt1'}
ENABLE = {'bt11': (695, 78, 105, 50)}
NUMS = {'n53': (720, 134, 80, 33), 'n54': (720, 447, 80, 33)}
SLIDERS = {'h0': (720, 194, 80, 226)}
PM = {'bPlus_0': (720, 167, 80, 27), 'bMinus_0': (720, 420, 80, 27)}
# one white enamel plate per axis; each holds the axis letter and its two preset radios (1 and 2)
AXES = {'Z': (2, 75, 168, 56), 'X': (181, 75, 162, 56), 'M3': (354, 75, 162, 56), 'M4': (527, 75, 162, 56)}
RADIOS = {'r1': (40, 78, 50, 50), 'r11': (110, 78, 50, 50), 'r2': (213, 78, 50, 50), 'r12': (283, 80, 50, 50),
          'r3': (391, 78, 50, 50), 'r13': (461, 78, 50, 50), 'r4': (566, 80, 50, 50), 'r14': (632, 78, 50, 50)}
DIVIDERS = {'t12': (172, 70, 7, 60), 't19': (345, 70, 7, 60), 't20': (518, 70, 7, 60)}
# labels drawn into the pictures (txt emptied); 'hide' ones disappear with M3/M4, so they are not in the base
AXIS_LBL = {'t1': (4, 78, 32, 26, 'Z', False), 't22': (177, 78, 32, 26, 'X', False),
            't4': (351, 77, 40, 26, 'M3', True), 't11': (524, 78, 40, 26, 'M4', True)}
NUM_LBL = {'t13': (19, 110, 21, 19, '1', False), 't18': (90, 110, 21, 19, '2', False),
           't14': (192, 110, 20, 18, '1', False), 't16': (263, 110, 21, 19, '2', False),
           't15': (371, 110, 21, 19, '1', True), 't17': (442, 110, 21, 19, '2', True),
           't8': (546, 110, 21, 19, '1', True), 't9': (615, 110, 20, 18, '2', True)}
# t5 'Distance' and t3 'Count' keep their text (the code rewrites t5.txt), drawn in engraved gold by the Nextion
CAPTIONS = {'t5': (99, 251, 125, 30, 'Distance'), 't3': (232, 251, 90, 30, 'Count')}
READ = {'t7': (99, 280, 125, 50), 'n0': (232, 280, 90, 50)}
PROG = (96, 364, 605, 10)


def lead_screw(s, x0, x1, cy):
    """a cross-slide: handwheel with graduated collar, a lead screw and a brass saddle on dovetail ways"""
    # ways
    s.add(f'<path d="M{x0+40} {cy+16}H{x1}l-8 10H{x0+48}z" fill="{s.grad(lg([(0, "#d6a84a"), (1, "#5a3a0c")]))}" stroke="{RIM}" stroke-width="1.5"/>')
    # lead screw: thread crests
    s.add(f'<rect x="{x0+40}" y="{cy-5}" width="{x1-x0-40}" height="10" fill="{s.grad(lg([(0, "#f6e2a8"), (.5, "#a07a34"), (1, "#4a3208")]))}" stroke="{RIM}" stroke-width="1"/>')
    for x in range(x0 + 44, x1 - 2, 6):
        s.add(f'<path d="M{x} {cy-5}l4 10" stroke="#3a2608" stroke-width="1.1" opacity=".7"/>')
    # end bearing
    plate(s, x1 - 14, cy - 18, 18, 36, BRASS, rx=3, inset=0)
    # saddle
    sx = x0 + (x1 - x0) * 0.55
    plate(s, sx - 46, cy - 26, 92, 44, BRASS, rx=6, rivets=True, inset=0)
    s.add(f'<path d="M{sx-46} {cy+18}h92l-8 8h-76z" fill="#6a4a12" stroke="{RIM}" stroke-width="1"/>')
    s.add(f'<path d="M{sx} {cy-34}v8" stroke="#c83a22" stroke-width="3"/>')
    # handwheel and graduated collar
    hx = x0 + 18
    s.add(f'<rect x="{hx+10}" y="{cy-14}" width="16" height="28" rx="2" fill="{s.grad(lg([(0, "#fffaf0"), (1, "#c8bc98")], False))}" stroke="{RIM}" stroke-width="1.2"/>')
    for k in range(0, 28, 3):
        s.add(f'<path d="M{hx+10} {cy-14+k+1}h{6 if k % 9 == 0 else 3}" stroke="#2a1a06" stroke-width=".9"/>')
    s.add(f'<circle cx="{hx}" cy="{cy}" r="24" fill="none" stroke="{RIM}" stroke-width="7"/>')
    s.add(f'<circle cx="{hx}" cy="{cy}" r="24" fill="none" stroke="{BRASS[1]}" stroke-width="4"/>')
    for a in range(0, 360, 120):
        r_ = math.radians(a + 30)
        s.add(f'<path d="M{hx} {cy}L{hx+22*math.cos(r_):.1f} {cy+22*math.sin(r_):.1f}" stroke="{BRASS[2]}" stroke-width="4" stroke-linecap="round"/>')
    s.add(f'<circle cx="{hx}" cy="{cy}" r="6" fill="{BRASS[1]}" stroke="{RIM}" stroke-width="1.5"/>')
    hr = math.radians(-60)
    s.add(f'<path d="M{hx+22*math.cos(hr):.1f} {cy+22*math.sin(hr):.1f}l9 -9" stroke="#2a1a06" stroke-width="5" stroke-linecap="round"/>')


def rule_scale(s, x, y0, y1):
    """an engraved brass rule standing in the empty left column"""
    s.add(f'<rect x="{x}" y="{y0}" width="34" height="{y1-y0}" rx="3" fill="{s.grad(lg([(0, "#f6e2a8"), (.5, "#c89a3c"), (1, "#8a6216")], False))}" stroke="{RIM}" stroke-width="2"/>')
    for i, yy in enumerate(range(y0 + 8, y1 - 6, 6)):
        L = 16 if i % 10 == 0 else (11 if i % 5 == 0 else 6)
        s.add(f'<path d="M{x+34} {yy}h-{L}" stroke="#2a1a06" stroke-width="1"/>')
        if i % 10 == 0:
            text(s, x + 9, yy + 4, str(i // 10), 10, '#2a1a06', family='Oswald', weight='500')
    for yy in (y0 + 3, y1 - 3):
        rivet(s, x + 17, yy, 2.2)


def background(s, full):
    patina(s)
    topbar(s, GAPS)
    rule(s, 130)
    for k, r in AXES.items():
        enamel(s, r)
    for k, (x, y, w, h) in DIVIDERS.items():
        s.add(f'<circle cx="{x+w/2}" cy="{103}" r="4" fill="{BRASS[1]}" stroke="{RIM}" stroke-width="1.2"/>')
    for k, (x, y, w, h, t, hide) in AXIS_LBL.items():
        if full or not hide:
            text(s, x + w / 2, y + 22, t, 22, '#111111', family='Oswald', weight='500')
    for k, (x, y, w, h, t, hide) in NUM_LBL.items():
        if full or not hide:
            text(s, x + w / 2, y + 15, t, 15, '#555555', family='Oswald', weight='500')
    engraved(s, 400, 165, 'Measured Move', 24, 1.5)
    s.add(f'<path d="M260 174h280" stroke="{ENGRAVE}" stroke-width="1" opacity=".6"/>')
    lead_screw(s, 110, 690, 212)
    rule_scale(s, 23, 150, 470)
    dial(s, READ['t7']); dial(s, READ['n0'])
    rosette(s, 470, 305, 34, k=12, d_profile=True, twist=0.11)
    rosette(s, 630, 305, 34, k=9)
    x, y, w, h = PROG
    s.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="5" fill="#0e1f19" stroke="{RIM}" stroke-width="1"/>')


def build(kind):
    s = SVG()
    full = kind != 'base'
    background(s, full)
    p = kind == 'pressed'
    if kind == 'base':
        nav(s, NAV, ACTIVE, False)
        big(s, BIG, STOP, False)
    else:
        nav(s, NAV, ACTIVE, p)
        big(s, BIG, STOP, p)
        enable_plates(s, ENABLE, p)
        slider_column(s, NUMS, SLIDERS, PM, p)
    return mottle(s.render())


if __name__ == '__main__':
    save_set('move', build, RADIOS.values(), OUT)
