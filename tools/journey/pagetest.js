// Checks the browser page (web/index.html) as a person uses it, with real
// touches and keys in a headless Chromium: starting, swiping, a palm on the
// screen, a phone held upright, pausing, turning the phone, the settings and
// the ways out of them, copying the log, the sounds.
//
//   WEB=DIR node tools/journey/pagetest.js [SHOTS_DIR]
//
// WEB is a folder made by build_web.py. Needs Playwright.
const http = require('http'), fs = require('fs'), path = require('path');
const { chromium } = require('playwright');
const dir = process.env.WEB, shots = process.argv[2], ONLY = process.env.ONLY && process.env.ONLY.split(',');      // ONLY=phone,desk: these parts
if (!dir) { console.log('WEB=DIR node pagetest.js [SHOTS_DIR]'); process.exit(2); }
const types = { html: 'text/html', js: 'text/javascript', png: 'image/png', txt: 'text/plain; charset=utf-8' };
const errs = {}, asked = {};              // under /site/: what the server sends instead of a file ([status, how many times]), and how often it was asked
const srv = http.createServer((q, r) => {
  let n = decodeURIComponent(q.url.split('?')[0]).replace(/\/$/, '/index.html');
  const site = n.startsWith('/site/');    // the page as it is published: the build in a folder of its own, whose files never change
  if (site) {
    n = n.slice(5).replace(/^\/build\//, '/'); asked[n] = (asked[n] || 0) + 1;
    if (errs[n] && errs[n][1]-- > 0) { r.writeHead(errs[n][0], { 'cache-control': 'max-age=600' }); return r.end('sorry'); }
  }
  const f = path.join(dir, n);
  if (!fs.existsSync(f)) { r.writeHead(404); return r.end(); }
  r.writeHead(200, { 'content-type': types[f.split('.').pop()] || 'application/octet-stream', ...(site ? { 'cache-control': 'max-age=600' } : {}) });
  if (site && n === '/index.html') return r.end(fs.readFileSync(f, 'utf8').replace('AT = ""', 'AT = "build/"').replace('src="journey.js"', 'src="build/journey.js"'));
  fs.createReadStream(f).pipe(r);
});
let passed = 0, failed = 0;
const expect = (name, want, got) => {
  if (JSON.stringify(want) === JSON.stringify(got)) passed++;
  else { failed++; console.log(`FAIL ${name}: expected ${JSON.stringify(want)}, got ${JSON.stringify(got)}`); }
};
const DIRS = { up: [0, -1], right: [1, 0], down: [0, 1], left: [-1, 0] }, NAMES = ['up', 'right', 'down', 'left'];

/** A page of the game in a window of [w] x [h], with what the tests need.
 *  [before] sees the page before the game is loaded. Its walls only stop
 *  David, or on a slow computer he would fall before the next swipe comes. */
async function open(b, w, h, touch, before = null) {
  const c = await b.newContext({ viewport: { width: w, height: h }, hasTouch: touch, isMobile: touch, deviceScaleFactor: touch ? 2.625 : 1, permissions: ['clipboard-read', 'clipboard-write'] });
  const p = await c.newPage();
  p.setDefaultTimeout(8000);
  p.on('pageerror', e => { failed++; console.log('FAIL page error:', e.message); });
  await p.addInitScript(() => { try { if (localStorage.getItem('journey-set3') === null) localStorage.setItem('journey-set3', 'wall=3'); } catch { } });
  if (before) await before(p);
  else p.on('console', m => { if (m.type() === 'error') { failed++; console.log('FAIL console:', m.text()); } });
  await p.goto(`http://localhost:${srv.address().port}/?seed=3`);
  await p.waitForFunction(() => window.run && window.run.ready(), null, { timeout: 20000 });
  const cdp = await c.newCDPSession(p);
  let t = 0;
  const g = {
    p, c,
    shot: async n => { if (shots) await p.screenshot({ path: path.join(shots, n + '.png') }); },
    /** A touch event that happened [ms] after the one before, however long the computer takes over it. */
    touch: (type, pts, ms = 9) => {
      t = Math.max(t + ms / 1000, type === 'touchStart' ? Date.now() / 1000 : 0);
      return cdp.send('Input.dispatchTouchEvent', { type, touchPoints: pts.map(([id, x, y]) => ({ id, x, y })), timestamp: t });
    },
    /** One quick swipe of [px] pixels toward [d], [held] fingers lying on the glass. */
    swipe: async (d, x, y, px = 70, held = []) => {
      const [dx, dy] = DIRS[d];
      await g.touch('touchStart', [...held, [9, x, y]]);
      for (let i = 1; i <= 7; i++) { await g.touch('touchMove', [...held, [9, x + dx * px * i / 7, y + dy * px * i / 7]]); await p.waitForTimeout(4); }
      await g.touch('touchEnd', [[9, x + dx * px, y + dy * px]]);        // the points of a touchEnd are the ones lifted
      await p.waitForTimeout(40);
    },
    /** A mouse dragged to the right within 80 ms, however long the computer takes over it. */
    drag: async (x, y, to) => {
      const t0 = Date.now() / 1000, m = (type, x, i) => cdp.send('Input.dispatchMouseEvent', { type, x, y, button: 'left', buttons: type === 'mouseReleased' ? 0 : 1, clickCount: 1, timestamp: t0 + i / 100 });
      await m('mousePressed', x, 0); for (let i = 1; i <= 8; i++) await m('mouseMoved', x + (to - x) * i / 8, i); await m('mouseReleased', to, 9);
    },
    turns: async () => (await p.evaluate(() => run.log())).split('\n').filter(l => l.includes('"k":"turn"')).map(l => NAMES[JSON.parse(l).d]),
    now: () => p.evaluate(() => run.peek()[3]),
    /** A tap on a button (a click once touches with their own times were
     *  sent: headless Chromium makes no clicks from taps after those). */
    tap: async s => {
      if (t) await p.click(s);
      else {
        const r = await p.locator(s).boundingBox();
        await p.touchscreen.tap(r.x + r.width / 2, r.y + r.height / 2);
      }
      await p.waitForTimeout(60);
    },
    /** From the menu to the beginning of world [w] (-1: the last one), or to its [room]-th room. */
    jump: async (w, room = 0) => {
      await p.click('#more button:has-text("Jump to a room")');
      await p.waitForTimeout(450);
      const row = p.locator('#knobs .pick').nth(w < 0 ? await p.locator('#knobs .pick').count() + w : w);
      await row.locator('button').nth(room).click();
      await p.waitForFunction(() => document.getElementById('tune').hidden && !document.getElementById('bar').hidden);
    },
    /** The world he is in, 0 .. 4, his notes and the score. */
    where: () => p.evaluate(() => [run.chapters().findIndex(c => run.kept().startsWith(c[0])), run.peek()[2], run.peek()[8]])
  };
  return g;
}
const SHAPE = 33 / 15;

async function phone(b) {
  const g = await open(b, 914, 411, true);
  await g.shot('menu');
  await g.tap('#play');
  await g.p.waitForFunction(() => document.getElementById('menu').hidden && !document.getElementById('bar').hidden);
  expect('the game waits for the first swipe', 0, (await g.turns()).length);
  for (const d of ['right', 'down', 'left', 'up']) { await g.swipe(d, 700, 200); await g.p.waitForTimeout(120); }
  expect('four swipes, four turns', ['right', 'down', 'left', 'up'], await g.turns());
  // a palm lies on the edge of the glass and stays there
  const palm = [[1, 880, 390]];
  await g.touch('touchStart', palm);
  for (const d of ['right', 'down', 'left']) { await g.swipe(d, 650, 200, 70, palm); await g.p.waitForTimeout(120); }
  await g.touch('touchEnd', palm);
  expect('a resting palm changes nothing', ['right', 'down', 'left'], (await g.turns()).slice(4));
  // one long finger that never lifts: right, up
  await g.touch('touchStart', [[1, 600, 250]]);
  for (let i = 1; i <= 8; i++) { await g.touch('touchMove', [[1, 600, 250 - 9 * i]]); await g.p.waitForTimeout(4); }
  await g.p.waitForTimeout(100);
  for (let i = 1; i <= 8; i++) { await g.touch('touchMove', [[1, 600 + 9 * i, 178]], i > 1 ? 9 : 150); await g.p.waitForTimeout(4); }
  await g.touch('touchEnd', []); await g.p.waitForTimeout(60);
  expect('one finger, two turns', ['up', 'right'], (await g.turns()).slice(7));
  await g.shot('play');

  await g.tap('#pause');
  expect('paused', [false, 'Paused'], await g.p.evaluate(() => [document.getElementById('menu').hidden, document.getElementById('title').textContent]));
  const n = await g.now();
  await g.p.waitForTimeout(250);
  expect('nothing moves while paused', n, await g.now());
  await g.shot('paused');
  await g.p.evaluate(() => document.fullscreenElement && document.exitFullscreen());
  await g.p.setViewportSize({ width: 411, height: 914 });         // the phone is turned meanwhile
  await g.p.waitForTimeout(250);
  await g.shot('paused_upright');
  expect('turning the paused phone keeps the run', n, await g.now());
  await g.p.setViewportSize({ width: 914, height: 411 });
  await g.p.waitForTimeout(250);
  await g.tap('#more button:has-text("Copy the test log")');
  const log = await g.p.evaluate(() => navigator.clipboard.readText());
  expect('the log is copied', [true, true], [log.startsWith('{"k":"run"'), log.includes('"k":"stroke"')]);
  await g.tap('#play');
  await g.p.waitForFunction(() => !document.getElementById('bar').hidden);      // it goes back to full screen first
  await g.p.waitForTimeout(200);
  expect('and goes on', true, await g.now() > n);
  // a double tap marks the moment
  let marked = [0, ''];
  for (let n = 0; n < 4 && !marked[0]; n++) {                 // (a busy computer may tap too slowly for a double tap)
    if (n) await g.p.waitForTimeout(700);
    for (let i = 0; i < 2; i++) { await g.touch('touchStart', [[1, 500, 200]], 120); await g.touch('touchEnd', [], 30); }
    await g.p.waitForTimeout(80);
    marked = await g.p.evaluate(() => [run.marks, document.getElementById('say').textContent]);
  }
  expect('a double tap marks, and says so', [1, 'Marked'], marked);
  // the browser takes the touch away (a notification): the finger is gone
  await g.touch('touchStart', [[1, 600, 200]]); await g.touch('touchCancel', []); await g.p.waitForTimeout(30);
  const k = (await g.turns()).length;
  await g.p.evaluate(() => { Object.defineProperty(document, 'hidden', { value: true, configurable: true }); document.dispatchEvent(new Event('visibilitychange')); });
  expect('leaving the page pauses', 'Paused', await g.p.evaluate(() => document.getElementById('title').textContent));
  expect('no turn from a lost touch', k, (await g.turns()).length);
  await g.c.close();
}

async function upright(b) {
  const g = await open(b, 411, 914, true);
  await g.shot('menu_upright');
  await g.tap('#play');
  await g.p.waitForFunction(() => document.getElementById('menu').hidden && !document.getElementById('bar').hidden);
  // the picture lies on its side, its right end down: game right = screen down
  for (const d of ['down', 'left', 'up', 'right']) { await g.swipe(d, 200, 600); await g.p.waitForTimeout(120); }
  expect('swipes follow the turned picture', ['right', 'down', 'left', 'up'], await g.turns());
  await g.shot('play_upright');
  await g.c.close();
}

async function desk(b) {
  for (const [w, h] of [[1280, 720], [1000, 900], [1900, 500]]) {
    const g = await open(b, w, h, false);
    const box = await g.p.locator('#stage').boundingBox();
    expect(`${w}x${h}: the picture fits`, true, box.x >= -1 && box.y >= -1 && box.x + box.width <= w + 1 && box.y + box.height <= h + 1);
    expect(`${w}x${h}: and has the shape it has everywhere`, true, Math.abs(box.width / box.height - SHAPE) < 0.01);
    expect(`${w}x${h}: ... as large as it can`, true, Math.abs(box.width - w) < 2 || Math.abs(box.height - h) < 2);
    await g.p.click('#play');
    await g.p.waitForFunction(() => !document.getElementById('bar').hidden);
    for (const k of ['ArrowRight', 'ArrowDown', 'a', 'w']) { await g.p.keyboard.press(k); await g.p.waitForTimeout(150); }
    expect(`${w}x${h}: keys turn`, ['right', 'down', 'left', 'up'], await g.turns());
    await g.drag(600, 300, 700);
    for (let i = 0; i < 20 && (await g.turns()).pop() !== 'right'; i++) await g.p.waitForTimeout(50);      // a busy computer's frames come late
    expect(`${w}x${h}: a dragged mouse turns`, 'right', (await g.turns()).pop());
    await g.p.keyboard.press('Escape');
    expect(`${w}x${h}: Escape pauses`, 'Paused', await g.p.evaluate(() => document.getElementById('title').textContent));
    await g.p.keyboard.press('Escape');
    expect(`${w}x${h}: and goes on`, true, await g.p.evaluate(() => document.getElementById('menu').hidden));
    await g.shot(`desk_${w}`);
    await g.c.close();
  }
}

/** Windows and moments of an odd kind. */
async function odd(b) {
  const title = g => g.p.evaluate(() => document.getElementById('menu').hidden ? 'playing' : document.getElementById('title').textContent);
  const play = async g => {
    await g.p.click('#play');
    await g.p.waitForFunction(() => !document.getElementById('bar').hidden);
  };
  // a phone in the browser's own bars: longer than the picture, with borders beside it
  const g = await open(b, 844, 280, true);
  await play(g);
  for (const [d, x] of [['right', 40], ['down', 810], ['left', 810]]) { await g.swipe(d, x, 110); await g.p.waitForTimeout(120); }
  expect('swipes beside the picture count', ['right', 'down', 'left'], await g.turns());
  // a thumb lies on the picture, another finger pauses
  const r = await g.p.locator('#pause').boundingBox(), two = [2, r.x + r.width / 2, r.y + r.height / 2];
  await g.touch('touchStart', [[1, 300, 150]]); await g.touch('touchStart', [[1, 300, 150], two]); await g.touch('touchEnd', [two]);
  await g.p.waitForTimeout(60);
  expect('a second finger pauses', 'Paused', await title(g));
  await g.c.close();

  // a pane taller than wide on a computer: nobody turns a monitor
  const d = await open(b, 720, 860, false);
  const box = await d.p.locator('#stage').boundingBox();
  expect('the picture stands upright on a computer', [720, 327], [box.width, box.height].map(Math.round));
  await play(d);
  await d.p.keyboard.down('Escape');
  for (let i = 0; i < 3; i++) { await d.p.waitForTimeout(40); await d.p.keyboard.down('Escape'); }      // held: the key repeats
  await d.p.keyboard.up('Escape');
  expect('Escape held only pauses', 'Paused', await title(d));
  await d.p.keyboard.press('Escape');
  await d.p.waitForTimeout(700);
  expect('(it goes on)', 'playing', await title(d));
  await d.p.evaluate(() => dispatchEvent(new Event('blur')));
  expect('somewhere else is clicked: it pauses', 'Paused', await title(d));
  // Space: pause and go on, and nothing else
  await d.p.keyboard.press('Space'); await d.p.waitForTimeout(700);
  expect('Space goes on', 'playing', await title(d));
  await d.p.keyboard.press('Space');
  expect('... and pauses', 'Paused', await title(d));
  // the rules, in the panel: the game follows at once
  await d.p.click('#more button:has-text("Camera and rules")'); await d.p.waitForTimeout(450);
  await d.p.locator('#knob-bank').fill('9');
  await d.p.click('#tune button:has-text("Deadly")');
  expect('what is changed counts at once', true, await d.p.evaluate(() => run.log().split('\n').pop().includes('wall=2') && run.log().split('\n').pop().includes('bank=9')));
  await d.p.click('#done');
  await d.p.waitForTimeout(300);
  expect('Go on, from the panel', ['playing', true], [await title(d), await d.p.evaluate(() => document.getElementById('tune').hidden)]);
  // a look at a later world does not count as progress
  await d.p.keyboard.press('Space');
  await d.jump(-1);
  expect('a jump to the last world leads there, with some notes and score', [4, 5, 20], await d.where());
  await d.p.waitForTimeout(1500);
  expect('... and is no progress', null, await d.p.evaluate(() => localStorage.getItem('journey-kept')));
  await d.p.reload();
  await d.p.waitForFunction(() => window.run && !document.getElementById('play').disabled);
  expect('what was changed is remembered', 'wall=2 bank=9', await d.p.evaluate(() => localStorage.getItem('journey-set3')));
  await d.p.keyboard.press('Space');
  await d.p.waitForFunction(() => !document.getElementById('bar').hidden);
  expect('Space starts, with those settings', true, await d.p.evaluate(() => run.log().split('\n')[0].includes('wall=2 ') && run.log().includes('bank=9')));
  await d.p.keyboard.press('Escape');
  await d.p.click('#more button:has-text("Camera and rules")');
  await d.p.click('#tune button:has-text("As it was")');
  await d.p.click('#done');
  await d.p.waitForTimeout(300);
  expect('and all is as it was', ['', 'playing'], [await d.p.evaluate(() => localStorage.getItem('journey-set3')), await title(d)]);
  await d.p.keyboard.press('Escape');
  await d.p.keyboard.press('Escape');
  await d.p.waitForFunction(() => !document.getElementById('bar').hidden);
  // before he has set off a long wait for scenery just ends, later it ends in the pause: who has waited looks elsewhere by now
  const hang = async () => {
    await d.p.evaluate(() => { run.ready = () => false; });
    const told = await d.p.waitForFunction(() => document.getElementById('say').textContent === 'Loading' && !document.getElementById('say').hidden, null, { timeout: 4000 }).then(() => true, () => false);
    await d.p.evaluate(() => { delete run.ready; }); await d.p.waitForTimeout(200);
    return [told, await title(d), await d.p.evaluate(() => document.getElementById('say').hidden)];
  };
  await d.p.keyboard.press('ArrowDown');
  expect('waiting for scenery is told, and he rests after it', [true, 'Paused', true], await hang());
  await d.p.click('#more button:has-text("New game")'); await d.p.waitForTimeout(500);
  expect('... but not before he has set off', [true, 'playing', true], await hang());
  await d.c.close();

  // three long runs kept from before: of what is copied, the oldest strokes stay out
  const old = i => [`{"k":"run","seed":${i}}`, ...Array(300).fill(`{"k":"turn","n":${i}}`), ...Array(1500).fill(`{"k":"stroke","r":${i},"p":"${'1,'.repeat(75)}"}`)].join('\n');
  const c = await open(b, 914, 411, false, p => p.addInitScript(l => { localStorage.setItem('journey-log', l); }, [1, 2, 3].map(old).join('\n')));
  await c.p.click('#more button:has-text("Copy the test log")');
  const copy = await c.p.evaluate(() => navigator.clipboard.readText()), has = s => copy.split(s).length - 1;
  expect('a long log is cut to what can be pasted, the newest run whole', [true, 3, 900, 0, 1500],
    [copy.length <= 4e5, has('"k":"run"'), has('"k":"turn"'), has('"k":"stroke","r":1,'), has('"k":"stroke","r":3,')]);
  await c.c.close();

  // the network fails for a moment; the frame has no size at first
  let lost = 0;
  const n = await open(b, 914, 411, false, async p => {
    await p.route('**/palace_1.png*', route => lost++ ? route.continue() : route.abort());
    await p.addInitScript(() => { for (const k of ['innerWidth', 'innerHeight']) { const f = Object.getOwnPropertyDescriptor(window, k).get; Object.defineProperty(window, k, { configurable: true, get: () => window.shown ? f.call(window) : 0 }); } setTimeout(() => { window.shown = true; dispatchEvent(new Event('resize')); }, 900); });
  });
  await n.p.waitForTimeout(200);
  expect('a picture that failed to load is asked for again', true, lost > 1);
  expect('a frame shown late gets its picture', [904, 411], await n.p.locator('#stage').boundingBox().then(b => [b.width, b.height].map(Math.round)));
  await n.c.close();
  // all the scenery comes beside the game: then the network may fail for good
  const o = await open(b, 914, 411, false);
  const came = await o.p.waitForFunction(() => performance.getEntriesByType('resource').filter(e => /_\d+\.png/.test(e.name) && e.responseEnd > 0).length >= run.scenery().length, null, { timeout: 8000 }).then(() => true, () => false);
  await o.p.waitForTimeout(200); await o.c.setOffline(true);
  await o.jump(-1);
  const plays = await o.p.waitForFunction(() => run.ready() && !document.getElementById('bar').hidden, null, { timeout: 4000 }).then(() => true, () => false);
  expect('without network, he still gets to the last world', [true, true], [came, plays]);
  await o.c.close();
  const f = await b.newPage();
  await f.route('**/sky.txt*', route => route.fulfill({ status: 503, body: 'busy' }));
  await f.goto(`http://localhost:${srv.address().port}/`);
  await f.waitForFunction(() => !document.getElementById('play').disabled);
  expect('a file that is missing is told', 'Loading failed. Try again', await f.textContent('#play'));
  await f.close();
}

/** What goes on around a phone's game: Back, turning, other apps, a thumb that rests on the glass, and all of it while things still load. */
async function around(b) {
  const refuse = p => p.addInitScript(() => { Element.prototype.requestFullscreen = () => Promise.reject(new Error('refused')); });
  const where = p => p.evaluate(() => ['menu', 'tune', 'bar'].filter(id => !document.getElementById(id).hidden).join() + ' ' + document.getElementById('title').textContent);
  const inside = p => p.evaluate(() => { const r = document.getElementById('play').getBoundingClientRect(); return r.left >= 0 && r.top >= 0 && r.right <= innerWidth && r.bottom <= innerHeight; });
  // no full screen: Back pauses instead of leaving, and leaves from the pause
  const g = await open(b, 412, 915, true, async p => { await refuse(p); await p.goto('about:blank'); }), p = g.p;
  await p.tap('#play'); await p.waitForFunction(() => !document.getElementById('bar').hidden);
  // turned, now or later: the run goes on, and its picture fills the glass as well as it can
  const fits = (w, h) => p.evaluate(([w, h, k]) => { const r = document.getElementById('stage').getBoundingClientRect(), a = Math.max(r.width, r.height), b = Math.min(r.width, r.height); return Math.abs(a / b - k) < 0.02 && (Math.abs(r.width - w) < 2 || Math.abs(r.height - h) < 2); }, [w, h, SHAPE]);
  await p.setViewportSize({ width: 800, height: 360 }); await p.waitForTimeout(300);
  expect('turned before he sets off: the picture fits', [true, 'bar', 1], [await fits(800, 360), ...await p.evaluate(() => [['menu', 'tune', 'bar'].filter(id => !document.getElementById(id).hidden).join(), run.log().split('"k":"run"').length - 1])]);
  await p.waitForTimeout(300);
  await g.swipe('up', 400, 200); await p.waitForTimeout(100);
  await p.setViewportSize({ width: 360, height: 800 }); await p.waitForTimeout(300); const stood = await fits(360, 800); await p.setViewportSize({ width: 900, height: 360 }); await p.waitForTimeout(300);
  expect('turned later, the run goes on', [true, true, true], [await p.evaluate(() => run.log().includes('"k":"turn"')), stood, await fits(900, 360)]);
  await p.evaluate(() => history.back()); await p.waitForTimeout(300);
  expect('Back in the game pauses it', 'menu Paused', await where(p));
  await p.click('#play'); await p.waitForTimeout(500); await p.click('#pause'); await p.waitForTimeout(500);
  await p.click('#play'); await p.waitForTimeout(500); await p.evaluate(() => history.back()); await p.waitForTimeout(300);
  expect('... also after a pause by the button', 'menu Paused', await where(p));
  await p.click('#more button:has-text("Camera and rules")'); await p.waitForTimeout(60); await p.click('#close'); await p.click('#more button:has-text("Camera and rules")'); await p.waitForTimeout(400);
  expect('settings opened again at once stay open', 'tune', (await where(p)).split(' ')[0]);
  await p.evaluate(() => history.back()); await p.waitForTimeout(300);
  expect('... and Back closes them', 'menu Paused', await where(p));
  await p.goBack().catch(() => {}); await p.waitForTimeout(200);
  expect('Back from the pause leaves the page', 'about:blank', p.url());
  await g.c.close();
  // to another app while the game waits for the full screen
  const a = await open(b, 915, 412, true);
  await a.p.evaluate(() => { document.getElementById('play').click(); Object.defineProperty(document, 'hidden', { configurable: true, get: () => true }); document.dispatchEvent(new Event('visibilitychange')); });
  await a.p.waitForTimeout(1200);
  expect('away before the game had begun: it waits', 'menu Paused', await where(a.p));
  await a.c.close();
  // one thumb rests on the glass, the other one taps
  for (const [w, h] of [[915, 412], [412, 915]]) {
    const t = await open(b, w, h, true), q = t.p, up = h > w;
    const mid = async s => { const r = await q.locator(s).boundingBox(); return [r.x + r.width / 2, r.y + r.height / 2]; };
    const rest = [1, ...(up ? [200, 50] : [50, 200])], tap = async s => { const at = await mid(s); await t.touch('touchStart', [rest, [2, ...at]]); await t.touch('touchEnd', [[2, ...at]], 60); await q.waitForTimeout(900); };
    await t.touch('touchStart', [rest]);
    const seen = []; for (const s of ['#play', '#pause', '#more button:has-text("Camera and rules")', '#knobs button:has-text("door")', '#close', '#more button:has-text("Camera and rules")', '#done']) { await tap(s); seen.push((await where(q)).split(' ')[0]); }
    expect(`${w}x${h}: every button heeds the second finger`, ['bar', 'menu', 'tune', 'tune', 'menu', 'tune', 'bar'], seen);
    expect(`${w}x${h}: ... once`, 'wall=3 again=1', await q.evaluate(() => localStorage.getItem('journey-set3').split(' ').sort().reverse().join(' ')));
    await t.c.close();
  }
  for (const [w, h] of [[915, 412], [412, 915]]) {
    const t = await open(b, w, h, true), q = t.p, up = h > w, how = `${w}x${h}`;
    const mid = async s => { const r = await q.locator(s).boundingBox(); return [r.x + r.width / 2, r.y + r.height / 2]; };
    const tap = async (s, ms, held = []) => { const at = await mid(s); await t.touch('touchStart', [...held, [2, ...at]]); await t.touch('touchEnd', [[2, ...at]], 60); await q.waitForTimeout(ms); };
    // the thumb that steers stays on the glass, while the other one pauses and opens the settings: lifting it closes nothing
    const rest = [1, ...(up ? [200, 60] : [60, 200])];
    await tap('#play', 900); await t.touch('touchStart', [rest]); await tap('#pause', 500, [rest]); await tap('#more button:has-text("Camera and rules")', 500, [rest]);
    await t.touch('touchEnd', [rest]); await q.waitForTimeout(200);
    expect(`${how}: a thumb lifted from the picture closes nothing`, 'tune Paused', await where(q));
    // right after a flick through the settings the browser hears no tap, but the ways out do
    const seen = [];
    for (const s of ['#close', '#done']) for (const ms of [40, 150, 350]) {
      if ((await where(q)).startsWith('bar')) await tap('#pause', 500);
      if ((await where(q)).startsWith('menu')) await tap('#more button:has-text("Camera and rules")', 500);
      const [x, y] = await mid('#knobs'), to = i => [[5, x + (up ? 15 * i : 0), y - (up ? 0 : 15 * i)]];
      await t.touch('touchStart', to(0)); for (let i = 1; i <= 6; i++) await t.touch('touchMove', to(i)); await t.touch('touchEnd', to(6));
      await q.waitForTimeout(ms); await tap(s, s === '#done' ? 900 : 200); seen.push((await where(q)).split(' ')[0]);
    }
    expect(`${how}: right after a flick the cross and Go on answer`, ['menu', 'menu', 'menu', 'bar', 'bar', 'bar'], seen);
    await t.c.close();
  }
  // Go on, and at once a swipe from the very same place: it steers
  for (const [w, h] of [[915, 412], [412, 915]]) {
    const t = await open(b, w, h, true, refuse), q = t.p, seen = [];
    const mid = async s => { const r = await q.locator(s).boundingBox(); return [r.x + r.width / 2, r.y + r.height / 2]; };
    const tap = async (s, ms) => { const at = await mid(s); await t.touch('touchStart', [[2, ...at]]); await t.touch('touchEnd', [[2, ...at]], 60); await q.waitForTimeout(ms); return at; };
    await tap('#play', 500);
    // (which way he is to turn, on the glass: the picture may lie on its side)
    for (const [ms, d] of h > w ? [[30, 'right'], [90, 'down'], [160, 'left']] : [[30, 'down'], [90, 'left'], [160, 'up']]) {
      await tap('#pause', 500); const n = (await t.turns()).length; const at = await tap('#play', ms); await t.swipe(d, ...at); await q.waitForTimeout(80); seen.push((await t.turns()).length > n);
    }
    expect(`${w}x${h}: a swipe right after Go on steers`, [true, true, true], seen);
    await t.c.close();
  }
  // keys in the settings press what has the focus; held down, Enter does not run through what comes up
  const y = await open(b, 1280, 720, false), key = k => y.p.keyboard.press(k), focus = () => y.p.evaluate(() => (document.activeElement.textContent || document.activeElement.id).trim());
  await y.p.click('#play'); await y.p.waitForTimeout(500); await key('Space'); await y.p.waitForTimeout(450);
  await y.p.focus('#more button:has-text("Camera and rules")'); for (let i = 0; i < 4; i++) await y.p.keyboard.down('Enter'); await y.p.keyboard.up('Enter'); await y.p.waitForTimeout(100);
  expect('Enter, held down, opens the settings and no more', 'tune Paused', await where(y.p));
  // the cross, the slider, two times No and Yes, and the two ways back after a fall
  for (let i = 0; i < 8; i++) await key('Tab');
  const door = await focus(); await key('Space');
  expect('Space chooses what the keyboard has gone to, and stays there', ["The room's door", true, "The room's door", 'tune Paused'], [door, await y.p.evaluate(() => localStorage.getItem('journey-set3').includes('again=1')), await focus(), await where(y.p)]);
  for (let i = 0; i < 7; i++) await key('Shift+Tab');
  await key('Space'); await y.p.waitForTimeout(100);
  expect('... and on the cross it leads to the menu', 'menu Paused', await where(y.p));
  await y.p.click('#more button:has-text("Camera and rules")'); await y.p.waitForTimeout(450); await y.p.click('#knobs button:has-text("door")'); await key('Space'); await y.p.waitForTimeout(500);
  expect('after a click with the mouse it goes on with the game', 'bar Paused', await where(y.p));
  await y.c.close();
  // turned while it loads, and after that has failed
  for (const fails of [false, true]) {
    const c = await b.newContext({ viewport: { width: 412, height: 787 }, hasTouch: true, isMobile: true }), l = await c.newPage(); l.setDefaultTimeout(8000);
    let on = () => {}; const held = new Promise(k => { on = k; });
    await l.route('**/sky.txt*', async r => { await held; fails ? r.fulfill({ status: 404, body: '' }) : r.continue(); });
    await l.goto(`http://localhost:${srv.address().port}/`);
    const first = await inside(l); await l.setViewportSize({ width: 787, height: 350 }); await l.waitForTimeout(150); const second = await inside(l);
    on(); await l.waitForFunction(() => !document.getElementById('play').disabled); await l.setViewportSize({ width: 412, height: 787 }); await l.waitForTimeout(250);
    expect(`turned while loading${fails ? ', which fails' : ''}: the button stays in sight`, [true, true, true, fails ? 'Loading failed. Try again' : 'Play'], [first, second, await inside(l), await l.textContent('#play')]);
    await c.close();
  }
  // copying is refused: the box to copy from by hand is one, in sight, and may be held
  const k = await open(b, 740, 300, true, p => p.addInitScript(() => { localStorage.setItem('journey-log', '{"k":"run"}'); navigator.clipboard.writeText = () => Promise.reject(new Error('no')); document.execCommand = () => false; }));
  for (let i = 0; i < 2; i++) { await k.p.locator('#more button:has-text("Copy the test log")').click(); await k.p.waitForTimeout(150); }
  expect('no copying: one box, in sight, that can be held', [1, true, true], await k.p.evaluate(() => { const l = document.querySelectorAll('textarea'), r = l[0].getBoundingClientRect(), e = document.elementFromPoint(r.x + r.width / 2, r.y + r.height / 2);
    return [l.length, e === l[0], l[0].dispatchEvent(new MouseEvent('contextmenu', { bubbles: true, cancelable: true }))]; }));
  expect('the menu tells the version', true, await k.p.evaluate(() => { const v = VERSION.split('.'); return document.getElementById('more').textContent.includes(v[v.length - 1]); }));
  await k.c.close();
}

/** The site has a newer version than the page: the first menu takes it, a game doesn't. */
async function newer(b) {
  const old = fs.readFileSync(path.join(dir, 'index.html'), 'utf8'), body = old.replace(/const VERSION = "(.*?)"/, 'const VERSION = "$1x"');
  // [stale]: whatever is asked for the page itself, an old one comes from some cache
  const visit = async (stale, act) => {
    const c = await b.newContext({ viewport: { width: 914, height: 411 } }), p = await c.newPage(); p.setDefaultTimeout(8000);
    let on = false, loads = 0; p.on('load', () => loads++);
    await p.route(u => u.pathname === '/', r => r.fulfill({ contentType: 'text/html', body: on && !(stale && r.request().isNavigationRequest()) ? body : old }));
    const ready = () => p.waitForFunction(() => window.run && !document.getElementById('play').disabled);
    const back = () => p.evaluate(() => { document.dispatchEvent(new Event('visibilitychange')); });
    await p.goto(`http://localhost:${srv.address().port}/`); await ready(); await p.waitForTimeout(300);
    const r = [loads]; on = true;
    await act(p, back); await p.waitForTimeout(700); await ready(); r.push(loads, (await p.evaluate(() => VERSION)).endsWith('x'));
    await back(); await p.waitForTimeout(500); r.push(loads);
    await c.close(); return r;
  };
  expect('a new version is there when the player returns to the first menu: it is taken, once', [1, 2, true, 2], await visit(false, (p, back) => back()));
  expect('... and an old page from a cache makes no endless loading', [1, 2, false, 2], await visit(true, (p, back) => back()));
  expect('a paused game goes on in its version', [1, 1, false, 1], await visit(false, async (p, back) => {
    await p.click('#play'); await p.waitForFunction(() => !document.getElementById('bar').hidden); await p.keyboard.press('Space'); await back();
  }));
}

/** The settings on a phone, with fingers only: they scroll, the sliders slide,
 *  and the way out is always in sight, however the phone is held. */
async function settings(b, w, h) {
  const g = await open(b, w, h, true), p = g.p, upright = h > w, how = `${w}x${h}`;
  const cdp = await g.c.newCDPSession(p);
  /** A finger drawn over the glass, by [dx], [dy] as the player sees the picture. */
  const draw = async (x, y, dx, dy) => {
    const [gx, gy] = upright ? [-dy, dx] : [dx, dy], ev = (type, pts) => cdp.send('Input.dispatchTouchEvent', { type, touchPoints: pts });
    await ev('touchStart', [{ x, y }]);
    for (let i = 1; i <= 12; i++) { await ev('touchMove', [{ x: x + gx * i / 12, y: y + gy * i / 12 }]); await p.waitForTimeout(12); }
    await p.waitForTimeout(80); await ev('touchEnd', []); await p.waitForTimeout(150);
  };
  const middle = async s => { const r = await p.locator(s).boundingBox(); return [r.x + r.width / 2, r.y + r.height / 2]; };
  const seen = () => p.evaluate(() => ['done', 'close'].map(id => {
    const e = document.getElementById(id), r = e.getBoundingClientRect(), at = document.elementFromPoint(r.x + r.width / 2, r.y + r.height / 2);
    return r.x >= 0 && r.y >= 0 && r.right <= innerWidth && r.bottom <= innerHeight && e.contains(at);
  }));
  const where = () => p.evaluate(() => ['menu', 'tune', 'bar'].filter(id => !document.getElementById(id).hidden).join());
  const enter = async () => { await p.tap('#more button:has-text("Camera and rules")'); await p.waitForTimeout(100); };
  const top = () => p.evaluate(() => { const k = document.getElementById('knobs'); return [k.scrollTop, k.scrollHeight - k.clientHeight].map(Math.round); });
  await p.tap('#play'); await p.waitForFunction(() => !document.getElementById('bar').hidden);
  await p.tap('#pause'); await enter();
  expect(`${how}: the ways out are in sight`, [true, true], await seen());
  // a slider: along itself it moves, across it the list scrolls
  const v = () => p.evaluate(() => +document.getElementById('knob-time').value), v0 = await v();
  const r = await p.locator('#knob-time').boundingBox();
  const thumb = await p.evaluate(() => { const e = document.getElementById('knob-time'); return (e.value - e.min) / (e.max - e.min); });
  const on = upright ? [r.x + r.width / 2, r.y + 8 + (r.height - 16) * thumb] : [r.x + 8 + (r.width - 16) * thumb, r.y + r.height / 2];
  await draw(...on, 90, 0);
  expect(`${how}: a slider follows the finger, and the list stays`, [true, 0], [await v() > v0, (await top())[0]]);
  const v1 = await v();
  await draw(...on, 0, -90);
  expect(`${how}: across it, the list scrolls and the slider stays`, [true, v1], [(await top())[0] > 30, await v()]);
  for (let i = 0; i < 9; i++) await draw(...await middle('#knobs'), 0, -130);
  const [at, end] = await top();
  expect(`${how}: it scrolls to its end`, true, end > 0 && Math.abs(at - end) <= 1);
  expect(`${how}: there too the ways out are in sight`, [true, true], await seen());
  // flicked to its end the list rests, and the next tap counts
  const flick = async dy => { const [x, y] = await middle('#knobs'), [gx, gy] = upright ? [-dy, 0] : [0, dy], ev = (type, pts) => cdp.send('Input.dispatchTouchEvent', { type, touchPoints: pts });
    await ev('touchStart', [{ x, y }]); for (let i = 1; i <= 6; i++) { await ev('touchMove', [{ x: x + gx * i / 6, y: y + gy * i / 6 }]); await p.waitForTimeout(8); } await ev('touchEnd', []); };
  const kept = () => p.evaluate(() => localStorage.getItem('journey-set3')), touch = async (x, y) => { await p.touchscreen.tap(x, y); await p.waitForTimeout(60); };
  await flick(-120); await p.waitForTimeout(350);
  const many = '#knobs button:has-text("As it was")', w0 = await kept();
  await touch(...await middle(many));
  expect(`${how}: at the end of the list the first tap counts`, true, await kept() !== w0);
  await p.locator('#knobs button:has-text("Deadly")').scrollIntoViewIfNeeded(); await p.waitForTimeout(200);
  await p.tap('#knobs button:has-text("Deadly")');
  expect(`${how}: a tap on a choice makes it`, true, (await kept()).includes('wall=2'));
  if (shots) await p.screenshot({ path: path.join(shots, `settings_${how}.png`) });
  // each way out
  await p.tap('#close'); await p.waitForTimeout(150);
  expect(`${how}: the cross leads to the menu`, 'menu', await where());
  await enter();
  await p.touchscreen.tap(...(upright ? [w / 2, 60] : [60, h / 2])); await p.waitForTimeout(200);
  expect(`${how}: so does a tap on the picture`, 'menu', await where());
  await enter();
  await p.evaluate(() => { document.fullscreenElement ? document.exitFullscreen() : history.back(); }); await p.waitForTimeout(400);
  expect(`${how}: and so does the phone's Back`, 'menu', await where());
  expect(`${how}: the game still rests`, 'Paused', await p.textContent('#title'));
  await enter(); await p.tap('#done'); await p.waitForTimeout(1200);
  expect(`${how}: Go on goes on`, 'bar', await where());
  // a double tap: its second half does nothing on the screen that the first has brought up
  await p.tap('#pause'); await p.waitForTimeout(500); await enter(); await p.waitForTimeout(500);
  const twice = async (x, y) => { await p.touchscreen.tap(x, y); await p.waitForTimeout(110); await p.touchscreen.tap(x, y); await p.waitForTimeout(900); };
  const under = await p.evaluate(() => { const t = document.getElementById('tune'), m = document.getElementById('menu'); t.style.visibility = 'hidden'; m.hidden = false;   // a menu button that will come up beside the panel
    const l = t.getBoundingClientRect(), b = [...m.querySelectorAll('button')].map(b => b.getBoundingClientRect()).find(r => innerHeight > innerWidth ? r.bottom < l.top - 4 : r.right < l.left - 4); t.style.visibility = ''; m.hidden = true; return b ? [b.x + b.width / 2, b.y + b.height / 2] : null; });
  if (under) { await twice(...under); expect(`${how}: a double tap on the picture only closes the settings`, ['menu', 'Paused'], [await where(), await p.textContent('#title')]); await enter(); await p.waitForTimeout(500); }
  await twice(...await middle('#done'));
  expect(`${how}: a double tap on Go on goes on, and presses neither pause nor sound`, ['bar', null], [await where(), await p.evaluate(() => localStorage.getItem('journey-mute'))]);
  // before the first game
  await p.reload(); await p.waitForFunction(() => window.run && window.run.ready() && !document.getElementById('play').disabled, null, { timeout: 20000 });
  await enter(); await p.tap('#done'); await p.waitForTimeout(150);
  expect(`${how}: Done leads back to the first menu`, ['menu', "David's escape"], [await where(), await p.textContent('#title')]);
  // a tap that stops a rolling list does nothing else, wherever it comes down (these touches have times of their own: a slow computer would make slow flicks)
  await p.click('#more button:has-text("Camera and rules")');
  const w1 = await kept(), [mx, my] = await middle('#knobs'); let rolled = 0;
  for (let n = 0; n < 5; n++) {
    await p.evaluate(() => { const l = document.getElementById('knobs'), k = document.getElementById('knob-grace'); l.scrollTop = Math.max(0, k.offsetTop - 90); }); await p.waitForTimeout(250);
    const to = i => [[5, mx + (upright ? 9 * i : 0), my - (upright ? 0 : 9 * i)]];
    await g.touch('touchStart', to(0)); for (let i = 1; i <= 6; i++) await g.touch('touchMove', to(i)); await g.touch('touchEnd', to(6));
    const [moving, sx, sy] = await p.evaluate(up => new Promise(k => {
      const l = document.getElementById('knobs'), a = l.scrollTop, box = l.getBoundingClientRect();
      setTimeout(() => {                                  // near the far end of a slider that is well in sight
        const r = [...l.querySelectorAll('input')].map(i => i.getBoundingClientRect()).find(r => up ? r.left > box.left + 20 && r.right < box.right - 40 : r.bottom < box.bottom - 20 && r.top > box.top + 40);
        k([l.scrollTop !== a, ...(!r ? [0, 0] : up ? [r.x + r.width / 2, r.y + r.height * 0.9] : [r.x + r.width * 0.9, r.y + r.height / 2])]);
      }, 60);
    }), upright);
    if (!moving || !sx) continue;
    rolled++;
    await g.touch('touchStart', [[6, sx, sy]]); await g.touch('touchEnd', [[6, sx, sy]], 60); await p.waitForTimeout(40);
  }
  expect(`${how}: a tap that stops the rolling list changes nothing`, [true, w1], [rolled > 2, await kept()]);
  await g.c.close();
}

/** A first swipe the way David faces; and the recordings outlive a reload. */
async function again(b) {
  const g = await open(b, 914, 411, true);
  await g.tap('#play');
  await g.p.waitForFunction(() => !document.getElementById('bar').hidden);
  const y = () => g.p.evaluate(() => run.peek()[1]);
  const y0 = await y();
  await g.p.waitForTimeout(150);
  expect('he stands until the first swipe', y0, await y());
  await g.swipe('up', 700, 200); await g.p.waitForTimeout(250);
  expect('a first swipe up sets him off', true, await y() < y0 - 0.5);
  await g.tap('#pause');
  await g.tap('#more button:has-text("New game")');                      // a second run
  await g.swipe('right', 700, 200); await g.p.waitForTimeout(100);
  await g.tap('#pause');
  await g.p.reload();
  await g.p.waitForFunction(() => window.run && window.run.ready(), null, { timeout: 20000 });
  await g.p.click('#more button:has-text("Copy the test log")');
  const log = (await g.p.evaluate(() => navigator.clipboard.readText())).split('\n');
  expect('after a reload the runs are still there', [2, 1], ['"k":"run"', '"k":"end"'].map(k => log.filter(l => l.includes(k)).length));
  await g.c.close();
}

/** Where he has got to is kept, with his notes and his score, and "Continue" leads there. */
async function places(b) {
  const with_ = kept => p => p.addInitScript(k => { for (const [n, v] of Object.entries(k)) if (localStorage.getItem(n) === null) localStorage.setItem(n, v); }, kept);
  for (const [kept, at] of [[{}, null], [{ 'journey-place': 'sea:0', 'journey-lamp': '10' }, null], [{ 'journey-kept': 'desert:0 n=3 s=12 t=1.2' }, [2, 3, 12]], [{ 'journey-kept': 'sky:0 n=2 s=40 t= z=0' }, [4, 2, 40]]]) {
    const g = await open(b, 914, 411, false, with_(kept)), more = await g.p.textContent('#more');
    expect(`kept ${JSON.stringify(kept)}: the first button`, [at ? 'Continue' : 'Play', !!at], [await g.p.textContent('#play'), more.includes('New game')]);
    await g.p.click('#play');
    await g.p.waitForFunction(() => !document.getElementById('bar').hidden);
    if (at) expect('... leads there, with his notes and his score', at, await g.where());
    await g.c.close();
  }
  // in the middle of a world: in the room where he was, or behind the last one he had solved
  for (const place of ['room:palace/doormats', 'past:desert/valley']) {
    const g = await open(b, 914, 411, false, with_({ 'journey-kept': place + ' n=4 s=9 t=' }));
    await g.p.click('#play'); await g.p.waitForFunction(() => !document.getElementById('bar').hidden);
    expect(`kept at ${place}: he goes on there, and time waits for his first swipe`, [place + ' n=4 s=9 t=', true], [(await g.p.evaluate(() => run.kept())).split(' z=')[0], await g.p.evaluate(() => run.peek()[3] < 5)]);
    await g.p.waitForTimeout(700); await g.p.keyboard.press('ArrowRight'); await g.p.waitForTimeout(600);
    expect('... and then goes on', true, await g.p.evaluate(() => run.peek()[3] > 20));
    await g.c.close();
  }
  // what a run has come to is written down while it goes on, and a new one takes its place only when it has got somewhere
  const g = await open(b, 914, 411, false, with_({ 'journey-kept': 'gardens:0 n=4 s=9 t=' })), kept = () => g.p.evaluate(() => localStorage.getItem('journey-kept'));
  await g.p.click('#play'); await g.p.waitForTimeout(1500);
  expect('going on, it is kept with what it is now', true, /^gardens:0 n=4 s=9 t= z=\w+ p=0 f=0 h=0$/.test(await kept()));
  await g.p.keyboard.press('Space'); await g.p.click('#more button:has-text("New game")'); await g.p.waitForTimeout(1500); await g.p.keyboard.press('Space');
  expect('a new game does not wipe it out at once', true, (await kept()).startsWith('gardens:0 n=4 s=9'));
  // begun by mistake: there is a way back, also from a room that was only tried
  await g.p.click('#more button:has-text("Back to my game")'); await g.p.waitForTimeout(300);
  expect('... and leads back to it from the pause', [1, 4, 9], await g.where());
  await g.p.keyboard.press('Space'); await g.p.click('#more button:has-text("Jump to a room")'); await g.p.click('#knobs button:has-text("3")'); await g.p.waitForTimeout(300);
  await g.p.keyboard.press('Space');
  expect('... as it does from a room he only tries', [true, false], await g.p.evaluate(() => ['Back to my game', 'New game'].map(t => document.getElementById('more').textContent.includes(t))));
  await g.p.waitForTimeout(400); await g.p.click('#more button:has-text("Back to my game")'); await g.p.waitForTimeout(300);       // (a menu that has just come up hears nothing yet)
  expect('... with all he had', [1, 4, 9], await g.where());
  await g.c.close();
  // the last fall: without notes and without score, into a wall that is deadly
  const o = await open(b, 914, 411, false, p => p.addInitScript(() => { if (localStorage.getItem('journey-kept') === null) { localStorage.setItem('journey-kept', 'gardens:0 n=0 s=0 t='); localStorage.setItem('journey-set3', 'wall=2 grace=0 spears=0 look=0'); } }));
  await o.p.click('#play'); await o.p.waitForFunction(() => !document.getElementById('bar').hidden);
  for (let i = 0; i < 40 && await o.p.evaluate(() => run.over) < 0; i++) { await o.p.keyboard.press(['ArrowUp', 'ArrowRight'][i % 2]); await o.p.waitForTimeout(250); }
  await o.shot('over');
  expect('the game can be over', true, await o.p.evaluate(() => run.over >= 0));
  await o.p.keyboard.press('ArrowUp'); await o.p.waitForTimeout(100);
  expect('... a key pressed at once starts nothing', true, await o.p.evaluate(() => run.over >= 0 || run.over === -1 && run.peek()[3] > 100));
  await o.p.waitForTimeout(1500); await o.p.mouse.click(400, 200); await o.p.waitForTimeout(300);
  expect('... then a touch leads to the first menu, for he had come to the gardens', [true, 'menu', ''], [await o.p.evaluate(() => run.over < 0 && run.peek()[3] < 200), await o.p.evaluate(() => ['menu', 'tune', 'bar'].filter(id => !document.getElementById(id).hidden).join()), await o.p.evaluate(() => localStorage.getItem('journey-kept'))]);
  const from = o.p.locator('#more button:has-text("From ")');
  expect('... where a new game can begin', ['Play', 1], [await o.p.textContent('#play'), await from.count()]);
  await from.click(); await o.p.waitForFunction(() => !document.getElementById('bar').hidden);
  expect('... in the gardens, too, with five notes and the score one begins with', [1, 5, 20], await o.where());
  await o.c.close();
}

/** Open twice: what is played in the newer tab is not wiped out by the older one. And a long log keeps its beginning. */
async function tabs(b) {
  const c = await b.newContext({ viewport: { width: 914, height: 411 } });
  await c.addInitScript(() => { if (localStorage.getItem('journey-kept') === null) { localStorage.setItem('journey-kept', 'palace:0 n=5 s=0 t='); localStorage.setItem('journey-set3', 'wall=3'); } });
  const at = async () => { const p = await c.newPage(); p.setDefaultTimeout(8000); p.on('pageerror', e => { failed++; console.log('FAIL page error:', e.message); });
    await p.goto(`http://localhost:${srv.address().port}/`); await p.waitForFunction(() => window.run && !document.getElementById('play').disabled); return p; };
  const old = await at(); await old.click('#play'); await old.waitForTimeout(700); await old.keyboard.press('Space');
  const now = await at(); await now.evaluate(() => { localStorage.setItem('journey-reached', 3); localStorage.setItem('journey-kept', 'sea:0 n=6 s=20 t='); });
  await old.waitForTimeout(300);
  expect('played on in another tab: the older one offers that game', [true, 'sea:0 n=6 s=20 t='], [(await old.textContent('#more')).includes('Back to my game'), await old.evaluate(() => localStorage.getItem('journey-kept'))]);
  await old.click('#play'); await old.waitForTimeout(1500);
  expect('... and going on there does not wipe it out', 'sea:0 n=6 s=20 t=', await old.evaluate(() => localStorage.getItem('journey-kept')));
  await old.keyboard.press('Space'); await old.click('#more button:has-text("Back to my game")'); await old.waitForTimeout(300);
  expect('... to which it leads back', [3, 6, 20], await old.evaluate(() => [run.chapters().findIndex(c => run.kept().startsWith(c[0])), run.peek()[2], run.peek()[8]]));
  // an hour and a half of turns
  await old.evaluate(() => { const l = ['{"k":"run","v":2,"seed":7}']; for (let i = 0; i < 9000; i++) l.push('{"k":"turn","n":' + i * 60 + ',"d":1,"by":"swipe"}', '{"k":"button","n":' + i * 60 + ',"x":10,"y":10,"notes":5,"score":0}'); localStorage.setItem('journey-log', l.join('\n')); });
  const p = await at(); await p.evaluate(() => { window.copied = ''; navigator.clipboard.writeText = async t => { window.copied = t; }; });
  await p.click('#more button:has-text("Copy the test log")'); await p.waitForTimeout(200);
  expect('of a long run the log keeps its first line, and all its turns', [true, 9000], await p.evaluate(() => [copied.startsWith('{"k":"run","v":2,"seed":7}'), copied.split('"k":"turn"').length - 1]));
  await c.close();
}

/** A picture that comes damaged is asked for anew, past the browser's own copy of it. */
async function spoilt(b) {
  const c = await b.newContext({ viewport: { width: 914, height: 411 } }), p = await c.newPage(); let asked = 0;
  await p.addInitScript(() => { const f = window.fetch; window.asks = []; window.fetch = (u, o) => { if (String(u).includes('palace_0.png')) window.asks.push(o && o.cache); return f(u, o); }; });
  await p.route('**/palace_0.png', async r => { asked++; if (asked > 1) return r.continue(); await r.fulfill({ status: 200, contentType: 'image/png', body: Buffer.from('no picture at all') }); });
  await p.goto(`http://localhost:${srv.address().port}/`); await p.waitForFunction(() => window.run && !document.getElementById('play').disabled);
  const ready = await p.waitForFunction(() => run.ready(), null, { timeout: 8000 }).then(() => true, () => false);
  expect('a picture that came damaged is fetched once more, past the cache', [true, 2, 'reload'], [ready, asked, await p.evaluate(() => asks[1])]);
  await c.close();
}

/** The page as it is published. An error that the server sends once (it may while a new version comes in) is not kept
 *  for good by the browser; what stays away is told, and "Try again" asks the server and not the browser's store. */
async function stumbles(b) {
  const plays = p => p.waitForFunction(() => window.run && run.ready() && !document.getElementById('play').disabled, null, { timeout: 20000 }).then(() => true, () => false);
  for (const [file, code] of [['/zones.txt', 503], ['/sea.txt', 429], ['/atlas_sea.png', 404], ['/atlas_sky.png', 200], ['/palace_0.png', 503], ['/palace_0.png', 200]]) {
    const c = await b.newContext({ viewport: { width: 914, height: 411 } }), p = await c.newPage(); errs[file] = [code, 1]; asked[file] = 0;
    await p.goto(`http://localhost:${srv.address().port}/site/`);
    expect(`${file} comes, though at first the server sent ${code === 200 ? 'nonsense' : code}`, [true, 2], [await plays(p), asked[file]]);
    await c.close();
  }
  const failed = p => p.waitForFunction(() => /failed/.test(document.getElementById('play').textContent), null, { timeout: 20000 }).then(() => true, () => false);
  for (const [file, code, times, name] of [['/atlas_desert.png', 404, 2, 'a world without its pictures'], ['/journey.js', 503, 1, 'without its script'], ['/journey.js', 200, 1, 'with nonsense for a script']]) {
    const c = await b.newContext({ viewport: { width: 914, height: 411 } }), p = await c.newPage(); errs[file] = [code, times];
    await p.goto(`http://localhost:${srv.address().port}/site/`);
    expect(`${name} it is not played`, true, await failed(p));
    errs['/palace_0.png'] = [200, 1];                       // and then a picture comes damaged, too
    await p.click('#play'); await p.waitForTimeout(300);
    expect('... "Try again" helps as soon as the server is well', [true, 'Play'], [await plays(p), await p.locator('#play').textContent()]);
    await c.close();
  }
}

/** Any world and any room can be tried at once. */
async function rooms(b) {
  const g = await open(b, 844, 390, true);
  const all = await g.p.evaluate(() => run.chapters().map(c => c[3].length));
  expect('five worlds, and rooms in each', [5, true], [all.length, all.every(n => n > 5)]);
  await g.p.click('#more button:has-text("Jump to a room")'); await g.p.waitForTimeout(100); await g.shot('jump');
  expect('a button for each', all.reduce((a, n) => a + n + 1, 0), await g.p.locator('#knobs button').count());
  await g.p.click('#close');
  for (const w of [0, 3]) {
    await g.jump(w, all[w]);
    expect(`the last room of world ${w + 1}`, [true, true], await g.p.evaluate(([w, n]) => { const r = JSON.parse(run.log().split('\n')[0]); return [r.at >= 1000, run.log().includes('"notes":5,"score":20')]; }, [w, all[w]]));
    await g.shot('room_' + w);
    await g.p.waitForTimeout(500); await g.p.click('#pause'); await g.p.waitForTimeout(500);
  }
  await g.c.close();
}

/** The sounds, as the browser gets them: name, seconds, loudest sample, loudness, and whether they end quietly. */
async function sounds(b) {
  const g = await open(b, 914, 411, false);
  const r = await g.p.evaluate(() => {
    const G = window.journey.com.davidsnake.game.web;
    return G.soundNames().map(n => {
      const a = G.soundSamples(n); let top = 0, sum = 0, bad = 0, jump = 0;
      for (let i = 0; i < a.length; i++) { const v = a[i]; if (!isFinite(v)) bad++; top = Math.max(top, Math.abs(v)); sum += v * v; if (i) jump = Math.max(jump, Math.abs(v - a[i - 1])); }
      return [n, a.length / G.soundRate(), top, Math.sqrt(sum / a.length), Math.abs(a[a.length - 1]), bad];
    });
  });
  for (const [n, sec, top, , end, bad] of r) expect(`sound ${n}`, [true, true, true, 0], [sec > 0.02 && sec < 3, top > 0.8 && top <= 0.901, end < 0.01, bad]);
  await g.c.close();
}

(async () => {
  await new Promise(k => srv.listen(0, k));
  const b = await chromium.launch();
  if (shots) fs.mkdirSync(shots, { recursive: true });
  const lying = b => settings(b, 915, 412), standing = b => settings(b, 412, 915), small = b => settings(b, 740, 300), bars = b => settings(b, 360, 640);
  await Promise.all([phone, upright, desk, odd, again, places, tabs, spoilt, stumbles, rooms, sounds, newer, around, lying, standing, small, bars].filter(f => !ONLY || ONLY.includes(f.name)).map(f => f(b).catch(e => { failed++; console.log('FAIL', f.name, e.message.split('\n')[0]); })));
  console.log(`page: ${passed} passed, ${failed} failed`);
  await b.close(); srv.close();
  process.exit(failed ? 1 : 0);
})();
