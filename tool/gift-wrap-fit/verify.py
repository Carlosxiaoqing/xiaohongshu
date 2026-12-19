"""Run exact package offline against test cases and an independent fit oracle."""
import os
from pathlib import Path
from random import Random
from tempfile import TemporaryDirectory
from zipfile import ZipFile
from playwright.sync_api import sync_playwright

HERE=Path(__file__).resolve().parent
R=['l','w','h','x','y','s','f']
SIZES=[(320,568),(360,640),(390,844),(430,932),(768,1024),(844,390),(1280,800)]

def view(browser,url,x,y):
    page=browser.new_page(viewport={"width":x,"height":y},has_touch=x<1000,is_mobile=x<1000,offline=True)
    page.set_default_timeout(4500)
    failures=[]
    page.on('pageerror',lambda p:failures.append(str(p)))
    page.on('request',lambda r:failures.append(r.url) if not r.url.startswith('file:') else None)
    page.add_init_script("""
      for(const k of ['xhs','wx','localStorage','sessionStorage','indexedDB','caches']){
        Object.defineProperty(window,k,{get(){throw Error('unexpected '+k)}});
      }
      window.fetch=()=>{throw Error('fetch')};
      window.XMLHttpRequest=function(){throw Error('XHR')};
      window.WebSocket=function(){throw Error('WS')};
      window.open=()=>{throw Error('popup')};
      navigator.sendBeacon=()=>{throw Error('beacon')};
      for(const [name,key] of [['geolocation','getCurrentPosition'],['mediaDevices','getUserMedia'],['clipboard','writeText']]){
        if(navigator[name])navigator[name][key]=()=>{throw Error(name)};
      }
    """)
    page.goto(url)
    def text(s):return page.locator(s).inner_text()
    def button(s):
        if x<1000:page.locator(s).tap()
        else:page.locator(s).click()
    def attrs():return page.locator('#cut').get_attribute('data-size')
    def layout():
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
        assert page.evaluate("[...document.querySelectorAll('input,button')].every(e=>!e.offsetWidth||(e.getBoundingClientRect().left>=0&&e.getBoundingClientRect().right<=innerWidth+.5))")
    assert text('#status')=='这张纸够用' and attrs()=='390,280' and text('#turn')=='转纸 90°'
    assert '横边余 3 cm' in text('#left') and '竖边余 2 cm' in text('#left')
    assert text('#parts').splitlines()[-1]=='搭接 3 cm'
    assert '每端各留 4 cm' in text('#flaps')
    layout()
    if os.environ.get('PREVIEW') and x in (320,390,1280):
        page.screenshot(path=f'{os.environ["PREVIEW"]}/{x}.png',full_page=True)
    button('#options button:nth-child(2)')
    assert text('#status')=='这张纸不够' and attrs()=='550,200'
    assert '横边缺 13 cm' in text('#left')
    button('#options button:nth-child(1)')
    assert attrs()=='390,280' and text('#status')=='这张纸够用'
    button('#rotate')
    assert page.locator('#results').is_hidden()
    button('#calc')
    assert text('#status')=='这张纸不够' and attrs()=='280,390' and '竖边缺 9 cm' in text('#left')
    page.locator('#s').fill('0.4');button('#calc')
    assert page.locator('#s-e').is_visible() and page.locator('#results').is_hidden()
    assert page.evaluate('document.activeElement.id')=='s'
    page.locator('#s').fill('３．０')
    page.locator('#s').press('Enter')
    assert attrs()=='280,390' and not page.locator('#s-e').is_visible()
    button('#demo')
    assert attrs()=='390,280'
    page.locator('#x').fill('39');page.locator('#y').fill('28');button('#calc')
    assert attrs()=='390,280' and '横边余 0 cm' in text('#left') and '竖边余 0 cm' in text('#left')
    page.locator('#y').fill('27.9');button('#calc')
    assert text('#status')=='这张纸不够' and '竖边缺 0.1 cm' in text('#left')
    page.reload()
    assert attrs()=='390,280' and page.locator('#y').input_value()=='30'
    layout()
    assert not failures,failures
    page.close()
    print('PASS viewport',x,y,'main, alternate, rotate, inline error, exact/short, reload')

