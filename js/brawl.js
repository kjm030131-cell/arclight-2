// brawl.js : the give and take of a fight. Posture that breaks, limbs that come off, a last-moment dodge that pays, and a squad that takes turns
(() => {
const T = window.THREE, G = window.G, C = G.combat, P = G.player, V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), R = (a, b) => a + Math.random() * (b - a), a = V(), b = V(), c = V(), B = G.brawl = { slow: 0, crit: 0, n: { broke: 0, limb: 0, evade: 0, end: 0 } };
const LIMB = { armR: ['오른팔 파괴. 사격 불가', ['uarmR', 'farmR', 'handR'], .20], armL: ['왼팔 파괴', ['uarmL', 'farmL', 'handL'], .20], leg: ['다리 파괴. 움직임 둔화', ['shinR', 'footR'], .24], head: ['머리 파괴. 조준 마비', ['head'], .15], pack: ['추진기 파손. 급가속 불가', [], .26] };
const note = s => G.hud.note(s, 1), boom = (at, k) => { G.fx.boom(at, k); G.audio.play('boom', { pos: at, gain: .9, rate: 1.15 }); };
/* which piece was struck, from where the shot met the machine */
const where = (e, at) => { a.copy(at).sub(e.pos); const s = Math.sin(e.yaw), k = Math.cos(e.yaw), x = a.x * k - a.z * s, z = a.x * s + a.z * k; if (a.y > 7) return 'head'; if (a.y < -1.6) return 'leg'; if (Math.abs(x) > 2.8) return x > 0 ? 'armR' : 'armL'; return z > 1.6 ? 'pack' : null; };
const tear = (e, n) => {
  const [s, parts] = LIMB[n]; e.off[n] = 1; B.n.limb++; const at = e.mid(); note(s);
  const wd = n === 'leg' ? 'legR' : n; if (n !== 'pack' && e.m.p[parts[0]]?.visible) { const g = G.wounds.sever(e.m, wd, !P.cutting); if (g) { G.wounds.at(e.m, wd, at); G.fx.shed(g, b.copy(e.vel).addScaledVector(c.copy(at).sub(e.pos).setY(2).normalize(), 9).clone()); G.fx.debris.at(-1).t = 9; } for (const q of parts) if (e.m.p[q]) e.m.p[q].visible = false; for (let i = 0; i < 4; i++) G.melt?.drip(at.clone(), R(.5, 1.6), e.m.root); }
  boom(at, .6); G.fx.sparks(at, 40, [5, 2.6, .8], 46); G.audio.play('crash', { pos: e.pos, gain: 1, rate: 1.1 }); G.stats.score += 80; e.po += .5;
  if (n === 'armL') { e.lost = true; if (e.m.p.blade) e.m.p.blade.visible = false; if (e.guard) e.guard.visible = false; e.sh = 0; } if (n === 'armR') { e.burst = 0; e.aimT = 0; e.tell = false; } if (n === 'leg' || n === 'pack') { e.k = { ...e.k, sp: e.k.sp * .55, acc: e.k.acc * .6 }; e.wit = 0; }
};
/* posture: hits fill it, a breath empties it, and when it is full the machine drops its guard */
const broke = e => { e.bk = 2.6; e.po = 0; e.mel = -1; e.burst = 0; e.aimT = 0; e.tell = false; e.threat = 0; if (C.duel === e) C.duel = null; B.n.broke++; note('자세 붕괴'); G.audio.play('clash', { pos: e.pos, gain: 1, rate: .72 }); G.fx.sparks(e.mid(), 46, [3, 3.6, 5], 52); G.fx.light(e.mid(), 0xaad0ff, 700, 7); G.hitstop = Math.max(G.hitstop || 0, .07); P.kick(.35); G.weight.broke(e); if (!B.told) { B.told = 1; G.hud.radio?.('최지우 중위', '자세가 무너졌어요! 지금은 피해가 크게 들어가요. 광선검이면 한 번에 끝나요.', 4.5); } };
const reel = (e, dt) => { // knocked open: falls, kneels, sparks
  if (G.weight.reel(e, dt)) return;
  e.bk -= dt; e.t += dt; e.thr = G.damp(e.thr, 0, 6, dt); const W = G.world, fl = W.floor(e.pos.x, e.pos.z, e.pos.y - 8), air = e.pos.y - 8 > fl + .4; if (air && !G.orbit.on) e.vel.y -= 34 * dt; e.vel.multiplyScalar(Math.exp(-(air ? .8 : 3.5) * dt)); e.pos.addScaledVector(e.vel, dt); W.collide(e.pos, e.vel, 4.6, 8, dt);
  if (e.pos.y - 8 <= fl && !G.orbit.on) { if (e.vel.y < -12) { G.audio.play('land', { pos: e.pos, gain: 1 }); for (let i = 0; i < 10; i++) G.fx.dust(e.pos.x + R(-4, 4), fl + 1, e.pos.z + R(-4, 4), 5); } e.pos.y = fl + 8; e.vel.y = 0; e.b = null; }
  const k = Math.min(1, (2.6 - e.bk) * 4) * Math.min(1, e.bk * 2.5); e.kvx = (e.kvx || 0) * .9; e.kx = (e.kx || 0) * .9; e.kz = (e.kz || 0) * .9; e.root.position.copy(e.pos); e.root.position.y -= 1.9 * k * (air ? 0 : 1); e.root.rotation.set(.34 * k + e.kx + Math.sin(e.t * 21) * .012, e.yaw, e.kz + Math.sin(e.t * 2.3) * .07 * k, 'YXZ');
  e.m.pose(e.t, dt, { big: true, air, phase: 0, stride: 0, crouch: k * 1.5, thrust: 0, push: a.set(0, 0, 0), vel: b.set(0, 0, 0), aim: c.set(.2, -.85, -.5).normalize(), recoil: 0, melee: -1, lower: 1 }); if (e.lost && e.m.p.blade) e.m.p.blade.visible = false; e.root.updateMatrixWorld();
  if (Math.random() < dt * 16) G.fx.sparks(e.mid(), 5, [2.4, 3.2, 5], 22); if (e.bk <= 0) { e.mode = 'hop'; e.perch(); e.goalT = 5; e.fireT = R(1, 2); }
};
/* what a line machine shoots: a burst, a walked fan, one heavy round behind a bright warning, or missiles. After each it needs a breath, and that is the moment to push */
const gun = B.gun = (e, dt, D) => {
  if (e.off.armR) e.dry = true; /* nothing left to shoot with: it has to come to you */ if (G.mass.pack(e, dt) || e.dry) { e.threat = 1; e.burst = 0; e.tell = false; e.fireT = Math.max(e.fireT, 1); if (e.dry) { if (!e.saidDry) { e.saidDry = 1; e.k = { ...e.k, near: 46, far: 105 }; e.shy = false; e.goalT = Math.min(e.goalT, .4); tell(); } if ((e.rush = (e.rush ?? .8) - dt) < 0) { e.rush = R(1, 2); B.close(e, D); } } return; }
  const err = G.diff.err * (e.off.head ? 3.5 : 1) * (1 + Math.min(1, P.vel.length() / 120) * .5); if (e.rest > 0) { e.rest -= dt; e.threat = 1; return; }
  if (e.burst > 0) { e.threat = 3; if ((e.bT -= dt) > 0) return; const w = e.pt, i = e.burst--; if (w === 'fan') { e.bT = .13; e.shoot(500, err * 1.7, 5, .42); } else if (w === 'heavy') { e.shoot(820, err * .35, 19, 1.0); e.recoil = 1.6; e.vel.addScaledVector(a.copy(P.pos).sub(e.pos).normalize(), -11); } else { e.bT = .36; e.shoot(600, err, 9, .6); } if (i <= 1) { e.rest = w === 'heavy' ? 1.5 : w === 'fan' ? 1.2 : .8; e.po += .12; e.pt = undefined; } return; }
  if (e.pt === undefined) { const r = Math.random(); e.pt = D > 150 ? r < .45 ? 'burst' : r < .7 || e.ms <= 0 ? 'heavy' : 'msl' : r < .4 ? 'fan' : r < .75 ? 'burst' : 'heavy'; }
  const heavy = e.pt === 'heavy', lead = heavy ? .95 : e.pt === 'msl' ? 1.1 : .5; e.look = (e.look || 0) - dt; if (e.look <= 0) { e.look = .2; e.seen = D < 520 && G.world.los(e.muz(), P.pos); }
  if (e.fireT > lead) { e.fireT -= dt; e.threat = e.seen ? e.fireT < 1.3 ? 2 : 1 : 1; if (e.fireT <= lead) { if (!e.seen || B.busy >= B.cap) { e.fireT = lead + R(.15, .5); return; } B.busy++; e.tell = true; G.fx.flash(e.muz(), heavy ? 4.2 : 2.6, heavy ? [5, .9, .3] : [5, 1.7, .4], heavy ? .9 : .45, e.vel); if (heavy) G.audio.play('charge', { pos: e.pos, gain: .5, rate: 1.7 }); } return; }
  e.threat = 3; e.fireT -= dt; if (e.fireT > 0) return; e.tell = false; const w = e.pt; e.fireT = R(1.6, 3.2) * G.diff.rate; if (!e.seen) { e.pt = undefined; return; } if (w === 'msl' ? e.ms-- <= 0 : !G.mass.spend(e, w === 'heavy' ? 2 : 1)) { e.pt = undefined; e.ms = Math.max(0, e.ms); return; }
  if (w === 'msl') { for (let i = 0; i < 3; i++) C.missile(e.mid(), a.set(R(-30, 30), R(30, 60), R(-30, 30)).clone(), 125); G.audio.play('missile', { pos: e.pos }); e.rest = 1; e.pt = undefined; } else { e.burst = w === 'fan' ? 7 : w === 'heavy' ? 1 : 3; e.bT = 0; } e.pt = e.burst ? w : undefined;
};
/* who goes in: only so many blades at a time, the others keep their distance and wait for the opening */
let dryT = -99; const tell = () => { if (G.time - dryT < 40) return; dryT = G.time; G.hud.radio?.('최지우 중위', '적이 탄을 다 썼어요. 검을 들고 붙어 올 거예요!', 4); };
B.may = e => { let n = 0; for (const q of G.enemies) if (q !== e && q.alive && q.mode === 'duel') n++; return n < (G.enemies.length > 4 ? 2 : 1); };
B.enter = (e, t = 7) => { if (e.lost || e.off?.armL || e.mode === 'duel' || e.bk > 0) return false; C.duel = e; e.mode = 'duel'; e.goalT = t; e.mel = -1; e.burst = 0; e.tell = false; e.b = null; e.brn = null; e.left = 0; e.rec = 0; if (!P.saber && P.pos.distanceTo(e.pos) < 150) G.hud.alert(G.sword.warn()); return true; };
B.close = (e, D) => G.phase === 'fight' && P.alive && e.brawl && D < (e.dry ? 330 : 120) && (e.dry || e.role === 'guard' && Math.random() < .6) && B.may(e) && B.enter(e, e.dry ? 11 : 7);
/* somebody is suddenly very near. A rifle is no use at arm's length: it goes for the sword, or, if it cannot, gets away while its gun still points at you */
const answer = (e, dt, D) => {
  if (e.mode === 'duel' || e.mel >= 0) return; const in_ = D < 46 && a.copy(P.vel).sub(e.vel).dot(b.copy(e.pos).sub(P.pos)) > D * 9; if (!(D < 34 || in_ || D < 52 && P.saber && P.mel >= 0)) { e.anT = undefined; return; }
  if (e.anT === undefined) e.anT = R(.25, .6) * (1.25 - (e.wit || .3)) * G.diff.rate; if ((e.anT -= dt) > 0) return; e.anT = 1.6; const sword = !e.lost && !e.off.armL && (!e.shy || e.dry || Math.random() < .35);
  if (sword && B.enter(e, 6)) { if (P.mel >= 0 && P.mel < .4 && Math.random() < .5 + e.wit) e.gd = .8; return; }
  if (!e.off.pack && !e.brn) { c.copy(e.pos).sub(P.pos).setY(0).normalize().multiplyScalar(36); c.y = e.mode === 'stand' ? 0 : 8; G.mass.burn(e, c, .8); G.audio.play('dash', { pos: e.pos, gain: .6, rate: .95 }); e.fireT = Math.min(e.fireT, .7); if (e.mode === 'stand') e.goalT = Math.min(e.goalT, .8); }
};
/* you stand on the ground, so it comes down and fights on its feet: the last metres are a fall it brakes, and the knees take the landing */
const settle = (e, dt, D) => {
  if (!P.landed || G.orbit.on || D > 75 || e.brn && e.brn.c.y > 4) return e.foot = false; const fl = G.world.floor(e.pos.x, e.pos.z, e.pos.y - 8), h = e.pos.y - 8 - fl;
  if (h > (e.foot ? 1.2 : .25)) { e.foot = false; e.vel.y += (G.clamp(-h * 1.9 - 1.5, -27, -3) - e.vel.y) * (1 - Math.exp(-5 * dt)); return false; }
  if (!e.foot) { const v = Math.max(0, -e.vel.y); e.foot = true; if (v > 3) { e.sv -= 1.4 + v * .1; G.audio.play('land', { pos: e.pos, gain: .9, rate: .95 }); for (let i = 0; i < 8; i++) { const q = i / 8 * 6.28; G.fx.ring(e.pos.x + Math.cos(q) * 3, fl + 1, e.pos.z + Math.sin(q) * 3, Math.cos(q) * 12, Math.sin(q) * 12, fl <= 0); } if (fl <= 0) G.world.crushCar(e.pos.x, e.pos.z, 5); } }
  e.pos.y = fl + 8; e.vel.y = 0; return true; };
/* the fight with swords: in behind its guard, a look at the other blade, a stroke or two with the whole weight in them, and out of reach again */
const BOOK = ['h', 'r', 'h', 'r', 'v', 's'], leave = e => { if (C.duel === e) C.duel = null; e.mel = -1; e.mode = 'hop'; e.perch(); e.goalT = 5; };
B.fence = (e, dt, D) => {
  const to = a.copy(P.pos).sub(e.pos); e.threat = e.mel >= 0 && e.mel < .5 ? 3 : 2; e.rec = Math.max(0, (e.rec || 0) - dt); if (!P.alive || e.lost) return leave(e);
  if (P.mel > .04 && P.mel < .34 && D < 48 && e.mel < 0 && e.sawN !== P.melN) { e.sawN = P.melN; const r = Math.random(); if (r < .24 + e.wit) e.gd = .75; else if (r < .6 && !e.brn && !e.off.pack) { c.copy(to).setY(0).normalize(); c.set(-c.z * e.side * 20 - c.x * 22, 0, c.x * e.side * 20 - c.z * 22); G.mass.burn(e, c, .55); G.audio.play('dash', { pos: e.pos, gain: .5, rate: 1 }); e.rec = .5; } }
  const reach = e.mel >= 0 ? 13 : e.rec > 0 || e.gd > 0 || e.sbr < .9 && D < 60 ? 38 : 15, sp = e.mel >= 0 ? (e.mel < .5 ? 30 : 6) : D > 90 ? 50 : D > 45 ? 38 : 24; /* what it wants: to stand where the blade reaches, no nearer */
  const k = G.clamp((D - reach) * 1.3, -22, sp) / (D || 1), sd = e.rec > 0 ? 9 * e.side : 0, h = Math.hypot(to.x, to.z) || 1; c.set(to.x * k - to.z / h * sd, to.y * k + (D > 70 ? 7 : 0), to.z * k + to.x / h * sd); const q = G.mass.go(e, c.x, c.y, c.z, e.mel >= 0 ? 44 : 30, dt, 6); if (settle(e, dt, D)) q.y = 0; e.push.lerp(c.copy(q).multiplyScalar(1 / 30), 1 - Math.exp(-5 * dt)); e.thr = G.damp(e.thr, e.foot ? Math.hypot(e.vel.x, e.vel.z) > 17 ? .7 : 0 : Math.min(1, .25 + q.length() / 40), 6, dt);
  if (e.mel < 0) { if (e.rec <= 0 && e.gd <= 0 && e.sbr > .9 && D < 27) { e.mel = 0; e.cut = false; if (!e.left) e.left = Math.random() < .5 ? 1 : 0; else e.left--; e.dir = G.pick(BOOK); G.audio.play('talon', { pos: e.pos, gain: 1.2, rate: .75 }); G.hud.alert(G.sword.warn()); } else if (e.goalT < 0 && e.rec <= 0) leave(e); return; }
  const was = e.mel; e.mel += dt / 1.5 * G.sword.pace(e.dir); if (was < .34 && e.mel >= .34) { G.audio.play('brand', { pos: e.pos, gain: 1.1, rate: .8 }); e.sv -= 1; }
  if (e.mel > .44 && !e.cut) { e.cut = true; if (D < 20) { if (P.mel >= 0 && P.mel < .7 && P.cutDir !== 'c') C.clash(e, e.mid().lerp(P.pos, .5)); else { P.hurt(26 * G.diff.dmg * (e.dir === 'v' ? 1.25 : 1), c.copy(P.pos).sub(e.pos).normalize().clone(), 'blade'); G.audio.play('cut', { gain: 1 }); G.hitstop = .08; } } }
  if (e.mel >= .78 && e.left > 0 && D < 30) { e.left--; const o = e.dir; while (e.dir === o) e.dir = G.pick(BOOK); e.mel = .08; e.cut = false; return; } if (e.mel >= 1) { e.mel = -1; e.left = 0; e.rec = R(.8, 1.7) * G.diff.rate; if (Math.random() < .35) e.side *= -1; if (e.goalT < 0 && Math.random() < .7) leave(e); }
};
/* neither a round nor a blade left: it breaks off and gets away if you let it. A machine driven off counts as beaten */
const flee = (e, dt, D) => { if (G.saga.foe === e) return false; if (!e.fl) { e.fl = 1e-3; e.mode = 'hop'; if (C.duel === e) C.duel = null; note('적기 후퇴'); G.audio.play('dash', { pos: e.pos, gain: .9, rate: .8 }); } e.fl += dt; c.copy(e.pos).sub(P.pos).setY(0).normalize(); e.goal.copy(e.pos).addScaledVector(c, 400); e.goal.y = P.pos.y + 90; e.goalT = 9; e.hopT = 0; e.fireT = 9; e.b = null; e.air = false; if (e.fl < 16 && D < 520) return false; e.alive = false; G.stats.kills++; G.stats.score += e.k.score * .5; G.gear?.kill(e); G.stats.last = e.name; e.ribs?.forEach(G.fx.drop); G.scene.remove(e.root); return true; };
/* feet and boosters: slides sideways on the ground, snaps to a new line in the air, never hangs still in front of a gun */
const step = (e, dt, D) => {
  if (e.mel >= 0 || e.stag > .7 || e.brn || e.mode === 'duel') return; e.sdT = (e.sdT ?? R(.5, 1.5)) - dt; if (e.sdT > 0) return; e.sdT = R(2.4, 4.6) * (e.shy ? 1.7 : 1) * (.7 + .3 * G.diff.rate); if (Math.random() < .3) e.side *= -1; if (e.off.pack || e.off.leg && e.mode === 'stand' || D > 420) return;
  if (e.mode === 'stand' && e.b) return; a.copy(P.pos).sub(e.pos).setY(0).normalize(); const u = e.side || 1; c.set(-a.z * u, 0, a.x * u).multiplyScalar(e.mode === 'stand' ? 20 : 26); if (e.mode !== 'stand') { c.y = R(-9, 14); if (D > 210) c.addScaledVector(a, 10); else if (D < 80) c.addScaledVector(a, -14); } G.mass.burn(e, c, e.mode === 'stand' ? .6 : .8); e.thr = 1;
  G.audio.play('dash', { pos: e.pos, gain: .5, rate: 1.12 }); G.fx.flash(e.mid().addScaledVector(c, -.05), 3, [3.4, .9, .35], .1, e.vel); if (e.mode === 'stand') { e.sv -= 1.4; const f = G.world.floor(e.pos.x, e.pos.z, e.pos.y - 8); for (let i = 0; i < 6; i++) G.fx.dust(e.pos.x - c.x * .05, f + 1, e.pos.z - c.z * .05, 4); }
};
const spawn = C.spawn; C.spawn = (kind, p) => {
  const e = spawn(kind, p); if (kind !== 'mang') return e; G.mass.load(e, 4, 2, 2); Object.assign(e, { po: 0, poT: 0, bk: 0, off: {}, lh: {}, brawl: true, side: Math.random() < .5 ? 1 : -1 }); if (!e.role) e.fire = (dt, D) => gun(e, dt, D); else { const f = e.fire; e.fire = (dt, D) => { if (e.off.armR) return gun(e, dt, D); f.call(e, dt, D); }; }
  const mates = G.enemies.filter(q => q.brawl && q !== e); if (!e.role && G.saga.act?.k !== 'guard' && mates.length >= 2 && !mates.some(q => q.lead)) { e.lead = true; e.name = '분대장'; e.max = e.hp *= 1.6; e.root.scale.setScalar(1.07); }
  if (e.lead) { const die = e.die; e.die = () => { die.call(e); let n = 0; for (const q of G.enemies) if (q !== e && q.brawl && q.alive && q.bk <= 0 && q.pos.distanceTo(e.pos) < 500) { broke(q); n++; } if (n) G.hud.alert('분대장 격파. 적 진형 붕괴'); }; }
  if (G.saga.act?.k === 'guard') e.max = e.hp = Math.min(e.hp, 460);
  const up = e.update, hurt = e.hurt; e.update = dt => { e.poT -= dt; if (e.poT < 0) e.po = Math.max(0, e.po - dt * .22); if (e.bk > 0) { e.brn = null; e.sbr = Math.max(0, (e.sbr || 0) - dt); return reel(e, dt); } const D = P.pos.distanceTo(e.pos); if (e.dry && (e.lost || e.off.armL) && flee(e, dt, D)) return; if (P.alive && G.phase === 'fight') { step(e, dt, D); answer(e, dt, D); } const j = G.mass.jets(e, dt); if (j) e.push.lerp(a.copy(e.brn ? e.brn.c : e.push).multiplyScalar(j / 30), .2), e.thr = Math.max(e.thr, j); const out = e.mode === 'duel' || e.gd > 0 || e.dry; e.sbr = e.lost ? 0 : G.clamp((e.sbr || 0) + (out ? dt / .75 : e.mel < 0 ? -dt / .7 : 0), 0, 1); e.gd = Math.max(0, (e.gd || 0) - dt); e.gdk = G.damp(e.gdk || 0, e.gd > 0 && e.mel < 0 ? 1 : 0, 12, dt); up.call(e, dt); };
  e.hurt = (d, at, h, dart) => {
    if (!e.alive) return; const mine = !C.ally, end = e.bk > 0 && P.cutting; if (P.cutting && e.gd > 0 && e.sbr > .7 && e.bk <= 0 && !e.lost) { /* met on its own blade */ b.copy(P.pos).sub(e.pos); if ((-Math.sin(e.yaw) * b.x - Math.cos(e.yaw) * b.z) / (Math.hypot(b.x, b.z) || 1) > .3) { d *= P.cutDir === 'v' || P.cutDir === 'o' ? .4 : .14; e.po += P.cutDir === 'v' || P.cutDir === 'o' ? .5 : .3; e.poT = 1.6; e.gd = .25; e.rec = Math.min(e.rec || 0, .15); const m = at || e.mid(); G.fx.sparks(m, 46, [5, 3.6, 2], 54); G.fx.light(m, 0xffc890, 160, 9); G.audio.play('clash', { pos: e.pos, gain: 1.1 }); note('검으로 막음'); } } if (e.bk > 0) d *= end ? 4 : 1.7; if (mine && B.crit > 0 && !P.cutting) d *= 1.5;
    const sh = e.sh, hp = e.hp; if (end) { d = Math.max(d, e.hp + 1); e.sh = 0; } hurt.call(e, d, at, h, dart); const done = hp - e.hp; if (end && !e.alive) { finish(e); return; } if (!e.alive || done <= 0) { if (sh > 0 && e.sh <= 0) e.po += .6; return; }
    e.po += done / (e.max * (P.cutting ? .3 : .44)); e.poT = 1.4; if (at && mine) { const n = where(e, at); if (n && !e.off[n]) { e.lh[n] = (e.lh[n] || 0) + done * (dart ? .5 : 1); if (e.lh[n] > e.max * LIMB[n][2]) tear(e, n); } } if (e.po >= 1 && e.bk <= 0) broke(e);
  }; return e;
};
const finish = e => { B.n.end++; G.stats.score += 300; G.hitstop = .05; P.kick(1); note('동력로 파괴'); };
/* a boost at the last moment: the shot simply goes by */
B.evade = s => { if (B.cool > 0) return; B.cool = 1.6; B.n.evade++; G.stats.score += 60; };
const ph = P.hurt; P.hurt = (d, dir, type) => { if (P.dashT > .44 && P.alive && (type === 'beam' || type === 'blade' || type === 'missile' && C.nearest < 30) && G.state === 'play') { B.evade(); return; } ph(d, dir, type); };
B.update = dt => { // real seconds
  B.crit = Math.max(0, B.crit - dt); B.cool = Math.max(0, (B.cool || 0) - dt); let n = 0, m = 0; for (const e of G.enemies) if (e.brawl) { m++; if (e.threat === 3) n++; } B.busy = n; B.cap = G.diff.rate < .9 ? 3 : 2; if (m > 5) B.cap++;
  if (P.dashT > .4 && !B.cool) { for (const s of G.shots) if (!s.own && !s.ev && s.p.distanceToSquared(P.pos) < 240) { s.ev = 1; B.evade(); break; } if (!B.cool) for (const q of C.missiles) if (q.p.distanceToSquared(P.pos) < 500) { q.tgt = { p: q.p.clone().addScaledVector(q.v, 3), t: 2 }; B.evade(); break; } }
};
B.scale = dt => { if (B.slow <= 0) return 1; B.slow -= dt; return B.slow > .12 ? .32 : 1 - .68 * Math.max(0, B.slow) / .12; };
})();
