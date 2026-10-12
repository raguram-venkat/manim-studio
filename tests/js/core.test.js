// Unit tests for studio/review_ui/core.js. Run: node --test tests/js/
'use strict';
const test = require('node:test');
const assert = require('node:assert/strict');
const Core = require('../../studio/review_ui/core.js');

const close = (a, b, eps = 1e-9) => assert.ok(Math.abs(a - b) < eps, `${a} != ${b}`);

test('frameOf tolerates float noise', () => {
  assert.equal(Core.frameOf(0.1 * 30 / 30, 30), 3);
  assert.equal(Core.frameOf(0.1, 30), 3);          // 0.1*30 = 3.0000000000000004 or 2.9999...
  assert.equal(Core.frameOf(1 / 30 * 7, 30), 7);
  assert.equal(Core.frameOf(0, 30), 0);
  assert.equal(Core.frameOf(0.0333, 30), 0);
});

test('frameTime seeks to mid-frame and round-trips', () => {
  close(Core.frameTime(0, 30), 0.5 / 30);
  for (let f = 0; f < 200; f++) assert.equal(Core.frameOf(Core.frameTime(f, 30), 30), f);
});

test('fmtTime', () => {
  assert.equal(Core.fmtTime(12.4, 30), '12.40s · f372');
  assert.equal(Core.fmtTime(0, 30), '0.00s · f0');
  assert.equal(Core.fmtTime(-1, 30), '–');
  assert.equal(Core.fmtTime(NaN, 30), '–');
  assert.equal(Core.fmtTime(undefined, 30), '–');
  assert.equal(Core.fmtTime(1.5), '1.50s');
});

const TL = [
  { scene: 'a', start: 0, end: 5, fade_in: true },
  { scene: 'b', start: 4.5, end: 10, fade_in: true },   // 0.5s crossfade overlap with a
  { scene: 'c', start: 10, end: 12, fade_in: false },
];

test('fullToLocal: basic, fade overlap later-scene-wins, clamping', () => {
  assert.deepEqual(Core.fullToLocal(TL, 1), { scene: 'a', local: 1 });
  const ov = Core.fullToLocal(TL, 4.7);
  assert.equal(ov.scene, 'b'); close(ov.local, 0.2);
  assert.deepEqual(Core.fullToLocal(TL, 4.5), { scene: 'b', local: 0 });
  assert.deepEqual(Core.fullToLocal(TL, 10), { scene: 'c', local: 0 });
  assert.deepEqual(Core.fullToLocal(TL, 99), { scene: 'c', local: 2 });   // past the end -> last scene, clamped
  assert.deepEqual(Core.fullToLocal(TL, -3), { scene: 'a', local: 0 });   // before the start
  assert.equal(Core.fullToLocal([], 1), null);
  assert.equal(Core.fullToLocal(null, 1), null);
  assert.equal(Core.fullToLocal(TL, NaN), null);
});

test('localToFull', () => {
  assert.equal(Core.localToFull(TL, 'b', 1), 5.5);
  assert.equal(Core.localToFull(TL, 'a', 0), 0);
  assert.equal(Core.localToFull(TL, 'zzz', 1), null);
  assert.equal(Core.localToFull(null, 'a', 1), null);
  const l = Core.fullToLocal(TL, 7.25);
  assert.equal(Core.localToFull(TL, l.scene, l.local), 7.25);
});

const ANIMS = [
  { n: 0, kind: 'Write', start: 0, end: 1 },
  { n: 1, kind: 'Wait', start: 1, end: 2.5 },
  { n: 2, kind: 'FadeIn', start: 3, end: 4 },   // gap 2.5..3
];

test('animAt is half-open and returns null in gaps', () => {
  assert.equal(Core.animAt(ANIMS, 0), 0);
  assert.equal(Core.animAt(ANIMS, 0.999), 0);
  assert.equal(Core.animAt(ANIMS, 1), 1);     // boundary belongs to the next anim
  assert.equal(Core.animAt(ANIMS, 2.7), null);
  assert.equal(Core.animAt(ANIMS, 4), null);  // end is exclusive
  assert.equal(Core.animAt([], 1), null);
  assert.equal(Core.animAt(null, 1), null);
});

