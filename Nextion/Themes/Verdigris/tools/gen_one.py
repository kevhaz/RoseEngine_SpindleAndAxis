#!/usr/bin/env python3
"""Verdigris & Ivory theme for ELFOS pageOne (single axis). Writes one_base.png, one_normal.png, one_pressed.png.
Rectangles from RE313c.HMI with the +/- slider buttons (taller layout) added."""
import math, sys
from gen_main import (SVG, lg, rg, plate, text, icon, gear, rivet, mottle, to565,
                      W, H, INK, BRASS, BRASS_DN, RIM, IVORY, OX, GREEN, REDEN, REDEN_ON, TOPBAR, ENGRAVE)

OUT = sys.argv[1] if len(sys.argv) > 1 else 'out'

NAV = {'b110': (0, 2, 80, 70, 'Home'), 'b100': (140, 2, 100, 70, 'Main'), 'b101': (240, 2, 100, 70, 'One'),
       'b102': (340, 2, 100, 70, 'Index'), 'b103': (440, 2, 100, 70, 'Move'), 'b203': (540, 2, 125, 70, 'MultiSync'),
       'b2': (720, 2, 80, 70, 'More')}
BIG = {'bt2': (96, 348, 150, 132), 'bt1': (248, 348, 150, 132), 'bt0': (400, 348, 150, 132), 'bt3': (552, 348, 150, 132)}
STOP = {'bt1'}
NUMS = {'n51': (0, 75, 80, 33), 'n53': (720, 75, 80, 33), 'n52': (0, 447, 80, 33), 'n54': (720, 447, 80, 33)}
SLIDERS = {'h1': (0, 135, 80, 285), 'h0': (720, 135, 80, 285)}
PM = {'bPlus_1': (0, 108, 80, 27), 'bMinus_1': (0, 420, 80, 27), 'bPlus_0': (720, 108, 80, 27), 'bMinus_0': (720, 420, 80, 27)}
T2 = (110, 78, 105, 50)
SYNC = (220, 78, 105, 50)
LABELS = {'t3': (110, 184, 100, 50, 'Spindle'), 't0': (446, 85, 45, 50, 'Z'), 't1': (447, 153, 45, 50, 'X'),
          't200': (445, 221, 45, 50, 'M3'), 't4': (445, 289, 45, 50, 'M4')}
RADIOS = {'r0': (214, 184, 50, 50), 'r1': (502, 85, 50, 50), 'r2': (502, 153, 50, 50), 'r3': (502, 221, 50, 50), 'r4': (502, 289, 50, 50)}
ENABLE = {'bt300': (272, 184, 105, 50), 'bt301': (562, 85, 105, 50), 'bt302': (563, 153, 105, 50),
          'bt303': (563, 221, 105, 50), 'bt304': (563, 289, 105, 50)}
SPIN_PLATE = (104, 179, 166, 60)      # white enamel behind Spindle + r0
AXIS_PLATE = (438, 80, 120, 264)      # white enamel behind Z/X/M3/M4 + radios


