#!/usr/bin/env python3
"""Build only the runtime files. Standard library only, deterministic ZIP."""
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
from html.parser import HTMLParser
import hashlib, re
BASE = Path(__file__).resolve().parent
OUT = BASE / 'cover-contrast-minitool.zip'
FILES = ('index.html', 'style.css', 'app.js')

class Entry(HTMLParser):
    def __init__(self):
        super().__init__()
        self.in_script = False
        self.viewport = False
        self.assets = []
    def handle_starttag(self, tag, attrs):
        d = dict(attrs)
        assert tag not in {'iframe','object','form','base','embed','a'}
        assert not any(a.startswith('on') for a in d)
        if tag == 'meta' and d.get('name') == 'viewport':
            self.viewport = 'width=device-width' in d['content']
        if tag == 'script':
            assert d.get('src') and not d.get('type')
            self.in_script = True
        for a in ['src','href']:
            if a in d:
                assert d[a].startswith('./') and d[a][2:] in FILES
                self.assets.append(d[a][2:])
    def handle_data(self, data):
        assert not self.in_script or not data.strip()
    def handle_endtag(self,tag):
        if tag == 'script':
            self.in_script = False

def build():
    if not __debug__:
        raise RuntimeError('Run without -O')
    contents = {}
    for f in FILES:
        p = BASE / 'src' / f
        assert not p.is_symlink() and p.is_file()
        b = p.read_bytes()
        assert not re.search(r'https?:|javascript:|WebSocket|XMLHttpRequest|fetch\(|eval\(|new Function|url\(|@import|\.clipboard|window\.open', b.decode('utf-8'), re.I)
        contents[f] = b
    e = Entry()
    e.feed(contents['index.html'].decode('utf-8'))
    assert e.viewport and sorted(e.assets) == sorted(FILES[1:])
    with ZipFile(OUT,'w') as z:
        for name, b in contents.items():
            info = ZipInfo(name, (2026,1,1,0,0,0))
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            z.writestr(info, b, compress_type=ZIP_DEFLATED, compresslevel=9)
    with ZipFile(OUT) as z:
        assert z.testzip() is None and z.namelist() == list(FILES)
        assert all(z.read(f) == contents[f] for f in FILES)
        total = sum(f.file_size for f in z.infolist())
        assert total <= 30 * 1024**2 and len(z.infolist()) <= 2000
    assert 0 < OUT.stat().st_size <= 10 * 1024**2
    print(OUT.name, OUT.stat().st_size, 'bytes;', len(FILES), 'files;', total, 'unpacked')
    print(hashlib.sha256(OUT.read_bytes()).hexdigest())
if __name__ == '__main__':
    build()

