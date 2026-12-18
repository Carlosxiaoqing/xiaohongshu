"""Meter/yard arithmetic for confirmed yarn lengths. No shopping or file access."""
from decimal import Decimal, ROUND_CEILING, localcontext
import json
import re
import sys

MAX_INPUT = 24 * 1024
UNITS = {'m':Decimal('1'), 'yd':Decimal('0.9144')}
MATCHES = ('confirmed','unknown','different')
SOURCES = ('pattern_length','measured_estimate')
GAUGE_FIELDS = ('unit','target_stitches','target_rows','actual_stitches','actual_rows')


def require(ok, msg):
    if not ok:
        raise ValueError(msg)


def fields(record, required):
    require(isinstance(record, dict) and set(record)==set(required), "不可缺少字段或携带额外字段")


def unique(pairs):
    out = {}
    for k,v in pairs:
        require(k not in out, "JSON 字段重复")
        out[k]=v
    return out


def val(s, maxnum, zero=False):
    require(isinstance(s, str) and re.fullmatch(r"(0|[1-9][0-9]{0,5})(\.[0-9]{1,2})?", s),
            "数值须是十进制字符串，最多两位小数")
    d=Decimal(s)
    require(d>=0 if zero else d>0,"数值超出下限")
    require(d<=maxnum,"数值超出上限")
    return d


def length(r, with_match=False):
    fields(r, ('value','unit','match') if with_match else ('value','unit'))
    require(isinstance(r['unit'],str) and r['unit'] in UNITS, "长度单位只允许 m（米）或 yd（码），不把重量当长度")
    return val(r['value'],500000,with_match)*UNITS[r['unit']]


def display(d):
    s=format(d,'f')
    return s.rstrip('0').rstrip('.') if '.' in s else s


def process(record):
    fields(record, ('basis','swatch','colors'))
    basis,swatch,colors=record['basis'],record['swatch'],record['colors']
    require(basis in SOURCES, "请选择图解明确用线长度或用户给的实测估算")
    require(isinstance(colors,list) and 1<=len(colors)<=8, "颜色数须为 1–8 组")
    issues=[]
    if swatch is None:
        swatch_status='unmeasured'
        issues.append("没有同针法、同口径的小样，团数仅为条件换算")
    else:
        fields(swatch, GAUGE_FIELDS)
        require(swatch['unit']=='per10cm', "小样和图解的针数、行数须统一成每 10 cm")
        ts,tr,as_,ar=[val(swatch[k],200) for k in GAUGE_FIELDS[1:]]
        differences=[]
        if ts!=as_:differences.append('针数')
        if tr!=ar:differences.append('行数')
        swatch_status='differs' if differences else 'counts_match'
        if differences:
            issues.append("小样"+'、'.join(differences)+"与目标不同；先复核密度和用量，勿当成采购清单")
    if basis=='measured_estimate':
        issues.append("输入为实测估算，不是图解明确耗用；请复核样片和边缘工序")

    result=[]
    names=set()
    with localcontext() as ctx:
        # all length/percentage arithmetic has <= 10 decimal places at
        # validated bounds; division only decides a ceiling with 40 digits.
        ctx.prec=40
        for row in colors:
            fields(row, ('id','need','ball','extra_pct','stash'))
            code,stock=row['id'],row['stash']
            require(isinstance(code,str) and re.fullmatch(r"[a-z][a-z0-9_-]{0,15}",code)
                    and code not in names, "颜色用唯一短英文代号")
            names.add(code)
            require(isinstance(stock,list) and len(stock)<=12,"每个颜色最多 12 条余线记录")
            need,ball=length(row['need']),length(row['ball'])
            extra=val(row['extra_pct'],100,True)
            need_plus=need*(Decimal(1)+extra/100)
            usable=excluded=Decimal(0)
            for item in stock:
                x=length(item,True)
                require(item['match'] in MATCHES, "余线须标为已确认、未知或不匹配")
                if item['match']=='confirmed': usable+=x
                else: excluded+=x
            if excluded>0:
                issues.append(code+"：未确认的同款、同色或同批余线不抵扣")
            credit=min(usable,need_plus)
            missing=need_plus-credit
            balls=int((missing/ball).to_integral_value(rounding=ROUND_CEILING))
            bought=ball*balls
            require(bought>=missing and (balls==0 or ball*(balls-1)<missing),
                    "内部进位校验失败")
            result.append({
                "id":code, "need_m":display(need), "plan_m":display(need_plus),
                "ball_m":display(ball), "usable_stash_m":display(usable), "excluded_stash_m":display(excluded),
                "credited_m":display(credit), "remaining_to_source_m":display(missing),
                "whole_balls_arithmetic":balls, "roundup_surplus_m":display(bought-missing)
            })
    return {'status':'arithmetic_only','basis':basis,'swatch_status':swatch_status,
            'notes':issues,'colors':result}


def main():
    try:
        raw=sys.stdin.buffer.read(MAX_INPUT+1)
        require(len(raw)<=MAX_INPUT,"输入超过 24 KiB")
        out=process(json.loads(raw.decode('utf-8'),object_pairs_hook=unique))
    except (UnicodeError,json.JSONDecodeError,RecursionError):
        out={'status':'error','reason':'请检查 UTF-8 JSON 格式或嵌套'}
    except ValueError as e:
        out={'status':'error','reason':str(e)[:150]}
    print(json.dumps(out,ensure_ascii=True))
    return 2 if out['status']=='error' else 0


if __name__=='__main__':
    sys.exit(main())
