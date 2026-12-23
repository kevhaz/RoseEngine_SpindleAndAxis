#!/usr/bin/env python3
"""Verdigris & Ivory theme for ELFOS pageMain (800x480 Nextion).
Writes main_base.png, main_normal.png, main_pressed.png, slider_thumb.png (RGB565-exact, dithered),
plus preview PNGs. Component rectangles are those of RE314.HMI (Ed's +/- buttons bPlus_N / bMinus_N)."""
import math, io, random, json, sys
import cairosvg
from PIL import Image, ImageFilter, ImageChops

W, H = 800, 480
OUT = sys.argv[1] if len(sys.argv) > 1 else '.'
random.seed(7)

# ---------- palette ----------
INK = '#2a1a06'
BRASS = ('#f6dc92', '#c99a3c', '#7d5a1c')
BRASS_DN = ('#c99a3c', '#9c7428', '#6a4a12')
RIM = '#4a3210'
IVORY = ('#fffaf0', '#e9dfc4')
OX = ('#b23a22', '#6a1a0c')
GREEN = ('#4f8f45', '#1f4f1c')
REDEN = ('#e0452a', '#8a1a0c')
REDEN_ON = ('#ff6a3a', '#b8200c')
TOPBAR = ('#183229', '#0e1f19')
ENGRAVE = '#f3d78a'

# ---------- component rectangles (x, y, w, h) ----------
NAV = {'b110': (0, 2, 80, 70, 'Home'), 'b100': (140, 2, 100, 70, 'Main'), 'b101': (240, 2, 100, 70, 'One'),
       'b102': (340, 2, 100, 70, 'Index'), 'b103': (440, 2, 100, 70, 'Move'), 'b203': (540, 2, 125, 70, 'MultiSync'),
       'b2': (720, 2, 80, 70, 'More')}
BIG = {'bt2': (119, 192, 125, 140), 'bt3': (258, 192, 125, 140), 'bt5': (415, 192, 125, 140), 'bt6': (555, 192, 125, 140),
       'bt1': (119, 340, 125, 140), 'bt0': (259, 340, 125, 140), 'bt4': (415, 340, 125, 140), 'bt7': (555, 340, 125, 140)}
STOP = {'bt1', 'bt7'}
ENABLE = {'bt10': (0, 78, 105, 50), 'bt11': (695, 78, 105, 50)}
SYNC = (220, 78, 105, 50)          # bt8
T2 = (110, 78, 105, 50)            # synchro % text
NUMS = {'n51': (0, 134, 80, 33), 'n53': (720, 134, 80, 33), 'n52': (0, 447, 80, 33), 'n54': (720, 447, 80, 33)}
SLIDERS = {'h1': (0, 194, 80, 226), 'h0': (720, 194, 80, 226)}
PM = {'bPlus_1': (0, 167, 80, 27, '+'), 'bMinus_1': (0, 420, 80, 27, '-'), 'bPlus_0': (720, 167, 80, 27, '+'), 'bMinus_0': (720, 420, 80, 27, '-')}
LABELS = {'t0': (170, 157, 156, 35, 'Spindle'), 't11': (465, 157, 156, 35, 'Axis')}
RADIO_LBL = {'t6': (327, 78, 20, 50, 'Z'), 't7': (406, 78, 20, 50, 'X'), 't8': (479, 78, 47, 50, 'M3'), 't15': (573, 78, 47, 50, 'M4')}
RADIOS = {'r1': (349, 78, 50, 50), 'r2': (428, 78, 50, 50), 'r3': (527, 78, 50, 50), 'r4': (622, 78, 50, 50)}
STRIP = (323, 75, 353, 56)         # white enamel selector plate (outside the radios' squares)
THUMB = (80, 22)

# ---------- icons (24-unit viewBox) ----------
def gear(cx, cy, r_in, r_out, n, hole=None):
    pts = []
    for i in range(n):
        a0 = 2 * math.pi * i / n
        for da, r in [(-0.28, r_in), (-0.16, r_out), (0.16, r_out), (0.28, r_in)]:
            a = a0 + da * 2 * math.pi / n * 1.6
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    d = 'M' + ' L'.join(f'{x:.2f} {y:.2f}' for x, y in pts) + 'Z'
    if hole:
        d += f' M{cx+hole:.2f} {cy:.2f}A{hole} {hole} 0 1 0 {cx-hole:.2f} {cy:.2f}A{hole} {hole} 0 1 0 {cx+hole:.2f} {cy:.2f}Z'
    return d

