"""Original fabric stacks, no logos or third-party laundry care symbols."""
from pathlib import Path
from PIL import Image, ImageFont, ImageDraw
import os

ROOT=Path(__file__).resolve().parent/'listing'
SANS=os.environ.get('CJK_SANS','/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc')
SERIF=os.environ.get('CJK_SERIF','/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc')
FACE=int(os.environ.get('CJK_FONT_INDEX','2'))
BG='#f7eee2'
INK='#263d45'


def label(draw, xy, text, size, title=False, color=INK):
    font=ImageFont.truetype(SERIF if title else SANS, size, index=FACE)
    draw.text(xy,text,font=font,fill=color)


def fold(draw,x,y,w,h,edge,body):
    draw.rounded_rectangle((x+6,y+8,x+w+6,y+h+8),radius=int(h*.19),fill='#d4c4b4')
    draw.rounded_rectangle((x,y,x+w,y+h),radius=int(h*.19),fill=body,outline=edge,width=max(2,w//95))
    draw.line((x+w*.09,y+h*.69,x+w*.91,y+h*.69),fill=edge,width=max(2,w//105))
    draw.line((x+w*.14,y+h*.83,x+w*.83,y+h*.83),fill=edge,width=max(2,w//145))


def draw_icon():
    im=Image.new('RGB',(512,512),BG)
    d=ImageDraw.Draw(im)
    d.ellipse((55,47,457,449),fill='#eedcca')
    fold(d,112,178,287,102,'#244550','#79a1a6')
    fold(d,99,270,307,86,'#8c4d46','#ca887e')
    fold(d,135,112,242,73,'#a3764f','#f2cea4')
    im.save(ROOT/'icon.png',optimize=True)


def draw_cover():
    im=Image.new('RGB',(900,1200),BG)
    d=ImageDraw.Draw(im)
    d.line((60,68,840,68),fill='#ae8a6c',width=2)
    label(d,(63,85),'洗衣分篮笔记',31,color='#5d473a')
    label(d,(59,164),'这几件能同洗吗',89,True)
    label(d,(64,293),'先看洗标，再分篮。',38,color='#63462f')
    d.rounded_rectangle((65,415,835,938),radius=34,fill='#efdecf')
    fold(d,141,615,410,126,'#244550','#79a1a6')
    fold(d,125,730,440,105,'#8c4d46','#ca887e')
    fold(d,167,522,351,108,'#a3764f','#f2cea4')
    fold(d,584,733,190,107,'#665344','#e5b99b')
    d.line((63,1006,837,1006),fill='#ae8a6c',width=2)
    label(d,(64,1034),'同洗候选  /  单独考虑  /  待确认',32)
    label(d,(66,1107),'不用拍衣服，抄下洗标就行。',27,color='#664c3b')
    im.save(ROOT/'cover.jpg',quality=91,optimize=True)


if __name__=='__main__':
    draw_icon()
    draw_cover()
