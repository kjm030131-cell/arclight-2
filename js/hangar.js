// hangar.js : maintenance bay. The same gantry stands on the quay where the sortie begins
(() => {
const T = window.THREE, G = window.G, H = G.hangar = { yaw: .55, pitch: -.08, dist: 28, pose: 0, vy: 0 };
H.gantry = () => {
  const k = new G.Kit(.14), m = G.mat; k.box(m.iron, 9, .5, 8, 0, -.2, 0, 0, 0, 0, .1);
  // a holding arm: housing, ram and two padded fingers
  const grip = (s, x, y, z, q) => { k.box(m.steelg, 1.3 * q, 1.35 * q, 1.25 * q, s * x, y, z, 0, 0, 0, .12); k.box(m.brass, .16, 1.4 * q, 1.3 * q, s * (x + .42 * q), y, z, 0, 0, 0, .03); k.box(m.dark, .5 * q, .5 * q, 1.5 * q, s * (x - .3 * q), y, z, 0, 0, 0, .06); k.beam(m.steel, [s * (x + 2.1), y + .95 * q, z], [s * (x + .2), y + .62 * q, z], .13, .13); k.beam(m.iron, [s * (x + 2.2), y + .95 * q, z], [s * (x + 1.1), y + .77 * q, z], .24, .24); for (const e of [-1, 1]) { k.beam(m.iron, [s * (x - .5 * q), y + e * .3 * q, z], [s * (x - 1.0 * q), y + e * .62 * q, z], .24, .3); k.beam(m.iron, [s * (x - 1.0 * q), y + e * .62 * q, z], [s * (x - 1.35 * q), y + e * .42 * q, z], .2, .3); k.box(m.black, .12, .34 * q, .8 * q, s * (x - 1.42 * q), y + e * .38 * q, z, 0, 0, 0, .04); } };
  for (const s of [-1, 1]) {
    for (const z of [1.2, 7]) { k.beam(m.iron, [s * 9.2, 0, z], [s * 9.2, 21, z], .7, .7); for (let y = 1; y < 20; y += 4) k.beam(m.iron, [s * 9.2, y, z], [s * 9.2, y + 4, z === 7 ? 1.2 : 7], .22, .22); }
    for (const y of [7.6, 13.4, 19.6]) { k.box(m.dark, 2.6, .16, 6.6, s * 8, y, 4, 0, 0, 0, .03); for (const q of [.55, 1.05]) k.beam(m.brass, [s * 6.8, y + q, .8], [s * 6.8, y + q, 7.2], .06, .06); for (let z = .8; z <= 7.3; z += 1.6) k.beam(m.brass, [s * 6.8, y, z], [s * 6.8, y + 1.05, z], .06, .06); k.box(m.white, .1, .12, 2, s * 8.9, y - .3, 3); }
    k.beam(m.iron, [s * 9.2, 12.6, 1.5], [s * 6.4, 12.6, 1.5], .5, .5); grip(s, 6.9, 12.6, 1.5, 1); k.beam(m.iron, [s * 9.2, 4.5, .5], [s * 6.2, 4.5, .5], .4, .4); grip(s, 6.7, 4.5, .5, .8);
    k.pipe(m.dark, [[s * 7, 19, 4.6], [s * 6.2, 16.4, 5.0], [s * 5.9, 13.6, 5.1]], .12); k.cyl(m.gold, .17, .17, .22, s * 5.9, 13.6, 5.1, 0, 0, 0, 18); k.cyl(m.dark, .24, .2, .55, s * 5.9, 13.2, 5.1, 0, 0, 0, 18);
  }
  k.box(m.iron, 20, 1, 1, 0, 21, 7, 0, 0, 0, .1); return k.build();
};
/* people and gear from the sculpted crew set */
const person = (o, x, y, z, r, n = 'mechanic', s = 1) => { const m = G.models.skin.piece('crew', n); m.position.set(x, y, z); m.rotation.y = r; m.scale.setScalar(s); o.add(m); return m; };
H.init = () => {
  const S = H.scene = new T.Scene(), m = G.mat; S.background = new T.Color(0x030506); S.fog = new T.Fog(0x030506, 30, 95); S.environment = G.env; S.environmentIntensity = .42; const g = H.gantry(); g.position.y = -8; S.add(g);
  const fl = new T.Mesh(new T.PlaneGeometry(200, 200).rotateX(-Math.PI / 2), new T.MeshStandardMaterial({ color: 0x31383a, roughness: .55, metalness: .2, map: G.noiseTex.clone(), normalMap: m.iron.normalMap, normalScale: new T.Vector2(.3, .3) })); fl.geometry.attributes.uv.array.forEach((v, i, a) => a[i] = v * 22); fl.material.map.repeat.set(1, 1); fl.position.y = -8.01; fl.receiveShadow = true; S.add(fl);
  const k = new G.Kit(.08); for (const s of [-1, 1]) for (let z = -50; z < 40; z += 11) { k.beam(m.iron, [s * 24, -8, z], [s * 24, 18, z], 1.2, 1.2); k.beam(m.iron, [s * 24, 18, z], [0, 24, z], 1, 1); k.box(m.dark, .6, 20, 10, s * 25, 2, z + 5, 0, 0, 0, .1); if (z % 2) k.box(m.amber, .3, .3, 2, s * 23.2, 9, z); } k.box(m.dark, 60, 40, 1, 0, 8, 38, 0, 0, 0, .1);
  k.box(m.iron, 1.2, 1.1, 10, -11, -5.2, -8, 0, .2, 0, .14); for (const z of [-12, -5]) k.box(m.red, 2, 2.2, .8, -11, -6.9, z, 0, .2, 0, .08);
  [[5.6, -8, -8.5, 2.6], [-5.4, -8, -7.4, -2.4], [-6.700, -8, -6.4, -1.2], [9.5, -8, -3, 1.9]].forEach(p => person(S, ...p)); person(S, -9.5, -8, -13, -2.6, 'marshal'); person(S, -15, -8, -2, .5, 'tug'); for (const [x, z, r] of [[12, -11, .3], [12.4, -7, -.1], [15.5, -9, 1.5], [17, 4, .2], [-20, -14, .1], [-19.5, 10, 1.3], [14, 12, 2]]) person(S, x, -8, z, r, 'crate'); person(S, 12.2, -6.35, -8.8, .9, 'crate', .62); S.add(k.build()); { const u = new T.Group(); person(u, 8, 5.48, 3, 1.4); person(u, -8, -.32, 4, -1.4, 'marshal'); u.name = 'crew'; S.add(u); }
  const L = (c, i, x, y, z, a, sh) => { const l = new T.SpotLight(c, i, 90, a, .6, 1.5); l.position.set(x, y, z); l.target.position.set(0, 1, 0); if (sh) { l.castShadow = true; l.shadow.mapSize.set(2048, 2048); l.shadow.bias = -.0004; l.shadow.normalBias = .06; l.shadow.camera.near = 5; } S.add(l, l.target); return l; };
  L(0xe4edf2, 780, -15, 21, -19, .55, true); L(0xffb27a, 250, 19, 7, -10, .6); L(0x9db8d8, 300, 21, 9, 17, .6); L(0xffa868, 170, -19, 5, 14, .6); L(0xfff0dc, 170, -8, 3, -24, .6); S.add(new T.HemisphereLight(0x33454e, 0x120c08, 1.15));
};
H.person = person;
H.stand = (dt, calm) => {
  const m = G.player.mech, t = G.time, own = G.player.F?.id === 'nightjar' && !calm; /* the SWIFT stands to attention until it is asked to aim or to cut */ H.att = G.damp(H.att ?? 1, H.pose === 0 ? 1 : 0, 4, dt); const att = own ? H.att : 0;
  H.k = G.damp(H.k || 0, H.pose === 1 ? 1 : 0, 4, dt); H.mel = H.pose === 2 ? Math.min(.5, (H.mel || 0) + dt * .5) : -1;
  if (m.root.parent !== H.scene) H.scene.add(m.root); m.root.position.set(0, Math.sin(t * 1.2) * .02, 0); m.root.rotation.set(0, 0, 0); m.root.traverse(o => { if (o.isGroup) o.visible = true; }); m.root.position.x = 0; m.pose(t, dt, { air: false, stride: 0, att, shoot: own && H.pose !== 1 ? false : undefined, hero: calm ? 0 : 1 - att, cruise: H.low || 0, aim: H.aimv || (H.aimv = new T.Vector3(0, -.02, -1)), lower: 1 - H.k, melee: H.mel, thrust: 0, spread: H.pose ? .8 : .15, curl: .35 + .3 * Math.sin(t * .8) });
};
H.update = (dt, cam) => {
  if (!H.drag) { H.yaw += H.vy * dt; H.vy = G.damp(H.vy, .07, 1.5, dt); } const wide = G.vw > G.vh * 1.2; H.stand(dt);
  const d = H.dist * (wide ? 1 : 1.5), a = H.yaw + Math.PI, y = 1.5 + d * Math.sin(H.pitch); cam.fov = 38; cam.position.set(Math.sin(a) * d * Math.cos(H.pitch), Math.max(-7.2, y), Math.cos(a) * d * Math.cos(H.pitch)); cam.lookAt(0, .2, 0); if (wide) cam.rotateY(.17); else cam.rotateX(-.12); cam.updateProjectionMatrix(); cam.updateMatrixWorld();
};
})();
