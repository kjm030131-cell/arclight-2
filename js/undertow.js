// undertow.js : UNDERTOW. Six ring drones slip into the flood, run under the surface to the target, breach around it, fire in turn from every side and sink again
(() => {
const T = window.THREE, G = window.G, U = G.undertow = { list: [], cool: 0, state: 'ready', t: 0, tgt: null }, V = () => new T.Vector3(), a = V(), b = V(), COOL = 13, N = 6, OFF = Math.PI * 2 / N;
let geo;
const drone = () => {
  if (G.swift?.bit) return G.swift.bit();
  if (!geo) { const m = G.mat, outer = new G.Kit(.5), inner = new G.Kit(.5); outer.tor(m.ink, 1.25, .17, 0, 0, 0, 0, 0, 0, Math.PI * 2, 26); for (let i = 0; i < 3; i++) { const q = i / 3 * Math.PI * 2; outer.box(m.brass, .5, .42, .5, Math.cos(q) * 1.25, Math.sin(q) * 1.25, 0, 0, 0, q, .08); }
    inner.tor(m.iron, .82, .1, 0, 0, 0, Math.PI / 2, 0, 0, Math.PI * 2, 22); inner.cyl(m.dark, .26, .34, 1.5, 0, 0, 0, Math.PI / 2, 0, 0, 14); inner.cyl(m.white, .13, .13, .05, 0, 0, -.77, Math.PI / 2, 0, 0, 12); geo = { outer: outer.build(), inner: inner.build() }; }
  const g = new T.Group(); g.outer = geo.outer.clone(true); g.inner = geo.inner.clone(true); g.add(g.outer, g.inner); return g;
};
U.warm = () => drone();
U.clear = () => { for (const d of U.list) G.scene.remove(d.g); U.list.length = 0; U.cool = 0; U.state = 'ready'; U.tgt = null; };
const wet = (x, z) => G.world.floor(x, z, 1) <= 0;
U.launch = () => {
  const P = G.player; if (!P.F.under || U.state !== 'ready' || P.boot < 4) return; const dir = G.fwd(P.aimYaw, 0, a).clone();
  U.tgt = P.target || G.enemies.slice().sort((p, q) => p.pos.distanceToSquared(P.pos) - q.pos.distanceToSquared(P.pos))[0] || null; if (!U.tgt) { G.hud.alert('원격 포대: 표적 없음'); return; }
  U.state = 'run'; U.t = 0; G.audio.play('utDrop', { gain: .9 }); P.kick(.2); G.hud.alert('원격 포대 발진');
  for (let i = 0; i < N; i++) { const g = drone(), s = i % 2 ? 1 : -1; g.position.copy(P.pos).add(b.set(s * 3, -2 - (i >> 1) * .8, 1.5).applyQuaternion(P.q)); G.scene.add(g); U.list.push({ g, i, v: P.vel.clone().addScaledVector(dir, 16).add(b.set(s * 9, 6, 0).applyQuaternion(P.q)), st: 'drop', t: -i * .05, shots: 0, wake: 0 }); }
};
U.update = dt => {
  const P = G.player; if (G.player.inp.under) { U.launch(); G.player.inp.under = false; }
  if (U.state === 'cool' && (U.cool -= dt) <= 0) { U.state = 'ready'; G.audio.play('ready', { gain: .7 }); }
  if (!U.list.length) return; U.t += dt; if (U.tgt && !U.tgt.alive) U.tgt = G.enemies.slice().sort((p, q) => p.pos.distanceToSquared(P.pos) - q.pos.distanceToSquared(P.pos))[0] || null;
  const e = U.tgt, base = e ? e.pos : P.pos, R = e && e.kind === 'jang' ? 34 : 24;
  for (const d of U.list) {
    const g = d.g, p = g.position; d.t += dt; g.outer.rotation.z += dt * (d.st === 'fire' ? 9 : 3); g.inner.rotation.z -= dt * 2; const ang = d.i * OFF + U.t * .35, tx = base.x + Math.cos(ang) * R, tz = base.z + Math.sin(ang) * R;
    if (d.st === 'drop') { d.v.y -= 40 * dt; p.addScaledVector(d.v, dt); if (p.y < 1) { d.st = 'run'; d.t = 0; for (let k = 0; k < 5; k++) G.fx.spray(p.x, 1.7, p.z, 4); } }
    else if (d.st === 'run') {   // below the surface: only a wake shows
      p.y = -1.2; const dx = tx - p.x, dz = tz - p.z, l = Math.hypot(dx, dz), sp = Math.min(l / dt, 190); p.x += dx / (l || 1) * sp * dt; p.z += dz / (l || 1) * sp * dt; if ((d.wake -= dt) < 0 && wet(p.x, p.z)) { d.wake = .05; G.fx.spray(p.x, 1.7, p.z, 2.4); }
      if (l < 6 && U.t > .7 + d.i * .16) { if (!e) { d.st = 'done'; continue; } d.st = 'rise'; d.t = 0; const b0 = G.world.at(p.x, p.z, 1); d.top = b0 ? b0.top : Math.max(0, G.world.floor(p.x, p.z, 400)); if (d.top > 0) { p.y = d.top + 1; G.fx.dust(p.x, p.y, p.z, 4, [.2, .16, .13]); } else for (let k = 0; k < 10; k++) G.fx.spray(p.x, 1.8, p.z, 6); G.audio.play('utRise', { pos: p, gain: .8, rate: 1 + d.i * .06 }); }
    } else if (d.st === 'rise' || d.st === 'fire') {
      if (!e) { d.st = 'sink'; d.t = 0; d.v.set(0, 8, 0); continue; } const h = Math.max(d.top + 5, e.pos.y + [9, -1, 5, 12, 1, 7][d.i] + Math.sin(d.t * 2 + d.i) * 1.2); a.set(tx, h, tz); d.v.lerp(a.sub(p).multiplyScalar(3.4).clampLength(0, 95), 1 - Math.exp(-7 * dt)); p.addScaledVector(d.v, dt);
      const mid = e.mid(); g.lookAt(mid); g.rotateY(Math.PI); if (Math.random() < dt * 22) G.fx.flash({ x: p.x, y: p.y - 1, z: p.z }, .7, [2.4, 1.5, .6], .12);
      if (d.st === 'rise' && Math.abs(p.y - h) < 7) { d.st = 'fire'; d.t = 0; d.next = .12 + d.i * .11; }
      if (d.st === 'fire' && (d.next -= dt) <= 0) { d.next = OFF * .63; const v = mid.sub(p).normalize(), s = p.clone().addScaledVector(v, 1.4); if (G.combat.clearShot ? G.combat.clearShot(s, v) : true) { G.combat.bolt({ p: s, v: v.multiplyScalar(620), own: true, dmg: 24, w: .28, len: 26, c: [3, 1.9, .7], life: .5 }); G.stats.shots++; G.fx.flash(s, 1.6, [3, 1.8, .7], .07); G.audio.play('utShot', { pos: p, gain: .55, rate: .94 + d.i * .05 }); } if (++d.shots >= 4) { d.st = 'sink'; d.t = 0; d.v.multiplyScalar(.3).add(b.set(0, 10, 0)); } }
    } else if (d.st === 'sink') { d.v.y -= 55 * dt; p.addScaledVector(d.v, dt); if (p.y < 1 || p.y < G.world.floor(p.x, p.z, p.y) || d.t > 5) { if (p.y < 2) for (let k = 0; k < 6; k++) G.fx.spray(p.x, 1.8, p.z, 4); d.st = 'done'; } }
    if (U.t > 14) d.st = 'done';
  }
  for (const d of U.list) if (d.st === 'done') G.scene.remove(d.g); U.list = U.list.filter(d => d.st !== 'done'); if (!U.list.length) { U.state = 'cool'; U.cool = COOL; }
};
U.label = () => U.state === 'ready' ? '준비' : U.state === 'cool' ? `${Math.ceil(U.cool)}` : '공격 중';
})();
