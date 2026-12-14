"""Shared pieces for the newer page generators (Move, Sync, ...): top bar, navigation plates, big buttons,
slider columns, enable plates and run-time preview helpers. The drawing primitives and palette live in gen_main."""
import io, os
from gen_main import (SVG, lg, rg, plate, text, icon, gear, rivet, mottle, to565,
                      W, H, INK, BRASS, BRASS_DN, RIM, IVORY, OX, GREEN, REDEN, REDEN_ON, TOPBAR, ENGRAVE)
import gen_home  # noqa: F401  (registers the Sync / Recip / Rose / Greek Key / Program / Geo icons)

LIT = ('#fff0b8', '#ffc94a', '#b8740e')
HERE = os.path.dirname(os.path.abspath(__file__))
FONT_DIR = os.path.join(HERE, '..', 'fonts')


def patina(s, gears=((395, 500, 46, 14), (90, 520, 70, 18), (720, 520, 64, 16))):
    s.add(f'<rect width="{W}" height="{H}" fill="{s.grad(lg([(0, "#3a7266"), (1, "#20443d")]))}"/>')
    for cx, cy, r, n in gears:
        s.add(f'<path d="{gear(cx, cy, r*0.82, r, n, r*0.35)}" fill="#163530" opacity=".35" fill-rule="evenodd"/>')


def topbar(s, gaps):
    """brass-dark bar with the gold rule; each gap (x0, x1) between nav plates gets a plaque or a cog"""
    s.add(f'<rect x="0" y="0" width="{W}" height="74" fill="{s.grad(lg([(0, TOPBAR[0]), (1, TOPBAR[1])]))}"/>')
    s.add(f'<rect x="0" y="72" width="{W}" height="3" fill="{s.grad(lg([(0, "#7d5a1c"), (.5, "#f6dc92"), (1, "#7d5a1c")], False))}"/>')
    for i, (x0, x1) in enumerate(gaps):
        w = x1 - x0
        if i == 0 and w >= 40:
            plate(s, x0 + 2, 14, w - 4, 46, BRASS, rx=6, rivets=True, inset=0)
            text(s, (x0 + x1) / 2, 43, 'ELFOS', 12 if w >= 55 else 9, INK, spacing=0.5 if w >= 55 else 0)
        else:
            cx, r = (x0 + x1) / 2, min(21, w / 2 - 4)
            s.add(f'<path d="{gear(cx, 37, r*0.7, r, 12, r*0.3)}" fill="{s.grad(lg([(0, BRASS[0]), (1, BRASS[2])]))}" '
                  f'stroke="{RIM}" stroke-width="1.2" fill-rule="evenodd"/>')


def rule(s, y, h=5):
    s.add(f'<rect x="0" y="{y}" width="{W}" height="{h}" fill="{s.grad(lg([(0, "#7d5a1c"), (.5, "#f6dc92"), (1, "#7d5a1c")], False))}"/>')


def nav(s, NAV, ACTIVE, p):
    for k, (x, y, w, h, name) in NAV.items():
        plate(s, x, y, w, h, BRASS_DN if p else (LIT if k == ACTIVE else BRASS), pressed=p)
        off = 1 if p else 0
        s.add(icon(name, x + w / 2 - 15 + off, y + 9 + off, 30, INK, 1.9))
        text(s, x + w / 2 + off, y + 58 + off, name, 11 if len(name) > 7 else 12, INK, spacing=0.3)