test('animsIn overlap test, point ranges, swapped', () => {
  assert.deepEqual(Core.animsIn(ANIMS, 0.5, 3.5), [0, 1, 2]);
  assert.deepEqual(Core.animsIn(ANIMS, 1, 2.5), [1]);        // touching edges do not overlap
  assert.deepEqual(Core.animsIn(ANIMS, 2.6, 2.9), []);
  assert.deepEqual(Core.animsIn(ANIMS, 1, 1), [1]);          // a == b uses animAt
  assert.deepEqual(Core.animsIn(ANIMS, 2.7, 2.7), []);
  assert.deepEqual(Core.animsIn(ANIMS, 3.5, 0.5), [0, 1, 2]);
});

test('animLabel', () => {
  assert.equal(Core.animLabel([7, 8, 9]), '7-9');
  assert.equal(Core.animLabel([7]), '7');
  assert.equal(Core.animLabel([]), '');
  assert.equal(Core.animLabel(null), '');
  assert.equal(Core.animLabel([0]), '0');
});

test('cueAt', () => {
  const cues = [{ text: 'one', start: 0, end: 2 }, { text: 'two', start: 2.5, end: 4 }];
  assert.equal(Core.cueAt(cues, 1).text, 'one');
  assert.equal(Core.cueAt(cues, 2), null);
  assert.equal(Core.cueAt(cues, 2.5).text, 'two');
  assert.equal(Core.cueAt([], 1), null);
});

test('beatSpans weighted by words; beatAt', () => {
  const spans = Core.beatSpans(['0-2s: one two three', 'four', ''], 10);
  assert.equal(spans.length, 3);
  // weights 3, 1, 1 (empty counts as 1; timing prefix ignored)
  close(spans[0].end, 6); close(spans[1].start, 6); close(spans[1].end, 8);
  assert.equal(spans[2].end, 10);
  assert.equal(spans[0].i, 0);
  assert.equal(spans[0].text, '0-2s: one two three');
  assert.deepEqual(Core.beatSpans([], 10), []);
  assert.deepEqual(Core.beatSpans(null, 10), []);
  assert.deepEqual(Core.beatSpans(['a'], 0), []);
  assert.equal(Core.beatAt(spans, 0), 0);
  assert.equal(Core.beatAt(spans, 7), 1);
  assert.equal(Core.beatAt(spans, 9.99), 2);
  assert.equal(Core.beatAt(spans, 10), 2);
  assert.equal(Core.beatAt(spans, 11), -1);
  assert.equal(Core.beatAt([], 1), -1);
});

test('boundaries: sorted unique starts and ends', () => {
  assert.deepEqual(Core.boundaries(ANIMS), [0, 1, 2.5, 3, 4]);
  assert.deepEqual(Core.boundaries([]), []);
  assert.deepEqual(Core.boundaries([{ n: 0, start: 2, end: 3 }, { n: 1, start: 0, end: 2 }]), [0, 2, 3]);
});

test('snap tolerance', () => {
  const b = [0, 1, 2.5, 3, 4];
  assert.equal(Core.snap(1.1, b), 1);
  assert.equal(Core.snap(1.15, b), 1);          // exactly at tolerance snaps
  assert.equal(Core.snap(1.2, b), 1.2);         // beyond tolerance
  assert.equal(Core.snap(2.9, b), 3);           // nearest wins
  assert.equal(Core.snap(2.6, b), 2.5);
  assert.equal(Core.snap(1.3, b, 0.5), 1);
  assert.equal(Core.snap(1.3, [], 0.5), 1.3);
});

test('padRange clamps and swaps', () => {
  assert.deepEqual(Core.padRange(2, 3, 0.5, 10), { a: 1.5, b: 3.5 });
  assert.deepEqual(Core.padRange(0.2, 3, 1, 10), { a: 0, b: 4 });
  assert.deepEqual(Core.padRange(8, 9.8, 1, 10), { a: 7, b: 10 });
  assert.deepEqual(Core.padRange(3, 2, 0, 10), { a: 2, b: 3 });
  assert.deepEqual(Core.padRange(2, 3, 0), { a: 2, b: 3 });
});

