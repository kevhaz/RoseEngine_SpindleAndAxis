"""Run-time preview of pageSync: idle (Z, Revolutions, CW) and running (M3 radial, Degrees, enabled, Go pressed)."""
import sys
sys.argv = ['x', 'out']
from gen_sync import *
from page_kit import font, preview_glyphs
from PIL import Image, ImageDraw
N = Image.open('out/sync_normal.png').convert('RGBA'); P = Image.open('out/sync_pressed.png').convert('RGBA')
B = Image.open('out/sync_base.png').convert('RGBA'); TH = Image.open('out/slider_thumb.png').convert('RGBA')
PE = Image.open('out/prog_empty.png').convert('RGBA'); PF = Image.open('out/prog_full.png').convert('RGBA')
F = font
def frame(running):
    im = B.copy()
    def crop(src, r):
        x, y, w, h = r[:4]; im.paste(src.crop((x, y, x + w, y + h)), (x, y))
    vis = list(NAV.values()) + list(BIG.values()) + list(ENABLE.values()) + [SYNC, T2] + list(NUMS.values()) \
        + list(SLIDERS.values()) + list(PM.values()) + [r[:4] for r in DIR.values()]
    if running: vis.append(RADIUS)
    for r in vis: crop(N, r)
    # Revolutions / Degrees: lit one comes from the pressed picture
    lit = 'bt4' if running else 'bt5'
    for k, r in SEG.items(): crop(P if k == lit else N, r)
    if running: crop(P, BIG['bt0']); crop(P, ENABLE['bt10']); crop(P, ENABLE['bt11'])
    x, y, w, h = PROG; im.paste(PE, (x, y)); im.paste(PF.crop((0, 0, int(w * .6), h)), (x, y))
    im = preview_glyphs(im, BIG, {'bt2': 'Q', 'bt1': 'X', 'bt0': 'G', 'bt3': 'P'}, STOP)
    d = ImageDraw.Draw(im)
    def ctext(r, t, sz, fill, dx=0):
        x, y, w, h = r[:4]; d.text((x + w / 2 + dx, y + h / 2), t, font=F(sz), fill=fill, anchor='mm')
    for k in ENABLE: ctext(ENABLE[k], 'Enabled' if running else 'Disabled', 17, (255, 248, 232))
    ctext(T2, '100%', 20, (20, 12, 4))
    for k, v in {'n51': '15000', 'n53': '15000', 'n52': '20000', 'n54': '20000'}.items(): ctext(NUMS[k], v, 18, (20, 12, 4))
    for k in PM: ctext(PM[k], '+' if 'Plus' in k else '-', 22, (42, 26, 6))
    cw_sel = not running
    ctext(DIR['b6'], 'CCW', 18, (255, 0, 0) if not cw_sel else (0, 0, 0), dx=14)
    ctext(DIR['b5'], 'CW', 18, (255, 0, 0) if cw_sel else (0, 0, 0), dx=14)
    ctext(COUNT, '2', 18, (20, 12, 4))
    ctext(READ['t13'], '90' if running else '3', 22, (20, 12, 4)); ctext(READ['t14'], '12.70', 22, (20, 12, 4))
    if running:
        ctext((398, 140, 127, 42), 'M3 Radius', 17, (243, 215, 138)); ctext(RADIUS, '25.4', 20, (20, 12, 4))
    for k in ('h1', 'h0'):
        x, y, w, h = SLIDERS[k]; ty = int(y + h - TH.height - (h - TH.height) * 0.45); im.alpha_composite(TH, (x, ty)); d = ImageDraw.Draw(im)
        d.text((x + w / 2, 298 + 12), '45%', font=F(18), fill=(20, 12, 4), anchor='mm')
    sel = {'r3' if running else 'r1', 'rRightHand'}
    for k, (x, y, w, h) in RADIOS.items():
        cx, cy = x + w / 2, y + h / 2; rr = 15 if w == 50 else 13
        d.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), outline=(30, 30, 30), width=3)
        if k in sel: d.ellipse((cx - rr + 7, cy - rr + 7, cx + rr - 7, cy + rr - 7), fill=(30, 30, 30))
    return im.convert('RGB')
c = Image.new('RGB', (800, 980), (40, 40, 40)); c.paste(frame(False), (0, 0)); c.paste(frame(True), (0, 500)); c.save('out/preview_sync.png')
