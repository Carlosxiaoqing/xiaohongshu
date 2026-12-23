"""Make two deterministic archives. The outer one is never the RED Skill upload."""
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED, ZIP_STORED
import argparse
import hashlib

ROOT = Path(__file__).resolve().parent
SLUG = 'laundry-load-check'
INNER = SLUG + '.zip'
OUTER = SLUG + '-listing.zip'
PAYLOAD = ('SKILL.md','scripts/check.py','references/schema.md','examples/demo.json','examples/expected.json')
LISTING_URL = 'https://github.com/Carlosxiaoqing/xiaohongshu/blob/main/skill/laundry-load-check/'


def archive(dest, entries):
    with ZipFile(ROOT/dest, 'w') as z:
        for name, data, method in entries:
            info = ZipInfo(name,(2026, 1, 1, 0, 0, 0))
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            z.writestr(info, data, compress_type=method)
    data = (ROOT/dest).read_bytes()
    print(dest, len(data), hashlib.sha256(data).hexdigest())


def checked(path):
    p = ROOT/path
    if not p.is_file() or p.is_symlink():
        raise ValueError('Expected a regular file: ' + path)
    raw = p.read_bytes()
    if not raw or len(raw) > 10*1024**2:
        raise ValueError('Empty or oversized: ' + path)
    return raw


def make_skill():
    data = [(name,checked(name),ZIP_DEFLATED) for name in PAYLOAD]
    if sum(len(x[1]) for x in data)>30*1024**2:
        raise ValueError('Bundle expansion exceeds 30 MiB')
    archive(INNER,data)


def make_listing():
    md = checked('listing/PUBLISH.md').replace(b'(../README.md)',
                                               ('('+LISTING_URL+'README.md)').encode())
    archive(OUTER, [(INNER,checked(INNER),ZIP_STORED),('PUBLISH.md',md,ZIP_DEFLATED),
                    ('icon.png',checked('listing/icon.png'),ZIP_STORED),
                    ('cover.jpg',checked('listing/cover.jpg'),ZIP_STORED)])


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--include-listing',action='store_true')
    args = parser.parse_args()
    make_skill()
    if args.include_listing:
        make_listing()
