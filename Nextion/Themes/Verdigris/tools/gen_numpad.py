#!/usr/bin/env python3
"""Verdigris & Ivory theme for ELFOS pageNumberPad, with Kevin's new layout:
a wide read-out with a Delete key beside it, a 3 x 4 keypad, and Cancel / OK stacked on the right.
Writes numpad_base.png, numpad_normal.png, numpad_pressed.png."""
import sys
from gen_main import (SVG, lg, rg, plate, text, gear, rivet, mottle, to565,
                      W, H, INK, BRASS, BRASS_DN, RIM, IVORY, OX, GREEN, ENGRAVE)

OUT = sys.argv[1] if len(sys.argv) > 1 else 'out'

KW, KH = 170, 80
COLS = (40, 225, 410)
ROWS = (115, 205, 295, 385)
KEYS = {'b1': (0, 0, '1'), 'b2': (1, 0, '2'), 'b3': (2, 0, '3'),
        'b4': (0, 1, '4'), 'b5': (1, 1, '5'), 'b6': (2, 1, '6'),
        'b7': (0, 2, '7'), 'b8': (1, 2, '8'), 'b9': (2, 2, '9'),
        'b13': (0, 3, '−'), 'b0': (1, 3, '0'), 'b12': (2, 3, '.')}
KEY_RECT = {k: (COLS[c], ROWS[r], KW, KH) for k, (c, r, _) in KEYS.items()}
DISPLAY = (40, 20, 560, 80)          # t0
DEL = (615, 20, 145, 80)             # bDel (new)
CANCEL = (615, 115, 145, 170)        # b10
OK = (615, 295, 145, 170)            # b11
FRAME = (28, 108, 744, 364)          # brass bed under the keys


def socket(s, r):
    x, y, w, h = r
    s.add(f'<rect x="{x+2}" y="{y+2}" width="{w-4}" height="{h-4}" rx="14" fill="#14302a" stroke="#0b1a16" stroke-width="2"/>')
    s.add(f'<rect x="{x+4}" y="{y+5}" width="{w-8}" height="{h-8}" rx="12" fill="none" stroke="#000" stroke-width="3" opacity=".35"/>')


def key(s, r, label, pressed, kind='digit'):
    """typewriter-style key: brass bezel with an ivory cap (digits) or an enamel cap (actions)"""
    x, y, w, h = r
    d = 3 if pressed else 0
    s.add(f'<rect x="{x+4}" y="{y+6}" width="{w-8}" height="{h-8}" rx="14" fill="#000" opacity="{0.2 if pressed else 0.5}"/>')
    s.add(f'<rect x="{x+3}" y="{y+2+d}" width="{w-6}" height="{h-6}" rx="14" fill="{s.grad(lg([(0, (BRASS_DN if pressed else BRASS)[0]), (1, (BRASS_DN if pressed else BRASS)[2])]))}" stroke="{RIM}" stroke-width="2"/>')
    if kind == 'digit':
        cap = ('#efe4c6', '#cbbd98') if pressed else IVORY
        ink = INK
    elif kind == 'ok':
        cap = ('#7fbf6f', '#2a5f22') if pressed else GREEN
        ink = '#fff6e0'
    elif kind == 'cancel':
        cap = ('#d0543a', '#7a1e0e') if pressed else OX
        ink = '#fff6e0'
    else:  # delete
        cap = ('#c99a3c', '#7d5a1c') if pressed else ('#f6dc92', '#b8862e')
        ink = INK
    cx0, cy0, cw, ch = x + 11, y + 9 + d, w - 22, h - 20
    s.add(f'<rect x="{cx0}" y="{cy0}" width="{cw}" height="{ch}" rx="10" fill="{s.grad(rg([(0, cap[0]), (1, cap[1])], .5, .25, .9))}" stroke="{RIM}" stroke-width="1.5"/>')
    if not pressed:
        s.add(f'<path d="M{cx0+10} {cy0+2.5}h{cw-20}" stroke="#ffffff" stroke-width="1.5" opacity=".6"/>')
    for rx_, ry_ in ((x + 9, y + 8 + d), (x + w - 9, y + 8 + d), (x + 9, y + h - 10 + d), (x + w - 9, y + h - 10 + d)):
        rivet(s, rx_, ry_, 2.2)
    mx, my = x + w / 2, cy0 + ch / 2
    if kind == 'digit':
        if label == '\u2212':   # draw the minus as a bar (the font's minus is thin)
            s.add(f'<rect x="{mx-14}" y="{my-3}" width="28" height="6" rx="1" fill="{ink}"/>')
        else:
            size = 56 if label == '.' else 44
            text(s, mx, my + size * 0.36, label, size, ink, family='Oswald', weight='500')
    elif kind == 'delete':
        # backspace symbol: a tag pointing left with an X
        s.add(f'<path d="M{mx-30} {my}l16-17h40a5 5 0 0 1 5 5v24a5 5 0 0 1-5 5h-40z" fill="none" stroke="{ink}" stroke-width="3.2" stroke-linejoin="round"/>')
        s.add(f'<path d="M{mx-2} {my-8}l16 16M{mx+14} {my-8}l-16 16" stroke="{ink}" stroke-width="3.2" stroke-linecap="round"/>')
    else:
        text(s, mx, my + 11, label, 34 if label == 'OK' else 26, ink)


