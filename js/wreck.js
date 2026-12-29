// wreck.js : losing pieces. An arm goes with whatever it was holding, a leg leaves the machine leaning on its jets,
// and without its head the glass goes dark, so the pilot opens the chest hatch and fights by eye
(() => {
const T = window.THREE, G = window.G, P = G.player, X = G.models, K = G.cockpit, V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), R = (a, b) => a + Math.random() * (b - a), DARK = [.05, .047, .045];
const W = G.wreck = { eye: 0, nt: 0, off: {} };
const OF = { armR: ['uarmR', 'farmR', 'handR'], armL: ['uarmL', 'farmL', 'handL'], head: ['head'], legL: ['shinL', 'footL'], legR: ['shinR', 'footR'] };
const STUMP = { armR: ['padR', 0, -.4, 0], armL: ['padL', 0, -.4, 0], head: ['chest', 0, 3.4, 0], legL: ['thighL', 0, -3, 0], legR: ['thighR', 0, -3, 0], wing: ['chest', 1.1, 1.8, 1.8] };
/* take pieces off any machine: they fall as one body, with everything hanging on them */
const drop = (rig, key, vel, out) => {
  const g = new T.Group(), q = V(); G.scene.add(g); rig.root.updateMatrixWorld(true); rig.p[OF[key][0]].getWorldPosition(q); g.position.copy(q); g.updateMatrixWorld();
  for (const n of OF[key]) { const o = rig.p[n], c = o.clone(true); c.visible = true; g.add(c); c.matrix.copy(g.matrixWorld).invert().multiply(o.matrixWorld); c.matrix.decompose(c.position, c.quaternion, c.scale); c.traverse(z => { if (z.isObject3D && z.material && z.material.isShaderMaterial) z.visible = false; }); }
  G.fx.shed(g, vel.clone().addScaledVector(out, 16)); const d = G.fx.debris.at(-1); d.t = 9; d.w.multiplyScalar(.55); G.fx.boom(q, .55); G.fx.sparks(q, 60, [5, 3, 1.4], 50); for (let i = 0; i < 6; i++) G.fx.dust(q.x, q.y, q.z, 5, DARK); return g;
};
const hide = (rig, keys) => { for (const k in keys) if (keys[k] && OF[k]) for (const n of OF[k]) if (rig.p[n]) rig.p[n].visible = false; };
W.hide = rig => rig.lost && hide(rig, rig.lost);
const dead = (rig, hosts, v, test) => { for (const f of rig.flames) if (hosts.some(h => rig.p[h] === f.host) && (!test || test(f))) f.off = v; };
/* which hand is left to hold things: 2 the right one, 1 the left one, 0 none */
W.hands = () => W.off.armR ? W.off.armL ? 0 : 1 : 2;
const grip = rig => { const h = W.hands(), l = h === 1; if (!!rig.lefty !== l) { const a = l ? rig.p.handR : rig.p.handL, b = l ? rig.p.handL : rig.p.handR, g = a.getObjectByName('gun'); if (g) a.remove(g); rig.lefty = l; rig.gun = null; rig.gunC = null; rig.gunR = null; b.add(rig.muzzle); G.sword.carry && (rig.stowed = false); G.guns.show(); } };
const NOTE = { armR: '오른팔이 떨어졌습니다. 남은 무장을 왼손으로 옮깁니다', armL: '왼팔이 떨어졌습니다', leg: '다리 파손. 추진기로 균형을 잡습니다', head: '메인 카메라 상실. 해치를 열고 맨눈으로 조종합니다', wing: '추진기 파손. 한쪽 분사가 멈췄습니다' };
const lose = k => {
  const m = P.mech, s = Math.random() < .5 ? 'L' : 'R', right = V(1, 0, 0).applyQuaternion(P.q); W.off[k] = k === 'leg' ? s : true; const Q = G.guns; m.lost ||= {};
  if (k === 'armR' || k === 'armL') { const held = W.hands(), mine = k === 'armR' ? !m.lefty : m.lefty; if (P.saber && mine) { P.saber = false; P.sb = 0; P.mel = -1; G.audio.play('saberOff', { gain: .7 }); } drop(m, k, P.vel, right.multiplyScalar(k === 'armR' ? 1 : -1)); m.lost[k] = true; if (mine) { Q.gone.add(Q.i); P.charge = 0; G.audio.stop('chargeUp'); if (held && !Q.gone.has(1 - Q.i)) { Q.i = 1 - Q.i; Q.sw = Q.rl = 0; } } grip(m); if (k === 'armL' && held) NOTE.armL = G.sword.id === 'none' ? '왼팔이 떨어졌습니다' : '왼팔과 쉴드가 떨어졌습니다'; if (!held) { Q.gone.add(0).add(1); Q.show(); } if (k === 'armL') G.sword.id !== 'none' && (P.shB = 1e6, P.shHp = 0); }
  else if (k === 'leg') { drop(m, 'leg' + s, P.vel, right.multiplyScalar(s === 'R' ? 1 : -1)); m.lost['leg' + s] = true; dead(m, ['shin' + s, 'foot' + s], true); P.sv -= 3; }
  else if (k === 'head') { drop(m, 'head', P.vel, V(0, 1.4, 0)); m.lost.head = true; W.nt = 0; K.gl = 1; G.audio.play('liftFail', { gain: .8 }); }
  else if (k === 'wing') dead(m, ['chest'], true, f => f.position.x > 0);
  P.kick(.8); if (G.state === 'play') G.hud.alert(!W.hands() && k !== 'leg' && k !== 'head' && k !== 'wing' ? '양팔 상실. 미사일과 헤드 발칸으로 싸우세요' : NOTE[k]);
};
const mend = k => {
  const m = P.mech, was = W.off[k]; delete W.off[k]; m.lost ||= {}; if (k === 'leg') { delete m.lost['leg' + was]; dead(m, ['shin' + was, 'foot' + was], false); } else if (k === 'wing') dead(m, ['chest'], false); else delete m.lost[k];
  if (k === 'armR' || k === 'armL') { G.guns.gone.clear(); if (k === 'armL') { P.shB = 0; P.shHp = G.sword.SHIELDS[G.sword.id].hp; } grip(m); G.guns.show(); } if (k === 'head' && W.eye > .1) G.audio.play('hatch', { gain: .8, rate: 1.1 });
};
/* back to a whole machine, whichever one is standing there */
W.reset = () => { for (const k in W.off) mend(k); for (const id in P.rigs) { const r = P.rigs[id]; r.lost = {}; for (const f of r.flames) f.off = false; } W.off = {}; W.open = false; W.eye = 0; W.nt = 0; G.guns.gone.clear(); grip(P.mech); };
/* the pilot may open up at any time: the screens go dark, the leaves part, and the world comes in as it is */
W.toggle = () => { if (P.boot < 4 || !P.alive || G.saga.seq || W.off.head) return; if (!W.open) { if (P.vel.length() * 3.6 > 400) return G.hud.alert('시속 400km 아래에서 해치를 열 수 있습니다'); W.open = true; W.nt = 0; G.av.say(G.orbit.on ? 'Helmet sealed. Hatch open.' : 'Hatch open.', 3); G.audio.play('hatch', { gain: 1 }); if (G.orbit.on) G.audio.play('vent', { gain: .5 }); } else { W.open = false; G.av.say('Hatch closed.', 3); G.audio.play('hatch', { gain: .9, rate: 1.1 }); G.audio.loop('wind', 0); } };
let puff = 0; const q = V(), g = V();
W.update = dt => {
  if (!P.hp) return; if (P.mech !== W.m) { W.m = P.mech; const o = W.off; W.off = {}; P.mech.lost = {}; for (const k in o) W.off[k] = o[k]; if (Object.keys(o).length) W.reset(); }
  for (const k of ['armR', 'armL', 'leg', 'head', 'wing']) { if (P.hp[k] <= 0 && !W.off[k]) lose(k); else if (P.hp[k] > 0 && W.off[k]) mend(k); }
  // main camera out: a moment of noise, dark glass, then daylight as the leaves part
  if (W.off.head) { const o = W.nt; W.nt += dt; if (o < .75 && W.nt >= .75) { G.audio.play('hatch', { gain: 1 }); G.av.say('Main camera lost. Opening hatch.', 4, true); } W.eye = G.smooth(.8, 1.7, W.nt); } else if (W.open) { W.nt += dt; W.eye = G.smooth(.55, 1.7, W.nt); const kh = P.vel.length() * 3.6; if (kh > 420 || !P.alive) { W.toggle(); G.hud.alert('속도가 빨라 해치를 닫습니다'); } } else W.eye = Math.max(0, W.eye - dt / .7);
  W.naked = W.eye > 0 || !!W.off.head || !!W.open; if (W.naked) G.audio.loop('wind', Math.max(.32 * W.eye, G.clamp(P.vel.length() / 120, 0, 1) * W.eye));
  puff -= dt; if (puff < 0) { puff = .07; for (const k in W.off) { const key = k === 'leg' ? 'leg' + W.off[k] : k, s = STUMP[key], o = P.mech.p[s[0]]; if (!o || G.view === 'cockpit' && k === 'head') continue; o.localToWorld(q.set(s[1], s[2], s[3])); if (Math.random() < .5) G.fx.dust(q.x, q.y, q.z, 1.8, DARK); if (Math.random() < .12) { G.fx.sparks(q, 7, [5, 3, 1.4], 18); if (Math.random() < .3) G.audio.play('hullhit', { gain: .12, rate: 1.7 }); } } }
  flap(dt);
};
/* what the outside sees: the hatch leaf swings up from the chest and the pilot is there behind it */
const AT = { arclight: [0, 1.95, -1.62, -.35], nightjar: [0, 2.6, -1.75, -.2], falcon: [0, 2.6, -1.9, -.2], longshore: [0, 2.7, -1.7, -.2], breakwater: [0, 2.6, -2.1, -.2] }; let leaf = null;
const flap = () => { const r = P.mech; if (!W.eye && !leaf) return; if (!leaf) { leaf = new T.Group(); const k = new G.Kit(.4), h = new G.Kit(.4), m = G.mat, f = new T.Group(); k.box(m.black, .92, .82, .1, 0, 0, .02, 0, 0, 0, .05); k.box(m.iron, 1.06, .1, .16, 0, .46, 0, 0, 0, 0, .03); k.box(m.iron, 1.06, .1, .16, 0, -.46, 0, 0, 0, 0, .03); for (const s of [-1, 1]) k.box(m.iron, .1, .9, .16, s * .5, 0, 0, 0, 0, 0, .03);
    k.sph(m.steelg || m.steel, .085, 0, .12, -.05); k.box(m.ash, .2, .24, .12, 0, -.09, -.04, 0, 0, 0, .04); for (const s of [-1, 1]) k.box(m.ash, .06, .06, .2, s * .12, -.08, -.12, 0, 0, 0, .02); h.box(m.milk, .98, .86, .12, 0, -.43, 0, 0, 0, 0, .05); f.add(h.build()); f.position.set(0, .48, -.1); f.name = 'f'; leaf.add(k.build(), f); }
  if (leaf.parent !== r.p.chest) r.p.chest.add(leaf); const a = AT[r.frame] || AT.nightjar; leaf.position.set(a[0], a[1], a[2]); leaf.rotation.x = a[3]; leaf.visible = W.eye > .02 && G.view !== 'cockpit'; leaf.getObjectByName('f').rotation.x = 1.9 * W.eye; };
/* pieces come off a rival too */
W.foe = e => { const r = e.m; if (r && r.p && !e.torn && e.hp < e.max * .45 && e.hp > 0) { e.torn = true; const k = 'armL'; drop(r, k, e.vel, V(0, 1, 0)); (r.lost ||= {})[k] = true; G.audio.play('crash', { pos: e.pos, gain: .9 }); } };
W.foeReset = e => { if (e.m) e.m.lost = {}; e.torn = false; };
/* naked eye: no symbols on the glass, only a sight ring clipped to the hatch frame */
W.sight = (x, w, h, k) => { if (W.eye < .6) return; const cx = w / 2, cy = h / 2; x.save(); x.globalAlpha = .85; x.lineWidth = 2.2 * k; x.strokeStyle = '#0b0e10'; x.beginPath(); x.arc(cx, cy, 30 * k, 0, 7); x.stroke(); x.lineWidth = 1.2 * k; x.strokeStyle = '#e9b25a'; x.beginPath(); x.arc(cx, cy, 30 * k, 0, 7); for (const a of [0, 1, 2, 3]) { const c = Math.cos(a * 1.5708), s = Math.sin(a * 1.5708); x.moveTo(cx + c * 30 * k, cy + s * 30 * k); x.lineTo(cx + c * 12 * k, cy + s * 12 * k); } x.stroke(); x.fillStyle = '#e9b25a'; x.beginPath(); x.arc(cx, cy, 1.8 * k, 0, 7); x.fill(); x.restore(); };
})();
