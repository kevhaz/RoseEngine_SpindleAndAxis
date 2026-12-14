"""Run-time preview of pageMulti: idle (X row selected for the sliders) and running (Synchronized, three axes)."""
import sys
sys.argv = ['x', 'out']
from gen_multi import *
from page_kit import font, preview_glyphs
from PIL import Image, ImageDraw
N = Image.open('out/multi_normal.png').convert('RGBA'); P = Image.open('out/multi_pressed.png').convert('RGBA')
B = Image.open('out/multi_base.png').convert('RGBA'); TH = Image.open('out/slider_thumb.png').convert('RGBA')
PE = Image.open('out/prog_empty.png').convert('RGBA'); PF = Image.open('out/prog_full.png').convert('RGBA')
F = font
IVORY565, SAGE565 = (247, 240, 220), (207, 227, 184)
def frame(running):
    im = B.copy()
    def crop(src, r):
        x, y, w, h = r[:4]; im.paste(src.crop((x, y, x + w, y + h)), (x, y))
    sel_row = 0 if running else 1                       # index into ROWS
    crop(P, (BAND_X, ROWS[sel_row][2], BAND_W, BAND_H))  # the visible t-bar
    for r in list(NAV.values()) + list(BIG.values()) + [WIDE] + list(NUMS.values()) + list(SLIDERS.values()) + list(PM.values()):
        crop(N, r)
    on = {'Z', 'X', 'M3'} if running else {'X'}
    d = ImageDraw.Draw(im)
    for i, (_, name, ry) in enumerate(ROWS):
        c = cells(ry)
        for key, r in c.items():
            if name == 'Spindle' and key in NOT_SPINDLE: continue
            if key == 'WAV':
                x, y, w, h = r; d = ImageDraw.Draw(im); d.rectangle((x, y, x + w - 1, y + h - 1), fill=SAGE565 if name == 'X' else IVORY565); continue
            if key == 'CHK': continue
            pressed = (key == 'AX' and name in on) or (key == 'ENA' and name in on) or (key == 'DIR' and name == 'X')
            crop(P if pressed else N, r)
    if running: crop(P, BIG['bt0']); crop(P, WIDE)
    x, y, w, h = (96, 364, 605, 10); im.paste(PE, (x, y)); im.paste(PF.crop((0, 0, int(w * .5), h)), (x, y))
    im = preview_glyphs(im, BIG, {'bt1': 'X', 'bt0': 'G'}, STOP)
    d = ImageDraw.Draw(im)
    def ctext(r, t, sz, fill, f=None):
        x, y, w, h = r[:4]; d.text((x + w / 2, y + h / 2), t, font=f or F(sz), fill=fill, anchor='mm')
    vals = {'Z': ('2.000', '4', '1500', '40'), 'X': ('0.500', '4', '900', '25'), 'M3': ('30.0', '4', '1200', '60'),
            'M4': ('0', '0', '800', '0'), 'Spindle': ('4', '4', '', '')}
    for _, name, ry in ROWS:
        c = cells(ry); t, wv, mx, pc = vals[name]
        ctext(c['TGT'], t, 16, (20, 12, 4)); ctext(c['WAV'], wv, 16, (20, 12, 4))
        if mx: ctext(c['MAX'], mx, 15, (20, 12, 4)); ctext(c['PCT'], pc, 15, (20, 12, 4))
        ctext(c['ENA'], 'Enabled' if name in on else 'Disabled', 14, (255, 248, 232))
        ctext(c['DIR'], '↶' if name in ('Z', 'X') else '↷', 20, (42, 26, 6))
        x, y, w, h = c['CHK']; d.rectangle((x, y, x + w - 1, y + h - 1), fill=(255, 255, 255), outline=(30, 30, 30), width=2)
        if name in on: d.line((x + 8, y + 19, x + 16, y + 28, x + 29, y + 9), fill=(30, 30, 30), width=4)
    ctext(T7, 'P', 15, (243, 215, 138))
    for k, v in {'n51': '15000', 'n53': '15000', 'n52': '20000', 'n54': '20000'}.items(): ctext(NUMS[k], v, 18, (20, 12, 4))
    for k in PM: ctext(PM[k], '+' if 'Plus' in k else '-', 22, (42, 26, 6))
    for k in ('h1', 'h0'):
        x, y, w, h = SLIDERS[k]; ty = int(y + h - TH.height - (h - TH.height) * 0.4); im.alpha_composite(TH, (x, ty)); d = ImageDraw.Draw(im)
        d.rectangle(((23 if k == 'h1' else 728), 266, (23 if k == 'h1' else 728) + 49, 289), fill=(247, 227, 173)); d.text(((23 if k == 'h1' else 728) + 25, 266 + 12), '40%', font=F(18), fill=(20, 12, 4), anchor='mm')
    return im.convert('RGB')
c = Image.new('RGB', (800, 980), (40, 40, 40)); c.paste(frame(False), (0, 0)); c.paste(frame(True), (0, 500)); c.save('out/preview_multi.png')
