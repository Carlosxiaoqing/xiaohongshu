"""Render original publishing art and wrap the exact upload ZIP. Pillow only for asset generation."""
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED, ZIP_STORED
from PIL import Image, ImageDraw, ImageFont
import os

ROOT=Path(__file__).resolve().parent
ART=ROOT/'listing'
SLUG='frame-mat-fit'
SERIF=os.environ.get('CJK_SERIF','/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc')
SANS=os.environ.get('CJK_SANS','/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc')
INDEX=int(os.environ.get('CJK_FONT_INDEX','2'))

def landscape(width,height):
    im=Image.new('RGB',(width,height),'#bfc9aa')
    d=ImageDraw.Draw(im)
    s=lambda x,y: (round(width*x),round(height*y))
    d.ellipse([s(.59,.14),s(.83,.40)],fill='#f9dab0')
    d.polygon([s(0,.70),s(.19,.46),s(.42,.60),s(.61,.39),s(.83,.51),s(1,.46),s(1,1),s(0,1)],fill='#7c956e')
    d.polygon([s(0,.79),s(.23,.62),s(.47,.78),s(.77,.59),s(1,.63),s(1,1),s(0,1)],fill='#526e58')
    d.polygon([s(0,.84),s(.23,.80),s(.46,.86),s(.68,.76),s(1,.75),s(1,1),s(0,1)],fill='#2f523e')
    for x,y in [(.15,.88),(.72,.85),(.84,.94)]:
        d.line([s(x,y),s(x+.04,y-.02),s(x+.09,y-.025)],fill='#a6b590',width=max(1,width//115))
    return im

def frame(im, box, inner):
    d=ImageDraw.Draw(im)
    a,b,c,e=box
    expand=round((c-a)*.023)
    d.rectangle((a-expand,b-expand,c+expand,e+expand),fill='#674d37')
    d.rectangle(box,fill='#faeccb',outline='#a68a57',width=max(2,expand//4))
    x,y,r,z=inner
    im.paste(landscape(r-x,z-y),(x,y))
    d.rectangle(inner,outline='#4d553a',width=max(2,expand//3))

def typ(draw,text,x,y,s,style='serif',fill='#283423'):
    font=ImageFont.truetype(SERIF if style=='serif' else SANS,s,index=INDEX)
    draw.text((x,y),text,font=font,fill=fill,stroke_width=0)

def asset_zip():
    icon=Image.new('RGB',(512,512),'#e7ecd9')
    frame(icon,(104,65,408,447),(159,116,354,388))
    icon.save(ART/'icon.png',optimize=True)
    cover=Image.new('RGB',(900,1200),'#e8ebdc')
    d=ImageDraw.Draw(cover)
    for y in (53,300,1140): d.line((60,y,840,y),fill='#919979',width=2)
    typ(d,'手作量尺',66,65,32,'sans','#43503e')
    typ(d,'相框卡纸怎么算',58,129,86)
    typ(d,'知道宽和高，就能算开窗和四边。',64,238,31,'sans','#485745')
    frame(cover,(171,365,729,1065),(271,456,629,956))
    d.line((171,333,729,333),fill='#485745',width=3)
    d.line((171,324,171,342),fill='#485745',width=3)
    d.line((729,324,729,342),fill='#485745',width=3)
    typ(d,'示意 · 不是等比例裁剪模板',67,1150,25,'sans','#485745')
    cover.save(ART/'cover.jpg',quality=90,optimize=True)
    with ZipFile(ROOT/(SLUG+'-listing.zip'),'w') as z:
        for name,p,method in [(SLUG+'-minitool.zip',ROOT/(SLUG+'-minitool.zip'),ZIP_STORED),
                             ('PUBLISH.md',ART/'PUBLISH.md',ZIP_DEFLATED),
                             ('icon.png',ART/'icon.png',ZIP_STORED),
                             ('cover.jpg',ART/'cover.jpg',ZIP_STORED)]:
            b=p.read_bytes()
            if name=='PUBLISH.md':
                b=b.replace(b'(../README.md)',b'(https://github.com/Carlosxiaoqing/xiaohongshu/blob/main/tool/frame-mat-fit/README.md)')
            info=ZipInfo(name,(2026,1,1,0,0,0))
            info.create_system=3
            info.external_attr=0o100644<<16
            z.writestr(info,b,compress_type=method)

if __name__=='__main__':
    asset_zip()
