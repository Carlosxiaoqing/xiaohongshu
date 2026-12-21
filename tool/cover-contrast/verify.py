"""Exercise the exact ZIP offline through browser controls and oracle checks."""
import math
import os
from pathlib import Path
from random import Random
from tempfile import TemporaryDirectory
from zipfile import ZipFile
from playwright.sync_api import sync_playwright

HERE=Path(__file__).resolve().parent
SIZES=[(320,568),(360,640),(390,844),(430,932),(768,1024),(844,390),(1280,800)]

def run(browser,url,wh):
    w,h=wh
    p=browser.new_page(viewport={'width':w,'height':h},is_mobile=w<1000,has_touch=w<1000,offline=True)
    p.set_default_timeout(5000)
    errors=[]
    p.on('pageerror',lambda e:errors.append(str(e)))
    p.on('request',lambda q:errors.append(q.url) if not q.url.startswith('file:') else None)
    p.add_init_script("""
       for(const k of ['xhs','wx','localStorage','sessionStorage','indexedDB','caches']){
         Object.defineProperty(window,k,{get(){throw Error('unexpected '+k)}});
       }
       window.fetch=()=>{throw Error('fetch')};
       window.XMLHttpRequest=function(){throw Error('XHR')};
       window.WebSocket=function(){throw Error('WS')};
       navigator.sendBeacon=()=>{throw Error('beacon')};
       window.open=()=>{throw Error('popup')};
       for(const [n,m] of [['geolocation','getCurrentPosition'],['mediaDevices','getUserMedia'],['clipboard','writeText']])
         if(navigator[n])navigator[n][m]=()=>{throw Error(n)};
    """)
    p.goto(url)
    def text(s):return p.locator(s).inner_text()
    def tap(s):
        l=p.locator(s)
        if w<1000:l.tap()
        else:l.click()
    def layout():
        assert p.evaluate('document.documentElement.scrollWidth<=innerWidth')
        assert p.evaluate("[...document.querySelectorAll('input,button')].every(e=>!e.offsetWidth||(e.getBoundingClientRect().left>=0&&e.getBoundingClientRect().right<=innerWidth+.5))")
    assert text('#ratio')=='3.751 : 1' and text('#normal')=='未达到' and text('#large')=='达到'
    assert not p.locator('#fix').is_hidden()
    layout()
    if os.environ.get('PREVIEW') and w in (320,390,1280):
        p.screenshot(path=f'{os.environ["PREVIEW"]}/{w}.png',full_page=True)
    old=p.locator('#preview').bounding_box()['width']
    tap('#thumb')
    assert p.locator('#preview').bounding_box()['width']<old and text('#ratio')=='3.751 : 1'
    tap('#thumb')
    p.locator('#phrase').fill('<img src=x onerror=1>')
    assert text('#hero')=='<img src=x onerror=1>' and p.locator('#hero img').count()==0
    p.locator('#phrase').fill('    ')
    assert text('#hero')=='让标题更清楚'
    tap('button[data-k="1"]')
    assert text('#ratio')=='4.478 : 1' and text('#normal')=='未达到'
    tap('#apply')
    assert text('#normal')=='达到' and p.locator('#bg').input_value()=='#FFFFFF'
    assert p.locator('#fix').is_hidden()
    tap('button[data-k="2"]')
    assert text('#ratio')=='21.000 : 1' and text('#normal')=='达到'
    tap('#swap')
    assert p.locator('#fg').input_value()=='#FFFFFF' and text('#ratio')=='21.000 : 1'
    p.locator('#bg').fill('#fff8')
    assert p.locator('#bg-error').is_visible() and p.locator('#results').is_hidden()
    assert p.locator('#swap').is_disabled()
    p.locator('#bg').fill('#fff')
    assert text('#ratio')=='1.000 : 1' and text('#large')=='未达到'
    p.locator('#fg').fill('#77795a')
    assert text('#ratio')=='4.500 : 1' and text('#normal')=='未达到'
    p.locator('#fg').press('Tab')
    assert p.locator('#fg').input_value()=='#77795A'
    p.reload()
    assert text('#ratio')=='3.751 : 1' and p.locator('#fg').input_value()=='#657E72'
    layout()
    assert not errors,errors
    p.close()
    print('PASS',w,h,'preview, presets, suggestions, errors, no platform permissions or network')

