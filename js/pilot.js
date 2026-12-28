// pilot.js : the body in the seat. Sculpted arms on two sticks (skin/pit.js), a hand that leaves the stick to work a switch, and a head that nods, sways and breathes
(() => {
const T = window.THREE, G = window.G, B = G.pilot = {}, V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), H = [], UP = V(0, 1, 0), q1 = new T.Quaternion(), q2 = new T.Quaternion(), e1 = new T.Euler(), a = V(), b = V(), c = V();
/* one arm in two sculpts: closed on the stick, and with a finger out. The left is the mirror of the right */
const ELB = V(.079, -.140, .262), BACK = V(0, 0, 1);
const hand = s => { const K = G.models.skin, o = n => { const g = new T.Group(); g.scale.x = s; g.add(K.piece('pit', n)); return g; }, up = new T.Group(); up.add(o('uarm')); return { grip: o('grip'), point: o('point'), up, s, tw: 0, r: 0, job: null, t: 0 }; };
B.make = (cab, M) => {
  for (const s of [1, -1]) {
    const st = new T.Group(), base = V(s * .276, -.462, -.385); st.position.copy(base); const pc = n => { const g = new T.Group(); g.scale.x = s; g.add(G.models.skin.piece('pit', n)); g.position.y = GRIP; return g; }, top = pc('free'), ft = pc('foot'); st.add(top); cab.add(st); ft.position.add(base); cab.add(ft);
    const h = hand(s); h.st = st; h.top = top; h.home = base.clone(); cab.add(h.grip, h.point, h.up); H.push(h); { const k = new G.Kit(4); k.sph(M.dark, .092, s * .188, -.325, .225, 1, .95, 1.1, 28); k.tor(M.frame, .080, .009, s * .222, -.355, .190, .75, s * .55, 0, Math.PI * 2, 30); cab.add(k.build(false)); }
  }
  // sparks thrown inside the capsule when the frame is hit hard
  const n = 48, g = new T.BufferGeometry(); g.setAttribute('position', new T.BufferAttribute(new Float32Array(n * 6), 3)); const m = new T.LineSegments(g, new T.LineBasicMaterial({ color: new T.Color(4, 2, .7), transparent: true, blending: T.AdditiveBlending, depthWrite: false })); m.frustumCulled = false; m.visible = false; cab.add(m); B.sp = { m, n, l: Array.from({ length: n }, () => ({ p: V(0, -9, 0), v: V(), t: 0 })) }; { const l = B.glow = new T.PointLight(0xa9cbd6, .16, 1.5, 1.3); l.position.set(0, -.02, -.20); cab.add(l); } B.lamp = new T.PointLight(0xffa050, 0, 1.6, 1.8); cab.add(B.lamp);
};
/* hand i (0 right, 1 left) goes to a point on the panel, presses, and comes back to the stick */
B.tap = (i, x, y, z) => { const h = H[i]; if (!h) return; h.job = V(x, y, z); h.t = 0; h.hit = false; };
B.sparks = (k, x) => { const S = B.sp; if (!S) return; let n = Math.round(10 + 26 * k); const o = V(x || (Math.random() < .5 ? -.42 : .42), -.12, -.50); B.lamp.position.copy(o); B.lamp.intensity = 1.2 + 2 * k; for (const p of S.l) if (p.t <= 0 && n-- > 0) { p.t = .25 + Math.random() * .5; p.p.copy(o); p.v.set((Math.random() - .5) * 1.5 - o.x * .8, Math.random() * 1.3, (Math.random() - .2) * 1.1); } };
B.nod = 0; B.turn = 0; let was = null, br = 0;
const GRIP = .128;
B.update = (dt, off) => {
  const P = G.player, i = P.inp, bo = P.boot; if (!H.length) return;
  // the switches the pilot reaches for follow what the machine was just told to do
  const now = { bo, L: G.av.L, R: G.av.R, gun: G.guns.sw > 0, fl: P.flares, fix: P.fix > 0, form: P.formOn }; if (was && G.state === 'play') {
    if (bo > was.bo && bo <= 4) { if (bo === 1) B.tap(0, .07, -.375, -.60); else if (bo === 2) B.tap(1, -.14, -.33, -.60); else if (bo === 3) B.tap(0, .16, -.33, -.58); else { B.tap(1, -.20, -.33, -.56); } }
    else if (bo === was.bo) { if (now.L !== was.L) B.tap(1, -.30, -.20, -.545); if (now.R !== was.R) B.tap(0, .30, -.20, -.545); if (now.gun && !was.gun) B.tap(1, -.225, -.262, -.60); if (now.fix && !was.fix) B.tap(1, -.30, -.17, -.545); }
  } was = now;
  // sticks lean with the command. Right is the gun and the turn, left is the feet and the throttle
  const up = P.boot >= 4 && P.flex < 3 ? Math.sin(P.flex * 7) * .12 : 0, live = bo >= 4 && P.alive; const lean = (h, x, z, y) => { const r = h.st.rotation; r.x = G.damp(r.x, x, 13, dt); r.z = G.damp(r.z, z, 13, dt); h.st.position.y = G.damp(h.st.position.y, h.home.y + y, 12, dt); h.st.position.z = G.damp(h.st.position.z, h.home.z + (h.push || 0), 10, dt); };
  H[1].push = P.boosting ? -.035 : (i.mz || 0) * -.012; H[0].push = P.mel >= 0 ? -.03 * Math.sin(Math.min(1, P.mel) * Math.PI) : P.recoil * .004;
  lean(H[1], up - (i.mz || 0) * .22 - (P.boosting ? .14 : 0), -(i.mx || 0) * .2, (i.up ? .012 : 0) - (i.down ? .012 : 0)); lean(H[0], up + G.clamp(P.pr * .16, -.28, .28) - P.recoil * .02, G.clamp(P.yr * .14, -.28, .28), 0);
  br += dt * (1.5 + 2.2 * G.clamp((P.g - 2) / 8, 0, 1)); const breath = Math.sin(br);
  for (const [n, h] of H.entries()) {
    const s = h.s, trig = n === 0 ? (i.fire || i.t_fire ? 1 : 0) : (P.boosting ? 1 : 0); h.tw = G.damp(h.tw, trig, 20, dt); h.st.updateMatrix(); a.set(0, GRIP, 0).applyMatrix4(h.st.matrix); a.y += breath * .0012; q1.copy(h.st.quaternion).multiply(q2.setFromEuler(e1.set(-.05 * h.tw, 0, s * .02 * h.tw)));
    let want = 0; if (h.job) { h.t += dt; want = h.t < .34 ? 1 : 0; if (h.t > .24 && !h.hit) { h.hit = true; G.audio.play('tapKey', { gain: .7, pan: s * .3 }); } if (h.t > .70) h.job = null; }
    h.r = G.damp(h.r, want, want ? 15 : 10, dt); const r = h.r * h.r * (3 - 2 * h.r), out = r > .06; h.grip.visible = !out; h.point.visible = out; if (h.top) h.top.visible = out;
    // the elbow: on the stick it follows from the sculpt, reaching it moves up and in
    b.copy(ELB); b.x *= s; b.applyQuaternion(q1).add(a);
    if (!out) { h.grip.position.copy(a); h.grip.quaternion.copy(q1); }
    else { c.copy(h.job || h.last || a); if (h.job) (h.last ||= V()).copy(h.job); a.y += .05; a.lerp(c, r); a.y += .05 * Math.sin(r * Math.PI); { const f = G.clamp((-a.z - .12) / .3, 0, 1); c.set(s * (.24 + .12 * f), -.40 - .05 * f, .12 - .18 * f); } b.lerp(c, r); c.copy(b).sub(a).normalize(); h.point.position.copy(a); h.point.quaternion.setFromUnitVectors(BACK, c); b.copy(a).addScaledVector(c, .47); }
    c.set(s * .205, -.290, .215); h.up.position.copy(c); a.copy(c).sub(b); h.up.scale.set(1, a.length(), 1); h.up.quaternion.setFromUnitVectors(UP, a.normalize());
  }
  // what the body hears: straps when the load swings, the frame groaning under it, the pulse when it is going badly
  const gg = P.g; if (G.state === 'play') { if (gg - (B.g0 || 1) > 3.2 && (B.sT || 0) < G.time) { B.sT = G.time + 1.1; G.audio.play('strap', { gain: .28, rate: .85 + Math.random() * .3 }); } if (gg > 5.5 && (B.cT || 0) < G.time) { B.cT = G.time + 1.6 + Math.random() * 2; G.audio.play('creak', { gain: .3, rate: .75 + Math.random() * .4 }); } const bad = P.alive ? Math.max(P.frac('core') < .35 ? 1 : 0, P.hitT < 3 ? .5 : 0, G.clamp((gg - 8) / 5, 0, .7)) : 0; if (bad > 0 && (B.hT || 0) < G.time) { B.hT = G.time + 1 - .42 * bad; G.audio.play('heart', { gain: .25 + .4 * bad }); } } B.g0 = G.damp(B.g0 || 1, gg, 3, dt);
  // head: looks down at the switches while starting up, rides out the load afterwards
  const nd = G.state === 'play' ? [-.30, -.27, -.17, 0, 0][bo] || 0 : 0; B.nod = G.damp(B.nod, nd, 2.6, dt); B.sway = breath * .0016 * (1 + G.clamp((P.g - 2) / 6, 0, 1));
  const S = B.sp; B.lamp.intensity = G.damp(B.lamp.intensity, 0, 9, dt); let on = false; const A = S.m.geometry.attributes.position; S.l.forEach((p, j) => { if (p.t > 0) { on = true; p.t -= dt; p.v.y -= 3.6 * dt; p.p.addScaledVector(p.v, dt); } const k = p.t > 0 ? .022 : 0, y = p.t > 0 ? 0 : -9; A.setXYZ(j * 2, p.p.x, p.p.y + y, p.p.z); A.setXYZ(j * 2 + 1, p.p.x - p.v.x * k, p.p.y - p.v.y * k + y, p.p.z - p.v.z * k); }); S.m.visible = on; A.needsUpdate = on;
};
B.reset = () => { was = null; B.nod = G.player.boot >= 4 ? 0 : -.30; for (const h of H) { h.job = null; h.r = 0; } if (B.sp) for (const p of B.sp.l) p.t = 0; };
})();
