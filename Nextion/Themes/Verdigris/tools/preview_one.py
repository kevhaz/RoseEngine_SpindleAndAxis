import sys, io
sys.argv=['x','out']
from gen_one import *
import cairosvg
from PIL import Image, ImageDraw, ImageFont
N=Image.open('out/one_normal.png').convert('RGBA'); P=Image.open('out/one_pressed.png').convert('RGBA'); B=Image.open('out/one_base.png').convert('RGBA')
TH=Image.open('out/slider_thumb.png').convert('RGBA')
F=lambda sz: ImageFont.truetype(__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'..','fonts','DejaVuSans-Bold.ttf'), sz)
def frame(running):
    im=B.copy()
    def crop(src,r):
        x,y,w,h=r[:4]; im.paste(src.crop((x,y,x+w,y+h)),(x,y))
    visible=[NAV[k] for k in NAV]+list(BIG.values())+list(ENABLE.values())+[NUMS['n51'],NUMS['n52'],SLIDERS['h1'],PM['bPlus_1'],PM['bMinus_1'],T2,SYNC]
    visible+= [ (x,y,w,h) for (x,y,w,h,_) in LABELS.values()]
    for r in visible: crop(N,r)
    if running:
        crop(P,BIG['bt3']); crop(P,ENABLE['bt300']); crop(P,SYNC)
    d=ImageDraw.Draw(im)
    def ctext(r,t,sz,fill):
        x,y,w,h=r[:4]; d.text((x+w/2,y+h/2),t,font=F(sz),fill=fill,anchor='mm')
    arrows={'bt2':'M7 7a7 7 0 1 1-1.8 7 M7 2.5V7h4.5','bt3':'M17 7a7 7 0 1 0 1.8 7 M17 2.5V7h-4.5','bt0':'M9 14 4 9l5-5 M4 9h10a6 6 0 0 1 0 12h-3','bt1':'M6 6l12 12M18 6 6 18'}
    body=''
    for k,(x,y,w,h) in BIG.items():
        col='#fff3e0' if k in STOP else INK
        body+=f'<g transform="translate({x+w/2-24},{y+h/2-24}) scale(2)" fill="none" stroke="{col}" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"><path d="{arrows[k]}"/></g>'
    png=cairosvg.svg2png(bytestring=(f'<svg xmlns="http://www.w3.org/2000/svg" width="800" height="480">{body}</svg>').encode())
    im=Image.alpha_composite(im, Image.open(io.BytesIO(png)).convert('RGBA')); d=ImageDraw.Draw(im)
    for k,r in ENABLE.items(): ctext(r,'Enabled' if (running and k=='bt300') else 'Disabled',17,(255,248,232))
    ctext(T2,'100%',20,(20,12,4)); ctext(NUMS['n51'],'15000',20,(20,12,4)); ctext(NUMS['n52'],'20000',20,(20,12,4))
    for k in ('bPlus_1','bMinus_1'): ctext(PM[k],'+' if 'Plus' in k else '-',26,(42,26,6))
    x,y,w,h=SLIDERS['h1']; ty=int(y+h-TH.height-(h-TH.height)*0.51); im.alpha_composite(TH,(x,ty)); d=ImageDraw.Draw(im)
    d.text((x+w/2,266+12),'51%',font=F(18),fill=(20,12,4),anchor='mm')
    for k,(x,y,w,h) in RADIOS.items():
        cx,cy=x+w/2,y+h/2; d.ellipse((cx-15,cy-15,cx+15,cy+15),outline=(30,30,30),width=3)
        if k=='r0': d.ellipse((cx-8,cy-8,cx+8,cy+8),fill=(30,30,30))
    return im.convert('RGB')
a=frame(False); b=frame(True)
c=Image.new('RGB',(800,980),(40,40,40)); c.paste(a,(0,0)); c.paste(b,(0,500)); c.save('out/preview_one.png')
