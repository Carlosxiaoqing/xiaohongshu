"""Render original calendar artwork and package the unchanged code ZIP with listing materials."""
from calendar import Calendar
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED, ZIP_STORED
from PIL import Image, ImageFont, ImageDraw
import os

ROOT=Path(__file__).resolve().parent
ART=ROOT/'listing'
SLUG='month-grid-fit'
SANS=os.environ.get('CJK_SANS','/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc')
SERIF=os.environ.get('CJK_SERIF','/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc')
NUMBER=int(os.environ.get('CJK_FONT_INDEX','2'))
BG='#eeecf4'
DEEP='#333b6a'

def text(draw,x,y,value,size,color=DEEP,serif=False,anchor=None):
    face=ImageFont.truetype(SERIF if serif else SANS,size,index=NUMBER)
    draw.text((x,y),value,font=face,fill=color,anchor=anchor)

def binding(draw,plan,scale):
    x,y,w,h=plan
    r=int(scale*14)
    draw.rounded_rectangle((x+int(8*scale),y+int(12*scale),x+w+int(8*scale),y+h+int(12*scale)),r,fill='#c2c0d4')
    draw.rounded_rectangle((x,y,x+w,y+h),r,fill='#fffbef',outline='#999dbb',width=max(2,int(scale*2)))
    for idx in (1,3,5,7):
        px=x+int(w*idx/8)
        draw.rounded_rectangle((px-int(scale*4),y-int(scale*10),px+int(scale*4),y+int(scale*16)),int(scale*3),fill='#535c8e')

def icon():
    im=Image.new('RGB',(512,512),BG);d=ImageDraw.Draw(im)
    binding(d,(83,100,344,305),2.1)
    d.rounded_rectangle((113,156,393,213),8,fill='#dce2f3')
    for row in range(3):
        for col in range(7):
            x=117+40*col;y=231+45*row
            d.rounded_rectangle((x,y,x+32,y+35),5,fill='#b95f50' if row==2 and col==0 else '#d5d9ee',outline='#a2a7cb')
    im.save(ART/'icon.png',optimize=True)

def cover():
    im=Image.new('RGB',(900,1200),BG);d=ImageDraw.Draw(im)
    d.line((62,58,838,58),fill='#777bab',width=2)
    text(d,65,74,'纸上日常 · 手账排格',30)
    text(d,59,149,'手账月历怎么画',88,serif=True)
    text(d,65,268,'先看几行够，再写第一格。',35,color='#4b5075')
    binding(d,(91,378,710,655),2)
    text(d,132,416,'2026 年 11 月 · 周一起',31,serif=True)
    for col,abbr in enumerate('一二三四五六日'):
        px=127+91*col
        text(d,px+40,522,abbr,24,anchor='mm')
    rows=Calendar(0).monthdayscalendar(2026,11)
    for ridx,row in enumerate(rows):
        for col,day in enumerate(row):
            x=127+91*col
            y=555+67*ridx
            fill='#edeef6' if day else '#f7f0e3'
            if ridx>=5 and day:fill='#efd4cd'
            d.rounded_rectangle((x,y,x+78,y+56),7,fill=fill,outline='#d2c5b6' if not day else '#abadc7',width=1)
            if day:text(d,x+39,y+29,str(day),24,color='#923a33' if ridx>=5 else DEEP,anchor='mm')
    d.line((61,1102,839,1102),fill='#989bb6',width=2)
    text(d,65,1123,'周一起 6 行 · 周日起 5 行',28)
    im.save(ART/'cover.jpg',quality=90,optimize=True)

def make():
    icon();cover()
    inner=SLUG+'-minitool.zip'
    public='https://github.com/Carlosxiaoqing/xiaohongshu/blob/main/tool/month-grid-fit/README.md'
    with ZipFile(ROOT/(SLUG+'-listing.zip'),'w') as z:
        for name,path,method in [(inner,ROOT/inner,ZIP_STORED),
                                 ('PUBLISH.md',ART/'PUBLISH.md',ZIP_DEFLATED),
                                 ('icon.png',ART/'icon.png',ZIP_STORED),
                                 ('cover.jpg',ART/'cover.jpg',ZIP_STORED)]:
            verb=path.read_bytes()
            if name=='PUBLISH.md':
                verb=verb.replace(b'(../README.md)',('('+public+')').encode())
            info=ZipInfo(name,(2026,1,1,0,0,0))
            info.create_system=3
            info.external_attr=0o100644<<16
            z.writestr(info,verb,compress_type=method)

if __name__=='__main__':
    make()
