// Pictures of a run: replays a log (check.sh walk ... log=FILE, or one copied
// from the game) in the browser build and puts frames side by side.
//
//   node tools/journey/film.js LOG OUT.png FROM:TO:EVERY [columns] [scale]
//
// Times are game seconds. KIND@FROM:TO:EVERY films around everything of that
// kind that happened (an Event's kind: hurt, fall, throw, gateOpen ...), the
// times counted from it; at most 40 pictures. WEB is a folder made by build_web.py; the zones and
// pictures are taken from the app's assets as they are now, so after changing
// a zone there is nothing to rebuild (ASSETS is another folder to take them
// from). ZONES=a,b plays those zones only (as check.sh's zones=a,b); RUN=2
// is the second run of a file that holds several, as exported ones do.
const http = require('http'), fs = require('fs'), path = require('path');
const { chromium } = require('playwright');
const assets = process.env.ASSETS || path.join(__dirname, '../../app/src/main/assets/journey');
const dir = process.env.WEB;
if (!dir || process.argv.length < 5) { console.log('WEB=DIR node film.js LOG OUT.png FROM:TO:EVERY [columns] [scale]'); process.exit(2); }
const types = { html: 'text/html', js: 'text/javascript', png: 'image/png', txt: 'text/plain; charset=utf-8' };
const srv = http.createServer((q, r) => {
  const n = decodeURIComponent(q.url.split('?')[0]).replace(/^\/$/, '/index.html');
  const f = [path.join(assets, n), path.join(dir, n)].find(f => fs.existsSync(f));
  if (!f) { if (n !== '/favicon.ico') console.log('missing:', n); r.writeHead(404); return r.end(); }
  r.writeHead(200, { 'content-type': types[f.split('.').pop()] || 'application/octet-stream' }); fs.createReadStream(f).pipe(r);
});
(async () => {
  const [log, out, range, cols, scale] = [fs.readFileSync(process.argv[2], 'utf8'), process.argv[3], process.argv[4], +(process.argv[5] || 3), +(process.argv[6] || 0.6)];
  await new Promise(k => srv.listen(0, k));
  const b = await chromium.launch();
  const H = Math.round(411 * scale), W = Math.round(H * 33 / 15);       // the picture's shape (JourneySession.VIEW_W, VIEW_H)
  const p = await b.newPage({ viewport: { width: W, height: H }, deviceScaleFactor: 1 });
  p.on('pageerror', e => console.log('ERROR', e.message));
  const zones = process.env.ZONES ? '?zones=' + process.env.ZONES : '';
  await p.goto(`http://localhost:${srv.address().port}/${zones}`);
  await p.waitForFunction(() => window.show, null, { timeout: 20000 });
  await p.evaluate(([l, n]) => { window.s = show(l, n); }, [log, (+process.env.RUN || 1) - 1]);
  if (await p.evaluate(() => s.strange)) console.log('WARNING: this run was played on other zones than the present ones, so these pictures do not show what happened (take the zones of its version: ASSETS=)');
  if (range.startsWith('drive:')) {
    // for drive.sh: up to five small moments of the last call, and large what is now, with the room's columns and rows
    const [, a, z] = range.split(':').map(Number), room = range.split(':')[3], n = Math.min(5, Math.floor((z - a) / 120)), P = 26;
    const at = [...Array(n).keys()].map(i => Math.round(a + (z - a) * (i + 0.5) / n)).concat(z), pics = [];
    for (const t of at) {
      await p.evaluate(t => { s.to(t); s.ready(); }, t);
      await p.waitForFunction(() => s.ready()); await p.evaluate(() => s.draw());
      pics.push([(t / 200).toFixed(1), (await p.locator('#view').screenshot()).toString('base64')]);
    }
    const [l, t0] = await p.evaluate(() => s.edge()), c = H / 15;
    const [x0, y0] = room.includes('/') ? await p.evaluate(r => s.corner(r), room) : [Math.round(l + 0.5), Math.round(t0 + 0.5)];
    const nums = (k, off, w) => [...Array(k).keys()].map(i => `<b style="${w ? 'left' : 'top'}:${P + (i + 0.5 - 0) * c - 9 + 0}px">${i + off}</b>`).join('');
    const small = n ? `<div style="display:flex;gap:4px;margin-top:4px">${pics.slice(0, -1).map(([t, d]) => `<div style="position:relative"><img width="${Math.floor((W + P - 4 * (n - 1)) / n)}" src="data:image/png;base64,${d}"><i>${t} s</i></div>`).join('')}</div>` : '';
    const q = await b.newPage({ viewport: { width: W + P, height: H + P + (n ? Math.ceil((W + P) / n / 2.2) + 6 : 0) } });
    await q.setContent(`<style>body{margin:0;background:#222}b{position:absolute;width:18px;text-align:center;font:13px sans-serif;color:#fff}i{position:absolute;right:3px;bottom:6px;font:12px sans-serif;background:#fff;padding:0 4px}</style>
      <div style="position:relative;height:${H + P}px"><img style="position:absolute;left:${P}px;top:${P}px" src="data:image/png;base64,${pics[pics.length - 1][1]}"><span style="position:absolute;top:5px">${nums(33, Math.round(l + 0.5) - x0, 1)}</span><span style="position:absolute;left:3px">${nums(15, Math.round(t0 + 0.5) - y0, 0)}</span></div>${small}`);
    await q.waitForTimeout(150); await q.screenshot({ path: out }); await b.close(); srv.close(); return;
  }
  const end = await p.evaluate(() => s.end / 200) + 8;                 // and what comes after the last turn (the end card)
  const [kind, span] = range.includes('@') ? range.split('@') : [null, range];
  const [a, z, step] = span.split(':').map(Number);
  const from = kind ? await p.evaluate(k => s.times(k), kind) : [0];
  if (kind) console.log(kind, 'at', from.map(t => t.toFixed(1)).join(' ') || 'no time');
  const times = [];
  for (const f of from) for (let t = f + a; t <= f + z + 1e-6 && t <= end; t += step) if (!times.length || t > times[times.length - 1]) times.push(t);
  if (kind) times.splice(40);
  const shots = [];
  for (const t of times) {
    await p.evaluate(t => { s.to(Math.round(t * 200)); s.ready(); }, t);
    await p.waitForFunction(() => s.ready());
    await p.evaluate(() => s.draw());
    shots.push([t, await p.evaluate(() => s.state()), (await p.locator('#view').screenshot()).toString('base64')]);
  }
  if (!shots.length) { console.log('nothing to film'); await b.close(); srv.close(); return; }
  const rows = Math.ceil(shots.length / cols);
  const q = await b.newPage({ viewport: { width: cols * W, height: rows * H } });
  await q.setContent(`<body style="margin:0;background:#222;display:grid;grid-template-columns:repeat(${cols},${W}px)">` + shots.map(([t, st, d]) =>
    `<div style="position:relative;height:${H}px"><img src="data:image/png;base64,${d}"><b style="position:absolute;right:3px;bottom:2px;font:12px sans-serif;background:#fff;padding:1px 4px">${t.toFixed(1)}s ${st}</b></div>`).join(''));
  await q.waitForTimeout(200);
  await q.screenshot({ path: out });
  console.log(shots.length, 'frames, run ends at', (end - 8).toFixed(1), 's');
  await b.close(); srv.close();
})();
