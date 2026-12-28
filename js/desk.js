// desk.js : the switches. Backlit keys, guarded switches and rotary knobs on the side pods, and the display tabs, all worked by looking at them and clicking
(() => {
const T = window.THREE, G = window.G, P = G.player, D = G.desk = { panels: [], hov: null, arm: true, pd: true, hud: true, wall: true, flood: false, cabin: 2, ins: 2, scale: 1 }, V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), FONT = '"Saira Condensed","IBM Plex Sans KR","Noto Sans CJK KR",sans-serif', PPM = 4200;
const WH = '#eef6f7', CY = '#6fd0e2', GR = '#74e39a', AMB = '#ffab47', RED = '#ff5140', DIM = '#8ea4ab', say = s => G.hud.alert(s), sim = (a, k = '') => G.sim ? G.simu.key(k, a) : say('시뮬레이터와 오픈월드에서만 사용할 수 있습니다'), live = () => P.boot >= 4 && P.alive;
const LV = ['끔', '낮음', '보통', '밝음'];

/* ---------- what every switch really does. on(): lit or not. st(): the word under the name ---------- */
const start = () => { if (P.boot < 4) G.mission.boot(); else say('이미 시동이 걸려 있습니다'); };
const shut = () => { if (P.boot < 4) return say('동력이 꺼져 있습니다'); if (!P.landed || Math.hypot(P.vel.x, P.vel.z) > 3) return say('착지해 멈춘 뒤에 끌 수 있습니다'); if (G.enemies.length) return say('교전 중에는 끌 수 없습니다'); P.boot = 0; G.cockpit.sleep(); G.audio.loop('hum', 0); G.audio.play('servoUp', { gain: .8, rate: .45 }); G.audio.play('switch', { gain: 1, rate: .6 }); say(`동력 차단. ${G.touch ? '화면을 눌러' : G.keys.name('use') + '를 눌러'} 다시 시동`); };
const report = () => { const n = G.enemies.length, c = Math.round(P.frac('core') * 100), d = G.sim && G.simu.dest; G.hud.radio('최지우 중위', n ? `우리엘 1, 주변에 적 ${n}기가 보입니다. 장갑은 ${c}퍼센트입니다.` : d ? `우리엘 1, 목적지는 ${d.n}입니다. 주변에 적은 없습니다.` : `우리엘 1, 잘 들립니다. 주변에 적은 없고 장갑은 ${c}퍼센트입니다.`, 4.6); };
const DEF = [
  { s: -1, a: 1.33, n: '동력과 기체', it: [
    { k: 'key', n: '시동', st: () => P.boot >= 4 ? '켜짐' : `${P.boot} / 4`, on: () => P.boot >= 4, wait: () => P.boot < 4, col: AMB, go: start },
    { k: 'guard', n: '동력 차단', st: () => '착지 후', go: shut },
    { k: 'guard', n: '변형', st: () => !P.F.morph ? '없음' : P.formOn ? '고속 형태' : '인간형', on: () => P.formOn, go: () => { if (!P.F.morph) say('이 기체는 변형할 수 없습니다'); else if (live()) P.inp.morph = true; } },
    { k: 'key', n: '응급 수리', st: () => P.fix > 0 ? '수리 중' : `키트 ${P.kits}`, on: () => P.fix > 0, col: AMB, go: () => G.av.repair() },
    { k: 'key', n: '좌석 완충', st: () => G.cockpit.seat.k > 0 ? '켜짐' : '고정', on: () => G.cockpit.seat.k > 0, go: () => { const s = G.cockpit.seat; if (s.k > 0) { D.k0 = s.k; s.k = 0; } else s.k = D.k0 || 1; } },
    { k: 'key', n: '탑승기', st: () => G.skiff.on ? '내리기' : '부르기', on: () => !!G.skiff.on, go: () => sim('ride') },
    { k: 'key', n: '모함 호출', st: () => '이클립스', go: () => { if (P.boot < 1) say('전원이 꺼져 있습니다'); else report(); } },
    { k: 'key', n: '음성 경고', st: () => G.av.voiceOn ? '켜짐' : '꺼짐', on: () => G.av.voiceOn, go: () => { const v = document.getElementById('voice'); v.checked = !G.av.voiceOn; v.onchange({ target: v }); if (!v.checked) G.av.hush(); } }] },
  { s: -1, a: 1.80, n: '조명', it: [
    { k: 'knob', n: '실내등', get: () => D.cabin, set: v => { D.cabin = v; } }, { k: 'knob', n: '화면 밝기', get: () => D.ins, set: v => { D.ins = Math.max(1, v); }, min: 1 },
    { k: 'key', n: '탐조등', st: () => D.flood ? '켜짐' : '꺼짐', on: () => D.flood, go: () => { D.flood = !D.flood; } },
    { k: 'key', n: '외부 화면', st: () => D.wall ? '켜짐' : '꺼짐', on: () => D.wall && P.boot >= 3, go: () => { D.wall = !D.wall; G.audio.play('hatch', { gain: .5, rate: D.wall ? 1.2 : .8 }); } }] },
  { s: 1, a: 1.33, n: '무장', it: [
    { k: 'guard', n: '무장 안전', st: () => D.arm ? '해제됨' : '잠김', on: () => D.arm, col: RED, go: () => { D.arm = !D.arm; G.av.say(D.arm ? 'Master arm on.' : 'Weapons safe.', 0); say(D.arm ? '무장 안전장치 해제' : '무장 안전장치 잠금'); } },
    { k: 'key', n: '주무장', st: () => G.guns.cur().name, go: () => { if (live()) G.guns.pick(1 - G.guns.i); } },
    { k: 'key', n: '재장전', st: () => { const g = G.guns.label(G.guns.i); return g.rl ? '장전 중' : `${g.n}발`; }, col: AMB, on: () => !!G.guns.label(G.guns.i).rl, go: () => { if (live()) G.guns.reload(); } },
    { k: 'key', n: '자동 요격', st: () => D.pd ? '켜짐' : '꺼짐', on: () => D.pd, go: () => { D.pd = !D.pd; } },
    { k: 'key', n: '교란탄', st: () => `${P.flares}발`, go: () => { if (live()) P.inp.flare = true; } },
    { k: 'key', n: '보조 무장', st: () => G.arms.OPT[G.arms.id].n ? `${G.arms.n}발` : '없음', go: () => { if (live() && D.safe()) P.inp.opt = true; } },
    { k: 'key', n: '탐색', st: () => G.av.scanC > 0 ? `${Math.ceil(G.av.scanC)}초` : '준비', on: () => G.av.scanT > 0, go: () => G.av.scan() },
    { k: 'key', n: '표적 카메라', st: () => '오른쪽 화면', on: () => G.av.R === 0, go: () => { G.av.R = 0; } }] },
  { s: 1, a: 1.80, n: '항법과 시점', it: [
    { k: 'key', n: '지도', st: () => '열기', go: () => sim('map', 'KeyM') }, { k: 'key', n: '지명', st: () => '표시', go: () => sim('names', 'KeyN') },
    { k: 'key', n: '조준 표시', st: () => D.hud ? '켜짐' : '꺼짐', on: () => D.hud, go: () => { D.hud = !D.hud; } }, { k: 'key', n: '3인칭', st: () => '전환', go: () => D.view?.() }] }];
/* trigger pulled with the safety on: say so instead of doing nothing */
let nag = 0; D.safe = () => { if (D.arm) return true; if (G.time > nag || nag > G.time + 3) { nag = G.time + 1.6; say('무장 안전장치가 잠겨 있습니다'); G.audio.play('switch', { gain: .5, rate: 1.9 }); } return false; };

/* ---------- drawing a panel ---------- */
const rr = (x, a, b, w, h, r) => { x.beginPath(); x.roundRect(a, b, w, h, r); }, tx = (x, s, X, Y, z, c, al = 'center', mw, w = 600) => { x.font = `${w} ${z}px ${FONT}`; x.textAlign = al; x.textBaseline = 'middle'; x.fillStyle = c; x.fillText(s, X, Y, mw); };
const draw = p => { const x = p.x, W = p.c.width, H = p.c.height, X = v => W / 2 + v * PPM, Y = v => H / 2 - v * PPM, pw = P.boot >= 1 ? 1 : .32; x.globalAlpha = 1; x.fillStyle = '#0a0d0f'; x.fillRect(0, 0, W, H); x.globalAlpha = pw; tx(x, p.n, 30, 34, 30, DIM, 'left'); x.fillStyle = 'rgba(150,200,214,.30)'; x.fillRect(30 + x.measureText(p.n).width + 18, 33, W - 78 - x.measureText(p.n).width, 2);
  for (const o of p.it) { const cx = X(o.x), cy = Y(o.y), w = o.w * PPM, h = o.h * PPM, hv = D.hov?.o === o, on = o.on?.(), c = o.col || CY, st = o.k === 'knob' ? LV[o.get()] : o.st();
    if (o.k === 'knob') { const R = .0225 * PPM, n = 4, v = o.get(); for (let i = o.min || 0; i < n; i++) { const a = -2.2 + 4.4 * i / 3; x.lineWidth = 9; x.lineCap = 'round'; x.strokeStyle = i <= v ? CY : 'rgba(150,200,214,.22)'; x.beginPath(); x.arc(cx, cy, R, a - 1.5708 - .36, a - 1.5708 + .36); x.stroke(); } tx(x, o.n, cx, cy + R + 34, 30, hv ? '#fff' : WH); tx(x, st, cx, cy + R + 66, 25, CY); continue; }
    const g = o.k === 'guard'; x.fillStyle = on ? c === RED ? '#4a1410' : c === AMB ? '#46300f' : '#123740' : '#192024'; rr(x, cx - w / 2, cy - h / 2, w, h, 16); x.fill(); if (g) { x.save(); x.clip(); x.globalAlpha = .34 * pw; x.strokeStyle = AMB; x.lineWidth = 10; for (let i = -3; i < 14; i++) { x.beginPath(); x.moveTo(cx - w / 2 + i * 26, cy + h / 2 + 4); x.lineTo(cx - w / 2 + i * 26 + 18, cy + h / 2 - 16); x.stroke(); } x.restore(); x.globalAlpha = pw; }
    x.lineWidth = hv ? 5 : 2; x.strokeStyle = hv ? '#fff' : on ? c : 'rgba(150,200,214,.36)'; rr(x, cx - w / 2 + 3, cy - h / 2 + 3, w - 6, h - 6, 14); x.stroke(); if (on || o.wait?.() && Math.sin(G.time * 6) > 0) { x.fillStyle = c; rr(x, cx - w * .30, cy - h / 2 + 15, w * .60, 7, 3); x.fill(); } tx(x, o.n, cx, cy - 4, 32, WH, 'center', w - 18); tx(x, st, cx, cy + 32, 25, on ? c : DIM, 'center', w - 18); }
  p.t.needsUpdate = true; };

/* ---------- building it ---------- */
D.make = cab => { const M = G.tub.M; D.cab = cab; D.panels = [];
  for (const d of DEF) { const big = d.it.length > 4, w = big ? .214 : .170, h = .128, c = document.createElement('canvas'); c.width = Math.round(w * PPM); c.height = Math.round(h * PPM); const t = G.tex(c), PM = new T.MeshStandardMaterial({ color: 0x9aa4a8, roughness: .30, metalness: .1, map: t, emissiveMap: t, emissive: 0xffffff, emissiveIntensity: .8 }), g = new T.Group(), p = { n: d.n, it: d.it, c, x: c.getContext('2d'), t, w, h, g, PM, sig: '' }; t.anisotropy = 8;
    g.applyMatrix4(G.tub.on(d.s * d.a, 5, .52, .036).multiply(new T.Matrix4().makeRotationX(.42))); cab.add(g); const face = (x, y, a, b, z) => { const q = new T.PlaneGeometry(a, b), u = q.attributes.uv, s = q.attributes.position; for (let i = 0; i < s.count; i++) u.setXY(i, .5 + (x + s.getX(i)) / w, .5 + (y + s.getY(i)) / h); const m = new T.Mesh(q, PM); m.position.z = z; return m; };
    const k = new G.Kit(4); k.box(M.shell, w + .016, h + .016, .012, 0, 0, -.004, 0, 0, 0, .004); k.box(M.plate, w - .01, h * .72, .050, 0, .018, -.030, -.42, 0, 0, .006); k.box(M.dark, w + .003, h + .003, .008, 0, 0, .0005, 0, 0, 0, .002); g.add(k.build(true)); g.add(face(0, 0, w, h, .0048));
    d.it.forEach((o, i) => { o.p = p; o.dn = 0; o.sd = d.s; const cap = o.cap = new T.Group(); if (o.k === 'knob') { o.w = o.h = .058; o.x = (i - .5) * .080; o.y = big ? 0 : .018; const q = new G.Kit(6); q.cyl(M.dark, .0165, .0175, .004, 0, 0, .007, Math.PI / 2, 0, 0, 36); q.cyl(M.shell, .0138, .0148, .014, 0, 0, .015, Math.PI / 2, 0, 0, 36); q.cyl(M.dark, .0115, .0118, .0016, 0, 0, .0226, Math.PI / 2, 0, 0, 36); for (let j = 0; j < 20; j++) { const a = j / 20 * 6.283; q.box(M.dark, .0014, .0010, .010, Math.sin(a) * .0144, Math.cos(a) * .0144, .015, 0, 0, -a, 0); } q.box(M.glow, .0018, .0060, .0008, 0, .0080, .0236, 0, 0, 0, 0); cap.add(q.build(false)); cap.position.set(o.x, o.y, 0); }
      else { const nk = d.it.filter(q => q.k !== 'knob').length, j = d.it.slice(0, i).filter(q => q.k !== 'knob').length; o.w = .0465; o.h = .0410; if (big) { o.x = (j % 4 - 1.5) * .0505; o.y = .0175 - (j >> 2) * .0465; } else if (nk === 4) { o.w = .066; o.x = (j % 2 - .5) * .073; o.y = .0175 - (j >> 1) * .0465; } else { o.w = .066; o.h = .026; o.x = (j - .5) * .073; o.y = -.0455; }
        const q = new G.Kit(5); q.box(M.plate, o.w, o.h, .008, o.x, o.y, .0060, 0, 0, 0, .0022); cap.add(q.build(false)); cap.add(face(o.x, o.y, o.w - .0024, o.h - .0024, .0101).translateX(o.x).translateY(o.y));
        if (o.k === 'guard') { const cv = o.cover = new T.Group(), q2 = new G.Kit(4), mt = D.amb ||= new T.MeshPhysicalMaterial({ color: 0xff9a3a, transparent: true, opacity: .30, roughness: .12, metalness: 0, depthWrite: false, side: T.DoubleSide, vertexColors: true }); q2.box(mt, o.w + .003, .0016, .013, 0, -o.h - .001, -.0065, 0, 0, 0, 0); q2.box(mt, o.w + .003, o.h + .002, .0016, 0, -o.h / 2, 0, 0, 0, 0, 0); for (const s of [-1, 1]) q2.box(mt, .0016, o.h + .002, .013, s * (o.w / 2 + .0008), -o.h / 2, -.0065, 0, 0, 0, 0); cv.add(q2.build(false)); cv.position.set(o.x, o.y + o.h / 2 + .001, .0185); g.add(cv); const h2 = new G.Kit(4); h2.cyl(M.steel, .0018, .0018, o.w, o.x, o.y + o.h / 2 + .002, .0178, 0, 0, Math.PI / 2, 10); g.add(h2.build(false)); o.open = 0; o.want = 0; } }
      g.add(cap); });
    draw(p); D.panels.push(p); }
  // a lamp on the machine's chest for the dark
  const s = D.lamp = new T.SpotLight(0xe8f2ff, 0, 620, .42, .55, 1.1); s.castShadow = false; G.scene.add(s, s.target);
};

/* ---------- looking and pressing ---------- */
const ray = new T.Raycaster(), o0 = V(), d0 = V(), inv = new T.Matrix4(), hitP = V();
const tabsOf = { left: () => G.av.count().L, main: () => G.av.count().M, right: () => G.av.count().R };
/* what lies along a line of sight. nx, ny: place on the screen, 0,0 in the middle */
const find = (nx = 0, ny = 0) => { const K = G.cockpit; if (!D.cab) return null; K.cam.updateMatrixWorld(); K.cab.updateMatrixWorld(); ray.setFromCamera({ x: nx, y: ny }, K.cam); let best = null, bd = 9;
  for (const p of D.panels) { inv.copy(p.g.matrixWorld).invert(); o0.copy(ray.ray.origin).applyMatrix4(inv); d0.copy(ray.ray.direction).transformDirection(inv); if (d0.z >= -.05) continue; const t = (.010 - o0.z) / d0.z, x = o0.x + d0.x * t, y = o0.y + d0.y * t; if (t < 0 || Math.abs(x) > p.w / 2 + .01 || Math.abs(y) > p.h / 2 + .01) continue; for (const o of p.it) { const dx = Math.max(0, Math.abs(x - o.x) - o.w / 2), dy = Math.max(0, Math.abs(y - o.y) - o.h / 2), m = Math.hypot(dx, dy); if (m < .006 && t < bd) { bd = t; best = { o, p }; } } }
  if (best) return best; if (G.cockpit.rise < .9) return null;
  for (const n of ['main', 'left', 'right']) { const m = K.screens[n], h = ray.intersectObject(m, false)[0]; if (h && h.distance < bd) { bd = h.distance; best = { scr: n, u: h.uv.x, v: 1 - h.uv.y, m, pt: h.point.clone() }; } } return best; };
const name = h => !h ? '' : h.o ? h.o.k === 'knob' ? `${h.o.n}: ${LV[h.o.get()]}` : `${h.o.n}: ${h.o.st()}` : { left: '왼쪽 화면 넘기기', main: '가운데 화면 넘기기', right: '오른쪽 화면 넘기기' }[h.scr];
const reach = (h) => { hitP.set(h.o ? h.o.x : 0, h.o ? h.o.y : 0, .014); if (h.o) hitP.applyMatrix4(h.p.g.matrix); else hitP.copy(h.pt).applyMatrix4(inv.copy(D.cab.matrixWorld).invert()); G.pilot.tap(hitP.x > 0 ? 0 : 1, hitP.x, hitP.y, hitP.z); };
const press = (h, dir = 1) => { if (!h) return false; reach(h); const o = h.o; if (!o) { const [L, u] = [h.scr[0].toUpperCase(), h.u]; if (P.boot < 4) { if (P.boot < 4 && h.scr === 'main') G.mission.boot(); return true; } const n = G.av.count()[L], W = h.m.userData.w, H = h.m.userData.h, i = L !== 'M' && h.v * H > H - 34 ? Math.floor((u * W - 12) / ((n > 3 ? 62 : 74) + 6)) : -1; if (i >= 0 && i < n) { G.av[L] = i; G.audio.play('switch', { gain: .5, rate: 1.6 }); } else G.av.page(L); return true; }
  o.dn = 1; G.audio.play('tapKey', { gain: .8, pan: o.sd * .4 });
  if (o.k === 'knob') { const lo = o.min || 0; let v = o.get() + dir; if (v > 3) v = dir > 0 && h.wrap !== false ? lo : 3; if (v < lo) v = lo; o.set(v); G.audio.play('switch', { gain: .5, rate: 1.9 }); return true; }
  if (o.k === 'guard') { if (o.want < 1) { o.want = 1; o.idle = 5; G.audio.play('switch', { gain: .6, rate: .8 }); say(`${o.n}: 덮개 열림. 한 번 더 누르면 작동`); return true; } o.idle = .6; }
  G.audio.play('switch', { gain: .7, rate: 1.2 }); o.go(); return true; };
D.looking = () => G.view === 'cockpit' && G.state === 'play' && P.inp.look;
D.click = () => D.looking() && !!D.hov && press(D.hov);
D.wheel = d => { if (!D.looking() || D.hov?.o?.k !== 'knob') return D.looking() && !!D.hov; if (performance.now() - (D.wt || 0) < 130) return true; D.wt = performance.now(); return press({ ...D.hov, wrap: false }, d < 0 ? 1 : -1); };
D.tap = (nx, ny) => G.view === 'cockpit' && G.state === 'play' && press(find(nx, ny));
D.reset = () => { D.arm = true; D.pd = true; D.wall = true; D.hud = true; D.flood = false; for (const p of D.panels) { p.sig = ''; for (const o of p.it) if (o.k === 'guard') o.want = 0; } };
let tk = 0; D.update = dt => { if (!D.panels.length) return; const h = D.looking() ? find() : null; if ((h?.o || h?.scr) !== (D.hov?.o || D.hov?.scr)) { if (h?.o) G.audio.play('tapKey', { gain: .12, rate: 1.8 }); D.hov = h; tk = 9; } else D.hov = h;
  for (const p of D.panels) for (const o of p.it) { o.dn = Math.max(0, o.dn - dt * 5); if (o.k === 'knob') o.cap.rotation.z = G.damp(o.cap.rotation.z, 2.2 - 4.4 * o.get() / 3, 16, dt); else o.cap.position.z = -.0032 * Math.sin(Math.min(1, o.dn) * Math.PI); if (o.k === 'guard') { if (o.want && (o.idle -= dt) < 0) { o.want = 0; G.audio.play('switch', { gain: .35, rate: .7 }); } o.open = G.damp(o.open, o.want, 14, dt); o.cover.rotation.x = 1.95 * o.open; } }
  if (++tk > 8) { tk = 0; for (const p of D.panels) { const s = P.boot + p.it.map(o => (D.hov?.o === o ? '!' : '') + (o.k === 'knob' ? o.get() : o.st() + (o.on?.() ? 1 : 0) + (o.wait?.() && Math.sin(G.time * 6) > 0 ? 1 : 0))).join('|'); if (s !== p.sig) { p.sig = s; draw(p); } p.PM.emissiveIntensity = [.35, .5, .85, 1.15][D.ins]; } }
  D.scale = [.4, .58, .95, 1.2][D.ins]; const L = D.lamp, on = D.flood && P.boot >= 1 && P.alive; L.intensity = on ? 900 * (1 - .8 * G.world.day) : 0; if (on) { L.position.copy(P.pos); L.position.y += 5; G.fwd(P.aimYaw, P.aimPitch, d0); L.position.addScaledVector(d0, 6); L.target.position.copy(L.position).addScaledVector(d0, 60); L.target.updateMatrixWorld(); } };
/* a small ring in the middle of the view, and the name of what it rests on */
D.draw = (x, W, h, k, txt) => { if (!D.looking()) return; const q = D.hov, c = q ? '#fff' : 'rgba(210,235,240,.75)', cx = W / 2, cy = h / 2; x.lineWidth = 2 * k; x.strokeStyle = c; x.beginPath(); x.arc(cx, cy, (q ? 9 : 5) * k, 0, 7); x.stroke(); if (!q) return; const s = name(q), z = 20 * k; x.font = `700 ${z}px ${FONT}`; const w = Math.max(x.measureText(s).width, 90 * k) + 28 * k; x.fillStyle = 'rgba(5,11,14,.82)'; x.beginPath(); x.roundRect(cx - w / 2, cy - 74 * k, w, 50 * k, 7 * k); x.fill(); txt(s, cx, cy - 57 * k, z, '#fff'); txt(q.o?.k === 'knob' ? '휠로 돌리기' : '좌클릭', cx, cy - 37 * k, 14 * k, CY); };
})();