def background(s, base):
    s.add(f'<rect width="{W}" height="{H}" fill="{s.grad(lg([(0, "#3a7266"), (1, "#20443d")]))}"/>')
    for cx, cy, r, n in [(395, 470, 46, 14), (90, 520, 70, 18), (720, 520, 64, 16)]:
        s.add(f'<path d="{gear(cx, cy, r*0.82, r, n, r*0.35)}" fill="#163530" opacity=".35" fill-rule="evenodd"/>')
    # top bar, plaque, gear
    s.add(f'<rect x="0" y="0" width="{W}" height="74" fill="{s.grad(lg([(0, TOPBAR[0]), (1, TOPBAR[1])]))}"/>')
    s.add(f'<rect x="0" y="72" width="{W}" height="3" fill="{s.grad(lg([(0, "#7d5a1c"), (.5, "#f6dc92"), (1, "#7d5a1c")], False))}"/>')
    plate(s, 82, 14, 56, 46, BRASS, rx=6, rivets=True, inset=0)
    text(s, 110, 43, 'ELFOS', 12, INK, spacing=0.5)
    s.add(f'<path d="{gear(692, 37, 15, 21, 12, 6)}" fill="{s.grad(lg([(0, BRASS[0]), (1, BRASS[2])]))}" stroke="{RIM}" stroke-width="1.2" fill-rule="evenodd"/>')
    # engraved title over the spindle area
    text(s, 272, 162, 'Single Axis', 22, ENGRAVE, shadow='#0b1a16', spacing=2)
    s.add(f'<path d="M150 170h245" stroke="{BRASS[1]}" stroke-width="1.5" opacity=".8"/>')
    # enamel plates (radios' squares stay pure white)
    for (x, y, w, h) in (SPIN_PLATE, AXIS_PLATE):
        s.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="#ffffff" stroke="{BRASS[1]}" stroke-width="3"/>')
    for yy in (147, 215, 283):
        s.add(f'<path d="M446 {yy}h104" stroke="#b8a890" stroke-width="1"/>')
    for k, (x, y, w, h, t) in LABELS.items():
        fam, wt, sz = ('Playfair Display SC', 'bold', 20) if t == 'Spindle' else ('Oswald', '500', 26)
        text(s, x + w / 2, y + 34, t, sz, '#111111', family=fam, weight=wt)
    # decoration below the spindle row: two engine-turned rosettes
    cx, cy, R = 190, 294, 40
    s.add(f'<circle cx="{cx}" cy="{cy}" r="{R+6}" fill="{s.grad(lg([(0, BRASS[0]), (1, BRASS[2])]))}" stroke="{RIM}" stroke-width="2"/>')
    s.add(f'<circle cx="{cx}" cy="{cy}" r="{R}" fill="{s.grad(rg([(0, "#fff0b8"), (.6, "#d8aa4a"), (1, "#9c7428")], .4, .35, .8))}"/>')
    for ph in (0, math.pi / 10):
        for i in range(1, 12):
            r0 = R * i / 12
            pts = []
            for t in range(0, 361, 3):
                th = math.radians(t)
                rr = r0 + R * 0.045 * math.cos(10 * th + ph)
                pts.append(f'{cx+rr*math.cos(th):.2f} {cy+rr*math.sin(th):.2f}')
            s.add(f'<path d="M{" L".join(pts)}Z" fill="none" stroke="#6a4a12" stroke-width="0.7" opacity=".75"/>')
    # second rosette: Holtzapffel D profile (convex bumps, sharp valleys), 12 lobes,
    # each ring indexed a little further round so the lobes sweep into a twisted shell
    gx, gy, gr = 330, 294, 40
    s.add(f'<circle cx="{gx}" cy="{gy}" r="{gr+6}" fill="{s.grad(lg([(0, BRASS[0]), (1, BRASS[2])]))}" stroke="{RIM}" stroke-width="2"/>')
    s.add(f'<circle cx="{gx}" cy="{gy}" r="{gr}" fill="{s.grad(rg([(0, "#fff0b8"), (.6, "#d8aa4a"), (1, "#9c7428")], .6, .35, .8))}"/>')
    n, rings = 12, 13
    for i in range(1, rings + 1):
        r0 = gr * (i + 0.6) / (rings + 1.6)
        amp = gr * 0.075 * (0.45 + 0.55 * i / rings)
        ph = i * 0.11
        pts = []
        for t in range(0, 721):
            th = math.radians(t / 2)
            u = (n * th / 2 + ph) % math.pi  # D profile: arc of |sin| -> convex lobes, cusp valleys
            rr = r0 - amp + amp * math.sin(u) ** 0.6
            pts.append(f'{gx+rr*math.cos(th):.2f} {gy+rr*math.sin(th):.2f}')
        s.add(f'<path d="M{" L".join(pts)}Z" fill="none" stroke="#6a4a12" stroke-width="0.75" opacity=".8"/>')
    s.add(f'<circle cx="{gx}" cy="{gy}" r="{gr*0.07}" fill="{RIM}"/>')
    if base:
        return
    # dials, slots: only in the component pictures (hidden ones show plain patina from the base)
    for _, (x, y, w, h) in NUMS.items():
        s.add(f'<rect x="{x+2}" y="{y+2}" width="{w-4}" height="{h-4}" rx="6" fill="{s.grad(rg([(0, IVORY[0]), (1, IVORY[1])], .5, .3, .8))}" stroke="{BRASS[1]}" stroke-width="3"/>')
    for _, (x, y, w, h) in SLIDERS.items():
        s.add(f'<rect x="{x+4}" y="{y+1}" width="{w-8}" height="{h-2}" rx="8" fill="{s.grad(lg([(0, "#d8ccac"), (.5, "#fffaf0"), (1, "#d8ccac")], False))}" stroke="{BRASS[1]}" stroke-width="4"/>')
        for k in range(1, 10):
            ty = y + 8 + k * (h - 16) / 10
            s.add(f'<path d="M{x+12} {ty:.1f}h10M{x+w-22} {ty:.1f}h10" stroke="#8a7a5a" stroke-width="1.2"/>')
    x, y, w, h = T2
    s.add(f'<rect x="{x+3}" y="{y+3}" width="{w-6}" height="{h-6}" rx="8" fill="{s.grad(rg([(0, IVORY[0]), (1, IVORY[1])], .5, .3, .8))}" stroke="{BRASS[1]}" stroke-width="3"/>')


