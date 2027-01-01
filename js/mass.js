// mass.js : how eighteen metres of steel gets under way. Nobody else's machine changes its speed from one picture to the next: the jets light, the push builds, holds and dies away, and a turn has to be started and stopped like everything else
(() => {
const T = window.THREE, G = window.G, cl = G.clamp, V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), d = V(), M = G.mass = { n: { burn: 0 } };
/* one sideways or forward push. c is the whole change of speed, T how long the jets take over it. A push that is still going on is not joined by a second one */
M.burn = (e, c, T = .7) => { if (e.brn) return false; e.brn = { c: c.clone(), t: 0, T, k: 0 }; M.n.burn++; return true; };
M.jets = (e, dt) => { if (e.m?.armAct) G.acts.armTick(e.m, dt, !(e.swp > 0) || e.mode === 'duel' || e.mel >= 0 || e.lunge > 0); /* the free hand, changing a magazine */ const q = e.brn; if (!q) return e.jet = 0; q.t += dt; const u = cl(q.t / q.T, 0, 1), k = u * u * (3 - 2 * u); e.vel.addScaledVector(q.c, k - q.k); q.k = k; if (u >= 1) e.brn = null; return e.jet = Math.sin(Math.PI * u); };
/* toward a wished speed with no more push than the machine has (A), and the push itself needs a moment to build (J). flat leaves the height alone */
M.go = (e, x, y, z, A, dt, J = 5, flat = false) => { const ac = e.acq ||= V(), b = e.brn ? .15 : 1; d.set(x - e.vel.x, flat ? 0 : y - e.vel.y, z - e.vel.z).multiplyScalar(2.4 * b); if (d.lengthSq() > A * A) d.setLength(A); ac.lerp(d, 1 - Math.exp(-J * dt)); if (flat) ac.y = 0; e.vel.addScaledVector(ac, dt); return ac; };
/* everything the jets have, for a charge: still a run-up, never a jump cut */
M.rush = (e, x, y, z, A, dt) => { d.set(x - e.vel.x, y - e.vel.y, z - e.vel.z); const l = d.length(), m = A * dt; if (l > m) d.multiplyScalar(m / l); e.vel.add(d); };
/* the hull comes round: k how eager, w the fastest it can turn */
M.turn = (e, to, k, w, dt) => { const g = G.wrap(to - e.yaw); e.yr = (e.yr || 0) + (cl(g * k, -w, w) - (e.yr || 0)) * (1 - Math.exp(-5.5 * dt)); e.yaw += e.yr * dt; return g; };
/* steel does not pass through steel: two hulls that meet share their speed along the line between them and are pressed apart, the lighter one further */
const WT = { mang: 1, jang: 1.5 }, hull = e => e.m?.p ? 4.3 * (e.root?.scale.x || 1) : 0, n = V();
const press = (ap, av, am, ar, bp, bv, bm, br, dt) => { n.subVectors(bp, ap); if (Math.abs(n.y) > 13) return; const D = Math.hypot(n.x, n.z), R = ar + br; if (D >= R) return; if (D < .05) n.set(1, 0, 0); else n.set(n.x / D, 0, n.z / D); const s = am + bm, out = Math.min(R - D, 34 * dt), v = (av.x - bv.x) * n.x + (av.z - bv.z) * n.z; ap.addScaledVector(n, -out * bm / s); bp.addScaledVector(n, out * am / s); if (v > 0) { av.addScaledVector(n, -v * bm / s); bv.addScaledVector(n, v * am / s); M.n.press++; } };
M.n.press = 0;
M.solid = dt => { const P = G.player, L = G.enemies; for (let i = 0; i < L.length; i++) { const e = L[i], r = e.alive ? hull(e) : 0; if (!r) continue; const w = WT[e.kind] || 1.1; if (P.alive && !(P.cruise > .2) && !(P.form > .05)) press(P.pos, P.vel, 1.1, 4.3, e.pos, e.vel, w, r, dt); for (let k = i + 1; k < L.length; k++) { const q = L[k], s = q.alive ? hull(q) : 0; if (s) press(e.pos, e.vel, w, r, q.pos, q.vel, WT[q.kind] || 1.1, s, dt); } } };
/* what it still carries: a magazine of so many bursts, so many spare packs, so many salvos of missiles */
M.load = (e, rd, pk, ms) => Object.assign(e, { rd, rdM: rd, pk, ms, swp: 0, dry: false });
/* a burst leaves the magazine. Gives back false when there is nothing to shoot with. An empty magazine is changed by hand, and that takes as long as it takes */
M.spend = (e, n = 1) => { if (e.dry || e.swp > 0) return false; e.rd -= n; return true; };
M.pack = (e, dt, T = 2.8) => { if (e.swp > 0) { if ((e.swp -= dt) <= 0) { e.swp = 0; e.rd = e.rdM; G.audio.play('ready', { pos: e.pos, gain: .5, rate: 1.1 }); } return true; } if (e.rd > 0 || e.dry) return false; if (e.pk > 0) { e.pk--; e.swp = T; G.acts?.arm?.(e.m, 'reload', T * .9); G.audio.play('reload', { pos: e.pos, gain: .8, rate: .8 }); return true; } e.dry = true; return false; };
})();
