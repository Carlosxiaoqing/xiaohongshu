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
    layout(); snap("home")
    assert text('#score')=='0 / 18 项' and text('#zoneTitle')=='床边'
    tap('#checks button:nth-child(1)'); tap('#next')
    assert text('#zoneTitle')=='书桌'
    tap('#extras button:nth-child(3)')
    assert text('#score')=='1 / 20 项'
    tap('#checks button:nth-child(4)');tap('#extras button:nth-child(3)')
    assert text('#score')=='1 / 18 项'
    tap('#extras button:nth-child(3)');tap('#extras button:nth-child(2)');tap('#extras button:nth-child(1)')
    assert text('#score')=='2 / 24 项' and p.locator('#checks button').count()==5
    layout(); snap('multi')
    tap('#restart');layout();tap('#cancel')
    assert text('#score')=='2 / 24 项'
    tap('#restart');tap('#reset')
    assert text('#score')=='0 / 24 项' and text('#zoneTitle')=='床边'
    tap('#map button:nth-child(5)'); assert text('#zoneTitle')=='收纳处'
    tap('#checks button:nth-child(1)');tap('#checks button:nth-child(1)')
    assert text('#score')=='0 / 24 项'
    tap('#extras button:nth-child(3)');tap('#extras button:nth-child(2)');tap('#extras button:nth-child(1)')
    p.evaluate("""() => {
        const one=s=>document.querySelector(s), list=s=>Array.from(document.querySelectorAll(s));
        const hit=(id,n)=>list('#'+id+' button')[n].click();
        for(let scenario=0;scenario<8;scenario++){
          const extra=[0,1,2].map(i=>Number(!!(scenario&(1<<i))));
          const count=18+2*extra.reduce((a,b)=>a+b,0);
          list('#extras button').forEach((b,i)=>{if ((b.getAttribute('aria-pressed')==='true')!==!!extra[i]) b.click()});
          one('#restart').click();one('#reset').click();
          let done=0;
          function check(){
            if(one('#score').textContent!==done+' / '+count+' 项')throw Error('counter mismatch '+scenario+' '+done);
            if(Math.abs(parseFloat(one('#filled').style.width)-100*done/count)>0.01) throw Error('width mismatch');
          }
          check();
          const groups=[extra[1],extra[0]+extra[2],extra[1],extra[0],extra[2],0];
          groups.forEach((added,n)=>{
             const rows=list('#checks button');
             if (rows.length!==3+added || one('#zoneTitle').textContent!==list('#map strong')[n].textContent) throw Error('wrong rows '+n);
             rows.forEach((b,i)=>{
                if (n===5 && i===0 && !one('#next').disabled) throw Error('final incomplete room');
                b.click();done++;check();
                if (b.getAttribute('aria-checked')!=='true') throw Error('unchecked after tap');
             });
             if (one('#next').disabled) throw Error('cannot advance');
             one('#next').click();
          });
          if(one('#end').hidden || !one('#card').hidden) throw Error('not done');
          one('#again').click();hit('checks',0);done--;check();
          if(!one('#next').disabled)throw Error('cannot finish after edit');
          hit('map',2);one('#next').click();
          if(!one('#zoneTitle').textContent.includes('床边'))throw Error('return to missed');
          hit('checks',0);one('#next').click();
          if(scenario===0){
            hit('extras',1);
            if(!one('#end').hidden || one('#card').hidden || one('#score').textContent!=='18 / 20 项')throw Error('cannot add after finishing');
          }
        }
    }""")
    snap("done"); layout()
    p.reload(); assert text('#score')=='0 / 18 项'
    assert not errors,errors
    p.close()
    print("PASS", w,h,"8 scenarios, counts, reset, finish, reopen, undo")

if __name__ == '__main__':
    if not __debug__: raise RuntimeError("Run without -O")
    with tempfile.TemporaryDirectory() as tmp, sync_playwright() as pw:
        with zipfile.ZipFile(root/'checkout-sweep-minitool.zip') as z:
            assert z.namelist()==['index.html','style.css','app.js']
            for k in z.namelist(): assert z.read(k)==(root/'src'/k).read_bytes()
            z.extractall(tmp)
        url = (pathlib.Path(tmp)/'index.html').as_uri()
        b=pw.chromium.launch(headless=True, executable_path=os.getenv("CHROME_BIN"))
        ns=b.new_page(java_script_enabled=False)
        ns.goto(url);assert ns.locator('noscript').is_visible() and ns.locator('#app').is_hidden()
        ns.close()
        print('PASS JS disabled. Chromium',b.version)
        for wh in [(390,844),(320,568),(360,600),(430,932),(768,1024),(844,390)]:
            run(b,url,*wh)
        b.close()
