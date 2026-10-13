// Dev/test harness: serves studio/review_ui and an in-memory implementation of docs/design/REVIEW_API.md.
//
//   MEDIA_DIR=/tmp/media PORT=8799 [SCENES=40] node tests/js/fake_api.mjs
//
// MEDIA_DIR must hold s01_intro.mp4, s02_main.mp4 and full.mp4 (optional: frame.png, s02_main.prev.mp4).
// tests/js/smoke.mjs generates these with ffmpeg and starts this server itself when BASE_URL is not set.
import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const UI_DIR = path.resolve(HERE, '../../studio/review_ui');
const TYPES = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript; charset=utf-8', '.css': 'text/css; charset=utf-8',
  '.mp4': 'video/mp4', '.png': 'image/png', '.vtt': 'text/vtt; charset=utf-8', '.srt': 'text/plain; charset=utf-8' };
const STATUSES = ['open', 'done', 'accepted', 'wontfix'];

export function makeState(dur = 4, nScenes = 2) {
  const v = Date.now();
  const anims = (o) => [
    { n: 0, kind: 'Write', start: 0, end: 1 }, { n: 1, kind: 'Wait', start: 1, end: 2 },
    { n: 2, kind: 'FadeIn', start: 2, end: 3 + o }, { n: 3, kind: 'Wait', start: 3 + o, end: dur },
  ];
  const scenes = [
    { id: 's01_intro', cls: 'S01Intro', goal: 'The viewer sees the problem.', duration: dur, transition_in: 'fade',
      narration: ['Here is the problem.', 'Watch closely.'], beats: ['0-2s: title writes in', '2-4s: hold while spoken'],
      state: 'pass', movie_url: `/media/final/s01_intro.mp4?v=${v}`, prev_url: null, sheet_url: null,
      anims: anims(0), cues: [{ text: 'Here is the problem.', start: 0.2, end: 1.8 }, { text: 'Watch closely.', start: 2.1, end: 3.5 }],
      signed_off: false },
    { id: 's02_main', cls: 'S02Main', goal: 'The viewer understands the idea.', duration: dur, transition_in: 'cut',
      narration: ['This is the main idea.'], beats: ['0-1s: array appears', '1-4s: pointer moves along the array slowly'],
      state: 'pass', movie_url: `/media/final/s02_main.mp4?v=${v}`, prev_url: `/media/prev/s02_main.prev.mp4?v=${v}`, sheet_url: null,
      anims: anims(0.2), cues: [{ text: 'This is the main idea.', start: 0.5, end: 3 }], signed_off: false },
  ];
  for (let i = scenes.length; i < nScenes; i++) {   // extra scenes for scale tests reuse s01's media
    const id = `s${String(i + 1).padStart(2, '0')}_extra`;
    scenes.push({ ...scenes[0], id, cls: 'S' + (i + 1) + 'Extra', movie_url: `/media/final/${id}.mp4?v=${v}`, signed_off: false });
  }
  return {
    slug: 'fake-demo', title: 'Fake demo project', fps: 30,
    video: { url: `/media/out/full.mp4?v=${v}`, duration: 2 * dur },
    captions_url: '/media/out/captions.vtt',
    timeline: [{ scene: 's01_intro', start: 0, end: dur, fade_in: true }, { scene: 's02_main', start: dur - 0.5, end: 2 * dur - 0.5, fade_in: true }],
    scenes,
    notes: [
      { id: 'n_0001', scene: 's02_main', at: '1.00-2.00s', anim: '1', type: 'timing', priority: 'must', frame: null, boxes: [],
        note: 'Pointer moves too early.', status: 'done', reply: 'Delayed the pointer by 0.5s.' },
      { id: 'n_0002', scene: 'all', at: '', anim: '', type: '', priority: '', frame: null, boxes: [], note: 'Overall pacing is good.', status: 'open', reply: '' },
    ],
    nextId: 3, annotated: new Map(), reviseRequested: null,
  };
}

