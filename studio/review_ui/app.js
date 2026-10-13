/* manim-studio interactive review: all DOM code. Design: docs/design/REVIEW_FRONTEND.md, API: docs/design/REVIEW_API.md. */
(function () {
  'use strict';
  const C = window.Core;
  const $ = (s, r) => (r || document).querySelector(s);
  const TYPES = ['', 'timing', 'visual', 'text', 'narration', 'layout', 'other'];
  const PRIOS = ['', 'must', 'nice'];
  const SPEEDS = [0.5, 1, 1.5];
  const MAX_MOUNTED = 8;

  // ---- tiny DOM helper ----------------------------------------------------------------------------
  function h(tag, attrs) {
    const el = document.createElement(tag);
    for (const k in attrs || {}) {
      const v = attrs[k];
      if (v === null || v === undefined || v === false) continue;
      if (k === 'class') el.className = v;
      else if (k === 'text') el.textContent = v;
      else if (k.startsWith('on')) el.addEventListener(k.slice(2), v);
      else if (k === 'value') el.value = v;
      else el.setAttribute(k, v === true ? '' : v);
    }
    for (let i = 2; i < arguments.length; i++) append(el, arguments[i]);
    return el;
  }
  function append(el, kid) {
    if (kid === null || kid === undefined || kid === false) return;
    if (Array.isArray(kid)) kid.forEach(k => append(el, k));
    else el.appendChild(typeof kid === 'string' || typeof kid === 'number' ? document.createTextNode(String(kid)) : kid);
  }
  // A button that blurs itself after a click so Space never re-clicks it.
  function btn(label, title, fn, cls) {
    return h('button', {
      type: 'button', class: cls || null, title: title || null,
      onclick: e => { e.currentTarget.blur(); fn(e); },
    }, label);
  }
  function selectOf(values, current, labeller) {
    const s = h('select');
    values.forEach(v => s.appendChild(h('option', { value: String(v) }, labeller ? labeller(v) : String(v))));
    s.value = String(current);
    return s;
  }
  function debounce(fn, ms) { let t; return function () { clearTimeout(t); const a = arguments; t = setTimeout(() => fn.apply(null, a), ms); }; }
  function clamp(x, lo, hi) { return Math.max(lo, Math.min(hi, x)); }
  function hash(s) { let x = 0; for (let i = 0; i < s.length; i++) x = (x * 31 + s.charCodeAt(i)) | 0; return (x >>> 0).toString(36); }

  // ---- toast --------------------------------------------------------------------------------------
  let toastTimer;
  function toast(msg, isErr) {
    const t = $('#toast');
    t.textContent = msg;
    t.className = 'toast' + (isErr ? ' err' : '');
    t.hidden = false;
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => { t.hidden = true; }, isErr ? 5000 : 2500);
  }

  // ---- Api ----------------------------------------------------------------------------------------
  const Api = {
    async req(method, path, body) {
      const opt = { method, headers: {} };
      if (body !== undefined) { opt.headers['Content-Type'] = 'application/json'; opt.body = JSON.stringify(body); }
      let r;
      try { r = await fetch(path, opt); } catch (e) {
        toast("Can't reach the review server. Is `studio review --serve` still running? Restart it, then reload.", true);
        throw e;
      }
      if (!r.ok) {
        let msg = r.status + ' ' + r.statusText;
        try { const j = await r.json(); if (j && j.error) msg = j.error; } catch (_) { /* not json */ }
        toast(msg, true);
        throw new Error(msg);
      }
      if (r.status === 204) return null;
      const ct = r.headers.get('content-type') || '';
      return ct.includes('json') ? r.json() : r.text();
    },
    get(p) { return this.req('GET', p); },
    send(m, p, b) { return this.req(m, p, b); },
  };

  // ---- Store --------------------------------------------------------------------------------------
  const Store = {
    project: null, notes: [], filters: { scene: '', status: '', type: '' }, rate: 1, _ls: {},
    on(ev, fn) { (this._ls[ev] = this._ls[ev] || []).push(fn); },
    emit(ev) { (this._ls[ev] || []).forEach(f => { try { f(); } catch (e) { console.error(e); } }); },
    async load() {
      this.project = await Api.get('/api/project');
      this.notes = this.project.notes || [];
      this.emit('project');
      this.emit('notes');
    },
    async refreshNotes() {
      this.notes = await Api.get('/api/notes');
      this.emit('notes');
    },
    async mutate(promise) {
      try { return await promise; } finally { await this.refreshNotes().catch(() => {}); }
    },
    scene(id) { return (this.project.scenes || []).find(s => s.id === id) || null; },
  };
  const P = () => Store.project;
  const fps = () => (P() && P().fps) || 30;

  // ---- Players registry, lazy mounting -------------------------------------------------------------
  const Players = {
    full: null, byScene: new Map(), all: [], active: null, mounted: [],
    setActive(p) {
      if (this.active === p) return;
      if (this.active) this.active.el.classList.remove('active');
      this.active = p;
      if (p) p.el.classList.add('active');
    },
    pauseOthers(p) { this.all.forEach(o => { if (o !== p) o.pause(); }); },
    touch(p) {
      this.mounted = this.mounted.filter(x => x !== p);
      this.mounted.push(p);
      while (this.mounted.length > MAX_MOUNTED) {
        const victim = this.mounted.find(x => x !== p && x.kind === 'scene' && !x.isPlaying());
        if (!victim) break;
        victim.unmount();
      }
    },
    forget(p) { this.mounted = this.mounted.filter(x => x !== p); },
  };
  let lazyObs = null;
  function observe(p) {
    if (!('IntersectionObserver' in window)) return;
    if (!lazyObs) {
      lazyObs = new IntersectionObserver(entries => {
        entries.forEach(en => {
          const pl = en.target._player;
          if (!pl) return;
          if (en.isIntersecting) pl.mount();
          else if (!pl.isPlaying() && Players.active !== pl) pl.unmount();
        });
      }, { rootMargin: '800px 0px' });
    }
    p.el._player = p;
    lazyObs.observe(p.el);
  }

  // ---- Pip: one shared floating preview ------------------------------------------------------------
  const Pip = {
    el: null, v: null, a: 0, b: 0, owner: null, clip: false, rvfc: null,
    init() {
      this.el = $('#pip'); this.v = $('video', this.el);
      $('.pip-close', this.el).addEventListener('click', e => { e.currentTarget.blur(); this.dismiss(); });
      this.v.addEventListener('timeupdate', () => { if (!('requestVideoFrameCallback' in this.v)) this.check(this.v.currentTime); });
      this.v.addEventListener('play', () => this.frameLoop());
      // draggable position (by the title bar)
      const bar = $('.pip-bar', this.el);
      bar.addEventListener('pointerdown', e => {
        if (e.target.closest('button,a')) return;
        const r = this.el.getBoundingClientRect(), dx = e.clientX - r.left, dy = e.clientY - r.top;
        bar.setPointerCapture(e.pointerId);
        const mv = ev => {
          this.el.style.left = clamp(ev.clientX - dx, 0, innerWidth - r.width) + 'px';
          this.el.style.top = clamp(ev.clientY - dy, 0, innerHeight - 30) + 'px';
          this.el.style.right = 'auto'; this.el.style.bottom = 'auto';
        };
        const up = () => { bar.removeEventListener('pointermove', mv); bar.removeEventListener('pointerup', up); };
        bar.addEventListener('pointermove', mv); bar.addEventListener('pointerup', up);
      });
    },
    visible() { return !this.el.hidden; },
    show(owner, url, a, b, title) {
      if (!url) return;
      this.owner = owner; this.clip = false;
      $('.pip-dl', this.el).hidden = true;
      $('.pip-title', this.el).textContent = (title || '') + '  ' + C.formatRange(a, b);
      this.v.loop = false;
      if (this.v.getAttribute('src') !== url) this.v.src = url;
      this.el.hidden = false;
      this.update(a, b, true);
      this.v.play().catch(() => {});
    },
    showClip(owner, url, name) {
      this.owner = owner; this.clip = true;
      $('.pip-title', this.el).textContent = 'Precise clip ' + name;
      const dl = $('.pip-dl', this.el);
      dl.href = url; dl.setAttribute('download', name); dl.hidden = false;
      this.v.loop = true;
      this.v.src = url;
      this.el.hidden = false;
      this.v.play().catch(() => {});
    },
    update(a, b, force) {
      if (this.clip) return;
      const moved = Math.abs(a - this.a) > 1e-3 || force;
      this.a = a; this.b = Math.max(b, a + 1 / fps());
      $('.pip-title', this.el).textContent = $('.pip-title', this.el).textContent.replace(/[\d.]+(-[\d.]+)?s$/, C.formatRange(a, b));
      if (moved) this.v.currentTime = a;
    },
    check(t) {
      if (this.clip || this.el.hidden) return;
      const tgt = C.loopTarget(t, this.a, this.b, fps());
      if (tgt !== null && !this.v.seeking) this.v.currentTime = tgt;
    },
    frameLoop() {
      if (!('requestVideoFrameCallback' in this.v) || this.rvfc) return;
      const cb = (now, meta) => {
        this.rvfc = null;
        this.check(meta.mediaTime);
        if (!this.v.paused && !this.el.hidden) this.rvfc = this.v.requestVideoFrameCallback(cb);
      };
      this.rvfc = this.v.requestVideoFrameCallback(cb);
    },
    hide(owner) {
      if (owner && this.owner !== owner) return;
      if (this.el.hidden) return;
      this.el.hidden = true;
      this.v.pause();
      this.v.removeAttribute('src');
      this.v.load();
      this.owner = null; this.clip = false;
    },
    dismiss() { if (this.owner) this.owner.pipDismissed = true; this.hide(); },
  };

  // ---- Waveform -----------------------------------------------------------------------------------
  const waveCache = new Map();
  function loadWave(p) {
    if (p.kind !== 'scene' || !p.scene) return;
    const id = p.scene.id;
    if (!waveCache.has(id)) {
      waveCache.set(id, Api.get('/api/waveform/' + encodeURIComponent(id)).catch(() => null));
    }
    waveCache.get(id).then(data => { p.wave = data; p.tl.drawWave(); });
  }

  // ---- Timeline -----------------------------------------------------------------------------------
  class Timeline {
    constructor(p) {
      this.p = p;
      this.lAnim = h('div', { class: 'lane l-anim' });
      this.lCue = h('div', { class: 'lane l-cue' });
      this.lNote = h('div', { class: 'lane l-note' });
      this.canvas = h('canvas', { class: 'wave' });
      this.sel = h('div', { class: 'sel', hidden: true });
      this.cur = h('div', { class: 'cursor' });
      this.hIn = h('div', { class: 'handle h-in', title: 'In: drag (Alt disables snapping)', hidden: true });
      this.hOut = h('div', { class: 'handle h-out', title: 'Out: drag (Alt disables snapping)', hidden: true });
      this.el = h('div', { class: 'tl' }, this.canvas, this.lAnim, this.lCue, this.lNote, this.sel, this.hIn, this.hOut, this.cur);
      this.el.addEventListener('pointerdown', e => {
        if (e.button !== 0 || e.target.closest('.handle')) return;
        const seg = e.target.closest('[data-t]');
        this.p.activate();
        this.p.seek(seg ? +seg.dataset.t : this.xToT(e.clientX));
      });
      this.dragHandle(this.hIn, 'in');
      this.dragHandle(this.hOut, 'out');
    }
    dur() { return this.p.duration() || 1; }
    pct(t) { return (100 * clamp(t, 0, this.dur()) / this.dur()) + '%'; }
    xToT(x) { const r = this.el.getBoundingClientRect(); return clamp((x - r.left) / r.width, 0, 1) * this.dur(); }
    segs() {
      if (this.p.kind === 'full') return (P().timeline || []).map(e => ({ start: e.start, end: e.end, label: e.scene, title: e.scene }));
      return (this.p.scene.anims || []).map(a => ({ start: a.start, end: a.end, label: String(a.n), title: 'anim ' + a.n + ' ' + (a.kind || ''), kind: a.kind }));
    }
    bounds() { return this._b || (this._b = C.boundaries(this.segs())); }
    render() {
      this._b = null;
      this.lAnim.replaceChildren(...this.segs().map(s => h('div', {
        class: 'seg' + (/wait/i.test(s.kind || '') ? ' wait' : ''), title: s.title + '  ' + C.formatRange(s.start, s.end),
        'data-t': s.start, style: `left:${this.pct(s.start)};width:${this.pct(s.end - s.start)}`,
      }, s.label)));
      this.lCue.replaceChildren(...this.p.cues().map(c => h('div', {
        class: 'cue', title: c.text, 'data-t': c.start, style: `left:${this.pct(c.start)};width:${this.pct(c.end - c.start)}`,
      })));
      this.renderNotes(); this.renderMarks(); this.cursor(this.p.time()); this.drawWave();
    }
    renderNotes() {
      const tl = P().timeline || [];
      const marks = [];
      Store.notes.forEach(n => {
        const r = C.parseRange(n.at);
        if (!r) return;
        let a = r.a, b = r.b;
        if (this.p.kind === 'full') {
          const off = C.localToFull(tl, n.scene, 0);
          if (off === null) return;
          a += off; b += off;
        } else if (n.scene !== this.p.scene.id) return;
        marks.push(h('div', {
          class: 'nm ' + (n.status || 'open'), title: `${n.scene} ${n.at}: ${n.note || ''}`, 'data-t': a,
          style: `left:${this.pct(a)};width:${this.pct(b - a)}`,
        }));
      });
      this.lNote.replaceChildren(...marks);
    }
    renderMarks() {
      const p = this.p;
      this.hIn.hidden = p.inM === null;
      this.hOut.hidden = p.outM === null;
      if (p.inM !== null) this.hIn.style.left = this.pct(p.inM);
      if (p.outM !== null) this.hOut.style.left = this.pct(p.outM);
      if (p.inM !== null && p.outM !== null) {
        this.sel.hidden = false;
        this.sel.style.left = this.pct(p.inM);
        this.sel.style.width = this.pct(p.outM - p.inM);
      } else this.sel.hidden = true;
    }
    cursor(t) { this.cur.style.left = this.pct(t || 0); }
    dragHandle(el, which) {
      el.addEventListener('pointerdown', e => {
        if (e.button !== 0) return;
        e.preventDefault(); e.stopPropagation();
        el.setPointerCapture(e.pointerId);
        this.p.activate();
        const move = ev => {
          let t = this.xToT(ev.clientX);
          if (!ev.altKey) t = C.snap(t, this.bounds(), 0.15);
          this.p.setMark(which, t, true);
          const r = this.p.markRange();
          this.p.showPip(r.a, r.b);
        };
        const up = () => {
          el.removeEventListener('pointermove', move);
          el.removeEventListener('pointerup', up);
          el.removeEventListener('pointercancel', up);
          if (!this.p.loopOn) Pip.hide(this.p);
        };
        el.addEventListener('pointermove', move);
        el.addEventListener('pointerup', up);
        el.addEventListener('pointercancel', up);
      });
    }
    drawWave() {
      const data = this.p.wave, cv = this.canvas;
      if (!data || !data.peaks || !data.peaks.length || !cv.isConnected) return;
      const dpr = window.devicePixelRatio || 1;
      const W = Math.max(1, Math.round(cv.clientWidth * dpr)), H = Math.max(1, Math.round(cv.clientHeight * dpr));
      cv.width = W; cv.height = H;
      const g = cv.getContext('2d');
      g.clearRect(0, 0, W, H);
      const cover = data.duration ? Math.min(1, data.duration / this.dur()) : 1;
      const cols = Math.max(1, Math.round(W * cover));
      const pk = C.downsample(data.peaks, cols);
      g.fillStyle = getComputedStyle(document.documentElement).getPropertyValue('--wave').trim() || '#4f6b8f';
      for (let x = 0; x < cols; x++) {
        const v = clamp(pk[x] || 0, 0, 1) * H;
        g.fillRect(x, (H - v) / 2, 1, Math.max(1, v));
      }
    }
  }

  // ---- NoteBox ------------------------------------------------------------------------------------
  class NoteBox {
    constructor(p) {   // p = null -> global box (scene "all")
      this.p = p;
      this.range = h('input', { type: 'text', placeholder: p ? 'at, e.g. 3.20-5.80s (I/O fill this)' : 'at (optional)', class: 'nb-range' });
      this.type = selectOf(TYPES, '', v => v || 'type…');
      this.prio = selectOf(PRIOS, '', v => v || 'priority…');
      this.text = h('textarea', { placeholder: p ? 'Note for this moment… (Ctrl+Enter saves)' : 'General note about the whole video…', class: 'nb-text' });
      this.attach = h('input', { type: 'checkbox', class: 'nb-attach' });
      this.hint = h('div', { class: 'hint' });
      this.saveBtn = btn('Save note', 'Save (Ctrl+Enter)', () => this.save(), 'primary nb-save');
      this.el = h('div', { class: 'notebox' },
        h('div', { class: 'row' }, this.range),
        this.text,
        h('div', { class: 'row' }, this.type, this.prio,
          p ? h('label', { class: 'inline', title: 'Attach the frame at the in mark; after saving you can draw a box or arrow on it' }, this.attach, 'frame') : null,
          h('span', { style: 'flex:1' }), this.saveBtn),
        this.hint);
      this.range.addEventListener('input', () => this.updateHint());
      this.text.addEventListener('keydown', e => {
        if (e.key === 'Enter' && (e.ctrlKey || e.metaKey)) { e.preventDefault(); this.save(); }
      });
    }
    setRange() {
      const p = this.p;
      if (!p) return;
      this.range.value = p.inM === null ? '' : C.formatRange(p.inM, p.outM === null ? p.inM : p.outM);
      this.updateHint();
    }
    // -> {scene, at, t, warn} or {error}
    resolve() {
      const p = this.p, txt = this.range.value.trim();
      if (!p) return { scene: 'all', at: txt };
      if (p.kind === 'scene') {
        const r = C.parseRange(txt);
        return { scene: p.scene.id, at: txt, t: r ? r.a : p.time() };
      }
      let r = C.parseRange(txt);
      if (!r) {
        if (txt) return { error: 'Range must look like 3.2-5.8s (full-video seconds here)' };
        r = { a: p.time(), b: p.time() };
      }
      const tl = P().timeline || [];
      const la = C.fullToLocal(tl, r.a);
      if (!la) return { error: 'No timeline for the full video (run studio stitch)' };
      const e = tl.find(x => x.scene === la.scene);
      let lb = r.b === r.a ? la.local : r.b - e.start, warn = '';
      const lbm = C.fullToLocal(tl, r.b);
      if (lbm && lbm.scene !== la.scene) { warn = `range crosses into ${lbm.scene}; clamped to ${la.scene}`; }
      lb = clamp(lb, la.local, e.end - e.start);
      return { scene: la.scene, at: C.formatRange(la.local, lb), t: la.local, warn };
    }
    updateHint() {
      if (!this.p || this.p.kind !== 'full') return;
      const r = this.resolve();
      this.hint.className = 'hint' + (r.error || r.warn ? ' warn' : '');
      this.hint.textContent = r.error ? r.error : `→ saves as ${r.scene} · ${r.at}${r.warn ? ' (' + r.warn + ')' : ''}`;
    }
    async save() {
      const note = this.text.value.trim();
      if (!note) { toast('Write the note first', true); this.text.focus(); return; }
      const r = this.resolve();
      if (r.error) { toast(r.error, true); return; }
      if (r.warn) toast(r.warn, true);
      const body = { scene: r.scene, at: r.at, note, status: 'open' };
      if (this.type.value) body.type = this.type.value;
      if (this.prio.value) body.priority = this.prio.value;
      this.saveBtn.disabled = true;
      try {
        const created = await Store.mutate(Api.send('POST', '/api/notes', body));
        if (this.p && this.attach.checked && created && created.id && r.scene !== 'all') {
          const withFrame = await Store.mutate(Api.send('POST', '/api/frame', { note_id: created.id, scene: r.scene, t: +(+r.t).toFixed(3), source: 'final' }));
          if (withFrame && withFrame.frame) Draw.open(withFrame);  // box the exact element straight away
        }
        this.text.value = '';
        toast('Note saved' + (created && created.anim ? ` (anim ${created.anim})` : ''));
      } catch (_) { /* toast already shown */ } finally { this.saveBtn.disabled = false; }
    }
  }

  // ---- Player -------------------------------------------------------------------------------------
  class Player {
    constructor(kind, scene) {
      this.kind = kind; this.scene = scene || null;
      this.inM = null; this.outM = null; this.loopOn = false; this.pad = 0; this.pipDismissed = false;
      this.v = null; this.saved = 0; this.queued = null; this.lastTarget = null;
      this.shuttleRate = 0; this.revTimer = null; this.rvfc = null; this.lastCtx = 0;
      this.rate = Store.rate; this.wave = null; this.fullCues = null;
      this.build();
      Players.all.push(this);
      if (kind === 'full') Players.full = this; else Players.byScene.set(scene.id, this);
    }
    get id() { return this.kind === 'full' ? 'full' : this.scene.id; }
    url() { return this.kind === 'full' ? (P().video ? P().video.url : null) : this.scene.movie_url; }
    duration() {
      if (this.v && isFinite(this.v.duration) && this.v.duration > 0) return this.v.duration;
      if (this.kind === 'full') return (P().video && P().video.duration) || 0;
      return this.scene.duration || 0;
    }
    isPlaying() { return !!(this.v && !this.v.paused) || !!this.revTimer; }
    time() {
      if (!this.v) return this.saved;
      if (this.queued !== null) return this.queued;
      if (this.v.seeking && this.lastTarget !== null) return this.lastTarget;
      return this.v.currentTime;
    }
    local() {
      const t = this.time();
      if (this.kind === 'scene') return { scene: this.scene.id, t };
      const l = C.fullToLocal(P().timeline || [], t);
      return l ? { scene: l.scene, t: l.local } : { scene: null, t };
    }
    cues() {
      if (this.kind === 'scene') return this.scene.cues || [];
      if (this.fullCues) return this.fullCues;
      const out = [];
      (P().timeline || []).forEach(e => {
        const s = Store.scene(e.scene);
        (s && s.cues || []).forEach(c => out.push({ text: c.text, start: c.start + e.start, end: c.end + e.start }));
      });
      return out;
    }
    activate() { Players.setActive(this); }

    build() {
      const sc = this.scene;
      this.playBtn = btn('▶', 'Play / pause (Space)', () => this.toggle());
      this.loopBtn = btn('Loop', 'Loop the in/out range (P)', () => this.setLoop(!this.loopOn), 'b-loop');
      this.padSel = selectOf([0, 0.5, 1], 0, v => v ? '±' + v + 's' : 'no pad');
      this.padSel.title = 'Loop pad';
      this.padSel.addEventListener('change', () => { this.padSel.blur(); this.setLoop(this.loopOn, +this.padSel.value); });
      this.rateSel = selectOf(SPEEDS, Store.rate, v => v + '×');
      this.rateSel.title = 'Speed (< >)';
      this.rateSel.addEventListener('change', () => { this.rateSel.blur(); this.setRate(+this.rateSel.value); });
      this.where = h('span', { class: 'where' });
      this.readout = h('span', { class: 'readout' }, '–');
      const controls = h('div', { class: 'controls' },
        this.playBtn,
        btn('−1f', 'Back one frame (←)', () => this.step(-1)),
        btn('+1f', 'Forward one frame (→)', () => this.step(1)),
        btn('I', 'Mark in (I)', () => this.mark('in'), 'b-in'),
        btn('O', 'Mark out (O)', () => this.mark('out'), 'b-out'),
        this.loopBtn, this.padSel, this.rateSel,
        this.kind === 'scene' || P().timeline ? btn('Precise clip', 'Frame-exact clip of the in/out range (server re-encode)', () => this.preciseClip()) : null,
        this.where, this.readout);
      this.ph = h('div', { class: 'ph' }, this.url() ? 'click to load' : (this.kind === 'full' ? 'No full video yet (run studio stitch)' : 'Not rendered yet'));
      this.ph.addEventListener('click', () => { this.mount(); this.activate(); });
      this.stage = h('div', { class: 'stage' }, this.ph);
      this.tl = new Timeline(this);
      this.ctx = h('div', { class: 'ctx' });
      this.nb = new NoteBox(this);

      let head;
      if (this.kind === 'full') {
        head = h('div', { class: 'phead' }, h('h2', {}, 'Full video'),
          h('span', { class: 'goal' }, 'Notes made here are saved against the scene under the cursor, with scene-local times.'));
      } else {
        this.signoff = h('input', { type: 'checkbox', class: 'signoff-cb' });
        this.signoff.checked = !!sc.signed_off;
        this.signoff.addEventListener('change', () => { this.signoff.blur(); signOff(sc.id, this.signoff.checked, this.signoff); });
        this.baBtn = btn('Before / after', 'Compare the previous render with the current one', () => BeforeAfter.open(this.scene), 'b-ba');
        head = h('div', { class: 'phead' },
          h('h3', {}, sc.id), h('span', { class: 'badge' }, sc.cls || ''), sc.state && sc.state !== 'passed'
            ? h('span', { class: 'badge s-open', title: 'studio check is ' + sc.state + ' for this scene' }, 'check ' + sc.state) : null,
          h('span', { class: 'goal', title: sc.goal || '' }, sc.goal || ''),
          this.baBtn,
          h('label', { class: 'signoff', title: 'Looks good: sign this scene off' }, this.signoff, h('span', {}, 'signed off')));
      }
      this.el = h('section', { class: 'player', tabindex: '0', 'data-player': this.id, id: 'p-' + this.id },
        head,
        h('div', { class: 'pbody' },
          h('div', {}, this.stage, controls, this.tl.el),
          h('div', { class: 'side' }, this.ctx, this.nb.el)));
      this.el.addEventListener('pointerdown', () => this.activate(), true);
      this.el.addEventListener('focusin', () => this.activate());
      this.updateBA();
      this.updateCtx(true);
    }

    mount() {
      if (this.v || !this.url()) return;
      const v = h('video', { preload: 'metadata', playsinline: true });
      if (this.kind === 'full' && P().captions_url) {
        v.appendChild(h('track', { kind: 'captions', src: P().captions_url, srclang: 'en', label: 'Captions', default: true }));
      }
      v.src = this.url();
      v.playbackRate = this.rate;
      v.addEventListener('loadedmetadata', () => {
        if (this.saved > 0) this.seek(this.saved);
        this.tl.render();
      });
      v.addEventListener('seeked', () => {
        if (this.queued !== null) { const q = this.queued; this.queued = null; this.lastTarget = q; v.currentTime = q; return; }
        this.lastTarget = null;
        this.onTime(true);
      });
      v.addEventListener('play', () => {
        Players.pauseOthers(this); this.activate(); this.frameLoop(); this.syncPlayBtn();
      });
      v.addEventListener('pause', () => { this.syncPlayBtn(); this.onTime(true); });
      v.addEventListener('timeupdate', () => { if (!('requestVideoFrameCallback' in v) || v.paused) this.onTime(false); });
      v.addEventListener('ended', () => { if (this.loopOn) { const r = this.loopRange(); v.currentTime = r.a; v.play().catch(() => {}); } });
      this.stage.replaceChildren(v);
      this.v = v;
      Players.touch(this);
      loadWave(this);
    }
    unmount() {
      if (!this.v) return;
      const v = this.v;
      this.saved = this.time();
      this.stopRev();
      v.pause();
      v.removeAttribute('src');
      v.querySelectorAll('track').forEach(t => t.remove());
      v.load();
      this.v = null; this.queued = null; this.lastTarget = null; this.rvfc = null;
      this.stage.replaceChildren(this.ph);
      this.syncPlayBtn();
      Players.forget(this);
    }

    frameLoop() {
      const v = this.v;
      if (!v || !('requestVideoFrameCallback' in v) || this.rvfc) return;
      const cb = (now, meta) => {
        this.rvfc = null;
        if (this.v !== v) return;
        this.onTime(false, meta.mediaTime);
        if (!v.paused) this.rvfc = v.requestVideoFrameCallback(cb);
      };
      this.rvfc = v.requestVideoFrameCallback(cb);
    }
    onTime(force, mediaTime) {
      const v = this.v;
      if (!v) return;
      const t = mediaTime !== undefined ? mediaTime : v.currentTime;
      if (this.loopOn && !v.paused && !v.seeking) {
        const r = this.loopRange();
        const tgt = C.loopTarget(t, r.a, r.b, fps());
        if (tgt !== null) v.currentTime = tgt;
      }
      this.tl.cursor(v.seeking && this.lastTarget !== null ? this.lastTarget : t);
      this.updateCtx(force);
    }
    updateCtx(force) {
      const now = performance.now();
      if (!force && now - this.lastCtx < 100) return;
      this.lastCtx = now;
      const t = this.time();
      this.readout.textContent = C.fmtTime(t, fps());
      const loc = this.local();
      const sc = loc.scene ? Store.scene(loc.scene) : null;
      this.where.textContent = this.kind === 'full' && loc.scene ? `${loc.scene} · ${loc.t.toFixed(2)}s` : '';
      if (!sc) { this.ctx.replaceChildren(h('div', { class: 'c-where' }, '–')); return; }
      const cue = C.cueAt(sc.cues || [], loc.t);
      if (!sc._spans) sc._spans = C.beatSpans(sc.beats || [], sc.duration || this.duration());
      const bi = C.beatAt(sc._spans, loc.t);
      const an = C.animAt(sc.anims || [], loc.t);
      const animObj = an === null ? null : (sc.anims || []).find(a => a.n === an);
      const parts = [
        h('div', { class: 'c-where' }, `${sc.id} · ${loc.t.toFixed(2)}s`),
        h('div', { class: 'c-cue', title: cue ? cue.text : '' }, cue ? '“' + cue.text + '”' : h('span', { class: 'muted' }, '(no narration)')),
        h('div', { class: 'c-beat', title: bi >= 0 ? sc._spans[bi].text : '' }, bi >= 0 ? `≈ beat ${bi + 1}/${sc._spans.length}: ${sc._spans[bi].text}` : ''),
        h('div', { class: 'c-anim' }, an === null ? '' : `anim ${an}${animObj && animObj.kind ? ' · ' + animObj.kind : ''}`),
      ];
      this.ctx.replaceChildren(...parts);
    }
    syncPlayBtn() { this.playBtn.textContent = this.v && !this.v.paused ? '❚❚' : '▶'; }

    play() {
      if (!this.v) this.mount();
      if (!this.v) return;
      this.stopRev();
      this.v.play().catch(() => {});
    }
    pause() {
      this.stopRev();
      if (this.v && !this.v.paused) this.v.pause();
    }
    toggle() { if (this.isPlaying()) { this.pause(); this.resetShuttle(); } else { this.resetShuttle(); this.play(); } }
    seek(t) {
      t = clamp(t, 0, this.duration() || t);
      if (!this.v) { this.saved = t; this.tl.cursor(t); this.updateCtx(true); return; }
      if (this.v.seeking) { this.queued = t; } else { this.lastTarget = t; this.v.currentTime = t; }
      this.tl.cursor(t);
      this.updateCtx(true);
    }
    step(frames) {
      this.pause(); this.resetShuttle();
      if (!this.v) this.mount();
      const f = Math.max(0, C.frameOf(this.time(), fps()) + frames);
      this.seek(C.frameTime(f, fps()));
    }
    seekBy(sec) { this.pause(); this.resetShuttle(); if (!this.v) this.mount(); this.seek(this.time() + sec); }
    shuttle(dir) {
      if (!this.v) this.mount();
      if (!this.v) return;
      if (dir > 0) {
        this.stopRev();
        this.shuttleRate = this.shuttleRate > 0 ? Math.min(4, this.shuttleRate * 2) : 1;
        this.v.playbackRate = this.shuttleRate;
        this.v.play().catch(() => {});
      } else {
        // Chromium has no negative playbackRate: emulate reverse with stepped seeks.
        this.shuttleRate = this.shuttleRate < 0 ? Math.max(-4, this.shuttleRate * 2) : -1;
        this.v.pause();
        if (!this.revTimer) {
          this.revTimer = setInterval(() => {
            const t = this.time() + this.shuttleRate * 0.1;
            if (t <= 0) { this.seek(0); this.stopRev(); this.shuttleRate = 0; return; }
            this.seek(t);
          }, 100);
        }
      }
    }
    stopRev() { if (this.revTimer) { clearInterval(this.revTimer); this.revTimer = null; } }
    resetShuttle() {
      this.stopRev();
      this.shuttleRate = 0;
      if (this.v) this.v.playbackRate = this.rate;
    }
    setRate(r) {
      this.rate = r;
      this.rateSel.value = String(r);
      if (this.v && this.shuttleRate <= 0) this.v.playbackRate = r;
    }

    // marks are in this player's own time (full-video seconds for the full player)
    mark(which) { if (!this.v) this.mount(); this.setMark(which, this.time(), false); }
    setMark(which, t, dragging) {
      t = +(+t).toFixed(3);
      if (which === 'in') this.inM = t; else this.outM = t;
      if (this.inM !== null && this.outM !== null && this.outM < this.inM) {
        if (dragging) { if (which === 'in') this.inM = this.outM; else this.outM = this.inM; } else {
          const x = this.inM; this.inM = this.outM; this.outM = x;
        }
      }
      this.onMarks();
    }
    clearMarks() { this.inM = null; this.outM = null; if (this.loopOn) this.setLoop(false); this.onMarks(); }
    onMarks() {
      this.tl.renderMarks();
      this.nb.setRange();
      if (this.loopOn) { const r = this.loopRange(); if (Pip.owner === this && !Pip.clip) Pip.update(r.a, r.b); }
    }
    markRange() {
      const d = this.duration();
      let a = this.inM, b = this.outM;
      if (a === null && b === null) return { a: 0, b: d };
      if (a === null) a = 0;
      if (b === null || b <= a) b = d;
      return { a, b };
    }
    loopRange() { const r = this.markRange(); return C.padRange(r.a, r.b, this.pad, this.duration()); }
    setLoop(on, pad) {
      if (pad !== undefined) { this.pad = pad; this.padSel.value = String(pad); }
      const was = this.loopOn;
      this.loopOn = !!on;
      this.loopBtn.classList.toggle('on', this.loopOn);
      if (this.loopOn) {
        if (!was) this.pipDismissed = false;
        if (!this.v) this.mount();
        const r = this.loopRange();
        this.seek(r.a);
        this.play();
        this.showPip(r.a, r.b);
      } else {
        Pip.hide(this);
      }
    }
    showPip(a, b) {
      if (this.pipDismissed && this.loopOn) return;
      if (Pip.visible() && Pip.owner === this && !Pip.clip) Pip.update(a, b);
      else Pip.show(this, this.url(), a, b, this.id);
    }
    preciseClip() {
      if (this.inM === null || this.outM === null || this.outM <= this.inM) { toast('Mark in (I) and out (O) first', true); return; }
      let scene, a, b;
      if (this.kind === 'scene') { scene = this.scene.id; a = this.inM; b = this.outM; } else {
        const r = this.nb.resolve();
        const pr = C.parseRange(r.at || '');
        if (r.error || !pr) { toast(r.error || 'Bad range', true); return; }
        scene = r.scene; a = pr.a; b = pr.b;
      }
      const url = `/clip/${encodeURIComponent(scene)}?a=${a.toFixed(3)}&b=${b.toFixed(3)}`;
      Pip.showClip(this, url, `${scene}_${a.toFixed(2)}-${b.toFixed(2)}.mp4`);
    }
    updateBA() {
      if (!this.baBtn) return;
      const done = Store.notes.some(n => n.scene === this.scene.id && n.status === 'done');
      this.baBtn.hidden = !(this.scene.prev_url && done);
    }
    refreshScene(sc) {   // project reloaded
      const oldUrl = this.url();
      this.scene = sc;
      if (this.signoff) this.signoff.checked = !!sc.signed_off;
      if (this.v && this.url() !== oldUrl) {
        const t = this.time(), wasPlaying = !this.v.paused;
        this.unmount(); this.saved = t; this.mount();
        if (wasPlaying) this.play();
      }
      this.tl.render(); this.updateBA();
    }
  }

  // ---- sign-off + header --------------------------------------------------------------------------
  async function signOff(sceneId, ok, cb) {
    try {
      const r = await Store.mutate(Api.send('POST', '/api/signoff', { scene: sceneId, ok }));
      const set = new Set((r && r.signed_off) || []);
      (P().scenes || []).forEach(s => { s.signed_off = set.has(s.id); });
      Players.byScene.forEach((p, id) => { if (p.signoff) p.signoff.checked = set.has(id); });
      renderProgress();
    } catch (_) { if (cb) cb.checked = !ok; }
  }
  function renderProgress() {
    const pr = C.progress(P().scenes || []);
    $('#prog-fill').style.width = pr.pct + '%';
    $('#prog-text').textContent = `${pr.done}/${pr.total} scenes signed off`;
  }
  function renderReviseBtn() {
    $('#revise-btn').textContent = `Copy ${C.reviseCmd(P().slug)} (${C.openCount(Store.notes)} open)`;
  }
  async function copyText(text) {
    try { await navigator.clipboard.writeText(text); return true; } catch (_) { /* fall back */ }
    const ta = h('textarea', { style: 'position:fixed;left:-9999px;top:0' });
    ta.value = text;
    document.body.appendChild(ta);
    ta.select();
    let ok = false;
    try { ok = document.execCommand('copy'); } catch (_) { ok = false; }
    ta.remove();
    return ok;
  }
  function initHeader() {
    const pj = P();
    document.title = 'Review · ' + (pj.title || pj.slug);
    $('#title').textContent = pj.title || pj.slug;
    $('#revise-btn').addEventListener('click', async e => {
      e.currentTarget.blur();
      const cmd = C.reviseCmd(pj.slug);
      const copied = await copyText(cmd);
      try {
        const r = await Api.send('POST', '/api/revise-request', {});
        toast(`${copied ? 'Copied' : 'Could not copy'} "${cmd}" · ${r && r.open !== undefined ? r.open : C.openCount(Store.notes)} open notes flagged for revise`);
      } catch (_) { /* toast shown */ }
    });
    const sp = $('#speed');
    sp.addEventListener('change', () => {
      sp.blur();
      Store.rate = +sp.value;
      Players.all.forEach(p => p.setRate(Store.rate));
    });
    $('#help-btn').addEventListener('click', e => { e.currentTarget.blur(); $('#help').hidden = !$('#help').hidden; });
    renderProgress();
  }
  function cycleSpeed(dir) {
    const i = SPEEDS.indexOf(Store.rate);
    Store.rate = SPEEDS[clamp((i < 0 ? 1 : i) + dir, 0, SPEEDS.length - 1)];
    $('#speed').value = String(Store.rate);
    Players.all.forEach(p => p.setRate(Store.rate));
    toast('Speed ' + Store.rate + '×');
  }

  // ---- NoteList -----------------------------------------------------------------------------------
  const Notes = {
    cards: new Map(),     // id -> {json, el}
    editing: new Map(),   // id -> {base, el}
    init() {
      const fs = $('#f-scene');
      fs.appendChild(h('option', { value: 'all' }, 'all (general)'));
      (P().scenes || []).forEach(s => fs.appendChild(h('option', { value: s.id }, s.id)));
      [['#f-scene', 'scene'], ['#f-status', 'status'], ['#f-type', 'type']].forEach(([sel, key]) => {
        $(sel).addEventListener('change', e => { Store.filters[key] = e.target.value; e.target.blur(); this.render(); });
      });
      $('#prev-note').addEventListener('click', e => { e.currentTarget.blur(); this.neighbor(-1); });
      $('#next-note').addEventListener('click', e => { e.currentTarget.blur(); this.neighbor(1); });
    },
    sorted() {
      const order = new Map((P().scenes || []).map((s, i) => [s.id, i]));
      return C.filterNotes(Store.notes, Store.filters).slice().sort((x, y) => {
        const ox = x.scene === 'all' ? -1 : (order.has(x.scene) ? order.get(x.scene) : 1e6);
        const oy = y.scene === 'all' ? -1 : (order.has(y.scene) ? order.get(y.scene) : 1e6);
        if (ox !== oy) return ox - oy;
        const rx = C.parseRange(x.at), ry = C.parseRange(y.at);
        return (rx ? rx.a : 1e9) - (ry ? ry.a : 1e9);
      });
    },
    render() {
      const list = $('#note-list');
      const notes = this.sorted();
      const live = new Set(Store.notes.map(n => n.id));
      const els = notes.map(n => {
        const json = JSON.stringify(n);
        const ed = this.editing.get(n.id);
        if (ed) {
          $('.changed', ed.el).hidden = ed.base === json;
          return ed.el;
        }
        const c = this.cards.get(n.id);
        if (c && c.json === json) return c.el;
        const el = this.card(n);
        this.cards.set(n.id, { json, el });
        return el;
      });
      // editing cards whose note vanished from disk stay, flagged
      this.editing.forEach((ed, id) => {
        if (!live.has(id)) { const w = $('.changed', ed.el); w.hidden = false; w.textContent = 'deleted on disk'; }
      });
      for (const id of this.cards.keys()) if (!live.has(id)) this.cards.delete(id);
      // minimal DOM moves so a focused editor is never detached
      els.forEach((el, i) => { if (list.children[i] !== el) list.insertBefore(el, list.children[i] || null); });
      while (list.children.length > els.length) list.lastElementChild.remove();
      $('#notes-count').textContent = `${notes.length}/${Store.notes.length} · ${C.openCount(Store.notes)} open`;
    },
    frameUrl(n, annotated) {
      if (!n.frame) return null;
      let name = String(n.frame).split('/').pop();
      if (annotated) name = name.replace(/\.png$/i, '') + '.annotated.png';
      return '/media/frames/' + encodeURIComponent(name) + '?v=' + hash(JSON.stringify([n.frame, n.boxes || []]));
    },
    card(n) {
      const st = n.status || 'open';
      const hasBoxes = n.boxes && n.boxes.length;
      const thumb = n.frame ? h('img', {
        class: 'thumb', alt: 'frame', loading: 'lazy', title: 'Click to draw on this frame',
        src: this.frameUrl(n, hasBoxes), onclick: () => Draw.open(n),
      }) : null;
      if (thumb && hasBoxes) thumb.addEventListener('error', () => { thumb.src = this.frameUrl(n, false); }, { once: true });
      const acts = [
        n.scene !== 'all' ? btn('Jump', 'Jump to this moment', () => this.jump(n)) : null,
        btn('Edit', 'Edit this note', () => this.edit(n)),
        n.frame ? btn('Draw', 'Draw on the frame', () => Draw.open(n)) : null,
        st === 'done' ? btn('Accept', 'The fix is good', () => this.setStatus(n, 'accepted'), 'b-accept') : null,
        st === 'done' ? btn("Won't fix", 'Close without a change', () => this.setStatus(n, 'wontfix'), 'b-wontfix') : null,
        st !== 'open' ? btn('Reopen', 'Set back to open', () => this.setStatus(n, 'open'), 'b-reopen') : null,
        btn('Delete', 'Delete this note', () => this.remove(n), 'danger b-delete'),
      ];
      return h('div', { class: 'ncard st-' + st, 'data-id': n.id },
        h('div', { class: 'changed', hidden: true }, 'changed on disk'),
        h('div', { class: 'meta' },
          h('span', { class: 'badge scene' }, n.scene),
          n.at ? h('span', { class: 'badge at' }, n.at) : null,
          n.anim ? h('span', { class: 'badge', title: 'animation numbers (studio timeline)' }, 'anim ' + n.anim) : null,
          n.type ? h('span', { class: 'badge' }, n.type) : null,
          n.priority ? h('span', { class: 'badge p-' + n.priority }, n.priority) : null,
          h('span', { class: 'badge status s-' + st }, st),
          h('span', { class: 'muted', style: 'margin-left:auto;font-size:11px' }, n.id || '')),
        thumb,
        h('div', { class: 'text' }, n.note || ''),
        n.reply ? h('div', { class: 'reply' }, n.reply) : null,
        h('div', { class: 'acts' }, acts));
    },
    edit(n) {
      if (this.editing.has(n.id)) return;
      const base = JSON.stringify(n);
      const text = h('textarea', {}); text.value = n.note || '';
      const at = h('input', { type: 'text', placeholder: 'at' }); at.value = n.at || '';
      const type = selectOf(TYPES, n.type || '', v => v || 'type…');
      const prio = selectOf(PRIOS, n.priority || '', v => v || 'priority…');
      const old = this.cards.get(n.id);
      const el = h('div', { class: 'ncard editing', 'data-id': n.id },
        h('div', { class: 'changed', hidden: true }, 'changed on disk: saving will overwrite it'),
        h('div', { class: 'meta' }, h('span', { class: 'badge scene' }, n.scene), h('span', { class: 'muted' }, 'editing ' + n.id)),
        h('div', { class: 'edit' },
          text, h('div', { class: 'row', style: 'display:flex;gap:4px' }, at, type, prio),
          h('div', { class: 'acts' },
            btn('Save', 'Save changes', async () => {
              const body = { note: text.value.trim(), at: at.value.trim(), type: type.value, priority: prio.value };
              try {
                this.editing.delete(n.id);
                await Store.mutate(Api.send('PATCH', '/api/notes/' + encodeURIComponent(n.id), body));
              } catch (_) { this.editing.set(n.id, { base, el }); }
            }, 'primary b-save'),
            btn('Cancel', 'Discard changes', () => { this.editing.delete(n.id); this.cards.delete(n.id); this.render(); }))));
      this.editing.set(n.id, { base, el });
      if (old && old.el.parentNode) old.el.replaceWith(el);
      this.cards.delete(n.id);
      text.focus();
    },
    async setStatus(n, status) {
      try { await Store.mutate(Api.send('PATCH', '/api/notes/' + encodeURIComponent(n.id), { status })); } catch (_) { /* toast */ }
    },
    async remove(n) {
      if (!window.confirm(`Delete note ${n.id}?\n\n${n.note || ''}`)) return;
      try { await Store.mutate(Api.send('DELETE', '/api/notes/' + encodeURIComponent(n.id))); } catch (_) { /* toast */ }
    },
    jump(n) {
      const p = Players.byScene.get(n.scene);
      if (!p) return;
      p.el.scrollIntoView({ block: 'center', behavior: 'smooth' });
      p.mount();
      p.activate();
      const sc = p.scene;
      let r = C.parseRange(n.at);
      const m = /^\s*(anim|beat)\s+(\d+)/i.exec(n.at || '');
      if (!r && m && m[1].toLowerCase() === 'anim') {
        const a = (sc.anims || []).find(x => x.n === +m[2]);
        if (a) r = { a: a.start, b: a.end };
      } else if (!r && m) {
        const sp = C.beatSpans(sc.beats || [], sc.duration || p.duration())[+m[2] - 1];
        if (sp) r = { a: sp.start, b: sp.end };
      }
      if (!r) return;
      p.inM = r.a; p.outM = r.b > r.a ? r.b : null;
      p.onMarks();
      p.pause();
      p.seek(r.a);
    },
    neighbor(dir) {
      const p = Players.active || Players.full;
      if (!p) return;
      const loc = p.local();
      if (!loc.scene) return;
      const order = (P().scenes || []).map(s => s.id);
      const n = C.noteNeighbor(C.filterNotes(Store.notes, { status: Store.filters.status, type: Store.filters.type }),
        loc.scene, loc.t, dir, order, this.curNote);
      if (!n) { toast(dir > 0 ? 'No more notes after this point' : 'No notes before this point'); return; }
      this.curNote = n.id;
      if (p.kind === 'full') {
        const r = C.parseRange(n.at), off = C.localToFull(P().timeline || [], n.scene, 0);
        if (off === null) { this.jump(n); return; }
        p.inM = r.a + off; p.outM = r.b > r.a ? r.b + off : null; p.onMarks(); p.pause(); p.seek(r.a + off);
      } else this.jump(n);
      const card = $(`#note-list [data-id="${CSS.escape(n.id)}"]`);
      if (card) card.scrollIntoView({ block: 'nearest' });
    },
  };

  // ---- DrawModal ----------------------------------------------------------------------------------
  const Draw = {
    el: null, cv: null, g: null, img: null, note: null, boxes: [], drag: null,
    init() {
      this.el = $('#draw-modal'); this.cv = $('canvas', this.el); this.g = this.cv.getContext('2d');
      $('.d-close', this.el).addEventListener('click', () => this.close());
      $('.d-undo', this.el).addEventListener('click', e => { e.currentTarget.blur(); this.boxes.pop(); this.redraw(); });
      $('.d-save', this.el).addEventListener('click', e => { e.currentTarget.blur(); this.save(); });
      this.cv.addEventListener('pointerdown', e => {
        if (!this.img) return;
        this.cv.setPointerCapture(e.pointerId);
        const q = this.pt(e);
        this.drag = { kind: this.tool(), x0: q.x, y0: q.y, x1: q.x, y1: q.y };
      });
      this.cv.addEventListener('pointermove', e => {
        if (!this.drag) return;
        const q = this.pt(e); this.drag.x1 = q.x; this.drag.y1 = q.y; this.redraw();
      });
      const end = () => {
        const d = this.drag;
        this.drag = null;
        if (d && (Math.abs(d.x1 - d.x0) > 0.005 || Math.abs(d.y1 - d.y0) > 0.005)) this.boxes.push(d);
        this.redraw();
      };
      this.cv.addEventListener('pointerup', end);
      this.cv.addEventListener('pointercancel', end);
    },
    isOpen() { return !this.el.hidden; },
    tool() { const r = this.el.querySelector('input[name=draw-tool]:checked'); return r ? r.value : 'rect'; },
    pt(e) {  // pointer -> normalized 0..1, using the rect scale of the displayed canvas
      const r = this.cv.getBoundingClientRect();
      return { x: clamp((e.clientX - r.left) / r.width, 0, 1), y: clamp((e.clientY - r.top) / r.height, 0, 1) };
    },
    open(n) {
      if (!n.frame) { toast('This note has no frame yet', true); return; }
      this.note = n;
      this.boxes = (n.boxes || []).map(b => Object.assign({}, b));
      this.img = null;
      const img = new Image();
      img.onload = () => {
        this.img = img;
        this.cv.width = img.naturalWidth; this.cv.height = img.naturalHeight;
        this.redraw();
      };
      img.onerror = () => toast('Could not load the frame image', true);
      img.src = Notes.frameUrl(n, false);
      this.el.hidden = false;
    },
    close() { this.el.hidden = true; this.note = null; this.img = null; this.drag = null; },
    redraw() {
      const g = this.g, W = this.cv.width, H = this.cv.height;
      g.clearRect(0, 0, W, H);
      if (this.img) g.drawImage(this.img, 0, 0);
      const lw = Math.max(2, Math.round(W / 300));
      g.strokeStyle = '#ff3b4e'; g.fillStyle = '#ff3b4e'; g.lineWidth = lw;
      this.boxes.concat(this.drag ? [this.drag] : []).forEach(b => {
        const x0 = b.x0 * W, y0 = b.y0 * H, x1 = b.x1 * W, y1 = b.y1 * H;
        if (b.kind === 'arrow') {
          g.beginPath(); g.moveTo(x0, y0); g.lineTo(x1, y1); g.stroke();
          const ang = Math.atan2(y1 - y0, x1 - x0), L = lw * 6;
          g.beginPath(); g.moveTo(x1, y1);
          g.lineTo(x1 - L * Math.cos(ang - 0.45), y1 - L * Math.sin(ang - 0.45));
          g.lineTo(x1 - L * Math.cos(ang + 0.45), y1 - L * Math.sin(ang + 0.45));
          g.closePath(); g.fill();
        } else g.strokeRect(Math.min(x0, x1), Math.min(y0, y1), Math.abs(x1 - x0), Math.abs(y1 - y0));
      });
    },
    async save() {
      if (!this.note || !this.img) return;
      const r4 = v => Math.round(v * 1e4) / 1e4;
      const boxes = this.boxes.map(b => ({ kind: b.kind, x0: r4(b.x0), y0: r4(b.y0), x1: r4(b.x1), y1: r4(b.y1) }));
      try {
        await Store.mutate(Api.send('POST', '/api/frame/' + encodeURIComponent(this.note.id) + '/annotated',
          { png: this.cv.toDataURL('image/png'), boxes }));
        toast('Annotated frame saved');
        this.close();
      } catch (_) { /* toast */ }
    },
  };

  // ---- BeforeAfter --------------------------------------------------------------------------------
  const BeforeAfter = {
    el: null, before: null, after: null, rvfc: null,
    init() {
      this.el = $('#ba-modal'); this.before = $('.ba-before', this.el); this.after = $('.ba-after', this.el);
      $('.ba-close', this.el).addEventListener('click', () => this.close());
      $('.ba-play', this.el).addEventListener('click', e => { e.currentTarget.blur(); if (this.after.paused) this.after.play().catch(() => {}); else this.after.pause(); });
      const m = this.after, s = this.before;
      m.addEventListener('play', () => { this.follow(true); this.loop(); });
      m.addEventListener('pause', () => { s.pause(); this.follow(true); });
      m.addEventListener('seeked', () => this.follow(true));
      m.addEventListener('ratechange', () => { s.playbackRate = m.playbackRate; });
      m.addEventListener('timeupdate', () => this.follow(false));
    },
    isOpen() { return !this.el.hidden; },
    follow(hard) {
      const m = this.after, s = this.before;
      if (!s.getAttribute('src')) return;
      const sd = isFinite(s.duration) ? s.duration : Infinity;
      if (m.currentTime >= sd) { s.pause(); if (hard) s.currentTime = Math.max(0, sd - 0.01); return; }
      if (hard || Math.abs(s.currentTime - m.currentTime) > 2 / fps()) s.currentTime = Math.min(m.currentTime, sd);
      if (!m.paused && s.paused) s.play().catch(() => {});
    },
    loop() {
      const m = this.after;
      if (!('requestVideoFrameCallback' in m) || this.rvfc) return;
      const cb = () => { this.rvfc = null; this.follow(false); if (!m.paused && this.isOpen()) this.rvfc = m.requestVideoFrameCallback(cb); };
      this.rvfc = m.requestVideoFrameCallback(cb);
    },
    open(sc) {
      Players.pauseOthers(null);
      $('.ba-title', this.el).textContent = 'Before / after · ' + sc.id;
      this.before.src = sc.prev_url; this.after.src = sc.movie_url;
      this.after.playbackRate = Store.rate;
      const done = Store.notes.find(n => n.scene === sc.id && n.status === 'done' && C.parseRange(n.at));
      const t0 = done ? Math.max(0, C.parseRange(done.at).a - 0.5) : 0;
      this.after.addEventListener('loadedmetadata', () => { this.after.currentTime = t0; }, { once: true });
      this.el.hidden = false;
    },
    close() {
      this.el.hidden = true;
      [this.before, this.after].forEach(v => { v.pause(); v.removeAttribute('src'); v.load(); });
    },
  };

  // ---- keyboard -----------------------------------------------------------------------------------
  function onKey(e) {
    const modal = Draw.isOpen() ? Draw : BeforeAfter.isOpen() ? BeforeAfter : null;
    if (modal) {
      if (e.key === 'Escape') { e.preventDefault(); e.stopPropagation(); modal.close(); }
      return;
    }
    const tg = e.target;
    if (tg && tg.closest && tg.closest('input, textarea, select, [contenteditable=""], [contenteditable="true"]')) return;
    if (e.ctrlKey || e.metaKey) return;
    const p = Players.active || Players.full;
    let done = true;
    const k = e.key.length === 1 ? e.key.toLowerCase() : e.key;
    if (e.key === 'Escape') {
      if (Pip.visible()) Pip.dismiss();
      else if (p) p.clearMarks();
    } else if (e.key === '<' || e.key === ',') cycleSpeed(-1);
    else if (e.key === '>' || e.key === '.') cycleSpeed(1);
    else if (e.key === '[') Notes.neighbor(-1);
    else if (e.key === ']') Notes.neighbor(1);
    else if (!p) done = false;
    else if (k === ' ') p.toggle();
    else if (k === 'k') { p.pause(); p.resetShuttle(); }
    else if (k === 'i') p.mark('in');
    else if (k === 'o') p.mark('out');
    else if (k === 'ArrowLeft') { if (e.shiftKey) p.seekBy(-1); else p.step(-1); }
    else if (k === 'ArrowRight') { if (e.shiftKey) p.seekBy(1); else p.step(1); }
    else if (k === 'j') p.shuttle(-1);
    else if (k === 'l') p.shuttle(1);
    else if (k === 'p') p.setLoop(!p.loopOn);
    else if (k === 'n') { p.nb.text.focus(); }
    else done = false;
    if (done) { e.preventDefault(); e.stopPropagation(); }
  }

  // ---- project reload (after /revise re-rendered) -------------------------------------------------
  async function reloadProject() {
    const pj = await Api.get('/api/project');
    const oldFull = P().video && P().video.url;
    Store.project = pj;
    Store.notes = pj.notes || Store.notes;
    (pj.scenes || []).forEach(sc => { const p = Players.byScene.get(sc.id); if (p) p.refreshScene(sc); });
    const f = Players.full;
    if (f && f.v && pj.video && pj.video.url !== oldFull) { const t = f.time(); f.unmount(); f.saved = t; f.mount(); }
    if (f) f.tl.render();
    renderProgress();
    Store.emit('notes');
  }

  // ---- boot ---------------------------------------------------------------------------------------
  async function init() {
    Pip.init(); Draw.init(); BeforeAfter.init();
    try { await Store.load(); } catch (e) {
      $('#col').prepend(h('div', { class: 'card' }, 'Could not load /api/project: ' + e.message));
      return;
    }
    const pj = P();
    initHeader();
    const gnb = new NoteBox(null);
    $('#global-note').appendChild(gnb.el);

    const full = new Player('full', null);
    $('#full').appendChild(full.el);
    full.tl.render();
    if (pj.video && pj.video.url) full.mount();
    if (pj.captions_url) {
      fetch(pj.captions_url).then(r => r.ok ? r.text() : '').then(t => {
        const cues = C.parseSubs(t);
        if (cues.length) { full.fullCues = cues; full.tl.render(); }
      }).catch(() => {});
    }
    const sc = $('#scenes');
    (pj.scenes || []).forEach(s => {
      const p = new Player('scene', s);
      sc.appendChild(p.el);
      p.tl.render();
      observe(p);
    });
    Players.setActive(full);
    Notes.init();

    Store.on('notes', () => {
      Notes.render();
      Players.all.forEach(p => { p.tl.renderNotes(); p.updateBA(); });
      renderReviseBtn();
    });
    Store.emit('notes');

    document.addEventListener('keydown', onKey, true);
    let focusPrev = null;
    window.addEventListener('focus', debounce(async () => {
      focusPrev = new Map(Store.notes.map(n => [n.id, n.status]));
      try {
        await Store.refreshNotes();
        if (Store.notes.some(n => n.status === 'done' && focusPrev.get(n.id) !== 'done')) await reloadProject();
      } catch (_) { /* toast */ }
    }, 500));
    window.addEventListener('resize', debounce(() => Players.all.forEach(p => { p.tl.drawWave(); }), 200));
    // test hook: lets the smoke test find players without poking at internals
    window.__review = { Store, Players, Pip };
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init); else init();
})();
