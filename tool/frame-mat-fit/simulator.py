"""Optional smoke test with @skillbuilder/miniapp-simulator from npm. Only serves test files on loopback."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread
from playwright.sync_api import sync_playwright
from urllib.parse import urlparse
import os
sdk_root = Path(os.environ['SIM_NODE_MODULES'])
sdk = sdk_root / '@skillbuilder/miniapp-simulator'
base = Path(__file__).resolve().parent
html = b"""<meta charset="UTF-8"><div id="root" style="width:500px;height:980px"></div>
<script src="/zip.js"></script>
<script type="module">
import {createMiniAppSimulator} from './index.js';
window.smoke = async () => {
const sim = createMiniAppSimulator({mount:'#root',renderer:'iframe-service-worker',serviceWorker:{scriptUrl:'/sw.js'},viewport:{width:390,height:844}});
window.sim = sim;
const bytes = await (await fetch('/tool.zip')).arrayBuffer();
const result = await sim.loadZip(bytes,{jszip:window.JSZip});
return result.entry;
};
</script>"""
data = {'/':('text/html', html),'/zip.js':('text/javascript',(sdk_root/'jszip/dist/jszip.min.js').read_bytes()),
        '/sw.js':('text/javascript',(sdk/'dist/sw/miniapp-simulator-service-worker.js').read_bytes()),
        '/tool.zip':('application/zip',(base/'frame-mat-fit-minitool.zip').read_bytes())}
for f in list((sdk/'lib').glob('*.mjs')) + [sdk/'lib/index.js']:
    data['/'+f.name] = ('text/javascript',f.read_bytes())
class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        route = urlparse(self.path).path
        if route not in data:
            self.send_error(404); return
        mime, raw = data[route]
        self.send_response(200); self.send_header('Content-Type',mime)
        self.send_header('Content-Length',str(len(raw))); self.end_headers(); self.wfile.write(raw)
    def log_message(self,*a): pass
if __name__ == '__main__':
    if not __debug__: raise RuntimeError("Run without -O")
    with ThreadingHTTPServer(('127.0.0.1',0),Handler) as httpd, sync_playwright() as pw:
        Thread(target=httpd.serve_forever, daemon=True).start()
        baseurl = 'http://127.0.0.1:%s/' % httpd.server_port
        try:
            b = pw.chromium.launch(headless=True,executable_path=os.getenv('CHROME_BIN'))
            page = b.new_page(viewport={'width':520, 'height':1000}, has_touch=True)
            page.set_default_timeout(6000)
            page.route("**/*", lambda r: r.continue_() if r.request.url.startswith(baseurl) else r.abort())
            page.on("pageerror",lambda e: print('Page error:',e))
            page.goto(baseurl)
            print('Entry:',page.evaluate('window.smoke()'))
            page.wait_for_timeout(600)
            f = next(f for f in page.frames if f!=page.main_frame and f.locator('#result').count())
            if os.getenv('PREVIEW'): page.screenshot(path=os.getenv('PREVIEW')+'/sim.png')
            assert f.locator('#opening').inner_text()=='154 × 214'
            assert f.locator('#bottom').inner_text()=='47 mm'
            f.locator('#weight').fill('0')
            assert f.locator('#result').is_hidden()
            f.locator('#calculate').tap()
            assert f.locator('#bottom').inner_text()=='43 mm'
            f.locator('#weight').fill('80.1')
            f.locator('#calculate').tap()
            assert f.locator('#result').is_hidden()
            assert '最多多留 80 mm' in f.locator('#status').inner_text()
            f.locator('#example').tap()
            assert f.locator('#top').inner_text()=='39 mm'
            print('PASS simulator ZIP load, fit, centered layout, out-of-bounds and example reset')
            b.close()
        finally: httpd.shutdown()
