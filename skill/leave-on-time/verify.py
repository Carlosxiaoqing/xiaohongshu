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
OUT = BASE / 'leave-on-time.zip'
FILES = ['SKILL.md', 'scripts/plan.py']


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


def test(tmp, sample):
    checks = 0

    def run(record, valid=True):
        nonlocal checks
        raw = record if isinstance(record,bytes) else json.dumps(record).encode()
        p = subprocess.run([sys.executable,'-I','scripts/plan.py'], input=raw,
                           cwd=tmp, capture_output=True, timeout=5)
        result = json.loads(p.stdout)
        assert p.returncode == (0 if valid else 2) and not p.stderr, (result,p.stderr)
        assert ('error' in result) != valid
        checks += 1
        return result.get('plans')

    a,b = run(sample)
    assert a['status']=='可能挤占缓冲' and a['shortfall_minutes']==5 and a['worst_slack_minutes']==5
    assert a['leave_by']=='2027-05-02 06:45' and a['scenario_leave']=='2027-05-02 06:50'
    assert a['arrival']==['2027-05-02 07:30', '2027-05-02 07:50']
    assert b['prep_by']=='2027-05-02 06:45' and b['leave_by']=='2027-05-02 07:00'
    assert b['arrival']==['2027-05-02 07:25','2027-05-02 07:45'] and b['status']=='能保留缓冲'

    def data(**kw):
        return {**sample,**kw}

    def route(**kw):
        return {**sample['routes'][1],**kw}

    for minute, status in [(0,'能保留缓冲'),(5,'可能挤占缓冲'),(10,'可能挤占缓冲'),
                           (11,'存在迟到风险'),(30,'存在迟到风险'),(31,'即便最快也会迟到')]:
        row = run(data(routes=[route(earliest='2027-05-02 07:%02d'%minute)]))[0]
        assert row['status']==status and row['shortfall_minutes']==minute
        assert row['worst_slack_minutes']==10-minute

    for day, prev in [('2027-01-01','2026-12-31'),('2028-03-01','2028-02-29'),('2027-03-01','2027-02-28')]:
        row = run(data(deadline=day+' 00:10', routes=[route(min=30,max=30)]))[0]
        assert row['prep_by']==prev+' 23:15' and row['leave_by']==prev+' 23:30'
        assert row['arrival']==[day+' 00:00']*2
    assert run(data(prep=0, buffer=0, routes=[route(min=0,max=0)]))[0]['prep_by']==sample['deadline']
    assert len(run(data(routes=[route(name=str(i)) for i in range(10)])))==10

    for bad in [b'not JSON', b'{"a":2,"a":3}', b'\xff', b'x'*32769,
                {}, None, [], data(ticket='unused'), data(routes=[]),data(prep=None),
                data(buffer=-1), data(prep=1.5), data(buffer=True),data(buffer=10081),
                data(deadline='2027-02-29 00:01'), data(deadline='2027-05-02 24:00'),
                data(deadline='2027-05-02 7:55'), data(deadline='0001-01-01 00:00'),
                data(routes=[route(),route(name=' 打车 ')]),
                data(routes=[route(name=str(i)) for i in range(11)])]:
        run(bad,False)
    for bad in [None,{}, route(min=46),route(min=True),route(name=' '),route(name='x'*31),
                route(extra='unknown'),route(earliest='06:50'),route(earliest=None)]:
        run(data(routes=[bad]),False)
    print('PASS:',checks,'CLI cases; SHA256:',hashlib.sha256(OUT.read_bytes()).hexdigest())


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Use Python without -O')
    example = build()
    with tempfile.TemporaryDirectory() as tmp, zipfile.ZipFile(OUT) as bundle:
        bundle.extractall(tmp)
        test(tmp,example)