ICON = {
 'Home': '<path d="M3 11.5 12 4l9 7.5"/><path d="M5.5 10v10h13V10"/><path d="' + gear(12, 15, 2.4, 3.4, 8, 1.0) + '"/>',
 'Main': '<circle cx="12" cy="13.5" r="8.5"/><path d="M12 13.5 16.2 8.6"/><circle cx="12" cy="13.5" r="1.3" fill="currentColor"/><path d="M6.2 13.5h1.3M16.5 13.5h1.3M7.8 9.3l.9.9M12 7.2v1.3"/><path d="M10 2.5h4M12 2.5V5"/>',
 'One': '<path d="' + gear(12, 12, 7, 9.5, 10) + '"/><path d="M10.6 9.4 12.6 8v8M10.4 16h4.4"/>',
 'Index': '<circle cx="12" cy="12" r="9.5"/>' + ''.join(f'<circle cx="{12+6.6*math.cos(2*math.pi*k/12):.2f}" cy="{12+6.6*math.sin(2*math.pi*k/12):.2f}" r="0.9" fill="currentColor" stroke="none"/>' for k in range(12)) + '<path d="M12 12 12 5.4"/><circle cx="12" cy="12" r="2"/>',
 'Move': '<path d="M12 2.5v6.3M12 15.2v6.3M2.5 12h6.3M15.2 12h6.3"/><path d="M9.6 4.9 12 2.5l2.4 2.4M9.6 19.1 12 21.5l2.4-2.4M4.9 9.6 2.5 12l2.4 2.4M19.1 9.6 21.5 12l-2.4 2.4"/><circle cx="12" cy="12" r="2.6"/><circle cx="12" cy="12" r="0.8" fill="currentColor"/>',
 'MultiSync': '<path d="' + gear(8.5, 9, 3.6, 5.2, 9, 1.4) + '"/><path d="' + gear(16.6, 16, 2.9, 4.3, 7, 1.1) + '"/>',
 'More': '<path d="M14.7 3.3a5 5 0 0 0-5.6 6.9L3 16.3a1.9 1.9 0 0 0 0 2.7l2 2a1.9 1.9 0 0 0 2.7 0l6.1-6.1a5 5 0 0 0 6.9-5.6l-3.2 3.2-3.3-.9-.9-3.3z"/>',
}

def icon(name, x, y, size, color, sw=1.8):
    s = size / 24
    return (f'<g transform="translate({x},{y}) scale({s})" fill="none" stroke="{color}" color="{color}" '
            f'stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round">{ICON[name]}</g>')

# ---------- svg helpers ----------
_gid = [0]
def lg(stops, vertical=True):
    _gid[0] += 1
    i = f'g{_gid[0]}'
    x2, y2 = ('0', '1') if vertical else ('1', '0')
    st = ''.join(f'<stop offset="{o}" stop-color="{c}"/>' for o, c in stops)
    return i, f'<linearGradient id="{i}" x1="0" y1="0" x2="{x2}" y2="{y2}">{st}</linearGradient>'

def rg(stops, cx=.5, cy=.4, r=.6):
    _gid[0] += 1
    i = f'g{_gid[0]}'
    st = ''.join(f'<stop offset="{o}" stop-color="{c}"/>' for o, c in stops)
    return i, f'<radialGradient id="{i}" cx="{cx}" cy="{cy}" r="{r}">{st}</radialGradient>'

class SVG:
    def __init__(self):
        self.defs, self.body = [], []
    def grad(self, g):
        i, d = g; self.defs.append(d); return f'url(#{i})'
    def add(self, s):
        self.body.append(s)
    def render(self):
        svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">'
               f'<defs>{"".join(self.defs)}</defs>{"".join(self.body)}</svg>')
        png = cairosvg.svg2png(bytestring=svg.encode(), output_width=W, output_height=H)
        return Image.open(io.BytesIO(png)).convert('RGBA')

