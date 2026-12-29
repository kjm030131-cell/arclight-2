// pierce.js : a thrust through the cockpit. The point meets the plate, the plate heats and gives, the blade goes in by its own length, and the machine
// is not blown up: its lights go out, its knees fold and it falls over under its own weight, with the hole still glowing in its chest
(() => {
const T = window.THREE, G = window.G, C = G.combat, P = G.player, F = G.fx, M = G.melt, V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), R = (a, b) => a + Math.random() * (b - a), sm = (a, b, x) => G.smooth(a, b, x), UP = V(0, 1, 0);
const X = G.pierce = { pin: null, wrecks: [], n: { pin: 0, down: 0, shot: 0, off: 0 } }, a = V(), b = V(), c = V(), q0 = new T.Quaternion(), NIGHT = new T.MeshStandardMaterial({ color: 0x07080a, roughness: .5, metalness: .3 });
/* where the hatch is on this machine, in the chest's own space */
const spot = e => e.m.hatchAt ||= V(0, e.m.D.sh[1] * .87, -1.1);
const at = (e, out) => e.m.p.chest.localToWorld(out.copy(spot(e))), front = (e, out) => out.set(0, 0, -1).transformDirection(e.m.p.chest.matrixWorld);
const ok = e => e.kind === 'mang' && e.alive && e.m?.p?.chest && !e.pinned;
/* how far the line of sight passes from the hatch */
const miss = (e, from, dir) => { at(e, b).sub(from); const l = b.dot(dir); return l < 0 ? 99 : b.addScaledVector(dir, -l).length(); };
const TOL = 2.5; X.REACH = 18.5;

/* ---------- the blade goes in ---------- */
X.take = (e, dir) => {
  if (!ok(e) || X.pin) return false; const open = e.bk > 0; if (!open && (e.sh > 0 || e.gdT > 0)) return false; const f = G.camera.getWorldDirection(V()); if (!open && (miss(e, G.camera.position, f) > TOL || front(e, a).dot(dir) > -.2)) return false;
  const firm = !open && e.hp > e.max * .7, d = V(e.pos.x - P.pos.x, 0, e.pos.z - P.pos.z).normalize(), l = spot(e).clone(); e.pinned = true; e.mel = -1; e.burst = 0; e.tell = false; e.threat = 0; if (C.duel === e) C.duel = null;
  // two bodies of about the same weight: what the runner brought is shared
  const v = P.vel.clone().add(e.vel).multiplyScalar(.5); v.y *= .4; if (v.length() > 34) v.setLength(34); e.vel.copy(v); P.vel.copy(v); X.n.pin++; X.pin = { e, d, l, t: 0, firm, T: firm ? .52 : 1.35, set: M.bore(e.m, 'chest', l), back: 0, s: 0, z: 0, gap: P.pos.distanceTo(e.pos) };
  at(e, a); F.sparks(a, 60, [6, 4, 2], 60); F.flash(a, 1.8, [2.4, 1.7, .9], .08); F.light(a, 0xffb060, 160, 6); G.hitstop = .06; P.kick(.7); G.audio.play('cut', { gain: 1.2 }); G.audio.play('clang', { pos: e.pos, gain: .9, rate: .7 }); return true; };
const jet = (p, d, n, sp, w = .5) => { for (let i = 0; i < n; i++) { a.set(R(-w, w), R(-w, w), R(-w, w)).add(d).multiplyScalar(sp * R(.4, 1)); F.fire.add({ x: p.x, y: p.y, z: p.z, vx: a.x, vy: a.y + 2, vz: a.z, g: G.orbit.on ? 0 : -16, drag: .5, life: R(.25, .8), s0: R(.1, .28), s1: .04, a: 1, c: [5, 2.6, .8], cool: .7 }); } };
const limp = (e, dt, k, jit) => { const w = jit * .5; e.m.pose(e.t, dt, { big: true, air: false, phase: 0, stride: 0, crouch: .6 + k * 1.7, thrust: 0, push: a.set(0, 0, 0), vel: b.set(0, 0, 0), aim: c.set(.25 + Math.sin(e.t * 31) * w * .2, -.35 - .6 * k + Math.sin(e.t * 23) * w * .2, -.6).normalize(), recoil: 0, melee: -1, lower: 1 }); if (e.m.p.blade) e.m.p.blade.visible = false; for (const f of e.m.flames || []) f.visible = false; };
/* the two machines stand locked while it burns through */
const hold = dt => {
  const q = X.pin, e = q.e; if (!P.alive || !e.alive && !q.done) { free(); return; } q.t += dt; e.t += dt; const W = G.world, t = q.t, u = t / q.T, fl = W.floor(e.pos.x, e.pos.z, e.pos.y - 8), low = !G.orbit.on && e.pos.y - 8 <= fl + .6;
  if (!G.orbit.on) e.vel.y = low ? Math.max(0, e.vel.y) : e.vel.y - 24 * dt; const fr = Math.exp(-(low ? 2.6 : .4) * dt); e.vel.x *= fr; e.vel.z *= fr; e.pos.addScaledVector(e.vel, dt); W.collide(e.pos, e.vel, 4.6, 8, dt); if (!G.orbit.on && e.pos.y < fl + 8) e.pos.y = fl + 8; if (low && e.vel.length() > 6 && Math.random() < dt * 30) F.dust(e.pos.x + R(-3, 3), fl + 1, e.pos.z + R(-3, 3), 4);
  // in by the length of the blade: slow while the plate holds, then all at once
  const deep = q.firm ? .7 * sm(0, .5, u) : 1.1 * sm(0, .34, u) + 3.9 * sm(.34, .62, u) - 6 * sm(.86, 1, u), want = X.REACH - deep; q.gap += (want - q.gap) * (1 - Math.exp(-dt * (t < .12 ? 18 : 26))); b.copy(e.pos).addScaledVector(q.d, -q.gap); b.y = P.landed ? P.pos.y : G.damp(P.pos.y, e.pos.y, 8, dt); P.vel.copy(b).sub(P.pos).multiplyScalar(1 / Math.max(dt, .008)); if (P.vel.length() > 60) P.vel.setLength(60); P.vel.lerp(e.vel, .4); P.pos.x += (b.x - P.pos.x) * Math.min(1, dt * 14); P.pos.z += (b.z - P.pos.z) * Math.min(1, dt * 14); P.pos.y = b.y;
  if (u < .84) P.mel = .56; const I = P.inp; I.tx = I.tz = 0; I.fire = I.heavy = I.dash = false;
  // the pilot's eyes stay on the point
  { at(e, b).sub(G.camera.position); const k = 1 - Math.exp(-dt * 7); P.look(-G.wrap(G.yawTo(b.x, b.z) - P.aimYaw) * k, (P.aimPitch - Math.atan2(b.y, Math.hypot(b.x, b.z)) + .13) * k); }
  // the way it stands: shoved back, twitching, then nothing
  const push = sm(0, .1, u) * (1 - .6 * sm(.62, 1, u)), jit = q.firm ? 1 : 1 - sm(.5, .72, u); e.yaw = G.yawTo(-q.d.x, -q.d.z); limp(e, dt, q.firm ? 0 : .5 * sm(.6, 1, u), jit); e.root.position.copy(e.pos); e.root.position.y -= q.firm ? 0 : 1.4 * sm(.6, 1, u); e.root.rotation.set(-.10 * push + Math.sin(e.t * 47) * .010 * jit, e.yaw, Math.sin(e.t * 39) * .009 * jit, 'YXZ'); e.root.updateMatrixWorld(true);
  const p = at(e, V()), nd = q.d.clone().negate().addScaledVector(UP, .25), gr = q.firm ? .3 * sm(0, 1, u) : .22 * sm(0, .34, u) + .42 * sm(.3, .8, u); q.set(u > .12 ? gr : -gr - .1, G.time + (u > .5 ? 1.2 : 0));
  if ((q.s -= dt) <= 0 && u < .86) { q.s = .03; jet(p, nd, 5 + 6 * u | 0, 24, .75); if (Math.random() < .5) M.drip(p.clone().add(a.set(R(-.8, .8), R(-1.2, .1), R(-.8, .8))), R(.5, 1.6), e.root); F.smoke.add({ x: p.x, y: p.y, z: p.z, vx: R(-1, 1) + nd.x * 3, vy: R(2, 5), vz: R(-1, 1) + nd.z * 3, drag: .9, life: R(.7, 1.3), s0: .5, s1: 2.6, a: .20, c: [.10, .09, .085], k: 1, w: R(-.6, .6) }); }
  if ((q.z -= dt) <= 0 && u < .8) { q.z = .11; F.light(p, 0xff8a3c, 45 + 30 * Math.random(), 7); G.audio.play('cut', { pos: p, gain: .32 + .2 * u, rate: R(.55, .8) }); P.kick(.10 + .12 * u); }
  // out through the back
  if (!q.firm && !q.back && u > .5) { q.back = 1; const o = p.clone().addScaledVector(q.d, 6.5); jet(o, q.d, 46, 46, .32); F.sparks(o, 40, [6, 3.4, 1.2], 50); F.flash(o, 2, [2.6, 1.6, .7], .08); F.light(o, 0xffa050, 240, 6); P.kick(.45); G.hitstop = .05; G.audio.play('crash', { pos: e.pos, gain: 1, rate: 1.15 }); const h = e.m.p.chest, L = h.worldToLocal(o.clone()); q.out = M.bore(e.m, 'chest', V(q.l.x, q.l.y, L.z)); }
  q.out?.(.32 * sm(.5, .7, u), G.time + .8); if (!q.dark && !q.firm && u > .62) { q.dark = 1; dark(e, .9); G.audio.play('servoUp', { pos: e.pos, gain: .9, rate: .42 }); }
  if (u >= 1) { jet(p, nd, 26, 26, .6); if (q.firm) { const h = e.max * .42; free(); X.n.off++; e.vel.addScaledVector(q.d, 46); e.vel.y += 8; P.vel.addScaledVector(q.d, -8); P.cutting = true; e.hurt(h, p, null); P.cutting = false; if (e.alive) { e.po = Math.min(.95, (e.po || 0) + .5); G.hud.note('얕게 들어감', 0); } } else { free(); P.vel.addScaledVector(q.d, -10); down(e, q.d, '조종석 관통'); } P.mel = P.mel >= 0 ? .7 : -1; }
};
const free = () => { const q = X.pin; X.pin = null; if (!q) return; q.e.pinned = false; for (const f of q.e.m.flames || []) f.visible = true; if (q.e.m.p.blade && !q.e.lost) q.e.m.p.blade.visible = true; };

/* ---------- the lights go out ---------- */
const dark = (e, T0) => { const L = []; e.m.root.traverse(o => { if (!o.isMesh || !o.visible) return; const m = o.material; if (m && !m.transparent && (m.isMeshBasicMaterial || m.emissive && m.emissiveIntensity > .2 && m.emissive.r + m.emissive.g + m.emissive.b > .3 && !m.emissiveMap)) L.push([o, m]); }); e.lamps = { L, t: 0, T: T0 }; };
const lamps = (e, dt) => { const q = e.lamps; if (!q) return; q.t += dt; const on = q.t < q.T && Math.random() > q.t / q.T; for (const [o, m] of q.L) o.material = on ? m : NIGHT; };

/* ---------- and it falls ---------- */
const down = (e, dir, say) => {
  e.end = true; e.alive = false; e.hp = 0; e.pinned = false; G.stats.kills++; G.stats.score += e.k.score + 300; G.gear?.kill(e); G.stats.last = e.name; if (C.duel === e) C.duel = null; e.ribs?.forEach(F.drop); if (e.ribs) e.ribs = []; if (e.guard) e.guard.visible = false; if (!e.lamps) dark(e, .8); X.n.down++; G.hud.note(say, 1); e.off = e.off || {};
  const s = Math.random() < .5 ? -1 : 1, g = R(.25, .75) * s, f = dir.clone().setY(0).normalize().applyAxisAngle(UP, g), ax = V(f.z, 0, -f.x), w = { e, t: 0, th: 0, om: 0, ax, f, s: 0, hit: 0, q: e.root.quaternion.clone(), air: 0, knee: 0, tw: R(-.12, .12), foot: V() }; X.wrecks.push(w); while (X.wrecks.length > 5) gone(X.wrecks.shift()); };
const gone = w => { G.scene.remove(w.e.root); M.heal(w.e.m); };
const sink = (w, dt) => {
  const e = w.e, W = G.world, o = G.orbit.on; w.t += dt; lamps(e, dt); if (w.t > 150 || w.t > 40 && e.pos.distanceTo(P.pos) > 700) return gone(w), true;
  const p = at(e, V()); if ((w.s -= dt) <= 0) { const k = Math.exp(-w.t * .035); w.s = w.t < 4 ? .05 : .16 / Math.max(.25, k); if (p.distanceTo(P.pos) < 500) { F.smoke.add({ x: p.x + R(-.4, .4), y: p.y, z: p.z + R(-.4, .4), vx: R(-.6, .6), vy: R(2.5, 5), vz: R(-.6, .6), drag: .35, life: R(2, 4), s0: .7, s1: 5, a: .26 * k + .05, c: [.055, .052, .05], k: 1, w: R(-.4, .4) }); if (w.t < 3 && Math.random() < .4) M.drip(p.clone(), R(.4, 1.2), e.root); if (w.t < 9 && Math.random() < .10) jet(p, UP, 7, 11, .8); } }
  if (w.still) return false; e.t += dt; if (o) { e.pos.addScaledVector(e.vel, dt); w.q.premultiply(q0.setFromAxisAngle(w.ax, .22 * dt)); limp(e, dt, .4, 0); e.root.position.copy(e.pos); e.root.quaternion.copy(w.q); e.root.updateMatrixWorld(true); return false; }
  const fl = W.floor(e.pos.x, e.pos.z, e.pos.y - 7); if (e.pos.y - 8 > fl + .3 && !w.knee) { e.vel.y -= 24 * dt; w.air += dt; w.th += .5 * dt * Math.min(1, w.air * 2); } else { if (e.vel.y < -9) { G.audio.play('land', { pos: e.pos, gain: 1, rate: .85 }); for (let i = 0; i < 12; i++) F.dust(e.pos.x + R(-4, 4), fl + 1, e.pos.z + R(-4, 4), 5); w.om += .5; } e.vel.y = 0; e.pos.y = fl + 8; w.knee += dt; const k = Math.exp(-3.5 * dt); e.vel.x *= k; e.vel.z *= k; } e.pos.x += e.vel.x * dt; e.pos.y += e.vel.y * dt; e.pos.z += e.vel.z * dt;
  // knees first, then the whole weight swings over the feet like a felled tree
  const kn = sm(.05, .85, w.knee), lie = 1.40; if (w.knee > .45) { w.om += 1.75 * Math.sin(Math.min(1.5, w.th + .10)) * dt; w.th += w.om * dt; if (w.th >= lie) { const hard = w.om; w.th = lie; w.om = hard > .5 ? -hard * .13 : 0; if (w.hit++ < 2 && hard > .4) { const m = e.pos.clone().addScaledVector(w.f, 7), y = W.floor(m.x, m.z, e.pos.y) + .6, D = m.distanceTo(P.pos), z = Math.min(1, hard); G.audio.play('land', { pos: m, gain: 1.1 * z, rate: .72 }); if (w.hit === 1) G.audio.play('crash', { pos: m, gain: .8 * z, rate: .7 }); for (let i = 0; i < 30 * z; i++) { const r = R(0, 6.28), d = R(2, 9); F.dust(m.x + Math.cos(r) * d, y, m.z + Math.sin(r) * d, 6); } F.sparks(m.setY(y + 1), 24 * z | 0, [5, 2.8, 1], 24); if (D < 160) { P.kick(.8 * z * (1 - D / 160)); P.sv -= 1.2 * z * (1 - D / 160); } const B = W.at(m.x, m.z, 3); if (B && B.top > e.pos.y - 6) W.damageBuilding(B, 160); } if (w.hit > 3 || !w.om) { w.om = 0; w.rest = (w.rest || 0) + dt; } } }
  limp(e, dt, kn, 0); const h = 8 - 2.6 * kn - .9 * sm(.7, 1.35, w.th), fy = e.pos.y - 8; q0.setFromAxisAngle(w.ax, w.th); w.foot.copy(UP).multiplyScalar(h).applyQuaternion(q0); e.root.position.set(e.pos.x + w.foot.x, fy + w.foot.y + 1.9 * sm(.5, 1.35, w.th), e.pos.z + w.foot.z); e.root.quaternion.copy(q0).multiply(w.q); if (w.tw) e.root.rotateY(w.tw * kn); e.root.updateMatrixWorld(true); if (w.rest > .8 && w.t > 2) w.still = true; return false;
};

/* ---------- a round through the same place ---------- */
const sp = C.spawn; C.spawn = (kind, p0) => { const e = sp(kind, p0); if (kind !== 'mang') return e; const up = e.update, hurt = e.hurt, die = e.die; e.update = dt => { if (e.pinned) return; up.call(e, dt); };
  e.hurt = (d, h, k, dart) => { e.shot = null; if (e.alive && h && !C.ally && !P.cutting && !dart && !e.pinned && !(e.sh > 0) && d > 14) { const u = c.copy(h).sub(G.camera.position).normalize().clone(); if (front(e, a).dot(u) < -.35 && miss(e, h.clone().addScaledVector(u, -6), u) < 1.5) { d *= 1.8; e.shot = u; const z = d > 90; const s = M.bore(e.m, 'chest', spot(e)); s(z ? .45 : .2, G.time + (z ? 1.5 : 0)); } } hurt.call(e, d, h, k, dart); };
  e.die = () => { if (e.shot && !e.end) { X.n.shot++; const s = M.bore(e.m, 'chest', spot(e)); s(.65, G.time + 1); at(e, b); jet(b.clone(), e.shot, 30, 34, .5); F.flash(b, 2, [2.4, 1.6, .8], .08); G.audio.play('crash', { pos: e.pos, gain: 1 }); e.vel.addScaledVector(e.shot, 12); return down(e, e.shot, '조종석 명중'); } die.call(e); }; return e; };

/* ---------- where to put the point: a small mark, only with the blade out and only up close ---------- */
const mk = (() => { const k = document.createElement('canvas'); k.width = k.height = 64; const x = k.getContext('2d'); x.strokeStyle = '#fff'; x.lineWidth = 5; for (let i = 0; i < 4; i++) { x.save(); x.translate(32, 32); x.rotate(i * Math.PI / 2 + Math.PI / 4); x.beginPath(); x.moveTo(-9, -24); x.lineTo(0, -15); x.lineTo(9, -24); x.stroke(); x.restore(); } const s = new T.Sprite(new T.SpriteMaterial({ map: new T.CanvasTexture(k), transparent: true, depthTest: false, depthWrite: false, fog: false, color: 0xffb35a })); s.renderOrder = 9; s.visible = false; return s; })();
const mark = () => { mk.visible = false; if (!P.saber || X.pin || !P.alive || G.duel.only?.()) return; const f = G.camera.getWorldDirection(c); let g = null, gd = 75; for (const e of G.enemies) { if (!ok(e) || e.sh > 0 && !(e.bk > 0)) continue; const D = e.pos.distanceTo(P.pos); if (D < gd && (e.bk > 0 || front(e, a).dot(b.copy(e.pos).sub(P.pos).normalize()) < -.2)) { gd = D; g = e; } } if (!g) return; const on = g.bk > 0 || miss(g, G.camera.position, f) < TOL; at(g, mk.position); const D = mk.position.distanceTo(G.camera.position); mk.scale.setScalar(D * (on ? .030 : .040)); mk.material.opacity = on ? .95 : .5; mk.material.color.set(on ? 0xff6a3a : 0xffb35a); mk.visible = true; if (!mk.parent) G.scene.add(mk); };
const up0 = C.update; C.update = dt => { up0(dt); if (X.pin) hold(dt); X.wrecks = X.wrecks.filter(w => !sink(w, dt)); mark(); };
const cl0 = C.clear; C.clear = () => { X.pin = null; X.wrecks.forEach(gone); X.wrecks.length = 0; mk.visible = false; cl0(); };
X.shift = (dx, dz) => { for (const w of X.wrecks) { w.e.pos.x -= dx; w.e.pos.z -= dz; w.e.root.position.x -= dx; w.e.root.position.z -= dz; } };
})();