def matrix(browser,url):
    p=browser.new_page(offline=True)
    p.goto(url)
    rnd=Random(20261221)
    examples=[[[rnd.randrange(256) for _ in range(3)] for _ in range(2)] for _ in range(560)]
    examples.extend([[[0,0,0],[0,0,0]],[[255,255,255],[0,0,0]],[[119,121,90],[255,255,255]],
                     [[1,2,3],[4,5,6]],[[10,10,10],[11,11,11]],[[119]*3,[255]*3]])
    def color(rgb):return '#'+''.join(f'{x:02X}' for x in rgb)
    checked=p.evaluate("""pairs=>{
      let $=x=>document.getElementById(x);
      return pairs.map(q=>{
        $('fg').value=q[0];$('bg').value=q[1];
        $('fg').dispatchEvent(new Event('input'));
        if($('results').hidden)throw Error('rejected input');
        let c=$('fix').hidden?null:$('candidate').textContent;
        return [Number($('ratio').getAttribute('data-exact')),$('normal').getAttribute('data-ok'),
                $('large').getAttribute('data-ok'),c];
      });
    }""",[[color(a),color(b)] for a,b in examples])
    def norm(c):
        return c/3294.6 if c<=10 else ((c+14.025)/269.025)**2.4
    def light(a):
        return sum(norm(c)*w for c,w in zip(a,(0.2126,0.7152,0.0722)))
    def contrast(f,b):
        lo,hi=sorted([light(f),light(b)])
        return (hi+0.05)/(lo+0.05)
    for (a,b),(x,n,l,s) in zip(examples,checked):
        exact=contrast(a,b)
        assert math.isclose(x,exact,rel_tol=1e-13)
        assert (n=='1')==(exact>=4.5) and (l=='1')==(exact>=3)
        if exact<4.5:
            assert s is not None
            actual=[int(s[i:i+2],16) for i in (1,3,5)]
            assert contrast(actual,b)>=4.5
            options=[]
            for end in (0,255):
                for k in range(1,256):
                    t=[(2*((255-k)*c+end*k)+255)//510 for c in a]
                    if contrast(t,b)>=4.5:
                        options.append((sum((x-y)**2 for x,y in zip(a,t)), t))
            assert sum((x-y)**2 for x,y in zip(a,actual))==min(x for x,_ in options)
        else:
            assert s is None
    for v in ('','##fff','#a2','#abcd','#abcd1234','#12345','#zzgg11','rgb(1,2,3)','black',
              'calc(1)','📷','<img src=q>','＃ffffff'):
        p.locator('#fg').evaluate('(e,v)=>{e.value=v;e.dispatchEvent(new Event("input"))}',v)
        assert p.locator('#results').is_hidden() and p.locator('#fg-error').is_visible()
    p.close()
    print('PASS',len(examples),'independent contrast/nearest candidate checks; 13 malformed values')


if __name__=='__main__':
    if not __debug__:raise RuntimeError('run without Python -O')
    with TemporaryDirectory() as tmp,sync_playwright() as pw:
        with ZipFile(HERE/'cover-contrast-minitool.zip') as z:
            assert z.namelist()==['index.html','style.css','app.js'] and not z.testzip()
            assert all(z.read(f)==(HERE/'src'/f).read_bytes() for f in z.namelist())
            z.extractall(tmp)
        url=(Path(tmp)/'index.html').as_uri()
        b=pw.chromium.launch(headless=True,executable_path=os.getenv('CHROME_BIN'))
        print('Chromium',b.version)
        n=b.new_page(java_script_enabled=False,offline=True);n.goto(url)
        assert n.locator('#fallback').is_visible() and n.locator('#tool').is_hidden()
        n.close()
        for wh in SIZES:run(b,url,wh)
        matrix(b,url)
        b.close()
