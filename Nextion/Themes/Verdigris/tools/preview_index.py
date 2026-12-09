import sys, io
sys.argv=['x','out']
from gen_index import *
import cairosvg
from PIL import Image, ImageDraw, ImageFont
N=Image.open('out/index_normal.png').convert('RGBA'); P=Image.open('out/index_pressed.png').convert('RGBA'); B=Image.open('out/index_base.png').convert('RGBA')
TH=Image.open('out/slider_thumb.png').convert('RGBA'); PE=Image.open('out/prog_empty.png').convert('RGBA'); PF=Image.open('out/prog_full.png').convert('RGBA')
F=lambda sz: ImageFont.truetype(__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'..','fonts','DejaVuSans-Bold.ttf'), sz)
def frame(file_mode, running):
    im=B.copy()
    def crop(src,r):
        x,y,w,h=r[:4]; im.paste(src.crop((x,y,x+w,y+h)),(x,y))
    vis=list(NAV.values())+list(BIG.values())+[ENABLE['bt10'],SYNC,T2,NUMS['n51'],NUMS['n52'],SLIDERS['h1'],PM['bPlus_1'],PM['bMinus_1'],HIDE_LBL['t17'],HIDE_LBL['t18']]
    if file_mode: vis+=[HIDE_LBL['t9'],FILENAME]
    for r in vis: crop(N,r)
    if running: crop(P,BIG['bt0']); crop(P,ENABLE['bt10'])
    x,y,w,h=PROG; im.paste(PE,(x,y)); fw=int(w*0.4); im.paste(PF.crop((0,0,fw,h)),(x,y))
    d=ImageDraw.Draw(im)
    def ctext(r,t,sz,fill,font=None):
        x,y,w,h=r[:4]; d.text((x+w/2,y+h/2),t,font=font or F(sz),fill=fill,anchor='mm')
    arrows={'bt2':'M7 7a7 7 0 1 1-1.8 7 M7 2.5V7h4.5','bt3':'M17 7a7 7 0 1 0 1.8 7 M17 2.5V7h-4.5','bt0':'M9 6l6 6-6 6','bt1':'M6 6l12 12M18 6 6 18'}
    body=''
    for k,(x,y,w,h) in BIG.items():
        col='#fff3e0' if k in STOP else INK
        body+=f'<g transform="translate({x+w/2-24},{y+h/2-24}) scale(2)" fill="none" stroke="{col}" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"><path d="{arrows[k]}"/></g>'
    png=cairosvg.svg2png(bytestring=(f'<svg xmlns="http://www.w3.org/2000/svg" width="800" height="480">{body}</svg>').encode())
    im=Image.alpha_composite(im, Image.open(io.BytesIO(png)).convert('RGBA')); d=ImageDraw.Draw(im)
    ctext(ENABLE['bt10'],'Enabled' if running else 'Disabled',17,(255,248,232))
    ctext(T2,'100%',20,(20,12,4)); ctext(NUMS['n51'],'15000',20,(20,12,4)); ctext(NUMS['n52'],'20000',20,(20,12,4))
    for k in ('bPlus_1','bMinus_1'): ctext(PM[k],'+' if 'Plus' in k else '-',26,(42,26,6))
    ctext(T3,'Divisions',17,(243,215,138))
    ctext(READ['n1'],'3',22,(20,12,4)); ctext(READ['t7'],'24',22,(130,130,130) if file_mode else (20,12,4)); ctext(READ['n0'],'4',22,(20,12,4))
    if file_mode: ctext(FILENAME,'ROSE24.TXT',18,(20,12,4))
    x,y,w,h=SLIDERS['h1']; ty=int(y+h-TH.height-(h-TH.height)*0.4); im.alpha_composite(TH,(x,ty)); d=ImageDraw.Draw(im)
    d.text((x+w/2,298+12),'40%',font=F(18),fill=(20,12,4),anchor='mm')
    sel={'r0','r11','r20','r32' if file_mode else 'r31'}
    for k,(x,y,w,h) in RADIOS.items():
        cx,cy=x+w/2,y+h/2; rr=15 if w==50 else 13; d.ellipse((cx-rr,cy-rr,cx+rr,cy+rr),outline=(30,30,30),width=3)
        if k in sel: d.ellipse((cx-rr+7,cy-rr+7,cx+rr-7,cy+rr-7),fill=(30,30,30))
    return im.convert('RGB')
a=frame(False,False); b=frame(True,True)
c=Image.new('RGB',(800,980),(40,40,40)); c.paste(a,(0,0)); c.paste(b,(0,500)); c.save('out/preview_index.png')
