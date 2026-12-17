"""Run the unchanged release ZIP, offline, across touch and desktop layouts."""
from itertools import product
import os
from pathlib import Path
from random import Random
from tempfile import TemporaryDirectory
from zipfile import ZipFile
from playwright.sync_api import sync_playwright

HERE=Path(__file__).resolve().parent
FILES=['index.html','style.css','app.js']
FIELDS=['dw','dd','bw','bd','gap','edge']
SIZES=[(320,568),(360,640),(390,844),(430,932),(768,1024),(844,390),(1280,800)]

def oracle(w,d,bw,bd,g,edge,rotate):
    w,d=w-2*edge,d-2*edge
    if min(w,d)<=0:return 0
    def layering(width,length,a,b):
        # Independent exhaustive pairs of row counts; explicit gap arithmetic.
        counts=[]
        for n in [a,b]:
            c=0
            while (c+1)*n+c*g<=width:
                c+=1
            counts.append(c)
        possible=[0]
        for rows in product(range(length//b+1), range(length//a+1) if rotate else [0]):
            if any(n>0 and c==0 for n,c in zip(rows,counts)):
                continue
            needed=rows[0]*b+rows[1]*a+max(0,sum(rows)-1)*g
            if needed<=length:
                possible.append(sum(n*c for n,c in zip(rows,counts)))
        return max(possible)
    return max(layering(w,d,bw,bd), layering(d,w,bd,bw)) if rotate else layering(w,d,bw,bd)

def test(browser,url,w,h):
    p=browser.new_page(viewport={'width':w,'height':h},has_touch=w<1000,
                       is_mobile=w<1000,offline=True)
    p.set_default_timeout(4500)
    problems=[]
    p.on('pageerror',lambda e:problems.append(str(e)))
    p.on('request',lambda request: problems.append(request.url) if not request.url.startswith('file:') else None)
    p.add_init_script("""
      for (const k of ['localStorage','sessionStorage','indexedDB','caches']) {
        Object.defineProperty(window,k,{get(){throw Error('unexpected storage '+k)}});
      }
      window.open=()=>{throw Error('unexpected popup')};
      window.fetch=()=>{throw Error('unexpected fetch')};
      window.XMLHttpRequest=function(){throw Error('unexpected XHR')};
      window.WebSocket=function(){throw Error('unexpected WS')};
      navigator.sendBeacon=()=>{throw Error('unexpected beacon')};
      if(navigator.geolocation) navigator.geolocation.getCurrentPosition=()=>{throw Error('unexpected geo')};
      if(navigator.mediaDevices) navigator.mediaDevices.getUserMedia=()=>{throw Error('unexpected media')};
    """)
    p.goto(url)
    def text(sel):return p.locator(sel).inner_text()
    def press(sel):
        loc=p.locator(sel)
        if w<1000:loc.tap()
        else:loc.click()
    def field(id,x):p.locator('#'+id).fill(str(x))
    def set_fields(a):
        for i,x in zip(FIELDS,a):field(i,x)
    def assert_layout():
        assert p.evaluate('document.documentElement.scrollWidth<=innerWidth')
        assert p.evaluate("[...document.querySelectorAll('input,button')].every(e=>!e.getBoundingClientRect().width || e.getBoundingClientRect().left>=0 && e.getBoundingClientRect().right<=innerWidth+0.5)")
    def shots():
        dest=os.environ.get('PREVIEW')
        if dest and w in [320,390,1280]:p.screenshot(path=f'{dest}/{w}.png',full_page=True)
    assert text('#count')=='排出 10 只' and text('#baseline')=='只顺放 9 只'
    assert p.locator('#layout rect').count()==12 and '比只顺放多 1 只' in text('#why')
    assert_layout();shots()
    press('#rotate'); assert p.locator('#result').is_hidden();press('#calc')
    assert text('#count')=='排出 9 只'
    field('gap', '负数')
    press('#calc'); assert p.locator('#result').is_hidden()
    assert p.locator('#gap').get_attribute('aria-invalid')=='true'
    assert p.locator('#gap-err').is_visible()
    assert p.evaluate("document.activeElement.id")=='gap'
    field('gap','０．５'); field('edge',5)
    press('#calc');assert text('#count')=='排出 4 只'
    set_fields([10,10,12,8,.5,5])
    press('#calc');assert '没有可用平面' in text('#why')
    field('edge',0);press('#calc')
    assert text('#count')=='这套尺寸排不下' and '一只都放不下' in text('#why')
    set_fields([12,8,12,8,5,0])
    p.locator('#bd').press('Enter')
    assert text('#count')=='排出 1 只' and '100%' in text('#why')
    press('#sample')
    assert text('#count')=='排出 10 只' and p.locator('#rotate').is_checked()
    p.reload();assert text('#count')=='排出 10 只'
    assert not problems,problems
    p.close()
    print('PASS offline viewport',w,h)

def matrix(browser,url):
    rng=Random(1061)
    cases=[[rng.randrange(10,201) for _ in range(4)]+[rng.randrange(0,51),rng.randrange(0,51),bool(i%2)] for i in range(420)]
    cases.extend([[400,320,120,80,5,0,True],[2000,2000,10,10,0,0,True],
                  [80,120,120,80,0,0,True],[10,10,10,10,50,0,False],
                  [400,320,120,80,5,0,False],[101,321,40,35,5,2,True],
                  [120,100,101,100,0,0,True]])
    expected=[oracle(*a) for a in cases if a[:2]!=[2000,2000]]
    expected.insert(421,40000)
    p=browser.new_page(offline=True)
    p.goto(url)
    result=p.evaluate("""(cases)=>{
        let ids=['dw','dd','bw','bd','gap','edge'];
        let $=x=>document.getElementById(x);
        return cases.map(row=>{
            ids.forEach((key,k)=>$(key).value=String(row[k]/10));
            $('rotate').checked=row[6];$('calc').click();
            if($('result').hidden) throw Error('valid row rejected '+row);
            const count=Number(($('count').textContent.match(/\\d+/)||[0])[0]);
            if(count===0){if(!$('visual').hidden)throw Error('stale preview');return 0;}
            let shapes=Array.from($('layout').querySelectorAll('rect')).slice(2).map(r=>['x','y','width','height'].map(k=>Number(r.getAttribute(k))));
            const [W,D,A,B,g,e]=row;
            if(count<=200 && shapes.length!==count) throw Error('rect count '+row);
            if(count>200 && shapes.length>2) throw Error('too many objects');
            for(let i=0;i<shapes.length;i++){
                let [x,y,w,h]=shapes[i];
                if(Math.min(x,y)<e || x+w>W-e || y+h>D-e)throw Error('overflow '+row);
                if(count<=200&&!((w===A&&h===B)||(row[6]&&w===B&&h===A)))throw Error('orientation');
                for(let j=0;j<i;j++){
                    const [u,v,p,q]=shapes[j];
                    if(!(x+w+g<=u||u+p+g<=x||y+h+g<=v||v+q+g<=y))throw Error('overlap/gap '+row);
                }
            }
            return count;
        });
    }""",cases)
    assert len(expected)==len(result)
    for i,(n,k) in enumerate(zip(expected,result)):assert n==k, (cases[i],n,k)
    for raw in ['','-1','2e2','1,2','1.23','199.99','201','0','NaN','1cm','<img src=x>']:
        p.locator('#dw').evaluate('(el,v)=>el.value=v',raw)
        p.locator('#calc').click()
        assert p.locator('#dw-err').is_visible() and p.locator('#result').is_hidden()
    p.locator('#sample').click()
    assert p.locator('#count').inner_text()=='排出 10 只'
    p.close()
    print('PASS',len(cases),'dimension cases against independent row enumeration; geometry; 11 malformed inputs')

if __name__=='__main__':
    if not __debug__:raise RuntimeError('run without -O')
    with TemporaryDirectory() as tmp,sync_playwright() as pw:
        with ZipFile(HERE/'drawer-layout-minitool.zip') as z:
            assert z.namelist()==FILES and not z.testzip()
            assert all(z.read(f)==(HERE/'src'/f).read_bytes() for f in FILES)
            z.extractall(tmp)
        url=(Path(tmp)/'index.html').as_uri()
        browser=pw.chromium.launch(headless=True,executable_path=os.getenv('CHROME_BIN'))
        print('Chromium',browser.version)
        no=browser.new_page(java_script_enabled=False,offline=True)
        no.goto(url)
        assert no.locator('#fallback').is_visible() and no.locator('#editor').is_hidden()
        no.close()
        for w,h in SIZES:test(browser,url,w,h)
        matrix(browser,url)
        browser.close()
