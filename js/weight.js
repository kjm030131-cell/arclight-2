// weight.js : machines that weigh what they look. Blows that stagger, falls, getting up again, a knee on the ground, wrecks that stay where they dropped
(() => {
const T = window.THREE, G = window.G, P = G.player, C = G.combat, X = G.acts, V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), R = (a, b) => a + Math.random() * (b - a), cl = G.clamp, UP = V(0, 1, 0);
const W = G.weight = { bal: 0, kneel: 0, safe: 0, n: { down: 0, stagger: 0, foe: 0, wreck: 0 } }, v = V(), w = V(), d0 = V(), q1 = new T.Quaternion(), q2 = new T.Quaternion(), I = new T.Quaternion();
/* body axes: x right, z back. Which way a push along dir throws something facing yaw */
const into = (dir, yaw, o) => { const c = Math.cos(yaw), s = Math.sin(yaw); return o.set(dir.x * c - dir.z * s, 0, dir.x * s + dir.z * c).normalize(); }, out = (d, yaw, o) => { const c = Math.cos(yaw), s = Math.sin(yaw); return o.set(d.x * c + d.z * s, 0, -d.x * s + d.z * c); };
const fallOf = l => l.z > -.25 ? 'fallB' : 'fallF', hitOf = l => Math.abs(l.x) > .75 ? ['hitL', l.x < 0] : [l.z > 0 ? 'hitF' : 'hitB', false];

/* ---------- the pilot's own machine ---------- */
const A = () => X.of(P.mech), busy = () => G.saga?.seq || G.orbit.on || G.skiff?.on || P.form > 0 || P.formOn || P.boot < 4 || !P.alive || G.duel.only?.();
W.down = false; W.tilt = new T.Quaternion();
W.fall = l => { const a = A(), k = fallOf(l); a.play([[k, .35], [k === 'fallB' ? 'upB' : 'upF', 0]], { sp: 1.15 }); W.down = true; W.sit = false; W.bal = 0; W.n.down++; W.y0 = P.aimYaw; P.mel = -1; P.charge = 0; P.cutDir = ''; G.audio.stop('chargeUp'); G.hud.alert('자세 상실. 점프를 누르면 빨리 일어납니다'); G.audio.play('crash', { gain: .8, rate: .8 }); };
const ph = P.hurt; P.hurt = (d, dir, type) => {
  const was = G.stats.taken; ph(W.down && type !== 'stream' ? d * .4 : d, dir, type); const t = G.stats.taken - was; if (t <= 0 || type === 'stream' || busy() || W.down || G.state !== 'play') return;
  const k = type === 'blade' ? 1.5 : type === 'missile' ? 1.35 : 1; W.bal += t * k / (W.sit ? 100 : 62) * (G.time < W.safe ? .25 : 1); into(dir, P.yaw, w);
  if (W.bal >= 1) { if (P.landed) W.fall(w); else { W.toFall = 2.6; P.stun = Math.max(P.stun, .9); P.vel.y -= 14; P.fly = false; P.hop = true; G.hud.alert('균형 상실. 추락 주의'); } return; }
  if (t * k > 15 && P.landed && !W.sit && G.time > (W.stT || 0) && !(P.boosting)) { W.stT = G.time + 2.2; W.n.stagger++; const [c, m] = hitOf(w); A().play([[c, 0]], { m, sp: 1.25 }); P.stun = Math.max(P.stun, .42); P.mel = -1; P.kick(.5); }
};
const up0 = P.update; P.update = dt => {
  const i = P.inp, r = P.mech; W.bal = Math.max(0, W.bal - dt * .2); W.toFall = Math.max(0, (W.toFall || 0) - dt); if (W.rig !== r) { W.rig?.acts?.drop(); W.rig = r; W.down = W.sit = false; } const a = A();
  if (busy() && a.k) { a.drop(); W.down = W.sit = false; }
  if (W.toFall > 0 && P.landed && !W.down && !busy()) { W.toFall = 0; into(w.copy(P.vel).setY(0).lengthSq() > 4 ? w.copy(P.vel).setY(0).normalize() : G.fwd(P.yaw, 0, w), P.yaw, d0); W.fall(d0); P.stun = 0; }
  // one knee down: the key has to go down while the machine already stands
  const dn = !!i.down, edge = dn && !W.dn; W.dn = dn; const still = Math.abs(i.mx || 0) + Math.abs(i.mz || 0) < .05 && !i.up && !i.boost && !i.dash && !i.melee && P.mel < 0;
  if (!W.sit && !W.down && P.landed && edge && still && !busy() && Math.hypot(P.vel.x, P.vel.z) < 9 && !G.sea?.on) { W.sit = true; a.play([['kneel', 1e9]], { fade: .3 }); a.legs = true; G.audio.play('servoUp', { gain: .6, rate: .7 }); W.knT = 0; }
  if (W.sit) { W.knT += dt; if (W.knT > .62 && !W.knS) { W.knS = true; P.sv -= 1.4; P.kick(.16); G.audio.play('step', { gain: .8, rate: .7 }); for (let k = 0; k < 8; k++) { const e = k / 8 * 6.28; G.fx.ring(P.pos.x + Math.cos(e) * 3, P.floor + .5, P.pos.z + Math.sin(e) * 3, Math.cos(e) * 7, Math.sin(e) * 7, false); } } if (!dn || !still || !P.landed) { W.sit = W.knS = false; if (a.k === 'kneel') { a.out = true; } G.audio.play('servoUp', { gain: .6, rate: .9 }); } }
  W.kneel = G.damp(W.kneel, W.sit ? 1 : 0, 6, dt); W.near = G.damp(W.near || 0, G.sim && !G.simu.fight && !G.enemies.some(e => e.alive && e.pos.distanceToSquared(P.pos) < 4e5) ? 0 : 1, 1.5, dt);
  if (W.down) { for (const k of ['fire', 'heavy', 'paint', 'melee', 'dash', 'under', 'opt', 'guard', 'morph', 'ciws']) i[k] = false; P.stun = Math.max(P.stun, .12); P.pin = true; P.boosting = false; if (i.up && a.u > .2) a.sp2 = 1.7; if (a.out || !a.k || a.k[0] === 'u' && a.u > .93) { W.down = false; W.safe = G.time + 5; a.sp2 = 0; if (a.k && !a.out) a.out = true; } } P.pin = W.down;
  if (a.k) { const g = a.tick(a.sp2 && a.k[0] === 'u' ? dt * a.sp2 : dt, (k, c, at) => { X.thud(v.copy(P.pos), k, true); P.sv -= k * 1.5; G.cockpit.jolt(w.set(c === 'fallB' ? 0 : .2, -.5, c === 'fallB' ? 1 : -1), 20 * k); }); out(g, P.yaw, v); P.pos.add(v); }
  up0(dt); tilt();
};
/* what the trunk does to the eye and to the cabin */
const tilt = () => { const a = W.rig?.acts; if (!a || !a.k || a.legs || a.w <= 0) { W.tilt.identity(); W.on = 0; return; } X.trunk(a, q1); q2.copy(I).slerp(q1, a.w); q1.setFromAxisAngle(UP, P.yaw); W.tilt.copy(q1).multiply(q2).multiply(q1.invert()); W.on = a.w; W.tk = q2; };
const cam0 = P.camera, EYE = V(0, 9.85, -2.66); P.camera = (cam, dt) => { cam0(cam, dt); const a = W.rig?.acts; if (!a || !a.k || G.view !== 'cockpit') return; const dy = W.rig.actY || 0; if (W.on) { v.copy(EYE).applyQuaternion(q1.copy(W.tk)).sub(EYE).applyQuaternion(P.q); cam.position.add(v); cam.quaternion.premultiply(W.tilt); } cam.position.y += dy; if (!G.orbit.on) cam.position.y = Math.max(cam.position.y, P.floor + 2.2); };

/* ---------- the other machines ---------- */
const dark = new WeakSet(), char = new WeakMap(), burnt = m => { if (dark.has(m)) return m; let c = char.get(m); if (c) return c; c = T.MeshStandardMaterial.prototype.clone.call(m); c.onBeforeCompile = m.onBeforeCompile; c.customProgramCacheKey = m.customProgramCacheKey; c.userData = m.userData; c.color.multiplyScalar(.34); c.roughness = Math.min(1, (c.roughness ?? .6) + .25); c.metalness = (c.metalness || 0) * .6; c.envMapIntensity = .5; char.set(m, c); dark.add(c); return c; };
/* the poured shapes and the plates they stand for change together, so a wreck costs no more to draw than it did alive */
const char1 = root => { const L = root.userData.fused?.sk.list || []; for (const l of L) { const own = l.o.material === l.m; l.m = burnt(l.m); if (own) l.o.material = l.m; } root.traverse(o => { if (o.isMesh && o.material?.isMeshStandardMaterial && !o.material.transparent && !dark.has(o.material)) o.material = burnt(o.material); }); };
const standing = e => !G.orbit.on && e.pos.y - 8 <= G.world.floor(e.pos.x, e.pos.z, e.pos.y - 8) + .6;
const push = e => { const l = into(e.hitD || w.copy(e.pos).sub(P.pos).setY(0), e.yaw, d0); return l; };
/* posture gone: it goes over, lies there, and has to get up */
W.broke = e => { if (!e.m?.p || e.kind !== 'mang') return; const k = fallOf(push(e)), a = X.of(e.m); a.play([[k, R(.5, 1)], [k === 'fallB' ? 'upB' : 'upF', 0]], { sp: 1.12 }); e.bk = 9; W.n.foe++; };
const carry = (e, a, dt, mine) => { const g = a.tick(dt, k => { X.thud(w.copy(e.pos), k * .9); e.sv -= 1; }); out(g, e.yaw, v); e.pos.add(v); };
const rest = { big: true, air: false, phase: 0, stride: 0, crouch: 0, thrust: 0, push: V(), vel: V(), aim: V(.2, -.5, -.8).normalize(), recoil: 0, melee: -1, lower: 1 };
const weigh = (e, dt) => { const Wd = G.world, fl = Wd.floor(e.pos.x, e.pos.z, e.pos.y - 8), air = e.pos.y - 8 > fl + .4; if (!G.orbit.on) e.vel.y -= air ? 34 * dt : 0; e.vel.multiplyScalar(Math.exp(-(air ? .5 : 3.2) * dt)); e.pos.addScaledVector(e.vel, dt); Wd.collide(e.pos, e.vel, 4.6, 8, dt); if (e.pos.y - 8 <= fl && !G.orbit.on) { const s = -e.vel.y; e.pos.y = fl + 8; e.vel.y = 0; e.b = null; if (s > 16) { X.thud(w.copy(e.pos), cl(s / 40, .4, 1.3)); return -1; } } return air; };
W.reel = (e, dt) => { const a = e.m?.acts; if (!a || !a.k || e.kind !== 'mang') return false; e.t += dt; e.thr = 0; e.threat = 0; const air = weigh(e, dt) === true; if (air && a.k[0] === 'f' && a.u > .42) dt *= 0; /* still coming down: the fall waits for the ground */ e.bk = 1; carry(e, a, dt);
  e.root.position.copy(e.pos); e.root.rotation.set(0, e.yaw, 0, 'YXZ'); e.kx = e.kz = e.kvx = e.kvz = 0; e.m.pose(e.t, dt || 1e-4, rest); if (e.lost && e.m.p.blade) e.m.p.blade.visible = false; e.root.updateMatrixWorld(); if (Math.random() < dt * 9) G.fx.sparks(e.mid().setY(e.pos.y - 3), 4, [2.4, 3.2, 5], 16);
  if (a.out || a.k[0] === 'u' && a.u > .95) { a.out = true; e.bk = 0; e.mode = 'hop'; e.perch(); e.goalT = 5; e.fireT = R(1, 2); } return true; };
/* dead: the knees give or it is thrown over, and the wreck burns where it lies */
W.die = (e, q) => { if (!e.m?.p) return; const a = X.of(e.m), st = standing(e), l = push(e).clone(), heavy = (e.lastD || 0) > 90; q.st = st; q.T = R(26, 40); q.cook = Math.random() < .28 ? R(3.5, 7) : 1e9; q.smk = 0; a.play([[st && !heavy && Math.random() < .55 ? 'slump' : fallOf(l), 1e9]], { sp: 1.05, m: Math.random() < .5, fade: .22 }); for (const f of e.m.flames || []) { f.off = true; } e.ribs.forEach(G.fx.drop); W.n.wreck++; if (C.dying.length > 6) C.dying[0].T = 0; e.root.rotation.order = 'YXZ'; };
W.limp = (e, q, dt) => {
  const a = e.m.acts; if (!a || G.orbit.on) return null; q.t += dt; e.t += dt; const air = weigh(e, dt) === true; if (air) { q.sp = (q.sp || 0) + dt * .5; } else if (q.air && !q.hit) { q.hit = 1; G.fx.boom(w.copy(e.pos).setY(e.pos.y - 5), .8); G.audio.play('boom', { pos: e.pos, gain: 1, rate: .8 }); } q.air = air;
  carry(e, a, air && a.k[0] === 'f' && a.u > .45 ? 0 : dt); e.root.position.copy(e.pos); e.root.rotation.x = G.damp(e.root.rotation.x, air ? Math.min(.5, q.sp) : 0, air ? 2 : 8, dt); e.root.rotation.z = G.damp(e.root.rotation.z, air ? .35 * e.side : 0, 6, dt);
  if (q.t < 6 || a.u < 1) { e.m.pose(e.t, dt, rest); e.m.p.blade.visible = false; for (const k in e.off || {}) if (e.off[k]) for (const n of { armR: ['farmR', 'handR', 'uarmR', 'padR'], armL: ['farmL', 'handL', 'uarmL', 'padL'], leg: ['shinR', 'footR'], head: ['head'] }[k] || []) if (e.m.p[n]) e.m.p[n].visible = false; e.root.updateMatrixWorld(); }
  if (q.t > .9 && !q.ch) { q.ch = 1; char1(e.root); }
  const c = e.m.p.chest.getWorldPosition(w); if (q.t < 2.2 && q.t > (q.n || 0) * .42 + .12) { q.n = (q.n || 0) + 1; const p = c.clone().add(v.set(R(-2.5, 2.5), R(-2, 3), R(-2.5, 2.5))); G.fx.boom(p, R(.2, .42)); G.fx.sparks(p, 14, [2.2, 3, 5], 30); G.audio.play('hit', { pos: p, gain: .9, rate: R(.6, .9) }); }
  const D = e.pos.distanceTo(P.pos); if ((q.smk -= dt) < 0 && D < 1400) { q.smk = .16; const k = cl(1.15 - q.t / q.T, .15, 1); G.fx.wreck(c, k, q.t); }
  if (q.t > q.cook) { e.burst0(true); if (D < 260) P.kick(.55 * (1 - D / 260)); return true; }
  if (q.t > q.T && (D > 90 || q.T === 0 || q.t > q.T + 20)) { G.fx.dust(c.x, c.y, c.z, 9, [.06, .055, .05]); G.scene.remove(e.root); return true; } return false; };

const sp0 = C.spawn; C.spawn = (kind, p) => { const e = sp0(kind, p); if (kind !== 'mang' || !e?.m?.p) return e; for (const f of e.m.flames || []) f.off = false; const a = X.of(e.m), hurt = e.hurt, up = e.update, hd = V();
  e.hurt = (d, at, h, dart) => { const hp = e.hp; if (at) { e.hitD = C.ally ? null : hd.copy(e.pos).sub(P.pos).setY(0).normalize(); } e.lastD = d; hurt.call(e, d, at, h, dart); const t = hp - e.hp; if (e.alive && t > 42 && e.bk <= 0 && e.mel < 0 && G.time > (e.stT || 0) && standing(e)) { e.stT = G.time + 3; const [k, m] = hitOf(push(e)); a.play([[k, 0]], { m, sp: 1.1 }); e.burst = 0; e.tell = false; e.fireT = Math.max(e.fireT, 1.1); e.sdT = 1.4; W.n.stagger++; } };
  e.update = dt => { if (a.k && !(e.bk > 0)) { carry(e, a, dt); if (a.k && !a.out) { e.vel.x *= Math.exp(-5 * dt); e.vel.z *= Math.exp(-5 * dt); } } up.call(e, dt); }; return e; };
W.reset = () => { W.bal = 0; W.down = W.sit = P.pin = false; W.toFall = 0; W.rig?.acts?.drop(); W.tilt.identity(); W.on = 0; }; const rs = P.reset; P.reset = () => { rs(); W.reset(); };
})();
