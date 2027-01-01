// wing.js : two friends from the same squadron. They come in on their own carriers when a real fight starts, take their share of it and leave when it is over
(() => {
const T = window.THREE, G = window.G, P = G.player, C = G.combat, K = G.korea, O = G.orbit, Z = G.simu, W = G.wing = { l: [], on: false }, V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), R = (a, b) => a + Math.random() * (b - a), CY = [1, 3, 3.6], E = new T.Euler(0, 0, 0, 'YXZ');
const CREW = [{ id: 'falcon', n: '우리엘 2', sd: -1 }, { id: 'longshore', n: '우리엘 3', sd: 1 }], rigs = {}; let after = 0, said = 0;
const deck = () => O.carrier();
const wants = () => G.sim && Z.world && Z.fight && P.alive && !G.saga.seq && !G.saga.foe && !Z.dock && G.saga.wing();
class Friend {
  constructor(q) {
    this.q = q; this.id = P.F.id === q.id ? 'nightjar' : q.id; this.m = rigs[q.n + this.id] || (rigs[q.n + this.id] = G.models[this.id]()); this.root = this.m.root; this.root.traverse(o => { if (o.isGroup) o.visible = true; }); this.deck = q.deck || (q.deck = deck()); G.scene.add(this.root, this.deck);
    const y = P.yaw; this.pos = P.pos.clone().add(V(Math.cos(y) * q.sd * 60 + Math.sin(y) * 420, 40, -Math.sin(y) * q.sd * 60 + Math.cos(y) * 420)); this.vel = G.fwd(y, 0, V()).multiplyScalar(165); this.yaw = y; G.mass.load(this, 5, 99, 0); this.push = V(); this.goal = V(); this.goalT = 0; this.gun = R(1.5, 3); this.burst = 0; this.bT = 0; this.rec = 0; this.t = R(0, 9); this.tilt = V(); this.gone = 0; this.ox = K.ox; this.oz = K.oz;
  }
  foe() { if (!this.e || !this.e.alive || (this.eT -= 1) < 0) { this.eT = 160; if (G.berth.order === 1 && P.target?.alive) return this.e = P.target; const l = G.enemies.filter(e => e.alive && e.kind !== 'ace' && e !== P.target); this.e = l.sort((a, b) => a.pos.distanceTo(this.pos) - b.pos.distanceTo(this.pos))[0] || G.enemies.find(e => e.alive) || null; } return this.e; }
  update(dt) {
    if (this.ox !== K.ox || this.oz !== K.oz) { this.pos.x += this.ox - K.ox; this.pos.z += this.oz - K.oz; this.goal.x += this.ox - K.ox; this.goal.z += this.oz - K.oz; this.ox = K.ox; this.oz = K.oz; }
    const e = this.foe(), old = this.vel.clone(), leave = !W.on; this.t += dt; G.mass.jets(this, dt); this.goalT -= dt; this.rec = G.damp(this.rec, 0, 9, dt);
    if (leave) { this.gone += dt; this.goal.copy(this.pos).add(V(-Math.sin(this.yaw) * 400, 90, -Math.cos(this.yaw) * 400)); }
    else if (this.goalT < 0) { this.goalT = R(2, 4); if (G.berth.order === 2) { this.goalT = .6; const y = P.aimYaw; this.goal.set(P.pos.x + Math.cos(y) * this.q.sd * 62 + Math.sin(y) * 24, P.pos.y + 12, P.pos.z - Math.sin(y) * this.q.sd * 62 + Math.cos(y) * 24); } else { const c = e ? e.pos : P.pos, a = Math.atan2(P.pos.x - c.x, P.pos.z - c.z) + this.q.sd * R(.5, 1.2), r = this.id === 'longshore' ? R(170, 230) : R(90, 150); this.goal.set(c.x + Math.sin(a) * r, c.y + R(8, 45), c.z + Math.cos(a) * r); } }
    if (!O.on) this.goal.y = Math.max(this.goal.y, K.floor(this.goal.x, this.goal.z, 1e5) + 34); const near = V().copy(this.pos).sub(P.pos), nd = near.length(); const d = V().copy(this.goal).sub(this.pos), l = d.length() || 1, sp = leave ? 230 : l > 260 ? 165 : 56; d.multiplyScalar(sp * Math.min(1, l / Math.max(40, this.vel.length() * 1.6)) / l); if (nd < 45) d.addScaledVector(near, 40 / (nd || 1)); { const A = leave || l > 260 ? 62 : 32; G.mass.go(this, d.x, d.y, d.z, A, dt, 3.5); } this.pos.addScaledVector(this.vel, dt); if (!O.on) { const f = K.floor(this.pos.x, this.pos.z, 1e5) + 20; if (this.pos.y < f) { this.pos.y += (f - this.pos.y) * Math.min(1, 5 * dt); this.vel.y = Math.max(this.vel.y, 12); } }
    const to = (e && !leave ? e.mid() : this.goal.clone()).sub(this.pos), D = to.length(); G.mass.turn(this, G.yawTo(to.x, to.z), 2.6, 1.1, dt); const c = Math.cos(this.yaw), s = Math.sin(this.yaw), L = v => V(v.x * c - v.z * s, v.y, v.x * s + v.z * c);
    this.push.lerp(L(this.vel.clone().sub(old).divideScalar((dt || .02) * 90)).clampLength(0, 1), 1 - Math.exp(-5 * dt)); const bv = L(this.vel).multiplyScalar(1 / 160).clampLength(0, 1); this.tilt.lerp(V(bv.z * .25 + this.push.z * .22, 0, -bv.x * .32 - this.push.x * .34), 1 - Math.exp(-4 * dt));
    this.root.position.copy(this.pos); this.root.rotation.copy(E.set(this.tilt.x, this.yaw, this.tilt.z, 'YXZ')); const am = L(to).normalize().applyQuaternion(new T.Quaternion().setFromEuler(new T.Euler(this.tilt.x, 0, this.tilt.z)).invert());
    this.m.pose(this.t, dt, { big: true, air: false, ride: true, quiet: true, stride: 0, crouch: .55, thrust: 0, push: this.push, vel: bv, aim: am, recoil: this.rec, melee: -1, lower: leave ? 1 : this.swp > 0 ? .5 : 0, spread: .6 }); this.root.updateMatrixWorld(); this.deck.quaternion.copy(this.root.quaternion); O.burn(this.deck, this.thr = G.damp(this.thr || .4, Math.min(1, .3 + Math.max(0, -this.push.z) * .8 + (leave ? .5 : 0)), 5, dt)); this.deck.position.set(0, -7.45, 0).applyQuaternion(this.root.quaternion).add(this.pos);
    if (e && !leave && D < 520) { this.gun -= dt; if (G.mass.pack(this, dt, 3)) this.gun = Math.max(this.gun, .5); if (this.gun < 0 && this.rd > 0 && G.world.los(this.pos, e.pos)) { this.gun = R(2, 4); this.burst = this.id === 'longshore' ? 1 : 4; this.bT = 0; G.mass.spend(this); } if (this.burst > 0 && (this.bT -= dt) < 0) { this.burst--; this.bT = .16; const big = this.id === 'longshore', p = this.m.muzzle.getWorldPosition(V()), sv = big ? 900 : 620, v = e.mid().addScaledVector(e.vel, D / sv).add(V(R(-1, 1), R(-1, 1), R(-1, 1)).multiplyScalar(D * .022)).sub(p).normalize().multiplyScalar(sv); const q = P.pos.clone().sub(p), u = v.clone().normalize(), al = q.dot(u); if (al > -20 && al < D && q.addScaledVector(u, -al).length() < 38) { this.goalT = 0; return; } C.bolt({ p, v, own: true, ally: true, dmg: big ? 34 : 7, w: big ? .7 : .34, len: big ? 40 : 18, c: CY, life: 1.4 }); this.rec = big ? 2 : .8; G.fx.flash(p, big ? 6 : 3, [1.6, 4, 5], .08); G.audio.play('raiderShot', { pos: this.pos, gain: .6, rate: big ? .7 : 1.25 }); } }
    else this.burst = 0;
  }
  drop() { G.scene.remove(this.root, this.deck); }
}
/* does this enemy have a friend in its sights rather than you? */
W.mark = e => { if (!W.on || !W.l.length) return null; if (!(e.wT > G.time)) { e.wT = G.time + R(3, 6); e.wF = Math.random() < .4 ? G.pick(W.l) : null; } return e.wF && W.l.includes(e.wF) ? e.wF : null; };
W.clear = () => { W.l.forEach(f => f.drop()); W.l.length = 0; W.on = false; after = 0; };
W.update = dt => {
  if (wants()) { after = 5; if (!W.on) { W.on = true; if (!W.l.length) { W.l = [...CREW, ...(W.extra || [])].map(q => new Friend(q)); if (G.time > said) { said = G.time + 150; W.sayT = 5; } } else W.l.forEach(f => { f.gone = 0; }); } }
  else if (W.on && (after -= dt) < 0) W.on = false; else if (W.on && (G.saga.seq || !P.alive || Z.dock)) { W.clear(); return; }
  if (W.sayT > 0 && (W.sayT -= dt) <= 0 && W.on) G.hud.radio('우리엘 2', '우리엘 2, 3 합류. 옆을 맡겠다.', 3.5);
  if (W.on && W.extra) for (const q of W.extra) if (!W.l.some(f => f.q === q)) W.l.push(new Friend(q));
  for (const f of W.l) f.update(dt); W.l = W.l.filter(f => { if (f.gone > 5) { f.drop(); return false; } return true; });
};
})();
