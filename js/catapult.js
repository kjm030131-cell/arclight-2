// catapult.js : leaving the Eclipse. A lift up out of the bay, shoes locked to a carriage, the shield up behind, and the pilot picks the moment
(() => {
const T = window.THREE, G = window.G, O = G.orbit, P = G.player, K = G.korea, V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), cl = G.clamp, H = Math.PI / 2;
const Y = 12.1, FEET = 8.1, Z0 = -134, Z1 = -340, LEN = Z0 - Z1, DROP = 46, UP = 6.2, RUN = 1.3, A = 2 * LEN / RUN / RUN, C = G.catapult = { on: false, glide: 0, d: 0 };
const ss = (a, b, x) => { x = cl((x - a) / (b - a), 0, 1); return x * x * (3 - 2 * x); };
let root, shaft, plat, sled, shield, pods, bulbs, signs, lampM, fwd = V(0, 0, -1), tc = new T.Color(), flash;
C.build = Q => {
  const m = G.mat, g = root = new T.Group(); lampM = new T.MeshBasicMaterial({ color: new T.Color(2.4, 2.1, 1.7) });
  // the track: two rails on sleepers with a slot between, and painted marks
  let k = new G.Kit(.2); for (const s of [-1, 1]) { k.box(m.steelg, 1.1, .5, LEN + 18, s * 5.2, Y + .25, (Z0 + Z1) / 2, 0, 0, 0, .1); k.box(m.iron, .4, .7, LEN + 18, s * 6.1, Y + .35, (Z0 + Z1) / 2, 0, 0, 0, .05); k.box(m.brass, .35, .06, LEN + 10, s * 15.5, Y + .06, (Z0 + Z1) / 2, 0, 0, 0, 0); }
  k.box(m.black, 2.6, .1, LEN + 10, 0, Y + .05, (Z0 + Z1) / 2, 0, 0, 0, 0); for (let z = Z0 - 14; z > Z1; z -= 10) { k.box(m.iron, 12.6, .22, 1.2, 0, Y + .1, z, 0, 0, 0, .04); for (const s of [-1, 1]) k.box(m.brass, 4.6, .05, .5, s * 10.5, Y + .04, z, 0, s * .62, 0, 0); }
  for (const s of [-1, 1]) { k.box(m.navy, 3.4, 5.4, 8, s * 10.4, Y + 2.4, Z1 - 5, 0, 0, 0, .5); k.box(m.steelg, 2.2, 1.2, 10, s * 8.4, Y + 2.2, Z1 - 4, 0, 0, 0, .2); for (let i = 0; i < 4; i++) k.box(i % 2 ? m.black : m.brass, 3.5, 1, .1, s * 10.4, Y + .9 + i * 1.1, Z1 - .95, 0, 0, s * .5, 0); }
  g.add(k.build(true));
  // guide lights: low pods along both sides that can run forward
  pods = Math.floor(LEN / 9); k = new G.Kit(.2); const L = []; for (let i = 0; i < pods; i++) for (const s of [-1, 1]) { const z = Z0 - 12 - i * 9; k.box(m.iron, 1.3, .9, 2.6, s * 17.2, Y + .45, z, 0, 0, s * .2, .15); L.push([s * 16.8, Y + 1.0, z, i]); } g.add(k.build(true));
  bulbs = new T.InstancedMesh(new T.BoxGeometry(.8, .22, 1.9), new T.MeshBasicMaterial({ color: 0xffffff }), L.length); const M = new T.Matrix4(); L.forEach((p, i) => { M.makeRotationZ(p[0] > 0 ? .35 : -.35); M.setPosition(p[0], p[1], p[2]); bulbs.setMatrixAt(i, M); bulbs.setColorAt(i, tc.setRGB(.05, .06, .07)); }); bulbs.frustumCulled = false; g.add(bulbs);
  // signal masts beside the start: three lamps each
  signs = []; k = new G.Kit(.2); for (const s of [-1, 1]) { k.beam(m.steelg, [s * 20.5, Y, Z0 - 40], [s * 20.5, Y + 13, Z0 - 40], .6, .6); k.box(m.black, 2.6, 7.4, 1.2, s * 20.5, Y + 14, Z0 - 40, 0, 0, 0, .3); for (let i = 0; i < 3; i++) { const q = new T.Mesh(new T.CircleGeometry(.85, 24), new T.MeshBasicMaterial({ color: 0x080a0b })); q.position.set(s * 20.5, Y + 16.2 - i * 2.2, Z0 - 39.36); g.add(q); signs.push([i, q.material]); } } g.add(k.build(true));
  // the shield that stands up behind the jets
  shield = new T.Group(); k = new G.Kit(.2); for (let i = -2; i <= 2; i++) { k.box(m.steelg, 5.5, 18, .7, i * 5.7, 9, 0, 0, 0, 0, .2); k.box(m.black, 4.6, 7, .1, i * 5.7, 12, -.42, 0, 0, 0, 0); k.box(m.iron, 1, 17, 1.2, i * 5.7, 8.6, .8, 0, 0, 0, .1); } k.box(m.brass, 28, .5, .1, 0, 17.4, -.42, 0, 0, 0, 0); shield.add(k.build(true)); shield.position.set(0, Y + .1, Z0 + 15); g.add(shield);
  // the lift: a plate with a lit rim, and the shaft under the deck, only there while it is needed
  plat = new T.Group(); k = new G.Kit(.2); k.box(m.iron, 24, 1.2, 24, 0, -.62, 0, 0, 0, 0, .2); for (let i = -3; i <= 3; i++) k.box(m.steelg, 22, .06, .5, 0, .01, i * 3.3, 0, 0, 0, 0); for (const s of [-1, 1]) { for (let i = 0; i < 12; i++) k.box(i % 2 ? m.black : m.brass, 1.95, .08, 1, -11 + i * 2, .03, s * 11.4, 0, 0, 0, 0); k.box(m.steelg, 1.1, .5, 23, s * 5.2, .25, 0, 0, 0, 0, .1); k.box(lampM, .16, .1, 22, s * 11.7, .1, 0, 0, 0, 0, 0); } plat.add(k.build(true)); plat.position.set(0, Y, Z0); g.add(plat);
  shaft = new T.Group(); k = new G.Kit(.2); const D = 64, y0 = Y - D / 2; for (const [x, z, w, d] of [[0, -13.4, 28, 1], [0, 13.4, 28, 1], [-13.4, 0, 1, 28], [13.4, 0, 1, 28]]) k.box(m.steelg, w, D, d, x, y0 - .3, z, 0, 0, 0, .1); for (let i = 0; i < 9; i++) { const y = Y - 3 - i * 6.6; for (const s of [-1, 1]) { k.box(m.steelg, 26.4, 1.1, .5, 0, y, s * 12.8, 0, 0, 0, .1); k.box(m.steelg, .5, 1.1, 26.4, s * 12.8, y, 0, 0, 0, 0, .1); k.box(lampM, 7, .3, .12, 0, y - 1.6, s * 12.78, 0, 0, 0, 0); k.box(lampM, .12, .3, 7, s * 12.78, y - 1.6, 0, 0, 0, 0, 0); k.box(m.navy, 5.4, 4, .3, s * 8.6, y - 3.4, -12.8, 0, 0, 0, .2); } } for (const x of [-1, 1]) for (const z of [-1, 1]) k.box(m.brass, .7, D, .7, x * 12.3, y0, z * 12.3, 0, 0, 0, .1);
  shaft.add(k.build(true)); shaft.position.z = Z0; g.add(shaft);
  // the carriage: a flat sled, a shoe for each foot, a post that pushes
  sled = new T.Group(); k = new G.Kit(.2); k.box(m.navy, 12.8, .5, 7.6, 0, .75, .4, 0, 0, 0, .15); k.box(m.steelg, 2.2, 1, 9, 0, .8, .2, 0, 0, 0, .2); for (const s of [-1, 1]) { k.box(m.iron, 1.9, .7, 9, s * 5.2, .75, .2, 0, 0, 0, .15); k.box(m.black, 2.5, .3, 5.4, s * 2.3, 1.05, .1, 0, 0, 0, .05); for (const q of [-1, 1]) k.box(m.brass, .35, 1.1, 3.4, s * 2.3 + q * 1.45, 1.4, .3, 0, 0, 0, .1); k.box(m.steelg, 2.9, 1.3, .6, s * 2.3, 1.5, 3.1, .25, 0, 0, .15); k.beam(m.steelg, [s * 1.2, 1, 4], [s * 1.2, 3.6, 6.4], .5, .5); k.box(lampM, .5, .16, .1, s * 5.2, .85, -4.35, 0, 0, 0, 0); } sled.add(k.build(true)); g.add(sled);
  g.traverse(o => { if (o.isMesh && !o.isInstancedMesh) { o.castShadow = o.receiveShadow = true; } }); flash = new T.PointLight(0x9fd4ff, 0, 90, 1.3); g.add(flash); O.root.add(g); O.bodies.push({ o: g, x: 0, y: 0, z: 0 }); rest();
};
const rest = () => { sled.position.set(0, Y, Z0); plat.position.y = Y; shaft.visible = false; shield.rotation.x = H - .02; lights(-1, 0); flash.intensity = 0; };
const lights = (go, amt) => { for (let i = 0; i < bulbs.count; i++) { const n = i >> 1; let v = amt * .35; if (go >= 0) { const w = ((go * 26 - n) % 9 + 9) % 9; v += amt * Math.exp(-w * .7) * 2.4; } bulbs.setColorAt(i, tc.setRGB(.05 + v * .55, .06 + v * 1.05, .07 + v * 1.5)); } bulbs.instanceColor.needsUpdate = true; };
const sign = n => { for (const [i, m] of signs) m.color.setRGB(...(i !== n ? [.03, .035, .04] : [[3.2, .35, .2], [3, 1.6, .25], [.4, 3, 1.1]][n])); };
const OPR = '최지우 중위', say = (s, t) => { G.hud.radio(OPR, s, t); G.audio.play('radio', { gain: .5 }); };
/* begins from anywhere on the ship; done is called when the machine is free */
C.start = done => { if (C.on || !O.on || !root) return false; C.on = true; C.t = 0; C.st = 0; C.done = done; C.held = true; C.go = -1; C.v = 0; C.y = Y - DROP; C.z = Z0; C.line = [0, 0, 0, 0]; C.auto = 0; O.root.updateMatrixWorld(); shaft.visible = true; sign(0);
  Object.assign(P, { yaw: 0, aimYaw: 0, pitch: 0, aimPitch: 0, landed: true, formOn: false, form: 0, roll: 0, walk: 0, stride: 0 }); P.vel.set(0, 0, 0); G.skiff.leave(true); G.skiff.park(false); P.inp.look = false; P.hx = P.hy = 0; G.saga.seq = { k: 'cat', t: 0, yaw: 0, off: 0 }; G.hud.quiet(); G.hud.goal(''); G.hud.alert(''); G.mission.way = null; put(0); G.chase.cut(); G.black?.(1); G.audio.play('hatch', { gain: .7, rate: .8 }); G.audio.play('clamp', { gain: .5, rate: .8 }); say('이클립스 관제입니다. 우리엘 1, 사출 승강기로 올립니다.', 3.6); return true; };
C.stop = () => { if (!C.on && !C.glide) return; C.on = false; C.glide = 0; if (root) rest(); if (G.saga.seq?.k === 'cat') G.saga.seq = null; };
const put = dt => { const ox = O.X0 - K.ox, oz = O.X0 - K.oz; P.pos.set(ox, C.y + FEET + .75, oz + C.z); P.vel.set(0, 0, 0); sled.position.set(0, C.y, C.z); if (C.st < 2) plat.position.y = C.y; };
const press = i => { const p = !!(i.fire || i.t_fire || i.up || i.t_up || i.boost || i.t_boost || i.dash); const e = p && !C.held; C.held = p; return e; };
C.fly = (dt, i) => {
  if (!C.on) return false; const t = C.t += dt, go = press(i); G.saga.seq.t = t; G.saga.seq.st = C.st; G.saga.seq.g = C.go < 0 ? -1 : t - C.go; i.fire = i.dash = i.up = i.down = i.boost = false; P.aimYaw = cl(G.wrap(P.aimYaw), -.5, .5) * Math.exp(-1.6 * dt); P.aimPitch = cl(P.aimPitch, -.3, .5) * Math.exp(-1.6 * dt); P.boosting = false; const A0 = G.audio;
  if (C.st === 0) { // rising through the shaft
    if (go && t > .5) C.t = Math.max(t, UP - .7); const u = ss(0, UP, C.t); const y = Y - DROP * (1 - u); const n = Math.floor((Y - y) / 6.6); if (n !== C.n) { C.n = n; A0.play('relay', { gain: .4, rate: .6 }); P.kick(.03); } C.y = y; if (t > .2 && !C.hum) { C.hum = 1; A0.play('servoUp', { gain: .5, rate: .4 }); }
    if (C.t >= UP) { C.st = 1; C.y = Y; C.s0 = t; shaft.visible = false; P.kick(.35); P.sv -= 1.4; A0.play('clamp', { gain: .9 }); say('발판 고정 확인. 방호벽 올립니다.', 2.8); A0.play('servoUp', { gain: .5, rate: .55 }); G.av.say('Catapult connected.', 1, true); } put(dt);
  } else if (C.st === 1) { // checks: shoes, shield, track, thrust
    const q = t - C.s0; shield.rotation.x = H - .02 - (H - .42) * ss(.2, 1.5, q); [.1, 1.5, 2.2, 3.0].forEach((a, n) => { if (q > a && !C.line[n]) { C.line[n] = 1; A0.play(n === 3 ? 'ready' : 'fixed', { gain: .5 }); if (n === 2) { sign(1); A0.play('deckHorn', { gain: .5 }); } if (n === 3) { A0.play('jetOn', { gain: .6 }); P.kick(.12); } } }); lights(q > 2.2 ? 0 : -1, ss(1.7, 2.4, q)); if (q > 2.2) lights((q - 2.2) * .35, 1);
    if (q > 3.6) { C.st = 2; C.s0 = t; sign(2); C.held = true; say('진로 이상 없음. 우리엘 1, 원할 때 나가세요!', 3.4); A0.play('ready', { gain: .8 }); G.av.say('Clear for launch.', 1, true); } P.thr = q > 3 ? .3 : 0; put(dt);
  } else if (C.st === 2) { // the pilot's call
    const q = t - C.s0; lights(q * .45, 1); P.thr = .35; put(dt); if (go && q > .15 || q > 14) { C.st = 3; C.s0 = t; C.go = -1; A0.play('catCharge', { gain: .75, rate: 2.6 }); P.sv -= 1; }
  } else if (C.st === 3) { const q = t - C.s0; lights(q * 1.6, 1.5); P.thr = .4 + q * .5; P.kick(dt * 1.6); put(dt); if (q > 1.05) { C.st = 4; C.go = t; C.run = 0; A0.play('catLaunch', { gain: 1.1 }); A0.play('dash', { gain: .8 }); P.kick(.8); G.av.say('Launch.', 0, true); }
  } else { // the shot
    C.run += dt; const q = Math.min(C.run, RUN), z = Z0 - .5 * A * q * q; C.v = A * q; C.z = z; put(dt); P.vel.set(0, 0, -C.v); lights(2, 2); P.kick(dt * 2.6); P.thr = 1; P.boosting = true; flash.position.set(0, C.y + 9, C.z + 9); flash.intensity = 900;
    if (C.run > .02) for (const s of [-1, 1]) if (Math.random() < .7) G.fx.sparks({ x: P.pos.x + s * 5.2, y: C.y + .7, z: P.pos.z + 3 }, 3, [5, 3.2, 1.6], 40);
    if (C.run >= RUN) { C.on = false; C.glide = 7; C.gv = C.v; G.saga.seq = null; P.landed = false; P.airT = 0; P.pos.y += 1; P.vel.set(0, 6, -C.v); P.sv += 2.4; P.kick(.7); flash.intensity = 0; say('사출 성공! 다녀오세요, 우리엘 1.', 3.2); setTimeout(() => { if (root && !C.on) rest(); }, 2600); const f = C.done; C.done = null; f?.(); return true; }
  }
  return true;
};
/* after integration: the carriage decides where the machine is, not the floor under it */
C.hold = () => { if (!C.on) return; const v = P.vel.z; put(0); P.vel.z = v; P.landed = true; if (C.st >= 3) { P.spring = G.damp(P.spring, -1.7, 9, .02); P.sv = 0; } };
C.coast = dt => { const i = P.inp; if (C.glide <= 0 || C.on) return; C.glide -= dt; if (i.down || (i.mz || 0) < -.2 || !O.on) { C.glide = 0; return; } const k = Math.min(1, C.glide / 1.2), f = G.fwd(P.aimYaw, P.aimPitch), s = Math.max(C.gv *= Math.exp(-.12 * dt), P.vel.length()); P.vel.lerp(f.multiplyScalar(s), k); P.thr = Math.max(P.thr, k); };
/* what the glass shows: four checks, then one line, then the speed */
C.draw = ({ txt, line, cx, cy, k, C: W, A: AM, G: GR }) => { if (!C.on) return; const st = C.st, y = cy - 122 * k; if (st === 0) { txt('사출 승강기 상승 중', cx, y, 22 * k, '#fff', 'center', 700); txt(`갑판까지 ${Math.max(0, Math.round(Y - C.y))}m`, cx, y + 28 * k, 18 * k, W, 'center'); return; }
  if (st === 1) { txt('발진 점검', cx, y, 22 * k, '#fff', 'center', 700); ['발판 고정', '방호벽', '사출 궤도', '추진기'].forEach((n, i) => { const x = cx + (i - 1.5) * 118 * k, on = C.line[i]; txt(n, x, y + 32 * k, 17 * k, on ? '#fff' : W, 'center'); txt(on ? '정상' : '확인 중', x, y + 54 * k, 16 * k, on ? GR : AM, 'center', 700); }); return; }
  if (st === 2) { txt('발진 준비 완료', cx, y, 26 * k, GR, 'center', 700); txt(G.touch ? '발사 버튼을 누르면 사출' : '클릭 또는 스페이스로 사출', cx, y + 32 * k, 19 * k, '#fff', 'center'); return; } if (st === 3) { txt('사출', cx, y, 30 * k, AM, 'center', 700); return; } txt(Math.round(C.v * 3.6).toLocaleString(), cx, y, 46 * k, '#fff', 'center', 700); txt('km/h', cx, y + 30 * k, 18 * k, W, 'center'); };
})();
