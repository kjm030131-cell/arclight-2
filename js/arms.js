// arms.js : close-in gun (shoots missiles down by itself, or strafes on command) and one optional store carried on the hip, with weight and rounds
(() => {
const T = window.THREE, G = window.G, P = G.player, C = G.combat, Z = G.arms = { smoke: [], shells: [], hook: null, pd: 0, pdT: 0, optT: 0, n: 0, id: 'none' }, V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), a = V(), b = V(), R = (p, q) => p + Math.random() * (q - p);
const PD = 400, RELOAD = 5;
Z.OPT = {
  none: { name: '없음', w: 0, n: 0, text: '가장 가볍습니다.' },
  smoke: { name: '연막', code: 'SEAFRET', w: .03, n: 3, cd: 5, text: '연막 속에서는 적의 조준과 유도탄이 풀립니다. 3회.' },
  gaff: { name: '와이어 앵커', code: 'GAFF', w: .06, n: 5, cd: 2.4, text: '적에게 박아 앞으로 끌어당기고 잠시 멈추게 합니다. 5발.' },
  mortar: { name: '유탄포', code: 'BREAKER', w: .09, n: 6, cd: 1.5, text: '포물선으로 날아가 넓게 터집니다. 6발.' },
  siege: { name: '중포', code: 'LEVEE', w: .15, n: 4, cd: 3.2, text: '한 발로 검투기를 무너뜨립니다. 무겁고 반동이 큽니다. 4발.' }
};
const model = id => {
  const m = G.mat, k = new G.Kit(.4); if (id === 'smoke') { k.box(m.ash, .5, 1.1, 1.0, 0, 0, 0, 0, 0, 0, .08); for (let i = 0; i < 6; i++) k.cyl(m.dark, .13, .13, .5, .02, .35 - (i / 2 | 0) * .35, -.22 + i % 2 * .44, 0, 0, Math.PI / 2 - .3, 12, true); }
  if (id === 'gaff') { k.box(m.ink, .5, .6, 2.6, 0, 0, 0, 0, 0, 0, .08); k.cyl(m.dark, .42, .42, .34, .1, -.1, .8, 0, 0, Math.PI / 2, 18); k.cyl(m.steel, .07, .09, 2.2, 0, .05, -1.8, Math.PI / 2, 0, 0, 10); for (const s of [-1, 1]) k.beam(m.brass, [0, .05, -2.95], [s * .3, .05, -2.4], .07, .1); }
  if (id === 'mortar') { k.cyl(m.dark, .5, .5, .8, 0, 0, .5, Math.PI / 2, 0, 0, 18); k.box(m.ash, .6, .7, 1.4, 0, .1, .1, 0, 0, 0, .1); k.cyl(m.iron, .26, .26, 1.5, 0, .1, -1.2, Math.PI / 2 + .1, 0, 0, 16, true); k.cyl(m.brass, .3, .3, .14, 0, .17, -1.9, Math.PI / 2 + .1, 0, 0, 16, true); }
  if (id === 'siege') { k.box(m.ink, .8, .95, 2.4, 0, 0, .6, 0, 0, 0, .12); k.cyl(m.iron, .3, .36, 4.2, 0, .05, -2.5, Math.PI / 2, 0, 0, 18); k.box(m.dark, .85, .7, .9, 0, .05, -4.7, 0, 0, 0, .1); k.box(m.brass, .88, .08, .5, 0, .05, -4.7, 0, 0, 0, .02); k.cyl(m.dark, .34, .34, 1.2, .5, -.3, .7, Math.PI / 2, 0, 0, 14); }
  return k.build();
};
/* head guns: a slim twin-barrel housing on each temple, one pair for every frame */
const HEAD = { arclight: [.69, .72, -.24], nightjar: [.45, -.05, -.1], falcon: [.63, .0, -.1], longshore: [.5, -.1, -.1], breakwater: [.52, .0, -.22] };
const vulcan = () => {
  const h = P.mech.p.head, at = HEAD[raw.id] || HEAD.arclight; if (h.getObjectByName('vulcan')) return; const m = G.mat, k = new G.Kit(.4);
  for (const s of [-1, 1]) { const x = s * at[0], y = at[1], z = at[2]; k.box(m.dark, .17, .3, .62, x, y, z + .06, 0, 0, 0, .04); k.box(m.ash, .19, .1, .4, x + s * .015, y + .13, z + .1, 0, 0, 0, .03); for (const e of [-1, 1]) { k.cyl(m.iron, .038, .044, .5, x, y + e * .07 - .02, z - .4, Math.PI / 2, 0, 0, 12, true); k.cyl(m.steel, .052, .052, .07, x, y + e * .07 - .02, z - .62, Math.PI / 2, 0, 0, 12, true); } }
  const g = k.build(); g.name = 'vulcan'; h.add(g);
};
const cache = {}, set = P.setFrame; let raw;
P.setFrame = id => { set(id); raw = P.F; vulcan(); Z.fit(Z.id); };
if (P.mech && P.F) { raw = P.F; vulcan(); }
Z.fit = id => {
  const o = Z.OPT[Z.id = Z.OPT[id] ? id : 'none'], q = 1 - o.w - (G.sword ? G.sword.SHIELDS[G.sword.id].w : 0); raw = raw || P.F; P.F = { ...raw, wk: raw.wk * q, sl: raw.sl * q, jp: raw.jp * q, ac: raw.ac * q, ld: raw.ld * (1 + o.w) };
  for (const f in P.rigs) { const h = P.rigs[f].p.pelvis, old = h.getObjectByName('store'); if (old) h.remove(old); }
  if (o.n) { const g = cache[id] || (cache[id] = model(id)); g.name = 'store'; g.position.set(-2.1, -.3, .35); g.rotation.set(.12, .08, 0); P.mech.p.pelvis.add(g); }
  Z.refill(true);
};
Z.refill = all => { Z.n = Z.OPT[Z.id].n; Z.pd = PD; Z.pdR = 0; Z.pdUse = 0; if (all) { Z.optT = Z.pdT = 0; } };
Z.clear = () => { Z.smoke.length = Z.shells.length = 0; Z.hook = null; };
const reset = P.reset; P.reset = () => { reset(); Z.clear(); Z.refill(true); P.inp.opt = false; };
const port = i => { const l = HEAD[raw.id] || HEAD.arclight, h = P.mech.p.head, s = i % 2 ? 1 : -1; h.updateWorldMatrix(true, false); return V(s * l[0], l[1], l[2] - .75).applyMatrix4(h.matrixWorld).addScaledVector(P.vel, .016); };
const blast = (p, rad, dmg) => { G.fx.boom(p, 1.1); G.audio.play('boom', { pos: p, gain: 1.1, rate: .85 }); for (const e of [...G.enemies]) { const D = e.mid().distanceTo(p) - e.radius; if (D < rad) e.hurt(dmg * (1 - Math.max(0, D) / rad * .6), p.clone(), null); } const w = G.world.at(p.x, p.z, 4); if (w && p.y < w.top + 6) G.world.damageBuilding(w, dmg * 2); };
const eyeAim = () => { const d = G.camera.getWorldDirection(V()), e = G.camera.position, h = C.rayEnemies(e, d, 900), w = G.world.ray(e, d, 900, 4); return { d, e, h: h && (!w || h.t < w.t) ? h : null, t: Math.max(30, Math.min(h ? h.t : 900, w ? w.t : 900)) }; };
function gun(dt) {
  Z.pdUse = Math.max(0, Z.pdUse - dt); if (Z.pd <= 0) { Z.pdUse = 1; if ((Z.pdR += dt) < RELOAD) return; Z.pd = PD; Z.pdR = 0; G.audio.play('switch', { gain: .5 }); } if ((Z.pdT -= dt) > 0) return; let to = null, best = 150; if (G.desk.pd) for (const m of C.missiles) if (!m.tgt && m.t > .4) { const D = m.p.distanceTo(P.pos); if (D < best) { best = D; to = m.p.clone().addScaledVector(m.v, D / 900); } }
  const man = P.inp.ciws; if (!to && !man) return; Z.pdT = .04; Z.pd--; Z.pdUse = 1.2; const s = port(Z.pd); if (!to) { const q = eyeAim(), l = P.target && P.lead && P.lead.clone().sub(q.e).normalize(); to = q.e.clone().addScaledVector(l && l.angleTo(q.d) < .09 ? l : q.d, q.t); }
  const v = to.sub(s).normalize(), fp = G.view === 'cockpit'; if (fp) s.addScaledVector(v, 16).add(b.set(Z.pd % 2 ? 1.5 : -1.5, -1.6, 0).applyQuaternion(P.q)); v.x += R(-.012, .012); v.y += R(-.012, .012); v.z += R(-.012, .012); C.bolt({ p: s, v: v.multiplyScalar(900), own: true, pd: true, dmg: 7, w: fp ? .1 : .15, len: 13, c: [3, 1.7, .5], life: .28 }); G.fx.flash(s, fp ? .45 : .9, [3, 1.8, .7], .04, P.vel); G.audio.play('pd', { gain: .42, rate: R(.94, 1.06) });
}
function store() {
  const o = Z.OPT[Z.id]; if (Z.optT > 0 || !o.n) return; if (Z.n <= 0) { G.hud.alert(`${o.name} 탄약 없음`); return; }
  const q = eyeAim(), s = V(-3.2, -.4, -3.4).applyQuaternion(P.q).add(P.pos), to = q.e.clone().addScaledVector(q.d, q.t), v = to.clone().sub(s).normalize();
  if (Z.id === 'gaff') { const e = q.h ? q.h.e : P.target; if (!e || e.pos.distanceTo(P.pos) > 230) { G.hud.alert('와이어 앵커: 거리가 멀다'); return; } Z.hook = { e, t: 0, L: 0 }; G.audio.play('gaff', { gain: .9 }); P.kick(.2); }
  if (Z.id === 'smoke') { Z.smoke.push({ p: P.pos.clone(), t: 8 }); for (let i = 0; i < 26; i++) { const n = i / 26 * 6.28, r = R(17, 34); G.fx.dust(P.pos.x + Math.cos(n) * r, P.pos.y + R(-6, 9), P.pos.z + Math.sin(n) * r, 13, [.17, .18, .19]); } for (const m of C.missiles) if (!m.tgt) m.tgt = { p: P.pos.clone().add(a.set(R(-60, 60), 30, R(-60, 60))), t: 5 }; G.audio.play('flare', { gain: .9, rate: .6 }); }
  if (Z.id === 'mortar') { const D = to.distanceTo(s), sp = 150, t = Math.min(D / sp, 2.6), vel = to.clone().sub(s).divideScalar(t || 1); vel.y += 15 * t; Z.shells.push({ p: s, v: vel, t: 0 }); G.fx.flash(s, 3, [3, 2, 1], .1, P.vel); G.audio.play('lance', { gain: .7, rate: 1.5 }); P.kick(.3); }
  if (Z.id === 'siege') { C.bolt({ p: s, v: v.clone().multiplyScalar(1300), own: true, dmg: 430, w: 1.1, len: 40, c: [4, 2.6, 1.2], life: .9 }); P.vel.addScaledVector(v, -26); P.stun = Math.max(P.stun, .25); P.sv -= 3; P.kick(.8); G.fx.flash(s, 8, [5, 3.4, 1.8], .12, P.vel); G.audio.play('lance', { gain: 1.1, rate: .55 }); }
  Z.n--; Z.optT = o.cd; if (Z.id !== 'smoke') G.stats.shots++;
}
Z.update = dt => {
  Z.optT -= dt; const on = P.alive && P.boot >= 4; if (on) { gun(dt); if (P.inp.opt) store(); } P.inp.opt = false;
  for (let i = Z.smoke.length - 1; i >= 0; i--) { const s = Z.smoke[i]; if ((s.t -= dt) < 0) { Z.smoke.splice(i, 1); continue; } if (Math.random() < dt * 9) { const n = R(0, 6.28), r = R(18, 36); G.fx.dust(s.p.x + Math.cos(n) * r, s.p.y + R(-6, 8), s.p.z + Math.sin(n) * r, 13, [.17, .18, .19]); } if (P.pos.distanceTo(s.p) < 36) for (const e of G.enemies) if (e.pos.distanceTo(P.pos) > 45) { e.fireT = Math.max(e.fireT, .9); e.burst = 0; } }
  for (let i = Z.shells.length - 1; i >= 0; i--) { const s = Z.shells[i]; s.t += dt; s.v.y -= 30 * dt; const L = s.v.length(), d = a.copy(s.v).divideScalar(L), e = C.rayEnemies(s.p, d, L * dt + 3), w = G.world.ray(s.p, d, L * dt, 4); s.p.addScaledVector(s.v, dt); G.fx.flash(s.p, 1.1, [2.4, 1.3, .5], .06); if (Math.random() < dt * 40) G.fx.dust(s.p.x, s.p.y, s.p.z, 1.6, [.2, .19, .18]); if (e || w || s.t > 6 || s.p.y < 0) { blast(s.p.clone(), 26, 150); Z.shells.splice(i, 1); } }
  const h = Z.hook; if (h) { h.t += dt; const s = V(-3.2, -.4, -3.4).applyQuaternion(P.q).add(P.pos), m = h.e.mid(), D = m.distanceTo(s); if (!h.e.alive || h.t > 1.9 || !P.alive) Z.hook = null; else { h.L = Math.min(D, h.L + 420 * dt); const tip = s.clone().lerp(m, h.L / D); G.fx.beam(5, s, tip, .09, [.5, .42, .3], .3);
    if (h.L >= D) { if (!h.on) { h.on = true; h.e.hurt(60, m, null); G.fx.sparks(m, 30, [5, 3, 1.4], 40); G.audio.play('clang', { pos: m, gain: 1.1 }); G.hud.alert('와이어 앵커 명중'); } h.e.stag = 1; h.e.burst = 0; h.e.mel = -1; h.e.fireT = Math.max(h.e.fireT, 1.2); if (h.e.kind !== 'jang' && D > 24) { b.copy(s).sub(m).normalize(); h.e.pos.addScaledVector(b, 78 * dt); h.e.pos.y += 9 * dt; h.e.vel.copy(b).multiplyScalar(30); h.e.goal.copy(P.pos); h.e.b = null; } if (h.e.mode === 'stand') { h.e.mode = 'hop'; h.e.hopT = 0; } } } }
};
Z.label = () => { const o = Z.OPT[Z.id]; return o.n ? `${o.name} ${Z.n}` : ''; };
})();