def oracle(r):
    a,b,h,px,py,seam,ext,rotate=r
    # Independent from UI candidate ranking: find cutoff and valid paper axes.
    flap=next(t for t in range(h+1) if 3*t>=2*h)+ext
    candidates=[]
    for end,cross in [(a,b),(b,a)]:
        short=end+flap*2
        long=cross+h+cross+h+seam
        axes=[(short,long,False)]+([(long,short,True)] if rotate else [])
        variants=sorted(axes,key=lambda v:(sum(max(edge-limit,0) for edge,limit in zip(v,(px,py))),v[2]))
        candidates.append(variants[0])
    def key(v):
        return (max(0,v[0]-px)+max(0,v[1]-py),v[0]*v[1],v[2])
    pick=min(range(len(candidates)),key=lambda i:key(candidates[i]))
    return [pick,[list(v[:2]) for v in candidates], [key(v)[0]==0 for v in candidates],flap]

def matrix(browser,url):
    rng=Random(191)
    cases=[]
    for i in range(420):
        a,b,h=[rng.randrange(10,1501) for _ in range(3)]
        x,y=[rng.randrange(10,3001) for _ in range(2)]
        cases.append([a,b,h,x,y,rng.randrange(5,201),rng.randrange(0,201),bool(i%2)])
    cases.extend([[200,120,60,420,300,30,0,True],[200,120,60,420,300,30,0,False],
        [10,10,11,47,26,5,0,True],[1500,1500,1500,3000,3000,200,200,True],
        [200,120,60,390,279,30,0,True],[100,275,99,450,350,66,0,True],
        [10,10,10,60,40,5,200,False]])
    p=browser.new_page(offline=True)
    p.goto(url)
    checked=p.evaluate("""(rows)=>{
      let id=['l','w','h','x','y','s','f'],$=s=>document.getElementById(s);
      let opts=Array.from($('options').querySelectorAll('button'));
      return rows.map(r=>{
        id.forEach((k,i)=>$(k).value=String(r[i]/10));
        $('rotate').checked=r[7];$('calc').click();
        if($('results').hidden)throw Error('rejected valid row '+r);
        let k=opts.findIndex(b=>b.getAttribute('aria-pressed')==='true');
        let data=[], works=[];
        opts.forEach(b=>{
          b.click();
          data.push($('cut').getAttribute('data-size').split(',').map(Number));
          works.push($('status').textContent==='这张纸够用');
          let sum=Array.from($('strip').children).reduce((s,v)=>s+parseFloat(v.style.width),0);
          if(Math.abs(sum-100)>.02)throw Error('invalid diagram '+r+' total '+sum);
        });
        let val=Number($('flaps').textContent.match(/每端各留 ([0-9.]+) cm/)[1]);
        return [k,data,works,Math.round(val*10)];
      });
    }""",cases)
    for r,v in zip(cases,checked):
        assert v==oracle(r),(r,v,oracle(r))
    for v in ('','-3','1,000','1.25','151','0.5','NaN','<svg onload=0>','9e1','4cm','∞'):
        p.locator('#l').evaluate('(el,v)=>el.value=v',v)
        p.locator('#calc').click()
        assert p.locator('#l-e').is_visible() and p.locator('#results').is_hidden()
    print('PASS',len(cases),'independent geometry cases; 11 malformed input cases')
    p.close()

if __name__=='__main__':
    if not __debug__:raise RuntimeError('run without -O')
    with TemporaryDirectory() as zdir,sync_playwright() as pw:
        with ZipFile(HERE/'gift-wrap-fit-minitool.zip') as z:
            assert z.namelist()==['index.html','style.css','app.js'] and not z.testzip()
            assert all(z.read(f)==(HERE/'src'/f).read_bytes() for f in z.namelist())
            z.extractall(zdir)
        u=(Path(zdir)/'index.html').as_uri()
        b=pw.chromium.launch(headless=True,executable_path=os.getenv('CHROME_BIN'))
        print('Chromium',b.version)
        p=b.new_page(java_script_enabled=False,offline=True);p.goto(u)
        assert p.locator('#fallback').is_visible() and p.locator('#inputs').is_hidden()
        p.close()
        for x,y in SIZES:view(b,u,x,y)
        matrix(b,u)
        b.close()