def rivet(s, x, y, r=3):
    f = s.grad(rg([(0, '#fff3c4'), (.5, '#c99a3c'), (1, '#4a3210')], .35, .35, .7))
    s.add(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{f}"/>')

def plate(s, x, y, w, h, colors, rx=7, rim=RIM, pressed=False, rivets=False, inset=3):
    x, y, w, h = x + inset, y + inset, w - 2 * inset, h - 2 * inset
    a, b, c = colors if len(colors) == 3 else (colors[0], colors[0], colors[1])
    stops = [(0, c), (.55, b), (1, a)] if pressed else [(0, a), (.5, b), (1, c)]
    s.add(f'<rect x="{x+1}" y="{y+2}" width="{w}" height="{h}" rx="{rx}" fill="#000" opacity="{0.15 if pressed else 0.45}"/>')
    s.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{s.grad(lg(stops))}" stroke="{rim}" stroke-width="2"/>')
    if not pressed:
        s.add(f'<path d="M{x+rx} {y+1.5}h{w-2*rx}" stroke="#fff6d0" stroke-width="1.2" opacity=".8"/>')
    else:
        s.add(f'<rect x="{x+2}" y="{y+2}" width="{w-4}" height="{h-4}" rx="{rx-1}" fill="none" stroke="#000" stroke-width="3" opacity=".25"/>')
    if rivets:
        for rx_, ry_ in [(x + 7, y + 7), (x + w - 7, y + 7), (x + 7, y + h - 7), (x + w - 7, y + h - 7)]:
            rivet(s, rx_, ry_, 2.6)

def text(s, x, y, t, size, color, family='Playfair Display SC', weight='bold', anchor='middle', shadow=None, spacing=0):
    if shadow:
        s.add(f'<text x="{x+1}" y="{y+1.5}" font-family="{family}" font-weight="{weight}" font-size="{size}" text-anchor="{anchor}" fill="{shadow}" letter-spacing="{spacing}">{t}</text>')
    s.add(f'<text x="{x}" y="{y}" font-family="{family}" font-weight="{weight}" font-size="{size}" text-anchor="{anchor}" fill="{color}" letter-spacing="{spacing}">{t}</text>')

# ---------- background (patina, top bar, decor) ----------
def background():
    s = SVG()
    s.add(f'<rect width="{W}" height="{H}" fill="{s.grad(lg([(0, "#3a7266"), (1, "#20443d")]))}"/>')
    # faint gear silhouettes in open patina
    for cx, cy, r, n in [(395, 470, 46, 14), (90, 520, 70, 18), (720, 520, 64, 16), (400, 150, 22, 10)]:
        s.add(f'<path d="{gear(cx, cy, r*0.82, r, n, r*0.35)}" fill="#163530" opacity=".35" fill-rule="evenodd"/>')
    # top bar
    s.add(f'<rect x="0" y="0" width="{W}" height="74" fill="{s.grad(lg([(0, TOPBAR[0]), (1, TOPBAR[1])]))}"/>')
    s.add(f'<rect x="0" y="72" width="{W}" height="3" fill="{s.grad(lg([(0, "#7d5a1c"), (.5, "#f6dc92"), (1, "#7d5a1c")], False))}"/>')
    # ELFOS plaque in the gap 80..140 and gear in 665..720
    plate(s, 82, 14, 56, 46, BRASS, rx=6, rivets=True, inset=0)
    text(s, 110, 43, 'ELFOS', 12, INK, spacing=0.5)
    s.add(f'<path d="{gear(692, 37, 15, 21, 12, 6)}" fill="{s.grad(lg([(0, BRASS[0]), (1, BRASS[2])]))}" stroke="{RIM}" stroke-width="1.2" fill-rule="evenodd"/>')
    # divider t1 (y 130..135)
    s.add(f'<rect x="0" y="130" width="{W}" height="5" fill="{s.grad(lg([(0, "#7d5a1c"), (.5, "#f6dc92"), (1, "#7d5a1c")], False))}"/>')
    # white enamel selector plate (radios' 50x50 squares stay pure white)
    x, y, w, h = STRIP
    s.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="#ffffff" stroke="{BRASS[1]}" stroke-width="3"/>')
    # engraved labels Spindle / Axis
    for _, (lx, ly, lw, lh, t) in LABELS.items():
        text(s, lx + lw / 2, ly + 27, t, 24, ENGRAVE, shadow='#0b1a16', spacing=2)
    # slider slots
    for _, (x, y, w, h) in SLIDERS.items():
        s.add(f'<rect x="{x+4}" y="{y+1}" width="{w-8}" height="{h-2}" rx="8" fill="{s.grad(lg([(0, "#d8ccac"), (.5, "#fffaf0"), (1, "#d8ccac")], False))}" stroke="{BRASS[1]}" stroke-width="4"/>')
        for k in range(1, 10):
            ty = y + 8 + k * (h - 16) / 10
            s.add(f'<path d="M{x+12} {ty:.1f}h10M{x+w-22} {ty:.1f}h10" stroke="#8a7a5a" stroke-width="1.2"/>')
    # number dials
    for _, (x, y, w, h) in NUMS.items():
        s.add(f'<rect x="{x+2}" y="{y+2}" width="{w-4}" height="{h-4}" rx="6" fill="{s.grad(rg([(0, IVORY[0]), (1, IVORY[1])], .5, .3, .8))}" stroke="{BRASS[1]}" stroke-width="3"/>')
    return s

def radio_labels(s, include_m4=True):
    for k, (x, y, w, h, t) in RADIO_LBL.items():
        if k == 't15' and not include_m4:
            continue
        text(s, x + w / 2, y + 34, t, 26, '#111111', family='Oswald', weight='500')

def foreground(s, state):
    """state: 'normal' or 'pressed'"""
    p = state == 'pressed'
    # nav buttons
    for k, (x, y, w, h, name) in NAV.items():
        active = k == 'b100'
        cols = (('#fff0b8', '#ffc94a', '#b8740e') if active else BRASS)
        plate(s, x, y, w, h, BRASS_DN if p else cols, pressed=p)
        off = 1 if p else 0
        ink = INK
        s.add(icon(name, x + w / 2 - 15 + off, y + 9 + off, 30, ink, 1.9))
        text(s, x + w / 2 + off, y + 58 + off, name, 12 if name != 'MultiSync' else 11, ink, spacing=0.3)
    # big buttons: plate with a recessed well for Ed's icon glyph (drawn by the Nextion)
    for k, (x, y, w, h) in BIG.items():
        if k in STOP:
            plate(s, x, y, w, h, BRASS_DN if p else BRASS, rx=14, pressed=p, rivets=True)
            well = REDEN_ON if p else REDEN
        else:
            plate(s, x, y, w, h, BRASS_DN if p else BRASS, rx=14, pressed=p, rivets=True)
            well = ('#a07a34', '#6a4a12') if not p else ('#8fd07a', '#2f6a22')
        cx, cy, r = x + w / 2, y + h / 2, 44
        s.add(f'<circle cx="{cx}" cy="{cy}" r="{r+3}" fill="{RIM}"/>')
        s.add(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{s.grad(rg([(0, well[0]), (1, well[1])], .5, .35, .75))}"/>')
        if p and k not in STOP:
            s.add(f'<circle cx="{cx}" cy="{cy}" r="{r-2}" fill="none" stroke="#d8ffc8" stroke-width="2" opacity=".7"/>')
    # enable buttons: oxblood (Disabled, state 0) / green (Enabled, state 1)
    for k, (x, y, w, h) in ENABLE.items():
        plate(s, x, y, w, h, GREEN if p else OX, rx=8, rim=BRASS[1])
    # synchro
    x, y, w, h = SYNC
    # Synchro lit = green, as on the rule-themed pages (Recip, Greek Key, Program, Rose)
    plate(s, x, y, w, h, GREEN if p else BRASS, rx=8, pressed=False)
    text(s, x + w / 2, y + 32, 'Synchro', 16, '#fff6e0' if p else INK)
    # synchro % dial (t2)
    x, y, w, h = T2
    s.add(f'<rect x="{x+3}" y="{y+3}" width="{w-6}" height="{h-6}" rx="8" fill="{s.grad(rg([(0, IVORY[0]), (1, IVORY[1])], .5, .3, .8))}" stroke="{BRASS[1]}" stroke-width="3"/>')
    # +/- buttons
    for k, (x, y, w, h, t) in PM.items():
        plate(s, x, y, w, h, BRASS_DN if p else BRASS, rx=6, pressed=p, inset=2)

def glow(img, boxes, color, radius):
    layer = Image.new('RGBA', img.size, (0, 0, 0, 0))
    from PIL import ImageDraw
    d = ImageDraw.Draw(layer)
    for (x, y, w, h) in boxes:
        d.rounded_rectangle((x + 4, y + 4, x + w - 4, y + h - 4), 12, fill=color)
    layer = layer.filter(ImageFilter.GaussianBlur(radius))
    return Image.alpha_composite(layer, img) if False else Image.alpha_composite(img, layer)

def mottle(img):
    """low-frequency patina mottling + fine grain, background only"""
    # fixed seed: every picture of a page gets the same mottling, so crops match the page background exactly
    import numpy as np
    rng = np.random.default_rng(7)
    small = Image.fromarray(np.clip(128 + rng.normal(0, 40, (24, 40)), 0, 255).astype('uint8'), 'L').resize((W, H), Image.BICUBIC)
    grain = Image.fromarray(np.clip(128 + rng.normal(0, 10, (H, W)), 0, 255).astype('uint8'), 'L')
    m = ImageChops.add(small.point(lambda v: v * 0.5), grain.point(lambda v: v * 0.5), scale=1)
    rgb = img.convert('RGB')
    tint = Image.merge('RGB', [m.point(lambda v: v * 0.10), m.point(lambda v: v * 0.16), m.point(lambda v: v * 0.13)])
    out = ImageChops.add(rgb, tint, offset=-14)
    return out

def to565(img, protect=()):
    """Floyd-Steinberg dither to RGB565; returns PNG-ready RGB whose values are exact 565 levels.
    protect: rectangles kept un-dithered (pure flat colours such as the radios' white squares)."""
    import numpy as np
    a = np.asarray(img.convert('RGB'), dtype=np.float32).copy()
    mask = np.zeros(a.shape[:2], bool)
    for (x, y, w, h) in protect:
        mask[y:y + h, x:x + w] = True
    levels = np.array([31, 63, 31], np.float32)
    out = np.zeros_like(a)
    h_, w_ = a.shape[:2]
    for yy in range(h_):
        row = a[yy]
        for xx in range(w_):
            old = row[xx]
            q = np.round(np.clip(old, 0, 255) / 255 * levels) / levels * 255
            out[yy, xx] = q
            if mask[yy, xx]:
                continue
            e = old - q
            if xx + 1 < w_: row[xx + 1] += e * 7 / 16
            if yy + 1 < h_:
                nr = a[yy + 1]
                if xx > 0: nr[xx - 1] += e * 3 / 16
                nr[xx] += e * 5 / 16
                if xx + 1 < w_: nr[xx + 1] += e * 1 / 16
    # protected areas keep their own colour, untouched by error spilling in from neighbours
    orig = np.asarray(img.convert('RGB'), dtype=np.float32)
    out[mask] = (np.round(orig / 255 * levels) / levels * 255)[mask]
    # exact 565 -> 888 expansion the Nextion uses
    o = out.astype(np.int32)
    r5, g6, b5 = np.round(o[..., 0] / 255 * 31), np.round(o[..., 1] / 255 * 63), np.round(o[..., 2] / 255 * 31)
    rgb = np.stack([(r5 * 255 / 31), (g6 * 255 / 63), (b5 * 255 / 31)], -1).round().astype(np.uint8)
    return Image.fromarray(rgb, 'RGB')

def build(state, base=False):
    s = background()
    radio_labels(s, include_m4=not base)
    if not base:
        foreground(s, state)
    else:
        # the page background: everything static, and plain patina/plates where hideable or picture-backed
        foreground(s, 'normal')
    img = s.render()
    if state == 'pressed':
        # running lamps glow around active big buttons, synchro lit
        pass
    bg = mottle(img)
    return bg

def thumb():
    tw, th = THUMB
    s = SVG()
    s.add(f'<rect width="{W}" height="{H}" fill="#000"/>')
    f = s.grad(lg([(0, BRASS[0]), (.5, BRASS[1]), (1, BRASS[2])]))
    s.add(f'<rect x="0" y="0" width="{tw}" height="{th}" fill="{RIM}"/>')
    s.add(f'<rect x="1" y="1" width="{tw-2}" height="{th-2}" rx="4" fill="{f}" stroke="{RIM}" stroke-width="2"/>')
    s.add(f'<path d="M10 {th/2}h{tw-20}" stroke="{INK}" stroke-width="2.5"/>')
    rivet(s, 12, th / 2, 3); rivet(s, tw - 12, th / 2, 3)
    return s.render().crop((0, 0, tw, th))

if __name__ == '__main__':
    import os
    os.makedirs(OUT, exist_ok=True)
    protect = list(RADIOS.values())
    imgs = {'main_normal': build('normal'), 'main_pressed': build('pressed')}
    # Base: normal artwork minus M4 label, synchro button face and synchro dial (they can be hidden)
    base = build('normal', base=True)
    from PIL import ImageDraw
    patch = build('normal', base=True)
    clean = background(); radio_labels(clean, include_m4=False)
    clean_img = mottle(clean.render())
    for (x, y, w, h) in [SYNC, T2, RADIO_LBL['t15'][:4]]:
        base.paste(clean_img.crop((x, y, x + w, y + h)), (x, y))
    imgs['main_base'] = base
    for k, im in imgs.items():
        # radios: exact white squares
        d = ImageDraw.Draw(im)
        for (x, y, w, h) in protect:
            d.rectangle((x, y, x + w - 1, y + h - 1), fill=(255, 255, 255))
        to565(im, protect).save(f'{OUT}/{k}.png')
        print('wrote', k)
    to565(thumb()).save(f'{OUT}/slider_thumb.png')
    print('wrote slider_thumb')
