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
  // the picture has the run's own shape
  const view = log.split('\n').filter(l => l.includes('"k":"run"')).map(l => JSON.parse(l).view)[+(process.env.RUN || 1) - 1];
  const H = Math.round(411 * scale), W = Math.round(H * view[0] / view[1]);
  const p = await b.newPage({ viewport: { width: W, height: H }, deviceScaleFactor: 1 });
  p.on('pageerror', e => console.log('ERROR', e.message));
  const zones = process.env.ZONES ? '?zones=' + process.env.ZONES : '';
  await p.goto(`http://localhost:${srv.address().port}/${zones}`);
  await p.waitForFunction(() => window.show, null, { timeout: 20000 });
  await p.evaluate(([l, n]) => { window.s = show(l, n); }, [log, (+process.env.RUN || 1) - 1]);
  if (await p.evaluate(() => s.strange)) console.log('WARNING: this run was played on other zones than the present ones, so these pictures do not show what happened (take the zones of its version: ASSETS=)');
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
