// wreck.js : losing pieces. An arm goes with whatever it was holding, a leg leaves the machine leaning on its jets,
// and without its head the glass goes dark, so the pilot opens the chest hatch and fights by eye
(() => {
const T = window.THREE, G = window.G, P = G.player, X = G.models, K = G.cockpit, V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), R = (a, b) => a + Math.random() * (b - a), DARK = [.05, .047, .045];
const W = G.wreck = { eye: 0, m: 0, nt: 0, off: {} };
const OF = { armR: ['uarmR', 'farmR', 'handR'], armL: ['uarmL', 'farmL', 'handL'], head: ['head'], legL: ['shinL', 'footL'], legR: ['shinR', 'footR'] };
const STUMP = { armR: ['padR', 0, -.4, 0], armL: ['padL', 0, -.4, 0], head: ['chest', 0, 3.4, 0], legL: ['thighL', 0, -3, 0], legR: ['thighR', 0, -3, 0], wing: ['chest', 1.1, 1.8, 1.8] };
/* take pieces off any machine: they fall as one body, with everything hanging on them */
const drop = (rig, key, vel, out) => {
  const g = new T.Group(), q = V(); G.scene.add(g); rig.root.updateMatrixWorld(true); rig.p[OF[key][0]].getWorldPosition(q); g.position.copy(q); g.updateMatrixWorld();
  for (const n of OF[key]) { const o = rig.p[n], c = o.clone(true); c.visible = true; g.add(c); c.matrix.copy(g.matrixWorld).invert().multiply(o.matrixWorld); c.matrix.decompose(c.position, c.quaternion, c.scale); c.traverse(z => { if (z.isObject3D && z.material && z.material.isShaderMaterial) z.visible = false; }); }
  G.wounds?.torn(rig, key, g); G.fx.shed(g, vel.clone().addScaledVector(out, 16)); const d = G.fx.debris.at(-1); d.t = 9; d.w.multiplyScalar(.55); G.fx.boom(q, .55); G.fx.sparks(q, 60, [5, 3, 1.4], 50); for (let i = 0; i < 6; i++) G.fx.dust(q.x, q.y, q.z, 5, DARK); return g;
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
  const m = P.mech, was = W.off[k]; delete W.off[k]; m.lost ||= {}; G.wounds?.healed(m, k === 'leg' ? 'leg' + was : k); if (k === 'leg') { delete m.lost['leg' + was]; dead(m, ['shin' + was, 'foot' + was], false); } else if (k === 'wing') dead(m, ['chest'], false); else delete m.lost[k];
  if (k === 'armR' || k === 'armL') { G.guns.gone.clear(); if (k === 'armL') { P.shB = 0; P.shHp = G.sword.SHIELDS[G.sword.id].hp; } grip(m); G.guns.show(); } if (k === 'head' && W.eye > .1) G.audio.play('hatch', { gain: .8, rate: 1.1 });
};
/* back to a whole machine, whichever one is standing there */
W.reset = () => { for (const k in W.off) mend(k); for (const id in P.rigs) { const r = P.rigs[id]; r.lost = {}; for (const f of r.flames) f.off = false; } W.off = {}; W.open = false; W.eye = W.m = 0; W.nt = 0; G.hatch.reset(); G.guns.gone.clear(); grip(P.mech); };
/* the pilot may open up at any time: the screens go dark, the leaves part, and the world comes in as it is */
W.toggle = () => { if (P.boot < 4 || !P.alive || G.saga.seq || W.off.head) return; if (!W.open) { if (P.vel.length() * 3.6 > 400) return G.hud.alert('시속 400km 아래에서 해치를 열 수 있습니다'); W.open = true; W.nt = 0; G.av.say(G.orbit.on ? 'Helmet sealed. Opening hatch.' : 'Opening hatch.', 3); } else { W.open = false; G.av.say('Closing hatch.', 3); G.audio.loop('wind', 0); } };
let puff = 0; const q = V(), g = V();
W.update = dt => {
  if (!P.hp) return; if (P.mech !== W.rig) { W.rig = P.mech; const o = W.off; W.off = {}; P.mech.lost = {}; for (const k in o) W.off[k] = o[k]; if (Object.keys(o).length) W.reset(); }
  for (const k of ['armR', 'armL', 'leg', 'head', 'wing']) { if (P.hp[k] <= 0 && !W.off[k]) lose(k); else if (P.hp[k] > 0 && W.off[k]) mend(k); }
  // main camera out: a moment of noise, dark glass, then daylight as the leaves part
  if (W.off.head) { const o = W.nt; W.nt += dt; if (o < .5 && W.nt >= .5) G.av.say('Main camera lost. Opening hatch.', 4, true); if (W.nt > .4) W.m = Math.min(1, W.m + dt / 1.9); } else if (W.open) { W.nt += dt; W.m = Math.min(1, W.m + dt / 3.4); const kh = P.vel.length() * 3.6; if (kh > 420 || !P.alive) { W.toggle(); G.hud.alert('속도가 빨라 해치를 닫습니다'); } } else W.m = Math.max(0, W.m - dt / 2.9);
  W.eye = G.hatch.eye(W.m); W.naked = W.m > 0 || !!W.off.head || !!W.open; if (W.naked) G.audio.loop('wind', Math.max(.32 * W.eye, G.clamp(P.vel.length() / 120, 0, 1) * W.eye));
  puff -= dt; if (puff < 0) { puff = .07; for (const k in W.off) { const key = k === 'leg' ? 'leg' + W.off[k] : k, s = STUMP[key], o = P.mech.p[s[0]]; if (!o || G.view === 'cockpit' && k === 'head') continue; o.localToWorld(q.set(s[1], s[2], s[3])); if (Math.random() < .5) G.fx.dust(q.x, q.y, q.z, 1.8, DARK); if (Math.random() < .12) { G.fx.sparks(q, 7, [5, 3, 1.4], 18); if (Math.random() < .3) G.audio.play('hullhit', { gain: .12, rate: 1.7 }); } } }
  flap(dt);
};
/* what the outside sees: the hatch leaf swings up from the chest and the pilot is there behind it */
const AT = { arclight: [0, 1.95, -1.62, -.35], nightjar: [0, 2.6, -1.75, -.2], falcon: [0, 2.6, -1.9, -.2], longshore: [0, 2.7, -1.7, -.2], breakwater: [0, 2.6, -2.1, -.2] }; let leaf = null;
/* the hero's own breastplate is the hatch: its blue panel is cut out of the sculpted chest, slides forward and swings up, and the lit cabin is behind it */
let own = null; const cutOut = r => { let l = null; r.p.chest.traverse(o => { if (o.isLOD && !l) l = o; }); if (!l) return null; const m = l.levels[0].object, g = m.geometry, p = g.attributes.position, I = g.index.array, A = [], B = [], hw = y => y < 1.15 || y > 2.54 ? -1 : y < 1.4 ? .27 + (y - 1.15) * .68 : y > 2.2 ? .45 - (y - 2.2) * .32 : .45;
  for (let i = 0; i < I.length; i += 3) { const a = I[i], b = I[i + 1], c = I[i + 2], x = (p.getX(a) + p.getX(b) + p.getX(c)) / 3, y = (p.getY(a) + p.getY(b) + p.getY(c)) / 3, z = (p.getZ(a) + p.getZ(b) + p.getZ(c)) / 3; (z < -.62 && Math.abs(x) < hw(y) ? A : B).push(a, b, c); }
  const mk = X => { const q = new T.BufferGeometry(); for (const n in g.attributes) q.setAttribute(n, g.attributes[n]); q.setIndex(X); q.boundingSphere = g.boundingSphere; q.boundingBox = g.boundingBox; return q; };
  const o = { r, m, g, body: mk(B), door: new T.Mesh(mk(A), m.material), hinge: new T.Group(), room: new T.Group() }, k = new G.Kit(.4), h = new G.Kit(.4), M = G.mat; o.door.castShadow = true; o.door.position.set(0, -2.5, 1.12);
  h.box(M.iron, .74, 1.1, .07, 0, -.66, .06, .06, 0, 0, .02); for (const x of [-1, 1]) { h.box(M.steel, .05, 1.0, .06, x * .26, -.66, .11, .06, 0, 0, .01); h.cyl(M.steel, .035, .035, .62, x * .34, -.34, .24, -.7, 0, 0); } for (const y of [-.36, -.72, -1.02]) h.box(M.black, .46, .05, .05, 0, y, .12, .06, 0, 0, .01); o.hinge.add(o.door, h.build()); o.hinge.position.set(0, 2.5, -1.12);
  k.box(M.black, .98, 1.5, .06, 0, 1.84, -.52, 0, 0, 0, .02); for (const x of [-1, 1]) { k.box(M.iron, .07, 1.36, .62, x * .47, 1.84, -.82, 0, 0, 0, .02); k.box(M.steel, .03, 1.1, .05, x * .41, 1.84, -1.06, 0, 0, 0, .01); } k.box(M.iron, .96, .07, .60, 0, 2.5, -.82, 0, 0, 0, .02); k.box(M.iron, .96, .09, .72, 0, 1.17, -.90, 0, 0, 0, .02);
  k.box(M.ash, .46, .74, .1, 0, 1.92, -.62, .12, 0, 0, .04); k.box(M.ash, .44, .1, .36, 0, 1.52, -.80, 0, 0, 0, .04); for (const x of [-1, 1]) { k.box(M.ash, .09, .08, .4, x * .3, 1.70, -.84, 0, 0, 0, .02); k.box(M.milk, .1, .1, .36, x * .11, 1.62, -.90, 0, 0, 0, .04); k.box(M.milk, .09, .30, .1, x * .11, 1.45, -1.05, .1, 0, 0, .04); k.box(M.milk, .08, .1, .3, x * .24, 1.84, -.86, .3, 0, 0, .03); } k.box(M.milk, .32, .38, .2, 0, 1.86, -.74, .08, 0, 0, .06); k.sph(M.milk, .125, 0, 2.17, -.78); k.box(M.black, .17, .09, .08, 0, 2.17, -.875, 0, 0, 0, .03);
  o.room.add(k.build()); const lm = new T.MeshBasicMaterial({ color: new T.Color(1.5, 1.9, 2.1) }); for (const x of [-1, 1]) { const b = new T.Mesh(new T.BoxGeometry(.02, .9, .03), lm); b.position.set(x * .425, 1.9, -.62); o.room.add(b); } const sc = new T.Mesh(new T.PlaneGeometry(.34, .16), new T.MeshBasicMaterial({ color: new T.Color(.12, .5, .6) })); sc.position.set(0, 1.74, -1.02); sc.rotation.set(-.5, 0, 0); o.room.add(sc); r.p.chest.add(o.hinge, o.room); return o; };
W.door = wm => { const r = P.mech, on = r.frame === 'arclight' && wm > .5 && G.view !== 'cockpit'; if (on && (!own || own.r !== r)) own = cutOut(r); if (!own) return false; own.m.geometry = on && own.r === r ? own.body : own.g; own.hinge.visible = own.room.visible = on; if (on) { own.door.material = own.m.material; const s = G.smooth; own.hinge.position.z = -1.12 - .16 * s(.55, .64, wm); own.hinge.rotation.x = 1.5 * s(.64, .95, wm); } return on; };
const flap = () => { if (W.door(W.m)) { if (leaf) leaf.visible = false; return; } const r = P.mech; const wm = W.m; if (!wm && !leaf) return; if (!leaf) { leaf = new T.Group(); const k = new G.Kit(.4), h = new G.Kit(.4), m = G.mat, f = new T.Group(); k.box(m.black, .66, 1.12, .1, 0, 0, .02, 0, 0, 0, .05); k.box(m.iron, .80, .1, .16, 0, .60, 0, 0, 0, 0, .03); k.box(m.iron, .80, .1, .16, 0, -.60, 0, 0, 0, 0, .03); for (const s of [-1, 1]) k.box(m.iron, .1, 1.2, .16, s * .37, 0, 0, 0, 0, 0, .03);
    k.sph(m.steelg || m.steel, .085, 0, .12, -.05); k.box(m.ash, .2, .24, .12, 0, -.09, -.04, 0, 0, 0, .04); for (const s of [-1, 1]) k.box(m.ash, .06, .06, .2, s * .12, -.08, -.12, 0, 0, 0, .02); h.box(m.milk, .76, .68, .12, 0, -.34, 0, 0, 0, 0, .05); f.add(h.build()); f.position.set(0, .62, -.1); f.name = 'f'; const h2 = new G.Kit(.4), f2 = new T.Group(); h2.box(m.milk, .76, .54, .12, 0, .27, 0, 0, 0, 0, .05); f2.add(h2.build()); f2.position.set(0, -.62, -.1); f2.name = 'f2'; leaf.add(k.build(), f, f2); }
  if (leaf.parent !== r.p.chest) r.p.chest.add(leaf); const a = AT[r.frame] || AT.nightjar; leaf.position.set(a[0], a[1], a[2]); leaf.rotation.x = a[3]; leaf.visible = r.frame !== 'arclight' && wm > .5 && G.view !== 'cockpit'; { const f = leaf.getObjectByName('f'); f.position.z = -.1 - .12 * G.smooth(.55, .64, wm); f.rotation.x = 1.9 * G.smooth(.64, .95, wm); const l = leaf.getObjectByName('f2'); l.position.z = f.position.z; l.rotation.x = -1.5 * G.smooth(.62, .88, wm); } };
/* pieces come off a rival too */
W.foe = e => { const r = e.m; if (r && r.p && !e.torn && e.hp < e.max * .45 && e.hp > 0) { e.torn = true; const k = 'armL'; drop(r, k, e.vel, V(0, 1, 0)); (r.lost ||= {})[k] = true; G.audio.play('crash', { pos: e.pos, gain: .9 }); } };
W.foeReset = e => { G.wounds?.healed(e.m); if (e.m) e.m.lost = {}; e.torn = false; };
/* naked eye: no symbols on the glass, only a sight ring clipped to the hatch frame */
W.sight = (x, w, h, k) => { if (W.eye < .6) return; const cx = w / 2, cy = h / 2; x.save(); x.globalAlpha = .85; x.lineWidth = 2.2 * k; x.strokeStyle = '#0b0e10'; x.beginPath(); x.arc(cx, cy, 30 * k, 0, 7); x.stroke(); x.lineWidth = 1.2 * k; x.strokeStyle = '#e9b25a'; x.beginPath(); x.arc(cx, cy, 30 * k, 0, 7); for (const a of [0, 1, 2, 3]) { const c = Math.cos(a * 1.5708), s = Math.sin(a * 1.5708); x.moveTo(cx + c * 30 * k, cy + s * 30 * k); x.lineTo(cx + c * 12 * k, cy + s * 12 * k); } x.stroke(); x.fillStyle = '#e9b25a'; x.beginPath(); x.arc(cx, cy, 1.8 * k, 0, 7); x.fill(); x.restore(); };
})();
