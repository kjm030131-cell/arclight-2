// combat.js : bolts, darts, missiles, raider AI
(() => {
const T = window.THREE, G = window.G, C = G.combat = { darts: [], missiles: [], flares: [] };
const W = () => G.world, V = () => new T.Vector3(), R = (a, b) => a + Math.random() * (b - a), t1 = V(), t2 = V(), t3 = V(), t3b = V();

/* ---------- bolts ---------- */
C.bolt = o => { if (G.shots.length < 236) G.shots.push({ life: 2.2, w: .5, len: 18, c: [1, 3, 3.4], ...o }); };
/* blast wave: falls off with distance. skip took the direct hit already */
C.blast = (p, rad, dmg, skip, tint) => { p = p.clone(); G.fx.boom(p, rad / 20, tint); G.scar.near(p, Math.min(13, rad * .5)); G.audio.play('boom', { pos: p, gain: 1.1, rate: tint ? 1.2 : .85 }); for (const e of [...G.enemies]) { if (!e.alive || e === skip) continue; const D = e.mid().distanceTo(p) - e.radius; if (D < rad) { G.strike?.say('blast', { r: G.clamp(rad * .30 * (1.15 - Math.max(0, D) / rad), 2.2, 8) }); e.hurt(dmg * (1 - Math.max(0, D) / rad * .6), p.clone(), null); } } };
const segSphere = (p, d, L, c, r) => { t3.copy(c).sub(p); const m = G.clamp(t3.dot(d), 0, L); t3.copy(p).addScaledVector(d, m); return t3.distanceToSquared(c) < r * r ? m : -1; };
C.rayEnemies = (o, d, max) => { let best = null; for (const e of G.enemies) if (e.alive) for (const h of e.hits()) { const m = segSphere(o, d, max, h.c, h.r); if (m >= 0 && (!best || m < best.t)) best = { t: m, e, h }; } return best; };
function bolts(dt) {
  const P = G.player;
  for (let i = G.shots.length - 1; i >= 0; i--) {
    const s = G.shots[i], sp = s.v.length(), L = sp * dt, d = t1.copy(s.v).divideScalar(sp); let hit = null; s.life -= dt;
    if (s.kind) { s.t += dt; if (s.fall) s.v.y -= s.fall * dt; if (s.home && s.home.alive) { const to = t2.copy(s.home.mid()).sub(s.p); if (to.dot(d) > 0) { s.v.lerp(to.setLength(sp), 1 - Math.exp(-s.turn * dt)).setLength(sp); d.copy(s.v).divideScalar(sp); } } if (s.kind === 'rocket') { s.v.setLength(Math.min(520, sp + 260 * dt)); G.fx.flash(s.p, 2.4, [4, 2.2, .8], .07); if (Math.random() < dt * 60) G.fx.dust(s.p.x - d.x * 3, s.p.y - d.y * 3, s.p.z - d.z * 3, 2.6, [.24, .23, .22]); } if (s.kind === 'orb') { G.fx.flash(s.p, 5.5 + Math.sin(s.t * 40), [1.6, .7, 2.6], .06); if (Math.random() < dt * 40) G.fx.sparks(s.p, 1, [2.4, 1.2, 4], 9); } }
    const w = W().ray(s.p, d, L, 4);
    if (s.own) { const e = C.rayEnemies(s.p, d, L + 2); if (e && (!w || e.t < w.t)) { hit = t2.copy(s.p).addScaledVector(d, e.t).clone(); if (s.boom) s.near = e.e; C.ally = !!s.ally; G.strike?.say(s.kind === 'orb' ? 'melt' : G.strike.kind(s), { d: d.clone(), and: s.boom ? 'blast' : null, r: s.boom ? s.boom * .26 : 4 }); e.e.hurt(s.dmg, hit, e.h); C.ally = false; } else if (s.boom && s.kind === 'orb' && !w) for (const q of G.enemies) if (q.alive && q.mid().distanceTo(s.p) < q.radius + 5) { hit = s.p.clone(); break; } }
    else if (P.alive) {
      const dist = segSphere(s.p, d, L, t3b.copy(P.pos).setY(P.pos.y + 2.2), 5.5);
      if (dist >= 0) { hit = t2.copy(s.p).addScaledVector(d, dist).clone(); G.strike?.say(G.strike.kind(s), { d: d.clone(), p: s.p.clone() }); P.hurt(s.dmg, d.clone(), 'beam'); }
      else if (!s.passed && segSphere(s.p, d, L, P.pos, 26) >= 0) { s.passed = true; G.audio.play('flyby', { pos: s.p, gain: .8, rate: R(.85, 1.2) }); G.fx.light(s.p, 0xff7a40, 900, 9); }
    }
    if (!hit && w && w.t <= L) { hit = t2.copy(s.p).addScaledVector(d, w.t).clone(); if (w.b) { W().damageBuilding(w.b, s.dmg * (s.own ? 1.2 : 2), hit); G.fx.dust(hit.x, hit.y, hit.z, 5, [.2, .19, .18]); } else if (!G.korea.on) for (let k = 0; k < 7; k++) G.fx.spray(hit.x, 1.8, hit.z, 5); if (!s.boom) G.scar(w, hit, s.own ? 1.5 + Math.min(3.4, s.dmg * .022) : 2.1); }
    if (s.boom && (hit || s.life < 0)) { const at = hit || s.p; C.blast(at, s.boom, s.dmg * .7, s.near, s.kind === 'orb' ? [3, 1.6, 4.6] : null); if (hit && w && w.b) W().damageBuilding(w.b, s.dmg * 2); G.shots.splice(i, 1); continue; }
    if (hit) { G.fx.impact(hit, d, s.c, s.w, s.own); G.fx.light(hit, new T.Color(...s.c).multiplyScalar(.3), 240, 12); G.audio.play('hit', { pos: hit, gain: .7, rate: R(.8, 1.2) }); }
    if (hit || s.life < 0) G.shots.splice(i, 1); else s.p.addScaledVector(s.v, dt);
  }
}

/* ---------- SWARMLINE : guided darts. Each has its own orbit, passes through and comes round again ---------- */
C.launchDarts = locks => {
  const P = G.player; locks.forEach((e, i) => setTimeout(() => {
    if (!P.alive || G.state !== 'play') return; const s = i % 2, p = V().set(s ? 1.6 : -1.6, 6.6, .5).applyQuaternion(P.q).add(P.pos), up = t1.set((s ? 1 : -1) * R(.16, .30), 1, R(.02, .14)).applyQuaternion(P.q).clone();
    const m = G.models.dart(); m.scale.setScalar(1.15); G.scene.add(m);
    C.darts.push({ m, p, v: P.vel.clone().addScaledVector(up, 30), e, t: 0, up: up.clone().normalize(), fan: ((i % 6) - 2.5) / 2.5, side: s ? 1 : -1, passes: 0, rib: G.fx.ribbon([2.2, 1.3, .6], .2, .30), hue: i });
    G.audio.play('dartOut', { gain: .7, rate: 1 + i * .035, pan: s ? .5 : -.5 }); G.fx.launch(p, up.clone().normalize(), .9, P.vel); P.sv -= .35; P.kick(.16);
  }, i * 95));
};
function darts(dt) {
  for (let i = C.darts.length - 1; i >= 0; i--) {
    const d = C.darts[i]; d.t += dt; let kill = d.t > 9 || d.passes > 0;
    if (!d.e || !d.e.alive) d.e = G.enemies.filter(e => e.alive).sort((a, b) => a.pos.distanceToSquared(d.p) - b.pos.distanceToSquared(d.p))[0];
    /* out of the tube on a cold charge and straight up; it hangs for a moment, leans over onto its heading, and only then the motor cuts in. From there the salvo opens like a hand and closes on the target */
    if (d.t < .34) { d.v.multiplyScalar(Math.exp(-1.9 * dt)); d.v.y -= (G.orbit.on ? 0 : 9) * dt; (d.nose ||= d.up.clone()); if (d.e) d.nose.lerp(t1.copy(d.e.mid()).sub(d.p).normalize().addScaledVector(d.up, .8).normalize(), 1 - Math.exp(-9 * G.smooth(.1, .34, d.t) * dt)).normalize(); }
    else if (d.e) {
      if (!d.lit) { d.lit = 1; G.audio.play('whistle', { pos: d.p, gain: .55, rate: R(.62, .95) }); const s0 = Math.max(46, d.v.length()); d.v.copy(d.nose || d.up).multiplyScalar(s0); G.fx.flash(d.p, 3, [6, 4, 2], .1); G.fx.gas('burst', { x: d.p.x, y: d.p.y, z: d.p.z, vx: -d.v.x * .25, vy: -d.v.y * .25, vz: -d.v.z * .25, s: 2.6, life: .9, ease: 2, hot: 1, c: [.40, .40, .41], a: .6, grow: .4 }); d.D0 = d.p.distanceTo(d.e.pos); }
      const to = t1.copy(d.e.mid()).addScaledVector(d.e.vel, .25).sub(d.p), dist = to.length(); to.divideScalar(dist);
      const side = t2.set(-to.z, 0, to.x).normalize(), k = G.clamp((dist - 30) / Math.max(90, (d.D0 || 200) * .8), 0, 1), age = d.t - .34; to.addScaledVector(side, d.side * (.16 + .30 * Math.abs(d.fan)) * k); to.y += (.30 + .16 * d.fan) * k + (d.cool > 0 ? .8 : 0); to.normalize();
      const sp = G.clamp(90 + age * 210, 0, 330); d.cool = Math.max(0, (d.cool || 0) - dt);
      const cur = d.v.length(); d.v.divideScalar(cur).lerp(to, 1 - Math.exp(-(d.cool > 0 ? 1.2 : 2.6 + Math.min(6, age * 5) + (1 - k) * 4) * dt)).normalize().multiplyScalar(G.damp(cur, sp, 4, dt));
      if (dist < d.e.radius + 4 && d.cool <= 0) { d.passes++; d.cool = .55; G.strike?.say('ap', { d: d.v.clone(), and: 'blast', r: 2.2 }); d.e.hurt(72, d.p.clone(), d.e.hits()[0], true); G.fx.sparks(d.p, 16, [5, 3.6, 2], 40); G.fx.flash(d.p, 6, [4, 3, 2], .12); G.audio.play('pierce', { pos: d.p, gain: .9, rate: R(.9, 1.2) }); }
    } else kill = true;
    d.p.addScaledVector(d.v, dt); const b = W().at(d.p.x, d.p.z); if ((b && d.p.y < b.top) || d.p.y < W().ground(d.p.x, d.p.z)) { if (d.t < 1) d.p.y += 40 * dt; else { kill = true; if (b) W().damageBuilding(b, 60); G.scar.near(d.p, 5); } }
    d.m.position.copy(d.p); d.m.lookAt(d.lit || !d.nose ? t1.copy(d.p).sub(d.v) : t1.copy(d.p).sub(d.nose)); d.m.rotateZ(d.hue); if (d.lit) { G.fx.feed(d.rib, d.p); G.fx.motor(d, d.p, d.v, dt); }
    if (kill) { G.fx.boom(d.p, .42); if (d.passes) G.audio.play('boom', { pos: d.p, gain: .55, rate: R(1.3, 1.6) }); G.scene.remove(d.m); G.fx.drop(d.rib); C.darts.splice(i, 1); }
  }
}

/* ---------- hostile missiles and flares ---------- */
C.missile = (p, v, sp = 150) => { if (C.missiles.length < 14) C.missiles.push({ p: p.clone(), v: v.clone(), t: 0, sp, ph: R(0, 6), rib: G.fx.ribbon([3, 1.1, .4], .2, .3), tgt: null, m: (() => { const o = G.models.dart(); o.scale.setScalar(1.5); G.scene.add(o); return o; })() }); };
C.flare = P => { for (let i = 0; i < 9; i++) { const a = R(-1, 1); C.flares.push({ p: P.pos.clone(), v: P.vel.clone().multiplyScalar(.5).add(t1.set(Math.cos(P.yaw) * a * 45, R(4, 26), -Math.sin(P.yaw) * a * 45)), t: R(2, 3.2) }); } for (const m of C.missiles) if (Math.random() < .85) m.tgt = G.pick(C.flares); G.audio.play('flare', { gain: .8 }); };
function missiles(dt) {
  const P = G.player; let near = 1e9;
  for (let i = C.missiles.length - 1; i >= 0; i--) {
    const m = C.missiles[i]; m.t += dt; if (m.tgt && m.tgt.t <= 0) m.tgt = null; const goal = m.tgt ? m.tgt.p : P.pos, to = t1.copy(goal).sub(m.p), D = to.length(); to.divideScalar(D); { const k = G.clamp((D - 40) / 220, 0, 1); to.x += Math.cos(m.ph) * .22 * k; to.z += Math.sin(m.ph) * .22 * k; to.y += .26 * k; to.normalize(); } if (!m.lit && m.t > .3) { m.lit = 1; G.fx.flash(m.p, 2.6, [6, 3, 1.2], .1); G.fx.gas('burst', { x: m.p.x, y: m.p.y, z: m.p.z, s: 2.8, life: 1, ease: 2, hot: 1, c: [.30, .29, .29], a: .6, grow: .4 }); }
    if (m.t > .3) { const c = m.v.length(); m.v.divideScalar(c).lerp(to, 1 - Math.exp(-1.9 * dt)).normalize().multiplyScalar(G.damp(c, m.sp, 2, dt)); }
    m.p.addScaledVector(m.v, dt); m.m.position.copy(m.p); m.m.lookAt(t2.copy(m.p).sub(m.v)); m.m.rotateZ(m.ph); if (m.lit) { G.fx.feed(m.rib, m.p); G.fx.motor(m, m.p, m.v, dt, [5, 1.7, .6]); }
    if (!m.tgt) near = Math.min(near, D); let kill = m.t > 8; if (D < 7) { kill = true; if (!m.tgt) G.strike?.say('blast', { p: m.p.clone(), r: 4.2 }), P.hurt(17, m.v.clone().normalize(), 'missile'); }
    const b = W().at(m.p.x, m.p.z); if ((b && m.p.y < b.top) || m.p.y < W().ground(m.p.x, m.p.z)) { kill = true; if (b) W().damageBuilding(b, 130); G.scar.near(m.p, 6); }
    for (const s of G.shots) if (s.own && s.p.distanceToSquared(m.p) < 60 && (!s.pd || Math.random() < .14)) { kill = true; s.life = 0; }
    if (kill) { G.fx.boom(m.p, .7); G.audio.play('boom', { pos: m.p, gain: .7, rate: 1.3 }); G.fx.drop(m.rib); G.scene.remove(m.m); C.missiles.splice(i, 1); }
  }
  C.nearest = near;
  for (let i = C.flares.length - 1; i >= 0; i--) { const f = C.flares[i]; f.t -= dt; f.v.multiplyScalar(Math.exp(-1.4 * dt)); f.v.y -= 9 * dt; f.p.addScaledVector(f.v, dt); G.fx.fire.add({ x: f.p.x, y: f.p.y, z: f.p.z, vx: R(-2, 2), vy: 0, vz: R(-2, 2), life: .22, s0: 1.8, s1: .4, a: .8, c: [4, 2.4, 1.3] }); if (f.t <= 0) C.flares.splice(i, 1); }
}

/* ---------- raiders ---------- */
const KIND = {
  wisp: { name: '드론', hp: 45, r: 3.2, sp: 58, acc: 46, near: 70, far: 170, turn: 4, tw: 2.6, score: 100 },
  mang: { name: '검투기', hp: 600, r: 6, sp: 42, acc: 24, near: 95, far: 230, turn: 1.7, tw: .95, score: 500 },
  jang: { name: '지휘기', hp: 2900, r: 11, sp: 26, acc: 14, near: 150, far: 280, turn: 1.3, tw: .55, score: 5000 }
};
const FEET = 8;
class Enemy {
  constructor(kind, p) {
    Object.assign(this, { kind, k: KIND[kind], name: KIND[kind].name, pos: p.clone(), vel: V(), alive: true, t: R(0, 9), goal: p.clone(), goalT: 0, fireT: R(1.5, 3.4), yaw: 0, pitch: 0, stag: 0, mel: -1, mode: 'hop', hopT: 0, side: 1, phase: 0, recoil: 0, push: V(), aimB: V(), spring: 0, sv: 0, lost: false, thr: 0 });
    this.max = this.hp = this.k.hp * G.diff.hp * (C.tough || 1); this.radius = this.k.r; this.m = G.models[kind](); this.root = this.m.root; this.root.position.copy(p); G.scene.add(this.root);
    this.ribs = kind === 'jang' ? [] : this.m.flames.slice(0, 2).map(() => G.fx.ribbon(kind === 'wisp' ? [1.5, .4, .25] : [1.8, .5, .12], .5, .5));
    if (this.m.plates) for (const q of this.m.plates) { q.visible = true; q.userData.hp = 260 * G.diff.hp; }
  }
  mid() { const v = this.pos.clone(); if (this.kind === 'mang') v.y += 4.2; if (this.kind === 'jang') v.y += 5; return v; }
  hits() {
    if (this.kind === 'wisp') return [{ c: this.pos, r: 3.4 }];
    if (this.kind === 'mang') return [{ c: this.mid(), r: 5.8 }, { c: this.pos.clone().add(t2.set(0, -3.2, 0)), r: 4.8, leg: true }];
    const l = [{ c: this.mid(), r: 7.5 }, { c: this.pos.clone().add(t2.set(0, 14, 0)), r: 4.5, head: true }, { c: this.pos.clone().add(t2.set(0, -7, 0)), r: 6 }];
    for (const q of this.m.plates) if (q.visible) l.push({ c: q.getWorldPosition(V()), r: 5.4, plate: q }); return l;
  }
  hurt(d, at, h, dart) {
    if (!this.alive) return; if (!C.ally) { G.stats.hits++; G.hud.hit(this.hp <= d); } this.jolt(d, at);
    if (h && h.plate) { const u = h.plate.userData; u.hp -= d; G.audio.play('clang', { pos: at, gain: .9 }); if (u.hp <= 0) { h.plate.visible = false; G.fx.boom(at, 1.4); G.audio.play('boom', { pos: at }); this.stag = 1; this.warn = 0; const n = this.m.plates.filter(p => p.visible).length; G.hud.alert(n ? `붉은 포드 파괴. ${n}개 남음` : '포드 전부 파괴. 장갑 약화'); d = this.max * .06; } else d *= .35; }
    else if (this.kind === 'jang' && this.m.plates.some(p => p.visible)) d *= .72;
    if (this.kind === 'jang' && (this.beamT > 0 || (h && h.head))) d *= 1.6; this.hp -= d; this.stag = Math.min(1, this.stag + d / 160); this.sv -= d * .02; if (d > 60 && this.kind === 'mang') { this.mel = -1; this.goalT = Math.min(this.goalT, .25); }
    if (this.kind === 'mang' && !this.lost && this.hp < this.max * .5 && this.hp > 0) { this.lost = true; G.fx.boom(this.mid(), .5); G.audio.play('crash', { pos: this.pos, gain: .8 }); { const g = this.m.p.uarmL.visible && G.wounds.sever(this.m, 'armL', !G.player.cutting); if (g) G.fx.shed(g, this.vel); for (const n of ['uarmL', 'farmL', 'handL']) this.m.p[n].visible = false; } this.m.p.blade.visible = false; }
    if (this.hp <= 0 && this.kind === 'jang' && !this.rage) { this.rage = this.m.rage = true; this.hp = this.max * .3; this.warn = this.beamT = 0; this.fireT = 2.4; this.stag = 1; G.fx.boom(this.mid(), 2); G.audio.play('bigboom', { pos: this.pos }); W().u.uFlash.value = .4; G.hud.alert('케르고그모스 재기동. 출력 급상승'); return; }
    if (this.hp <= 0) this.die();
  }
  // every hit moves it: thrown back along the shot, twisted round the point that was struck
  jolt(d, at) {
    const P = G.player, k = Math.min(1, d / 90) * (this.kind === 'jang' ? .12 : 1), n = t3.copy(this.pos).sub(at && !C.ally ? P.pos : at || P.pos).normalize(); this.vel.addScaledVector(n, 17 * k); this.kx = (this.kx || 0); this.kz = (this.kz || 0);
    const c = Math.cos(this.yaw), s = Math.sin(this.yaw), ox = at ? at.x - this.pos.x : 0, oz = at ? at.z - this.pos.z : 0, side = G.clamp((ox * c - oz * s) / 4, -1, 1), hi = at ? G.clamp((at.y - this.pos.y) / 5, -1, 1) : .5; this.kvx = (this.kvx || 0) + (hi * .7 + .5) * 5.2 * k; this.kvz = (this.kvz || 0) - side * 4.5 * k; this.recoil = Math.min(this.recoil + k, 1.6);
    if (d > 30 && at) { G.fx.sparks(at, 8 + 14 * k | 0, [5, 2.4, .7], 26 + 30 * k); G.fx.flash(at, 5 + 7 * k, [5, 3.4, 1.8], .09); if (k > .5) { G.fx.light(at, 0xffa050, 1500 * k, 9); G.audio.play('clang', { pos: at, gain: .75, rate: R(.7, .9) }); for (let i = 0; i < 3; i++) G.fx.dust(at.x, at.y, at.z, 4, [.09, .08, .075]); } }
  }
  // a machine does not vanish: it goes limp, burns from inside for a moment, then goes up
  die() {
    if (this.kind !== 'mang' || this.end) return this.burst0(); this.end = true; this.alive = false; this.hp = 0; G.stats.kills++; G.stats.score += this.k.score; G.gear?.kill(this); G.stats.last = this.name; if (C.duel === this) C.duel = null; G.fx.boom(this.mid(), .5); G.audio.play('crash', { pos: this.pos, gain: 1 }); if (!C.ally && !(G.hitstop > .05)) G.hitstop = .05; { const q = { e: this, t: 0, n: 0, T: R(.55, .85) }; C.dying.push(q); if (!G.orbit.on) G.weight.die(this, q); }
  }
  limp(q, dt) {
    { const r = G.weight.limp(this, q, dt); if (r !== null) return r; if (q.T > 2) q.T = q.t + .6; }
    q.t += dt; this.t += dt; this.vel.y -= (G.orbit.on ? 0 : 22) * dt; this.vel.multiplyScalar(Math.exp(-.7 * dt)); this.pos.addScaledVector(this.vel, dt); this.root.position.copy(this.pos); this.root.rotation.x += (.5 + (this.kvx || 0) * .12) * dt; this.root.rotation.z += (this.side * .7) * dt; this.m.pose(this.t, dt, { air: true, stride: 0, thrust: Math.random() < .3 ? .7 : 0, push: t2.set(Math.sin(this.t * 13) * .6, .5, .8), vel: t3.set(0, -.6, .5).clone(), aim: V(.3, -.8, -.5).normalize(), recoil: 0, melee: -1, lower: 1 }); this.m.p.blade.visible = false; this.root.updateMatrixWorld();
    if (q.t > q.n * .16 + .05) { q.n++; const p = this.pos.clone().add(t1.set(R(-3, 3), R(-5, 6), R(-3, 3))); G.fx.boom(p, R(.22, .5)); G.fx.sparks(p, 14, [2.2, 3, 5], 34); G.audio.play('hit', { pos: p, gain: .9, rate: R(.6, .9) }); }
    if (q.t > q.T) { this.burst0(true); const D = this.pos.distanceTo(G.player.pos); if (D < 260) G.player.kick(.55 * (1 - D / 260)); return true; }
  }
  burst0(late) {
    this.alive = false; const big = this.kind === 'jang', mg = this.kind === 'mang'; G.fx.boom(this.mid(), big ? 2.6 : mg ? 1.7 : .7); G.audio.play(big ? 'bigboom' : 'boom', { pos: this.pos, gain: mg ? 1.3 : 1, rate: mg ? .9 : 1.25 });
    if (this.m.p) { const p = this.m.p; for (const n in p) if (p[n].visible && n !== 'blade') { p[n].traverse(o => { if (o.geometry === undefined && o !== p[n] && this.m.flames.includes(o)) o.visible = false; }); G.fx.shed(p[n], this.vel); } }
    if (big) for (let i = 0; i < 9; i++) setTimeout(() => { const p = this.pos.clone().add(t1.set(R(-9, 9), R(-14, 18), R(-9, 9))); G.fx.boom(p, R(.8, 1.7)); G.audio.play('boom', { pos: p }); }, i * 170);
    this.ribs.forEach(G.fx.drop); if (!late) { G.stats.kills++; G.stats.score += this.k.score; G.gear?.kill(this); G.stats.last = this.name; } G.scene.remove(this.root); if (C.duel === this) C.duel = null; const b = W().at(this.pos.x, this.pos.z, 4); if (b && mg) W().damageBuilding(b, 200);
  }
  // a raider fights from footholds: rooftops and crossings
  perch() {
    const P = G.player, k = this.k, c = []; if (G.sim) { this.b = null; this.mode = 'hop'; this.hopT = 0; const high = G.orbit.on || P.pos.y - W().floor(P.pos.x, P.pos.z, 1e5) > 110; let best = null, bs = -9; const a0 = Math.atan2(this.pos.z - P.pos.z, this.pos.x - P.pos.x); /* round you, a step at a time: it does not cross the whole field to stand somewhere else */ for (let i = 0; i < 7; i++) { const a = a0 + R(-.95, .95) * (this.hopN ? 1 : .4), r = R(k.near, k.far), x = P.pos.x + Math.cos(a) * r, z = P.pos.z + Math.sin(a) * r, y = W().floor(x, z, P.pos.y + 60) + FEET, s = Math.random() + (y > W().ground(x, z) + FEET + 4 ? .8 : 0) + (this.swp > 0 && !W().los(t3.set(x, y, z), P.pos) ? 1.6 : 0) - Math.hypot(x - this.pos.x, z - this.pos.z) / 110; /* an empty gun is changed behind something */ if (s > bs) { bs = s; best = [x, y, z]; } } this.air = high; this.goal.set(best[0], high ? P.pos.y + R(-40, 50) : best[1], best[2]); return; } if (Math.random() < .68) { const i0 = Math.round(P.pos.x / 88), j0 = Math.round(P.pos.z / 88); for (let i = i0 - 3; i <= i0 + 3; i++) for (let j = j0 - 3; j <= j0 + 3; j++) for (const b of W().blocks.get(i * 100 + j) || []) { if (!b.alive || b.crown || (b.rock ? G.op !== 'shelf' || b.top > P.pos.y + 85 || b.top > 110 : b.crate || !b.play || b.top > P.pos.y + 45 || b.top > 85) || Math.min(b.w, b.d) < 13) continue; const D = Math.hypot(b.x - P.pos.x, b.z - P.pos.z); if (D > k.near && D < k.far && !G.enemies.some(e => e !== this && e.b === b)) c.push(b); } }
    if (c.length) { this.b = G.pick(c); this.goal.set(this.b.x + R(-.2, .2) * this.b.w, this.b.top + FEET, this.b.z + R(-.2, .2) * this.b.d); }
    else { this.b = null; const a = R(0, 6.28), r = R(k.near, k.far); let x = P.pos.x + Math.cos(a) * r, z = P.pos.z + Math.sin(a) * r; x = (Math.floor(x / 88) + .5) * 88; z = Math.min((Math.floor(z / 88) + .5) * 88, 440); this.goal.set(x, W().ground(x, z) + FEET, z); }
    this.goal.x = G.clamp(this.goal.x, G.op === 'shelf' ? -840 : -W().bx + 40, W().bx - 40); this.goal.z = G.clamp(this.goal.z, W().z0 + 40, W().z1 - 60); this.mode = 'hop'; this.hopT = 0;
  }
  steer(goal, sp, acc, dt) { const d = t2.copy(goal).sub(this.pos), l = d.length(); d.multiplyScalar(sp * Math.min(1, l / Math.max(22, sp * sp / acc * .6)) / (l || 1) * (1 - this.stag * .6)); const q = G.mass.go(this, d.x, d.y, d.z, acc, dt, this.kind === 'wisp' ? 8 : 4.5); this.push.lerp(t3.copy(q).multiplyScalar(1 / acc), 1 - Math.exp(-5 * dt)); return l; }
  update(dt) {
    const P = G.player, k = this.k, D = P.pos.distanceTo(this.pos), kind = this.kind; this.t += dt; this.stag = Math.max(0, this.stag - dt * 1.3); this.goalT -= dt; this.recoil = G.damp(this.recoil, 0, 9, dt); this.sv += (-this.spring * 95 - this.sv * 10) * dt; this.spring = G.clamp(this.spring + this.sv * dt, -1.8, .6); let air = true, stride = 0;
    if (kind === 'mang') {
      const old = this.pos.clone(), fl = W().floor(this.pos.x, this.pos.z, this.pos.y - FEET);
      if (this.mode === 'stand') {
        air = false; const to = t1.copy(P.pos).sub(this.pos).setY(0).normalize(), sd = this.side, ws = this.b ? 0 : this.off?.leg ? 6 : this.shy ? 8 : 13; this.vel.x = G.damp(this.vel.x, (to.x * .4 - to.z * sd) * ws, 3, dt); this.vel.z = G.damp(this.vel.z, (to.z * .4 + to.x * sd) * ws, 3, dt); this.vel.y = 0; stride = this.tread(fl, dt);
        if (this.pos.y - FEET > fl + 3) { this.perch(); this.goalT = 5; } else this.pos.y = G.damp(this.pos.y, fl + FEET, 14, dt); this.thr = G.damp(this.thr, this.skate ? .7 : 0, 6, dt);
        if (this.goalT < 0) { let stay = false; if (!G.brawl.close(this, D)) { /* as often as not it stays on its feet and only changes its walk */ if (this.brawl && !this.dry && D > k.near * .7 && D < k.far * 1.15 && !(this.swp > 0) && Math.random() < .55) { this.goalT = R(3, 5.5); if (Math.random() < .5) this.side *= -1; stay = true; } else { this.perch(); this.goalT = 6; } } if (!stay) { this.sv -= 2.5; this.brn = null; G.mass.burn(this, t2.set(0, 17, 0), .32); for (let i = 0; i < 6; i++) G.fx.dust(this.pos.x, fl + 1, this.pos.z, 5); G.audio.play('dash', { pos: this.pos, gain: .8, rate: .85 }); } }
      } else if (this.mode === 'duel') {
        G.brawl.fence(this, dt, D); if (this.foot) { air = false; stride = this.tread(fl, dt); }
      } else {
        this.hopT += dt; if (G.sim && this.air && (this.hopT > 5 || this.hopT > 2 && this.goal.distanceTo(this.pos) < 30)) { if (G.brawl.close(this, D)) return; this.perch(); } const h = Math.hypot(this.goal.x - this.pos.x, this.goal.z - this.pos.z), n = t3.copy(this.pos).addScaledVector(this.vel, .5), b = W().at(n.x, n.z, 8), g = t1.copy(this.goal); if (h < 30) g.y -= 16; /* lets itself down */ if (h > 16) g.y = Math.max(g.y + 9, b && b !== this.b ? b.top + 18 : 0, W().ground(this.pos.x, this.pos.z) + 20); this.steer(g.clone(), k.sp, k.acc, dt); this.thr = G.damp(this.thr, h > 16 ? .9 : .4, 5, dt);
        if (this.pos.y - FEET <= fl + .3 && this.vel.y <= 1 && !this.brn && (h < 34 || this.hopT > 4.5)) { const v = -this.vel.y; this.pos.y = fl + FEET; this.mode = 'stand'; this.side = Math.random() < .5 ? 1 : -1; this.goalT = R(3.5, 7); this.hopN = (this.hopN || 0) + 1; this.sv -= 2 + v * .1; this.vel.multiplyScalar(.2); G.audio.play('land', { pos: this.pos, gain: 1 }); for (let i = 0; i < 12; i++) { const a = i / 12 * 6.28; G.fx.ring(this.pos.x + Math.cos(a) * 3, fl + 1, this.pos.z + Math.sin(a) * 3, Math.cos(a) * 14, Math.sin(a) * 14, fl <= 0); } if (fl <= 0) W().crushCar(this.pos.x, this.pos.z, 5); } else if (this.hopT > 9) { this.perch(); }
      }
      this.pos.addScaledVector(this.vel, dt); W().collide(this.pos, this.vel, 4.6, FEET, dt); const f2 = W().floor(this.pos.x, this.pos.z, this.pos.y - FEET); if (this.pos.y - FEET < f2) { this.pos.y = f2 + FEET; if (this.vel.y < 0) this.vel.y = 0; }
    } else {
      const boss = kind === 'jang'; if (this.goalT < 0) { this.goalT = boss ? R(4, 7) : R(1.3, 3); const a = R(0, 6.28), r = R(k.near, k.far); this.goal.copy(P.pos).add(t2.set(-Math.sin(a) * r, R(8, 55), -Math.cos(a) * r)); }
      if (!G.sim) { this.goal.x = G.clamp(this.goal.x, -W().bx, W().bx); this.goal.z = G.clamp(this.goal.z, W().z0, W().z1 - 100); } const gy = W().floor(this.pos.x, this.pos.z, 999) + (boss ? 34 : 16); if (this.goal.y < gy) this.goal.y = gy; if (!G.sim && this.goal.y > 200) this.goal.y = 200; this.steer(this.goal, k.sp, k.acc, dt); const n = t3.copy(this.pos).addScaledVector(this.vel, .55), b = W().at(n.x, n.z, 9); if (b && n.y < b.top + 12) this.vel.y += 150 * dt; this.pos.addScaledVector(this.vel, dt); this.thr = .5;
      const b2 = W().at(this.pos.x, this.pos.z, 3), f = W().ground(this.pos.x, this.pos.z) + (boss ? 20 : 8); if (b2 && this.pos.y < b2.top + 4) { if (boss) W().damageBuilding(b2, 1200 * dt); this.pos.y += 50 * dt; } if (this.pos.y < f) { this.pos.y = f; this.vel.y = Math.abs(this.vel.y) * .4; }
    }
    if (!isFinite(this.pos.x + this.pos.y + this.pos.z)) { this.pos.copy(P.pos).add(t2.set(120, 60, 0)); this.vel.set(0, 0, 0); this.perch(); }
    const to = t1.copy(P.pos).sub(this.pos); G.mass.turn(this, G.yawTo(to.x, to.z), k.turn * 1.4, k.tw, dt); this.pitch = Math.atan2(to.y, Math.hypot(to.x, to.z));
    this.root.position.copy(this.pos); this.root.position.y += this.spring * .6;
    if (kind === 'wisp') { this.root.rotation.set(this.pitch, this.yaw, 0, 'YXZ'); this.m.pose(this.t, this.thr); }
    else { const c = Math.cos(this.yaw), s = Math.sin(this.yaw), L = v => t2.set(v.x * c - v.z * s, v.y, v.x * s + v.z * c); const ps = L(this.push).clone(), am = L(to).normalize().clone(); const bv = L(this.vel).multiplyScalar(1 / 90).clampLength(0, 1).clone(), h = Math.min(dt, .033); this.kvx = (this.kvx || 0) + (-(this.kx || 0) * 60 - (this.kvx || 0) * 6.5) * h; this.kx = G.clamp((this.kx || 0) + this.kvx * h, -.7, .7); this.kvz = (this.kvz || 0) + (-(this.kz || 0) * 60 - (this.kvz || 0) * 6.5) * h; this.kz = G.clamp((this.kz || 0) + this.kvz * h, -.6, .6); this.root.rotation.set((air ? ps.z * .3 + bv.z * .34 : 0) + this.kx, this.yaw, this.kz + (air ? -ps.x * .28 - bv.x * .3 + (this.stag > .5 ? Math.sin(this.t * 26) * .06 : 0) : 0), 'YXZ'); this.m.pose(this.t, dt, { big: true, air, phase: this.phase, stride, crouch: Math.max(0, -this.spring) * .9, thrust: this.thr, push: ps, vel: bv, aim: am, recoil: this.recoil, melee: this.lost ? -1 : this.mel, cutDir: this.dir, guard: this.gdk || 0, saber: kind === 'mang' ? this.sbr || 0 : undefined, lower: this.swp > 0 ? .5 : 0 }); if (this.lost) this.m.p.blade.visible = false; if (kind === 'mang') G.blade.trail(this.m, !this.lost && this.mel > .3 && this.mel < .62, dt, false); }
    this.root.updateMatrixWorld(); if (this.thr > .2) this.ribs.forEach((r, i) => G.fx.feed(r, this.m.flames[i].getWorldPosition(t2)));
    if (this.hp < this.max * .5 && Math.random() < dt * 9) { const q = this.mid(); G.fx.dust(q.x, q.y, q.z, 3, [.05, .045, .04]); if (Math.random() < .14) G.fx.sparks(q, 4, [5, 2.6, 1], 12); }
    if (P.alive && G.phase === 'fight' && this.mode !== 'duel') kind === 'jang' ? this.bossFire(dt, t1.copy(P.pos).sub(this.pos), D) : this.fire(dt, D);
  }
  /* feet on the ground: steps that carry the weight, or sliding on the jets when it goes faster than it can walk */
  tread(fl, dt) { let stride = 0; { const q = Math.hypot(this.vel.x, this.vel.z); stride = q > 15 ? 0 : q / 12; if (q > 15 && Math.random() < dt * 30) G.fx.dust(this.pos.x, fl + .6, this.pos.z, 3); this.skate = q > 15; } const o = this.phase; this.phase += G.models.gait(Math.hypot(this.vel.x, this.vel.z), 0, this.m) * dt; if (Math.floor(o / Math.PI) !== Math.floor(this.phase / Math.PI) && stride > .2) { this.sv -= 1; G.audio.play('step', { pos: this.pos, gain: .8, rate: .85 }); fl > 0 ? G.fx.dust(this.pos.x, fl + .5, this.pos.z, 3) : G.fx.spray(this.pos.x, 1.8, this.pos.z, 5); } return stride; }
  muz() { return this.m.muzzle ? this.m.muzzle.getWorldPosition(V()) : this.pos.clone().addScaledVector(G.fwd(this.yaw, this.pitch), 3); }
  shoot(sp, err, dmg, w) { const p = this.muz(), P = G.player, d = P.pos.distanceTo(p), w8 = G.wing && G.wing.mark(this), dir = (w8 ? w8.pos.clone().addScaledVector(w8.vel, d / sp) : P.pos.clone().addScaledVector(P.vel, d / sp * R(.82, 1.06))).add(new T.Vector3(R(-1, 1), R(-1, 1), R(-1, 1)).multiplyScalar(d * err)).add(w8 ? t2.set(0, 0, 0) : t2.set(0, R(-2, 6), 0)).sub(p).normalize(); C.bolt({ p, v: dir.multiplyScalar(sp), dmg: dmg * G.diff.dmg, w, len: 20, c: this.kind === 'wisp' ? [4, .55, .5] : [4, 1.1, .3], mk: this.kind === 'wisp' ? 'melt' : 'ap', life: 2.6 }); this.recoil = 1; G.fx.flash(p, 2.4, [5, 1.8, .5], .07, this.vel); G.fx.muzzle(p, dir.clone().normalize(), 'shot', w > .5 ? 1.2 : .7, this.vel); G.audio.play('raiderShot', { pos: this.pos, gain: .8, rate: R(.9, 1.1) }); }
  fire(dt, D) {
    const w = this.kind === 'wisp'; this.fireT -= dt; if (this.burst > 0) { this.threat = 3; if ((this.bT -= dt) < 0) { this.burst--; this.bT = w ? .16 : .3; this.shoot(w ? 380 : 560, G.diff.err, w ? 3 : 8, w ? .24 : .5); } return; }
    if (this.nx === undefined) this.nx = !w && Math.random() < .3 ? 'msl' : 'gun'; const see = D < 520 && (this.fireT > 1.3 || (this.look = (this.look || 0) - dt) > 0 ? this.seen : (this.look = .2, this.seen = W().los(this.muz(), G.player.pos))); this.threat = !see ? 1 : this.fireT < (this.nx === 'msl' ? 1.1 : .5) ? 3 : this.fireT < 1.3 ? 2 : 1;
    if (this.fireT < .5 && !this.tell && this.fireT > 0) { this.tell = true; G.fx.flash(this.muz(), 2.6, [5, 1.7, .4], .45, this.vel); }
    if (this.fireT < 0) { this.tell = false; this.fireT = R(1.5, 3.4) * G.diff.rate; if (D > 520 || !W().los(this.muz(), G.player.pos)) return; const nx = this.nx; this.nx = undefined; if (nx === 'msl') { for (let i = 0; i < 2; i++) C.missile(this.mid(), t2.set(R(-30, 30), R(30, 60), R(-30, 30)), 120); G.audio.play('missile', { pos: this.pos }); } else { this.burst = 3; this.bT = 0; } }
  }
  bossFire(dt, to, D) {
    this.threat = this.warn > 0 || this.beamT > 0 ? 3 : this.fireT < .8 ? 3 : 2;
    this.fireT -= dt; const mouth = this.m.mouth.getWorldPosition(V());
    if (this.warn > 0) { this.warn -= dt; this.bd.lerp(t2.copy(G.player.pos).sub(mouth).normalize(), 1 - Math.exp(-3.2 * dt)).normalize(); const e = W().ray(mouth, this.bd, 1200, 6); G.fx.beam(0, mouth, t2.copy(mouth).addScaledVector(this.bd, e ? e.t : 1200), .25, [3, .3, .1], .25 + .25 * Math.sin(this.t * 40)); if (Math.random() < dt * 30) G.fx.flash(mouth, R(3, 8) * (2 - this.warn), [4, 1, .25], .12); if (this.warn <= 0) { this.beamT = 1.9; G.audio.play('bossBeam', { pos: this.pos, gain: 1.6 }); W().u.uFlash.value = .2; } return; }
    if (this.beamT > 0) {
      this.beamT -= dt; this.bd.lerp(t2.copy(G.player.pos).sub(mouth).normalize(), 1 - Math.exp(-.75 * dt)).normalize(); const e = W().ray(mouth, this.bd, 1300, 5), L = e ? e.t : 1300, end = mouth.clone().addScaledVector(this.bd, L);
      G.fx.beam(0, mouth, end, 2.4 + Math.random() * .6, [5, 1.2, .3]); if (e) { if (Math.random() < dt * 70) G.fx.sparks(end, 5, [7, 2.4, .7], 60); if (Math.random() < dt * 40) G.fx.dust(end.x, end.y, end.z, 14); if (Math.random() < .2) G.fx.light(end, 0xff5a20, 3500, 7); if (e.b) { W().damageBuilding(e.b, 1500 * dt); if (Math.random() < dt * 9) G.scar(e, end, 5); } }
      if (segSphere(mouth, this.bd, L, G.player.pos, 7) >= 0) G.player.hurt(44 * dt * G.diff.dmg, this.bd.clone(), 'stream'); return;
    }
    if (this.fireT < 0) {
      const r = Math.random(), rage = this.rage || this.hp < this.max * .5; this.fireT = R(1.4, 2.6) * G.diff.rate * (rage ? .65 : 1);
      if (r < .34) { this.warn = 1.7; this.bd = t2.copy(to).normalize().clone(); G.audio.play('charge', { pos: this.pos, gain: 1.4 }); G.hud.alert('주포 조준 감지. 옆으로 급가속'); }
      else if (r < .66) { for (let i = 0; i < (rage ? 9 : 6); i++) C.missile(mouth, t2.set(R(-70, 70), R(20, 90), R(-70, 70)), 165); G.audio.play('missile', { pos: this.pos, gain: 1.2 }); }
      else for (let i = 0; i < 12; i++) setTimeout(() => this.alive && G.state === 'play' && this.shoot(520, .035, 6, .6), i * 75);
    }
  }
}
C.clash = (e, at) => { const P = G.player, d = P.pos.clone().sub(e.pos).normalize(); P.vel.addScaledVector(d, 26); e.vel.addScaledVector(d, -32); P.melHit = true; e.cut = true; e.mel = .7; if (window.BLADES) { /* both blades are thrown back */ if (P.mel >= 0) { P.cutDir = 'c'; P.mel = .01; P.melQ = 0; } if (e.kind === 'ace') { e.dir = 'c'; e.mel = .05; } } e.stag = 1; P.kick(.95); P.sv -= 2; G.hitstop = .2; G.fx.sparks(at, 70, [4, 2.4, 1], 60); G.fx.flash(at, 1.6, [1.8, 1.3, .8], .09); G.fx.light(at, 0xffb878, 120, 9); G.audio.play('clash', { gain: 1.3 }); G.hud.alert('블레이드 충돌'); };
C.spawn = (kind, p) => { const e = new Enemy(kind, p); G.enemies.push(e); return e; };
C.update = dt => { for (const e of G.enemies) if (e.alive) e.update(dt); G.enemies = G.enemies.filter(e => e.alive); C.dying = C.dying.filter(q => !q.e.limp(q, dt)); G.wing?.update(dt); bolts(dt); darts(dt); missiles(dt); G.undertow.update(dt); G.arms.update(dt); };
C.dying = []; C.clear = () => { C.dying.forEach(q => { G.scene.remove(q.e.root); q.e.ribs.forEach(G.fx.drop); }); C.dying.length = 0; G.wing?.clear(); G.undertow.clear(); G.arms.clear(); G.enemies.forEach(e => G.scene.remove(e.root)); G.enemies.length = 0; G.shots.length = 0; C.darts.forEach(d => G.scene.remove(d.m)); C.missiles.forEach(d => G.scene.remove(d.m)); C.duel = null; C.darts.length = C.missiles.length = C.flares.length = 0; };
})();
