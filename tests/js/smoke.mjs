// Playwright smoke test for the interactive review page.
//
//   BASE_URL=http://127.0.0.1:8765/ node tests/js/smoke.mjs     # against a running server (e.g. studio review <slug> --serve)
//   node tests/js/smoke.mjs                                      # no BASE_URL: generates tiny mp4s with ffmpeg and
//                                                                # starts tests/js/fake_api.mjs on a free port
//
// Env: BASE_URL, HEADED=1 (show the browser), SMOKE_FRAME=1 (also tick "attach frame"; needs ffmpeg on the server),
//      PLAYWRIGHT_BROWSERS_PATH (default /opt/pw-browsers), PLAYWRIGHT_MODULE (path to the playwright package).
// The test cleans up after itself: it deletes the note it created and restores the sign-off it toggled.
// Exit code 0 = PASS, 1 = FAIL (message on stderr).
import { createRequire } from 'node:module';
import { execFileSync } from 'node:child_process';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';

process.env.PLAYWRIGHT_BROWSERS_PATH = process.env.PLAYWRIGHT_BROWSERS_PATH || '/opt/pw-browsers';

function loadPlaywright() {
  const require = createRequire(import.meta.url);
  const candidates = [process.env.PLAYWRIGHT_MODULE, 'playwright'];
  try { candidates.push(path.join(execFileSync('npm', ['root', '-g'], { encoding: 'utf8' }).trim(), 'playwright')); } catch (_) { /* no npm */ }
  candidates.push('/opt/node22/lib/node_modules/playwright', '/usr/local/lib/node_modules/playwright', '/usr/lib/node_modules/playwright');
  for (const c of candidates.filter(Boolean)) {
    try { return require(c); } catch (_) { /* next */ }
  }
  throw new Error('playwright not found (set PLAYWRIGHT_MODULE=/path/to/node_modules/playwright)');
}