test('loopTarget', () => {
  const fps = 30;
  assert.equal(Core.loopTarget(2.5, 2, 3, fps), null);
  assert.equal(Core.loopTarget(3, 2, 3, fps), 2);
  assert.equal(Core.loopTarget(3 - 0.4 / fps, 2, 3, fps), 2);   // within half a frame of the end
  assert.equal(Core.loopTarget(3 - 0.6 / fps, 2, 3, fps), null);
  assert.equal(Core.loopTarget(1.8, 2, 3, fps), null);           // slightly before a: tolerated
  assert.equal(Core.loopTarget(1.7, 2, 3, fps), 2);              // well before a: jump
  assert.equal(Core.loopTarget(5, 2, 3, fps), 2);
});

test('parseRange variants', () => {
  assert.deepEqual(Core.parseRange('3.2-5.8s'), { a: 3.2, b: 5.8 });
  assert.deepEqual(Core.parseRange('3.2s'), { a: 3.2, b: 3.2 });
  assert.deepEqual(Core.parseRange('3.2 – 5.8'), { a: 3.2, b: 5.8 });
  assert.deepEqual(Core.parseRange('3.2s-5.8s'), { a: 3.2, b: 5.8 });
  assert.deepEqual(Core.parseRange(' 5.8 - 3.2 s '), { a: 3.2, b: 5.8 });
  assert.deepEqual(Core.parseRange('4'), { a: 4, b: 4 });
  assert.deepEqual(Core.parseRange('1 to 2'), { a: 1, b: 2 });
  assert.equal(Core.parseRange('-1.0s'), null);
  assert.equal(Core.parseRange('-1-2'), null);
  assert.equal(Core.parseRange('NaN'), null);
  assert.equal(Core.parseRange('abc'), null);
  assert.equal(Core.parseRange(''), null);
  assert.equal(Core.parseRange('anim 7'), null);
  assert.equal(Core.parseRange('beat 2'), null);
  assert.equal(Core.parseRange(null), null);
  assert.equal(Core.parseRange(undefined), null);
});

test('formatRange', () => {
  assert.equal(Core.formatRange(3.2, 5.8), '3.20-5.80s');
  assert.equal(Core.formatRange(3.2, 3.2), '3.20s');
  assert.equal(Core.formatRange(3.2), '3.20s');
  assert.equal(Core.formatRange(5.8, 3.2), '3.20-5.80s');
  assert.deepEqual(Core.parseRange(Core.formatRange(1.234, 2.5)), { a: 1.23, b: 2.5 });
});

test('parseSubs: SRT with CRLF, BOM, index lines, multi-line text', () => {
  const srt = '﻿1\r\n00:00:01,000 --> 00:00:02,500\r\nHello there\r\nsecond line\r\n\r\n' +
              '2\r\n00:00:03,000 --> 00:00:04,250\r\nNext\r\n';
  const cues = Core.parseSubs(srt);
  assert.equal(cues.length, 2);
  assert.deepEqual(cues[0], { text: 'Hello there\nsecond line', start: 1, end: 2.5 });
  assert.deepEqual(cues[1], { text: 'Next', start: 3, end: 4.25 });
});

test('parseSubs: VTT with header, NOTE blocks, optional hours, dot millis, settings', () => {
  const vtt = 'WEBVTT - title\n\nNOTE this is a comment\nspanning lines\n\n' +
              '00:01.000 --> 00:02.000 align:start\nShort form\n\n' +
              'cue-id\n01:00:00.5 --> 01:00:01.75\nWith hours\nand two lines\n\n\n';
  const cues = Core.parseSubs(vtt);
  assert.equal(cues.length, 2);
  assert.deepEqual(cues[0], { text: 'Short form', start: 1, end: 2 });
  assert.equal(cues[1].start, 3600.5);
  assert.equal(cues[1].end, 3601.75);
  assert.equal(cues[1].text, 'With hours\nand two lines');
  assert.deepEqual(Core.parseSubs(''), []);
  assert.deepEqual(Core.parseSubs(null), []);
  assert.deepEqual(Core.parseSubs('garbage\n\nmore garbage'), []);
});

const NOTES = [
  { id: 'n1', scene: 'a', at: '3.0-4.0s', type: 'timing', status: 'open' },
  { id: 'n2', scene: 'a', at: '1.0s', type: 'visual', status: 'done' },
  { id: 'n3', scene: 'b', at: '2.0s', type: 'timing' },
  { id: 'n4', scene: 'a', at: 'anim 7', status: 'accepted' },
  { id: 'n5', scene: 'all', at: '', status: 'wontfix' },
];

