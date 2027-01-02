// wear.js : signs of use. Burnt armour, steam from the vents, spent magazines, and the ground crew that meets the machine
(() => {
const T = window.THREE, G = window.G, P = G.player, K = G.korea, V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), R = (a, b) => a + Math.random() * (b - a), q = V(), W = G.wear = {};
const PART = { head: 'head', chest: 'core', pelvis: 'core', wings: 'wing', padL: 'armL', uarmL: 'armL', farmL: 'armL', handL: 'armL', padR: 'armR', uarmR: 'armR', farmR: 'armR', handR: 'armR' };
const vent = (o, x, y, z, n, k = 1) => { for (let i = 0; i < n; i++) { o.localToWorld(q.set(x, y, z)); const s = Math.sign(x) || 1, d = V(s * R(5, 10), R(1, 5), R(2, 6)).applyQuaternion(P.q); G.fx.smoke.add({ x: q.x, y: q.y, z: q.z, vx: d.x + P.vel.x * .8, vy: d.y + P.vel.y * .5, vz: d.z + P.vel.z * .8, drag: 1.6, life: R(.7, 1.5), s0: .35, s1: R(2.2, 3.6), a: .2 * k, c: [.62, .64, .66], k: 1, w: R(-.5, .5) }); } };
/* what a sortie leaves on the paint. Dust from walking, landing and falling; soot from its own guns and from what bursts on it; scratches from every hit and every blade; a burnt belly after the way down.
   It only ever gathers, a little more slowly the more there is, and it stays: standing still takes nothing off, nor does a patch put on in the field. Rain washes it, a bay cleans it */
const grow = (m, k, v) => { m[k] = Math.min(1, m[k] + v * (1 - .75 * m[k])); }, SOIL = () => ({ dust: 0, soot: 0, scr: 0, burn: 0 }); W.soil = SOIL; let shots = 0, taken = 0, fell = false, hot = 0, keepT = 0;
const KEY = 'im-soil', saved = (() => { try { return JSON.parse(localStorage.getItem(KEY)) || {}; } catch { return {}; } })(), put = () => { try { localStorage.setItem(KEY, JSON.stringify(saved)); } catch { } };
const mine = W.mine = r => { if (!r.soil) { const o = saved[r.kind || P.F?.id], s = r.soil = SOIL(); if (o) for (const k in s) s[k] = G.clamp(+o[k] || 0, 0, 1); } return r.soil; };
/* out in the open, under falling water */
const rained = () => { const r = G.weather?.rain || 0; return r > .12 && !G.orbit.on && !G.shelter?.on && !G.shelter?.h ? r : 0; };
W.dirt = dt => { const m = P.mech, s = mine(m), st = G.stats, sp = Math.min(P.vel.length(), 60), low = !G.orbit.on && P.alt < 26, ns = Math.max(0, st.shots - shots), nt = Math.max(0, st.taken - taken), rn = rained(); shots = st.shots; taken = st.taken; grow(s, 'soot', Math.min(ns, 20) * .0020 + nt * .0008); grow(s, 'scr', nt * .0011);
  /* a fight wears by itself: grit in the air, things thrown up, metal on metal */ if (ns || nt) hot = 6; else hot = Math.max(0, hot - dt); if (hot > 0) { grow(s, 'scr', dt * .0016); grow(s, 'soot', dt * .0010); if (!G.orbit.on && P.alt < 60) grow(s, 'dust', dt * .0035); }
  if (low && !rn && !(K.on && G.world.floor(P.pos.x, P.pos.z, 1) <= 0)) grow(s, 'dust', dt * sp * (P.landed ? .00016 : .00005));
  if (G.weight?.down && !fell) { grow(s, 'dust', .10); grow(s, 'scr', .05); } fell = !!G.weight?.down; if (P.mel >= 0 && P.melHit) grow(s, 'scr', dt * .03);
  const h = G.saga?.seq?.k === 'down' ? G.orbit.heat?.value || 0 : 0; if (h > .1) { grow(s, 'burn', dt * h * .05); grow(s, 'soot', dt * h * .008); s.dust = Math.max(0, s.dust - dt * .1 * h); }
  if (rn) { /* a shower takes the dust off in a minute or two, soot much more slowly, and a scratch not at all */ s.dust = Math.max(0, s.dust - dt * .011 * rn * (.25 + s.dust)); s.soot = Math.max(0, s.soot - dt * .0035 * rn * (.25 + s.soot)); }
  if ((keepT -= dt) < 0) { keepT = 5; const id = m.kind || P.F?.id; if (id) { saved[id] = { dust: +s.dust.toFixed(3), soot: +s.soot.toFixed(3), scr: +s.scr.toFixed(3), burn: +s.burn.toFixed(3) }; put(); } } };
/* the bay: washed down and repainted */
W.wash = r => { if (!r) return; r.soil = SOIL(); keepT = 0; };
{ const Z = G.melt, h0 = Z.heal; Z.heal = r => { h0(r); if (r && !Object.values(P.rigs || {}).includes(r)) r.soil = SOIL(); }; }
let air = 0, vy = 0, boost = 0, rl = 0, t0 = 0;
W.update = dt => {
  const m = P.mech; if (!m.root.visible || !P.alive) return; W.dirt(dt); t0 -= dt;
  if (t0 < 0) { t0 = .25; G.models.skin.wear(m, n => { const k = PART[n] || 'leg'; return Math.min(1, Math.max(0, .9 - P.frac(k)) * .22); }); const e = G.duel.e; if (e && e.m && e.max) { const k = Math.max(0, 1 - e.hp / e.max), s = e.m.soil ||= SOIL(); s.scr = Math.max(s.scr, k * .25); s.soot = Math.max(s.soot, k * .2); s.dust = Math.max(s.dust, G.orbit.on ? 0 : .12 + k * .2); } if (e && e.m && e.max) G.models.skin.wear(e.m, () => Math.max(0, .9 - e.hp / e.max) * .22); }
  if (G.orbit.on) { air = 0; } else {
    if (!P.landed) { air += dt; vy = P.vel.y; } else { if (air > .5 && vy < -8 && K.on && G.world.floor(P.pos.x, P.pos.z, 1) > 0) grow(mine(m), 'dust', Math.min(.05, -vy * .0014)); if (air > .5 && vy < -14) for (const s of ['L', 'R']) if (!m.lost?.['leg' + s]) vent(m.p['shin' + s], s === 'L' ? -.7 : .7, -.6, .5, 7); air = 0; vy = 0; }
    if (P.boosting) boost += dt; else { if (boost > 1.2) { for (const s of [-1, 1]) vent(m.p.chest, s * 1.2, 1.6, 1.4, 6); G.audio.play('joint', { gain: .5, rate: .8 }); } boost = 0; }
  }
  // an empty magazine falls clear when a new one goes in
  const Q = G.guns, w = Q.cur(); if (Q.rl > 0 && rl <= 0 && w.kind === 'shell' && !P.saber && !Q.gone.has(Q.i)) { const h = m.lefty ? m.p.handL : m.p.handR, b = new T.Mesh(W.box ||= new T.BoxGeometry(.34, 1.05, .62), G.mat.dark); h.localToWorld(b.position.set(0, -.9, -1.4)); b.quaternion.copy(P.q); G.scene.add(b); G.fx.shed(b, P.vel.clone().multiplyScalar(.9)); const d = G.fx.debris.at(-1); d.v.copy(P.vel).multiplyScalar(.9).add(V(0, -3, 0)); d.w.multiplyScalar(.5); }
  rl = Q.rl; team(dt);
};
/* ---------- ground crew: they stand by every base, and a truck drives up once the machine has settled ---------- */
const S = G.models.skin; W.piece = n => S.piece('crew', n); let site = null, tr = 0;
const seat = (o, x, z, y) => { o.position.set(x - K.ox, y, z - K.oz); o.userData.g = [x, z, y]; };
/* the spot where machines are parked: the near end of the runway, or the edge of an outpost pad */
const stand = W.stand = b => { if (b.spot) return b.spot; if (b.k === 'fort') return b.spot = { gx: b.gx, gz: b.gz, ry: 0, y: b.alt }; const r = K.data.runways.find(r => r[0] === b.n); if (!r) return b.spot = { gx: b.gx + 34, gz: b.gz + 30, ry: -.6 }; const a = r[1][0], [ax, az] = K.ll(a[0], a[1]), [bx, bz] = K.ll(a[2], a[3]), l = Math.hypot(bx - ax, bz - az); return b.spot = { gx: ax + (bx - ax) / l * 160, gz: az + (bz - az) / l * 160, ry: G.yawTo(bx - ax, bz - az) }; };
const build = base => {
  const b = stand(base), g = new T.Group(), a = b.ry || 0, put = (n, u, v, r, k = 'crew') => { const o = W.piece(n), x = b.gx + u * Math.cos(a) + v * Math.sin(a), z = b.gz - u * Math.sin(a) + v * Math.cos(a); seat(o, x, z, b.y ?? K.land(x - K.ox, z - K.oz)); o.rotation.y = a + r; o.userData.k = k; o.userData.n = n; o.userData.r = o.rotation.y; g.add(o); return o; };
  put('marshal', 0, -34, Math.PI, 'marshal'); put('mechanic', -24, -20, 2.4); put('mechanic', -27.500, -18.500, -1.2); put('mechanic', 27, -10, -1.9); for (const [u, v, r] of [[-30, -14, .1], [-30, -9.500, .02], [-34, -12, 1.4], [33, -4, .3]]) put('crate', u, v, r, 'box'); const t = put('tug', b.y ? 18 : 62, b.y ? 47 : 40, 0, 'truck'); G.scene.add(g); site = { b: base, g, t, home: t.userData.g.slice(), go: 0 };
};
const team = dt => {
  if (!G.sim || !G.simu.world || G.orbit.on) { if (site) { G.scene.remove(site.g); site = null; } return; }
  tr -= dt; if (tr < 0) { tr = 1; const b = G.saga.nearBase(), q = stand(b), d = Math.hypot(P.pos.x + K.ox - q.gx, P.pos.z + K.oz - q.gz); if (site && (site.b !== b || d > 1500)) { G.scene.remove(site.g); site = null; } if (!site && d < 1200 && K.ready()) build(b); }
  if (!site) return; const px = P.pos.x + K.ox, pz = P.pos.z + K.oz;
  for (const o of site.g.children) { const u = o.userData, g = u.g; const dx = g[0] - px, dz = g[1] - pz, l = Math.hypot(dx, dz) || 1;
    if (u.k === 'truck') { const s = P.landed && P.vel.length() < 2 && l < 260 && !G.shelter?.h, ry = P.yaw, tx = s ? px + Math.cos(ry) * 15 : site.home[0], tz = s ? pz - Math.sin(ry) * 15 : site.home[1], ex = tx - g[0], ez = tz - g[1], e = Math.hypot(ex, ez); u.v = G.damp(u.v || 0, e > 1.5 ? Math.min(13, e * .6) : 0, 1.6, dt); if (e > .8) { u.r += G.clamp(G.wrap(Math.atan2(-ex, -ez) - u.r), -.9 * dt, .9 * dt); g[0] -= Math.sin(u.r) * u.v * dt; g[1] -= Math.cos(u.r) * u.v * dt; } g[2] = K.land(g[0] - K.ox, g[1] - K.oz); o.rotation.y = u.r; }
    else { if (l < 8 && u.k !== 'box') { g[0] += dx / l * 7 * dt; g[1] += dz / l * 7 * dt; } if (u.k === 'marshal') { o.rotation.y = Math.atan2(dx, dz); o.rotation.z = .05 * Math.sin(G.time * 3.2); } }
    o.position.set(g[0] - K.ox, g[2], g[1] - K.oz); }
};
W.site = () => site;
})();
