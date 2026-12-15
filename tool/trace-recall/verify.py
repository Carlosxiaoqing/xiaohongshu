"""Offline ZIP test against the runtime files, Chromium + Playwright."""
import os, pathlib, tempfile, zipfile
from playwright.sync_api import sync_playwright

root = pathlib.Path(__file__).resolve().parent
def run(browser, url, w, h):
    p = browser.new_page(viewport={"width":w, "height":h}, has_touch=True, is_mobile=True)
    p.set_default_timeout(5000)
    errors = []
    p.on("pageerror", lambda exc: errors.append(str(exc)))
    p.on("request", lambda req: errors.append(req.url) if not req.url.startswith('file:') else None)
    p.context.set_offline(True)
    p.goto(url)
    def text(sel): return p.locator(sel).inner_text()
    def tap(sel): p.locator(sel).tap()
    def layout():
        assert p.evaluate("document.documentElement.scrollWidth <= innerWidth"), (w, h)
        assert p.evaluate("[...document.querySelectorAll('button')].every(b=>!b.offsetWidth || b.offsetHeight>=40 && b.scrollWidth<=b.clientWidth + 1)")
    def snap(name):
        if os.getenv("PREVIEW"):
            p.screenshot(path=os.path.join(os.environ["PREVIEW"],str(w)+"-"+name+".png"),full_page=True)
    layout(); snap("blank")
    assert text('#model')=='山' and text('#stats')=='0 笔'
    assert p.locator('#undo').is_disabled() and p.locator('#next').is_disabled()
    def ink(selector='#pad'):
        return p.locator(selector).evaluate("el=>el.getContext('2d').getImageData(0,0,840,840).data.some((v,i)=>i%4===3&&v>0)")
    def draw():
        p.locator('#pad').scroll_into_view_if_needed()
        r=p.locator('#pad').bounding_box()
        def line(points):
            for i,(u,v) in enumerate(points):
                p.mouse.move(r["x"]+u*r["width"],r["y"]+v*r["height"],steps=3)
                if not i:p.mouse.down()
            p.mouse.up()
        line([(.5,.21),(.5,.78)])
        line([(.225,.405),(.225,.78),(.784,.78)])
        line([(.784,.405),(.784,.825)])
    assert not ink()
    draw();assert text('#stats')=='3 笔' and ink()
    snap("trace")
    tap('#undo');assert text('#stats')=='2 笔'
    tap('#clear');assert not ink() and text('#stats')=='0 笔'
    draw()
    tap('#next');assert text('#reference')=='山' and not ink()
    draw()
    tap('#next')
    assert not text('#reference') and not text('#model') and p.locator('#choose').is_hidden()
    draw()
    tap('#next')
    assert p.locator('#gallery canvas').count()==3
    for i in range(2,5):assert ink('#gallery .sample:nth-child(%s) canvas'%i)
    layout();snap('gallery')
    tap('#another');assert text('#model')=='水' and not ink()
    tap('#pad');assert text('#stats')=='1 笔' and ink()
    tap('#pool button:nth-child(1)');assert text('#model')=='山' and text('#stats')=='3 笔'
    tap('#step button:nth-child(2)'); tap('#clear');assert not ink()
    tap('#step button:nth-child(1)'); assert ink() and text('#next')=='继续临写'
    tap('#next'); assert text('#reference')=='山' and text('#stats')=='0 笔'
    tap('#pool button:nth-child(2)');assert text('#stats')=='1 笔'
    if w==390:
        for i,ch in enumerate('山水风月花云松春日木',1):
            tap('#pool button:nth-child(%s)'%i)
            assert text('#model')==ch
        for _ in range(66):tap('#pad')
        assert text('#stats')=='已满 64 笔'
        tap('#undo');assert text('#stats')=='63 笔'
    p.reload();assert text('#stats')=='0 笔' and not ink()
    layout()
    assert not errors, errors
    p.close()
    print("PASS",w,h,"stroke layering, undo, clear, three stages, review, switch, refresh")

if __name__ == '__main__':
    if not __debug__: raise RuntimeError("Run without -O")
    with tempfile.TemporaryDirectory() as tmp, sync_playwright() as pw:
        with zipfile.ZipFile(root/'trace-recall-minitool.zip') as z:
            assert z.namelist()==['index.html','style.css','app.js']
            for k in z.namelist(): assert z.read(k)==(root/'src'/k).read_bytes()
            z.extractall(tmp)
        url = (pathlib.Path(tmp)/'index.html').as_uri()
        b=pw.chromium.launch(headless=True, executable_path=os.getenv("CHROME_BIN"))
        ns=b.new_page(java_script_enabled=False)
        ns.goto(url);assert ns.locator('noscript').is_visible() and ns.locator('#editor').is_hidden()
        ns.close()
        print('PASS JS disabled. Chromium',b.version)
        for wh in [(390,844),(320,568),(360,600),(430,932),(768,1024),(844,390)]:
            run(b,url,*wh)
        old=b.new_page(viewport={'width':390,'height':840},has_touch=True)
        old.add_init_script("window.PointerEvent=undefined")
        old.context.set_offline(True)
        old.goto(url); old.locator('#pad').tap()
        assert old.locator('#stats').inner_text()=='1 笔'
        old.locator('#pad').click()
        assert old.locator('#stats').inner_text()=='2 笔'
        print("PASS touch and mouse fallback")
        b.close()
