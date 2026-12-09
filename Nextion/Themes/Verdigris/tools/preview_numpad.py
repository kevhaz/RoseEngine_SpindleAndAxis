from PIL import Image, ImageDraw, ImageFont
import sys; sys.argv=['x']
from gen_numpad import *
B=Image.open('out/numpad_base.png'); N=Image.open('out/numpad_normal.png'); P=Image.open('out/numpad_pressed.png')
def fr(hide, pressed=None, txt='12.5'):
    im=B.copy()
    for k,r in list(KEY_RECT.items())+[('bDel',DEL),('b10',CANCEL),('b11',OK)]:
        if k in hide: continue
        x,y,w,h=r; src=P if k==pressed else N; im.paste(src.crop((x,y,x+w,y+h)),(x,y))
    x,y,w,h=DISPLAY; im.paste(N.crop((x,y,x+w,y+h)),(x,y))
    d=ImageDraw.Draw(im); f=ImageFont.truetype(__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'..','fonts','Oswald-Medium.ttf'),48)
    d.text((x+w/2,y+h/2),txt,font=f,fill=(42,26,6),anchor='mm'); return im
a=fr(set()); b=fr({'b12','b13'},pressed='b5',txt='24')
c=Image.new('RGB',(800,980),(40,40,40)); c.paste(a,(0,0)); c.paste(b,(0,500)); c.save('out/preview_numpad.png')
