"""Offline tests using only synthetic inputs and the exact released files from the inner ZIP."""
from decimal import Decimal as D
from pathlib import Path
from random import Random
from tempfile import TemporaryDirectory
from zipfile import ZipFile
import os, stat
from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
ZIP = HERE / 'frame-mat-fit-minitool.zip'
FILES = ['index.html','style.css','app.js']
FIELDS = ['bw','bh','aw','ah','lip','weight']
VIEWPORTS = [(320,568),(360,640),(390,844),(430,932),(768,1024),(844,390),(1280,800)]
GUARD = '''(() => {
  window.permissionCalls = [];
  function trap(k) {return function () { window.permissionCalls.push(k); throw Error(k); };}
  function protect(o, k, get) {
    try {Object.defineProperty(o, k, get ? {get:trap(k)} : {value:trap(k)});} catch (_) {}
  }
  ['xhs','localStorage','sessionStorage','indexedDB','caches'].forEach(k=>protect(window,k,true));
  ['fetch','XMLHttpRequest','WebSocket','Worker','SharedWorker','BroadcastChannel','open'].forEach(k=>protect(window,k,false));
  ['clipboard','geolocation','mediaDevices','credentials','permissions'].forEach(k=>protect(navigator,k,true));
  protect(navigator,'sendBeacon',false);
  protect(document,'cookie',true);
})()'''


def robust_equal(a, b):
    assert abs(float(a) - float(b)) < 0.0000001, (a,b)


def opening_from_text(text):
    return tuple(map(D,text.split(' × ')))


def oracle(raw):
    # Pad the whole sheet around the picture using exact decimal lengths; then move inside
    # the sheet by the lip on each side. Avoid sharing the integer-half-unit implementation.
    board_w, board_h, art_w, art_h, lip, bottom_extra = map(D,raw)
    if art_w > board_w or art_h > board_h or min(art_w,art_h) <= lip+lip or art_h+bottom_extra > board_h:
        return None
    right_pad = (board_w-art_w)/2
    lower_pad = (board_h+bottom_extra-art_h)/2
    art_left = board_w-art_w-right_pad
    art_top = board_h-art_h-lower_pad
    visible_left = art_left+lip
    visible_top = art_top+lip
    visible_right = board_w-right_pad-lip
    visible_bottom = board_h-lower_pad-lip
    return (visible_right-visible_left,visible_bottom-visible_top,visible_left,visible_top,
            board_w-visible_right,board_h-visible_bottom,art_left==0 or art_top==0)


def enter(page, fields, values):
    # Exercise the actual form and listeners, with a DOM submit event on the extracted public entry.
    return page.evaluate("""([fields, values]) => {
      fields.forEach((id,i)=>{ const el=document.getElementById(id);el.value=values[i];el.dispatchEvent(new Event('input',{bubbles:true}));});
      const form = document.getElementById('measure-form');
      form.dispatchEvent(new Event('submit',{bubbles:true,cancelable:true}));
      const result = document.getElementById('result');
      if (result.hidden) return null;
      const rect = id => ['x','y','width','height'].map(k=>Number(document.getElementById(id).getAttribute(k)));
      return [document.getElementById('opening').textContent, ['left','top','right','bottom'].map(k=>document.getElementById(k).textContent),
              !document.getElementById('fit-note').hidden, ['visual-board','visual-paper','visual-window'].map(rect)];
    }""",[fields, values])


def audit_zip(root):
    with ZipFile(ZIP) as z:
        assert ZIP.stat().st_size <= 10 * 1024**2
        assert z.namelist() == FILES and z.testzip() is None
        assert sum(i.file_size for i in z.infolist()) < 30 * 1024**2
        for i in z.infolist():
            assert stat.S_ISREG(i.external_attr >> 16)
            assert z.read(i)==(HERE/'src'/i.filename).read_bytes()
            (root/i.filename).write_bytes(z.read(i))


def confirm_geometry(raw, data):
    bw,bh,aw,ah,lip,extra=map(D,raw)
    b,p,w=data
    for left,top,width,height in (b,p,w):
        assert 0 <= left <= 240 and 0 <= top <= 260 and width > 0 and height > 0
        assert left+width <= 240 and top+height <= 260
    assert b[0] <= p[0] < w[0] and b[1] <= p[1] < w[1]
    assert w[0]+w[2] < p[0]+p[2] and w[1]+w[3] < p[1]+p[3]
    robust_equal(p[2]/b[2], aw/bw)
    robust_equal(p[3]/b[3], ah/bh)
    robust_equal((w[0]-p[0])/b[2],lip/bw)
    robust_equal((w[1]-p[1])/b[3],lip/bh)