function makeMedia(dir) {
  // VP9 + Opus in mp4: Playwright's Chromium build has no H.264/AAC decoder (proprietary codecs).
  // SMOKE_CODEC=h264 uses libx264/aac instead (for Chrome/Firefox channels that have it).
  const enc = process.env.SMOKE_CODEC === 'h264'
    ? ['-c:v', 'libx264', '-preset', 'ultrafast', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-shortest']
    : ['-c:v', 'libvpx-vp9', '-deadline', 'realtime', '-cpu-used', '8', '-b:v', '300k', '-g', '30', '-pix_fmt', 'yuv420p',
       '-c:a', 'libopus', '-shortest'];
  const vid = (name, freq, dur) => execFileSync('ffmpeg', ['-loglevel', 'error', '-y',
    '-f', 'lavfi', '-i', `testsrc2=size=320x180:rate=30:duration=${dur}`,
    '-f', 'lavfi', '-i', `sine=frequency=${freq}:duration=${dur}`, ...enc, path.join(dir, name)]);
  vid('s01_intro.mp4', 440, 4);
  vid('s02_main.mp4', 660, 4);
  vid('full.mp4', 550, 8);
  execFileSync('ffmpeg', ['-loglevel', 'error', '-y', '-f', 'lavfi', '-i', 'testsrc2=size=320x180:rate=1', '-frames:v', '1', path.join(dir, 'frame.png')]);
}

const sleep = ms => new Promise(r => setTimeout(r, ms));
async function until(what, fn, timeout = 8000, every = 100) {
  const t0 = Date.now();
  let last;
  while (Date.now() - t0 < timeout) {
    try { last = await fn(); if (last) return last; } catch (e) { last = e; }
    await sleep(every);
  }
  throw new Error(`timed out waiting for ${what}${last instanceof Error ? ': ' + last.message : ''}`);
}
const RANGE_RE = /^\s*(\d+(?:\.\d+)?)\s*s?\s*(?:[-–]\s*(\d+(?:\.\d+)?)\s*s?)?\s*$/;

async function main() {
  let base = process.env.BASE_URL;
  let fake = null;
  if (!base) {
    const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'review-smoke-'));
    makeMedia(dir);
    const { startFakeApi } = await import('./fake_api.mjs');
    fake = await startFakeApi({ mediaDir: dir });
    base = fake.url;
    console.log(`smoke: fake API on ${base} (media in ${dir})`);
  }
  if (!base.endsWith('/')) base += '/';
  const api = p => new URL(p.replace(/^\//, ''), base).toString();

  const { chromium } = loadPlaywright();
  const browser = await chromium.launch({ headless: !process.env.HEADED, channel: process.env.PW_CHANNEL || undefined,
    args: ['--autoplay-policy=no-user-gesture-required'] });
  const ctx = await browser.newContext({ viewport: { width: 1400, height: 900 } });
  const page = await ctx.newPage();
  const errors = [];
  page.on('pageerror', e => errors.push('pageerror: ' + e.message));
  page.on('console', m => { if (m.type() === 'error' && !/favicon/i.test(m.text())) errors.push('console: ' + m.text()); });
  page.on('dialog', d => d.accept());

  const cleanup = [];
  const step = s => console.log('smoke: ' + s);
  try {
    step('open ' + base);
    await page.goto(base, { waitUntil: 'load' });
    await page.waitForSelector('.player[data-player="full"]', { timeout: 10000 });
    await page.waitForSelector('.player[data-player]:not([data-player="full"])', { timeout: 10000 });

    const project = await (await page.request.get(api('/api/project'))).json();
    const scene = (project.scenes || []).find(s => s.movie_url);
    if (!scene) throw new Error('no scene with a movie_url in /api/project');
    const sel = `.player[data-player="${scene.id}"]`;
    step('scene player ' + scene.id);

    // activate the scene player (click its heading, not the video) and wait for its video
    await page.locator(`${sel} .phead h3`).scrollIntoViewIfNeeded();
    await page.locator(`${sel} .phead h3`).click();
    await until('scene player to be active', () => page.locator(`${sel}.active`).count());
    await page.evaluate(id => window.__review.Players.byScene.get(id).mount(), scene.id);
    const ready = await until('video metadata', () => page.evaluate(id => {
      const p = window.__review.Players.byScene.get(id);
      if (p.v && p.v.error) return { error: p.v.error.code };
      return p.v && p.v.readyState >= 1 ? { ok: true } : null;
    }, scene.id), 10000);
    if (ready.error) {
      const h264 = await page.evaluate(() => document.createElement('video').canPlayType('video/mp4; codecs="avc1.42E01E"'));
      throw new Error(`the browser cannot decode ${scene.movie_url} (MediaError ${ready.error}; canPlayType(h264)=${JSON.stringify(h264)}). ` +
        "Playwright's bundled Chromium has no H.264: use VP9 test media, or PW_CHANNEL=chrome with Google Chrome installed.");
    }

    // marks: Shift+Right to 1 s, I, a few frames, Shift+Right, O
    await page.keyboard.press('Shift+ArrowRight');
    await page.keyboard.press('i');
    for (let i = 0; i < 4; i++) await page.keyboard.press('ArrowRight');
    await page.keyboard.press('Shift+ArrowRight');
    await page.keyboard.press('o');
    const marks = await page.evaluate(id => { const p = window.__review.Players.byScene.get(id); return { a: p.inM, b: p.outM }; }, scene.id);
    if (marks.a === null || marks.b === null || !(marks.b > marks.a)) throw new Error('marks not set: ' + JSON.stringify(marks));
    const rangeText = await page.locator(`${sel} .nb-range`).inputValue();
    if (!RANGE_RE.test(rangeText)) throw new Error('range field not prefilled: ' + JSON.stringify(rangeText));
    step(`marks ${marks.a}-${marks.b} -> "${rangeText}"`);
    const handles = await page.locator(`${sel} .tl .handle:not([hidden])`).count();
    if (handles !== 2) throw new Error('expected 2 visible timeline handles, got ' + handles);

    // write and save a note
    const text = 'smoke test note ' + Date.now();
    await page.locator(`${sel} .nb-text`).fill(text);
    if (process.env.SMOKE_FRAME) await page.locator(`${sel} .nb-attach`).check();
    await page.locator(`${sel} .nb-save`).click();
    const note = await until('note in GET /api/notes', async () => {
      const notes = await (await page.request.get(api('/api/notes'))).json();
      return notes.find(n => n.note === text);
    });
    cleanup.push(() => page.request.delete(api('/api/notes/' + note.id)));
    const m = RANGE_RE.exec(note.at || '');
    if (note.scene !== scene.id) throw new Error(`note saved against ${note.scene}, expected ${scene.id}`);
    if (!m) throw new Error('note.at does not parse: ' + JSON.stringify(note.at));
    if (Math.abs(+m[1] - marks.a) > 0.011) throw new Error(`note.at ${note.at} does not start at the in mark ${marks.a}`);
    step(`note ${note.id} at=${note.at} anim=${note.anim}`);
    await until('note card', () => page.locator(`#note-list .ncard[data-id="${note.id}"]`).count());
    if (process.env.SMOKE_FRAME) {
      await until('frame on the note', async () => (await (await page.request.get(api('/api/notes'))).json()).find(n => n.id === note.id).frame);
    }

    // loop: currentTime must stay inside [in-pad, out+pad]
    await page.locator(`${sel} .phead h3`).click();
    await page.keyboard.press('p');
    const loop = await page.evaluate(async id => {
      const p = window.__review.Players.byScene.get(id);
      const r = p.loopRange();
      const samples = [];
      const t0 = performance.now();
      while (performance.now() - t0 < 1500) {
        await new Promise(res => setTimeout(res, 40));
        samples.push(p.v.currentTime);
      }
      return { r, samples, loopOn: p.loopOn, paused: p.v.paused, pip: !document.getElementById('pip').hidden };
    }, scene.id);
    const tol = 0.1;
    const bad = loop.samples.filter(t => t < loop.r.a - tol || t > loop.r.b + tol);
    const moved = Math.max(...loop.samples) - Math.min(...loop.samples);
    step(`loop [${loop.r.a.toFixed(3)}, ${loop.r.b.toFixed(3)}] samples ${loop.samples.length}, span ${moved.toFixed(3)}s, pip ${loop.pip}`);
    if (!loop.loopOn) throw new Error('loop did not turn on');
    if (bad.length) throw new Error(`currentTime left the loop range: ${bad.map(t => t.toFixed(3)).join(', ')}`);
    if (moved < 0.1) throw new Error('video did not play during the loop (codec missing?) samples: ' + loop.samples.slice(0, 5).join(', '));
    if (!loop.pip) throw new Error('PiP not shown while looping');
    await page.keyboard.press('p');

    // status: mark our note done via the API (as /revise would), refresh on focus, then Accept and Reopen
    await page.request.fetch(api('/api/notes/' + note.id), { method: 'PATCH', data: { status: 'done', reply: 'smoke reply' } });
    await page.evaluate(() => window.dispatchEvent(new Event('focus')));
    const card = `#note-list .ncard[data-id="${note.id}"]`;
    await page.locator(`${card} .b-accept`).click({ timeout: 8000 });
    await until('status accepted', async () => (await (await page.request.get(api('/api/notes'))).json()).find(n => n.id === note.id).status === 'accepted');
    await page.locator(`${card} .b-reopen`).click({ timeout: 8000 });
    await until('status open', async () => (await (await page.request.get(api('/api/notes'))).json()).find(n => n.id === note.id).status === 'open');
    step('accept / reopen ok');

    // sign-off toggles the progress text
    const before = await page.locator('#prog-text').textContent();
    const cb = page.locator(`${sel} .signoff-cb`);
    const was = await cb.isChecked();
    await cb.click();
    cleanup.push(() => page.request.post(api('/api/signoff'), { data: { scene: scene.id, ok: was } }));
    await until('progress text to change', async () => (await page.locator('#prog-text').textContent()) !== before);
    const after = await page.locator('#prog-text').textContent();
    step(`sign-off: "${before}" -> "${after}"`);
    await cb.click();
    await until('progress text to restore', async () => (await page.locator('#prog-text').textContent()) === before);

    if (errors.length) throw new Error('console/page errors:\n  ' + errors.join('\n  '));
    console.log('smoke: PASS');
  } finally {
    for (const f of cleanup.reverse()) { try { await f(); } catch (_) { /* best effort */ } }
    await browser.close();
    if (fake) fake.server.close();
  }
}

main().then(() => process.exit(0), e => { console.error('smoke: FAIL: ' + (e && e.stack || e)); process.exit(1); });
