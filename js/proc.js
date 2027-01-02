// proc.js : flying by procedure. The tower, the pad, how the feet met the ground, the ground crew at work, wind on the frame, and systems that trip and are switched back on by hand
(() => {
const T = window.THREE, G = window.G, P = G.player, K = G.korea, Z = G.simu, S = G.saga, X = G.proc = { wind: { d: 270, v: 3, gx: 0, gz: 0, g: 0 }, f: null, ap: null, sv: null, log: { v: 0, a: 0, m: 0, t: 0 } }, V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), v = V();
const quiet = () => G.state === 'play' && Z.world && !G.orbit.on && !Z.fight && !S.act && !S.seq && !G.enemies.length && P.alive && P.boot >= 4 && !G.catapult.on, TW = b => `${b.n.replace('국제', '').replace('공항', '')} 관제`, say = (b, s, t = 4.4) => G.hud.radio(TW(b), s, t);
const DIR = ['북', '북동', '동', '남동', '남', '남서', '서', '북서'], wtxt = () => `${DIR[Math.round(X.wind.d / 45) % 8]}풍 ${Math.max(1, Math.round(X.wind.v))}미터`;

/* ---------- the pad: a ring of lamps where the machine is meant to stand, and a lane of lamps that runs toward it ---------- */
let pad = null; const N = 30, build = b => {
  const q = G.wear.stand(b), g = new T.Group(), at = (x, z) => q.y ?? K.land(x, z), y0 = at(q.gx - K.ox, q.gz - K.oz), geo = new T.CylinderGeometry(.16, .3, .34, 12).translate(0, .3, 0), M = [new T.MeshBasicMaterial({ color: new T.Color(1.4, 7.5, 4.4) }), new T.MeshBasicMaterial({ color: new T.Color(8, 4.4, 1) })], L = new T.InstancedMesh(geo, M[0], N), R = new T.InstancedMesh(geo, M[1], 24), m = new T.Matrix4(), a = q.ry || 0;
  for (let i = 0; i < N; i++) { const t = i / N * 6.283, x = Math.cos(t) * 18, z = Math.sin(t) * 18; L.setMatrixAt(i, m.makeTranslation(x, at(q.gx + x - K.ox, q.gz + z - K.oz) - y0 + .25, z)); }
  for (let i = 0; i < 24; i++) { const u = i % 2 ? 9 : -9, w = q.y ? 23 + (i >> 1) * 3.6 : 34 + (i >> 1) * 15, x = u * Math.cos(a) + w * Math.sin(a), z = -u * Math.sin(a) + w * Math.cos(a); R.setMatrixAt(i, m.makeTranslation(x, at(q.gx + x - K.ox, q.gz + z - K.oz) - y0 + .25, z)); } L.frustumCulled = R.frustumCulled = false; g.add(L, R); G.scene.add(g); return { b, q, g, y0, R, L, m };
};
const off = () => { if (pad) { G.scene.remove(pad.g); pad.L.dispose(); pad.R.dispose(); pad.L.geometry.dispose(); pad = null; } };

/* ---------- wind: a slow mean and passing gusts. The frame leans on it, light in clear air, hard in rain and close to the ground of a storm ---------- */
let gT = 2; const wind = dt => {
  const w = X.wind, R = G.weather.rain || 0; w.d = (w.d + Math.sin(G.time * .011) * dt * .8 + 360) % 360; w.v = G.damp(w.v, 2.4 + 9 * (G.weather.w || 0) + Math.sin(G.time * .05) * 1.4, .2, dt);
  if ((gT -= dt) < 0) { gT = 2.5 + Math.random() * 5; w.to = (Math.random() * .7 + .3) * (Math.random() < .5 ? -1 : 1); } w.to = G.damp(w.to || 0, 0, .7, dt); w.g = G.damp(w.g, w.to, 2.2, dt);
  if (P.landed || G.orbit.on || !G.sim || S.seq || P.boot < 4) return; const s = (.35 + w.v * .13) * (Z.fight ? .35 : 1) * (1 - G.smooth(2500, 6000, P.pos.y)), a = w.d * Math.PI / 180; P.vel.x += -Math.sin(a) * s * w.g * 5 * dt; P.vel.z += Math.cos(a) * s * w.g * 5 * dt; P.yr += w.g * s * .05 * dt; P.roll += w.g * s * .03 * dt * 6; if (R > .3 && Math.random() < dt * .5) P.kick(.12);
};

/* ---------- arrival, landing grade, service ---------- */
const STEP = [['지상 전원 연결', 'switch'], ['장갑판 교체', 'crash'], ['탄약과 미사일 적재', 'servoUp'], ['추진기 점검', 'joint'], ['정비 완료. 출격 가능', 'coin']]; let far = false, vy = 0, air = false;
const dist = q => Math.hypot(P.pos.x + K.ox - q.gx, P.pos.z + K.oz - q.gz);
const serve = () => { X.sv = { i: 0, t: 1.4, h: { ...P.hp } }; };
X.serve = () => { if (!pad) return false; serve(); return true; };
const service = dt => {
  const s = X.sv; if (!s) return; if (!P.landed || P.vel.length() > 7) { if (s.i < 4) G.hud.alert('정비 중단. 멈춰 서면 다시 시작'); X.sv = s.i < 4 ? s : null; s.t = 2; if (dist(pad?.q || { gx: 1e9, gz: 1e9 }) > 150) X.sv = null; return; }
  if (s.i > 0 && s.i < 4) { if (s.i === 1) for (const p in P.hp) P.hp[p] = Math.min(G.PARTS[p][1], P.hp[p] + G.PARTS[p][1] * dt * .55); if (Math.random() < dt * (s.i === 1 ? 7 : 2)) { v.set((Math.random() - .5) * 7, Math.random() * 9 - 6, -2 + Math.random() * 4).applyQuaternion(P.q).add(P.pos); G.fx.sparks(v, 5, [4, 2.4, .8], 9); } }
  if ((s.t -= dt) > 0) return; const [n, a] = STEP[s.i]; G.hud.alert(n); G.audio.play(a, { gain: a === 'crash' ? .22 : .5, rate: a === 'crash' ? 1.7 : 1 }); P.sv -= .5; s.t = [2, 2.2, 2, 1.8][s.i]; if (s.i === 2) S.kit.load(); if (++s.i > 4) { S.kit.heal(); G.melt.close(P.mech); G.wear.wash(P.mech); X.sv = null; }
};
const tower = dt => {
  if (!quiet()) { if (!Z.world || G.orbit.on) off(); X.ap = null; return; } const b = S.nearBase(), q = G.wear.stand(b), d = dist(q); if (pad && (pad.b !== b || d > 3600)) off(); if (!pad && d < 3000 && K.ready()) pad = build(b); if (d > 2600) far = true; const L = X.log;
  if (pad) { const p = pad; p.g.position.set(q.gx - K.ox, p.y0, q.gz - K.oz); const n = 11 - Math.floor(G.time * 14) % 16; p.R.count = 24; p.L.material.color.setRGB(.5, 2.6, 1.5).multiplyScalar(P.landed && d < 18 ? .35 : 1); p.R.material.color.setRGB(2.8, 1.5, .3).multiplyScalar(n >= 0 ? .5 + .5 * n / 11 : .4); }
  if (!P.landed) { L.t += dt; L.v = Math.max(L.v, P.vel.length()); L.a = Math.max(L.a, P.pos.y); if (far && d < 2200 && P.pos.y < 1600 && !X.ap && P.vel.length() < 420) { X.ap = 'in'; far = false; say(b, `우리엘 1, 착지를 허가합니다. ${wtxt()}. 초록 표시등 안으로 내려오세요.`, 5); } if (X.ap === 'in' && d > 2700) { X.ap = null; far = true; } if (!X.ap && !X.out && d < 500 && P.alt > 25 && L.t < 9) { X.out = true; say(b, `이륙 확인. ${wtxt()}. 다녀오십시오.`, 3.4); } vy = -P.vel.y; air = true; }
  else { if (air) { air = false; if (pad && d < 160) { grade(Math.max(0, vy), d); } if (d < 400) X.out = false; Object.assign(L, { v: 0, a: 0, t: 0 }); } }
};
const grade = (s, d) => { if (X.ap !== 'in') return; const L = X.log, g = s < 9 && d < 18 ? 'A' : s < 18 && d < 40 ? 'B' : s < 34 ? 'C' : 'D', c = { A: 300, B: 150, C: 50, D: 0 }[g]; X.ap = null; X.last = g; if (c) G.gear.earn(c, `착지 ${g}`);
  S.card = { a: `착지 ${g}${c ? `   +${c} C` : ''}`, b: `접지 속도 ${s.toFixed(1)} m/s,  중심에서 ${Math.round(d)} m`, c: `비행 ${Math.floor(L.t / 60)}분 ${Math.round(L.t % 60)}초,  최고 ${Math.round(L.v * 3.6).toLocaleString()} km/h,  최대 고도 ${Math.round(L.a).toLocaleString()} m`, t: 5.5, y: .42 };
  say(pad.b, { A: '완벽한 착지입니다. 정비반이 갑니다.', B: '좋은 착지입니다. 정비반이 갑니다.', C: '착지 확인. 다음에는 표시등 안쪽으로 부탁합니다.', D: '너무 거칩니다! 다리부터 점검하겠습니다.' }[g]); G.audio.play('quest', { gain: c > 100 ? .5 : .2 }); if (g === 'D' && P.hp.leg > 20) P.hp.leg -= 8; serve(); };

/* ---------- systems that trip after a hard hit. They come back by themselves, or at once when the pilot resets them ---------- */
const TRIP = { gyro: ['자세 제어기 정지', '자세 제어기', 'Stabilizer offline.'], jet: ['추진 밸브 고착', '추진 밸브', 'Thruster fault.'], lock: ['조준 계산기 정지', '조준 계산기', 'Fire control offline.'] }; let fc = 0;
const trip = id => { X.f = { id, t: 18, r: 0 }; fc = 26; const n = TRIP[id]; G.hud.alert(`${n[0]}. ${G.touch ? '왼쪽 화면을 눌러' : G.keys.name('fix') + '로'} 재가동`); G.av.say?.(n[2], 6); G.audio.play('liftFail', { gain: .45 }); }; X.trip = trip;
const h0 = P.hurt; P.hurt = (d, dir, type) => { const s0 = G.stats.taken; h0(d, dir, type); if (G.stats.taken - s0 > 7 && !(G.sim && G.simu.world && !S.data().done.length) && P.alive && !X.f && fc <= 0 && !G.duel.only() && type !== 'stream' && Math.random() < .28) trip(['gyro', 'jet', 'lock'][Math.random() * 3 | 0]); };
const r0 = G.av.repair; G.av.repair = p => { const f = X.f; if (!f || P.boot < 4) return r0(p); if (!f.r) { f.r = 1; G.pilot.tap?.(1, -.30, -.17, -.545); G.audio.play('switch', { gain: 1, rate: .8 }); } };
const systems = dt => { fc -= dt; const f = X.f; if (!f) return; f.t -= dt; if (f.r) f.r = f.r - dt * 1.25 || -1; if (f.r < 0 || f.t < 0 || !P.alive) { X.f = null; if (P.alive) { G.hud.alert(`${TRIP[f.id][1]} 정상`); G.audio.play('boot4', { gain: .35 }); } return; }
  if (f.id === 'gyro') { P.yr += Math.sin(G.time * 2.1) * 1.5 * dt; P.pr += Math.sin(G.time * 1.37) * .9 * dt; P.roll += Math.sin(G.time * 1.1) * .32 * dt; } else if (f.id === 'jet') { P.prop = Math.max(0, P.prop - 4 * dt); if (Math.random() < dt * 5) { v.set(1.4, 1, 2.2).applyQuaternion(P.q).add(P.pos); G.fx.sparks(v, 5, [4, 2, .6], 14); } } else if (P.painting) P.paint += dt * .6; };
X.fault = () => X.f && [X.f.r ? `${TRIP[X.f.id][1]} 재가동 중` : TRIP[X.f.id][0], G.touch ? '누르기' : `${G.keys.name('fix')} 재가동`, '#ffb454'];

X.update = dt => { if (G.state !== 'play') return; if (!P.alive) { X.f = X.sv = X.ap = null; } systems(dt); if (G.sim) { wind(dt); tower(dt); service(dt); } else if (pad) off(); };
X.reset = () => { X.f = X.sv = X.ap = null; X.out = false; far = false; air = false; off(); };
/* on the glass: only while coming in to land */
const hud0 = S.hud; S.hud = (x, W, h, txt, k, prj, cx, cy, look) => { hud0(x, W, h, txt, k, prj, cx, cy, look); if (X.ap !== 'in' || !pad || P.landed || S.card || look) return; const q = pad.q, d = dist(q); if (d > 1500) return; const p = prj(v.set(q.gx - K.ox, pad.y0 + 1, q.gz - K.oz)), s = Math.max(0, -P.vel.y), c = s < 9 ? '#7be8a2' : s < 18 ? '#ffb454' : '#ff5f4d';
  if (p.on && p.y < h * .8) { const r = Math.max(9, Math.min(90, 1500 / Math.max(20, d) * 6)) * k; x.strokeStyle = '#7be8a2'; x.lineWidth = 2 * k; x.beginPath(); x.ellipse(p.x, p.y, r, r * .42, 0, 0, 7); x.stroke(); txt(`${Math.round(d)} m`, p.x, p.y - r * .42 - 12 * k, 14 * k, '#7be8a2', 'center', 700); }
  if (P.alt < 260) txt(`하강 ${s.toFixed(0)} m/s   높이 ${Math.round(P.alt)} m`, W / 2, h * .32, 18 * k, c, 'center', 700); };
})();
