/* manim-studio review UI: pure helpers (no DOM). Unit-tested by tests/js/core.test.js. */
(function () {
  'use strict';
  var Core = {};

  function num(x) { return typeof x === 'number' && isFinite(x); }

  // ---- frames and time -------------------------------------------------------------------------
  Core.frameOf = function (t, fps) { return Math.floor(t * fps + 1e-6); };
  Core.frameTime = function (f, fps) { return (f + 0.5) / fps; };
  Core.fmtTime = function (t, fps) {
    if (!num(t) || t < 0) return '–';
    var s = t.toFixed(2) + 's';
    return num(fps) && fps > 0 ? s + ' · f' + Core.frameOf(t, fps) : s;
  };

  // ---- full video <-> scene-local ------------------------------------------------------------
  // Later scene wins inside a crossfade overlap: use the LAST entry with start <= t.
  Core.fullToLocal = function (timeline, t) {
    if (!timeline || !timeline.length || !num(t)) return null;
    var e = timeline[0];
    for (var i = 0; i < timeline.length; i++) {
      if (timeline[i].start <= t) e = timeline[i];
    }
    var len = Math.max(0, e.end - e.start);
    var local = Math.min(Math.max(t - e.start, 0), len);
    return { scene: e.scene, local: local };
  };
  Core.localToFull = function (timeline, scene, local) {
    if (!timeline) return null;
    for (var i = 0; i < timeline.length; i++) {
      if (timeline[i].scene === scene) return timeline[i].start + (num(local) ? local : 0);
    }
    return null;
  };

  // ---- anims, cues, beats -----------------------------------------------------------------------
  Core.animAt = function (anims, t) {
    if (!anims || !num(t)) return null;
    for (var i = 0; i < anims.length; i++) {
      if (anims[i].start <= t && t < anims[i].end) return anims[i].n;
    }
    return null;
  };
  Core.animsIn = function (anims, a, b) {
    if (!anims) return [];
    if (a > b) { var x = a; a = b; b = x; }
    if (a === b) { var n = Core.animAt(anims, a); return n === null ? [] : [n]; }
    var out = [];
    for (var i = 0; i < anims.length; i++) {
      if (anims[i].start < b && anims[i].end > a) out.push(anims[i].n);
    }
    return out;
  };
  Core.animLabel = function (ns) {
    if (!ns || !ns.length) return '';
    var lo = Math.min.apply(null, ns), hi = Math.max.apply(null, ns);
    return lo === hi ? String(lo) : lo + '-' + hi;
  };
  Core.cueAt = function (cues, t) {
    if (!cues || !num(t)) return null;
    for (var i = 0; i < cues.length; i++) {
      if (cues[i].start <= t && t < cues[i].end) return cues[i];
    }
    return null;
  };
  function beatText(b) {
    if (typeof b === 'string') return b;
    if (b && typeof b === 'object') return String(b.text || b.beat || '');
    return '';
  }
  function wordCount(s) {
    // ignore a leading rough-timing prefix like "0-2s:"
    s = s.replace(/^\s*[\d.]+\s*(?:[-–]\s*[\d.]+)?\s*s?\s*:\s*/, '');
    var w = s.trim().split(/\s+/).filter(Boolean).length;
    return Math.max(1, w);
  }
  Core.beatSpans = function (beats, duration) {
    if (!beats || !beats.length || !num(duration) || duration <= 0) return [];
    var weights = beats.map(function (b) { return wordCount(beatText(b)); });
    var total = weights.reduce(function (s, w) { return s + w; }, 0);
    var spans = [], t = 0;
    for (var i = 0; i < beats.length; i++) {
      var end = i === beats.length - 1 ? duration : t + duration * weights[i] / total;
      spans.push({ i: i, start: t, end: end, text: beatText(beats[i]) });
      t = end;
    }
    return spans;
  };
  Core.beatAt = function (spans, t) {
    if (!spans || !spans.length || !num(t)) return -1;
    for (var i = 0; i < spans.length; i++) {
      if (spans[i].start <= t && t < spans[i].end) return spans[i].i;
    }
    var last = spans[spans.length - 1];
    return t >= last.end && t - last.end < 1e-6 ? last.i : -1;
  };

  // ---- range marks, snapping, looping ---------------------------------------------------------
  Core.boundaries = function (anims) {
    var seen = {}, out = [];
    (anims || []).forEach(function (a) {
      [a.start, a.end].forEach(function (v) {
        if (num(v) && !seen[v]) { seen[v] = true; out.push(v); }
      });
    });
    return out.sort(function (x, y) { return x - y; });
  };
  Core.snap = function (t, bounds, tol) {
    if (tol === undefined) tol = 0.15;
    var best = t, bd = Infinity;
    (bounds || []).forEach(function (b) {
      var d = Math.abs(b - t);
      if (d <= tol + 1e-9 && d < bd) { bd = d; best = b; }
    });
    return best;
  };
  Core.padRange = function (a, b, pad, dur) {
    if (a > b) { var x = a; a = b; b = x; }
    pad = pad || 0;
    var lo = Math.max(0, a - pad), hi = b + pad;
    if (num(dur)) { hi = Math.min(dur, hi); lo = Math.min(lo, dur); }
    return { a: lo, b: Math.max(lo, hi) };
  };
  Core.loopTarget = function (t, a, b, fps) {
    var half = num(fps) && fps > 0 ? 0.5 / fps : 0;
    if (t >= b - half || t < a - 0.25) return a;
    return null;
  };

  // ---- "at" strings ---------------------------------------------------------------------------
  var NUM = '(\\d+(?:\\.\\d+)?|\\.\\d+)';
  var RE_RANGE = new RegExp('^\\s*(?:at\\s*)?' + NUM + '\\s*s?\\s*(?:-|–|—|to)\\s*' + NUM + '\\s*s?\\s*$', 'i');
  var RE_ONE = new RegExp('^\\s*(?:at\\s*)?' + NUM + '\\s*s?\\s*$', 'i');
  Core.parseRange = function (s) {
    if (typeof s === 'number') return num(s) && s >= 0 ? { a: s, b: s } : null;
    if (typeof s !== 'string') return null;
    var m = RE_RANGE.exec(s);
    if (m) {
      var a = parseFloat(m[1]), b = parseFloat(m[2]);
      if (!num(a) || !num(b)) return null;
      return a <= b ? { a: a, b: b } : { a: b, b: a };
    }
    m = RE_ONE.exec(s);
    if (m) {
      var v = parseFloat(m[1]);
      return num(v) ? { a: v, b: v } : null;
    }
    return null;
  };
  Core.formatRange = function (a, b) {
    if (b === undefined || b === null || !num(b) || Math.abs(b - a) < 0.005) return a.toFixed(2) + 's';
    if (a > b) { var x = a; a = b; b = x; }
    return a.toFixed(2) + '-' + b.toFixed(2) + 's';
  };

  // ---- subtitles (SRT + WebVTT) ----------------------------------------------------------------
  var RE_TS = /(?:(\d+):)?(\d{1,2}):(\d{2})[,.](\d{1,3})/;
  function ts(s) {
    var m = RE_TS.exec(s);
    if (!m) return NaN;
    var ms = m[4];
    while (ms.length < 3) ms += '0';
    return (m[1] ? +m[1] : 0) * 3600 + (+m[2]) * 60 + (+m[3]) + (+ms) / 1000;
  }
  Core.parseSubs = function (text) {
    if (!text) return [];
    text = String(text).replace(/^﻿/, '').replace(/\r\n?/g, '\n');
    var blocks = text.split(/\n[ \t]*\n+/), out = [];
    blocks.forEach(function (blk) {
      var lines = blk.split('\n').filter(function (l, i) { return i > 0 || l.trim() !== ''; });
      while (lines.length && lines[0].trim() === '') lines.shift();
      if (!lines.length) return;
      var head = lines[0].trim();
      if (/^(WEBVTT|NOTE|STYLE|REGION)\b/.test(head) && head.indexOf('-->') < 0) return;
      var k = -1;
      for (var i = 0; i < lines.length; i++) if (lines[i].indexOf('-->') >= 0) { k = i; break; }
      if (k < 0) return;
      var parts = lines[k].split('-->');
      var start = ts(parts[0]), end = ts(parts[1]);
      if (!num(start) || !num(end)) return;
      var body = lines.slice(k + 1).join('\n').trim();
      out.push({ text: body, start: start, end: end });
    });
    return out;
  };

  // ---- notes ------------------------------------------------------------------------------------
  Core.filterNotes = function (notes, f) {
    f = f || {};
    return (notes || []).filter(function (n) {
      if (f.scene && n.scene !== f.scene) return false;
      if (f.status && (n.status || 'open') !== f.status) return false;
      if (f.type && (n.type || '') !== f.type) return false;
      return true;
    });
  };
  // Previous/next timed note in viewing order: by scene (in `order`, storyboard order), then time, then list
  // position. Starts from `cur` (the note last jumped to) when the playhead is still on it, so notes at the same
  // moment are all visited; otherwise from the playhead (`scene`, `t`). No wrap-around: null at either end.
  // Without `order` it only looks inside `scene`.
  Core.noteNeighbor = function (notes, scene, t, dir, order, cur) {
    var SPAN = 1e6;  // sort key = scene index * SPAN + seconds (no scene is a million seconds long)
    var key = function (sc, sec) { return (order ? order.indexOf(sc) * SPAN : 0) + sec; };
    var list = (notes || []).map(function (n, i) { return { n: n, i: i, r: Core.parseRange(n.at) }; })
      .filter(function (x) { return x.r && (order ? order.indexOf(x.n.scene) >= 0 : !scene || x.n.scene === scene); })
      .map(function (x) { return { n: x.n, i: x.i, a: key(x.n.scene, x.r.a) }; });
    list.sort(function (x, y) { return x.a - y.a || x.i - y.i; });
    var eps = 1e-3, now = key(scene, t), i;
    for (i = 0; i < list.length; i++) {
      if (cur && list[i].n.id === cur && Math.abs(list[i].a - now) < 0.05) {
        var j = i + (dir >= 0 ? 1 : -1);
        return j >= 0 && j < list.length ? list[j].n : null;
      }
    }
    if (dir >= 0) {
      for (i = 0; i < list.length; i++) if (list[i].a > now + eps) return list[i].n;
      return null;
    }
    for (i = list.length - 1; i >= 0; i--) if (list[i].a < now - eps) return list[i].n;
    return null;
  };
  Core.openCount = function (notes) {
    return (notes || []).filter(function (n) { return (n.status || 'open') === 'open'; }).length;
  };
  Core.progress = function (scenes) {
    var total = (scenes || []).length;
    var done = (scenes || []).filter(function (s) { return !!s.signed_off; }).length;
    return { done: done, total: total, pct: total ? Math.round(done * 100 / total) : 0 };
  };
  Core.reviseCmd = function (slug) { return '/revise ' + slug; };

  // ---- waveform ---------------------------------------------------------------------------------
  Core.downsample = function (peaks, w) {
    w = Math.max(0, Math.floor(w || 0));
    var out = new Array(w), n = (peaks || []).length;
    for (var i = 0; i < w; i++) {
      if (!n) { out[i] = 0; continue; }
      var s = Math.floor(i * n / w), e = Math.max(s + 1, Math.floor((i + 1) * n / w));
      var m = 0;
      for (var j = s; j < e && j < n; j++) if (peaks[j] > m) m = peaks[j];
      out[i] = m;
    }
    return out;
  };

  if (typeof module !== 'undefined') module.exports = Core; else window.Core = Core;
})();