function parseAt(at) {
  const m = /^\s*(\d+(?:\.\d+)?)\s*s?\s*(?:[-–]\s*(\d+(?:\.\d+)?)\s*s?)?\s*$/.exec(at || '');
  if (!m) return null;
  const a = +m[1], b = m[2] === undefined ? a : +m[2];
  return { a: Math.min(a, b), b: Math.max(a, b) };
}
function deriveAnim(st, note) {
  const sc = st.scenes.find(s => s.id === note.scene);
  const r = parseAt(note.at);
  if (!sc || !r) { const m = /anim\s+(\d+)/i.exec(note.at || ''); return m ? m[1] : ''; }
  const ns = sc.anims.filter(x => (r.a === r.b ? x.start <= r.a && r.a < x.end : x.start < r.b && x.end > r.a)).map(x => x.n);
  if (!ns.length) return '';
  const lo = Math.min(...ns), hi = Math.max(...ns);
  return lo === hi ? String(lo) : `${lo}-${hi}`;
}
function validate(st, n) {
  if (n.scene !== 'all' && !st.scenes.some(s => s.id === n.scene)) return `unknown scene ${n.scene}`;
  if (n.status && !STATUSES.includes(n.status)) return `bad status ${n.status}`;
  if (n.type && !['timing', 'visual', 'text', 'narration', 'layout', 'other'].includes(n.type)) return `bad type ${n.type}`;
  if (n.priority && !['must', 'nice'].includes(n.priority)) return `bad priority ${n.priority}`;
  return null;
}

function sendJson(res, code, obj) {
  const body = JSON.stringify(obj);
  res.writeHead(code, { 'Content-Type': 'application/json', 'Content-Length': Buffer.byteLength(body), 'Cache-Control': 'no-store' });
  res.end(body);
}
function sendText(res, code, text, type) {
  res.writeHead(code, { 'Content-Type': type || 'text/plain; charset=utf-8', 'Cache-Control': 'no-store' });
  res.end(text);
}
function sendBytes(req, res, buf, type) {
  const size = buf.length, range = req.headers.range;
  const base = { 'Content-Type': type, 'Accept-Ranges': 'bytes', 'Cache-Control': 'no-cache' };
  if (!range) { res.writeHead(200, { ...base, 'Content-Length': size }); return res.end(req.method === 'HEAD' ? undefined : buf); }
  const m = /^bytes=(\d*)-(\d*)$/.exec(range.trim());
  let a, b;
  if (m && m[1] !== '') { a = +m[1]; b = m[2] !== '' ? Math.min(+m[2], size - 1) : size - 1; } else if (m && m[2] !== '') { a = Math.max(0, size - +m[2]); b = size - 1; }
  if (!m || a === undefined || a > b || a >= size) {
    res.writeHead(416, { 'Content-Range': `bytes */${size}` }); return res.end();
  }
  res.writeHead(206, { ...base, 'Content-Range': `bytes ${a}-${b}/${size}`, 'Content-Length': b - a + 1 });
  res.end(req.method === 'HEAD' ? undefined : buf.subarray(a, b + 1));
}
function readBody(req) {
  return new Promise((resolve, reject) => {
    const chunks = [];
    req.on('data', c => chunks.push(c));
    req.on('end', () => {
      const s = Buffer.concat(chunks).toString('utf8');
      if (!s) return resolve({});
      try { resolve(JSON.parse(s)); } catch (e) { reject(e); }
    });
    req.on('error', reject);
  });
}
const vttTime = t => { const ms = Math.round(t * 1000); const s = Math.floor(ms / 1000);
  return `${String(Math.floor(s / 3600)).padStart(2, '0')}:${String(Math.floor(s / 60) % 60).padStart(2, '0')}:${String(s % 60).padStart(2, '0')}.${String(ms % 1000).padStart(3, '0')}`; };

