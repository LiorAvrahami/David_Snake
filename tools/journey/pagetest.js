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
const srv = http.createServer((q, r) => {
  const f = path.join(dir, decodeURIComponent(q.url.split('?')[0]).replace(/^\/$/, '/index.html'));
  if (!fs.existsSync(f)) { r.writeHead(404); return r.end(); }
  r.writeHead(200, { 'content-type': types[f.split('.').pop()] || 'application/octet-stream' }); fs.createReadStream(f).pipe(r);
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
  await p.addInitScript(() => { try { if (localStorage.getItem('journey-set') === null) localStorage.setItem('journey-set', 'wall=3'); } catch { } });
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
    }
  };
  return g;
}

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
  for (let i = 0; i < 2; i++) { await g.touch('touchStart', [[1, 500, 200]], 120); await g.touch('touchEnd', [], 30); }
  await g.p.waitForTimeout(80);
  expect('a double tap marks, and says so', [1, 'Marked'], await g.p.evaluate(() => [run.marks, document.getElementById('say').textContent]));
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
    expect(`${w}x${h}: and is wide`, true, box.width / box.height >= 1.499 && box.width / box.height <= 2.401);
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
  expect('the picture stands upright on a computer', [720, 480], [box.width, box.height].map(Math.round));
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
  // the views: by key while playing, and in the panel, which the picture follows at once
  await d.p.keyboard.press('Space'); await d.p.waitForTimeout(100);
  await d.p.keyboard.press('3');
  expect('a key changes the view', [true, 'Loose box'], await d.p.evaluate(() => [run.log().split('\n').pop().includes('"set":"camera=2 '), document.getElementById('say').textContent]));
  await d.p.keyboard.press('Space');
  await d.p.click('#more button:has-text("Camera and rules")');
  const before = await d.p.evaluate(() => run.peek()[4]);
  await d.p.locator('#knob-wide').fill('0');
  expect('a slider moves the view while the game rests', true, await d.p.evaluate(b => Math.abs(run.peek()[4] - b) > 0.5, before));
  await d.p.click('#tune button:has-text("Deadly")');
  await d.p.click('#done');
  await d.p.waitForTimeout(300);
  expect('Go on, from the panel', ['playing', true], [await title(d), await d.p.evaluate(() => document.getElementById('tune').hidden)]);
  // a look at a later world does not count as progress
  await d.p.keyboard.press('Space');
  await d.p.click('#more button:has-text("Over the rainbow")');
  await d.p.waitForTimeout(900);
  expect('a jump is no progress', null, await d.p.evaluate(() => localStorage.getItem('journey-place')));
  await d.p.reload();
  await d.p.waitForFunction(() => window.run && !document.getElementById('play').disabled);
  expect('what was changed is remembered', 'camera=2 wide=0 wall=2', await d.p.evaluate(() => localStorage.getItem('journey-set')));
  await d.p.keyboard.press('Space');
  await d.p.waitForFunction(() => !document.getElementById('bar').hidden);
  expect('Space starts, with those settings', true, await d.p.evaluate(() => run.log().split('\n')[0].includes('camera=2 ') && run.log().includes('wall=2')));
  await d.p.keyboard.press('Escape');
  await d.p.click('#more button:has-text("Camera and rules")');
  await d.p.click('#tune button:has-text("As it was")');
  await d.p.click('#done');
  await d.p.waitForTimeout(300);
  expect('and all is as it was', ['', 'playing'], [await d.p.evaluate(() => localStorage.getItem('journey-set')), await title(d)]);
  await d.p.keyboard.press('Escape');
  await d.p.keyboard.press('Escape');
  await d.p.waitForFunction(() => !document.getElementById('bar').hidden);
  await d.p.evaluate(() => { run.ready = () => false; });
  const said = await d.p.waitForFunction(() => document.getElementById('say').textContent === 'Loading', null, { timeout: 4000 }).then(() => true, () => false);
  const t0 = await d.now(); await d.p.evaluate(() => { delete run.ready; }); await d.p.waitForTimeout(200);
  expect('waiting for scenery is told, and then it goes on', [true, true], [said, await d.now() > t0]);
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
  expect('a picture that failed to load is asked for again', 2, lost);
  expect('a frame shown late gets its picture', [914, 411], await n.p.locator('#stage').boundingBox().then(b => [b.width, b.height].map(Math.round)));
  await n.c.close();
  const f = await b.newPage();
  await f.route('**/sky.txt*', route => route.fulfill({ status: 503, body: 'busy' }));
  await f.goto(`http://localhost:${srv.address().port}/`);
  await f.waitForFunction(() => !document.getElementById('play').disabled);
  expect('a file that is missing is told', 'Loading failed. Try again', await f.textContent('#play'));
  await f.close();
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
  const v = () => p.evaluate(() => +document.getElementById('knob-near').value), v0 = await v();
  const r = await p.locator('#knob-near').boundingBox();
  const thumb = await p.evaluate(() => { const e = document.getElementById('knob-near'); return (e.value - e.min) / (e.max - e.min); });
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
  await p.tap('#knobs button:has-text("Deadly")', { force: true }).catch(() => {});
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
  // before the first game
  await p.reload(); await p.waitForFunction(() => window.run && window.run.ready() && !document.getElementById('play').disabled, null, { timeout: 20000 });
  await enter(); await p.tap('#done'); await p.waitForTimeout(150);
  expect(`${how}: Done leads back to the first menu`, ['menu', "David's escape"], [await where(), await p.textContent('#title')]);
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
  await g.tap('#more button:has-text("Back to the start")');             // a second run
  await g.swipe('right', 700, 200); await g.p.waitForTimeout(100);
  await g.tap('#pause');
  await g.p.reload();
  await g.p.waitForFunction(() => window.run && window.run.ready(), null, { timeout: 20000 });
  await g.p.click('#more button:has-text("Copy the test log")');
  const log = (await g.p.evaluate(() => navigator.clipboard.readText())).split('\n');
  expect('after a reload the runs are still there', [2, 1], ['"k":"run"', '"k":"end"'].map(k => log.filter(l => l.includes(k)).length));
  await g.c.close();
}

