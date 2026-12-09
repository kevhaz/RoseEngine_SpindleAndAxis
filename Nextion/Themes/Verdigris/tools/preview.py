import sys
sys.argv=['x','out']
from gen_main import *
from PIL import Image, ImageDraw, ImageFont
N=Image.open('out/main_normal.png').convert('RGBA'); P=Image.open('out/main_pressed.png').convert('RGBA'); TH=Image.open('out/slider_thumb.png').convert('RGBA')
F=lambda sz: ImageFont.truetype(__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'..','fonts','DejaVuSans-Bold.ttf'), sz)
def frame(running):
    im=N.copy()
    def crop_from(src, r):
        x,y,w,h=r[:4]; im.paste(src.crop((x,y,x+w,y+h)),(x,y))
    if running:
        crop_from(P, BIG['bt3']); crop_from(P, ENABLE['bt10']); crop_from(P, SYNC)
    d=ImageDraw.Draw(im)
    def ctext(r,t,sz,fill):
        x,y,w,h=r[:4]; d.text((x+w/2,y+h/2),t,font=F(sz),fill=fill,anchor='mm')
    # icon stand-ins (Ed's glyph font draws these)
    S=SVG()
    arrows={'bt2':'M7 7a7 7 0 1 1-1.8 7 M7 2.5V7h4.5','bt3':'M17 7a7 7 0 1 0 1.8 7 M17 2.5V7h-4.5','bt5':'M20 12H5M11 5l-7 7 7 7','bt6':'M4 12h15M13 5l7 7-7 7','bt0':'M9 14 4 9l5-5 M4 9h10a6 6 0 0 1 0 12h-3','bt4':'M9 14 4 9l5-5 M4 9h10a6 6 0 0 1 0 12h-3','bt1':'M6 6l12 12M18 6 6 18','bt7':'M6 6l12 12M18 6 6 18'}
    for k,(x,y,w,h) in BIG.items():
        col='#fff3e0' if k in STOP else INK
        S.add(f'<g transform="translate({x+w/2-24},{y+h/2-24}) scale(2)" fill="none" stroke="{col}" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"><path d="{arrows[k]}"/></g>')
    ov=S.render().copy(); ov.putalpha(ov.split()[3]) 
    # make overlay transparent where nothing drawn
    im=Image.alpha_composite(im, ov) if False else im
    svg_ov=S
    png=cairosvg.svg2png(bytestring=(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}">'+''.join(S.body)+'</svg>').encode())
    im=Image.alpha_composite(im, Image.open(io.BytesIO(png)).convert('RGBA'))
    d=ImageDraw.Draw(im)
    for k,r in ENABLE.items(): ctext(r,'Enabled' if (running and k=='bt10') else 'Disabled',17,(255,248,232))
    ctext(T2,'100%',20,(20,12,4))
    for k,v in {'n51':'15000','n53':'15000','n52':'20000','n54':'20000'}.items(): ctext(NUMS[k],v,20,(20,12,4))
    for k,(x,y,w,h,t) in PM.items(): ctext((x,y,w,h),t,26,(42,26,6))
    for k,(x,y,w,h) in SLIDERS.items():
        pct=51 if k=='h1' else 53
        ty=int(y+h-TH.height-(h-TH.height)*pct/100)
        im.alpha_composite(TH,(x,ty)); d=ImageDraw.Draw(im)
        d.text((x+w/2,298+12),f'{pct}%',font=F(18),fill=(20,12,4),anchor='mm')
    for k,(x,y,w,h) in RADIOS.items():
        cx,cy=x+w/2,y+h/2; d.ellipse((cx-15,cy-15,cx+15,cy+15),outline=(30,30,30),width=3)
        if k=='r1': d.ellipse((cx-8,cy-8,cx+8,cy+8),fill=(30,30,30))
    return im.convert('RGB')
a=frame(False); b=frame(True)
c=Image.new('RGB',(800,980),(40,40,40)); c.paste(a,(0,0)); c.paste(b,(0,500)); c.save('out/preview_runtime.png')
base=Image.open('out/main_base.png'); base.save('out/preview_base.png')
