"""Run offline user-entry tests against the extracted release ZIP, not src/."""
from calendar import Calendar
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
from playwright.sync_api import sync_playwright
import os
import re
import stat

HERE = Path(__file__).resolve().parent
FILES = ['index.html','style.css','app.js']
VIEWPORTS = [(320,568),(360,640),(390,844),(430,932),(768,1024),(844,390),(1280,800)]
GUARD = """(() => {
    window.calls=[];
    function protect(o,k,access) {
       const trap=()=>{window.calls.push(k);throw new Error(k);};
       Object.defineProperty(o,k,access?{get:trap}:{value:trap});
    }
    ['xhs','localStorage','sessionStorage','indexedDB','caches'].forEach(k=>protect(window,k,true));
    ['fetch','XMLHttpRequest','WebSocket','EventSource','Worker','SharedWorker','BroadcastChannel','open'].forEach(k=>protect(window,k,false));
    ['clipboard','geolocation','mediaDevices','credentials','permissions'].forEach(k=>protect(navigator,k,true));
    protect(navigator,'sendBeacon',false);
    protect(document,'cookie',true);
})();"""
CLOCK = """(() => {
const NativeDate=Date;
window.Date=class extends NativeDate {
  constructor(...params) { super(...(params.length?params:[Date.UTC(2026,11,31,16,5)])); }
};
})();"""


def audit(folder):
    path=HERE/'month-grid-fit-minitool.zip'
    with ZipFile(path) as z:
        assert path.stat().st_size <= 10 * 1024**2
        assert z.namelist()==FILES and z.testzip() is None
        assert sum(i.file_size for i in z.infolist()) <= 30 * 1024**2
        for i in z.infolist():
            assert stat.S_ISREG(i.external_attr >> 16)
            content=z.read(i)
            assert content==(HERE/'src'/i.filename).read_bytes()
            (folder/i.filename).write_bytes(content)


def oracle(year,month,monday):
    return Calendar(0 if monday else 6).monthdayscalendar(year,month)


