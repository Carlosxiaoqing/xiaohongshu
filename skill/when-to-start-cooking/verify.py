"""Rebuild, extract and verify the exact RED Skill ZIP using Python >=3.9."""
from copy import deepcopy
from datetime import datetime, timedelta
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

HERE = Path(__file__).resolve().parent
OUT = HERE/'when-to-start-cooking.zip'


def build():
    files=('SKILL.md','scripts/schedule.py')
    src={}
    for f in files:
        p=HERE/f
        assert not p.is_symlink() and p.parent.resolve() in {HERE,HERE/'scripts'}
        src[f]=p.read_bytes()
        assert 0<len(src[f])<=10*1024**2
    assert sum(map(len,src.values()))<=30*1024**2
    md=src['SKILL.md'].decode()
    assert re.match(r"---\nname: when-to-start-cooking\ndescription: [^\n]{1,1024}\n---\n",md)
    with ZipFile(OUT,'w') as z:
        for f in files:
            i=ZipInfo(f,(2026,12,16,0,0,0))
            i.create_system=3
            i.external_attr=0o100644<<16
            z.writestr(i,src[f],compress_type=ZIP_DEFLATED,compresslevel=9)
    with ZipFile(OUT) as z:
        assert z.namelist()==list(files) and not z.testzip()
        assert all(z.read(f)==src[f] for f in files)
    return json.loads(md.split('```json\n',1)[1].split('\n```',1)[0])


