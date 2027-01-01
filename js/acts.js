// acts.js : whole-body motion that the walk and the aim cannot make: knocked off its feet, lying, getting up, down on one knee, thrown a step, giving out.
// The clips come from js/actdata.js (people on a stage, fitted to the machine in Blender by tools/mocap/acts.py). Here they are laid over the running pose, and whatever is lowest rests on the ground
(() => {
const T = window.THREE, G = window.G, { Rig } = G.models.parts, D = window.ACTS, N = D.parts, W = 3 + N.length * 4, V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), cl = G.clamp, X = G.acts = { n: {} };
const C = {}; for (const k in D) if (k !== 'parts') { const b = Uint8Array.from(atob(D[k].d), c => c.charCodeAt(0)); C[k] = { n: D[k].n, a: new Int16Array(b.buffer) }; } X.C = C;
const Q = {}; for (const p of N) Q[p] = new T.Quaternion(); const hip = V(), q1 = new T.Quaternion(), q2 = new T.Quaternion(), I = new T.Quaternion(), v = V(), w = V(), pos = {}; for (const p of N) pos[p] = V();
const MIR = { L: 'R', R: 'L' };
/* one moment of a clip. m: seen in a mirror */
const read = (k, u, m) => { const c = C[k], x = cl(u, 0, 1) * (c.n - 1), i = Math.min(c.n - 2, x | 0), f = x - i, a = c.a, o = i * W, e = o + W, h = j => (a[o + j] * (1 - f) + a[e + j] * f) / 4000; hip.set(m ? -h(0) : h(0), h(1), h(2));
  N.forEach((p, j) => { const s = 3 + j * 4; q1.set(a[o + s], a[o + s + 1], a[o + s + 2], a[o + s + 3]); q2.set(a[e + s], a[e + s + 1], a[e + s + 2], a[e + s + 3]); q1.normalize(); q2.normalize(); q1.slerp(q2, f); const l = p[p.length - 1], n = m && (l === 'L' || l === 'R') ? p.slice(0, -1) + MIR[l] : p; if (m) Q[n].set(q1.x, -q1.y, -q1.z, q1.w); else Q[n].copy(q1); }); };
/* where every joint is, from the turns alone */
const chain = d => { const S = d.sh, H = d.hip; pos.pelvis.set(0, 0, 0); pos.chest.set(0, 0, 0); for (const s of ['L', 'R']) { const k = s === 'L' ? -1 : 1; pos['thigh' + s].set(k * H, -.3, 0).applyQuaternion(Q.pelvis); pos['shin' + s].set(0, -d.th, 0).applyQuaternion(Q['thigh' + s]).add(pos['thigh' + s]); pos['foot' + s].set(0, -d.sn, 0).applyQuaternion(Q['shin' + s]).add(pos['shin' + s]); pos['uarm' + s].set(k * S[0], S[1], S[2]).applyQuaternion(Q.chest); pos['farm' + s].set(0, -d.ua, 0).applyQuaternion(Q['uarm' + s]).add(pos['uarm' + s]); pos['hand' + s].set(0, -d.fa, 0).applyQuaternion(Q['farm' + s]).add(pos['farm' + s]); } };
const TOUCH = [['chest', -1.5, .2, 2, .25], ['chest', 1.5, .2, 2, .25], ['chest', -1.5, 2.6, 2, .25], ['chest', 1.5, 2.6, 2, .25], ['chest', -1.5, .2, -1.35, .25], ['chest', 1.5, .2, -1.35, .25], ['chest', -1.5, 2.6, -1.35, .25], ['chest', 1.5, 2.6, -1.35, .25], ['pelvis', -1.1, -.8, .9, .3], ['pelvis', 1.1, -.8, .9, .3], ['pelvis', -1.1, -.8, -.9, .3], ['pelvis', 1.1, -.8, -.9, .3], ...['L', 'R'].flatMap(s => [['shin' + s, 0, 0, -.25, .62], ['farm' + s, 0, 0, .1, .5], ['hand' + s, 0, 0, -.3, .45], ['foot' + s, 0, -1, -1.45, 0], ['foot' + s, 0, -1, .95, 0]])];
const ground = (rig, legs) => { let lo = 1e9; for (const [p, x, y, z, r] of TOUCH) { if (legs && !/^(shin|foot)/.test(p)) continue; if (rig.p[p] && !rig.p[p].visible && !rig.lost) continue; v.set(x, y, z).applyQuaternion(Q[p]); lo = Math.min(lo, v.y + pos[p].y - r); } return lo; };
const LEGS = new Set(['pelvis', 'thighL', 'shinL', 'footL', 'thighR', 'shinR', 'footR']);
/* a: { k: clip, u: 0..1, w: how much of it shows, m: mirrored, legs: the trunk and arms go on aiming } */
X.lay = (rig, a) => { const p = rig.p, d = rig.D, big = rig.in.scale.y, k = a.w; read(a.k, a.u, a.m); chain(d); const lo = ground(rig, a.legs); { const y0 = rig.in.position.y; rig.in.position.y += (-8 - lo * big - y0) * k; rig.actY = rig.in.position.y - y0; } if (!a.legs) { rig.in.position.x *= 1 - k; rig.in.position.z *= 1 - k; }
  for (const n of N) { const o = p[n]; if (!o || a.legs && !LEGS.has(n)) continue; o.quaternion.slerp(Q[n], k); v.copy(pos[n]); if (n === 'pelvis' || n === 'chest') v.copy(o.userData.home || v); if (n === 'head') v.copy(o.userData.home || v).applyQuaternion(Q.chest); o.position.lerp(v, k); } if (a.legs) return;
  for (const s of ['L', 'R']) { const o = p['pad' + s]; if (!o) continue; const S = d.sh; q1.copy(Q.chest).multiply(q2.setFromEuler(o.rotation)); o.quaternion.slerp(q1, k); o.position.lerp(v.set((s === 'L' ? -1 : 1) * S[0], S[1], S[2]).applyQuaternion(Q.chest), k); }
  if (p.nose) { p.nose.position.lerp(v.copy(p.nose.userData.home).applyQuaternion(Q.chest), k); p.nose.quaternion.premultiply(q1.copy(I).slerp(Q.chest, k)); } if (p.wings) { p.wings.quaternion.copy(I).slerp(Q.chest, k); rig.tipW = true; }
  for (const s of ['L', 'R']) { rig['h' + s].copy(p['hand' + s].position); rig[s === 'L' ? 'fL' : 'fL'][s === 'L' ? 0 : 1].copy(p['foot' + s].position); } if (k > .35) p.blade.visible = false;
  if (rig.stowed && !rig.lefty) { const g = rig.gunO(); if (g) { const r = G.sword.rack(rig, 1); G.sword.carry(g, p.handR, r.at, r.q, 1); } } };
const pose = Rig.prototype.pose; Rig.prototype.pose = function (t, dt, o) { if (this.tipW && this.p.wings) { this.p.wings.quaternion.identity(); this.tipW = false; } const a = this.act; /* the walk underneath stands still while the clip has it */ if (a && a.w > .5 && !a.legs) o = { ...o, stride: 0, slide: false, skid: 0, air: false, crouch: 0, drop: undefined, morph: 0, cruise: 0, thrust: Math.min(o.thrust || 0, .25) }; pose.call(this, t, dt, o); this.actY = 0; if (a && a.w > .002) X.lay(this, a); };
/* the turn of the trunk alone, for the eye inside it */
X.trunk = (a, q) => { read(a.k, a.u, a.m); return q.copy(Q.chest); };

/* ---------- one machine's state: a list of clips played one after another, and the ground it covers ---------- */
const TIME = { fallB: 1.75, fallF: 1.85, upB: 3.9, upF: 3.7, hitF: 1.25, hitB: 1.3, hitL: 1.25, slump: 2.1, kneel: 1 }, HITS = { fallB: [[.60, 1.3], [.74, .6]], fallF: [[.46, .6], [.74, .8], [.90, 1.2]], upB: [[.50, .25], [.80, .3]], upF: [[.36, .3], [.62, .35]], hitF: [[.42, .45], [.86, .25]], hitB: [[.43, .5], [.84, .25]], hitL: [[.42, .45], [.84, .25]], slump: [[.53, .9], [.66, .3]] };
class Act {
  constructor(rig, o = {}) { Object.assign(this, { rig, k: '', u: 0, w: 0, m: false, legs: false, list: [], T: 1, hold: 0, d: V(), out: false, sp: 1 }, o); }
  get on() { return !!this.k && !this.out; }
  /* list of [clip, seconds held at its end] */
  play(list, o = {}) { this.list = list.slice(); this.m = !!o.m; this.sp = o.sp || 1; this.legs = false; this.fade = o.fade || .16; this.next(); X.n[this.k] = (X.n[this.k] || 0) + 1; }
  next() { const n = this.list.shift(); if (!n) { this.out = true; this.k0 = this.k; return; } const was = this.k && !this.out && this.w > .5; [this.k, this.hold] = [n[0], n[1] || 0]; this.T = (n[2] || TIME[this.k]) / this.sp; this.u = 0; this.out = false; this.h = 0; if (was) this.cross = this.snap(); read(this.k, 0, this.m); this.px = hip.x; this.pz = hip.z; }
  snap() { return 0; }
  drop() { this.k = ''; this.w = 0; this.out = false; this.list.length = 0; if (this.rig.act === this) this.rig.act = null; }
  /* returns how far the clip carried it, in its own axes */
  tick(dt, hit) {
    this.d.set(0, 0, 0); if (!this.k) return this.d; this.rig.act = this; if (this.out) { this.w -= dt / .38; if (this.w <= 0) this.drop(); return this.d; }
    this.w = Math.min(1, this.w + dt / this.fade); const o = this.u, L = (this.rig.D.th + this.rig.D.sn) * 1.4; if (o < 1) { this.u = Math.min(1, o + dt / this.T); read(this.k, this.u, this.m); this.d.set((hip.x - this.px) * L, 0, (hip.z - this.pz) * L); this.px = hip.x; this.pz = hip.z; for (const [at, k] of HITS[this.k] || []) if (o < at && this.u >= at) hit?.(k, this.k, at); } else if ((this.h += dt) >= this.hold) this.next(); return this.d; }
}
X.Act = Act; X.of = rig => rig.acts ||= new Act(rig);
/* weight coming down: dust, a shove through the ground, and the sound of it. mine: the pilot is inside */
X.thud = (p, k, mine) => { const f = G.world.floor(p.x, p.z, p.y - 4), wet = G.sim ? G.world.wet(p.x, p.z) : f <= 0, R = (a, b) => a + Math.random() * (b - a); G.audio.play('land', { pos: mine ? undefined : p, gain: cl(.35 + k * .7, .3, 1.3), rate: 1.02 - k * .22 }); if (k > .5) G.audio.play('crash', { pos: mine ? undefined : p, gain: k * .6, rate: .7 }); G.audio.play('joint', { pos: mine ? undefined : p, gain: .5, rate: .7 });
  const n = 6 + 16 * k | 0; for (let i = 0; i < n; i++) { const a = i / n * 6.28 + R(-.2, .2), r = R(3, 7); G.fx.ring(p.x + Math.cos(a) * r, f + .8, p.z + Math.sin(a) * r, Math.cos(a) * R(8, 20) * k, Math.sin(a) * R(8, 20) * k, wet); } if (k > .7) { G.impact?.land(p, 12 + 9 * k, f); G.fx.slam?.(p.x, f, p.z, k); G.world.crushCar?.(p.x, p.z, 9); } const D = G.player.pos.distanceTo(p); if (mine) G.player.kick(.22 + .5 * k); else if (D < 220) G.player.kick(.5 * k * (1 - D / 220)); };
})();
