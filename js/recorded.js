// recorded.js : the sounds the pilot chose, cut from real recordings (all CC0, see tools/sound/recorded/README.md). skin/snd.bin holds the effects, skin/mus-*.mp3 the music.
// Anything not in the pack, or everything if the pack does not arrive, keeps the synthesised sound it had.
(() => {
const G = window.G, A = G.audio; if (A.set !== 'real') return;
const KEEP = .6, get = async u => { const r = await fetch(u); if (!r.ok) throw Error(u + ' ' + r.status); return r.arrayBuffer(); };
let off; const decode = b => { off ||= new (window.OfflineAudioContext || window.webkitOfflineAudioContext)(1, 1, 44100); return new Promise((ok, no) => { const p = off.decodeAudioData(b, ok, no); p?.catch?.(no); }); };
const own = (ch, sr) => { const b = new AudioBuffer({ length: ch[0].length, numberOfChannels: ch.length, sampleRate: sr }); ch.forEach((a, i) => b.copyToChannel(a, i)); return b; };
// a hit starts on its first sample whatever padding the decoder leaves, and carries its level with it
const hit = (b, g) => { const d = b.getChannelData(0); let s = 0; while (s < d.length - 1 && Math.abs(d[s]) < .004) s++; const o = d.slice(Math.max(0, s - 20)); if (g !== 1) for (let i = 0; i < o.length; i++) o[i] *= g; return own([o], b.sampleRate); };
// a loop is stored a little long: the surplus is faded over its own start
const ring = (b, sec) => { const d = b.getChannelData(0), sr = b.sampleRate, n = Math.min(d.length - 1, sec * sr + KEEP * sr | 0), f = KEEP * sr * .75 | 0, k = 2400, m = Math.min(sec * sr | 0, n - f - k), o = d.slice(k, k + m); for (let i = 0; i < f; i++) { const u = i / f; o[i] = o[i] * Math.sqrt(u) + d[k + m + i] * Math.sqrt(1 - u); } return own([o], sr); };
/* ---------- music: four pieces, each comes round with its last notes ringing into the next start ---------- */
const TR = { calm: 16 * 240 / 84, fight: 32 * 240 / 138, boss: 32 * 240 / 146, space: 20 * 240 / 92 }, tune = {}, asked = {};
// the quiet pieces play once and then leave the cockpit to itself for a while; after a fight the quiet lasts longer
const REST = { calm: 75, space: 60 }, AFTER = 25;
const load = m => asked[m] ||= get(`skin/mus-${m}.mp3`).then(decode).then(b => { tune[m] = b; }, e => { asked[m] = null; asked.no = (asked.no || 0) + 1; console.warn('music', m, e.message); });
A.preload = load;
const want = () => { const h = A.heat; return h > 1.5 ? 'boss' : h > .5 ? 'fight' : G.orbit?.on ? 'space' : 'calm'; };
let on = null, mode = 'calm', cool = 0; const at = {};
const open = (m, t, wait = 0) => { const c = A.ctx, v = c.createGain(); v.gain.setValueAtTime(0, t); v.gain.linearRampToValueAtTime(A.tuneLevel?.[m] ?? (m === 'fight' || m === 'boss' ? 2.2 : 1), t + (m === 'fight' || m === 'boss' ? .25 : 2)); v.connect(A.bus.music); on = { m, v, next: t + wait, from: REST[m] && !wait ? at[m] || 0 : 0, l: [] }; };
const shut = (o, t) => { const d = o.m === 'calm' || o.m === 'space' ? 1.2 : 2.6; o.v.gain.cancelScheduledValues(t); o.v.gain.setTargetAtTime(0, t, d / 4); { const k = t - o.t0 + (o.off || 0); at[o.m] = k > 0 && k < TR[o.m] ? k : 0; } for (const s of o.l) try { s.stop(t + d * 1.6); } catch (e) {} setTimeout(() => o.v.disconnect(), d * 2000 + 400); };
const score = { get mode() { return mode; }, begin: t => { const c = A.ctx; t ??= c.currentTime + .15; if (on) shut(on, t); on = null; mode = want(); if (tune[mode]) open(mode, t); }, run: until => {
  const c = A.ctx, t = c.currentTime; let w = want(); const war = x => x === 'fight' || x === 'boss'; if (war(w)) cool = t + 5; else if (on && war(on.m) && t < cool) w = on.m; let m = w; if (!tune[w]) { load(w); m = w === 'boss' && tune.fight ? 'fight' : on ? on.m : 'calm'; } if (!tune[m]) return;
  if (!on || on.m !== m) { const wait = on && war(on.m) && !war(m) ? AFTER : 0; if (on) shut(on, t); mode = m; open(m, t + .05, wait); }
  while (on.next < until) { const s = c.createBufferSource(), k = on.from; on.from = 0; s.buffer = tune[m]; s.connect(on.v); const w0 = Math.max(on.next, t); s.start(w0, k); on.t0 = w0; on.off = k; on.l.push(s); if (on.l.length > 3) on.l.shift(); on.next = w0 + TR[m] - k + (REST[m] || 0); } } };
/* ---------- loading ---------- */
const build = A.build; A.build = async p => {
  try {
    const [raw] = await Promise.all([get('skin/snd.bin'), load('calm')]), h = new DataView(raw).getUint32(4, true), T = JSON.parse(new TextDecoder().decode(new Uint8Array(raw, 8, h))), R = {}; let done = 0; const N = Object.keys(T);
    await Promise.all(N.map(async n => { R[n] = await Promise.all(T[n].map(async ([o, l, g, s]) => { const b = await decode(raw.slice(8 + h + o, 8 + h + o + l)); return n.startsWith('L_') ? ring(b, s) : hit(b, g); })); p?.(.5 * ++done / N.length); }));
    R.brand = R.swing; A.rec = R; for (const n in R) delete A.synth[n];
    if (tune.calm) { A.score = score; for (const n in A.synth) if (/^m[A-Z]/.test(n)) delete A.synth[n]; load('fight'); }
    // the long rifle that fires one heavy round at a time has the heavy beam, the carried rifle the other one
    if (R.bmh && G.WEAPONS?.lance9) G.WEAPONS.lance9.snd = 'bmh';
  } catch (e) { A.rec = null; console.warn('recorded sounds', e.message); }
  return build(p);
};
/* ---------- the machine's own layers, from the same recordings ---------- */
A.recLoops = (c, bus) => {
  const set = (p, v, k = .06) => p.setTargetAtTime(v, c.currentTime, k), R = A.rec;
  const loop = (n, to, f0, as = n) => { const s = c.createBufferSource(), f = c.createBiquadFilter(), v = c.createGain(); s.buffer = R[n][0]; s.loop = true; f.type = 'lowpass'; f.frequency.value = f0; v.gain.value = 0; s.connect(f).connect(v).connect(bus.bed?.[as] || to); s.start(0, Math.random() * s.buffer.duration); return { g: v.gain, r: s.playbackRate, f: f.frequency }; };
  const th = loop('L_thr', bus.jet, 900), wh = loop('L_whine', bus.jet, 3000), lo = loop('L_thr', bus.bodyG, 130, 'L_low'), air = loop('L_air', bus.int, 900), drv = loop('L_drive', bus.int, 2400), edge = loop('L_edge', bus.int, 2200), tone = loop('L_tone', bus.warn, 4000); set(lo.r, .5); A.tone = tone.g;
  let thr = 0, hold = 0, mel = -1;
  return {
    thrust: v => { set(th.g, v ** 1.2 * .7); set(th.f, 300 + v * v * 2300); set(th.r, .55 + v * .6, .14); set(wh.g, v * v * .09, .2); set(wh.r, .6 + v * .5, .22); set(lo.g, v * .9, .1);
      const t = c.currentTime; if (t > hold) { if (v - thr > .2) { hold = t + .5; A.play('jetOn', { gain: Math.min(.5, (v - thr) * .9) }); } else if (thr - v > .2) { hold = t + .6; A.play('jetOff', { gain: Math.min(.6, (thr - v) * 1.1) }); } } thr += (v - thr) * .16; },
    wind: v => { set(air.g, v ** 1.6 * .7, .18); set(air.f, 160 + v * 480, .25); set(air.r, .7 + v * .25, .3); },
    servo: v => { v = Math.min(1.3, v); set(drv.g, v ** 1.2 * .22); set(drv.r, .6 + v * .7, .09); set(drv.f, 700 + v * 2400); },
    saber: v => { const P = G.player, m = P?.saber ? P.mel : -1, sw = m > 0 && m < 1 ? Math.sin(Math.PI * m) : 0; if (v && m >= 0 && mel < 0) A.play('swing', { gain: .8 }); mel = m; set(edge.g, v * .16 + sw * .3, .05); set(edge.r, 1 + sw * .6, .05); set(edge.f, 900 + sw * 5000, .05); } };
};
})();
