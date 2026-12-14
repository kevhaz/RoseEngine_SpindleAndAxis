"""Run-time preview of pageMove: idle (Z preset 1) and running (X preset 2, enabled, Go pressed)."""
import sys
sys.argv = ['x', 'out']
from gen_move import *
from page_kit import font, preview_glyphs
from PIL import Image, ImageDraw
N = Image.open('out/move_normal.png').convert('RGBA'); P = Image.open('out/move_pressed.png').convert('RGBA')
B = Image.open('out/move_base.png').convert('RGBA'); TH = Image.open('out/slider_thumb.png').convert('RGBA')
PE = Image.open('out/prog_empty.png').convert('RGBA'); PF = Image.open('out/prog_full.png').convert('RGBA')
F = font
def frame(running):
    im = B.copy()
    def crop(src, r):
        x, y, w, h = r[:4]; im.paste(src.crop((x, y, x + w, y + h)), (x, y))
    vis = list(NAV.values()) + list(BIG.values()) + list(ENABLE.values()) + list(NUMS.values()) + list(SLIDERS.values()) \
        + list(PM.values()) + [r[:4] for r in AXIS_LBL.values()] + [r[:4] for r in NUM_LBL.values()] + list(DIVIDERS.values())
    for r in vis: crop(N, r)
    if running: crop(P, BIG['bt0']); crop(P, ENABLE['bt11'])
    x, y, w, h = PROG; im.paste(PE, (x, y)); im.paste(PF.crop((0, 0, int(w * .35), h)), (x, y))
    im = preview_glyphs(im, BIG, {'bt2': 'Z', 'bt1': 'X', 'bt0': 'G', 'bt3': '['}, STOP)
    d = ImageDraw.Draw(im)
    def ctext(r, t, sz, fill):
        x, y, w, h = r[:4]; d.text((x + w / 2, y + h / 2), t, font=F(sz), fill=fill, anchor='mm')
    ctext(ENABLE['bt11'], 'Enabled' if running else 'Disabled', 17, (255, 248, 232))
    for k, (x, y, w, h, t) in CAPTIONS.items(): ctext((x, y, w, h), t, 17, (243, 215, 138))
    ctext(READ['t7'], '2.500', 22, (20, 12, 4)); ctext(READ['n0'], '3' if running else '0', 22, (20, 12, 4))
    ctext(NUMS['n53'], '15000', 18, (20, 12, 4)); ctext(NUMS['n54'], '20000', 18, (20, 12, 4))
    for k in PM: ctext(PM[k], '+' if 'Plus' in k else '-', 22, (42, 26, 6))
    x, y, w, h = SLIDERS['h0']; ty = int(y + h - TH.height - (h - TH.height) * 0.6); im.alpha_composite(TH, (x, ty)); d = ImageDraw.Draw(im)
    d.text((x + w / 2, 298 + 12), '60%', font=F(18), fill=(20, 12, 4), anchor='mm')
    sel = 'r12' if running else 'r1'
    for k, (x, y, w, h) in RADIOS.items():
        cx, cy = x + w / 2, y + h / 2; d.ellipse((cx - 15, cy - 15, cx + 15, cy + 15), outline=(30, 30, 30), width=3)
        if k == sel: d.ellipse((cx - 8, cy - 8, cx + 8, cy + 8), fill=(30, 30, 30))
    return im.convert('RGB')
c = Image.new('RGB', (800, 980), (40, 40, 40)); c.paste(frame(False), (0, 0)); c.paste(frame(True), (0, 500)); c.save('out/preview_move.png')
