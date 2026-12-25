// All planned views of a world as pictures, side by side: how each looks when
// David first comes there.
//
//   WEB=DIR node tools/journey/views.js OUT.png [zones=a,b] [columns] [scale] [only=NAME,NAME]
//
// WEB is a folder made by build_web.py; the zones and pictures are taken from
// the app's assets as they are now (ASSETS: from another folder). "only" keeps
// the views whose names contain one of the words (a room's name is ZONE/ROOM).
const http = require('http'), fs = require('fs'), path = require('path');
const { chromium } = require('playwright');
const assets = process.env.ASSETS || path.join(__dirname, '../../app/src/main/assets/journey');
const dir = process.env.WEB, args = process.argv.slice(2), out = args.shift();
const opt = Object.fromEntries(args.filter(a => a.includes('=')).map(a => a.split('=')));
const [cols, scale] = [...args.filter(a => !a.includes('=')).map(Number), 3, 0.8].slice(0, 2);
if (!dir || !out) { console.log('WEB=DIR node views.js OUT.png [zones=a,b] [columns] [scale] [only=NAME]'); process.exit(2); }
const types = { html: 'text/html', js: 'text/javascript', png: 'image/png', txt: 'text/plain; charset=utf-8' };
const srv = http.createServer((q, r) => {
  const n = decodeURIComponent(q.url.split('?')[0]).replace(/^\/$/, '/index.html');
  const f = [path.join(assets, n), path.join(dir, n)].find(f => fs.existsSync(f));
  if (!f) { r.writeHead(404); return r.end(); }
  r.writeHead(200, { 'content-type': types[f.split('.').pop()] || 'application/octet-stream' }); fs.createReadStream(f).pipe(r);
});
(async () => {
  await new Promise(k => srv.listen(0, k));
  const H = Math.round(411 * scale), W = Math.round(H * 33 / 15);
  const b = await chromium.launch(), p = await b.newPage({ viewport: { width: W, height: H }, deviceScaleFactor: 1 });
  p.on('pageerror', e => { if (!/reading 'ready'/.test(e.message)) console.log('ERROR', e.message); });
  await p.goto(`http://localhost:${srv.address().port}/${opt.zones ? '?zones=' + opt.zones : ''}`);
  await p.waitForFunction(() => window.show, null, { timeout: 20000 });
  const names = await p.evaluate(() => { window.s = show('{"k":"run","v":2,"seed":1,"at":0,"notes":5,"score":0,"taken":"","set":"look=0"}', 0); return s.views(); });
  const shots = [];
  for (const [i, n] of names.entries()) {
    if (opt.only && !opt.only.split(',').some(o => n.includes(o))) continue;
    await p.evaluate(i => { s.stand(i); s.ready(); }, i);
    await p.waitForFunction(() => s.ready());
    await p.evaluate(() => s.draw());
    shots.push([n, (await p.locator('#view').screenshot()).toString('base64')]);
  }
  if (!shots.length) { console.log('no such view; there are: ' + names.join(', ')); await b.close(); srv.close(); return; }
  const q = await b.newPage({ viewport: { width: cols * W, height: Math.ceil(shots.length / cols) * H } });
  await q.setContent(`<body style="margin:0;background:#222;display:grid;grid-template-columns:repeat(${cols},${W}px)">` + shots.map(([n, d]) =>
    `<div style="position:relative;height:${H}px"><img src="data:image/png;base64,${d}"><b style="position:absolute;right:3px;bottom:2px;font:12px sans-serif;background:#fff;padding:1px 4px">${n}</b></div>`).join(''));
  await q.waitForTimeout(200);
  await q.screenshot({ path: out });
  // (not every costume has both an under_ and an over_)
  const no = await p.evaluate(() => s.missing ? s.missing().filter(n => !/^(under|over)_/.test(n)) : []);
  console.log(shots.length, 'views' + (no.length ? '; BAD: these pictures are not in the atlas: ' + no.join(', ') : ''));
  await b.close(); srv.close();
})();
