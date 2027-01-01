// roles.js : what each enemy machine is good at. Gunners that take aim from far off, shield bearers that walk into fire, and the wit to sidestep a shot
(() => {
const T = window.THREE, G = window.G, X = G.models, P = G.player, C = G.combat, V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), R = (a, b) => a + Math.random() * (b - a), Q = G.roles = { force: null }, a = V(), b = V(), c = V();
const told = {}; let calm = 0; const tell = (k, s) => { if (told[k] && G.time - told[k] < 90) return; told[k] = G.time; G.hud.radio?.('최지우 중위', s, 4); };
const dark = new Map(), tint = g => g.traverse(o => { if (!o.isMesh || !o.material.map) return; let d = dark.get(o.material); if (!d) { d = o.material.clone(); d.color.set(0x5c2c30); d.metalness = .3; d.roughness = 1.25; d.envMapIntensity = .5; dark.set(o.material, d); } o.material = d; });
/* long gun in place of the short one */
const long = e => { const h = e.m.p.handR, old = h.children.find(o => o.name === 'gun'), g = X.skin.piece('arms', 'rail'); if (old) { old.visible = false; old.name = 'gun0'; } g.name = 'gun'; e.m.gunC = null; tint(g); g.scale.setScalar(.92); h.add(g); if (e.m.muzzle) e.m.muzzle.position.set(0, .5, -10); };
const board = e => { const h = e.m.p.farmL, old = h.children.find(o => o.name === 'shield'), g = X.skin.piece('arms', 'sh_tower'); if (old) h.remove(old); tint(g); g.scale.set(1.3, 1.12, 1.25); h.add(g); e.guard = g; };
/* a shot that will pass close makes a good pilot move before it lands */
const dodge = (e, dt) => {
  e.dgT = (e.dgT || 0) - dt; if (e.dgT > 0 || e.stag > .5 || e.mel >= 0 || e.brn) return;
  for (const s of G.shots) { if (!s.own || s.pd || s.seenBy === e) continue; a.copy(e.pos).sub(s.p); const sp = s.v.length(), t = a.dot(s.v) / (sp * sp); if (t < 0 || t > .7) continue; if (b.copy(s.v).multiplyScalar(t).sub(a).length() > 9) continue; s.seenBy = e; if (Math.random() > e.wit) continue;
    const u = Math.random() < .5 ? 1 : -1; c.set(-s.v.z, 0, s.v.x).normalize().multiplyScalar(u * 34); c.y = e.mode === 'stand' ? 0 : R(-5, 12); G.mass.burn(e, c, .6); e.thr = 1; e.dgT = R(1.5, 3) * G.diff.rate; G.audio.play('dash', { pos: e.pos, gain: .55, rate: 1.05 }); G.fx.flash(e.mid().addScaledVector(c, -.05), 3.4, [3.4, .9, .35], .12); return; }
};
const gunner = e => {
  e.name = '저격형'; e.role = 'gun'; e.k = { ...e.k, near: 210, far: 360, sp: 40 }; e.max = e.hp *= .8; e.shy = true; long(e); e.fireT = R(2, 4);
  G.mass.load(e, 4, 2, 0); e.rl = true;
  e.fire = (dt, D) => {
    if (!(e.aimT > 0) && (e.dry || e.swp > 0 || e.rd <= 0)) return G.brawl.gun(e, dt, D);
    const see = D < 760 && (e.lookT = (e.lookT || 0) - dt) > 0 ? e.seen : (e.lookT = .25, e.seen = D < 760 && G.world.los(e.muz(), P.pos));
    if (e.aimT > 0) { e.threat = 3; e.aimT -= dt; if (e.aimT > .28) e.bd.lerp(a.copy(P.pos).addScaledVector(P.vel, D / 1500).setY(P.pos.y + P.vel.y * D / 1500 + 1.5).sub(e.muz()).normalize(), 1 - Math.exp(-9 * dt)).normalize(); const m = e.muz(); G.fx.beam(5, m, b.copy(m).addScaledVector(e.bd, D + 60), .10, [3, .25, .15], e.aimT > .28 ? .16 : .5); if (!e.seen) { e.aimT = 0; e.fireT = 1; return; }
      if (e.aimT <= 0) { G.mass.spend(e); C.bolt({ p: m, v: e.bd.clone().multiplyScalar(1500), dmg: 21 * G.diff.dmg, w: .6, len: 34, c: [5, .9, .5], life: 1.2 }); e.recoil = 1.6; e.stag = .3; G.fx.flash(m, 6, [5, 1.6, .7], .12, e.vel); G.audio.play('railG', { pos: e.pos, gain: 1.1, rate: .9 }); e.fireT = R(3, 5) * G.diff.rate; e.goalT = Math.min(e.goalT, .4); } return; }
    e.threat = see ? (e.fireT < 1 ? 2 : 1) : 1; if ((e.fireT -= dt) < 0 && see) { e.aimT = 1.25; e.bd = a.copy(P.pos).sub(e.muz()).normalize().clone(); G.audio.play('charge', { pos: e.pos, gain: .7, rate: 1.3 }); if (G.time - calm > 6) { calm = G.time; G.hud.alert('저격 조준 감지. 옆으로 급가속'); } tell('gun', '저격형이에요. 붉은 선이 보이면 바로 피하세요. 가까이 붙으면 약해요.'); }
  };
};
const bearer = e => {
  e.name = '방패형'; e.role = 'guard'; e.k = { ...e.k, near: 60, far: 130, sp: 44 }; e.sh = e.shM = 240 * G.diff.hp; board(e); const hurt = e.hurt;
  e.hurt = (d, at, h, dart) => {
    if (e.sh > 0 && !P.cutting) { const y = e.yaw; a.copy(at).sub(e.pos); const l = Math.hypot(a.x, a.z) || 1, f = (-Math.sin(y) * a.x - Math.cos(y) * a.z) / l; b.copy(P.pos).sub(e.pos); const g = (-Math.sin(y) * b.x - Math.cos(y) * b.z) / (Math.hypot(b.x, b.z) || 1);
      if (f > -.2 && g > .3 && !dart) { e.sh -= d; if (!C.ally) G.hud.hit(false); G.fx.sparks(at, 16, [5, 3.2, 1.6], 44); G.audio.play('clang', { pos: at, gain: .9, rate: R(.8, 1) }); e.sv -= d * .012; tell('guard', '방패형이에요. 옆으로 돌거나, 검이나 미사일로 상대하세요.');
        if (e.sh <= 0) { const o = e.guard; o.visible = true; const q = o.clone(); e.m.p.farmL.add(q); G.fx.shed(q, e.vel); o.visible = false; e.stag = 1; G.fx.boom(at, .5); G.audio.play('crash', { pos: e.pos, gain: 1 }); G.hud.alert('적 방패 파괴'); } return; } }
    if (P.cutting && e.sh > 0) e.sh -= d * .5, e.sh <= 0 && (e.guard.visible = false); hurt.call(e, d, at, h, dart);
  };
};
const spawn = C.spawn; C.spawn = (kind, p) => {
  const e = spawn(kind, p); if (kind !== 'mang') return e; const lv = G.diff.rate > 1.2 ? .16 : G.diff.rate < .9 ? .5 : .34; e.wit = lv; const up = e.update; e.update = dt => { if (P.alive) dodge(e, dt); up.call(e, dt); };
  const n = G.simu?.world ? G.saga.data().done.length : 2, r = Math.random(), t = Q.force || (n < 1 ? '' : r < .24 ? 'gun' : r < .48 ? 'guard' : ''); if (window.SKINS.arms) { if (t === 'gun') gunner(e); else if (t === 'guard') bearer(e); } return e;
};
})();