def big(s, BIG, STOP, p):
    for k, (x, y, w, h) in BIG.items():
        plate(s, x, y, w, h, BRASS_DN if p else BRASS, rx=14, pressed=p, rivets=True)
        well = (REDEN_ON if p else REDEN) if k in STOP else ((('#8fd07a', '#2f6a22') if p else ('#a07a34', '#6a4a12')))
        cx, cy, r = x + w / 2, y + h / 2, 40
        s.add(f'<circle cx="{cx}" cy="{cy}" r="{r+3}" fill="{RIM}"/>')
        s.add(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{s.grad(rg([(0, well[0]), (1, well[1])], .5, .35, .75))}"/>')
        if p and k not in STOP:
            s.add(f'<circle cx="{cx}" cy="{cy}" r="{r-2}" fill="none" stroke="#d8ffc8" stroke-width="2" opacity=".7"/>')


def dial(s, r, cols=IVORY):
    x, y, w, h = r[:4]
    s.add(f'<rect x="{x+3}" y="{y+3}" width="{w-6}" height="{h-6}" rx="8" fill="{s.grad(rg([(0, cols[0]), (1, cols[1])], .5, .3, .8))}" stroke="{BRASS[1]}" stroke-width="3"/>')


SMOKED = ('#e6dcc2', '#b9ab88')


def enamel(s, r, rx=10):
    x, y, w, h = r
    s.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="#ffffff" stroke="{BRASS[1]}" stroke-width="3"/>')


def slider_column(s, NUMS, SLIDERS, PM, p):
    for _, r in NUMS.items():
        dial(s, r)
    for _, (x, y, w, h) in SLIDERS.items():
        s.add(f'<rect x="{x+4}" y="{y+1}" width="{w-8}" height="{h-2}" rx="8" fill="{s.grad(lg([(0, "#d8ccac"), (.5, "#fffaf0"), (1, "#d8ccac")], False))}" stroke="{BRASS[1]}" stroke-width="4"/>')
        for k in range(1, 10):
            ty = y + 8 + k * (h - 16) / 10
            s.add(f'<path d="M{x+12} {ty:.1f}h10M{x+w-22} {ty:.1f}h10" stroke="#8a7a5a" stroke-width="1.2"/>')
    for k, (x, y, w, h) in PM.items():
        plate(s, x, y, w, h, BRASS_DN if p else BRASS, rx=6, pressed=p, inset=2)


def enable_plates(s, ENABLE, p):
    for k, (x, y, w, h) in ENABLE.items():
        plate(s, x, y, w, h, GREEN if p else OX, rx=8, rim=BRASS[1])


def engraved(s, x, y, t, size=18, spacing=1):
    text(s, x, y, t, size, ENGRAVE, shadow='#0b1a16', spacing=spacing)


def rosette(s, cx, cy, R, k=12, rings=13, d_profile=False, twist=0.0):
    """engine-turned rosette: sine profile (two phased sets) or Holtzapffel D profile (convex lobes, cusp valleys)"""
    import math
    s.add(f'<circle cx="{cx}" cy="{cy}" r="{R+6}" fill="{s.grad(lg([(0, BRASS[0]), (1, BRASS[2])]))}" stroke="{RIM}" stroke-width="2"/>')
    s.add(f'<circle cx="{cx}" cy="{cy}" r="{R}" fill="{s.grad(rg([(0, "#fff0b8"), (.6, "#d8aa4a"), (1, "#9c7428")], .4, .35, .8))}"/>')
    sets = ((0, 0.0),) if d_profile else ((0, 0.0), (1, math.pi / k))
    for set_, ph0 in sets:
        for i in range(1, rings + 1):
            r0 = R * (i + 0.6) / (rings + 1.6)
            amp = R * (0.075 * (0.45 + 0.55 * i / rings) if d_profile else 0.045)
            pts = []
            for t in range(0, 721):
                th = math.radians(t / 2)
                if d_profile:
                    u = (k * th / 2 + i * twist) % math.pi
                    rr = r0 - amp + amp * math.sin(u) ** 0.6
                else:
                    rr = r0 + amp * math.cos(k * th + ph0)
                pts.append(f'{cx+rr*math.cos(th):.2f} {cy+rr*math.sin(th):.2f}')
            s.add(f'<path d="M{" L".join(pts)}Z" fill="none" stroke="#6a4a12" stroke-width="0.75" opacity="{0.8 if set_ == 0 else 0.55}"/>')
    s.add(f'<circle cx="{cx}" cy="{cy}" r="{R*0.08}" fill="{RIM}"/>')


def save_set(prefix, build, protect, OUT, black=()):
    """write <prefix>_base/normal/pressed.png; protect = flat areas kept un-dithered: radio squares (white) or (rect, colour)"""
    from PIL import ImageDraw
    os.makedirs(OUT, exist_ok=True)
    for kind in ('base', 'normal', 'pressed'):
        im = build(kind)
        d = ImageDraw.Draw(im)
        rects = []
        for pr in protect:                         # (x, y, w, h) -> white, or (x, y, w, h, (r, g, b))
            x, y, w, h = pr[:4]
            d.rectangle((x, y, x + w - 1, y + h - 1), fill=pr[4] if len(pr) > 4 else (255, 255, 255))
            rects.append((x, y, w, h))
        to565(im, rects).save(f'{OUT}/{prefix}_{kind}.png')
        print('wrote', prefix, kind)


# ---------- preview helpers ----------
def font(size, name='DejaVuSans-Bold.ttf'):
    from PIL import ImageFont
    return ImageFont.truetype(os.path.join(FONT_DIR, name), size)


GLYPHS = {'Z': 'M7 7a7 7 0 1 1-1.8 7 M7 2.5V7h4.5', 'Q': 'M7 7a7 7 0 1 1-1.8 7 M7 2.5V7h4.5',
          'P': 'M17 7a7 7 0 1 0 1.8 7 M17 2.5V7h-4.5', '[': 'M9 14 4 9l5-5 M4 9h10a6 6 0 0 1 0 12h-3',
          'G': 'M9 6l6 6-6 6', 'X': 'M6 6l12 12M18 6 6 18'}


def preview_glyphs(im, BIG, glyph_of, STOP):
    import cairosvg
    from PIL import Image
    body = ''
    for k, (x, y, w, h) in BIG.items():
        col = '#fff3e0' if k in STOP else INK
        body += (f'<g transform="translate({x+w/2-24},{y+h/2-24}) scale(2)" fill="none" stroke="{col}" stroke-width="2.6" '
                 f'stroke-linecap="round" stroke-linejoin="round"><path d="{GLYPHS[glyph_of[k]]}"/></g>')
    png = cairosvg.svg2png(bytestring=f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}">{body}</svg>'.encode())
    return Image.alpha_composite(im, Image.open(io.BytesIO(png)).convert('RGBA'))