def foreground(s, pressed):
    p = pressed
    for k, (x, y, w, h, name) in NAV.items():
        active = k == 'b101'
        cols = (('#fff0b8', '#ffc94a', '#b8740e') if active else BRASS)
        plate(s, x, y, w, h, BRASS_DN if p else cols, pressed=p)
        off = 1 if p else 0
        s.add(icon(name, x + w / 2 - 15 + off, y + 9 + off, 30, INK, 1.9))
        text(s, x + w / 2 + off, y + 58 + off, name, 12 if name != 'MultiSync' else 11, INK, spacing=0.3)
    for k, (x, y, w, h) in BIG.items():
        plate(s, x, y, w, h, BRASS_DN if p else BRASS, rx=14, pressed=p, rivets=True)
        if k in STOP:
            well = REDEN_ON if p else REDEN
        else:
            well = ('#a07a34', '#6a4a12') if not p else ('#8fd07a', '#2f6a22')
        cx, cy, r = x + w / 2, y + h / 2, 46
        s.add(f'<circle cx="{cx}" cy="{cy}" r="{r+3}" fill="{RIM}"/>')
        s.add(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{s.grad(rg([(0, well[0]), (1, well[1])], .5, .35, .75))}"/>')
        if p and k not in STOP:
            s.add(f'<circle cx="{cx}" cy="{cy}" r="{r-2}" fill="none" stroke="#d8ffc8" stroke-width="2" opacity=".7"/>')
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
    background(s, base=(kind == 'base'))
    if kind != 'base':
        foreground(s, kind == 'pressed')
    else:
        # nav and big buttons are always visible: draw them in the base too
        for k in list(NAV) + list(BIG) + list(ENABLE):
            pass
        foreground_static(s)
    return mottle(s.render())


def foreground_static(s):
    """The base picture keeps everything that is never hidden (nav, big buttons, enables)."""
    sv = dict(SYNC=SYNC)
    global PM
    keep_pm = PM
    PM = {}
    globals()['SYNC_SAVE'] = SYNC
    # draw like 'normal' without the synchro plate and the +/- buttons
    p = False
    for k, (x, y, w, h, name) in NAV.items():
        active = k == 'b101'
        cols = (('#fff0b8', '#ffc94a', '#b8740e') if active else BRASS)
        plate(s, x, y, w, h, cols)
        s.add(icon(name, x + w / 2 - 15, y + 9, 30, INK, 1.9))
        text(s, x + w / 2, y + 58, name, 12 if name != 'MultiSync' else 11, INK, spacing=0.3)
    for k, (x, y, w, h) in BIG.items():
        plate(s, x, y, w, h, BRASS, rx=14, rivets=True)
        well = REDEN if k in STOP else ('#a07a34', '#6a4a12')
        cx, cy, r = x + w / 2, y + h / 2, 46
        s.add(f'<circle cx="{cx}" cy="{cy}" r="{r+3}" fill="{RIM}"/>')
        s.add(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{s.grad(rg([(0, well[0]), (1, well[1])], .5, .35, .75))}"/>')
    for k, (x, y, w, h) in ENABLE.items():
        plate(s, x, y, w, h, OX, rx=8, rim=BRASS[1])
    PM = keep_pm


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
        to565(im, protect).save(f'{OUT}/one_{kind}.png')
        print('wrote', kind)
