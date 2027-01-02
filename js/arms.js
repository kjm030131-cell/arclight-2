// arms.js : close-in guns in the head. They shoot missiles down by themselves, or strafe on command
(() => {
const T = window.THREE, G = window.G, P = G.player, C = G.combat, Z = G.arms = { pd: 0, pdT: 0 }, V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), a = V(), b = V(), R = (p, q) => p + Math.random() * (q - p);
const PD = 400, RELOAD = 5;
/* head guns: sunk in the brow, see face.js */
const HEAD = G.face.PORT, vulcan = () => G.face(P.mech);
const set = P.setFrame; let raw;
P.setFrame = id => { set(id); raw = P.F; vulcan(); Z.fit(); };
if (P.mech && P.F) { raw = P.F; vulcan(); }
/* what the shield weighs comes off the speed */
Z.fit = () => { const q = 1 - (G.sword ? G.sword.SHIELDS[G.sword.id].w : 0); raw = raw || P.F; P.F = { ...raw, wk: raw.wk * q, sl: raw.sl * q, jp: raw.jp * q, ac: raw.ac * q }; Z.refill(); };
Z.refill = () => { Z.pd = PD; Z.pdR = 0; Z.pdUse = 0; Z.pdT = 0; };
const reset = P.reset; P.reset = () => { reset(); Z.refill(); };
const port = i => { const l = HEAD[raw.id] || HEAD.arclight, h = P.mech.p.head, s = i % 2 ? 1 : -1; h.updateWorldMatrix(true, false); return V(s * l[0], l[1], l[2] - .3).applyMatrix4(h.matrixWorld).addScaledVector(P.vel, .016); };
const eyeAim = () => { const d = G.camera.getWorldDirection(V()), e = G.camera.position, h = C.rayEnemies(e, d, 900), w = G.world.ray(e, d, 900, 4); return { d, e, h: h && (!w || h.t < w.t) ? h : null, t: Math.max(30, Math.min(h ? h.t : 900, w ? w.t : 900)) }; };
function gun(dt) {
  Z.pdUse = Math.max(0, Z.pdUse - dt); if (Z.pd <= 0) { Z.pdUse = 1; if ((Z.pdR += dt) < RELOAD) return; Z.pd = PD; Z.pdR = 0; G.audio.play('switch', { gain: .5 }); } if ((Z.pdT -= dt) > 0) return; let to = null, best = 150; if (G.desk.pd) for (const m of C.missiles) if (!m.tgt && m.t > .4) { const D = m.p.distanceTo(P.pos); if (D < best) { best = D; to = m.p.clone().addScaledVector(m.v, D / 900); } }
  const man = P.inp.ciws; if (!to && !man) return; Z.pdT = .04; Z.pd--; Z.pdUse = 1.2; const s = port(Z.pd); if (!to) { const q = eyeAim(), l = P.target && P.lead && P.lead.clone().sub(q.e).normalize(); to = q.e.clone().addScaledVector(l && l.angleTo(q.d) < .09 ? l : q.d, q.t); }
  const v = to.sub(s).normalize(), fp = G.view === 'cockpit'; if (fp) s.addScaledVector(v, 16).add(b.set(Z.pd % 2 ? 1.5 : -1.5, -1.6, 0).applyQuaternion(P.q)); v.x += R(-.012, .012); v.y += R(-.012, .012); v.z += R(-.012, .012); C.bolt({ p: s, v: v.multiplyScalar(900), own: true, pd: true, mk: 'ap', dmg: 7, w: fp ? .1 : .15, len: 13, c: [3, 1.7, .5], life: .28 }); G.fx.flash(s, fp ? .45 : .9, [3, 1.8, .7], .04, P.vel); G.audio.play('pd', { gain: .42, rate: R(.94, 1.06) });
}
Z.update = dt => { if (P.alive && P.boot >= 4) gun(dt); };
})();
