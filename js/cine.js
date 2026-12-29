// cine.js : short scenes played with the real machines in the real place. A list of camera moves, a line under each, any key to skip
(() => {
const T = window.THREE, G = window.G, K = G.korea, O = G.orbit, P = G.player, Z = G.simu, S = G.saga, V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), R = (a, b) => a + Math.random() * (b - a), C = G.cine = { on: false, n: 0 }, sm = (a, b, x) => G.smooth(a, b, x);
const el = document.createElement('section'); el.id = 'cine'; el.hidden = true; el.innerHTML = '<div><small></small><p></p></div><em></em><span></span>'; document.getElementById('stage').after(el);
const who = el.querySelector('small'), ln = el.querySelector('p'), big = el.querySelector('em'), hint = el.querySelector('span');
let L = null, i = 0, t = 0, dark = 0, keep = '', done = null, age = 0, step = 0; const a = V(), b = V(), c = V(), rt = V(), fw = V(), UP = V(0, 1, 0);
const b0 = Z.busy; Z.busy = () => C.on || b0();
const put = s => { t = 0; step = 0; el.classList.remove('say', 'big'); const [w, s2] = s.say || []; if (s2) { who.textContent = w || ''; ln.textContent = s2; void el.offsetWidth; el.classList.add('say'); } if (s.big) { big.innerHTML = `<b>${s.big[0]}</b>${s.big[1] || ''}`; el.classList.add('big'); } s.on?.(); if (s.cut !== 0) dark = Math.max(dark, .55); };
const end = () => { if (!C.on) return; C.on = false; L.forEach(s => s.off?.()); L = null; el.hidden = true; el.classList.remove('say', 'big'); document.body.classList.remove('cine'); G.view = keep || 'cockpit'; if (G.view !== 'cockpit') G.chase.cut(); G.black?.(.8); G.regrab?.(); const f = done; done = null; f?.(); };
C.stop = () => { if (C.on) { done = null; end(); } };
/* a scene is remembered, so a second try at a quest goes straight to the fight */
C.play = (id, list, f) => { const D = S.data(); if (C.on || window.__TEST && !window.__CINE || localStorage.getItem('im-cine') === '0' || id && (D.cut ||= []).includes(id)) { f?.(); return false; } if (id) { D.cut.push(id); S.save(); } L = list; i = 0; age = 0; done = f; keep = G.view; C.on = true; C.n++; G.view = 'drone'; P.inp.look = false; el.hidden = false; el.classList.remove('board'); hint.textContent = G.touch ? '누르면 넘기기' : '아무 키나 누르면 넘기기'; document.body.classList.add('cine'); G.audio.silence?.(); G.hud.wipe(); G.hud.quiet(); dark = 1; put(L[0]); return true; };
/* a line under the boarding scene */
C.sub = (w, s) => { if (w === undefined) { el.hidden = true; el.classList.remove('say', 'board'); return; } el.hidden = false; el.classList.remove('say', 'big'); el.classList.add('board'); if (s) { who.textContent = w; ln.textContent = s; void el.offsetWidth; el.classList.add('say'); } };
C.wait = function* (id, list) { if (C.play(id, list)) yield () => !C.on; };
const skip = () => { if (age > .5) end(); }, key = e => { if (!C.on || G.state !== 'play') return; e.preventDefault(); e.stopImmediatePropagation(); if (e.type === 'keydown' && !e.repeat) skip(); }; addEventListener('keydown', key, true); addEventListener('keyup', key, true); for (const n of ['mousedown', 'pointerdown']) addEventListener(n, e => { if (C.on && G.state === 'play') { e.stopImmediatePropagation(); if (n === 'pointerdown') skip(); } }, true); addEventListener('mousemove', e => { if (C.on) e.stopImmediatePropagation(); }, true);
/* places are given as right, up, forward of whatever the shot is about */
const frame = (o, y) => { fw.set(-Math.sin(y), 0, -Math.cos(y)); rt.set(Math.cos(y), 0, -Math.sin(y)); return o; }, at = (o, p, out) => out.copy(o).addScaledVector(rt, p[0]).addScaledVector(UP, p[1]).addScaledVector(fw, p[2]);
const mix = (u, v, k, o) => { for (let n = 0; n < 3; n++) o[n] = u[n] + (v[n] - u[n]) * k; return o; }, m1 = [0, 0, 0], m2 = [0, 0, 0];
C.step = dt => {
  age += dt; t += dt; G.time += dt; const s = L[i], cam = G.camera, k0 = Math.min(1, t / s.d), k = s.ease === 0 ? k0 : .35 * k0 + .65 * sm(0, 1, k0), base = typeof s.o === 'function' ? s.o() : s.o || P.pos, y = s.yaw ?? P.yaw;
  if (s.live !== 0) { P.mech.root.visible = true; P.place(); P.pose(dt); P.mech.root.updateMatrixWorld(); } s.tick?.(dt, t, k); if (O.on) K.stream();
  frame(base, y); at(base, mix(s.a, s.b || s.a, k, m1), a); at(base, mix(s.ta || [0, 0, 0], s.tb || s.ta || [0, 0, 0], k, m2), b); const sh = (s.shake || .10) * .02 * a.distanceTo(b) * .05; a.x += Math.sin(G.time * 1.7) * sh; a.y += Math.sin(G.time * 2.3 + 1) * sh; if (!O.on) { const f = Math.max(K.land(a.x, a.z), K.floor(a.x, a.z, a.y + 6) || -1e5) + 1.3; if (a.y < f && f < 1e5) a.y = f; }
  cam.position.copy(a); cam.up.set(0, 1, 0); cam.fov = (s.fov || 42) + ((s.fov2 || s.fov || 42) - (s.fov || 42)) * k; cam.lookAt(b); if (s.roll) cam.rotateZ(s.roll * (1 - k)); cam.updateProjectionMatrix(); cam.updateMatrixWorld();
  dark = Math.max(0, dark - dt * 2.2); G.black?.(Math.max(dark, i === L.length - 1 ? sm(s.d - .5, s.d - .05, t) : 0)); G.world.update(dt, cam, null); G.fx.update(dt, cam); G.burn?.idle?.(dt);
  if (t >= s.d) { if (++i >= L.length) end(); else put(L[i]); }
};
/* falling stars: far off, over whatever the camera looks at */
let mt = 0; C.meteors = (dt, rate = 3, far = 1500, up = 520) => { if ((mt -= dt) > 0) return; mt = R(.4, 1.6) / rate; const cam = G.camera; cam.getWorldDirection(c); const y = Math.atan2(-c.x, -c.z) + R(-.6, .6), d = far * R(.8, 1.3), x = cam.position.x - Math.sin(y) * d, z = cam.position.z - Math.cos(y) * d, h = cam.position.y + up * R(.6, 1.5), vx = R(-160, 160), vy = -R(150, 260), vz = R(-60, 60), l = R(1, 1.9); for (let n = 0; n < 16; n++) { const q = n / 16; G.fx.fire.add({ x: x - vx * q * .34, y: h - vy * q * .34, z: z - vz * q * .34, vx, vy, vz, life: l, s0: (1 - q) * 9 + 1, s1: 1, a: 1 - q * .9, c: n ? [3.2, 1.6, .55] : [5, 4.4, 3.4] }); } };
C.eyes = v => { const m = P.mech; if (m.eye?.material?.emissiveIntensity !== undefined) m.eye.material.emissiveIntensity = v; };

const st = S.still; S.still = dt => { if (C.on) return C.step(dt); return st(dt); }; const s0 = S.stop; S.stop = () => { C.stop(); s0(); };
const { OP, CO, BA } = S.kit, A = () => G.audio, X = O.X0;
/* ---------- the scenes ---------- */
const ship = () => V(X - K.ox, 0, X - K.oz), hel = () => V(X + O.HELIOS[0] - K.ox, O.HELIOS[1], X + O.HELIOS[2] - K.oz);
C.SCENES = {
  open: () => [
    { d: 6, a: [-520, 330, 900], b: [-330, 210, 720], ta: [260, 260, -500], tb: [120, 190, -400], fov: 50, fov2: 44, big: ['제로 데이로부터 3년', '테라 궤도방위군 지상 기지'], tick: dt => C.meteors(dt, 5, 1500, 380), on: () => A().play('bigboom', { gain: .25, rate: .4 }) },
    { d: 5, a: [9, -7, 17], b: [5.5, 4, 19], ta: [0, -6, 0], tb: [0, 4.5, 0], fov: 40, say: [CO, '원격 조종은 전부 막혔다. 그래서 저 안에는 사람이 타야 한다.'], on: () => A().play('servoUp', { gain: .4, rate: .5 }) },
    { d: 5.4, a: [7, 0, -17], b: [5, 1.5, -20], ta: [10, 26, 120], tb: [6, 34, 120], fov: 50, say: [OP, '우리엘 1, 들리세요? 떨어지는 불빛이 또 늘었어요. 오늘은 우리 쪽이 아니면 좋겠어요.'], tick: dt => C.meteors(dt, 7, 1300, 420) },
    { d: 4.2, a: [2.8, 3.4, 11], b: [1, 4.4, 8.6], ta: [0, 3.6, 0], tb: [0, 4, 0], fov: 30, fov2: 24, say: [CO, 'TA-07 아크라이트, 기동을 허가한다. 깨워라.'], on: () => A().play('chargeUp', { gain: .5, rate: .8 }) }],
  ship: () => { const o = ship; return [
    { d: 6, o, yaw: 0, a: [420, 120, 460], b: [300, 70, 330], ta: [0, 10, 0], tb: [0, 20, 40], fov: 44, big: ['모함 이클립스', '지구 상공 250km'] },
    { d: 5, o, yaw: 0, a: [-120, 34, 330], b: [-90, 60, 150], ta: [0, 30, 0], tb: [0, 40, 60], fov: 50, say: [CO, '승무원 412명. 3년째 아무도 땅을 밟지 못했다.'] },
    { d: 4.8, a: [-9, 3, 18], b: [-14, 7, 14], ta: [0, 2, 0], tb: [0, 3, 0], fov: 40, say: [OP, '저 아래 어두운 곳이 전부 정전 구역이에요. 우리가 켜야 할 불이에요.'] }]; },
  helios: () => [
    { d: 6, o: hel, yaw: 0, a: [900, 420, 1500], b: [600, 260, 1000], ta: [0, 0, 0], fov: 46, big: ['태양광망 헬리오스', '지구 전력의 70%가 이곳에서 내려갔다'] },
    { d: 5, a: [8, 4, -20], b: [13, 6, -17], ta: [0, 2, 60], fov: 44, say: [OP, '이렇게 큰데 불빛이 하나도 없어요. 아르고스 사람들이 십 년 동안 지은 곳이래요.'] }],
  bael: e => [
    { d: 4.6, o: () => e.pos, yaw: e.yaw0, live: 1, a: [10, -5, 24], b: [6, 3, 20], ta: [0, -4, 0], tb: [0, 4, 0], fov: 38, say: [BA, '나는 헬리오스에서 태어났다. 너희가 태양이라고 부르는 그 철골 위에서.'], on: () => A().play('servoUp', { gain: .5, rate: .45 }) },
    { d: 4.4, o: () => e.pos, yaw: e.yaw0, a: [-8, 7, -20], b: [-5, 6, -16], ta: [4, 2, 90], tb: [2, 1, 90], fov: 36, say: [BA, '검을 뽑아라, 우리엘 1. 이름은 끝난 뒤에 묻겠다.'] },
    { d: 2.4, a: [3.4, 3.6, 12], b: [1.6, 4.4, 9], ta: [0, 3.8, 0], fov: 30, on: () => A().play('chargeUp', { gain: .5 }) }],
  fall: e => { let n = 0; const bit = (dt, t, r) => { if ((n -= dt) < 0) { n = r; const q = e.pos.clone().add(V(R(-3, 3), R(-3, 5), R(-3, 3))); G.fx.sparks(q, 14); if (Math.random() < .5) { G.fx.boom(q, .3); A().play('clang', { pos: q, gain: .6 }); } } }; return [
    { d: 3, o: () => e.pos, yaw: e.yaw0, a: [15, 5, 27], b: [9, 4, 21], ta: [0, 1, 0], tb: [0, 2, 0], fov: 38, say: [e.name, '...여기까지군. 네 이름을, 말해 봐라.'], tick: (dt, t) => bit(dt, t, .32) },
    { d: 2.6, a: [-5, 2, -17], b: [-4, 3, -14], ta: [3, 3, 90], fov: 40, tick: (dt, t) => bit(dt, t, .16) }]; },
  kerg: e => [
    { d: 4.8, o: () => e.pos, yaw: e.yaw0, a: [18, -24, 62], b: [10, -14, 48], ta: [-6, 0, 0], tb: [-5, 6, 0], fov: 46, big: ['케르고그모스', '헬리오스의 전력을 마시는 지휘기'], on: () => A().play('bigboom', { gain: .7, rate: .5 }) },
    { d: 4.4, o: () => e.pos, yaw: e.yaw0, a: [-70, 30, 80], b: [-46, 22, 66], ta: [0, 14, 0], fov: 42, say: [OP, '안에 생체 신호가 하나 있어요. 그런데... 3년 전부터 잠든 적이 없어요.'] },
    { d: 3.6, a: [-7, 5, -19], b: [-5, 5, -16], ta: [2, 3, 90], fov: 42, say: [CO, '그 사람도 이제 쉬게 해 줘라. 전투를 허가한다.'] }],
  end: () => [
    { d: 6, a: [40, 24, 60], b: [22, 12, 38], ta: [0, 0, 0], fov: 46, say: [OP, '전력 수치가 올라가요. 부산, 대전, 서울... 불이 돌아오고 있어요.'], tick: dt => C.meteors(dt, 6, 1200, 100) },
    { d: 6, a: [5, 4, -14], b: [4, 5, -18], ta: [0, -20, 90], tb: [0, -34, 90], fov: 50, say: ['동생의 문자', '지금 온 동네 사람들이 옥상에 나와 있어. 유성우가 이렇게 밝은 건 처음이래. 거기서도 보여?'], tick: dt => C.meteors(dt, 9, 1100, 120) },
    { d: 6.5, a: [2.4, 4.4, 11], b: [6, 6, 26], ta: [0, 3.8, 0], tb: [0, 2, 0], fov: 32, fov2: 40, big: ['유성우 예보', '그들은 이제 안다. 그 불빛 속에 사람이 있었다는 것을.'], tick: dt => C.meteors(dt, 5, 1300, 200) }]
};
C.face = e => { e.yaw0 = Math.atan2(-(P.pos.x - e.pos.x), -(P.pos.z - e.pos.z)); e.root.rotation.set(0, e.yaw0, 0); e.root.updateMatrixWorld(); }; C.list = () => { const D = S.data(), c = D.cut || []; return (O.on ? [['ship', '모함 이클립스', 'm2'], ['helios', '태양광망 헬리오스', 'm3'], ['end', '유성우 예보', 'm6']] : [['open', '지상 기지의 아침', '']]).filter(([k, , q]) => c.includes(k) || !q || D.done.includes(q)); };
C.scene = (id, e) => { if (e) C.face(e); return C.wait(id, C.SCENES[id](e)); };
})();
