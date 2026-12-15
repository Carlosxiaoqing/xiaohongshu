"""Build, then run examples and edge cases from the exact ZIP. Python >=3.9."""
import hashlib
import json
import pathlib
import re
import subprocess
import sys
import tempfile
import zipfile

BASE = pathlib.Path(__file__).resolve().parent
OUT = BASE / 'trip-split.zip'
FILES = ['SKILL.md', 'scripts/split.py']


def build():
    source = {}
    for f in FILES:
        path = BASE / f
        assert not path.is_symlink() and path.resolve().parent in (BASE, BASE / 'scripts')
        b = path.read_bytes()
        assert 0 < len(b) <= 10 * 1024**2
        source[f] = b
    assert sum(map(len, source.values())) <= 30 * 1024**2
    md = source['SKILL.md'].decode('utf-8')
    header = re.match(r'---\nname: ([a-z0-9-]{1,64})\ndescription: ([^\n]{1,1024})\n---\n',md)
    assert header and header[1] == BASE.name and len(md.splitlines()) < 500
    with zipfile.ZipFile(OUT, 'w') as z:
        for f in FILES:
            info = zipfile.ZipInfo(f, (2026,1,1,0,0,0))
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            z.writestr(info,source[f],compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
    with zipfile.ZipFile(OUT) as z:
        assert z.namelist() == FILES and z.testzip() is None
        assert all(z.read(f) == source[f] for f in FILES)
    return json.loads(md.split('```json\n',1)[1].split('\n```',1)[0])


def test(tmp,sample):
    from decimal import Decimal
    from random import Random
    from runpy import run_path

    checks = 0
    def run(record,valid=True):
        nonlocal checks
        raw = record if isinstance(record,bytes) else json.dumps(record).encode()
        p = subprocess.run([sys.executable,'-I','scripts/split.py'], input=raw,
                           cwd=tmp, capture_output=True, timeout=5)
        result = json.loads(p.stdout)
        assert p.returncode == (0 if valid else 2) and not p.stderr, (result,p.stderr)
        assert ('error' in result) != valid
        checks+=1
        return result

    ex, repay = sample['expenses'][0], sample['repaid'][0]
    r=run(sample)
    assert r['total']=='360.00' and not r['review']
    assert r['draft']==[{'from':'B','to':'A','amount':'70.00'},{'from':'C','to':'A','amount':'100.00'}]
    assert r['people']['C']['net']=='-100.00'
    def case(**kw): return dict(sample, **kw)
    def expense(**kw): return case(expenses=[dict(ex, **kw)],repaid=[])
    r=run(expense(amount='0.01'))
    assert r['expenses'][0]['shares']=={'A':'0.01','B':'0.00','C':'0.00'} and not r['draft']
    r=run(case(expenses=[dict(ex,id=str(i),amount='10',split=(['C','A','B'] if i%2 else ['A','B','C'])) for i in range(3)],repaid=[]))
    assert [e['extra_fen'] for e in r['expenses']]==[['A'],['B'],['C']] and len(r['review'])==2
    assert all(v['share']=='10.00' for v in r['people'].values())
    r=run(expense(amount='99.99',split=['C','B']))
    assert r['draft']==[{'from':'B','to':'A','amount':'50.00'},{'from':'C','to':'A','amount':'49.99'}]
    assert run(expense(amount='999999.99'))['total']=='999999.99'
    assert run(case(repaid=[dict(repay,amount='200')]))['review']
    assert run(case(repaid=[repay,dict(repay,id='r2')]))['review']
    assert not run(case(repaid=[dict(repay,amount='130'),dict(repay,id='r2',amount='70',**{"from":"B"})]))['draft']
    for bad in [None,[],{},b"[]",b"\xff",b'{"a":1,"a":2}',b"a"*262145,
                case(people=['A']),case(people=['A','A']),case(people=['A','B','CC']),
                case(people=['A','B','C',None]),case(currency="USD"),case(notes='x'),
                case(expenses=[]),case(expenses=[ex]*201),case(repaid=[repay]*201),
                case(repaid=[repay,repay]),case(repaid=[dict(repay,to='C')]),case(repaid=[dict(repay,to='X')]),
                case(repaid=[dict(repay,id='hotel')]),expense(id=''),expense(id='a'*33),
                expense(paid_by='F'),expense(split=[]),expense(split=['B','B']),
                expense(split=['C','Z']),expense(split=['A',[]]),expense(split='AB')]:
        run(bad,False)
    for s in [True,0,1.5,[],{},None,'0','0.00','-1','+1','1.234','.99','1e3','NaN','1000000.00',' 3','09','9.','０.１２']:
        run(expense(amount=s),False)
    print('PASS:',checks,'CLI cases; SHA256:',hashlib.sha256(OUT.read_bytes()).hexdigest())

    rng=Random(20261216)
    solve=run_path(str(pathlib.Path(tmp)/"scripts/split.py"))['solve']
    def fen(v): return int(Decimal(v)*100)
    for _ in range(600):
        persons=list('ABCDEFGHIJKLMNOPQRSTUVWXYZ')[:rng.randint(2,26)]
        xs=[]; rs=[]
        for i in range(rng.randint(1,25)):
            xs.append(dict(id=str(i),paid_by=rng.choice(persons),amount=str(Decimal(rng.randint(1,100000))/100),
                           split=rng.sample(persons,rng.randint(1,len(persons)))))
        for i in range(rng.randint(0,6)):
            a,b=rng.sample(persons,2)
            rs.append({'id':'r'+str(i),'from':a,'to':b,'amount':str(rng.randint(1,300))})
        record=case(people=persons,expenses=xs,repaid=rs)
        r=solve(record)
        assert solve(record)==r
        assert fen(r['total']) == sum(fen(x['amount']) for x in xs)
        assert len(xs)==len(r['expenses']) and len(r['draft'])<len(persons)
        ledger={p:0 for p in persons}
        for x,o in zip(xs,r['expenses']):
            ledger[x['paid_by']]+=fen(x['amount'])
            shares={p:fen(v) for p,v in o['shares'].items()}
            assert set(x['split'])==set(shares)
            assert sum(shares.values())==fen(x['amount'])
            assert max(shares.values())-min(shares.values())<=1
            for p,v in shares.items():ledger[p]-=v
        for tr in rs:
            ledger[tr['from']]+=fen(tr['amount']);ledger[tr['to']]-=fen(tr['amount'])
        assert ledger=={p:fen(v['net']) for p,v in r['people'].items()}
        for tr in r['draft']:
            assert fen(tr['amount'])>0
            ledger[tr['from']]+=fen(tr['amount']);ledger[tr['to']]-=fen(tr['amount'])
        assert set(ledger.values())=={0}
    print("PASS: 600 seeded ledgers, cent conservation and full settlement")

if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Use Python without -O')
    example = build()
    with tempfile.TemporaryDirectory() as tmp, zipfile.ZipFile(OUT) as bundle:
        bundle.extractall(tmp)
        test(tmp,example)
