// skiff.js : the carrier. One machine alone is too slow for the long hauls, so it calls a flying deck, stands on it and is carried
(() => {
const T = window.THREE, G = window.G, P = G.player, K = G.korea, O = G.orbit, Z = G.simu, cl = G.clamp, X = G.skiff = { st: 'off', on: false, open: 0, rush: 0 }, V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), RIDE = .55, DECK = -8 + RIDE, COME = 1.9;
let g = null, t = 0, then = null, hint = 0, solo = 0, low = 0; const a = V(), b = V(), q0 = new T.Quaternion(), eu = new T.Euler(), UP = V(0, 1, 0), from = V(), home = { x: 0, y: 0, z: 0 }, vel = V();
const body = () => { if (!g) { g = O.carrier(); g.traverse(m => { if (m.isMesh && m.name !== 'plume') { m.castShadow = true; m.receiveShadow = true; } }); } if (!g.parent) G.scene.add(g); return g; };
/* the exhaust follows the throttle: what the pilot asks for, and the push it takes to change speed. Coasting shows nothing but a faint glow */
let thr = 0; const jets = (k, dt = .016) => { thr += (k - thr) * (1 - Math.exp(-(k > thr ? 7 : 3.2) * dt)); X.thr = thr; O.burn(g, thr); };
const drive = s => { if (s) return s.k === 'down' ? .1 : .3; const i = P.inp, ask = Math.min(1, Math.max(0, i.mz || 0) + Math.abs(i.mx || 0) * .35 + (i.up ? .4 : 0)), f = a.set(0, 0, -1).applyQuaternion(P.mech.root.quaternion), v = P.vel.length(); const acc = Math.max(0, b.copy(P.acc).dot(f)) / 90; return cl(ask * (.34 + .16 * Math.min(1, v / 300)) + acc * .5 + (P.boosting && ask ? .35 : 0) + .3 * (P.rush || 0) * ask, 0, 1); };
const seat = o => { o.copy(P.mech.root.position); o.add(a.set(0, DECK + (P.squat || 0), 0).applyQuaternion(P.mech.root.quaternion)); return o; }; // the soles rest on the plates
X.body = () => g; X.can = () => G.sim && Z.world && P.boot >= 4 && P.alive && !Z.dock && !Z.hold && !G.saga.seq;
/* call it in: it comes from astern and low, and slips under the feet */
X.call = f => { if (X.st === 'come' || X.on) { if (f) then = f; return true; } if (!X.can()) return false; then = f || null; start(); G.hud.alert('탑승기 접근 중'); return true; };
const start = () => { body().visible = true; X.st = 'come'; t = 0; P.formOn = false; from.set(26, P.landed ? 30 : -34, 210); G.audio.play('dash', { gain: .8, rate: .6 }); };
const board = () => { X.st = 'on'; X.on = true; t = 0; low = 0; if (P.landed) { P.landed = false; P.airT = 0; } P.vel.y = Math.max(P.vel.y, P.alt < 12 ? 24 : 0); P.sv -= 3; P.kick(.35); G.audio.play('clang', { gain: .9 }); G.audio.play('servoUp', { gain: .6 }); if (!G.saga.seq) G.hud.alert('탑승 완료'); };
X.leave = quiet => { then = null; if (X.st === 'off' || X.st === 'leave') return; const was = X.on; X.on = false; X.st = 'leave'; t = 0; P.rush = 0; if (g) { home.x = g.position.x + K.ox; home.y = g.position.y; home.z = g.position.z + K.oz; } vel.copy(P.vel); if (was && !quiet) { G.audio.play('hatch', { gain: .6 }); G.hud.alert('탑승기에서 내림'); } };
X.toggle = () => { if (G.swift.me() && X.st === 'off') { P.inp.morph = true; return; } /* this one is its own carrier */ if (X.on || X.st === 'come') { if (X.on && !P.landed) P.vel.y = Math.max(P.vel.y, 16); X.leave(); } else if (!X.call()) G.audio.play('liftFail', { gain: .4 }); };
X.reset = () => { X.st = 'off'; X.on = false; X.open = 0; X.rush = 0; then = null; solo = 0; if (g) { g.visible = false; O.open(g, 0); g.parent?.remove(g); } };
/* the dive: no asking, it is simply there */
X.dive = () => { if (!X.on && X.st !== 'come') start(); };
/* beside the machine in the bay, so the heat gear can be seen going on */
X.park = on => { if (X.on) return; if (on) { body().visible = true; X.st = 'park'; } else if (X.st === 'park') X.reset(); };

/* flight on the deck. The ordinary step has already worked out climb and drop */
X.fly = (dt, i, old) => {
  const busy = i.melee || P.mel >= 0 || i.morph || P.formOn; if (busy) { X.leave(true); return; }
  const mx = i.mx || 0, mz = i.mz || 0, any = Math.abs(mx) + Math.abs(mz) > .05, y = P.aimYaw, c = Math.cos(P.aimPitch), top = (Z.fight ? 200 : 310) * (1 + .08 * (P.upEng || 0)) * (P.boosting ? 1.35 : 1), k = 1 - Math.exp(-(any ? 2.4 : 1.7) * dt);
  b.set(-Math.sin(y) * c * mz + Math.cos(y) * mx, Math.sin(P.aimPitch) * mz, -Math.cos(y) * c * mz - Math.sin(y) * mx); if (b.lengthSq() > 1) b.normalize(); b.multiplyScalar(any ? top : 0); P.vel.x = old.x + (b.x - old.x) * k; P.vel.z = old.z + (b.z - old.z) * k; if (!i.up && !i.down) P.vel.y = old.y + (b.y - old.y) * k;
  // it keeps clear of the ground by itself; held down at the bottom it lets the machine step off
  if (!O.on) { if (i.down && P.alt < 16) { low += dt; if (low > .12) X.leave(); } else { low = 0; if (P.alt < 13) P.vel.y = Math.max(P.vel.y, (13 - P.alt) * 3.2); } }
};
/* runs right after the machine is placed, so the deck never trails it at speed */
X.sit = () => {
  if (!g || !g.parent) return; if (!P.alive) { X.reset(); return; } if (X.st === 'on') { seat(g.position); g.quaternion.copy(P.mech.root.quaternion); return; } if (X.st !== 'come') return;
  const u = cl(t / COME, 0, 1), e = (1 - u) ** 2.2; seat(b); a.copy(from).multiplyScalar(e).applyAxisAngle(UP, P.yaw); g.position.copy(b).add(a); if (!O.on) g.position.y = Math.max(g.position.y, K.land(g.position.x, g.position.z) + 1.9);
  g.quaternion.setFromEuler(eu.set(-.12 * e, P.yaw, -1.2 * e * (1 - e), 'YXZ'));
};
X.update = dt => {
  if (!G.sim || !Z.world) { if (X.st !== 'off') X.reset(); return; }
  if (!P.alive && X.st !== 'off') X.reset(); const s = G.saga.seq;
  if (P.boosting && !P.landed && !X.on && !Z.fight && !s && !G.saga.act && X.st === 'off') { solo += dt; if (solo > 3 && G.time > hint) { hint = G.time + 180; if (!P.formOn) G.hud.alert(G.swift.me() ? `${G.touch ? '탑승기 버튼' : G.keys.name('ride')}로 변형하면 탑승기 없이 고속으로 비행합니다` : `${G.touch ? '탑승기 버튼' : G.keys.name('ride')}로 탑승기를 부르면 훨씬 빨라집니다`); } } else solo = 0;
  if (X.st === 'off') return; body(); t += dt;
  const wide = s && s.k === 'down' && !s.shed ? G.smooth(1.9, 3.4, s.t) : 0; if (s && s.shed) X.open = 0; X.open = G.damp(X.open, X.st === 'park' ? (G.saga.data().shield ? 1 : 0) : wide, 5, dt); O.open(g, X.open);
  if (X.st === 'park') { g.quaternion.setFromEuler(new T.Euler(0, P.yaw, 0)); g.position.set(-13, 0, -2).applyQuaternion(g.quaternion).add(P.pos); g.position.y = P.pos.y - 5.4; jets(0, dt); return; }
  if (X.st === 'come' || X.st === 'on') X.sit();
  if (X.st === 'come') { jets(1 - .85 * G.smooth(.35, .95, t / COME), dt); if (P.alive && t >= COME) board(); }
  else if (X.st === 'on') { jets(drive(s), dt); if (then && t > .7) { const f = then; then = null; f(); } }
  else if (X.st === 'leave') { vel.addScaledVector(G.fwd(P.yaw, .25, a), 190 * dt); home.x += vel.x * dt; home.y += vel.y * dt; home.z += vel.z * dt; g.position.set(home.x - K.ox, home.y, home.z - K.oz); g.quaternion.slerp(q0.setFromEuler(new T.Euler(.22, P.yaw, .3, 'YXZ')), 1 - Math.exp(-2 * dt)); jets(1, dt); if (t > 5) X.reset(); }
};
})();
