// duel.js : one on one with energy blades. Direction of the cut, guard, parry, output. First to two rounds
(() => {
const T = window.THREE, G = window.G, P = G.player, C = G.combat, D = G.duel = { on: false, foe: 'random', place: 'bay', wins: [0, 0], round: 1, me: 100, pw: 100, live: false, parries: 0, clashes: 0, mode: 'all', size: 300, centre: null }, V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), $ = i => document.getElementById(i), R = (a, b) => a + Math.random() * (b - a), FEET = 8;
const PLACE = { bay: { p: [150, 8, 860], y: 0 }, flat: { p: [-616, 8, 260], y: 0 }, street: { p: [44, 8, 220], y: 0 } }, SKILL = { easy: { wait: 1.5, guard: .3, wind: .62, dmg: .7, chain: .2 }, normal: { wait: .95, guard: .52, wind: .46, dmg: 1, chain: .45 }, hard: { wait: .55, guard: .72, wind: .34, dmg: 1.25, chain: .7 } };
let K = SKILL.normal; const rigs = {}; D.only = () => G.op === 'duel' && D.mode === 'blade';
const rigFor = id => { if (!rigs[id]) { const r = rigs[id] = G.models[id](), _ = G.models.recolour(r); G.models.bear(r, G.sword.usual(id)); } return rigs[id]; };
D.rigFor = rigFor;
class Rival {
  constructor(id, p) {
    const F = G.FRAMES[id]; Object.assign(this, { kind: 'ace', id, name: F.name, k: { r: 6 }, pos: p.clone(), vel: V(), alive: true, hp: 100, max: 100, pw: 100, radius: 6, yaw: 0, st: 'space', t: R(.8, 1.4), side: 1, mel: -1, cut: false, guard: 0, gT: 0, stag: 0, spring: 0, sv: 0, phase: 0, walk: 0, thr: 0, threat: 1, fireT: 9, burst: 0, dir: '', left: 0, stun: 0, push: V(), over: false });
    this.m = rigFor(id); this.root = this.m.root; this.root.traverse(o => { if (o.isGroup) o.visible = true; }); G.scene.add(this.root); this.update(0);
  }
  mid() { return V(this.pos.x, this.pos.y + 3.4, this.pos.z); }
  hits() { return [{ c: this.mid(), r: 6.4 }]; }
  hurt(d, at) {
    if (!this.alive || !D.live) return; const into = P.pos.clone().sub(this.pos).setY(0).normalize().dot(G.fwd(this.yaw, 0)) > .2;
    if (this.guard > .5 && into && this.stun <= 0) { D.block(at, .7); this.pw -= 34; if (this.pw <= 0) { this.stagger(1.5); G.hud.alert('상대 가드 붕괴'); } else { P.vel.addScaledVector(P.pos.clone().sub(this.pos).setY(0).normalize(), 26); if (Math.random() < .55) { this.st = 'wind'; this.t = K.wind * .7; this.pick(); } } return; }
    const n = (this.stun > 0 ? 20 : 12) * (G.sword.two(P.cutDir) ? 1.2 : 1); this.hp -= n; G.hud.hit(this.hp <= 0); G.stats.hits++; G.stats.score += 60; this.sv -= 5; this.stag = 1; this.vel.addScaledVector(this.pos.clone().sub(P.pos).setY(0).normalize(), 34); burst(at || this.mid(), 0); G.blade.cut(at || this.mid(), G.blade.dirOf(P.cutDir), 6, this); G.hud.note('명중', 1); G.audio.play('cut', { pos: this.pos, gain: 1.1 }); if (this.st !== 'stun') { this.st = 'space'; this.t = R(.3, .7); this.mel = -1; } if (this.hp <= 0) this.die();
  }
  stagger(t) { this.st = 'stun'; this.t = this.stun = t; this.mel = -1; this.guard = 0; this.stag = 1; this.sv -= 5; this.pw = Math.max(this.pw, 40); }
  die() { this.hp = 0; this.over = true; this.mel = -1; this.guard = 0; this.st = 'down'; G.fx.boom(this.mid(), 1.2); G.audio.play('bigboom', { pos: this.pos, gain: 1 }); D.finish(0); }
  pick() { this.dir = G.pick([...G.sword.book(this.id), 's']); this.left = Math.random() < K.chain ? G.pick([1, 2]) : 0; }
  update(dt) {
    const to = P.pos.clone().sub(this.pos), y = to.y; to.y = 0; const d = to.length() || 1; to.divideScalar(d); const sd = V(-to.z, 0, to.x), fl = Math.max(-7, G.world.floor(this.pos.x, this.pos.z, this.pos.y - FEET)); this.t -= dt; this.stag = Math.max(0, this.stag - dt * 1.6); this.stun = Math.max(0, this.stun - dt); this.pw = Math.min(100, this.pw + (this.guard > .5 ? 6 : 16) * dt); this.sv += (-this.spring * 95 - this.sv * 10) * dt; this.spring = G.clamp(this.spring + this.sv * dt, -1.9, .6);
    let wish = V(), sp = 0, want = 0; const threat = P.mel >= 0 && P.mel < .55 && d < 70;
    if (D.live && this.alive && !this.over) {
      if (this.st === 'space') {
        this.threat = 2; wish.copy(sd).multiplyScalar(this.side).addScaledVector(to, d > 46 ? 1 : d < 30 ? -.9 : 0); sp = d > 80 ? 52 : Math.min(30, d * .62); if (Math.random() < dt * .5) this.side *= -1;
        if (threat) { if (!this.saw) { this.saw = true; this.react = Math.random() < K.guard ? 1 : Math.random() < .4 ? 2 : 0; if (this.react === 2) { G.mass.burn(this, sd.clone().multiplyScalar(36 * this.side), .6); G.audio.play('dash', { pos: this.pos, gain: .8 }); this.react = 0; } } if (this.react === 1) want = 1; } else this.saw = false;
        if (this.t < 0 && d < 95) { this.st = 'wind'; this.t = K.wind; this.pick(); G.audio.play('talon', { pos: this.pos, gain: 1, rate: .8 }); }
      } else if (this.st === 'wind') { this.threat = 3; wish.copy(to); sp = d > 30 ? 58 : 0; this.mel = .02 + .2 * G.clamp(1 - this.t / K.wind, 0, 1); if (this.t < 0 && (d < 34 || (this.t < -1.4))) { this.st = 'cut'; this.cut = false; G.audio.play('brand', { pos: this.pos, gain: 1.2, rate: .85 }); } }
      else if (this.st === 'cut') {
        this.threat = 3; this.mel += dt / .82 * G.sword.pace(this.dir); wish.copy(to); sp = d > 14 && this.mel < .5 ? 54 : 0; if (this.mel > .42 && !this.cut) { this.cut = true; if (d < 21 && Math.abs(y) < 14) this.land(to); }
        if (this.mel > .72 && this.left > 0 && !this.over) { this.left--; const o = this.dir; while (this.dir === o) this.dir = G.pick([...G.sword.book(this.id), 's']); this.mel = .16; this.cut = false; G.audio.play('brand', { pos: this.pos, gain: 1.1, rate: .92 }); } else if (this.mel >= 1) { this.mel = -1; this.st = 'rest'; this.t = R(.35, .7); }
      } else if (this.st === 'rest') { this.threat = 1; wish.copy(to).negate(); sp = 22; if (this.t < 0) { this.st = 'space'; this.t = R(.4, 1.3) * K.wait; } }
      else if (this.st === 'stun' && this.t < 0) { this.st = 'space'; this.t = R(.3, .8); }
    }
    this.guard = G.damp(this.guard, want, 14, dt); if (wish.lengthSq() > 1) wish.normalize(); const old = this.vel.clone(); G.mass.jets(this, dt); G.mass.go(this, wish.x * sp, 0, wish.z * sp, this.st === 'cut' ? 70 : 52, dt, 7, true); this.vel.y = 0; this.pos.addScaledVector(this.vel, dt); G.world.collide(this.pos, this.vel, 5, FEET, dt);
    const hi = Math.max(fl + FEET, this.st !== 'rest' && this.st !== 'stun' && !this.over && P.pos.y > fl + FEET + 6 ? Math.min(P.pos.y, fl + 60) : 0), air = this.pos.y > fl + FEET + 1.5; this.pos.y += (hi - this.pos.y) * (1 - Math.exp(-(hi > this.pos.y ? 6 : 4) * dt)); this.thr = G.damp(this.thr, sp > 50 || air ? 1 : 0, 7, dt);
    if (d < 14) { const q = Math.min((14 - d) * .5, 21 * dt); /* pressed apart, not put apart */ this.pos.addScaledVector(to, -q); P.pos.addScaledVector(to, q); }
    const h = Math.hypot(this.vel.x, this.vel.z), slide = h > 34; if (!air && !slide && h > 2) { const o = this.walk; this.walk += G.models.gait(h, 0, this.m) * dt; if (Math.floor(o / Math.PI) !== Math.floor(this.walk / Math.PI)) { this.sv -= 1; G.audio.play('step', { pos: this.pos, gain: .8 }); } } if (slide && Math.random() < dt * 60) fl <= 0 ? G.fx.spray(this.pos.x, 1.7, this.pos.z, 7) : G.fx.dust(this.pos.x, fl + .5, this.pos.z, 4);
    if (this.st !== 'stun') this.yaw += G.wrap(G.yawTo(to.x, to.z) - this.yaw) * (1 - Math.exp(-9 * dt)); const c = Math.cos(this.yaw), s = Math.sin(this.yaw), L = v => V(v.x * c - v.z * s, v.y, v.x * s + v.z * c); if (dt) this.push.lerp(L(this.vel.clone().sub(old).divideScalar(dt * 90)).clampLength(0, 1), 1 - Math.exp(-6 * dt));
    this.root.position.copy(this.pos); this.root.position.y += this.spring * .6 - (this.over ? 2.2 : 0); this.root.rotation.set(this.over ? -.25 : this.stun > 0 ? .12 : 0, this.yaw, this.stun > 0 ? Math.sin(G.time * 20) * .04 : 0, 'YXZ');
    this.m.pose(G.time, dt, { big: true, air, phase: this.walk, stride: air || slide ? 0 : G.clamp(h / 12, 0, 1), crouch: Math.max(0, -this.spring) * .9 + (this.over ? 2.2 : 0), slide, thrust: this.thr, push: this.push, aim: V(0, G.clamp(y / 60, -.4, .4), -1), recoil: 0, melee: this.mel, cutDir: this.dir, saber: this.over ? 0 : 1, guard: this.guard, lower: 1, spread: this.thr }); this.root.updateMatrixWorld();
    if (dt) G.blade.trail(this.m, this.mel > .3 && this.mel < .62, dt, true); if (this.mel > .25 && this.mel < .7) glow(this.m, .5);
  }
  land(to) {
    if (!P.alive || !D.live) return; const face = to.clone().negate().dot(G.fwd(P.aimYaw, 0)) > .25, at = this.mid().lerp(P.pos, .55);
    if (P.dashT > .5) { G.hud.alert('회피'); return; }
    if (P.mel >= .12 && P.mel < .62 && face) { D.clashes++; C.clash(this, at); this.left = 0; D.pw = Math.max(0, D.pw - 14); return; }
    if (D.gOn && face) { const age = G.time - D.gAt; if (age < .24) { D.parries++; G.stats.score += 150; D.block(at, 1.2); G.audio.play('parry', { gain: 1.2 }); G.hitstop = .16; this.stagger(1.35); D.pw = Math.min(100, D.pw + 25); G.hud.alert('패링 성공. 지금 베어라'); this.vel.addScaledVector(to, -40); } else { D.block(at, .8); D.pw -= 27; P.kick(.45); P.sv -= 2; P.vel.addScaledVector(to, 22); if (D.pw <= 0) { D.pw = 0; D.gOn = false; P.stun = 1.1; G.hud.alert('출력 고갈. 가드 붕괴'); P.kick(.9); } } return; }
    const n = R(11, 16) * K.dmg * (this.dir === 'v' ? 1.15 : 1); D.me -= n; G.stats.taken += n; P.hitT = 0; P.hitDir = G.yawTo(-to.x, -to.z); P.kick(.95); P.sv -= 3; P.vel.addScaledVector(to, 30); P.mel = -1; G.hitstop = .09; const l = to.clone().applyQuaternion(P.qi); G.cockpit.jolt(l, n * 1.6); G.audio.play('cut', { gain: 1 }); G.audio.play('hullhit', { gain: 1 }); burst(at, 1); if (D.me <= 0) { D.me = 0; D.finish(1); }
  }
}
const burst = (p, foe) => { const c = foe ? [2.4, 2, 6] : [6, 3.6, 1.6]; G.fx.sparks(p, 60, c, 60); G.fx.flash(p, 1.6, c.map(v => v * .5), .09); G.fx.light(p, foe ? 0x8a6cff : 0xffb060, 130, 9); for (let i = 0; i < 4; i++) G.fx.dust(p.x + R(-3, 3), p.y + R(-2, 3), p.z + R(-3, 3), 2.4, [.09, .09, .1]); };
D.block = (p, k) => { G.fx.sparks(p, 50 * k, [5, 4, 4], 55); G.fx.flash(p, 1.5 * k, [2, 1.7, 1.6], .08); G.fx.light(p, 0xffe0c0, 120, 10); G.audio.play('clash', { gain: k }); };
/* rain on the plates: steam off a moving blade, and the light it throws */
const glow = (m, k) => { const b = m.p.blade; if (!b.visible) return; const p = V(0, 0, -R(2, 7)).applyMatrix4(b.matrixWorld); G.fx.dust(p.x, p.y, p.z, 1.2 * k + .4, [.1, .1, .11]); if (Math.random() < .35) G.fx.sparks(p, 2, m === P.mech ? [5, 3, 1.2] : [2.4, 2, 5], 14); };
D.glow = glow;
D.finish = who => { if (D.hook) return D.hook(who); if (!D.live) return; D.live = false; G.mission.safe = true; D.wins[who]++; G.hitstop = .3; G.audio.heat = .3; if (who === 0) G.stats.kills++; };
const placeAll = () => { const q = PLACE[D.place].p, g = G.world.floor(q[0], q[2], 0), zz = q[2] - 170; C.clear(); G.fx.clear(); P.reset(); P.boot = 4; P.flex = 9; P.lower = 0; P.pos.set(q[0], g + FEET, q[2]); D.centre = V(q[0], 0, q[2] - 85); const g2 = Math.max(-7, G.world.floor(q[0], zz, 60)), lv = Object.keys(G.DIFF).find(k => G.DIFF[k] === G.diff); const e = new D.Ace(D.id, V(q[0], g2 + FEET, zz), lv); e.yaw = Math.PI; G.enemies.push(e); D.e = e; };
const place = () => { if (!D.only()) return placeAll(); const q = PLACE[D.place]; P.vel.set(0, 0, 0); P.pos.set(...q.p); const g = G.world.floor(q.p[0], q.p[2], 0); P.pos.y = g + FEET; P.landed = true; P.yaw = P.aimYaw = 0; P.aimPitch = P.pitch = 0; P.mel = -1; P.stun = 0; P.prop = 100; P.formOn = false; P.form = 0; D.me = D.pw = 100; D.gOn = false; C.clear(); const e = new Rival(D.id, V(q.p[0], g + FEET, q.p[2] - 74)); e.yaw = Math.PI; G.enemies.push(e); D.e = e; };
D.run = function* () {
  const op = '최지우 중위', say = (...a) => G.hud.radio(...a); K = SKILL[Object.keys(G.DIFF).find(k => G.DIFF[k] === G.diff)] || SKILL.normal; const ids = Object.keys(G.FRAMES); D.id = D.foe === 'random' ? G.pick(ids.filter(i => i !== P.F.id)) : D.foe; D.live = false; D.wins = [0, 0]; D.round = 1; D.parries = D.clashes = 0; D.on = true; G.phase = 'duel'; P.boot = 4;
  for (;;) {
    place(); G.audio.heat = 1.2; G.hud.goal(`${D.round}라운드`); G.hud.alert(`${D.round}라운드. 상대 ${D.e.name}`); if (D.round === 1 && !D.only()) say(op, '이클립스 시뮬레이터 모의전을 시작합니다. 무기 제한은 없어요. 경보가 울리면 옆으로 피하세요.', 4.2); else if (D.round === 1) say(op, G.touch ? '화기는 전부 잠갔어요. 검만 씁니다. 사격으로 베고, 미사일을 누르면 막아요.' : '화기는 전부 잠갔어요. 검만 씁니다. 좌클릭으로 베고, 우클릭으로 막으세요. 맞기 직전에 막으면 패링이에요.', 4.2);
    yield 2.2; D.live = true; G.mission.safe = D.only(); G.hud.alert('시작'); G.audio.play('ready', { gain: .8 }); yield () => !D.live; G.hud.alert(D.e.over ? '라운드 승리' : '라운드 패배'); yield 2.8;
    if (Math.max(...D.wins) >= 2) break; D.round++;
  }
  D.end(D.wins[0] >= 2);
};
D.end = win => { D.on = false; G.setState('result'); $('rTitle').textContent = win ? '결투 승리' : '결투 패배'; $('rRank').textContent = `${D.wins[0]} : ${D.wins[1]}`; $('rRows').innerHTML = [['상대', G.FRAMES[D.id].name], ...(D.only() ? [['패링', D.parries]] : [['명중률', `${Math.round(Math.min(1, G.stats.hits / Math.max(1, G.stats.shots + G.stats.darts * 2)) * 100)}%`]]), ['블레이드 충돌', D.clashes], ['적중', G.stats.hits], ['피해량', Math.round(G.stats.taken)]].map(([a, b]) => `<div><dt>${a}</dt><dd>${b}</dd></div>`).join(''); $('retry').hidden = true; };
/* controls: runs just before the player's own update */
const up = P.update; let held = false; P.update = dt => {
  const i = P.inp; if (G.op === 'duel' && G.state === 'play' && !D.only()) {
    if (!D.live) { i.fire = i.heavy = i.paint = i.opt = i.under = i.flare = i.morph = i.melee = i.boost = i.up = i.dash = false; i.mx = i.mz = 0; } const c = D.centre || P.pos, dx = P.pos.x - c.x, dz = P.pos.z - c.z, r = Math.hypot(dx, dz) || 1; D.out = r > D.size - 30; if (r > D.size) { P.vel.x -= dx / r * 170 * dt; P.vel.z -= dz / r * 170 * dt; }
  } else if (G.op === 'duel' && G.state === 'play') {
    const f = i.fire || i.melee, g = i.paint || i.heavy || i.guard; i.fire = i.heavy = i.paint = i.opt = i.under = i.flare = i.morph = i.ciws = false; i.melee = false; if (!D.live) { i.mx = i.mz = 0; i.boost = i.up = i.dash = false; }
    const on = D.live && P.stun <= 0; if (on && g && P.mel < 0 && D.pw > 4) { if (!D.gOn) { D.gOn = true; D.gAt = G.time; G.audio.play('talon', { gain: .7, rate: 1.3 }); } } else D.gOn = false;
    if (on && f && !held && !D.gOn && (P.mel < 0 || P.mel > .63)) { if (D.pw < 12) G.hud.alert('출력 부족'); else { D.pw -= 13; { const L = G.sword.book(P.F.id); P.cutDir = i.mz > .4 ? (P.melN % 2 && window.BLADES ? 'd' : 's') : i.mz < -.4 ? (P.melN % 2 && window.BLADES ? 'o' : 'v') : i.mx > .3 ? 'r' : i.mx < -.3 ? 'h' : L[P.melN % L.length]; } i.melee = true; G.stats.shots++; } } held = f;
    if (i.dash && P.dashT <= 0) D.pw = Math.max(0, D.pw - 8); D.pw = Math.min(100, D.pw + (D.gOn ? 5 : P.mel >= 0 ? 7 : 24) * dt); P.prop = Math.max(P.prop, 30);
    if (D.e && P.alive) { const t = D.e.pos.clone().sub(P.pos), k = 1 - Math.exp(-(P.mel >= 0 || D.gOn ? 7 : 4.5) * dt), r = Math.hypot(t.x, t.z); if (r > 4) { P.aimYaw += G.wrap(G.yawTo(t.x, t.z) - P.aimYaw) * k; P.aimPitch += (G.clamp(Math.atan2(t.y + 1, r), -.4, .5) - P.aimPitch) * k; } }
    const q = PLACE[D.place].p, dx = P.pos.x - q[0], dz = P.pos.z - (q[2] - 37), r = Math.hypot(dx, dz); const tp = Math.max(0, G.world.floor(P.pos.x, P.pos.z, P.pos.y - FEET)) + FEET + 42; if (P.pos.y > tp) { i.up = false; P.vel.y -= (P.pos.y - tp) * 6 * dt + 20 * dt; }
    if (r > 170) { P.vel.x -= dx / r * 160 * dt; P.vel.z -= dz / r * 160 * dt; }
  } else D.gOn = false;
  P.guard = G.damp(P.guard, D.gOn || P.gOn ? 1 : 0, 18, dt); up(dt); if (P.mel > .25 && P.mel < .7) glow(P.mech, 1);
};
D.hud = (x, W, txt, k, C, A, Rd) => {
  const e = D.e; if (!e) return; const only = D.only(), me = only ? D.me / 100 : P.frac('core'); const cx = W / 2, y = 74 * k, w = Math.min(300 * k, W * .3); for (const [s, v, n, wn] of [[-1, me, P.F.name, D.wins[0]], [1, e.hp / e.max, e.name, D.wins[1]]]) { const x0 = s < 0 ? cx - 34 * k - w : cx + 34 * k; x.fillStyle = 'rgba(217,203,168,.18)'; x.fillRect(x0, y, w, 9 * k); x.fillStyle = v < .3 ? Rd : s < 0 ? C : A; const q = w * G.clamp(v, 0, 1); x.fillRect(s < 0 ? x0 + w - q : x0, y, q, 9 * k); txt(n, s < 0 ? x0 + w : x0, y - 13 * k, 16 * k, s < 0 ? C : A, s < 0 ? 'right' : 'left', 700); for (let i = 0; i < 2; i++) { x.fillStyle = i < wn ? (s < 0 ? C : A) : 'rgba(217,203,168,.2)'; x.fillRect(s < 0 ? x0 + w - (i + 1) * 20 * k + 4 * k : x0 + i * 20 * k, y + 15 * k, 16 * k, 5 * k); } }
  txt(D.round, cx, y + 4 * k, 24 * k, C, 'center', 700); if (!only) { if (D.out && D.live) txt('전투 구역 이탈', cx, G.vh / 2 - 132 * k, 18 * k, Rd, 'center', 700); return; } const cy = G.vh / 2 + 104 * k, pw = 150 * k; x.fillStyle = 'rgba(217,203,168,.16)'; x.fillRect(cx - pw / 2, cy, pw, 6 * k); x.fillStyle = D.pw < 25 ? Rd : D.gOn ? '#fff' : C; x.fillRect(cx - pw / 2, cy, pw * D.pw / 100, 6 * k); txt('출력', cx - pw / 2 - 18 * k, cy + 3 * k, 12 * k, C);
  if (e.st === 'wind' && D.live) txt('!', cx, G.vh / 2 - 74 * k, 34 * k, Rd, 'center', 700); if (e.stun > 0) txt('지금 공격', cx, G.vh / 2 - 74 * k, 20 * k, C, 'center', 700);
};
})();
