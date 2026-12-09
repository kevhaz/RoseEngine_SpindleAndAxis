#!/usr/bin/env python3
"""Verdigris & Ivory theme for ELFOS pageSplash (the Home page). Writes home_normal.png, home_pressed.png.
Ed's logo pictures (p0, p1, p9-p15) are left alone and shown inside a brass porthole."""
import math, sys, random
from gen_main import (SVG, lg, rg, plate, text, icon, gear, rivet, mottle, to565, ICON,
                      W, H, INK, BRASS, BRASS_DN, RIM, IVORY, TOPBAR, ENGRAVE)

OUT = sys.argv[1] if len(sys.argv) > 1 else 'out'

NAV = {'b0': (0, 2, 80, 70, 'Home'), 'b100': (140, 2, 100, 70, 'Main'), 'b101': (240, 2, 100, 70, 'One'),
       'b102': (340, 2, 100, 70, 'Index'), 'b103': (440, 2, 100, 70, 'Move'), 'b203': (540, 2, 125, 70, 'MultiSync'),
       'b3': (720, 2, 80, 70, 'More')}
BOTTOM = {'b104': (140, 410, 100, 70, 'Sync'), 'b105': (240, 410, 100, 70, 'Recip'), 'b200': (340, 410, 100, 70, 'Rose'),
          'b201': (440, 410, 125, 70, 'Greek Key'), 'b202': (565, 410, 125, 70, 'Program'),
          'b204': (626, 210, 100, 70, 'Geo')}
VERSION = (755, 461, 45, 19)          # t0
WINDOW = (229, 114, 347, 255)         # union of Ed's logo pictures p0, p1, p9-p15

# extra icons for the bottom row (24-unit viewBox)
def rose_path(k=5, r=9.5, cx=12, cy=12, n=360):
    pts = []
    for i in range(n + 1):
        t = 2 * math.pi * i / n
        rr = r * (0.55 + 0.45 * math.cos(k * t))
        pts.append((cx + rr * math.cos(t), cy + rr * math.sin(t)))
    return 'M' + ' L'.join(f'{x:.2f} {y:.2f}' for x, y in pts) + 'Z'

def geo_path(n=360):
    pts = []
    for i in range(n + 1):
        t = 2 * math.pi * i / n
        x = 7 * math.cos(t) + 3.4 * math.cos(5 * t)
        y = 7 * math.sin(t) + 3.4 * math.sin(5 * t)
        pts.append((12 + x, 12 + y))
    return 'M' + ' L'.join(f'{x:.2f} {y:.2f}' for x, y in pts) + 'Z'

ICON.update({
    'Geo': '<path d="' + geo_path() + '"/>',
    'Sync': '<path d="' + gear(6.5, 12, 3.4, 4.8, 9, 1.3) + '"/><path d="' + gear(17.5, 12, 3.4, 4.8, 9, 1.3) + '"/>'
            '<path d="M6.5 6.4h11M6.5 17.6h11" stroke-dasharray="1.6 1.2"/>',
    'Recip': '<circle cx="6" cy="12" r="4.2"/><circle cx="6" cy="12" r="0.9" fill="currentColor"/><path d="M8.6 9.2 15 12"/>'
             '<rect x="15" y="9.3" width="6.5" height="5.4" rx="0.8"/><path d="M13 19h9M13 5h9"/>',
    'Rose': '<path d="' + rose_path() + '"/><circle cx="12" cy="12" r="1" fill="currentColor"/>',
    'Greek Key': '<path d="M0.5 20.5H23.5"/>' + ''.join(f'<path d="M{x} 20.5V3.5H{x+10}V16H{x+3.5}V8H{x+6.5}V12"/>' for x in (1.5, 12.5)),
    'Program': '<rect x="3.5" y="3" width="17" height="18" rx="1.5"/><path d="M3.5 7.5 7 3"/>'
               + ''.join(f'<circle cx="{7+3.3*c}" cy="{9.5+3.3*r_}" r="0.9" fill="currentColor" stroke="none"/>'
                         for r_ in range(3) for c in range(4) if (r_ * 4 + c) % 3 != 1),
})

