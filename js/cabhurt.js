// cabhurt.js : blows that reach the cabin. The picture wall breaks where the shell was struck and stays broken, the small screens crack on the side of the blow,
// dead cells, sparks and smoke remain until the machine is repaired. The seat is thrown along its rails by every hit
(() => {
const T = window.THREE, G = window.G, P = G.player, K = G.cockpit, C = G.cabhurt = { n: 0 }, R = (a, b) => a + Math.random() * (b - a), v = new T.Vector3(), q = new T.Quaternion(); let hp0 = null, mend = 0, spk = 1, told = false;
/* l: the way the blow travels, seen from the cabin. d: damage done */
C.strike = (l, d) => { const s = G.clamp((d - 8) / 62, 0, 1); if (s <= 0) return; v.copy(l).negate(); v.y = v.y * .5 + R(-.16, .30); if (v.z > .25) v.z *= .25; /* blows from behind still show at the edge of what the pilot sees */ v.x += R(-.25, .25); v.normalize(); /* the middle, where the pilot aims, stays readable */ const mid = Math.hypot(v.x, v.y); if (v.z < 0 && mid < .40) { const m = mid < .02 ? [.34, .20] : [v.x / mid * .42, v.y / mid * .36]; v.set(m[0], m[1], -.88).normalize(); } const core = Math.max(0, P.frac('core')); const w = Math.min(.78, .12 + s * .55 + (1 - core) * .16);
  let b = null, near = null; for (const h of K.hits) { if (h.w > 0 && h.x * v.x + h.y * v.y + h.z * v.z > .95) near = h; if (!b || h.w < b.w) b = h; } if (near) near.w = Math.min(.95, near.w + w * .5); else if (b) b.set(v.x, v.y, v.z, w); C.n++;
  // a hard blow cracks the nearest of the three screens
  if (d > 20 && Math.random() < .35 + s * .6) { const n = v.x < -.35 ? 'left' : v.x > .35 ? 'right' : 'main', p = K.pane[n]; if (p.w > .05) p.w = Math.min(.9, p.w + .18); else p.set(R(.12, .88), R(.25, .85), R(1, 9), .18 + s * .42); }
  if (G.view === 'cockpit' && P.alive) { if (d > 20) G.audio.play('glass', { gain: Math.min(.6, .25 + s * .5), rate: R(.85, 1.15) }); G.pilot.sparks(Math.min(1, .3 + s), v.x < -.3 ? -.45 : v.x > .3 ? .45 : 0); if (!told && d > 20) { told = true; G.hud.note?.('디스플레이 손상'); } } };
const jolt = K.jolt; K.jolt = (l, d) => { jolt(l, d); C.strike(l, d); const s = K.seat, k = Math.min(1.5, d / 34); s.v.x += l.x * 1.5 * k; s.v.y += (l.y * .8 - .35) * k; s.v.z += l.z * 1.5 * k; s.w.z += -l.x * .9 * k; s.w.x += l.z * .7 * k; s.w.y += R(-.5, .5) * k; };
/* repair draws the cracks shut */
C.heal = () => { for (const h of K.hits) h.w = 0; for (const n in K.pane) K.pane[n].w = 0; told = false; mend = 0; };
C.update = dt => { if (!P.hp) return; let up = 0; for (const k in P.hp) if (hp0 && P.hp[k] > hp0[k] + .01) up = 1; hp0 = { ...P.hp }; if (up) mend = .8; mend = Math.max(0, mend - dt); if (mend) { for (const h of K.hits) h.w = Math.max(0, h.w - dt * .55); for (const n in K.pane) K.pane[n].w = Math.max(0, K.pane[n].w - dt * .5); }
  if (G.view !== 'cockpit' || P.boot < 4) return; let w = 0; for (const h of K.hits) w += h.w; if (w > .25 && (spk -= dt * (.4 + w)) < 0) { spk = R(1.5, 5); let m = K.hits[0]; for (const h of K.hits) if (h.w > m.w * R(.5, 1.2)) m = h; G.pilot.sparks(R(.15, .5), m.x < -.3 ? -.45 : m.x > .3 ? .45 : 0); G.audio.play('hullhit', { gain: .06, rate: 2.1 }); K.gl = Math.max(K.gl || 0, .18); } };
const up = K.update; K.update = (dt, c) => { C.update(dt); up(dt, c); }; const rs = P.reset; P.reset = () => { rs(); hp0 = null; C.heal(); };
})();
