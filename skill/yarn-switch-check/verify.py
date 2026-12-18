"""Build the release ZIP and test only its extracted code. Python >= 3.9."""
from copy import deepcopy
from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path
import re
import runpy
from random import Random
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

HERE=Path(__file__).resolve().parent
OUT=HERE/'yarn-switch-check.zip'
FILES=('SKILL.md','scripts/estimate.py')


def build():
    data={}
    for name in FILES:
        p=HERE/name
        assert not p.is_symlink() and p.parent.resolve() in {HERE,HERE/'scripts'}
        data[name]=p.read_bytes()
        assert 0<len(data[name])<=10*1024**2
    assert sum(map(len,data.values()))<=30*1024**2
    text=data['SKILL.md'].decode()
    assert re.match(r'---\nname: yarn-switch-check\ndescription: [^\n]{1,1024}\n---\n',text)
    with ZipFile(OUT,'w') as z:
        for name,b in data.items():
            ti=ZipInfo(name,(2026,12,18,0,0,0))
            ti.create_system=3
            ti.external_attr=0o100644<<16
            z.writestr(ti,b,compress_type=ZIP_DEFLATED,compresslevel=9)
    with ZipFile(OUT) as z:
        assert z.namelist()==list(FILES) and not z.testzip()
        assert all(z.read(x)==data[x] for x in FILES)
    return json.loads(text.split('```json\n',1)[1].split('\n```',1)[0])


