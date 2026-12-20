"""Compare print crop and white-border options using exact rational arithmetic."""
from fractions import Fraction
from math import ceil, gcd
import json
import re
import sys

INPUT_LIMIT=24*1024


def req(pred,msg):
    if not pred:
        raise ValueError(msg)


def keys(obj,want):
    req(isinstance(obj,dict) and set(obj)==set(want.split()),"缺少字段或有未支持的额外字段")


def unique(pairs):
    d={}
    for k,v in pairs:
        req(k not in d,"JSON 字段重复")
        d[k]=v
    return d


def num(s,low,high):
    req(isinstance(s,str) and re.fullmatch(r"(0|[1-9][0-9]{0,3})(\.[0-9])?",s),
        "毫米和 PPI 需要十进制字符串，最多一位小数")
    f=Fraction(s)
    req(low<=f<=high,"十进制数超出字段范围")
    return f


def bounded_int(x,low,high):
    return type(x) is int and low<=x<=high


def nice(x):
    # Round for display only. No fit decision uses the formatted value.
    n=(x.numerator*200+x.denominator)//(2*x.denominator)
    return f"{n//100}.{n%100:02d}"


def resolution(scale,minimum):
    ppi=Fraction(127,5)/scale
    check='not_requested' if minimum is None else ('meets' if ppi>=minimum else 'below')
    return nice(ppi),check


def move_axis(image,crop,pmin,pmax,edge):
    lo=max(0,pmax-crop+edge)
    hi=min(image-crop,pmin-edge)
    if lo>hi:
        return None
    center=(image-crop)//2
    return max(lo,min(hi,center))


def analyze(data):
    keys(data,"pixels protect paper")
    dims,subject,options=data['pixels'],data['protect'],data['paper']
    keys(dims,"w h")
    W,H=dims['w'],dims['h']
    req(bounded_int(W,1,50000) and bounded_int(H,1,50000),
        "原图宽高须为 1–50000 的整数像素")
    if subject is not None:
        req(isinstance(subject,list) and len(subject)==4 and all(type(i) is int for i in subject),
            "保护区须为四个整数像素坐标或 null")
        a,b,c,d=subject
        req(0<=a<c<=W and 0<=b<d<=H,"保护区须作有效矩形，且在原图范围内")
    req(isinstance(options,list) and 1<=len(options)<=8,"纸型数须为 1–8")
    seen=set()
    out=[]
    for p in options:
        keys(p,"id width_mm height_mm edge_mm min_ppi")
        name=p['id']
        req(isinstance(name,str) and re.fullmatch(r"[a-z][a-z0-9_-]{0,15}",name)
            and name not in seen,"纸型 ID 用唯一短英文代号")
        seen.add(name)
        pw,ph,margin=(num(p[x],20 if x!='edge_mm' else 0,2000 if x!='edge_mm' else 50)
                      for x in ('width_mm','height_mm','edge_mm'))
        req(2*margin<min(pw,ph),"保护边界两倍须小于短边")
        minimum=num(p['min_ppi'],1,2400) if p['min_ppi'] is not None else None

        fit_scale=min(pw/W,ph/H)
        fw,fh=W*fit_scale,H*fit_scale
        lx,ty=(pw-fw)/2,(ph-fh)/2
        if subject is None:
            fit_guard='unknown'
        else:
            fit_guard='kept' if (lx+a*fit_scale>=margin and ty+b*fit_scale>=margin
                    and lx+c*fit_scale<=pw-margin and ty+d*fit_scale<=ph-margin) else 'edge_conflict'
        ppi,check=resolution(fit_scale,minimum)
        contain={'image_width_mm':nice(fw),'image_height_mm':nice(fh),
                 'each_left_right_mm':nice(lx),'each_top_bottom_mm':nice(ty),
                 'ppi':ppi,'threshold':check,'protect':fit_guard}

        toint_x,toint_y=int(pw*10),int(ph*10)
        common=gcd(toint_x,toint_y)
        rw,rh=toint_x//common,toint_y//common
        k=min(W//rw,H//rh)
        if k==0:
            fill={'status':'exact_integer_ratio_unavailable','required_ratio':[rw,rh]}
        else:
            cw,ch=k*rw,k*rh
            scale=pw/cw
            safe_px=ceil(margin/scale)
            x,y=(W-cw)//2,(H-ch)//2
            if subject is None:
                state='unknown'
            else:
                X,Y=move_axis(W,cw,a,c,safe_px), move_axis(H,ch,b,d,safe_px)
                if X is None or Y is None:
                    state='edge_conflict'
                    x=y=None
                else:
                    x,y=X,Y
                    state='kept'
            ppi,check=resolution(scale,minimum)
            fill={'status':'calculated','required_ratio':[rw,rh],
                  'crop_xywh':None if x is None else [x,y,cw,ch],
                  'crop_size_px':[cw,ch],
                  'removed_percent':nice(100*(1-Fraction(cw*ch,W*H))),
                  'edge_guard_px':safe_px,
                  'ppi':ppi,'threshold':check,'protect':state}
        out.append({'id':name,'fill':fill,'contain':contain})
    return {'status':'geometry_only','papers':out}


def main():
    try:
        raw=sys.stdin.buffer.read(INPUT_LIMIT+1)
        req(len(raw)<=INPUT_LIMIT,"输入长度超过 24 KiB")
        out=analyze(json.loads(raw.decode('utf-8'),object_pairs_hook=unique))
    except (UnicodeError,json.JSONDecodeError,RecursionError):
        out={'status':'error','reason':'请检查 UTF-8 JSON 或嵌套'}
    except ValueError as err:
        out={'status':'error','reason':str(err)[:150]}
    print(json.dumps(out,ensure_ascii=True))
    return 2 if out['status']=='error' else 0


if __name__=='__main__':
    sys.exit(main())