def verify():
    with TemporaryDirectory(prefix='frame-mat-readback-') as directory, sync_playwright() as pw:
        root = Path(directory)
        audit_zip(root)
        url = (root/'index.html').as_uri()
        browser = pw.chromium.launch(headless=True,executable_path=os.getenv('CHROME_BIN'))
        errors, outside = [], []
        def page_at(size, js=True):
            context = browser.new_context(viewport={'width':size[0],'height':size[1]},offline=True,has_touch=True,java_script_enabled=js)
            if js: context.add_init_script(GUARD)
            page = context.new_page()
            page.on('pageerror',lambda e:errors.append(str(e)))
            page.on('request',lambda req: outside.append(req.url) if req.url not in [(root/name).as_uri() for name in FILES] else None)
            page.route('**/*',lambda route: route.continue_() if route.request.url in [(root/f).as_uri() for f in FILES] else route.abort())
            page.goto(url)
            return context,page

        for size in VIEWPORTS:
            context,p = page_at(size)
            p.locator('#calculate').wait_for()
            assert p.locator('#opening').inner_text()=='154 × 214'
            assert p.locator('#top').inner_text()=='39 mm' and p.locator('#bottom').inner_text()=='47 mm'
            p.locator('#weight').fill('０')
            assert p.locator('#result').is_hidden()
            if size[0] == 1280: p.locator('#weight').press('Enter')
            else: p.locator('#calculate').tap()
            assert p.locator('#bottom').inner_text()=='43 mm'
            assert p.locator('#top').inner_text()=='43 mm'
            p.locator('#aw').fill('240.1')
            p.locator('#calculate').click()
            assert p.locator('#result').is_hidden()
            assert '纸画比卡纸' in p.locator('#status').inner_text()
            assert p.locator('#aw').evaluate('e=>e===document.activeElement')
            p.locator('#example').tap()
            assert p.locator('#bottom').inner_text()=='47 mm'
            assert p.evaluate('document.documentElement.scrollWidth === innerWidth')
            assert p.locator('#calculate').bounding_box()['height'] >= 44
            assert p.evaluate('window.permissionCalls')==[]
            if size == (390,844) and os.getenv('PREVIEW'):
                p.screenshot(path=str(Path(os.environ['PREVIEW'])/'full.png'), full_page=True)
            context.close()

        ctx,p = page_at(VIEWPORTS[2],False)
        assert p.locator('h1').is_visible() and p.locator('#calculate').is_disabled()
        assert p.locator('noscript').is_visible() and '154 × 214' in p.locator('noscript').inner_text()
        ctx.close()

        ctx,p = page_at(VIEWPORTS[2])
        # Empty/space, negative, precision loss, exponent, mixed/ambiguous separators, bounds.
        rejected=['',' ','-1','3.01','1e2','NaN','Infinity','2,3','40mm','1/8','2000.1','0','--2','12 5','<svg>']
        for raw in rejected:
            p.locator('#bw').fill(raw)
            p.locator('#calculate').click()
            assert p.locator('#result').is_hidden() and p.locator('#bw').get_attribute('aria-invalid')=='true'
            assert '卡纸宽' in p.locator('#status').inner_text()
        p.locator('#example').click()
        p.locator('#lip').fill('０．１')
        p.locator('#calculate').click()
        assert p.locator('#opening').inner_text() == '159.8 × 219.8'

        rng=Random(20261222)
        edges=[['240','300','160','220','3','80'], ['240','300','160','220','3','80.1'],
               ['240','300','240','300','3','0'], ['240','300','240.1','220','3','0'],
               ['240','300','160','300.1','3','0'], ['200','180','20','30','10','0'],
               ['200','180','20.1','30','10','0'], ['24.1','30.1','16','22','3','8'],
               ['2000','2000','1999.9','1999.9','0.1','0.1'],
               ['0.4','2000','0.3','1990','0.1','5'],
               ['2000','0.4','1990','0.3','0.1','0'],
               ['0.3','0.3','0.1','0.1','0.1','0']]
        valid,invalid=0,0
        for seq in range(720):
            bw,bh,aw,ah,lip,extra = (rng.randrange(1,20001), rng.randrange(1,20001),
                                    rng.randrange(1,14001), rng.randrange(1,14001),
                                    rng.randrange(1,65), rng.randrange(0,3001))
            if seq % 3==0: bw,bh = aw+rng.randrange(0,400), ah+extra+rng.randrange(0,400)
            edges.append([str(D(x)/10) for x in [bw,bh,aw,ah,lip,extra]])
        for case in edges:
            ref=oracle(case)
            result=enter(p,FIELDS,case)
            if ref is None:
                assert result is None, (case,result)
                invalid+=1
            else:
                assert result is not None,case
                opening,pads,edge,geometry=result
                assert opening_from_text(opening)==ref[:2], (case,opening,ref)
                assert tuple(D(pad.split()[0]) for pad in pads)==ref[2:6], (case,pads,ref)
                assert edge==ref[6]
                confirm_geometry(case,geometry)
                valid+=1
        assert valid > 300 and invalid > 300
        assert p.evaluate('window.permissionCalls')==[]
        ctx.close()
        assert errors==[] and outside==[], (errors,outside)
        browser.close()
        print(f'PASS {len(VIEWPORTS)} viewports; {valid+invalid} exact cases ({valid} fits/{invalid} rejected); {len(rejected)} malformed inputs; no-JS fallback and no network/storage/permissions')

if __name__=='__main__':
    if not __debug__: raise RuntimeError('Run without -O')
    verify()
