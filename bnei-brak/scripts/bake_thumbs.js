// Small previews of the story pages, art + lettering together. Run after changing js/lettering.js: npm run thumbs
// Needs playwright, and python3 with pillow for the webp files.
const { chromium } = require('playwright');
const { execFileSync } = require('child_process');
const http = require('http'), fs = require('fs'), path = require('path'), os = require('os');
const root = path.join(__dirname, '..');
const type = { '.html': 'text/html', '.js': 'text/javascript; charset=utf-8', '.css': 'text/css', '.woff2': 'font/woff2', '.webp': 'image/webp' };
(async () => {
  const srv = http.createServer((q, r) => {
    const f = path.join(root, decodeURIComponent(q.url.split('?')[0]));
    if (q.url === '/blank') { r.setHeader('content-type', 'text/html'); return r.end('<!DOCTYPE html><meta charset=utf-8><link rel=stylesheet href=css/base.css><body>'); }
    if (!f.startsWith(root) || !fs.existsSync(f)) { r.statusCode = 404; return r.end(); }
    r.setHeader('content-type', type[path.extname(f)] || 'application/octet-stream'); r.end(fs.readFileSync(f));
  }).listen(0, '127.0.0.1');
  await new Promise((ok) => srv.once('listening', ok));
  const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'thumbs-'));
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 864, height: 1152 } });
  await p.goto(`http://127.0.0.1:${srv.address().port}/blank`);
  await p.addScriptTag({ url: '/js/lettering.js' });
  for (let i = 1; i <= 6; i++) {
    await p.evaluate(async (n) => {
      document.body.innerHTML = '<div style="position:fixed;inset:0;width:864px;height:1152px"><img style="width:864px;height:1152px;display:block"></div>';
      const img = document.querySelector('img'); img.src = `/assets/web/page_0${n}.webp`; await img.decode();
      const l = RCB.lettering.layer(); img.after(l); await document.fonts.load('600 20px Heebo', 'א'); await document.fonts.ready; RCB.lettering.set(l, n);
    }, i);
    await p.screenshot({ path: path.join(tmp, `${i}.png`) });
  }
  await b.close(); srv.close();
  execFileSync('python3', ['-c', `
import sys
from PIL import Image
for i in range(1,7):
    Image.open(f"{sys.argv[1]}/{i}.png").convert("RGB").resize((220,293), Image.LANCZOS).save(f"{sys.argv[2]}/thumb_0{i}.webp", quality=72, method=6)`, tmp, path.join(root, 'assets/web')], { stdio: 'inherit' });
  if (process.env.KEEP) console.log(tmp); else fs.rmSync(tmp, { recursive: true });
})();