def run():
    with TemporaryDirectory(prefix='xhs-month-grid-run-') as directory, sync_playwright() as pw:
        root=Path(directory)
        audit(root)
        urls=[(root/n).as_uri() for n in FILES]
        errors,outside=[],[]
        browser=pw.chromium.launch(headless=True,executable_path=os.getenv('CHROME_BIN'))

        def at(size=VIEWPORTS[2],timezone='Asia/Shanghai',js=True):
            ctx=browser.new_context(viewport={'width':size[0],'height':size[1]},offline=True,has_touch=True,
                                    java_script_enabled=js,timezone_id=timezone)
            if js:
                ctx.add_init_script(GUARD)
                ctx.add_init_script(CLOCK)
            page=ctx.new_page()
            page.on('pageerror',lambda e:errors.append(str(e)))
            page.on('request',lambda r: outside.append(r.url) if r.url not in urls else None)
            page.route('**/*',lambda r:r.continue_() if r.request.url in urls else r.abort())
            page.goto(urls[0])
            return ctx,page

        for size in VIEWPORTS:
            ctx,p=at(size)
            assert p.locator('#month-label').inner_text()=='2027 年 1 月'
            p.locator('#demo').tap()
            assert p.locator('#month-label').inner_text()=='2026 年 11 月'
            assert p.locator('#rows-needed').inner_text()=='6 行 × 7 列'
            assert p.locator('#day-body tr.overflow td.day').all_inner_texts()==['30']
            assert '第 1 行、第 7 列（周日）' in p.locator('#positions').inner_text()
            assert '周日起，需要 5 行' in p.locator('#alternative').inner_text()
            p.locator('#sun').tap()
            assert p.locator('#sun').get_attribute('aria-pressed')=='true'
            assert p.locator('#rows-needed').inner_text()=='5 行 × 7 列'
            assert p.locator('#day-body tr.overflow').count()==0
            assert p.locator('#day-body tr').first.locator('td').first.inner_text()=='1'
            p.locator('#capacity').select_option('4')
            assert p.locator('#day-body tr.overflow td.day').all_inner_texts()==['29','30']
            p.locator('#year').fill('foo?')
            assert p.locator('#result').is_hidden()
            assert p.locator('#year').get_attribute('aria-invalid')=='true'
            assert p.locator('#next').is_disabled()
            if size==(1280,800): p.locator('#demo').press('Enter')
            else: p.locator('#demo').tap()
            assert p.locator('#year').get_attribute('aria-invalid') is None
            assert p.evaluate('document.documentElement.scrollWidth===innerWidth')
            assert p.locator('#demo').bounding_box()['height']>=44
            if size==VIEWPORTS[2] and os.getenv('PREVIEW'):
                p.locator('#demo').evaluate('a=>a.blur()')
                p.evaluate('scrollTo(0,0)')
                p.screenshot(path=os.getenv('PREVIEW')+'/full.png',full_page=True)
            assert p.evaluate('window.calls')==[]
            ctx.close()

        for zone,expect in [('Asia/Shanghai','2027 年 1 月'),('America/New_York','2026 年 12 月'),
                            ('Pacific/Kiritimati','2027 年 1 月'),('Pacific/Honolulu','2026 年 12 月')]:
            ctx,p=at(timezone=zone)
            assert p.locator('#month-label').inner_text()==expect
            p.locator('#demo').tap()
            p.locator('#today').tap()
            assert p.locator('#month-label').inner_text()==expect
            ctx.close()

        ctx,p=at(js=False)
        assert p.locator('h1').is_visible() and p.locator('#demo').is_disabled()
        assert p.locator('noscript').is_visible() and '周一起为第 7 列' in p.locator('noscript').inner_text()
        ctx.close()

        ctx,p=at()
        # All recognized years are fully tested below. Explicit UI tests cover invalid input,
        # disabled navigation at boundaries, normalized fullwidth input and Jan/Dec rollovers.
        rejections=['',' ','0028','1899','2200','-1970','2e03','2027.0','999999','2027年','<html>','2 027']
        for s in rejections:
            p.locator('#year').fill(s)
            assert p.locator('#result').is_hidden() and p.locator('#year').get_attribute('aria-invalid')=='true'
        p.locator('#year').fill(' １９００ ')
        p.locator('#month').select_option('1')
        assert p.locator('#back').is_disabled()
        assert p.locator('#next').is_enabled()
        p.locator('#month').select_option('2')
        assert p.locator('#day-body td.day').count()==28
        p.locator('#year').fill('2000')
        assert p.locator('#day-body td.day').count()==29
        p.locator('#year').fill('2100')
        assert p.locator('#day-body td.day').count()==28
        p.locator('#year').fill('2199')
        p.locator('#month').select_option('12')
        assert p.locator('#next').is_disabled()
        assert p.locator('#back').is_enabled()
        p.locator('#year').fill('2027')
        p.locator('#month').select_option('2')
        p.locator('#mon').tap()
        p.locator('#capacity').select_option('6')
        assert p.locator('#rows-needed').inner_text()=='4 行 × 7 列'
        assert '余 2 整行' in p.locator('#verdict').inner_text()
        p.locator('#month').select_option('1')
        p.locator('#back').tap()
        assert p.locator('#month-label').inner_text()=='2026 年 12 月'
        p.locator('#next').tap()
        assert p.locator('#month-label').inner_text()=='2027 年 1 月'

        # Drive the shipped controls and events, including actual output table, for all 7,200
        # month/start layouts in bounded batches; independent Python calendar is the oracle.
        interact="""(years) => {
const year=document.getElementById('year'), month=document.getElementById('month'),
cap=document.getElementById('capacity'), mon=document.getElementById('mon'), sun=document.getElementById('sun');
const body=document.getElementById('day-body'), result=document.getElementById('result');
const el=(id)=>document.getElementById(id);
const read=(button) => {
    button.click();
    if(result.hidden) return null;
    return [Array.from(body.rows,row=>Array.from(row.cells).slice(1).map(td=>Number(td.textContent))),
       Array.from(body.querySelectorAll('tr.overflow td.day'),td=>Number(td.textContent)),
       el('rows-needed').textContent,el('positions').textContent,el('alternative').textContent];
};
cap.value='5';
cap.dispatchEvent(new Event('change'));
const answer=[];
for(const y of years) {
    year.value=String(y);
    year.dispatchEvent(new Event('input'));
    for(let m=1; m<=12; m++) {
        month.value=String(m);
        month.dispatchEvent(new Event('change'));
        answer.push([read(mon),read(sun)]);
    }
}
return answer;
}"""
        tested=0
        for start in range(1900,2200,10):
            answers=p.evaluate(interact,list(range(start,start+10)))
            for idx,pair in enumerate(answers):
                y,m=start+idx//12,idx%12+1
                for n,(grid,overflow,rows,positions,alternative) in enumerate(pair):
                    monday=n==0
                    expect=oracle(y,m,monday)
                    assert grid==expect,(y,m,monday,grid,expect)
                    assert overflow==[d for row in expect[5:] for d in row if d]
                    assert rows==f'{len(expect)} 行 × 7 列'
                    assert f'第 1 行、第 {expect[0].index(1)+1} 列' in positions
                    assert f'{max(expect[-1])} 日：第 {len(expect)} 行、第 {expect[-1].index(max(expect[-1]))+1} 列。' in positions
                    assert f'需要 {len(oracle(y,m,not monday))} 行' in alternative
                    tested+=1
        assert tested==7200 and p.evaluate('window.calls')==[]
        ctx.close()
        assert errors==[] and outside==[], (errors,outside)
        browser.close()
        print('PASS 7 viewports; 7,200 published-entry calendar layouts; 12 invalid inputs; 4 zone checks; no-JS and no network/storage/permissions')
if __name__=='__main__':
    if not __debug__: raise RuntimeError('Run without -O')
    run()
