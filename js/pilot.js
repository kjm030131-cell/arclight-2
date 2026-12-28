// pilot.js : the body in the seat. Jointed gloves on two sticks, forearms, hands that leave the stick to work a switch, and a head that nods, sways and breathes
(() => {
const T = window.THREE, G = window.G, B = G.pilot = {}, V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), H = [], UP = V(0, 1, 0), q1 = new T.Quaternion(), q2 = new T.Quaternion(), e1 = new T.Euler(), a = V(), b = V(), c = V();
const cap = (k, m, A, C, r, n = 12) => { A = V(...A); C = V(...C); const g = new T.CapsuleGeometry(r, A.distanceTo(C), 4, n); g.applyQuaternion(new T.Quaternion().setFromUnitVectors(UP, C.clone().sub(A).normalize())); g.translate((A.x + C.x) / 2, (A.y + C.y) / 2, (A.z + C.z) / 2); k.add(m, g); };
/* a right hand; the left is its mirror. Stick runs along y through the origin, the pilot looks down -z */
const hand = (M, s) => {
  const root = new T.Group(), g = new T.Group(); g.scale.set(s * .92, .92, .92); root.add(g); let k = new G.Kit(5);
  k.add(M.suit, new T.SphereGeometry(1, 22, 16).applyMatrix4(new T.Matrix4().compose(V(.034, .003, .034), new T.Quaternion().setFromEuler(new T.Euler(0, .26, 0)), V(.0215, .053, .042)))); k.add(M.glv, new T.SphereGeometry(1, 18, 12).applyMatrix4(new T.Matrix4().compose(V(.034, -.022, .060), new T.Quaternion().setFromEuler(new T.Euler(.5, .26, 0)), V(.024, .034, .034)))); cap(k, M.glv, [.016, .034, .060], [.018, -.026, .060], .019); cap(k, M.suit, [.030, -.030, .058], [.040, -.066, .098], .028, 16);
  k.box(M.pad, .008, .064, .036, .0545, .008, .032, 0, .26, 0, .0035); for (let i = 0; i < 4; i++) k.box(M.pad, .017, .0165, .018, .050, .040 - i * .0215, .002, 0, .3, 0, .005); k.box(M.dark, .004, .05, .004, .0605, .006, .038, 0, .24, 0, .001); k.box(M.mark, .003, .012, .020, .0612, .032, .030, 0, .24, 0, .001);
  k.tor(M.pad, .031, .008, .041, -.068, .100, 1.0, .25, 0); k.tor(M.dark, .034, .004, .045, -.076, .109, 1.0, .25, 0); g.add(k.build(false));
  const F = []; for (let i = 0; i < 4; i++) { const r = .0112 - (i === 3 ? .0016 : 0), L = [.036, .029, .023].map(v => v * (i === 3 ? .84 : i === 1 ? 1.06 : 1)); let up = g, z = 0; const j = [], base = [.043, .040 - i * .0215, .006]; for (let n = 0; n < 3; n++) { const o = new T.Group(); n ? o.position.set(0, 0, z) : o.position.set(...base); up.add(o); k = new G.Kit(5); cap(k, M.glv, [0, 0, 0], [0, 0, -L[n]], r * (1 - n * .06)); if (n < 2) k.box(M.pad, .006, .012, L[n] * .62, r * .82, 0, -L[n] * .5, 0, 0, 0, .002); else k.box(M.dark, .004, .011, .012, -r * .8, 0, -L[n] * .8, 0, 0, 0, .001); o.add(k.build(false)); j.push(o); up = o; z = -L[n]; } F.push(j); }
  const th = []; { let up = g, p = [.012, .026, .052], L = [.034, .026]; for (let n = 0; n < 2; n++) { const o = new T.Group(); n ? o.position.set(0, 0, -L[0]) : o.position.set(...p); up.add(o); k = new G.Kit(5); cap(k, M.glv, [0, 0, 0], [0, 0, -L[n]], n ? .0118 : .0136); k.box(M.pad, .013, .004, L[n] * .6, 0, n ? .0105 : .0125, -L[n] * .5, 0, 0, 0, .0015); o.add(k.build(false)); th.push(o); up = o; } }
  // forearm: hangs from the wrist and points at the elbow
  const fore = new T.Group(); k = new G.Kit(4); { const p = [[.031, 0], [.036, -.03], [.041, -.09], [.046, -.16], [.050, -.24], [.052, -.30]].map(v => new T.Vector2(v[0], v[1])); k.add(M.suit, new T.LatheGeometry(p, 22)); for (let i = 0; i < 4; i++) k.tor(M.suit, .0290 + i * .0026, .0092, 0, -.040 - i * .019, 0, Math.PI / 2, 0, 0); k.box(M.pad, .050, .11, .014, 0, -.185, .046, .06, 0, 0, .006); k.box(M.dark, .036, .040, .006, 0, -.180, .055, .06, 0, 0, .002); k.tor(M.dark, .0345, .005, 0, -.022, 0, Math.PI / 2, 0, 0); k.box(M.mark, .020, .008, .004, 0, -.142, .052, .06, 0, 0, .001); } fore.add(k.build(false));
  { const m = new T.Mesh(new T.PlaneGeometry(.030, .030), new T.MeshBasicMaterial({ color: 0x3f6f78 })); m.position.set(0, -.180, .0585); m.rotation.x = .06; fore.add(m); }
  return { root, g, F, th, fore, s, curl: [1, 1, 1, 1], tw: 0, r: 0, job: null, t: 0, to: V(), from: V() };
};
B.make = (cab, M) => {
  for (const s of [1, -1]) {
    const st = new T.Group(), k = new G.Kit(4), base = V(s * .223, -.406, -.452); st.position.copy(base); const Q = G.tub.M; k.cyl(Q.steel, .009, .011, .07, 0, .034, 0, 0, 0, 0, 16);
    k.add(Q.rub, new T.LatheGeometry([[.0135, .062], [.0205, .066], [.0225, .074], [.0185, .090], [.0170, .118], [.0178, .150], [.0200, .172], [.0215, .182], [.0150, .188]].map(v => new T.Vector2(...v)), 24)); k.box(Q.shell, .037, .030, .048, 0, .198, -.004, -.16, 0, 0, .009); k.box(Q.rub, .029, .006, .036, 0, .215, -.003, -.16, 0, 0, .002); k.cyl(Q.steel, .0065, .0075, .006, s * -.007, .222, .006, -.16, 0, 0, 16); k.cyl(Q.dark, .0050, .0065, .010, s * -.007, .227, .006, -.16, 0, 0, 12); k.cyl(Q.red, .0052, .0052, .008, s * .010, .223, -.012, -.16, 0, 0, 14); k.box(Q.bone, .010, .008, .007, s * -.010, .222, -.017, -.16, 0, 0, .002); k.box(Q.orange, .009, .026, .010, 0, .168, -.026, .2, 0, 0, .003); k.tor(Q.steel, .020, .0022, 0, .170, -.020, 0, Math.PI / 2, 0, Math.PI * 1.1, 16); k.pipe(Q.rub, [[0, .066, .018], [0, .040, .030], [0, .014, .022]], .0035, 12); st.add(k.build(false)); cab.add(st);
    // a gimbal box let into the shelf, and the rubber gaiter the stick moves in
    const p = new G.Kit(6); p.box(Q.shell, .098, .030, .098, base.x, base.y - .012, base.z, 0, -s * .46, 0, .008); p.cyl(Q.steel, .041, .043, .006, base.x, base.y + .004, base.z, 0, 0, 0, 30); for (let i = 0; i < 6; i++) p.tor(Q.rub, .037 - i * .0042, .0046, base.x, base.y + .009 + i * .0068, base.z, Math.PI / 2, 0, 0, Math.PI * 2, 26); for (const a of [-1, 1]) for (const b of [-1, 1]) p.cyl(Q.steel, .0038, .0042, .004, base.x + a * .039, base.y + .004, base.z + b * .039, 0, 0, 0, 6); cab.add(p.build(true));
    const h = hand(M, s); h.st = st; h.home = base.clone(); cab.add(h.root); cab.add(h.fore); H.push(h);
  }
  // sparks thrown inside the capsule when the frame is hit hard
  const n = 48, g = new T.BufferGeometry(); g.setAttribute('position', new T.BufferAttribute(new Float32Array(n * 6), 3)); const m = new T.LineSegments(g, new T.LineBasicMaterial({ color: new T.Color(4, 2, .7), transparent: true, blending: T.AdditiveBlending, depthWrite: false })); m.frustumCulled = false; m.visible = false; cab.add(m); B.sp = { m, n, l: Array.from({ length: n }, () => ({ p: V(0, -9, 0), v: V(), t: 0 })) }; { const l = B.glow = new T.PointLight(0xa9cbd6, .16, 1.5, 1.3); l.position.set(0, -.02, -.20); cab.add(l); } B.lamp = new T.PointLight(0xffa050, 0, 1.6, 1.8); cab.add(B.lamp);
};
/* hand i (0 right, 1 left) goes to a point on the panel, presses, and comes back to the stick */
B.tap = (i, x, y, z) => { const h = H[i]; if (!h) return; h.job = V(x, y, z); h.t = 0; h.hit = false; };
B.sparks = (k, x) => { const S = B.sp; if (!S) return; let n = Math.round(10 + 26 * k); const o = V(x || (Math.random() < .5 ? -.42 : .42), -.12, -.50); B.lamp.position.copy(o); B.lamp.intensity = 1.2 + 2 * k; for (const p of S.l) if (p.t <= 0 && n-- > 0) { p.t = .25 + Math.random() * .5; p.p.copy(o); p.v.set((Math.random() - .5) * 1.5 - o.x * .8, Math.random() * 1.3, (Math.random() - .2) * 1.1); } };
B.nod = 0; B.turn = 0; let was = null, br = 0;
const GR = [[.30, 1.28, 1.15], [.34, 1.34, 1.2], [.34, 1.36, 1.2], [.36, 1.36, 1.2]];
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
    const s = h.s; h.st.updateMatrix(); a.set(0, .128, 0).applyMatrix4(h.st.matrix); q1.copy(h.st.quaternion).multiply(q2.setFromEuler(e1.set(-.10, s * -.10, s * -.05)));
    let want = 0; if (h.job) { h.t += dt; want = h.t < .30 ? 1 : 0; if (h.t > .22 && !h.hit) { h.hit = true; G.audio.play('tapKey', { gain: .7, pan: s * .3 }); } if (h.t > .62) h.job = null; } if (!live && n === 0 && bo === 0) want = 0;
    h.r = G.damp(h.r, want, want ? 15 : 10, dt); const r = h.r * h.r * (3 - 2 * h.r); if (h.job) h.to.copy(h.job); if (r > .002) { q2.setFromEuler(e1.set(-.12, s * .22, s * -.25)); b.set(s * .043, .040, -.082).applyQuaternion(q2); c.copy(h.to).sub(b); c.y += .05 * Math.sin(r * Math.PI); a.lerp(c, r); q1.slerp(q2, r); }
    a.y += breath * .0012; h.root.position.copy(a); h.root.quaternion.copy(q1);
    // fingers: index on the trigger, thumb on the hat, the rest hold on
    const trig = n === 0 ? (i.fire || i.t_fire ? 1 : 0) : (P.boosting ? 1 : 0), thumb = n === 0 ? (i.paint || i.heavy || i.t_paint ? 1 : 0) : (i.up || P.mel >= 0 ? 1 : 0), ease = !live && !h.job ? .82 : 1, g = P.g > 6 ? 1.04 : 1;
    for (let f = 0; f < 4; f++) { const t = f === 0 ? .74 + .26 * trig : ease * g; h.curl[f] = G.damp(h.curl[f], f === 0 ? t * (1 - r * .94) : t * (1 + .12 * r), 18, dt); for (let j = 0; j < 3; j++) h.F[f][j].rotation.y = GR[f][j] * h.curl[f] + (f === 0 && j === 0 ? -.04 : 0); }
    h.tw = G.damp(h.tw, thumb, 18, dt); h.th[0].rotation.set(.50 - .26 * h.tw, .42, 0); h.th[1].rotation.set(-.30 - .30 * h.tw, .25, 0);
    // forearm
    a.set(s * .042, -.070, .102).applyQuaternion(h.root.quaternion).add(h.root.position); b.set(s * (.37 - .05 * r), -.56 + .05 * r, -.17); h.fore.position.copy(a); c.copy(a).sub(b).normalize(); h.fore.quaternion.setFromUnitVectors(UP, c); h.fore.scale.set(1, G.clamp(a.distanceTo(b) / .29, .8, 1.25), 1);
  }
  // what the body hears: straps when the load swings, the frame groaning under it, the pulse when it is going badly
  const gg = P.g; if (G.state === 'play') { if (gg - (B.g0 || 1) > 3.2 && (B.sT || 0) < G.time) { B.sT = G.time + 1.1; G.audio.play('strap', { gain: .28, rate: .85 + Math.random() * .3 }); } if (gg > 5.5 && (B.cT || 0) < G.time) { B.cT = G.time + 1.6 + Math.random() * 2; G.audio.play('creak', { gain: .3, rate: .75 + Math.random() * .4 }); } const bad = P.alive ? Math.max(P.frac('core') < .35 ? 1 : 0, P.hitT < 3 ? .5 : 0, G.clamp((gg - 8) / 5, 0, .7)) : 0; if (bad > 0 && (B.hT || 0) < G.time) { B.hT = G.time + 1 - .42 * bad; G.audio.play('heart', { gain: .25 + .4 * bad }); } } B.g0 = G.damp(B.g0 || 1, gg, 3, dt);
  // head: looks down at the switches while starting up, rides out the load afterwards
  const nd = G.state === 'play' ? [-.30, -.27, -.17, 0, 0][bo] || 0 : 0; B.nod = G.damp(B.nod, nd, 2.6, dt); B.sway = breath * .0016 * (1 + G.clamp((P.g - 2) / 6, 0, 1));
  const S = B.sp; B.lamp.intensity = G.damp(B.lamp.intensity, 0, 9, dt); let on = false; const A = S.m.geometry.attributes.position; S.l.forEach((p, j) => { if (p.t > 0) { on = true; p.t -= dt; p.v.y -= 3.6 * dt; p.p.addScaledVector(p.v, dt); } const k = p.t > 0 ? .022 : 0, y = p.t > 0 ? 0 : -9; A.setXYZ(j * 2, p.p.x, p.p.y + y, p.p.z); A.setXYZ(j * 2 + 1, p.p.x - p.v.x * k, p.p.y - p.v.y * k + y, p.p.z - p.v.z * k); }); S.m.visible = on; A.needsUpdate = on;
};
B.reset = () => { was = null; B.nod = G.player.boot >= 4 ? 0 : -.30; for (const h of H) { h.job = null; h.r = 0; } if (B.sp) for (const p of B.sp.l) p.t = 0; };
})();