test('filterNotes', () => {
  assert.equal(Core.filterNotes(NOTES, {}).length, 5);
  assert.equal(Core.filterNotes(NOTES).length, 5);
  assert.deepEqual(Core.filterNotes(NOTES, { scene: 'a' }).map(n => n.id), ['n1', 'n2', 'n4']);
  assert.deepEqual(Core.filterNotes(NOTES, { status: 'open' }).map(n => n.id), ['n1', 'n3']);
  assert.deepEqual(Core.filterNotes(NOTES, { scene: 'a', type: 'timing' }).map(n => n.id), ['n1']);
  assert.deepEqual(Core.filterNotes(NOTES, { scene: '', status: '', type: '' }).length, 5);
});

test('noteNeighbor within one scene, no wrap-around', () => {
  assert.equal(Core.noteNeighbor(NOTES, 'a', 0, 1).id, 'n2');
  assert.equal(Core.noteNeighbor(NOTES, 'a', 1, 1).id, 'n1');
  assert.equal(Core.noteNeighbor(NOTES, 'a', 3, 1), null);        // last note: stop, don't wrap
  assert.equal(Core.noteNeighbor(NOTES, 'a', 3, -1).id, 'n2');
  assert.equal(Core.noteNeighbor(NOTES, 'a', 0.5, -1), null);     // before the first note
  assert.equal(Core.noteNeighbor(NOTES, 'zzz', 0, 1), null);
  assert.equal(Core.noteNeighbor([], 'a', 0, 1), null);
});

test('noteNeighbor with a scene order is chronological across scenes', () => {
  const order = ['s1', 's2', 's3'];
  const notes = [
    { id: 'late1', scene: 's1', at: 'At 7s' }, { id: 'x3a', scene: 's3', at: '5.00s' },
    { id: 'early1', scene: 's1', at: '5.00-7.00s' }, { id: 'x3b', scene: 's3', at: '5.00s' },
    { id: 'x3c', scene: 's3', at: '6s' }, { id: 'all', scene: 'all', at: '' },
  ];
  const walk = (dir, scene, t) => {
    const seen = []; let cur = null;
    for (;;) {
      const n = Core.noteNeighbor(notes, scene, t, dir, order, cur);
      if (!n) return seen;
      seen.push(n.id); cur = n.id; scene = n.scene; t = Core.parseRange(n.at).a;
    }
  };
  assert.deepEqual(walk(1, 's1', 0), ['early1', 'late1', 'x3a', 'x3b', 'x3c']);  // s1 7s comes before s3 5s
  assert.deepEqual(walk(-1, 's3', 9), ['x3c', 'x3b', 'x3a', 'late1', 'early1']);
  assert.equal(Core.noteNeighbor(notes, 's2', 3, 1, order).id, 'x3a');            // from between scenes
  assert.equal(Core.noteNeighbor(notes, 's2', 3, -1, order).id, 'late1');
});

test('parseRange accepts a leading "at"', () => {
  assert.deepEqual(Core.parseRange('At 7s'), { a: 7, b: 7 });
  assert.deepEqual(Core.parseRange('at 5 s'), { a: 5, b: 5 });
  assert.deepEqual(Core.parseRange('at 3-4s'), { a: 3, b: 4 });
});

test('openCount, progress, reviseCmd', () => {
  assert.equal(Core.openCount(NOTES), 2);
  assert.equal(Core.openCount([]), 0);
  assert.deepEqual(Core.progress([{ signed_off: true }, { signed_off: false }, {}]), { done: 1, total: 3, pct: 33 });
  assert.deepEqual(Core.progress([]), { done: 0, total: 0, pct: 0 });
  assert.equal(Core.reviseCmd('binary-search'), '/revise binary-search');
});

test('downsample takes the max per bucket', () => {
  assert.deepEqual(Core.downsample([0.1, 0.5, 0.2, 0.9, 0.3, 0.4], 3), [0.5, 0.9, 0.4]);
  assert.deepEqual(Core.downsample([0.2, 0.8], 4), [0.2, 0.2, 0.8, 0.8]);
  assert.deepEqual(Core.downsample([], 3), [0, 0, 0]);
  assert.deepEqual(Core.downsample([1, 2, 3], 0), []);
  assert.equal(Core.downsample(new Array(1000).fill(0.5), 7).length, 7);
});