/** Where he has got to is kept, also from the first versions, and "Continue" leads there. */
async function places(b) {
  for (const [kept, zone] of [[{ 'journey-lamp': '10' }, 'desert'], [{ 'journey-lamp': '24' }, null], [{ 'journey-place': 'sea:0', 'journey-lamp': '4' }, 'sea'], [{ 'journey-place': '' }, null]]) {
    const g = await open(b, 914, 411, false, p => p.addInitScript(k => { for (const [n, v] of Object.entries(k)) localStorage.setItem(n, v); }, kept));
    const go = g.p.locator('#more button:has-text("Continue")');
    expect(`kept ${JSON.stringify(kept)}: there is a way on`, zone ? 1 : 0, await go.count());
    if (zone) {
      await go.click();
      await g.p.waitForFunction(() => !document.getElementById('bar').hidden);
      const [x, names, place] = await g.p.evaluate(() => [run.peek()[0], run.chapters().map(c => c[1]), run.place]);
      expect(`... to ${zone}`, [true, zone + ':0'], [x > 100 * names.indexOf(zone), place]);
    }
    await g.c.close();
  }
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
  await Promise.all([phone, upright, desk, odd, again, places, sounds, lying, standing, small, bars].filter(f => !ONLY || ONLY.includes(f.name)).map(f => f(b).catch(e => { failed++; console.log('FAIL', f.name, e.message.split('\n')[0]); })));
  console.log(`page: ${passed} passed, ${failed} failed`);
  await b.close(); srv.close();
  process.exit(failed ? 1 : 0);
})();