export function createFakeApi({ mediaDir, dur = 4, scenes = 2, log = false } = {}) {
  const st = makeState(dur, scenes);
  const file = name => {
    const p = path.join(mediaDir, name);
    return fs.existsSync(p) ? fs.readFileSync(p) : null;
  };
  const media = (kind, name) => {
    if (!/^[\w.-]+$/.test(name) || name.includes('..')) return null;
    if (kind === 'frames') {
      if (st.annotated.has(name)) return st.annotated.get(name);
      return /^n_\d+\.png$/.test(name) ? file('frame.png') : null;
    }
    if (kind === 'prev') return file(name) || file(name.replace('.prev', ''));
    if (kind === 'final' && /_extra\.mp4$/.test(name)) return file('s01_intro.mp4');
    if (['final', 'out', 'clips', 'check'].includes(kind)) return file(name);
    return null;
  };

  async function handle(req, res) {
    const u = new URL(req.url, 'http://x');
    const p = decodeURIComponent(u.pathname);
    const m = req.method;
    if (log) console.log(m, req.url);
    if (p === '/' || p === '/index.html') return sendText(res, 200, fs.readFileSync(path.join(UI_DIR, 'index.html')), TYPES['.html']);
    if (p === '/favicon.ico') { res.writeHead(204); return res.end(); }
    let mm;
    if ((mm = /^\/ui\/([\w.-]+)$/.exec(p))) {
      const f = path.join(UI_DIR, mm[1]);
      if (!fs.existsSync(f)) return sendJson(res, 404, { error: 'not found' });
      return sendText(res, 200, fs.readFileSync(f), TYPES[path.extname(f)] || 'application/octet-stream');
    }
    if (p === '/media/out/captions.vtt') {
      const cues = [];
      st.timeline.forEach(e => st.scenes.find(s => s.id === e.scene).cues.forEach(c => cues.push([c.start + e.start, c.end + e.start, c.text])));
      return sendText(res, 200, 'WEBVTT\n\n' + cues.map(([a, b, t]) => `${vttTime(a)} --> ${vttTime(b)}\n${t}\n`).join('\n'), TYPES['.vtt']);
    }
    if ((mm = /^\/media\/(\w+)\/([^/]+)$/.exec(p))) {
      const buf = media(mm[1], mm[2]);
      if (!buf) return sendJson(res, 404, { error: 'no such media' });
      return sendBytes(req, res, buf, TYPES[path.extname(mm[2])] || 'application/octet-stream');
    }
    if ((mm = /^\/clip\/([\w-]+)$/.exec(p))) {
      const a = +u.searchParams.get('a'), b = +u.searchParams.get('b');
      if (!(a >= 0 && b > a)) return sendJson(res, 400, { error: 'need 0 <= a < b' });
      const buf = file(mm[1] + '.mp4');
      if (!buf) return sendJson(res, 404, { error: 'unknown scene' });
      return sendBytes(req, res, buf, 'video/mp4');   // fake: the whole scene, not a re-encode
    }
    if (p === '/api/project' && m === 'GET') {
      const { nextId, annotated, reviseRequested, ...pub } = st;
      return sendJson(res, 200, { ...pub, open_count: st.notes.filter(n => n.status === 'open').length,
        accepted_count: st.notes.filter(n => n.status === 'accepted').length });
    }
    if (p === '/api/notes' && m === 'GET') return sendJson(res, 200, st.notes);
    if (p === '/api/notes.md' && m === 'GET') {
      const md = st.notes.filter(n => n.status === 'open').map(n => `- **${n.scene}** ${n.at || ''} ${n.note}`).join('\n');
      return sendText(res, 200, `# Open notes: ${st.slug}\n\n${md}\n`, 'text/markdown; charset=utf-8');
    }
    if (p === '/api/notes' && m === 'POST') {
      const b = await readBody(req);
      const n = { id: `n_${String(st.nextId++).padStart(4, '0')}`, scene: b.scene, at: String(b.at || ''), anim: '', type: b.type || '',
        priority: b.priority || '', frame: null, boxes: [], note: String(b.note || ''), status: b.status || 'open', reply: '' };
      const err = validate(st, n) || (!n.note ? 'note text is required' : null);
      if (err) return sendJson(res, 400, { error: err });
      n.anim = deriveAnim(st, n);
      st.notes.push(n);
      return sendJson(res, 200, n);
    }
    if ((mm = /^\/api\/notes\/([\w-]+)$/.exec(p))) {
      const n = st.notes.find(x => x.id === mm[1]);
      if (!n) return sendJson(res, 404, { error: `unknown note ${mm[1]}` });
      if (m === 'DELETE') { st.notes = st.notes.filter(x => x !== n); res.writeHead(204); return res.end(); }
      if (m === 'PATCH') {
        const b = await readBody(req);
        const next = { ...n };
        for (const k of ['note', 'at', 'type', 'priority', 'status', 'frame', 'boxes', 'reply']) if (k in b) next[k] = b[k];
        const err = validate(st, next);
        if (err) return sendJson(res, 400, { error: err });
        next.anim = deriveAnim(st, next);
        Object.assign(n, next);
        return sendJson(res, 200, n);
      }
    }
    if (p === '/api/signoff' && m === 'POST') {
      const b = await readBody(req);
      const sc = st.scenes.find(s => s.id === b.scene);
      if (!sc) return sendJson(res, 400, { error: `unknown scene ${b.scene}` });
      sc.signed_off = !!b.ok;
      return sendJson(res, 200, { signed_off: st.scenes.filter(s => s.signed_off).map(s => s.id) });
    }
    if (p === '/api/frame' && m === 'POST') {
      const b = await readBody(req);
      const n = st.notes.find(x => x.id === b.note_id);
      if (!n) return sendJson(res, 404, { error: 'unknown note' });
      if (!(b.t >= 0)) return sendJson(res, 400, { error: 'bad t' });
      n.frame = `frames/${n.id}.png`;
      return sendJson(res, 200, n);
    }
    if ((mm = /^\/api\/frame\/([\w-]+)\/annotated$/.exec(p)) && m === 'POST') {
      const b = await readBody(req);
      const n = st.notes.find(x => x.id === mm[1]);
      if (!n) return sendJson(res, 404, { error: 'unknown note' });
      const d = /^data:image\/png;base64,(.+)$/.exec(b.png || '');
      if (!d) return sendJson(res, 400, { error: 'png must be a data URL' });
      st.annotated.set(`${n.id}.annotated.png`, Buffer.from(d[1], 'base64'));
      n.boxes = b.boxes || [];
      return sendJson(res, 200, n);
    }
    if ((mm = /^\/api\/waveform\/([\w-]+)$/.exec(p))) {
      const rate = 200, nPk = rate * dur;
      const peaks = Array.from({ length: nPk }, (_, i) => +(Math.abs(Math.sin(i / 37)) * (0.3 + 0.7 * ((i * 7919) % 100) / 100)).toFixed(3));
      return sendJson(res, 200, { peaks, rate, duration: dur });
    }
    if (p === '/api/revise-request' && m === 'POST') {
      st.reviseRequested = new Date().toISOString();
      return sendJson(res, 200, { open: st.notes.filter(n => n.status === 'open').length });
    }
    return sendJson(res, 404, { error: `no route ${m} ${p}` });
  }

  const server = http.createServer((req, res) => {
    handle(req, res).catch(e => sendJson(res, 500, { error: String(e && e.message || e) }));
  });
  return { server, state: st };
}

export function startFakeApi(opts = {}) {
  const { server, state } = createFakeApi(opts);
  return new Promise(resolve => {
    server.listen(opts.port || 0, '127.0.0.1', () => {
      const { port } = server.address();
      resolve({ server, state, url: `http://127.0.0.1:${port}/` });
    });
  });
}

if (process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  const mediaDir = process.env.MEDIA_DIR;
  if (!mediaDir) { console.error('set MEDIA_DIR'); process.exit(2); }
  startFakeApi({ mediaDir, port: +(process.env.PORT || 8799), scenes: +(process.env.SCENES || 2), log: !!process.env.LOG }).then(({ url }) => console.log('fake review API on ' + url));
}
