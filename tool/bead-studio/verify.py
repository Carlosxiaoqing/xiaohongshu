"""Exercise the actual ZIP offline using Playwright. No account or upload."""
import os, pathlib, tempfile, zipfile
from playwright.sync_api import sync_playwright

root = pathlib.Path(__file__).resolve().parent
def run(browser, url, w, h):
    p = browser.new_page(viewport={"width":w, "height":h}, has_touch=True, is_mobile=True)
    p.set_default_timeout(3500)
    errors = []
    p.on("pageerror", lambda exc: errors.append(str(exc)))
    p.on("request", lambda req: errors.append(req.url) if not req.url.startswith('file:') else None)
    p.context.set_offline(True)
    p.goto(url)
    def text(sel): return p.locator(sel).inner_text()
    def tap(sel): p.locator(sel).tap()
    def click(sel): p.locator(sel).evaluate("el=>el.click()")
    def layout():
        assert p.evaluate("document.documentElement.scrollWidth <= innerWidth"), (w, h)
    def beads():
        return p.locator('#beads button').evaluate_all('els=>els.map(b=>b.getAttribute("aria-label").split("，")[1])')
    def snapshot(kind):
        if os.getenv("PREVIEW"):
            p.screenshot(path=os.path.join(os.environ["PREVIEW"],str(w)+"-"+kind+".png"),full_page=True)
    layout(); initial = beads()
    assert len(initial)==24 and initial[0]=='樱桃'
    assert text('#estimate') == '估算内周 16.7 cm'
    assert p.locator('#fallback').is_hidden() and p.locator('#undo').is_disabled()
    snapshot("studio")
    tap('#prev'); assert '第 24 颗' in text('#position')
    tap('#next'); assert '第 1 颗' in text('#position')
    tap('#beads button:nth-child(5)'); assert '第 5 颗' in text('#position')
    tap('#palette button:nth-child(1)'); assert '第 6 颗' in text('#position') and beads()[4]=='奶杏'
    tap('#undo'); assert beads()==initial
    tap('#themes button:nth-child(2)'); assert beads()[0]=='海蓝'
    tap('#shuffle'); assert sorted(beads())==sorted(['云白 晴蓝 青柠 海蓝 浅湾'.split()['奶杏 蜜桃 薄荷 樱桃 琥珀'.split().index(v)] for v in initial])
    tap('#undo'); tap('#undo'); assert beads()==initial
    tap('#size'); layout(); snapshot('sizing')
    tap('#plus'); tap('#cancel'); assert beads()==initial and '15 cm' in text('#size')
    tap('#size')
    for _ in range(16): click('#plus')
    assert p.locator('#plus').is_disabled()
    tap('#diameters button:nth-child(1)'); tap('#ease button:nth-child(3)'); tap('#apply')
    assert len(beads())==43 and beads()[:24]==initial
    layout(); tap('#recipe'); layout(); snapshot('recipe')
    seq = p.locator('#sequence b').all_text_contents()
    assert len(seq)==43 and sum(int(s.split()[0]) for s in p.locator('#inventory span').all_text_contents())==43
    assert ['奶杏 蜜桃 薄荷 樱桃 琥珀'.split()[int(v)-1] for v in seq]==beads()
    tap('#edit'); tap('#size')
    for _ in range(21): click('#minus')
    assert p.locator('#minus').is_disabled()
    tap('#diameters button:nth-child(3)'); tap('#ease button:nth-child(1)'); tap('#apply')
    assert len(beads())==16 and beads()==initial[:16]
    layout(); tap('#undo'); assert len(beads())==43
    tap('#undo'); assert beads()==initial
    if w==390:
        p.evaluate("""() => {
            const c = sel => document.querySelector(sel).click();
            c('#size');
            for(let i=0;i<6;i++) c('#minus');
            for(let w=12;w<=22;w+=0.5){
              for(let d=1;d<=3;d++){
                c('#diameters button:nth-child('+d+')');
                for(let e=1;e<=3;e++){
                  c('#ease button:nth-child('+e+')');
                  let expect = Math.ceil((w+e/2) * 10/(4+2*d) + Math.PI);
                  if(!document.getElementById('fitCount').textContent.includes('备 '+expect+' 颗')) throw Error(w+'/'+d+'/'+e);
                }
              }
              c('#plus');
            }
            c('#cancel');
            for (let i=0;i<24;i++) c('#palette button');
            c('#shuffle');
        }""")
        assert set(beads())=={'奶杏'}
        tap('#recipe'); assert p.locator('#inventory .lineItem').count()==1
    assert not errors, errors
    p.close()
    print('PASS',w,h)
if __name__ == '__main__':
    if not __debug__: raise RuntimeError("Run without -O")
    with tempfile.TemporaryDirectory() as tmp, sync_playwright() as pw:
        with zipfile.ZipFile(root / 'bead-studio-minitool.zip') as z:
            assert z.namelist()==['index.html','style.css','app.js']
            for k in z.namelist():
                assert z.read(k)==(root/'src'/k).read_bytes()
            z.extractall(tmp)
        url = (pathlib.Path(tmp)/'index.html').as_uri()
        b = pw.chromium.launch(headless=True, executable_path=os.getenv("CHROME_BIN"))
        ns = b.new_page(java_script_enabled=False)
        ns.goto(url); assert ns.locator('#fallback').is_visible() and ns.locator('#studio').is_hidden()
        ns.close()
        print('PASS JS-disabled fallback. Chromium',b.version)
        for wh in [(390,844),(320,568),(360,600),(430,932),(768,1024),(844,390)]:
            run(b,url,*wh)
        b.close()