def qa(temp,sample):
    count=0
    def run(x,status='scheduled'):
        nonlocal count
        b=x if isinstance(x,bytes) else json.dumps(x).encode()
        sub=subprocess.run([sys.executable,'-I','-B','scripts/schedule.py'],
            input=b,capture_output=True,cwd=temp,timeout=8)
        assert not sub.stderr,sub.stderr
        result=json.loads(sub.stdout)
        assert sub.returncode==(2 if status=='error' else 0),result
        assert result['status']==status,result
        count+=1
        return result

    def patched(**updates):
        return dict(deepcopy(sample),**updates)
    r=run(sample)
    assert [(s['id'],s['start'][11:],s['end'][11:]) for s in r['slots']]==[
        ('prep','18:20','18:30'),('roast','18:30','18:55'),('sauce','18:40','18:45'),
        ('stir','18:45','18:55'),('plate','18:55','19:00')],r
    s=patched();s['tasks'][1]['uses'].append('cook')
    assert run(s,'impossible')['reason']=='resource_total'
    for key,val in [('earliest','2027-02-06 18:59'),('latest','2027-02-06 18:19')]:
        s=patched();s['tasks'][0][key]=val
        assert run(s,'impossible')['reason']=='window_or_chain'
    s=patched()
    s.update(tasks=[{'id':i,'min':10,'uses':['stove'],'after':[],
                    'earliest':'2027-02-06 18:30','latest':'2027-02-06 18:40'} for i in ('a','b')])
    assert run(s,'impossible')['reason']=='resource_windows_conflict'
    s['tasks'][1]['uses']=['oven'];assert len(run(s)['slots'])==2

    s=patched(start='2028-02-29 23:20',serve='2028-03-01 00:05')
    del s['tasks'][3]['earliest']
    assert run(s)['slots'][-1]['end']=='2028-03-01 00:05'
    s=patched(start='2026-12-31 23:20',serve='2027-01-01 00:05')
    del s['tasks'][3]['earliest']
    assert run(s)['slots'][0]['start'].startswith('2026-12-31')
    s=patched(start='2027-02-06 13:00',tasks=[{'id':f't{i}','uses':['cook'],'min':40,
             'after':[] if i==0 else [f't{i-1}']} for i in range(9)])
    assert run(s)['slots'][0]['start']=='2027-02-06 13:00'
    one=dict(id='tiny',min=1,uses=['cook'],after=[])
    s=patched(start='2027-02-06 18:59',tasks=[one])
    assert run(s)['slots'][0]['minutes']==1
    for bad in [
        {}, None, [], b'\xff', b'a'*49153, b'{"start":0,"start":1}', b'['*5000+b']'*5000,
        patched(start='2027-02-29 18:00'),patched(start='2027-02-06T18:15+0800'),
        patched(start='2027-02-06 19:00'),patched(start='2027-02-06 12:59'),
        patched(start='1899-12-31 18:15'),patched(start='2027-02-06 18:60'),
        patched(resources=['cook','cook']),patched(resources=['stove','oven']),
        patched(resources=[]),patched(resources=['x'*25]),patched(resources=[1]),
        patched(tasks=[]),patched(tasks=[one]*10),patched(tasks=[one,one]),
        patched(tasks=[{'id':'x','min':9,'uses':['cook']}]),
        patched(tasks=[dict(one,after=['missing'])]),patched(tasks=[dict(one,after=['tiny'])]),
        patched(tasks=[dict(one,id='a',after=['b']),dict(one,id='b',after=['a'])]),
        patched(tasks=[dict(one,earliest='2027-02-06 17:00')]),
        patched(tasks=[dict(one,latest='2027-02-06 19:01')]),
        patched(tasks=[dict(one,earliest='2027-02-06 18:30',latest='2027-02-06 18:29')]),
        patched(tasks=[dict(one,uses=[])]),patched(tasks=[dict(one,uses=['cook','cook'])]),
        patched(tasks=[dict(one,uses=['cook',None])]),
        patched(tasks=[dict(one,after=[{}])]),patched(tasks=[dict(one,notes='file:///tmp/sensitive')]),
        dict(sample,token="FAKE_CANARY_NOT_USED")
    ]:
        run(bad,'error')
    for v in [True,'15',15.5,0,-5,361,[],None]:
        run(patched(tasks=[dict(one,min=v)]),'error')
    print(f'PASS {count} actual final-ZIP CLI runs')

    solve=runpy.run_path(str(temp/'scripts/schedule.py'))['solve']
    assert solve(sample,limit=1)['status']=='undecided'
    rng=Random(4158)
    start=datetime(2027,2,6,19,0)
    at=lambda m:(start+timedelta(minutes=m)).strftime('%Y-%m-%d %H:%M')
    nfeasible=0
    for i in range(640):
        h=rng.randint(2,9)
        plan={'start':at(0),'serve':at(h),'resources':['cook','oven','stove'],'tasks':[]}
        starts=[]
        for j in range(rng.randint(1,5)):
            k=rng.randint(1,5)
            lo=rng.randrange(h)
            hi=rng.randint(lo+1,h)
            resources=rng.sample(plan['resources'],rng.randint(1,3))
            after=[f't{x}' for x in range(j) if rng.random()<0.15]
            plan['tasks'].append({'id':f't{j}','min':k,'uses':resources,'after':after,
                                  'earliest':at(lo),'latest':at(hi)})
            starts.append(range(lo,hi-k+1))
        steps=plan['tasks']
        def valid(values):
            ends=[e+t['min'] for e,t in zip(values,steps)]
            for j,t in enumerate(steps):
                if values[j] not in starts[j]:
                    return False
                if any(ends[int(q[1:])]>values[j] for q in t['after']):
                    return False
                for k in range(j):
                    if set(t['uses'])&set(steps[k]['uses']) and values[k]<ends[j] and values[j]<ends[k]:
                        return False
            return True
        actual=solve(plan)
        expected=any(valid(v) for v in product(*starts))
        nfeasible+=expected
        assert actual['status']==('scheduled' if expected else 'impossible'), (plan,actual)
        if expected:
            times={t['id']:int((datetime.strptime(t['start'],'%Y-%m-%d %H:%M')-start).total_seconds()/60)
                    for t in actual['slots']}
            assert valid([times[t['id']] for t in steps])
    assert 0 < nfeasible < 640
    print('PASS 640 independently enumerated plans; feasible',nfeasible)

    # Put an audit hook around the final payload to disallow network, subprocess,
    # environment mutation, non-runtime file reads and all file writes.
    guard=r'''
import os, sys, pathlib
source=pathlib.Path('scripts/schedule.py').read_text()
root=os.path.realpath(sys.base_prefix)
def guard(event,args):
    if event.startswith(('socket.', 'subprocess.','os.exec','os.fork','os.system',
                         'os.putenv','os.remove','os.mkdir','os.rename')):
        raise RuntimeError(event)
    if event=='open':
        name,mode,flags=args
        if isinstance(name,(str,bytes,os.PathLike)):
            path=os.path.realpath(name)
            if flags & (os.O_WRONLY|os.O_RDWR|os.O_CREAT|os.O_TRUNC|os.O_APPEND) or not (
                    os.path.commonpath((root,path))==root or path=='/etc/localtime'):
                raise RuntimeError('unexpected file IO')
sys.addaudithook(guard)
exec(compile(source,'schedule.py','exec'),{'__name__':'__main__'})
'''
    p=subprocess.run([sys.executable,'-I','-B','-c',guard],cwd=temp,
                     input=json.dumps(sample).encode(),capture_output=True,timeout=5)
    assert p.returncode==0 and not p.stderr, p.stderr
    assert json.loads(p.stdout)==r
    assert list(sorted(str(x.relative_to(temp)) for x in temp.rglob('*')))==[
        'SKILL.md','scripts','scripts/schedule.py']
    print('PASS no network, subprocess, non-runtime file reads or writes during audited run')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('run without -O')
    sample=build()
    with TemporaryDirectory() as tmp, ZipFile(OUT) as z:
        z.extractall(tmp)
        qa(Path(tmp),sample)
    print('ZIP',OUT.stat().st_size,sha256(OUT.read_bytes()).hexdigest())
