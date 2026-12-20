"""Build and test the exact RED Skill ZIP. Use only synthetic data."""
from copy import deepcopy
from decimal import Decimal, localcontext, ROUND_HALF_UP
from fractions import Fraction
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
from random import Random
import re
import runpy
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

HERE=Path(__file__).resolve().parent
OUT=HERE/'photo-print-preflight.zip'
FILES=('SKILL.md','scripts/compare.py')


def build():
    source={}
    for name in FILES:
        p=HERE/name
        assert not p.is_symlink() and p.parent.resolve() in {HERE,HERE/'scripts'}
        source[name]=p.read_bytes()
        assert 0<len(source[name])<=10*1024**2
    assert sum(map(len,source.values()))<=30*1024**2
    md=source['SKILL.md'].decode()
    assert re.match(r'---\nname: photo-print-preflight\ndescription: [^\n]{1,1024}\n---\n',md)
    with ZipFile(OUT,'w') as z:
        for name,b in source.items():
            i=ZipInfo(name,(2026,12,20,0,0,0));i.create_system=3;i.external_attr=0o100644<<16
            z.writestr(i,b,compress_type=ZIP_DEFLATED,compresslevel=9)
    with ZipFile(OUT) as z:
        assert z.namelist()==list(FILES) and not z.testzip()
        assert all(z.read(n)==source[n] for n in FILES)
    return json.loads(md.split('```json\n',1)[1].split('\n```',1)[0])


