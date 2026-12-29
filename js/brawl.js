// brawl.js : the give and take of a fight. Posture that breaks, limbs that come off, a last-moment dodge that pays, and a squad that takes turns
(() => {
const T = window.THREE, G = window.G, C = G.combat, P = G.player, V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), R = (a, b) => a + Math.random() * (b - a), a = V(), b = V(), c = V(), B = G.brawl = { slow: 0, crit: 0, n: { broke: 0, limb: 0, evade: 0, end: 0 } };
const LIMB = { armR: ['오른팔 파괴. 사격 불가', ['farmR', 'handR', 'uarmR', 'padR'], .20], armL: ['왼팔 파괴', ['farmL', 'handL', 'uarmL', 'padL'], .20], leg: ['다리 파괴. 움직임 둔화', ['shinR', 'footR'], .24], head: ['머리 파괴. 조준 마비', ['head'], .15], pack: ['추진기 파손. 급가속 불가', [], .26] };
const note = s => G.hud.note(s, 1), boom = (at, k) => { G.fx.boom(at, k); G.audio.play('boom', { pos: at, gain: .9, rate: 1.15 }); };
/* which piece was struck, from where the shot met the machine */
const where = (e, at) => { a.copy(at).sub(e.pos); const s = Math.sin(e.yaw), k = Math.cos(e.yaw), x = a.x * k - a.z * s, z = a.x * s + a.z * k; if (a.y > 7) return 'head'; if (a.y < -1.6) return 'leg'; if (Math.abs(x) > 2.8) return x > 0 ? 'armR' : 'armL'; return z > 1.6 ? 'pack' : null; };
const tear = (e, n) => {
  const [s, parts] = LIMB[n]; e.off[n] = 1; B.n.limb++; const at = e.mid(); note(s);
  for (const q of parts) { const o = e.m.p[q]; if (!o || !o.visible) continue; if (q !== 'uarmR' && q !== 'uarmL') { const d = o.clone(true); e.root.add(d); G.fx.shed(d, e.vel); } o.visible = false; }
  if (G.melt) { const o = e.m.p[parts[0]], w = o && o.getWorldPosition(b.clone()); if (w) G.melt.stump(e.m, n === 'leg' ? 'thighR' : 'chest', n === 'leg' ? w : w.lerp(at, .35), P.cutting ? .8 : .6); }
  boom(at, .6); G.fx.sparks(at, 40, [5, 2.6, .8], 46); G.audio.play('crash', { pos: e.pos, gain: 1, rate: 1.1 }); G.stats.score += 80; e.po += .5;
  if (n === 'armL') { e.lost = true; if (e.m.p.blade) e.m.p.blade.visible = false; if (e.guard) e.guard.visible = false; e.sh = 0; } if (n === 'armR') { e.burst = 0; e.aimT = 0; e.tell = false; } if (n === 'leg' || n === 'pack') { e.k = { ...e.k, sp: e.k.sp * .55, acc: e.k.acc * .6 }; e.wit = 0; }
};
/* posture: hits fill it, a breath empties it, and when it is full the machine drops its guard */
const broke = e => { e.bk = 2.6; e.po = 0; e.mel = -1; e.burst = 0; e.aimT = 0; e.tell = false; e.threat = 0; if (C.duel === e) C.duel = null; B.n.broke++; note('자세 붕괴'); G.audio.play('clash', { pos: e.pos, gain: 1, rate: .72 }); G.fx.sparks(e.mid(), 46, [3, 3.6, 5], 52); G.fx.light(e.mid(), 0xaad0ff, 700, 7); G.hitstop = Math.max(G.hitstop || 0, .07); P.kick(.35); if (!B.told) { B.told = 1; G.hud.radio?.('최지우 중위', '자세가 무너졌어요! 지금은 피해가 크게 들어가요. 광선검이면 한 번에 끝나요.', 4.5); } };
const reel = (e, dt) => { // knocked open: falls, kneels, sparks
  e.bk -= dt; e.t += dt; e.thr = G.damp(e.thr, 0, 6, dt); const W = G.world, fl = W.floor(e.pos.x, e.pos.z, e.pos.y - 8), air = e.pos.y - 8 > fl + .4; if (air && !G.orbit.on) e.vel.y -= 34 * dt; e.vel.multiplyScalar(Math.exp(-(air ? .8 : 3.5) * dt)); e.pos.addScaledVector(e.vel, dt); W.collide(e.pos, e.vel, 4.6, 8, dt);
  if (e.pos.y - 8 <= fl && !G.orbit.on) { if (e.vel.y < -12) { G.audio.play('land', { pos: e.pos, gain: 1 }); for (let i = 0; i < 10; i++) G.fx.dust(e.pos.x + R(-4, 4), fl + 1, e.pos.z + R(-4, 4), 5); } e.pos.y = fl + 8; e.vel.y = 0; e.b = null; }
  const k = Math.min(1, (2.6 - e.bk) * 4) * Math.min(1, e.bk * 2.5); e.kvx = (e.kvx || 0) * .9; e.kx = (e.kx || 0) * .9; e.kz = (e.kz || 0) * .9; e.root.position.copy(e.pos); e.root.position.y -= 1.9 * k * (air ? 0 : 1); e.root.rotation.set(.34 * k + e.kx + Math.sin(e.t * 21) * .012, e.yaw, e.kz + Math.sin(e.t * 2.3) * .07 * k, 'YXZ');
  e.m.pose(e.t, dt, { big: true, air, phase: 0, stride: 0, crouch: k * 1.5, thrust: 0, push: a.set(0, 0, 0), vel: b.set(0, 0, 0), aim: c.set(.2, -.85, -.5).normalize(), recoil: 0, melee: -1, lower: 1 }); if (e.lost && e.m.p.blade) e.m.p.blade.visible = false; e.root.updateMatrixWorld();
  if (Math.random() < dt * 16) G.fx.sparks(e.mid(), 5, [2.4, 3.2, 5], 22); if (e.bk <= 0) { e.mode = 'hop'; e.perch(); e.goalT = 5; e.fireT = R(1, 2); }
};
/* what a line machine shoots: a burst, a walked fan, one heavy round behind a bright warning, or missiles. After each it needs a breath, and that is the moment to push */
const gun = (e, dt, D) => {
  if (e.off.armR) { e.threat = 1; e.fireT = 2; if (!e.off.armL && !C.duel && D < 280 && (e.rush = (e.rush ?? 2) - dt) < 0) { e.rush = R(3, 5); C.duel = e; e.mode = 'duel'; e.goalT = 5; e.mel = -1; } return; }
  const err = G.diff.err * (e.off.head ? 3.5 : 1) * (1 + Math.min(1, P.vel.length() / 120) * .5); if (e.rest > 0) { e.rest -= dt; e.threat = 1; return; }
  if (e.burst > 0) { e.threat = 3; if ((e.bT -= dt) > 0) return; const w = e.pt, i = e.burst--; if (w === 'fan') { e.bT = .085; e.shoot(500, err * 1.7, 4, .38); } else if (w === 'heavy') { e.shoot(820, err * .35, 19, 1.0); e.recoil = 1.6; e.vel.addScaledVector(a.copy(P.pos).sub(e.pos).normalize(), -26); } else { e.bT = .2; e.shoot(600, err, 7, .5); } if (i <= 1) { e.rest = w === 'heavy' ? 1.5 : w === 'fan' ? 1.2 : .8; e.po += .12; e.pt = undefined; } return; }
  if (e.pt === undefined) { const r = Math.random(); e.pt = D > 150 ? r < .45 ? 'burst' : r < .7 ? 'heavy' : 'msl' : r < .4 ? 'fan' : r < .75 ? 'burst' : 'heavy'; }
  const heavy = e.pt === 'heavy', lead = heavy ? .95 : e.pt === 'msl' ? 1.1 : .5; e.look = (e.look || 0) - dt; if (e.look <= 0) { e.look = .2; e.seen = D < 520 && G.world.los(e.muz(), P.pos); }
  if (e.fireT > lead) { e.fireT -= dt; e.threat = e.seen ? e.fireT < 1.3 ? 2 : 1 : 1; if (e.fireT <= lead) { if (!e.seen || B.busy >= B.cap) { e.fireT = lead + R(.15, .5); return; } B.busy++; e.tell = true; G.fx.flash(e.muz(), heavy ? 4.2 : 2.6, heavy ? [5, .9, .3] : [5, 1.7, .4], heavy ? .9 : .45, e.vel); if (heavy) G.audio.play('charge', { pos: e.pos, gain: .5, rate: 1.7 }); } return; }
  e.threat = 3; e.fireT -= dt; if (e.fireT > 0) return; e.tell = false; const w = e.pt; e.fireT = R(1.6, 3.2) * G.diff.rate; if (!e.seen) { e.pt = undefined; return; }
  if (w === 'msl') { for (let i = 0; i < 3; i++) C.missile(e.mid(), a.set(R(-30, 30), R(30, 60), R(-30, 30)).clone(), 125); G.audio.play('missile', { pos: e.pos }); e.rest = 1; e.pt = undefined; } else { e.burst = w === 'fan' ? 8 : w === 'heavy' ? 1 : 4; e.bT = 0; } e.pt = e.burst ? w : undefined;
};
/* feet and boosters: slides sideways on the ground, snaps to a new line in the air, never hangs still in front of a gun */
const step = (e, dt, D) => {
  if (e.mel >= 0 || e.stag > .7) return; e.sdT = (e.sdT ?? R(.5, 1.5)) - dt; if (e.sdT > 0) return; e.sdT = R(1.1, 2.6) * (e.shy ? 1.7 : 1) * (.7 + .3 * G.diff.rate); if (Math.random() < .3) e.side *= -1; if (e.off.pack || e.off.leg && e.mode === 'stand' || D > 420) return;
  if (e.mode === 'stand' && e.b) return; a.copy(P.pos).sub(e.pos).setY(0).normalize(); const u = e.side || 1; c.set(-a.z * u, 0, a.x * u).multiplyScalar(e.mode === 'stand' ? 44 : 62); if (e.mode !== 'stand') { c.y = R(-14, 26); if (D > 190) c.addScaledVector(a, 24); else if (D < 70 && e.mode !== 'duel') c.addScaledVector(a, -34); } e.vel.add(c); e.push.copy(c).multiplyScalar(.015); e.thr = 1;
  G.audio.play('dash', { pos: e.pos, gain: .5, rate: 1.12 }); G.fx.flash(e.mid().addScaledVector(c, -.05), 3, [3.4, .9, .35], .1, e.vel); if (e.mode === 'stand') { e.sv -= 1.4; const f = G.world.floor(e.pos.x, e.pos.z, e.pos.y - 8); for (let i = 0; i < 6; i++) G.fx.dust(e.pos.x - c.x * .05, f + 1, e.pos.z - c.z * .05, 4); }
};
const spawn = C.spawn; C.spawn = (kind, p) => {
  const e = spawn(kind, p); if (kind !== 'mang') return e; Object.assign(e, { po: 0, poT: 0, bk: 0, off: {}, lh: {}, brawl: true, side: Math.random() < .5 ? 1 : -1 }); if (!e.role) e.fire = (dt, D) => gun(e, dt, D); else { const f = e.fire; e.fire = (dt, D) => { if (e.off.armR) return gun(e, dt, D); f.call(e, dt, D); }; }
  const mates = G.enemies.filter(q => q.brawl && q !== e); if (!e.role && G.saga.act?.k !== 'guard' && mates.length >= 2 && !mates.some(q => q.lead)) { e.lead = true; e.name = '분대장'; e.max = e.hp *= 1.6; e.root.scale.setScalar(1.07); }
  if (e.lead) { const die = e.die; e.die = () => { die.call(e); let n = 0; for (const q of G.enemies) if (q !== e && q.brawl && q.alive && q.bk <= 0 && q.pos.distanceTo(e.pos) < 500) { broke(q); n++; } if (n) G.hud.alert('분대장 격파. 적 진형 붕괴'); }; }
  if (G.saga.act?.k === 'guard') e.max = e.hp = Math.min(e.hp, 460);
  const up = e.update, hurt = e.hurt; e.update = dt => { e.poT -= dt; if (e.poT < 0) e.po = Math.max(0, e.po - dt * .22); if (e.bk > 0) return reel(e, dt); if (P.alive && G.phase === 'fight') step(e, dt, P.pos.distanceTo(e.pos)); up.call(e, dt); };
  e.hurt = (d, at, h, dart) => {
    if (!e.alive) return; const mine = !C.ally, end = e.bk > 0 && P.cutting; if (e.bk > 0) d *= end ? 4 : 1.7; if (mine && B.crit > 0 && !P.cutting) d *= 1.5;
    const sh = e.sh, hp = e.hp; if (end) { d = Math.max(d, e.hp + 1); e.sh = 0; } hurt.call(e, d, at, h, dart); const done = hp - e.hp; if (end && !e.alive) { finish(e); return; } if (!e.alive || done <= 0) { if (sh > 0 && e.sh <= 0) e.po += .6; return; }
    e.po += done / (e.max * (P.cutting ? .3 : .44)); e.poT = 1.4; if (at && mine) { const n = where(e, at); if (n && !e.off[n]) { e.lh[n] = (e.lh[n] || 0) + done * (dart ? .5 : 1); if (e.lh[n] > e.max * LIMB[n][2]) tear(e, n); } } if (e.po >= 1 && e.bk <= 0) broke(e);
  }; return e;
};
const finish = e => { B.n.end++; G.stats.score += 300; B.slow = .55; G.hitstop = .16; P.kick(1); P.prop = 100; P.dry = false; P.darts = Math.min(P.F.darts, P.darts + 4); for (const k in P.hp) if (P.hp[k] > 0 && typeof P.hp[k] === 'number') P.hp[k] = Math.max(P.hp[k], Math.min(G.PARTS[k][1], P.hp[k] + 4)); note('마무리. 부스트와 미사일 회복'); };
/* a boost at the last moment: the shot goes by, time stretches, and the reply hits harder */
B.evade = s => { if (B.cool > 0) return; B.cool = 1.6; B.slow = .5; B.crit = 3; B.n.evade++; P.prop = Math.min(100, P.prop + 22); G.stats.score += 60; note('직전 회피. 3초간 위력 상승'); G.audio.play('parry', { gain: .7, rate: 1.25 }); };
const ph = P.hurt; P.hurt = (d, dir, type) => { if (P.dashT > .44 && P.alive && (type === 'beam' || type === 'blade' || type === 'missile' && C.nearest < 30) && G.state === 'play') { B.evade(); return; } ph(d, dir, type); };
B.update = dt => { // real seconds
  B.crit = Math.max(0, B.crit - dt); B.cool = Math.max(0, (B.cool || 0) - dt); let n = 0, m = 0; for (const e of G.enemies) if (e.brawl) { m++; if (e.threat === 3) n++; } B.busy = n; B.cap = G.diff.rate < .9 ? 3 : 2; if (m > 5) B.cap++;
  if (P.dashT > .4 && !B.cool) { for (const s of G.shots) if (!s.own && !s.ev && s.p.distanceToSquared(P.pos) < 240) { s.ev = 1; B.evade(); break; } if (!B.cool) for (const q of C.missiles) if (q.p.distanceToSquared(P.pos) < 500) { q.tgt = { p: q.p.clone().addScaledVector(q.v, 3), t: 2 }; B.evade(); break; } }
};
B.scale = dt => { if (B.slow <= 0) return 1; B.slow -= dt; return B.slow > .12 ? .32 : 1 - .68 * Math.max(0, B.slow) / .12; };
})();
