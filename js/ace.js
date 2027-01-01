// ace.js : the rival in an all-weapons duel. It flies the same frames with the same class of guns, charge shot, missiles and blade
(() => {
const T = window.THREE, G = window.G, P = G.player, C = G.combat, D = G.duel, V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), R = (a, b) => a + Math.random() * (b - a), FEET = 8, BLUE = [2.2, 1.3, 4.6];
const SKILL = { easy: { err: .05, rate: 1.7, dmg: .5, ev: .25, sp: .82, heat: 1.7 }, normal: { err: .034, rate: 1.15, dmg: .66, ev: .5, sp: 1, heat: 1 }, hard: { err: .02, rate: .85, dmg: .9, ev: .75, sp: 1.12, heat: .8 } };
const RANGE = { breakwater: [30, 75], longshore: [170, 270] };
D.Ace = class {
  constructor(id, p, lv) {
    const F = G.FRAMES[id], K = SKILL[lv] || SKILL.normal; Object.assign(this, { kind: 'ace', id, F, K, name: F.name, k: { r: 6 }, pos: p.clone(), vel: V(), alive: true, radius: 6, yaw: 0, side: 1, lift: 0, moveT: 0, en: 100, rest: false, dashT: 0, hid: 0, gunT: R(1, 1.8), burst: 0, bT: 0, hvT: R(4, 7), warn: 0, bd: V(0, 0, -1), beam: 0, msT: R(3, 6), melT: R(5, 9), mel: -1, cut: false, lunge: 0, dir: 'h', flares: 3, stag: 0, spring: 0, sv: 0, walk: 0, thr: 0, threat: 1, recoil: 0, push: V(), stun: 0, over: false, guard: 0, st: '', land: true });
    this.hp = this.max = Math.round(2000 * (.5 + F.arm * .5)); G.mass.load(this, 5, 3, 2); this.sb = 0; const r = RANGE[id] || [85, 185]; this.near = r[0]; this.far = r[1]; this.m = D.rigFor(id); G.wreck.foeReset(this); this.root = this.m.root; this.root.traverse(o => { if (o.isGroup) o.visible = true; }); G.scene.add(this.root); this.ribs = this.m.flames.slice(0, 2).map(() => G.fx.ribbon([.7, .45, 1.8], .5, .5)).filter(Boolean); this.update(0);
  }
  mid() { return V(this.pos.x, this.pos.y + 3.4, this.pos.z); }
  hits() { return [{ c: this.mid(), r: 6.8 }]; }
  muz() { return this.m.muzzle.getWorldPosition(V()); }
  hurt(d, at, h, dart) {
    if (this.over || !D.live) return; if (at) { const k = Math.min(1, d / 160); this.vel.addScaledVector(this.pos.clone().sub(P.pos).normalize(), 12 * k); this.kvx = (this.kvx || 0) + 4 * k; if (d > 30) { G.fx.sparks(at, 8 + 14 * k | 0, [3, 2.6, 5], 26 + 30 * k); G.fx.flash(at, 5 + 6 * k, [4, 3.2, 4], .09); } } if (!C.ally) G.stats.hits++; const front = P.pos.clone().sub(this.pos).setY(0).normalize().dot(G.fwd(this.yaw, 0)) > .5; if (this.m.shield && front && d < 200 && this.mel < 0) d *= this.cov > .5 ? .34 : .74; if (P.cutting && this.gdT > 0 && front) { d *= .16; D.block(at || this.mid(), .8); this.vel.addScaledVector(this.pos.clone().sub(P.pos).setY(0).normalize(), 24); this.melT = Math.min(this.melT, .25); }
    this.hp -= d; G.stats.score += d; if (!C.ally) G.hud.hit(this.hp <= 0); this.stag = Math.min(1, this.stag + d / 260); this.sv -= d * .012; if (d > 180 && G.time > (this.stOK || 0)) { this.stOK = G.time + 2.4; this.mel = -1; this.lunge = 0; this.warn = 0; this.stun = Math.max(this.stun, .45); this.gunT = Math.max(this.gunT, .7); G.audio.play('crash', { pos: this.pos, gain: .7 }); } if (this.hp <= 0) this.die(); else G.wreck.foe(this);
  }
  die() { this.hp = 0; this.over = true; this.mel = -1; this.warn = 0; this.burst = 0; this.threat = 0; G.fx.boom(this.mid(), 1.8); G.audio.play('bigboom', { pos: this.pos, gain: 1.2 }); D.finish(0); }
  dash(sd, back = 0) { if (this.dashT > 0 || this.stun > 0 || this.brn) return; this.dashT = R(1.8, 2.8); this.side = Math.random() < .5 ? 1 : -1; const q = sd.clone().multiplyScalar(38 * this.side); if (back) q.add(V(sd.z, 0, -sd.x).multiplyScalar(-back)); q.y = R(0, 9); G.mass.burn(this, q, .7); this.sv -= 1; G.audio.play('dash', { pos: this.pos, gain: .9, rate: .9 }); }
  shoot(err, d) {
    const F = this.F, p = this.muz(), l = P.pos.clone().addScaledVector(P.vel, d / F.bv * R(.6, 1.05)); l.y += 1.5; const a = l.sub(p).normalize(); this.recoil = F.rec;
    for (let i = 0; i < F.n; i++) { const v = a.clone().add(V(R(-1, 1), R(-1, 1), R(-1, 1)).multiplyScalar(err + F.sp)).normalize(); C.bolt({ p: p.clone(), v: v.multiplyScalar(Math.min(F.bv, 900) * .85), dmg: F.bd * .27 * this.K.dmg, w: F.bw, len: F.blen, c: BLUE, life: F.blife * 1.3 }); }
    G.fx.flash(p, 1.8 + F.rec, BLUE, .07, this.vel); G.audio.play('raiderShot', { pos: this.pos, gain: .85, rate: 1.1 * F.rate });
  }
  weapons(dt, d, to, see) {
    const F = this.F, K = this.K, cd = dt / K.rate; this.gunT -= cd; this.hvT -= cd; this.msT -= cd; this.melT -= cd; this.threat = see ? 2 : 1;
    if (this.beam > 0) { this.beam -= dt; const p = this.muz(); G.fx.beam(0, p, p.clone().addScaledVector(this.bd, this.bl), 1 * Math.max(.1, this.beam / .4), BLUE, Math.max(.1, this.beam / .4)); }
    if (this.warn > 0) { // charge shot: it tracks you until the last quarter second, then the line is set
      this.threat = 3; const p = this.muz(); this.warn -= dt; if (this.warn > .24) this.bd.lerp(P.pos.clone().setY(P.pos.y + 1.5).sub(p).normalize(), 1 - Math.exp(-9 * dt)).normalize(); if (Math.random() < dt * 40) G.fx.flash(p, R(1.5, 4), BLUE, .08, this.vel);
      if (this.warn <= 0) { const w = G.world.ray(p, this.bd, 700, 3), L = this.bl = w ? w.t : 700, q = P.pos.clone().sub(p), s = G.clamp(q.dot(this.bd), 0, L), miss = q.addScaledVector(this.bd, -s).length(); this.beam = .4; this.recoil = 3; this.sv -= 1.5; this.hvT = R(6, 10); G.audio.play('lance', { pos: this.pos, gain: 1.2 }); G.fx.light(p, 0x9a7cff, 900, 7); if (w && w.b) { G.world.damageBuilding(w.b, 400); G.scar(w, p.clone().addScaledVector(this.bd, L), 6); } if (miss < 6 && P.dashT <= .5) G.strike?.say('melt', { d: this.bd.clone(), p: p.clone() }), P.hurt(F.hv * .13 * K.dmg, this.bd.clone(), 'beam'); }
      return;
    }
    if (this.burst > 0) { this.threat = 3; if ((this.bT -= dt) <= 0) { this.burst--; this.bT = Math.max(.13, F.dt * 1.25); this.shoot(K.err, d); } return; }
    const dry0 = this.dry; if (G.mass.pack(this, dt, 2.6) || this.dry) { if (!dry0 && this.dry) { G.hud.alert('적기 탄약 소진. 근접전에 대비'); this.near = 20; this.far = 44; } if (this.swp > 0) this.covT = .4; if (this.dry) this.melT = Math.min(this.melT, .7); }
    /* you are suddenly very near: the gun is down and the sword is out */
    const in_ = d < 52 && (d < 34 || P.saber || P.vel.clone().sub(this.vel).dot(to) < -d * 12); if (in_ && this.mel < 0 && this.lunge <= 0) { if (!this.inT) { this.inT = 1; this.melT = Math.min(this.melT, R(.15, .5) / (.5 + K.ev)); } } else if (!in_) this.inT = 0;
    if (this.mel >= 0 || this.lunge > 0 || !see) return;
    if (this.melT < 0 && d < F.lun * 1.1) { this.lunge = 3; this.burst = 0; this.melT = (this.dry ? .3 : in_ ? .6 : 1) * R(6, 11) * (this.id === 'breakwater' ? .55 : 1); this.dir = G.pick(G.sword.book(this.id)); G.audio.play('talon', { pos: this.pos, gain: 1.2, rate: .8 }); G.hud.alert(G.sword.warn()); return; }
    if (this.dry || this.swp > 0 || this.sb > .05) return; if (this.hvT < 0 && d < F.hr * .9 && d > 40 && this.rd > 1) { this.rd -= 2; this.warn = Math.max(.95, F.ht * .95); this.bd.copy(to).normalize(); G.audio.play('chargeUp', { pos: this.pos, gain: .9 }); G.hud.alert('차지샷 조준 감지. 회피'); return; }
    if (this.msT < 0 && d > 60 && this.ms > 0) { this.ms--; this.msT = R(8, 13); const n = Math.round(F.darts / 3); for (let i = 0; i < n; i++) C.missile(this.mid(), V(R(-50, 50), R(30, 70), R(-50, 50)), 135); G.audio.play('missile', { pos: this.pos, gain: 1.1 }); return; }
    if (this.gunT < 0 && d < F.bv * F.blife * .8 && G.mass.spend(this)) { this.burst = F.dt > .6 ? (F.n > 1 ? 2 : 1) : G.pick([3, 4, 5]); this.bT = .28; this.gunT = R(1.1, 2.2); G.fx.flash(this.muz(), 2, BLUE, .25, this.vel); }
  }
  update(dt) {
    const K = this.K, F = this.F, W = G.world, to3 = P.pos.clone().sub(this.pos), d3 = to3.length() || 1, to = to3.clone().setY(0), d = to.length() || 1; to.divideScalar(d); const sd = V(-to.z, 0, to.x), fl = Math.max(-7, W.floor(this.pos.x, this.pos.z, this.pos.y - FEET)), live = D.live && !this.over && P.alive, old = this.vel.clone();
    this.stag = Math.max(0, this.stag - dt * 1.5); this.stun = Math.max(0, this.stun - dt); this.gdT = Math.max(0, (this.gdT || 0) - dt); this.guard = G.damp(this.guard, this.gdT > 0 && this.stun <= 0 ? 1 : 0, 20, dt); this.dashT -= dt; this.recoil = G.damp(this.recoil, 0, 9, dt); this.sv += (-this.spring * 95 - this.sv * 10) * dt; this.spring = G.clamp(this.spring + this.sv * dt, -1.9, .6);
    const onG = this.pos.y - FEET <= fl + .6; this.en = G.clamp(this.en + (onG ? 34 : -11) * dt, 0, 100); if (this.en <= 0) this.rest = true; if (this.en > 75) this.rest = false;
    let wish = V(), sp = 0, h = fl + FEET, see = false;
    if (live && this.stun <= 0) {
      if ((this.seeT = (this.seeT || 0) - dt) < 0) { this.seeT = .2; this.sees = d3 < 620 && W.los(this.mid(), P.pos); } see = this.sees; this.hid = see ? 0 : this.hid + dt;
      if ((this.moveT -= dt) < 0) { this.moveT = R(.9, 2.2); if (Math.random() < .55) this.side *= -1; this.lift = Math.random() < .62 ? R(14, 48) : 0; }
      if (this.lunge > 0 || this.mel >= 0) this.fight(dt, d3, to3, wish);
      else { wish.copy(sd).multiplyScalar(this.side * .9).addScaledVector(to, d > this.far || this.hid > 1.2 ? 1 : d < this.near ? -.9 : 0); sp = (d > this.far + 60 ? 54 : 34) * (F.sl || 1) * K.sp * (this.warn > 0 ? .4 : 1); if (this.hid > 1.2) this.lift = Math.max(this.lift, 40); if (!this.rest && this.lift) h = Math.max(h, fl + FEET + this.lift, Math.min(P.pos.y, fl + 90) - 6); }
      if (this.lunge > 0 || this.mel >= 0) { sp = this.mel >= 0 ? (d3 > 14 && this.mel < .5 ? 42 : 0) : this.sb < .5 && d3 < 60 ? 20 : 60 * K.sp; h = Math.max(fl + FEET, P.pos.y); }
      // it reads what you are doing: a charge, a lock, a swing, incoming missiles
      const seen = P.target === this && (P.charge > .6 || P.beam) || P.locks.length > 2 ;
      // your sword: it meets the cut with its own, slips it, or is simply too late
      if (P.mel > .1 && P.mel < .36 && d3 < 60) { if (this.sawN !== P.melN) { this.sawN = P.melN; const r = Math.random(), k = K.ev; if (r < k * .55 && this.mel < 0 && this.lunge <= 0) this.gdT = .62; else if (r < k * .95) { this.dashT = Math.min(this.dashT, 0); this.brn = null; this.dash(sd, 26); } } }
      if (seen && this.dashT <= 0) { if (Math.random() < K.ev) this.dash(sd); else this.dashT = .8; }
      const inb = C.darts.filter(q => q.e === this && q.t > .42 && q.p.distanceTo(this.pos) < 60); if (inb.length && this.flares > 0 && (this.flT || 0) < G.time) { this.flT = G.time + 3.5; if (Math.random() < K.ev + .15) { this.flares--; for (const q of inb) if (Math.random() < .7) q.t = 99; for (let i = 0; i < 8; i++) C.flares.push({ p: this.pos.clone(), v: V(R(-45, 45), R(4, 30), R(-45, 45)), t: R(1.5, 2.6) }); G.audio.play('flare', { pos: this.pos, gain: .8 }); G.hud.alert('적기 교란탄 사용'); } }
      this.weapons(dt, d3, to3, see);
    } else if (this.beam > 0) this.beam -= dt;
    const c = D.centre, ox = this.pos.x - c.x, oz = this.pos.z - c.z, or = Math.hypot(ox, oz); if (or > D.size - 40) { wish.x -= ox / or * 1.6; wish.z -= oz / or * 1.6; }
    if (wish.lengthSq() > 1) wish.normalize(); const n = this.pos.clone().addScaledVector(this.vel, .5), b = W.at(n.x, n.z, 8); if (live && b && b.top > this.pos.y - FEET - 1 && b.top < fl + 100) h = Math.max(h, b.top + FEET + 5);
    G.mass.jets(this, dt); G.mass.go(this, wish.x * sp, 0, wish.z * sp, this.mel >= 0 ? 58 : this.lunge > 0 ? 50 : 34 * (F.sl || 1), dt, 5.5, true); { const fell = this.over || this.stun > 0, vy = fell ? -34 : G.clamp((h - this.pos.y) * 1.6, -32, 27); this.vel.y += G.clamp((vy - this.vel.y) * 3.4, -46, fell ? 0 : 34) * dt; } this.pos.addScaledVector(this.vel, dt); W.collide(this.pos, this.vel, 5, FEET, dt); const f2 = Math.max(-7, W.floor(this.pos.x, this.pos.z, this.pos.y - FEET)); if (this.pos.y < f2 + FEET) { if (this.vel.y < -14 && !this.land) { this.sv -= 3; G.audio.play('land', { pos: this.pos, gain: 1 }); } this.pos.y = f2 + FEET; this.vel.y = Math.max(0, this.vel.y); }
    if (d3 < 14) { this.pos.addScaledVector(to, (d3 - 14) * .5); P.pos.addScaledVector(to, (14 - d3) * .5); }
    const air = !(this.land = this.pos.y - FEET <= f2 + .8), hs = Math.hypot(this.vel.x, this.vel.z), slide = !air && hs > 34; this.thr = G.damp(this.thr, this.over ? 0 : air || slide ? 1 : 0, 7, dt);
    if (!air && !slide && hs > 2) { const o = this.walk; this.walk += G.models.gait(hs, 0, this.m) * dt; if (Math.floor(o / Math.PI) !== Math.floor(this.walk / Math.PI)) { this.sv -= 1; G.audio.play('step', { pos: this.pos, gain: .8 }); } } if (slide && Math.random() < dt * 60) f2 <= 0 ? G.fx.spray(this.pos.x, 1.7, this.pos.z, 7) : G.fx.dust(this.pos.x, f2 + .5, this.pos.z, 4);
    if (!this.over && this.stun <= 0) G.mass.turn(this, G.yawTo(to.x, to.z), 3.6, 1.5, dt); this.covT = Math.max(0, (this.covT || 0) - dt); this.cov = G.damp(this.cov || 0, this.covT > 0 && this.m.shield && this.mel < 0 ? 1 : 0, 7, dt); this.sb = G.clamp(this.sb + (!this.over && (this.lunge > 0 || this.mel >= 0 || this.gdT > 0 || this.dry || this.inT) ? dt / (this.inT ? .5 : .7) : -dt / .7), 0, 1); const cy = Math.cos(this.yaw), s = Math.sin(this.yaw), L = v => V(v.x * cy - v.z * s, v.y, v.x * s + v.z * cy); if (dt) this.push.lerp(L(this.vel.clone().sub(old).divideScalar(dt * 90)).clampLength(0, 1), 1 - Math.exp(-6 * dt));
    this.root.position.copy(this.pos); this.root.position.y += this.spring * .6 - (this.over && !air ? 2.2 : 0); const bv = L(this.vel).multiplyScalar(1 / 100).clampLength(0, 1), hh = Math.min(dt, .033); this.kvx = (this.kvx || 0) + (-(this.kx || 0) * 60 - (this.kvx || 0) * 6.5) * hh; this.kx = G.clamp((this.kx || 0) + this.kvx * hh, -.6, .6); this.root.rotation.set((this.over ? -.25 : air ? this.push.z * .3 + bv.z * .36 : 0) + this.kx, this.yaw, (air ? -this.push.x * .3 - bv.x * .3 : 0) + (this.stun > 0 ? Math.sin(G.time * 24) * .05 : 0), 'YXZ');
    this.m.pose(G.time, dt, { big: true, air, phase: this.walk, stride: air || slide ? 0 : G.clamp(hs / 12, 0, 1), crouch: Math.max(0, -this.spring) * .9 + (this.over ? 2.2 : 0), slide, thrust: this.thr, push: this.push, vel: bv, aim: L(to3).normalize(), recoil: this.recoil, melee: this.lunge > 0 && this.mel < 0 && this.sb > .9 && d3 < 60 ? .22 : this.mel, cutDir: this.dir, guard: Math.max(this.guard, this.cov || 0), saber: this.sb, lower: this.over ? 1 : 0, spread: this.thr }); this.root.updateMatrixWorld();
    if (dt) { G.blade.trail(this.m, this.mel > .3 && this.mel < .62, dt, true); if (this.thr > .2) this.ribs.forEach((r, i) => G.fx.feed(r, this.m.flames[i].getWorldPosition(V()))); if (this.hp < this.max * .5 && Math.random() < dt * 8) { const q = this.mid(); G.fx.dust(q.x, q.y, q.z, 3, [.05, .045, .05]); if (Math.random() < .2) G.fx.sparks(q, 4, [2.4, 2, 5], 12); } }
  }
  fight(dt, d3, to3, wish) {
    this.threat = 3; wish.copy(to3).normalize(); if (this.mel < 0) { this.lunge -= dt; if (d3 < 30 && this.sb > .85) { this.mel = .1; this.cut = false; this.lunge = 0; G.audio.play('brand', { pos: this.pos, gain: 1.2, rate: .85 }); } return; }
    this.mel += dt / 1.3 * G.sword.pace(this.dir); if (this.mel > .42 && !this.cut) { this.cut = true; if (d3 < 20 + this.F.rch) { const at = this.mid().lerp(P.pos, .55); if (P.dashT > .5) G.hud.alert('회피'); else if (P.mel >= .1 && P.mel < .66) { D.clashes++; C.clash(this, at); } else { P.hurt(this.F.cut * .1 * this.K.dmg, to3.clone().normalize(), 'blade'); G.audio.play('cut', { gain: 1 }); G.hitstop = .09; } } } if (this.mel >= 1) { this.mel = -1; this.dash(V(-to3.z, 0, to3.x).normalize()); }
  }
};
})();