def run_checks(temp,sample):
    n=0
    def run(obj,good=True):
        nonlocal n
        raw=obj if isinstance(obj,bytes) else json.dumps(obj).encode()
        r=subprocess.run([sys.executable,'-I','-B','scripts/compare.py'],
            input=raw,cwd=temp,timeout=5,capture_output=True)
        out=json.loads(r.stdout.decode())
        assert not r.stderr and r.returncode==(0 if good else 2), (r.stderr,out)
        assert out['status']==('geometry_only' if good else 'error'),out
        n+=1
        return out

    valid=run(sample); row=valid['papers'][0]
    assert row['fill']['crop_xywh']==[0,198,3600,2400] and row['fill']['ppi']=='600.00'
    assert row['fill']['protect']=='kept' and row['fill']['edge_guard_px']==48
    assert row['contain']['ppi']=='675.00' and row['contain']['each_left_right_mm']=='8.47'
    assert row['contain']['each_top_bottom_mm']=='0.00'
    assert row['fill']['removed_percent']=='11.11'
    def change_paper(**x):return dict(deepcopy(sample),paper=[dict(sample['paper'][0],**x)])

    r=run(dict(sample,protect=None))['papers'][0]
    assert r['fill']['crop_xywh']==[0,150,3600,2400] and r['contain']['protect']=='unknown'
    r=run(dict(change_paper(edge_mm='0'),protect=[0,0,3600,2700]))['papers'][0]
    assert r['fill']['protect']=='edge_conflict' and r['fill']['crop_xywh'] is None
    assert r['contain']['protect']=='kept'
    r=run(dict(sample,protect=[0,0,3600,2700]))['papers'][0]
    assert r['fill']['protect']=='edge_conflict' and r['contain']['protect']=='edge_conflict'
    r=run(change_paper(min_ppi='600'))['papers'][0]
    assert r['fill']['threshold']=='meets'
    r=run(change_paper(min_ppi='600.1'))['papers'][0]
    assert r['fill']['threshold']=='below' and r['contain']['threshold']=='meets'
    assert run(change_paper(min_ppi=None))['papers'][0]['contain']['threshold']=='not_requested'
    r=run(dict(change_paper(height_mm='103.7'),pixels={'w':1200,'h':800},protect=None))['papers'][0]
    assert r['fill']['status']=='exact_integer_ratio_unavailable' and 'ppi' in r['contain']
    r=run(dict(change_paper(width_mm='20',height_mm='20',edge_mm='0'),pixels={'w':1,'h':1},protect=[0,0,1,1]))['papers'][0]
    assert r['fill']['crop_xywh']==[0,0,1,1] and r['fill']['ppi']=='1.27'
    r=run(dict(change_paper(width_mm='2000',height_mm='2000',edge_mm='0'),pixels={'w':50000,'h':50000},protect=None))['papers'][0]
    assert r['fill']['crop_xywh']==[0,0,50000,50000] and r['fill']['ppi']=='635.00'
    assert len(run(dict(sample,paper=[dict(sample['paper'][0],id=f'p{i}') for i in range(8)]))['papers'])==8
    r=run(change_paper(width_mm='101.6',height_mm='152.4'))['papers'][0]
    assert r['fill']['crop_size_px']==[1800,2700] and r['fill']['crop_xywh'] is None
    assert r['contain']['each_top_bottom_mm']=='38.10'
    for q in [
        None,{},[],b'\xff',b'a'*24577,b'{"pixels":1,"pixels":0}',b'['*3000+b']'*3000,
        dict(sample,photo='../private.jpg'),dict(sample,account='SYNTHETIC_TEST_ONLY'),
        dict(sample,protect=[]),dict(sample,protect=[0,1,0,2]),dict(sample,protect=[0,0,3601,1]),
        dict(sample,protect=[-1,0,10,20]),dict(sample,protect=[0,0,1.2,3]),
        dict(sample,protect=[False,0,1,3]),dict(sample,protect='file:///tmp/photo'),
        dict(sample,pixels={'w':0,'h':10}),dict(sample,pixels={'w':50001,'h':10}),
        dict(sample,pixels={'w':True,'h':10}),dict(sample,pixels={'w':1500.5,'h':10}),
        dict(sample,pixels={'w':1500,'h':10,'rotation':90}),dict(sample,pixels={'h':10}),
        dict(sample,paper=[]),dict(sample,paper=[sample['paper'][0]]*9),
        dict(sample,paper=[sample['paper'][0]]*2),dict(sample,paper={}),
        change_paper(width_mm='19.9'),change_paper(height_mm='2000.1'),
        change_paper(edge_mm='50.1'),change_paper(edge_mm='50',height_mm='99.9'),
        change_paper(edge_mm='10',width_mm='20'),change_paper(edge_mm='-1'),
        change_paper(id='foo/bar'),change_paper(id='a'*17),
        change_paper(min_ppi='2400.1'),change_paper(min_ppi='0'),change_paper(min_ppi=False),
        change_paper(rotate=True)
    ]:
        run(q,False)
    for x in ('','1,000','100.05','0200','１００','1e3','inf','NaN',True,152.4,[],None):
        run(change_paper(width_mm=x),False)
    print('PASS',n,'final-ZIP CLI cases')

    analyze=runpy.run_path(str(temp/'scripts/compare.py'))['analyze']
    rnd=Random(20261220)
    for _ in range(640):
        W,H=rnd.randrange(1,20),rnd.randrange(1,20)
        pw,ph=rnd.choice((30,32,36,40,42,45,48,50,54,60)),rnd.choice((30,32,36,40,42,45,48,50,54,60))
        mg=rnd.choice((0,1,2,5))
        a,b=rnd.randrange(W),rnd.randrange(H)
        c,d=rnd.randrange(a+1,W+1),rnd.randrange(b+1,H+1)
        case={'pixels':{'w':W,'h':H},'protect':[a,b,c,d],
              'paper':[{'id':'a','width_mm':str(pw),'height_mm':str(ph),'edge_mm':str(mg),'min_ppi':'7'}]}
        check=analyze(case)['papers'][0]
        fits=[(i,j) for i,j in product(range(1,W+1),range(1,H+1)) if i*ph==j*pw]
        if not fits:
            assert check['fill']['status']=='exact_integer_ratio_unavailable'
        else:
            cw,ch=max(fits,key=lambda x:x[0]*x[1])
            act=check['fill']
            assert act['crop_size_px']==[cw,ch]
            x0,y0=(W-cw)//2,(H-ch)//2
            positions=[(x,y) for x,y in product(range(W-cw+1),range(H-ch+1))
               if (Fraction(a-x,cw)*pw>=mg and Fraction(x+cw-c,cw)*pw>=mg
                   and Fraction(b-y,ch)*ph>=mg and Fraction(y+ch-d,ch)*ph>=mg)]
            if not positions:
                assert act['crop_xywh'] is None and act['protect']=='edge_conflict'
            else:
                x,y=min(positions,key=lambda v:abs(v[0]-x0)+abs(v[1]-y0))
                assert act['crop_xywh']==[x,y,cw,ch] and act['protect']=='kept'
            assert (act['threshold']=='meets') == (Fraction(cw*254,10*pw)>=7)
        fit=check['contain']
        mm_per_px=Fraction(min(pw*H,ph*W),W*H)
        mx,my=(pw-W*mm_per_px)/2,(ph-H*mm_per_px)/2
        def dec(x):
            with localcontext() as ctx:
                ctx.prec=40
                return str((Decimal(x.numerator)/Decimal(x.denominator)).quantize(Decimal('0.01'),rounding=ROUND_HALF_UP))
        assert (fit['image_width_mm'],fit['image_height_mm'])==(dec(W*mm_per_px),dec(H*mm_per_px))
        assert (fit['each_left_right_mm'],fit['each_top_bottom_mm'])==(dec(mx),dec(my))
        assert (fit['protect']=='kept')==(min(mx+a*mm_per_px,mx+(W-c)*mm_per_px,
                                             my+b*mm_per_px,my+(H-d)*mm_per_px)>=mg)
    print('PASS 640 independent crop, protected rectangle, border and resolution checks')

    harness=r'''
import pathlib, os, sys
source=pathlib.Path('scripts/compare.py').read_text()
root=os.path.realpath(sys.base_prefix)
def guard(event,args):
    if event.startswith(('socket.','subprocess.','os.exec','os.fork','os.system',
                         'os.putenv','os.remove','os.mkdir','os.rename')):
        raise RuntimeError(event)
    if event=='open':
        name,mode,flags=args
        if isinstance(name,(str,bytes,os.PathLike)):
            path=os.path.realpath(name)
            if flags & (os.O_WRONLY|os.O_RDWR|os.O_CREAT|os.O_TRUNC|os.O_APPEND) or os.path.commonpath((root,path)) != root:
                raise RuntimeError('unexpected filesystem access')
sys.addaudithook(guard)
exec(compile(source,'compare.py','exec'),{'__name__':'__main__'})
'''
    p=subprocess.run([sys.executable,'-I','-B','-c',harness],input=json.dumps(sample).encode(),
                     cwd=temp,capture_output=True,timeout=6)
    assert p.returncode==0 and not p.stderr and json.loads(p.stdout)==valid,p.stderr
    assert sorted(str(x.relative_to(temp)) for x in temp.rglob('*'))==['SKILL.md','scripts','scripts/compare.py']
    print('PASS isolated runtime with no network, subprocess, non-runtime IO')


if __name__=='__main__':
    if not __debug__:raise RuntimeError('run without -O')
    sample=build()
    with TemporaryDirectory() as t,ZipFile(OUT) as z:
        z.extractall(t)
        run_checks(Path(t),sample)
    print('ZIP',OUT.stat().st_size,sha256(OUT.read_bytes()).hexdigest())