def verify(temp,sample):
    passed=0
    def cli(record,good=True):
        nonlocal passed
        b=record if isinstance(record,bytes) else json.dumps(record).encode()
        p=subprocess.run([sys.executable,'-I','-B','scripts/estimate.py'],
                         input=b,cwd=temp,capture_output=True,timeout=5)
        assert not p.stderr,p.stderr
        info=json.loads(p.stdout.decode())
        assert p.returncode==(0 if good else 2),info
        assert info['status']==('arithmetic_only' if good else 'error'),info
        passed+=1
        return info
    def replace_row(**kw):
        return dict(deepcopy(sample),colors=[dict(deepcopy(sample['colors'][0]),**kw)])

    r=cli(sample);first,second=r['colors']
    assert r['swatch_status']=='counts_match'
    assert first['ball_m']=='114.3' and first['plan_m']=='792'
    assert first['whole_balls_arithmetic']==6 and first['roundup_surplus_m']=='13.8'
    assert first['credited_m']=='120' and first['remaining_to_source_m']=='672'
    assert first['excluded_stash_m']=='80'
    assert second['whole_balls_arithmetic']==1 and second['roundup_surplus_m']=='5.5'
    assert cli(dict(sample,swatch=None))['swatch_status']=='unmeasured'
    for k in ('stitches','rows'):
        sw=dict(sample['swatch'])
        sw['actual_'+k]='22.5'
        assert cli(dict(sample,swatch=sw))['swatch_status']=='differs'
    assert any('实测估算' in t for t in cli(dict(sample,basis='measured_estimate'))['notes'])
    for need,want in [('100',1),('100.01',2),('99.99',1),('0.01',1),('500000',5000)]:
        job=replace_row(need={'value':need,'unit':'m'},ball={'value':'100','unit':'m'},
                        extra_pct='0',stash=[])
        assert cli(job)['colors'][0]['whole_balls_arithmetic']==want
    job=replace_row(need={'value':'5','unit':'yd'},ball={'value':'1','unit':'yd'},
                        extra_pct='0',stash=[])
    assert cli(job)['colors'][0]['whole_balls_arithmetic']==5
    job=replace_row(need={'value':'91.44','unit':'m'},ball={'value':'100','unit':'yd'},
                        extra_pct='0',stash=[])
    assert cli(job)['colors'][0]['whole_balls_arithmetic']==1
    for kind,want in [('confirmed',0),('unknown',7),('different',7)]:
        dr=[{'value':'2000','unit':'m','match':kind}]
        nr=cli(replace_row(stash=dr))['colors'][0]
        assert nr['whole_balls_arithmetic']==want
        if want==0:assert nr['credited_m']=='792' and nr['usable_stash_m']=='2000'
    assert len(cli(dict(sample,colors=[dict(sample['colors'][0],id='z'+str(i)) for i in range(8)]))['colors'])==8
    assert cli(replace_row(stash=[{'value':'1','unit':'yd','match':'confirmed'}]*12))['colors'][0]['credited_m']=='10.9728'

    for bad in [{},None,[],b'\xff',b'a'*24577,b'{"basis":1,"basis":0}',b'['*5000+b']'*5000,
      dict(sample,api_key='TEST-SYNTHETIC-CANARY'),dict(sample,basis='guess'),dict(sample,colors=[]),
      dict(sample,colors=[sample['colors'][0]]*9),dict(sample,colors=[sample['colors'][0]]*2),
      dict(sample,swatch={}),dict(sample,swatch=dict(sample['swatch'],unit='perinch')),
      dict(sample,swatch=dict(sample['swatch'],actual_rows='0')),
      dict(sample,swatch=dict(sample['swatch'],actual_rows='201')),
      replace_row(id='颜色甲'),replace_row(id='x'*17),replace_row(id='bad/../../tmp'),
      replace_row(ball={'value':'100','unit':'g'}),replace_row(ball={'value':'100','unit':[]}),
      replace_row(ball={'value':'0','unit':'m'}),replace_row(need={'value':'500001','unit':'m'}),
      replace_row(extra_pct='100.01'),replace_row(extra_pct=None),replace_row(extra_pct='-1'),
      replace_row(stash='100米'),
      replace_row(stash=[{'value':'1','unit':'yd','match':'maybe'}]),
      replace_row(stash=[{'value':'1','unit':'yd','match':'confirmed'}]*13),
      replace_row(stash=[{'value':'1','unit':'yd','match':'confirmed','photo':'file:///tmp/canary'}]),
      replace_row(need={'value':'100','unit':'m','notes':'extra'})]:
        cli(bad,False)
    for bad in (125,True,'1e3','1.001','NaN','+100',' 3','020','０.1','1,000','inf',''):
        cli(replace_row(ball={'value':bad,'unit':'m'}),False)
    print("PASS final-ZIP CLI cases:",passed)

    calc=runpy.run_path(str(temp/'scripts/estimate.py'))['process']
    rng=Random(1403)
    unit={'m':Fraction(1),'yd':Fraction(9144,10000)}
    def length(x):return Fraction(x['value'])*unit[x['unit']]
    def item(a,b):return {'value':f'{rng.randrange(a,b)/100:.2f}','unit':rng.choice(['m','yd'])}
    samples=0
    for k in range(720):
        rows=[]
        for i in range(rng.randint(1,8)):
            rows.append({'id':f'a{i}',
                         'need':item(1,50000001),'ball':item(1,50000001),
                         'extra_pct':f'{rng.randrange(0,10001)/100:.2f}',
                         'stash':[dict(item(0,50000001),
                                  match=rng.choice(['confirmed','unknown','different']))
                                  for j in range(rng.randint(0,12))]})
        out=calc(dict(sample,colors=rows))
        for row,answer in zip(rows,out['colors']):
            reserve=length(row['need'])*(1+Fraction(row['extra_pct'])/100)
            usable=sum((length(x) for x in row['stash'] if x['match']=='confirmed'),Fraction(0))
            uncredited=sum((length(x) for x in row['stash'] if x['match']!='confirmed'),Fraction(0))
            short=max(0,reserve-usable)
            n=answer['whole_balls_arithmetic']
            length_per=length(row['ball'])
            assert Fraction(answer['plan_m'])==reserve
            assert Fraction(answer['credited_m'])==min(usable,reserve)
            assert Fraction(answer['excluded_stash_m'])==uncredited
            assert Fraction(answer['remaining_to_source_m'])==short
            assert n*length_per>=short and (not n or (n-1)*length_per<short)
            assert n*length_per-short==Fraction(answer['roundup_surplus_m'])
            samples+=1
    print('PASS 720 synthetic projects against an independent exact Fraction oracle:',samples,'color lines')

    guard=r'''
import pathlib, os, sys
source=pathlib.Path('scripts/estimate.py').read_text()
root=os.path.realpath(sys.base_prefix)
def guard(event,args):
    if event.startswith(('socket.','subprocess.','os.exec','os.fork','os.system',
                         'os.putenv','os.remove','os.mkdir','os.rename')):
        raise RuntimeError(event)
    if event=='open':
        name,mode,flags=args
        if isinstance(name,(str,bytes,os.PathLike)):
            path=os.path.realpath(name)
            if flags & (os.O_WRONLY|os.O_RDWR|os.O_CREAT|os.O_TRUNC|os.O_APPEND) or os.path.commonpath((root,path))!=root:
                raise RuntimeError('unexpected file IO')
sys.addaudithook(guard)
exec(compile(source,'estimate.py','exec'),{'__name__':'__main__'})
'''
    p=subprocess.run([sys.executable,'-I','-B','-c',guard],cwd=temp,input=json.dumps(sample).encode(),
                     capture_output=True,timeout=5)
    assert p.returncode==0 and not p.stderr and json.loads(p.stdout)==r,p.stderr
    assert sorted(str(x.relative_to(temp)) for x in temp.rglob('*'))==['SKILL.md','scripts','scripts/estimate.py']
    print("PASS isolated main case with no network, subprocess, non-runtime file reads or writes")


if __name__=='__main__':
    if not __debug__:raise RuntimeError('Run without Python -O')
    sample=build()
    with TemporaryDirectory() as t, ZipFile(OUT) as z:
        z.extractall(t)
        verify(Path(t),sample)
    print('ZIP',OUT.stat().st_size,sha256(OUT.read_bytes()).hexdigest())