def build(state):
    p = state == 'pressed'
    s = SVG()
    s.add(f'<rect width="{W}" height="{H}" fill="{s.grad(lg([(0, "#3a7266"), (1, "#20443d")]))}"/>')
    def copper(vertical):
        return s.grad(lg([(0, '#f3b88a'), (.35, '#c8703a'), (.75, '#7a3414'), (1, '#4a1c08')], not vertical))
    def flange(x, y, vertical):
        if vertical:
            s.add(f'<rect x="{x-12}" y="{y-4}" width="24" height="8" rx="2" fill="{copper(True)}" stroke="#3a1606" stroke-width="1"/>')
        else:
            s.add(f'<rect x="{x-4}" y="{y-12}" width="8" height="24" rx="2" fill="{copper(False)}" stroke="#3a1606" stroke-width="1"/>')
    def rosette(cx, cy, R, k, rings=13, rot=0):
        s.add(f'<circle cx="{cx}" cy="{cy}" r="{R+6}" fill="{s.grad(lg([(0, BRASS[0]), (1, BRASS[2])]))}" stroke="{RIM}" stroke-width="2"/>')
        s.add(f'<circle cx="{cx}" cy="{cy}" r="{R}" fill="{s.grad(rg([(0, '#fff0b8'), (.6, '#d8aa4a'), (1, '#9c7428')], .4, .35, .8))}"/>')
        for set_, ph in ((0, 0), (1, math.pi / k)):
            for i in range(1, rings + 1):
                r0 = R * i / (rings + 1)
                amp = R * 0.045
                pts = []
                for t in range(0, 361, 3):
                    th = math.radians(t)
                    rr = r0 + amp * math.cos(k * th + ph + rot)
                    pts.append(f'{cx+rr*math.cos(th):.2f} {cy+rr*math.sin(th):.2f}')
                s.add(f'<path d="M{" L".join(pts)}Z" fill="none" stroke="#6a4a12" stroke-width="0.7" opacity="{0.85 if set_ == 0 else 0.55}"/>')
        s.add(f'<circle cx="{cx}" cy="{cy}" r="{R*0.12}" fill="{RIM}"/>')
    def cog(cx, cy, r, n, op=1):
        s.add(f'<path d="{gear(cx, cy, r*0.84, r, n, r*0.3)}" fill="{s.grad(lg([(0, "#d6a84a"), (1, "#6a4a12")]))}" '
              f'stroke="{RIM}" stroke-width="2" fill-rule="evenodd" opacity="{op}"/>')
        s.add(f'<circle cx="{cx}" cy="{cy}" r="{r*0.55}" fill="none" stroke="{RIM}" stroke-width="2" opacity=".6"/>')
        for k_ in range(6):
            aa = 2 * math.pi * k_ / 6
            s.add(f'<path d="M{cx+r*0.32*math.cos(aa):.1f} {cy+r*0.32*math.sin(aa):.1f}L{cx+r*0.55*math.cos(aa):.1f} {cy+r*0.55*math.sin(aa):.1f}" stroke="{RIM}" stroke-width="3" opacity=".7"/>')
    def handwheel(cx, cy, r):
        s.add(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="#7a1a0c" stroke-width="7"/>')
        s.add(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="#c83a22" stroke-width="3"/>')
        for k_ in range(5):
            aa = 2 * math.pi * k_ / 5 - math.pi / 2
            s.add(f'<path d="M{cx} {cy}L{cx+r*math.cos(aa):.1f} {cy+r*math.sin(aa):.1f}" stroke="#a8321e" stroke-width="4" stroke-linecap="round"/>')
        s.add(f'<circle cx="{cx}" cy="{cy}" r="6" fill="{s.grad(rg([(0, "#fff3c4"), (1, "#6a4a12")], .35, .35, .8))}"/>')

    # cogs behind the pipes (partly hidden by the porthole on purpose)
    cog(650, 128, 40, 13); cog(742, 150, 26, 9, .9); cog(612, 330, 30, 10); cog(214, 330, 26, 9, .9)
    # main horizontal pipe under the porthole, vertical risers at both ends
    s.add(f'<rect x="18" y="387" width="768" height="15" fill="{copper(False)}"/>')
    s.add(f'<rect x="18" y="96" width="15" height="300" fill="{copper(True)}"/>')
    s.add(f'<rect x="771" y="168" width="15" height="228" fill="{copper(True)}"/>')
    s.add(f'<path d="M18 387 a14 14 0 0 0 14 14" fill="none"/>')
    for ex, ey in ((25, 394), (778, 394)):
        s.add(f'<circle cx="{ex}" cy="{ey}" r="11" fill="{s.grad(rg([(0, "#f3b88a"), (1, "#5a2408")], .4, .35, .8))}" stroke="#3a1606" stroke-width="1"/>')
    for fx in (110, 205, 600, 690):
        flange(fx, 394, False)
    for fy in (160, 300):
        flange(25, fy, True)
    flange(778, 250, True)
    # branch from the riser to the gauge
    s.add(f'<rect x="30" y="196" width="34" height="11" fill="{copper(False)}"/>')
    # steam vents: nozzle caps
    s.add(f'<path d="M14 96h33l-5 -12h-23z" fill="{s.grad(lg([(0, BRASS[0]), (1, BRASS[2])]))}" stroke="{RIM}" stroke-width="1.5"/>')
    s.add(f'<path d="M763 168h31l-5 -12h-21z" fill="{s.grad(lg([(0, BRASS[0]), (1, BRASS[2])]))}" stroke="{RIM}" stroke-width="1.5"/>')
    # valve handwheel on the right riser, small petcock on the main pipe
    handwheel(778, 330, 22)
    s.add(f'<rect x="398" y="401" width="10" height="8" fill="{BRASS[2]}"/>')
    # rosettes (engine-turned discs)
    rosette(120, 318, 46, 12)
    rosette(700, 330, 34, 9, rot=0.3)
    # pressure gauge, piped from the riser
    gx, gy, gr = 120, 200, 56
    s.add(f'<circle cx="{gx}" cy="{gy}" r="{gr+7}" fill="{s.grad(lg([(0, BRASS[0]), (1, BRASS[2])]))}" stroke="{RIM}" stroke-width="2"/>')
    s.add(f'<circle cx="{gx}" cy="{gy}" r="{gr}" fill="{s.grad(rg([(0, IVORY[0]), (1, IVORY[1])], .5, .35, .8))}" stroke="{RIM}" stroke-width="1.5"/>')
    for k in range(0, 41):
        a_ = math.radians(225 - k * 270 / 40)
        r1 = gr - (11 if k % 5 == 0 else 6)
        s.add(f'<path d="M{gx+r1*math.cos(a_):.1f} {gy-r1*math.sin(a_):.1f}L{gx+(gr-3)*math.cos(a_):.1f} {gy-(gr-3)*math.sin(a_):.1f}" stroke="#2a1a06" stroke-width="{1.8 if k % 5 == 0 else .9}"/>')
    a0, a1 = math.radians(225 - 270 * 0.8), math.radians(-45)
    rr = gr * 0.66
    s.add(f'<path d="M{gx+rr*math.cos(a0):.1f} {gy-rr*math.sin(a0):.1f}A{rr} {rr} 0 0 1 {gx+rr*math.cos(a1):.1f} {gy-rr*math.sin(a1):.1f}" stroke="#a8321e" stroke-width="4" fill="none"/>')
    text(s, gx, gy + 26, 'PSI', 11, '#2a1a06')
    a_ = math.radians(225 - 270 * 0.62)
    s.add(f'<path d="M{gx} {gy}L{gx+gr*0.74*math.cos(a_):.1f} {gy-gr*0.74*math.sin(a_):.1f}" stroke="#1a0e02" stroke-width="3" stroke-linecap="round"/>')
    s.add(f'<circle cx="{gx}" cy="{gy}" r="6" fill="{s.grad(rg([(0, "#fff3c4"), (1, "#6a4a12")], .35, .35, .8))}"/>')

    # top bar
    s.add(f'<rect x="0" y="0" width="{W}" height="74" fill="{s.grad(lg([(0, TOPBAR[0]), (1, TOPBAR[1])]))}"/>')
    s.add(f'<rect x="0" y="72" width="{W}" height="3" fill="{s.grad(lg([(0, "#7d5a1c"), (.5, "#f6dc92"), (1, "#7d5a1c")], False))}"/>')
    plate(s, 82, 14, 56, 46, BRASS, rx=6, rivets=True, inset=0)
    text(s, 110, 43, 'ELFOS', 12, INK, spacing=0.5)
    s.add(f'<path d="{gear(692, 37, 15, 21, 12, 6)}" fill="{s.grad(lg([(0, BRASS[0]), (1, BRASS[2])]))}" stroke="{RIM}" stroke-width="1.2" fill-rule="evenodd"/>')

    # porthole around Ed's pictures: black glass so the pictures' own black backgrounds blend
    x, y, w, h = WINDOW
    s.add(f'<rect x="{x-14}" y="{y-12}" width="{w+28}" height="{h+24}" rx="22" fill="#000" opacity=".45" transform="translate(2,3)"/>')
    s.add(f'<rect x="{x-14}" y="{y-12}" width="{w+28}" height="{h+24}" rx="22" fill="{s.grad(lg([(0, BRASS[0]), (.5, BRASS[1]), (1, BRASS[2])]))}" stroke="{RIM}" stroke-width="2"/>')
    s.add(f'<rect x="{x-4}" y="{y-3}" width="{w+8}" height="{h+6}" rx="12" fill="#000000" stroke="{RIM}" stroke-width="3"/>')
    for rx_, ry_ in [(x - 7, y - 5), (x + w + 7, y - 5), (x - 7, y + h + 5), (x + w + 7, y + h + 5),
                     (x + w / 2, y - 7), (x + w / 2, y + h + 7), (x - 9, y + h / 2), (x + w + 9, y + h / 2)]:
        rivet(s, rx_, ry_, 3.2)

    # version plaque behind t0 (text drawn by the Nextion)
    vx, vy, vw, vh = VERSION
    s.add(f'<rect x="{vx-6}" y="{vy-2}" width="{vw+6}" height="{vh+2}" rx="4" fill="#12261f" stroke="{BRASS[1]}" stroke-width="1.5"/>')

    # buttons
    for group in (NAV, BOTTOM):
        for k, (bx, by, bw, bh, name) in group.items():
            active = k == 'b0'
            cols = (('#fff0b8', '#ffc94a', '#b8740e') if active else BRASS)
            plate(s, bx, by, bw, bh, BRASS_DN if p else cols, pressed=p)
            off = 1 if p else 0
            s.add(icon(name, bx + bw / 2 - 15 + off, by + 9 + off, 30, INK, 1.9))
            text(s, bx + bw / 2 + off, by + 58 + off, name, 12 if len(name) < 8 else 11, INK, spacing=0.3)
    img = s.render()
    from PIL import Image, ImageDraw, ImageFilter
    steam = Image.new('RGBA', img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(steam)
    random.seed(3)
    for (sx, sy, dx, dy, n) in ((40, 112, 1, 1.0, 10), (755, 182, -1, .1, 8)):
        for i in range(n):
            t = i / n
            px, py = sx + dx * (4 + 125 * t), sy - 10 - 12 * t + dy * 20 * t * t
            r = 7 + 20 * t
            px += random.uniform(-6, 6); py += random.uniform(-5, 5)
            d.ellipse((px - r, py - r * .75, px + r, py + r * .75), fill=(245, 248, 245, int(150 * (1 - t) + 40)))
    steam = steam.filter(ImageFilter.GaussianBlur(5))
    # keep steam clear of the top bar and of the porthole
    from PIL import ImageChops
    m = Image.new('L', img.size, 255); md = ImageDraw.Draw(m)
    md.rectangle((0, 0, W, 76), fill=0); md.rectangle((WINDOW[0] - 16, WINDOW[1] - 14, WINDOW[0] + WINDOW[2] + 16, WINDOW[1] + WINDOW[3] + 14), fill=0)
    steam.putalpha(ImageChops.multiply(steam.split()[3], m))
    img = Image.alpha_composite(img, steam)
    return mottle(img)

if __name__ == '__main__':
    import os
    os.makedirs(OUT, exist_ok=True)
    from PIL import ImageDraw
    x, y, w, h = WINDOW
    for st in ('normal', 'pressed'):
        im = build(st)
        d = ImageDraw.Draw(im)
        d.rounded_rectangle((x - 3, y - 2, x + w + 2, y + h + 1), 11, fill=(0, 0, 0))
        d.rectangle((x, y, x + w - 1, y + h - 1), fill=(0, 0, 0))
        to565(im, protect=[(x, y, w, h)]).save(f'{OUT}/home_{st}.png')
        print('wrote', st)
