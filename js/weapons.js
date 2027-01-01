// weapons.js : the main guns. What each one fires, how it looks in the hand, and the hands-on business of switching and reloading
(() => {
const T = window.THREE, G = window.G, X = G.models, PI2 = Math.PI / 2, V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), R = (a, b) => a + Math.random() * (b - a);
const BLUE = [1.5, 2.6, 3.8], HOT = [4.2, 2.3, .7], VIO = [3.0, 1.6, 4.4], GREEN = [1.1, 3.8, 1.9];
/* dt seconds between rounds, v speed, sp spread, mag rounds, rl reload seconds, boom blast radius, fall gravity, home how strongly it curves in */
const W = G.WEAPONS = {
  beam:    { name: '빔 라이플', kind: 'beam', price: 0, text: '굵은 빔을 한 발씩 쏜다. 거리와 위력이 고르다.', dmg: 64, dt: .44, v: 1350, life: 1, w: .95, len: 44, c: BLUE, sp: 0, n: 1, rec: 1.7, mag: 16, rl: 1.9, snd: 'beamH', muz: -8.2, bars: [6, 5, 7] },
  rifle:   { name: '90mm 돌격소총', kind: 'shell', price: 0, text: '실탄을 연사한다. 근거리와 중거리에서 다루기 쉽다.', dmg: 15, dt: .095, v: 1050, life: .85, w: .2, len: 9, c: HOT, sp: .007, n: 1, rec: .75, mag: 45, rl: 2, snd: 'gun90', muz: -6.9, fall: 8, bars: [5, 8, 5] },
  carbine: { name: '속사 빔 카빈', kind: 'beam', price: 2500, text: '가볍고 빠른 빔을 쏟아낸다. 움직이며 쏘기 좋다.', dmg: 25, dt: .15, v: 1200, life: .9, w: .42, len: 20, c: GREEN, sp: .004, n: 1, rec: .8, mag: 36, rl: 1.6, snd: 'bolt', rate: 1.15, muz: -5.9, bars: [4, 8, 6] },
  shotgun: { name: '4연장 산탄포', kind: 'shell', price: 4000, text: '가까울수록 강하다. 드론 무리와 근접전에 좋다.', dmg: 17, dt: .72, v: 820, life: .34, w: .24, len: 8, c: HOT, sp: .05, n: 11, rec: 2.5, mag: 8, rl: 2.4, snd: 'shotg', muz: -5.2, bars: [9, 3, 2] },
  gatling: { name: '6연장 개틀링', kind: 'shell', price: 6000, text: '총열이 돌기 시작하면 탄막을 만든다. 들고 있으면 느려진다.', dmg: 10, dt: .042, v: 1000, life: .7, w: .17, len: 9, c: HOT, sp: .017, n: 1, rec: .5, mag: 260, rl: 3.6, snd: 'gat', muz: -7.2, spin: .75, heavy: .84, bars: [4, 10, 4] },
  bazooka: { name: '360mm 바주카', kind: 'rocket', price: 7000, text: '로켓탄이 넓게 폭발한다. 땅에 선 검투기에게 강하다.', dmg: 230, dt: 1.25, v: 330, life: 3.4, w: .5, len: 4.5, c: [3, 1.6, .6], sp: 0, n: 1, rec: 3.2, mag: 5, rl: 3, snd: 'rocketG', muz: -6.6, boom: 24, heavy: .92, bars: [9, 2, 5] },
  rail:    { name: '전자기 레일건', kind: 'rail', price: 9000, text: '쏘는 순간 닿는다. Q를 누르면 조준경처럼 확대된다.', dmg: 250, dt: 1.45, v: 4200, life: .4, w: .34, len: 130, c: [2.4, 3.2, 4.6], sp: 0, n: 1, rec: 3.6, mag: 6, rl: 2.8, snd: 'railG', muz: -11.4, zoom: 26, heavy: .94, bars: [10, 1, 10] },
  plasma:  { name: '플라스마 캐논', kind: 'orb', price: 12000, text: '느리게 날아가는 플라스마 덩어리. 적을 따라 휘고 크게 터진다.', dmg: 170, dt: .8, v: 250, life: 3.6, w: 1.9, len: 3.8, c: VIO, sp: 0, n: 1, rec: 2.4, mag: 7, rl: 2.6, snd: 'plasmaG', muz: -6.8, boom: 18, home: 1.5, bars: [8, 3, 5] }
};
/* spare magazines on the racks. When they are gone the gun is only weight, until somebody brings more */
const PK = { beam: 5, rifle: 6, carbine: 5, shotgun: 6, gatling: 2, bazooka: 3, rail: 4, plasma: 4 }; for (const k in W) { W[k].id = k; W[k].pk = PK[k]; }

/* ---------- shapes. Barrel along -z, grip at the origin ---------- */
const grip = A => A.b('D', [[-.2, .2, .13], [.24, .2, .13], [.36, -.72, .12], [.02, -.78, .12]], { det: 0 }).b('I', [[-.45, .1, .05], [-.45, .16, .05], [-.95, .16, .05], [-.95, -.3, .05], [-.5, -.34, .05], [-.5, -.28, .05]], { det: 0, b: .01 });
const M = window.SKINS.arms, cache = {}, build = (id, P) => { const g = new T.Group(), K = X.skin; g.add(K.piece('arms', id)); if (id === 'gatling') { const s = new T.Group(); s.name = 'spin'; s.position.y = M.spin; s.add(K.piece('arms', 'gatspin')); g.add(s); } if (id === 'bazooka') { const k = new G.Kit(.34); grip(X.forge.bench(k, P, 1)); g.add(k.build()); } return g; };
for (const k in W) W[k].muz = M.muz[k][1] - .1;
/* put a gun in a rig's right hand */
X.wield = (rig, id) => { const fid = rig.frame, h = rig.lefty ? rig.p.handL : rig.p.handR; if (rig.gun === id) return; const old = h.getObjectByName('gun'); if (old) h.remove(old); const g = (cache[fid + id] ||= build(id, { W: G.mat.steelg, S: G.mat.gold, L: G.mat.cyan, ...X.palettes[fid] })).clone(true); g.name = 'gun'; h.add(g); rig.gun = id; rig.spin = g.getObjectByName('spin'); rig.muzzle.position.set(0, M.muz[id][0], W[id].muz); };

/* ---------- carrying two ---------- */
const P = () => G.player, Q = G.guns = { ids: ['beam', 'rifle'], i: 0, am: [], rl: 0, sw: 0, t: 0, spin: 0, hum: 0, gone: new Set() };
Q.cur = () => W[Q.ids[Q.i]]; Q.mag = w => Math.round(w.mag * (1 + .12 * (P().upMag || 0))); Q.left = () => Q.am[Q.i]; Q.res = []; Q.room = w => Q.mag(w) * (w.pk || 5); Q.dry = n => Q.am[n] <= 0 && !(Q.res[n] > 0); Q.CELLS = 6; Q.cells = 6; Q.darts = 24; let quiet = 0, feed = 0, noT = -9;
Q.fit = (a, b) => { Q.ids = [W[a] ? a : 'beam', W[b] && b !== a ? b : a === 'rifle' ? 'beam' : 'rifle']; Q.i = 0; Q.fill(); show(); };
Q.fill = () => { Q.am = Q.ids.map(k => Q.mag(W[k])); Q.res = Q.ids.map(k => Q.room(W[k])); Q.cells = Q.CELLS; Q.darts = (P()?.F?.darts || 12) * 2; Q.rl = Q.sw = Q.t = 0; Q.next = null; };
const show = Q.show = () => { const m = P().mech; if (m) { X.wield(m, Q.ids[Q.i]); const g = (m.lefty ? m.p.handL : m.p.handR).getObjectByName('gun'); if (g) g.visible = !Q.gone.has(Q.i); } G.gear?.paint?.(); };
Q.pick = n => { const p = P(); if (p.boot < 4 || G.duel.only() || !p.alive) return; if (Q.gone.has(n)) return G.hud.alert('팔과 함께 잃어버린 무장입니다'); if (p.saber) { G.sword.draw(false); if (n !== Q.i && !Q.sw) { Q.i = n; Q.rl = 0; show(); G.audio.play('swap', { gain: .6 }); } return; } if (n === Q.i && !Q.sw) return Q.reload(); if (Q.sw) return; Q.next = n; Q.sw = .56; Q.rl = 0; G.audio.play('swap', { gain: .8 }); };
Q.reload = () => { const w = Q.cur(); if (Q.gone.has(Q.i) || Q.rl > 0 || Q.sw || Q.am[Q.i] >= Q.mag(w)) return; if (!(Q.res[Q.i] > 0)) { if (Q.am[Q.i] <= 0) Q.spent(); return; } Q.rl = w.rl / (1 + .1 * (P().upMag || 0)); G.audio.play('reload', { gain: .8, rate: 2 / Q.rl }); };
/* nothing left in this one: the other gun if it still has something, and after that there is only the sword */
Q.spent = () => { const p = P(), o = 1 - Q.i; if (G.time - noT < 1.2) return; noT = G.time; if (Q.ids[o] && !Q.gone.has(o) && !Q.dry(o)) { Q.pick(o); G.hud.alert('탄약 소진. 다른 무장으로 교체'); } else if (!p.saber && G.wreck.hands()) { G.sword.draw(true); G.hud.alert('탄약 소진. 광선검 전환'); G.hud.radio?.('최지우 중위', '남은 탄이 없어요! 검으로 싸우거나 보급을 요청하세요!', 4); } else G.hud.alert('탄약 소진. 보급이 필요합니다'); };
/* away from the fight the reactor fills the empty packs again, one after the other */
Q.charge = dt => { const p = P(); quiet = G.enemies.some(e => e.alive) ? 0 : quiet + dt; if (quiet < 7 || (feed -= dt) > 0) return; feed = 4; for (let n = 0; n < Q.ids.length; n++) { const w = W[Q.ids[n]]; if (w) Q.res[n] = Math.min(Q.room(w), (Q.res[n] || 0) + Q.mag(w)); } Q.cells = Math.min(Q.CELLS, Q.cells + 1); Q.darts = Math.min(p.F.darts * 2, Q.darts + 4); };
/* c: { on, fire, mz, pt, spread, aim } worked out by the machine's own arms step */
Q.update = (dt, c) => {
  const p = P(), w = Q.cur(), i = p.inp; Q.t -= dt; Q.charge(dt);
  if (Q.sw > 0) { const o = Q.sw; Q.sw -= dt; if (o > .28 && Q.sw <= .28) { Q.i = Q.next; show(); } if (Q.sw <= 0) { Q.sw = 0; if (!Q.am[Q.i]) Q.reload(); } }
  if (Q.rl > 0 && (Q.rl -= dt * (G.desk.power === 2 ? 1.4 : 1)) <= 0) { Q.rl = 0; { const n = Math.min(Q.mag(Q.cur()) - Q.am[Q.i], Q.res[Q.i]); Q.am[Q.i] += n; Q.res[Q.i] -= n; } G.audio.play('ready', { gain: .5, rate: 1.3 }); }
  const can = c.on && !Q.gone.has(Q.i) && !Q.sw && Q.rl <= 0 && p.charge < .05, want = can && c.fire; if (w.spin) { Q.spin = G.clamp(Q.spin + (want ? dt / w.spin : -dt / 1.1), 0, 1); if (want && Q.spin < .2 && !Q.hum) { Q.hum = 1; G.audio.play('spinUp', { gain: .7 }); } if (!want) Q.hum = 0; } else Q.spin = 0;
  if (p.mech.spin) p.mech.spin.rotation.z += Q.spin * 34 * dt;
  if (!want || p.lower > .35 || w.spin && Q.spin < .95) return; if (Q.am[Q.i] <= 0) return Q.reload(); if (Q.t > 0) return;
  Q.t = w.dt; const n = Q.am[Q.i]--; quiet = 0; p.recoil = Math.max(p.recoil, w.rec); const d = c.pt.clone().sub(c.mz).normalize(), sp = (c.spread + w.sp) * (1 - .55 * (G.weight.kneel || 0)), k = p.gk || 1, col = p.beamC && w.kind === 'beam' ? p.beamC : w.c;
  for (let j = 0; j < w.n; j++) { const v = d.clone(); v.x += R(-sp, sp); v.y += R(-sp, sp); v.z += R(-sp, sp); G.combat.bolt({ p: c.mz.clone(), v: v.normalize().multiplyScalar(w.v), own: true, dmg: w.dmg * k, w: w.w, len: w.len, c: col, life: w.life, kind: w.kind, boom: w.boom, fall: w.fall, home: w.home ? p.target : null, turn: w.home, t: 0 }); }
  G.heft.kick(d, w.rec); G.stats.shots += w.n; const big = w.rec, f = w.kind === 'beam' || w.kind === 'orb' ? col.map(q => q * 1.1) : [5, 3, 1.1]; G.fx.flash(c.mz, .9 + big * .5, f, .05, p.vel); G.fx.muzzle(c.mz, d, w.kind, Math.min(big, 2.6) * (G.view === 'cockpit' ? .75 : 1), p.vel); G.fx.light(c.mz, w.kind === 'beam' ? 0xb0d4ff : w.kind === 'orb' ? 0xc9a0ff : 0xffb870, 120 + 90 * big, 18);
  if (w.kind === 'shell') G.fx.fire.add({ x: c.mz.x - d.x * 5, y: c.mz.y - d.y * 5 + .4, z: c.mz.z - d.z * 5, vx: p.vel.x + d.z * -14 + R(-3, 3), vy: p.vel.y + R(8, 13), vz: p.vel.z + d.x * 14 + R(-3, 3), g: -40, life: .7, s0: .16, s1: .12, a: 1, c: [1.5, .9, .3] });
  if (w.kind === 'rail') { G.fx.beam(2, c.mz, c.pt, .32, [1.4, 2.2, 4], .9); for (let j = 0; j < 14; j++) { const q = c.mz.clone().addScaledVector(d, j * 9); G.fx.fire.add({ x: q.x, y: q.y, z: q.z, vx: R(-3, 3), vy: R(-3, 3), vz: R(-3, 3), life: R(.2, .55), s0: .5, s1: 1.7, a: .5, c: [.7, 1.2, 2.4] }); } }
  if (w.kind === 'rocket') { const b = c.mz.clone().addScaledVector(d, -9); for (let j = 0; j < 7; j++) G.fx.dust(b.x + R(-1, 1), b.y + R(-1, 1), b.z + R(-1, 1), 4, [.2, .19, .18]); }
  p.kick(.1 * big); p.sv -= Math.max(0, big - 1) * .8; p.yr -= .08 * big; if ((big > 1.6 || G.orbit.on) && !p.landed) p.vel.addScaledVector(d, -(G.orbit.on ? big > 1.6 ? 4 : 1.1 : 2.6) * big); G.audio.play(w.snd, { gain: .78, rate: (w.rate || 1) * R(.95, 1.05) }); if (big > 2) G.audio.play('dash', { gain: .3, rate: .7 });
  if (n <= 1) { if (Q.res[Q.i] > 0) G.av?.say('Reloading.', 9); Q.reload(); }
};
Q.busy = () => Q.sw > 0 || Q.rl > 0; Q.label = n => { const w = W[Q.ids[n]]; return { w: Q.gone.has(n) ? { ...w, name: '무장 상실' } : w, n: Q.gone.has(n) ? 0 : Q.am[n], res: Q.gone.has(n) ? 0 : Math.max(0, Q.res[n] || 0), rl: n === Q.i && Q.rl > 0 ? 1 - Q.rl / w.rl : 0, on: n === (Q.sw && Q.next !== null ? Q.next : Q.i) }; };
})();