def background(s):
    s.add(f'<rect width="{W}" height="{H}" fill="{s.grad(lg([(0, "#3a7266"), (1, "#20443d")]))}"/>')
    for cx, cy, r, n in [(760, 470, 70, 18), (20, 20, 40, 12)]:
        s.add(f'<path d="{gear(cx, cy, r*0.82, r, n, r*0.35)}" fill="#163530" opacity=".35" fill-rule="evenodd"/>')
    # brass bed for the keys, with rivets
    x, y, w, h = FRAME
    s.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="18" fill="{s.grad(lg([(0, "#2c5a4e"), (1, "#173a32")]))}" stroke="{BRASS[1]}" stroke-width="4"/>')
    for rx_ in range(x + 14, x + w, 58):
        rivet(s, rx_, y + 1, 3); rivet(s, rx_, y + h - 1, 3)
    # read-out: brass register window
    x, y, w, h = DISPLAY
    s.add(f'<rect x="{x-6}" y="{y-6}" width="{w+12}" height="{h+12}" rx="14" fill="{s.grad(lg([(0, BRASS[0]), (.5, BRASS[1]), (1, BRASS[2])]))}" stroke="{RIM}" stroke-width="2"/>')
    for rx_, ry_ in ((x - 1, y - 1), (x + w + 1, y - 1), (x - 1, y + h + 1), (x + w + 1, y + h + 1)):
        rivet(s, rx_, ry_, 2.6)
    s.add(f'<rect x="{x+4}" y="{y+4}" width="{w-8}" height="{h-8}" rx="8" fill="{s.grad(rg([(0, IVORY[0]), (1, IVORY[1])], .5, .3, .9))}" stroke="{RIM}" stroke-width="2"/>')
    s.add(f'<rect x="{x+7}" y="{y+7}" width="{w-14}" height="{h-14}" rx="6" fill="none" stroke="#000" stroke-width="3" opacity=".12"/>')
    for r in list(KEY_RECT.values()) + [DEL, CANCEL, OK]:
        socket(s, r)


def build(kind):
    s = SVG()
    background(s)
    if kind != 'base':
        p = kind == 'pressed'
        for k, (c, r_, lab) in KEYS.items():
            key(s, KEY_RECT[k], lab, p)
        key(s, DEL, '', p, 'delete')
        key(s, CANCEL, 'Cancel', p, 'cancel')
        key(s, OK, 'OK', p, 'ok')
    return mottle(s.render())


if __name__ == '__main__':
    import os
    os.makedirs(OUT, exist_ok=True)
    for kind in ('base', 'normal', 'pressed'):
        to565(build(kind)).save(f'{OUT}/numpad_{kind}.png')
        print('wrote', kind)
