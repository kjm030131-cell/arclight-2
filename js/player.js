// player.js : a walking machine first. Stride, crouch-and-leap, skating thrust, falling weight, blade, rifle, darts
(() => {
const T = window.THREE, G = window.G, V = () => new T.Vector3(), a1 = V(), a2 = V(), a3 = V(), E = new T.Euler(0, 0, 0, 'YXZ'), IQ = new T.Quaternion();
const EYE = new T.Vector3(0, 9.85, -2.66), FEET = 8;
G.PARTS = { head: ['머리', 70], core: ['몸통', 190], armR: ['오른팔', 90], armL: ['왼팔', 90], wing: ['추진기', 120], leg: ['다리', 110] };
const P = G.player = { pos: V(), vel: V(), acc: V(), q: new T.Quaternion(), qi: new T.Quaternion(), inp: {}, aimB: new T.Vector3(0, 0, -1), push: V(), dashV: V() };
const BASE = {}; for (const k in G.PARTS) BASE[k] = G.PARTS[k][1];
P.init = () => { P.rigs = {}; for (const k in G.FRAMES) P.rigs[k] = G.models[k](); P.setFrame('nightjar'); };
P.setFrame = id => { const F = P.F = G.FRAMES[id] || G.FRAMES.nightjar, old = P.mech, host = old && old.root.parent; if (host) host.remove(old.root); P.mech = P.rigs[F.id]; G.models.bear(P.mech, G.sword.id); G.guns.show(); if (host) host.add(P.mech.root); for (const k in BASE) G.PARTS[k][1] = Math.round(BASE[k] * F.arm); if (P.hp) P.reset(); };
P.reset = () => {
  Object.assign(P, { alive: true, yaw: 0, pitch: 0, roll: 0, yr: 0, pr: 0, aimYaw: 0, aimPitch: 0, camRoll: 0, prop: 100, rest: 0, flares: 4, charge: 0, chCool: 0, dashT: 0, mel: -1, melN: 0, melHit: false, paint: 0, locks: [], darts: P.F.darts, dartRe: 0, trauma: 0, g: 1, landed: true, walk: 0, target: null, spring: 0, sv: 0, boosting: false, recoil: 0, hitT: 9, hitDir: 0, boot: 0, thr: 0, stun: 0, jumpT: 0, airT: 0, hipYaw: 0, stride: 0, slide: false, painting: false, beam: null, lead: null, alt: 0, flex: 0, upHeld: false, lower: 1, regen: 0, range: 0, edge: false, cruise: 0, form: 0, formOn: false, guard: 0, cutDir: '', cruT: 0, cruOn: false, dry: false, side: 0, stab: 0, melQ: false, kits: 2, fix: 0, fixK: null });
  P.hx = P.hy = 0; P.rush = 0; P.pos.set(44, 8.27, 452); P.vel.set(0, 0, 0); P.hp = {}; for (const k in G.PARTS) P.hp[k] = G.PARTS[k][1]; for (const k of ['fire', 'heavy', 'paint', 'dash', 'melee', 'flare', 'under']) P.inp[k] = false; G.guns.fill(); G.wreck?.reset();
  G.sword.reset();
};
/* looking round inside the capsule: the machine keeps its heading, the head turns */
P.hx = P.hy = 0; const gq = new T.Quaternion(), ge = new T.Euler(0, 0, 0, 'YXZ'); P.glance = (cam, dt) => { if (!P.inp.look) { const k = Math.exp(-9 * dt); P.hx *= k; P.hy *= k; if (Math.abs(P.hx) + Math.abs(P.hy) < .004) P.hx = P.hy = 0; } const nd = G.pilot.nod; if (P.hx || P.hy || Math.abs(nd) > .001) cam.quaternion.multiply(gq.setFromEuler(ge.set(P.hy + nd, P.hx, 0))); };
P.look = (dx, dy) => { if (P.inp.look) { const o = G.view !== 'cockpit'; P.hx = o ? G.wrap(P.hx - dx * 1.7) : G.clamp(P.hx - dx * 1.5, -2.7, 2.7); P.hy = G.clamp(P.hy - dy * 1.5, -1.15, 1.2); return; } P.aimYaw -= dx; P.aimPitch = G.clamp(P.aimPitch - dy, -1.1, 1.2); };
P.kick = t => { P.trauma = Math.min(1, P.trauma + t); };
P.frac = k => Math.max(0, P.hp[k] / G.PARTS[k][1]);
P.hurt = (d, dir, type) => {
  if (!P.alive || G.state !== 'play' || G.mission.safe) return; const l = a1.copy(dir).applyQuaternion(P.qi), r = Math.random();
  let part = 'core'; if (l.y > .45) part = r < .5 ? 'head' : 'wing'; else if (l.y < -.45) part = 'leg'; else if (l.x < -.4) part = 'armR'; else if (l.x > .4) part = 'armL'; else if (l.z < -.3) part = r < .7 ? 'wing' : 'core'; else part = r < .5 ? 'core' : r < .65 ? 'head' : r < .8 ? 'armR' : r < .9 ? 'armL' : 'leg';
  d *= [1, 1.08, 1, .80][G.desk.power] * (G.wreck.eye > .5 && l.z > .3 ? 1.12 : 1); if (P.hp[part] <= 0) part = 'core'; d = G.sword.block(d, l, dir, type); if (d <= 0) return; const was = P.hp[part]; P.hp[part] -= d; P.hitDir = G.yawTo(-dir.x, -dir.z); G.stats.taken += d;
  if (type === 'stream') { P.kick(.05); P.hitT = Math.min(P.hitT, .2); if (Math.random() < .2) G.audio.play('hullhit', { gain: .4 }); }
  else { P.hitT = 0; P.kick(type === 'blade' ? .9 : type === 'missile' ? .75 : .45); P.sv -= 1.4; P.yr += -l.x * 1.6; P.vel.addScaledVector(dir, d * .7); G.audio.play('hullhit', { gain: 1, rate: .85 + Math.random() * .3, pan: G.clamp(-l.x, -1, 1) }); G.cockpit.jolt(l, d); }
  if (was > 0 && P.hp[part] <= 0) { P.hp[part] = 0; G.fx.boom(a2.copy(P.pos).addScaledVector(dir, -4), .5); G.audio.play('crash', { gain: .8 }); }
  if (P.hp.core <= 0) { P.alive = false; G.fx.boom(P.pos, 2.2); G.audio.play('bigboom', { gain: 1.3 }); if (G.op === 'duel') G.duel.finish(1); else G.mission.fail(); }
};
// shoulder floodlight: the only light the machine carries, follows the aim
const beam = new T.SpotLight(0xffe6c4, 1700, 230, .3, .75, 1.35), lamp = () => { beam.intensity = G.catapult.on && G.catapult.st < 1 ? 90 : 1700 * (G.orbit.on ? .5 : 1 - .9 * G.world.day * (1 - .7 * G.world.squall)); if (!beam.parent) G.scene.add(beam, beam.target); beam.position.set(-3.4, 6.4, -3.2).applyQuaternion(P.q).add(P.pos); beam.target.position.copy(beam.position).addScaledVector(P.aim || beam.position.clone().set(0, 0, -1).applyQuaternion(P.q), 60); beam.target.updateMatrixWorld(); };
P.place = () => { const fp = G.view === 'cockpit'; E.set(P.pitch * (fp ? .82 : .22) + (P.landed ? 0 : P.push.z * .13), P.yaw, P.roll); P.q.setFromEuler(E); P.qi.copy(P.q).invert(); const r = P.mech.root; r.position.copy(P.pos); r.position.y += P.spring * .6; r.quaternion.copy(P.q); if (!fp && P.cruise > .01) { r.position.y -= 2.7 * P.cruise; r.rotateX(-.3 * P.cruise * (1 - P.form)); } if (P.form > 0) { r.position.y += (2.7 * P.cruise - 4.3) * P.form * (fp ? 0 : 1); if (!fp) r.rotateZ(-P.push.x * .3 * P.form); } if (!fp && P.pdt) P.tip(P.pdt, r); G.skiff?.sit(); lamp(); };

const pull = (v, x, y, z, rate, a, dt) => { const k = 1 - Math.exp(-rate * dt); let dx = (x - v.x) * k, dy = y === null ? 0 : (y - v.y) * k, dz = (z - v.z) * k; const l = Math.hypot(dx, dy, dz), m = a * dt; if (l > m) { const q = m / l; dx *= q; dy *= q; dz *= q; } v.x += dx; v.y += dy; v.z += dz; };
/* in orbit there is no down and nothing slows it: thrust adds speed, and the flight computer only trims the drift across it */
const DV = new T.Vector3(); const drift = (P, D, i, wish, any, mv, mz, jets, dt) => { const g = DV.copy(wish), up = mv && i.up ? 1 : 0, dn = mv && i.down ? 1 : 0; g.y = (P.boosting ? mz * Math.sin(P.aimPitch) * .95 : 0) + (up - dn) * .8; const on = any || up || dn, a = (P.boosting ? 88 : 36) * jets * P.F.ac, cap = (P.boosting ? 230 : 95) * jets; P.upT = up ? (P.upT || 0) + dt : 0; P.dnT = dn ? (P.dnT || 0) + dt : 0; D.hold = null;
  if (on) { const l = g.length() || 1; g.divideScalar(l); const v = P.vel.dot(g); P.vel.addScaledVector(g, Math.min(a * Math.min(1, l) * dt, Math.max(0, cap - v))); if (D.assist !== false) { const k = 1 - Math.exp(-(P.boosting ? 1.5 : 1.2) * dt), w = P.vel.dot(g); P.vel.x -= (P.vel.x - g.x * w) * k; P.vel.y -= (P.vel.y - g.y * w) * k; P.vel.z -= (P.vel.z - g.z * w) * k; } } else if (D.assist !== false) P.vel.multiplyScalar(Math.exp(-(P.vel.length() < 12 ? .9 : .22) * dt)); };
function move(dt) {
  const i = P.inp, W = G.world, on = P.boot >= 4, legs = (.6 + .4 * P.frac('leg')) * (P.hp.leg > 0 ? 1 : .75), jets = (.6 + .4 * P.frac('wing')) * (G.guns.cur().heavy || 1) * G.desk.spd(), D = G.desk;
  let ey = G.wrap(P.aimYaw - P.yaw), ep = P.aimPitch - P.pitch;
  if (!on) { P.aimYaw = P.yaw + G.clamp(ey, -.42, .42); P.aimPitch = P.pitch + G.clamp(ep, -.3, .3); P.yr = P.pr = 0; }
  else { P.yr += (ey * 62 - P.yr * 12.2) * dt; P.pr += (ep * 70 - P.pr * 13.5) * dt; P.yaw += P.yr * dt; P.pitch += P.pr * dt; ey = G.wrap(P.aimYaw - P.yaw); if (Math.abs(ey) > .34) P.yaw = P.aimYaw - Math.sign(ey) * .34; }
  P.stun = Math.max(0, P.stun - dt); const f = G.fwd(P.aimYaw, 0, a1), rt = a2.set(Math.cos(P.aimYaw), 0, -Math.sin(P.aimYaw)), mv = on && P.stun <= 0, mx = mv ? i.mx || 0 : 0, mz = mv ? i.mz || 0 : 0, any = Math.abs(mx) + Math.abs(mz) > .05, wish = a3.set(0, 0, 0).addScaledVector(f, mz).addScaledVector(rt, mx); if (wish.lengthSq() > 1) wish.normalize();
  if (i.morph) { if (P.saber) G.sword.draw(false); if (P.F.morph && on && P.alive && (P.form === 0 || P.form === 1)) { P.formOn = !P.formOn; P.kick(.3); G.audio.play('morph', { gain: 1, rate: P.formOn ? 1 : 1.12 }); G.hud.alert(P.formOn ? '고속 형태로 변형' : '인간형으로 변형'); if (!P.formOn) { P.sv += 2; if (P.landed) { P.landed = false; P.airT = 0; P.vel.y = 17; } } } i.morph = false; }
  P.form = G.clamp(P.form + (P.formOn ? dt : -dt) / 1.05, 0, 1); const hull = P.formOn && P.form > .5; if (hull && !any) wish.copy(f).multiplyScalar(.62);
  P.boosting = mv && i.boost && any && P.prop > 0 && !P.dry; if (hull && mv && P.prop > 0 && !P.dry && P.landed) P.boosting = true; P.slide = P.landed && P.boosting; const old = P.vel.clone();
  if (P.landed) {
    const top = P.slide ? (hull ? i.boost ? 158 : 118 : 64 * P.F.sl * (1 + .3 * P.cruise)) * jets : 15 * P.F.wk * legs, rate = P.slide ? hull ? 1.6 : 3.1 : any ? 5 : 7; pull(P.vel, wish.x * top, null, wish.z * top, rate, P.slide ? 120 : P.vel.length() > 20 ? 46 : any ? 30 : 34, dt); if (!any && !P.slide && P.vel.lengthSq() > 400 && Math.random() < dt * 40) G.fx.sparks({ x: P.pos.x + (Math.random() - .5) * 6, y: P.floor + .4, z: P.pos.z + (Math.random() - .5) * 6 }, 2, [4, 1.9, .6], 10);
    // a steep bank pulls the feet down it
    if (G.sim && !G.orbit.on && !G.saga.seq) { const e = 4, x = P.pos.x, z = P.pos.z, h = W.land0(x, z); if (Math.abs(P.floor - h) < 1.5) { const sx = (W.land0(x - e, z) - W.land0(x + e, z)) / (2 * e), sz = (W.land0(x, z - e) - W.land0(x, z + e)) / (2 * e), s = Math.hypot(sx, sz); if (s > .55) { const q = 9.81 * Math.min(1.2, s) * (s > .85 ? 2.6 : 1) * dt; P.vel.x += sx / s * q; P.vel.z += sz / s * q; } } }
    if (i.up && !P.upHeld && mv && P.jumpT <= 0) { P.jumpT = .2; P.sv -= 3.4; G.audio.play('servoUp', { gain: .7 }); }   // knees load first
    if (P.jumpT > 0 && (P.jumpT -= dt) <= 0) { P.landed = false; P.airT = 0; P.hop = true; P.vel.y = 29 * P.F.jp * legs; P.vel.addScaledVector(wish, 10); P.sv += 3; P.kick(.3); G.audio.play('dash', { gain: .9 }); G.audio.play('step', { gain: 1, rate: .8 }); for (let k = 0; k < 12; k++) G.fx.dust(P.pos.x, P.pos.y - 7, P.pos.z, 5); }
  } else if (G.orbit.on) { P.airT += dt; P.hop = false; drift(P, D, i, wish, any, mv, mz, jets, dt);
  } else {
    P.airT += dt; const dir = wish.clone(); if (P.boosting) dir.y = mz * Math.sin(P.aimPitch) * .95; const top = (P.boosting ? 168 : 62) * jets * P.F.ac; pull(P.vel, dir.x * top, null, dir.z * top, any ? P.boosting ? 2.3 : 3.1 : 1.5, any ? P.boosting ? 135 : 60 : 42, dt);
    // up and down answer at once and build while held; a drop eases itself off just above whatever is below
    const roam = G.sim && !G.simu.fight, dn = i.down && on && !(mv && i.up); P.dnT = dn ? (P.dnT || 0) + dt : 0; P.upT = mv && i.up ? (P.upT || 0) + dt : 0;
    const fall = Math.min(roam ? 170 + Math.max(0, P.dnT - .5) * 420 : 170, roam ? 1100 : 170, 34 + P.alt * 1.15), rise = 62 * P.F.jp + (roam ? Math.min(420, Math.max(0, P.upT - .8) * 130) : 0);
    if (D.hold !== null && (P.upT || dn)) D.hold = P.pos.y + P.vel.y * .4; const vy = P.upT ? rise : D.hold !== null && !dn ? G.clamp((D.hold - P.pos.y) * 1.4, -40, 40) : dn ? -fall : (P.boosting ? dir.y * top : 0) + Math.sin(G.time * 2.2) * .5; 
    // off its feet without lift it is only weight; holding up, or the jets, take it again
    if (P.upT > .28 && P.airT > .35 || P.boosting || D.hold !== null || hull || G.skiff?.on) P.hop = false; if (P.hop && !dn) P.vel.y = Math.max(-95, P.vel.y - 15.5 * dt); else { const dv = (vy - P.vel.y) * (1 - Math.exp(-(dn ? 8 : P.upT ? 4.6 : P.vel.y < -90 ? 4.5 : 2.8) * dt)), m = (dn ? 170 : P.upT ? 95 : 165) * dt; P.vel.y += G.clamp(dv, -m, m); }
  }
  P.upHeld = !!i.up;
  if (mv && i.dash && P.dashT <= 0 && P.prop > 5) { const d = any ? wish.clone().normalize() : f.clone().negate(); P.vel.multiplyScalar(any && P.vel.dot(d) > 60 ? .8 : .3).addScaledVector(d, P.landed ? 74 : 112); P.dashV.copy(d); if (P.landed) P.sv -= 1; P.dashT = .7; P.prop -= 7; P.rest = 0; P.kick(.4); G.audio.play('dash', { gain: 1 }); }
  P.dashT -= dt; i.dash = false;
  if (P.mel >= 0 && P.melTgt && P.melTgt.alive && P.mel < .45) { const d = P.melTgt.pos.clone().sub(P.pos), D = d.length(); d.y += D > 25 ? 4 : 0; const gap = D - 16.5 - (P.melTgt.radius > 8 ? P.melTgt.radius : 0); { const u = 1 - Math.exp(-6 * dt); P.aimYaw += G.wrap(G.yawTo(d.x, d.z) - P.aimYaw) * u; P.aimPitch += (G.clamp(Math.atan2(d.y - 1, Math.hypot(d.x, d.z)), -.5, .7) - P.aimPitch) * u; } if (gap > .5) P.vel.lerp(d.normalize().multiplyScalar(Math.min(105, 14 + gap * 7)), 1 - Math.exp(-6 * dt)); else P.vel.multiplyScalar(Math.exp(-7 * dt)); if (P.landed && d.y > 8) P.landed = false; }

  if (G.sim) G.simu.fly(dt, i, old);
  P.pos.addScaledVector(P.vel, dt); for (const e of G.enemies) { if (e.kind === 'wisp' || e.kind === 'ace') continue; const x = P.pos.x - e.pos.x, z = P.pos.z - e.pos.z, D = Math.hypot(x, z) || 1, r = e.kind === 'jang' ? e.radius + 7 : 12.5; if (D < r && Math.abs(P.pos.y - e.pos.y) < (e.kind === 'jang' ? 24 : 13)) { const nx = x / D, nz = z / D, vn = P.vel.x * nx + P.vel.z * nz; P.pos.x += nx * (r - D); P.pos.z += nz * (r - D); if (vn < 0) { P.vel.x -= nx * vn; P.vel.z -= nz * vn; } } }
  const sp = P.vel.length(), hit = W.collide(P.pos, P.vel, 5.6, FEET, dt);
  if (hit && hit.v > 24) { W.damageBuilding(hit.b, hit.v * (hit.b.top < 16 ? 30 : 6)); P.hurt(hit.v * .05, a3.copy(hit.n).negate(), 'missile'); for (let k = 0; k < 9; k++) G.fx.dust(P.pos.x - hit.n.x * 5, P.pos.y + (Math.random() - .5) * 14, P.pos.z - hit.n.z * 5, 8); G.audio.play('crash', { gain: 1 }); }
  let fl = W.floor(P.pos.x, P.pos.z, P.pos.y - FEET); if (hull && (G.sim ? W.wet(P.pos.x, P.pos.z) && P.pos.y < W.land0(P.pos.x, P.pos.z) + 14 : fl < 0)) fl = G.sim ? W.land0(P.pos.x, P.pos.z) : 0; const river = G.sim ? W.wet(P.pos.x, P.pos.z) && P.pos.y - FEET < fl + 40 : fl <= 0, foot = P.pos.y - FEET; P.floor = fl; P.alt = Math.max(0, foot - fl); if (!P.landed && P.alt < 16 && (P.boosting || i.up) && Math.random() < dt * 50) { const x = P.pos.x + (Math.random() - .5) * 12, z = P.pos.z + (Math.random() - .5) * 12; river ? G.fx.spray(x, fl + (G.sim ? 5 : 1.7), z, 8) : G.fx.dust(x, fl + .5, z, 5); }
  if (P.landed) { if (foot > fl + 2.6) { P.landed = false; P.airT = 0; P.hop = !G.orbit.on; } else { P.pos.y = G.damp(P.pos.y, fl + FEET, 16, dt); P.vel.y = 0; } }
  else if (foot <= fl + .05 && P.vel.y <= 0) {
    const v = -P.vel.y; P.pos.y = fl + FEET; P.vel.y = 0; P.landed = true; P.sv -= 1.2 + v * .11; P.kick(G.clamp(.15 + v / 55, .15, .85)); P.stun = G.clamp((v - 9) * .016, 0, .5); P.vel.x *= .72; P.vel.z *= .72; G.audio.play('land', { gain: G.clamp(.45 + v / 45, .45, 1.2) }); const n = 10 + v * .4 | 0; for (let k = 0; k < n; k++) { const a = k / n * 6.28; G.fx.ring(P.pos.x + Math.cos(a) * 4, fl + 1, P.pos.z + Math.sin(a) * 4, Math.cos(a) * (12 + v * .5), Math.sin(a) * (12 + v * .5), river); } W.crushCar(P.pos.x, P.pos.z, 6);
    const b = W.at(P.pos.x, P.pos.z, 1); if (b && v > 12) W.damageBuilding(b, v * 7); if (v > 48) P.hurt((v - 48) * .6, a3.set(0, 1, 0), 'missile');
  }
  if (G.sim) G.simu.after(dt, fl); else { P.pos.x = G.clamp(P.pos.x, -W.bx, W.bx); P.pos.z = G.clamp(P.pos.z, W.z0, W.z1); if (P.pos.y > 330) { P.pos.y = 330; P.vel.y = Math.min(0, P.vel.y); } P.edge = Math.abs(P.pos.x) > W.bx - 90 || P.pos.z < W.z0 + 90 || P.pos.z > W.z1 - 90 || P.pos.y > 310; }

  // stride
  const h = Math.hypot(P.vel.x, P.vel.z), va = P.vel.dot(f), vs = P.vel.dot(rt); P.stride = P.landed && !P.slide ? G.clamp(h / 12, 0, 1) * (va < -1 ? -1 : 1) : 0; const want = h > 2 ? Math.atan2(-vs * (va < -1 ? -1 : 1), Math.abs(va)) : 0; P.hipYaw = P.landed ? G.clamp(want, -1, 1) : G.damp(P.hipYaw, 0, 3, dt);
  if (P.landed && !P.slide && h > 1.2) { const o = P.walk; P.walk += G.models.gait(h) * dt; if (Math.floor(P.walk / Math.PI) !== Math.floor(o / Math.PI)) { const s = Math.floor(P.walk / Math.PI) % 2 ? 1 : -1; P.sv -= 1.25; P.side = s; P.kick(.17); G.audio.play('step', { gain: .66, rate: .92 + Math.random() * .12, pan: s * .35 }); G.audio.play('joint', { gain: .5, rate: .9 + Math.random() * .2, pan: -s * .3 }); const fx = P.pos.x + rt.x * s * 1.5, fz = P.pos.z + rt.z * s * 1.5; if (W.crushCar(fx, fz, 3.4)) G.audio.play('crash', { gain: .5, rate: 1.4 }); for (let k = 0; k < 3; k++) river ? G.fx.spray(fx, 1.7, fz, 5) : G.fx.dust(fx, fl + .4, fz, 2.6); } } else P.side = G.damp(P.side || 0, 0, 5, dt);
  // skimming: twin rooster tails off the binder tips, and a low hull that leans into the turn
  if (P.cruise > .4 && Math.random() < dt * 50) for (const s of [-1, 1]) { const q = { x: P.pos.x + rt.x * s * 5.5 - f.x * 4, z: P.pos.z + rt.z * s * 5.5 - f.z * 4 }; river ? G.fx.spray(q.x, 1.8, q.z, 6) : G.fx.sparks({ x: q.x, y: fl + .4, z: q.z }, 1, [4, 1.9, .6], 12); }
  if (P.slide && Math.random() < dt * 60) { for (const s of [-1.6, 1.6]) { const q = { x: P.pos.x + rt.x * s, y: fl + .3, z: P.pos.z + rt.z * s }; river ? G.fx.spray(q.x, 1.7, q.z, 7) : G.fx.sparks(q, 2, [4, 1.9, .6], 12); if (!river && Math.random() < .5) G.fx.dust(q.x, q.y, q.z, 4); } }
  P.acc.copy(P.vel).sub(old).divideScalar(dt); if (P.acc.length() > 160) P.acc.setLength(160); P.push.lerp(a3.copy(P.acc).applyQuaternion(P.qi).multiplyScalar(1 / 70).clampLength(0, 1), 1 - Math.exp(-6 * dt)); P.g = G.damp(P.g, (G.orbit.on && !P.landed ? 0 : 1) + P.acc.length() / 9.8, 5, dt); if (G.saga.seq) P.g = Math.min(P.g, 7.5);
  P.roll = G.damp(P.roll, P.landed ? (P.side || 0) * -.012 * (P.stride ? 1 : 0) - P.push.x * (.03 + .1 * P.cruise) : G.clamp(-P.push.x * .12, -.12, .12), 6, dt); P.camRoll = P.roll * .8; if (G.sim && !P.landed) { P.roll = G.damp(P.roll, G.simu.bank, 8, dt); P.camRoll = P.roll * .92; } P.sv += (-P.spring * 95 - P.sv * 10.5) * dt; P.spring = G.clamp(P.spring + P.sv * dt, -1.9, .8);

  // skim form: the frame drops into a low stance and rides its own wake
  { const c = !!P.F.cruise && P.slide && P.mel < 0; if (c !== P.cruOn) { P.cruOn = c; G.audio.play('servoUp', { gain: .9, rate: c ? 1.3 : .9 }); G.audio.play('joint', { gain: 1, rate: c ? 1.1 : .8 }); if (c) P.sv -= 1.8; } P.cruise = G.damp(P.cruise, c ? 1 : 0, 6, dt); }

  // one gauge: boosters burn it, and it comes back whenever they rest, faster on the ground
  const cost = P.boosting ? (P.landed ? hull ? i.boost ? 3 : .2 : 3 - P.cruise : 4.2) : !P.landed && i.up ? 1.6 : 0; P.rest = cost ? 0 : P.rest + dt; P.prop = G.clamp(P.prop + (cost ? -cost : P.rest > .4 ? P.landed ? 38 : 15 : 0) * dt, 0, 100); if (P.prop <= 0 && !P.dry) { P.dry = true; G.hud.alert('부스트 소진. 잠시 놓으면 회복'); G.audio.play('liftFail', { gain: .5 }); } if (P.prop > 18) P.dry = false;
  G.audio.loop('lift', P.landed ? .25 : 1, 0);
  const u = P.boosting ? 1 : P.landed ? 0 : i.up ? .7 : any ? .35 : .1; P.thr = G.damp(P.thr, u, 9, dt); G.audio.loop('thrust', P.thr * .9); G.audio.loop('wind', G.orbit.on ? G.orbit.heat.value : G.clamp(sp / 190, 0, 1)); G.audio.loop('servo', G.clamp(Math.abs(P.yr) * .5 + Math.abs(P.pr) * .45 + (P.mel >= 0 ? .8 : 0), 0, 1));
}

function arms(dt) {
  const i = P.inp, C = G.combat, on = P.boot >= 4 && P.alive, cam = G.camera, dir = cam.getWorldDirection(a1).clone(), eye = cam.position;
  let best = null, bs = .36; for (const e of G.enemies) { const d = a2.copy(e.pos).sub(eye), D = d.length(), an = d.angleTo(dir) - (e === P.target ? .05 : 0) - (e === P.pref ? .30 : 0); if (an < bs && D < 900) { bs = an; best = e; } } P.target = best;
  P.lead = null; if (best) { P.tDist = best.pos.distanceTo(eye); P.lead = best.mid().addScaledVector(best.vel, P.tDist / 1000); }
  const asst = G.touch ? .13 : .06; let aim = dir; if (P.lead) { const l = P.lead.clone().sub(eye).normalize(); if (!G.wreck.naked && l.angleTo(dir) < (P.fixed ? asst * 1.6 : asst * .35)) aim = l; }
  const eh = C.rayEnemies(eye, aim, 1000), wh = G.world.ray(eye, aim, 1000, 4), dist = Math.max(26, Math.min(eh ? eh.t : 1000, wh ? wh.t : 1000)), pt = eye.clone().addScaledVector(aim, dist), mz = P.mech.muzzle.getWorldPosition(V()); P.range = dist < 999 ? dist : 0;
  G.sword.pre(dt, on); const busy = P.sb > .02; P.lower = G.damp(P.lower, G.guns.sw > 0 ? 1.25 : G.guns.rl > 0 ? .42 : on && !(P.slide && !i.fire && !i.heavy) ? 0 : P.boot >= 4 ? .22 : 1, 5, dt); P.aimB.copy(pt).sub(a2.set(2.2, 3.4, -4).applyQuaternion(P.q).add(P.pos)).normalize().applyQuaternion(P.qi);
  P.recoil = G.damp(P.recoil, 0, 9, dt); P.chCool -= dt; const spread = P.hp.armR > 0 ? 0 : .028;
  G.guns.update(dt, { on: on && !busy, fire: i.fire, mz, pt, spread });
  const solid = G.guns.cur().kind === 'shell' || G.guns.cur().kind === 'rocket', cz = mz;
  if (on && i.heavy && P.chCool <= 0 && P.hp.armR > 0) { if (P.charge === 0) G.audio.play('chargeUp', { gain: .7 }); P.charge = Math.min(1, P.charge + dt / P.F.ht); if (Math.random() < P.charge * dt * 50) G.fx.flash(cz, 1 + P.charge * 1.6, [1.6, 2.2, 2.8], .06, P.vel); if (P.charge > .9) P.kick(dt * 1.9); }
  else if (P.charge > 0) {
    if (P.charge > .35 && on) { const L = Math.min(dist + 12, P.F.hr), d = pt.sub(cz).normalize(), c = P.charge; P.beam = { t: .42, d, L, c, solid }; G.stats.shots++; if (eh && eh.t <= P.F.hr && (!wh || eh.t <= wh.t + 8)) eh.e.hurt(P.F.hv * c * (P.gk || 1), eye.clone().addScaledVector(aim, eh.t), eh.h); else if (wh && wh.b && wh.t <= P.F.hr) G.world.damageBuilding(wh.b, 520 * c); const end = cz.clone().addScaledVector(d, Math.min(L, dist)); if ((eh || wh) && dist <= P.F.hr) { G.fx.boom(end, .8 * c, [2, 2.8, 3.6]); if (!eh || wh && wh.t < eh.t) G.scar(wh, end, 3 + 5 * c); G.audio.play('boom', { pos: end, gain: .7 }); } P.chCool = P.F.hcd; P.recoil = 3.2; P.sv -= 1.5; P.kick(.7 * c); P.vel.addScaledVector(d, P.landed ? -9 * c : -26 * c); G.audio.play('lance', { gain: 1.1 }); G.fx.light(cz, 0xbcdcff, 900, 7); } G.audio.stop('chargeUp'); P.charge = 0;
  }
  if (P.beam) { P.beam.t -= dt; const k = P.beam.t / .42; if (k <= 0) P.beam = null; else G.fx.beam(1, cz, a2.copy(cz).addScaledVector(P.beam.d, P.beam.L), 1.05 * P.beam.c * k + .08, [1.8, 3, 4.2], k); }
  if (P.darts < P.F.darts && (P.dartRe += dt) > 1.05) { P.dartRe = 0; P.darts++; if (P.darts === P.F.darts) G.audio.play('ready'); }
  P.locks = P.locks.filter(e => e.alive);
  if (on && i.paint && P.darts > 0) { if (!P.painting) { P.painting = true; P.lockIds = []; } if ((P.paint -= dt * (P.hp.head > 0 ? 1 : .5)) < 0 && P.locks.length < P.darts) { const c = G.enemies.filter(e => a2.copy(e.pos).sub(eye).angleTo(dir) < .42 && P.locks.filter(l => l === e).length < (e.kind === 'jang' ? 12 : 4)).map(e => [e, P.locks.filter(l => l === e).length * 2 + a2.copy(e.pos).sub(eye).angleTo(dir)]).sort((a, b) => a[1] - b[1]); if (c[0]) { P.locks.push(c[0][0]); P.paint = .1; { const e = c[0][0]; let n = P.lockIds.indexOf(e); if (n < 0) n = P.lockIds.push(e) - 1; const q = a3.copy(e.pos).sub(eye); G.audio.play('lock', { gain: .65, rate: [1, 1.125, 1.335, 1.5, 1.685, 2][n % 6], pan: G.clamp(-Math.sin(G.wrap(G.yawTo(q.x, q.z) - P.aimYaw)) * 1.6, -.8, .8) }); } } } }
  else if (P.painting) { P.painting = false; if (P.locks.length && on) { P.darts -= P.locks.length; P.dartRe = -2; P.sv -= 1; C.launchDarts([...P.locks]); G.stats.darts += P.locks.length; } P.locks = []; }
  if (on && i.flare && P.flares > 0) { P.flares--; C.flare(P); } i.flare = false;
  // blade
  G.sword.step(dt, dir);
}
P.update = dt => {
  G.blade.trail(P.mech, P.mel > .33 && P.mel < .64, dt, false); G.sword.glow(dt); G.models.edgeT.value = G.time; P.hitT += dt; if (P.boot >= 4) P.flex += dt; if (P.alive) { P.pdt = dt; move(dt); P.place(); P.pdt = 0; P.pose(dt); P.mech.root.updateMatrixWorld(); G.wreck.update(dt); G.wear.update(dt); G.proc.update(dt); if (G.sim && !G.simu.world || G.saga.seq) { P.target = P.lead = null; P.range = 0; P.lower = G.damp(P.lower, P.boot >= 4 ? .8 : 1, 5, dt); G.sword.idle(dt); } else arms(dt); } else { P.vel.y -= 20 * dt; P.vel.multiplyScalar(Math.exp(-.6 * dt)); P.pos.addScaledVector(P.vel, dt); const f = G.world.floor(P.pos.x, P.pos.z, P.pos.y - 4) + 5; if (P.pos.y < f) { P.pos.y = f; P.vel.y *= -.2; } P.roll = G.damp(P.roll, .7, 1, dt); P.camRoll = P.roll; P.place(); P.pose(dt); }
  P.trauma = Math.max(0, P.trauma - dt * 1.6); for (const [k, n, y] of [['armR', 1, 3], ['armL', -1, 3], ['wing', 0, 5], ['leg', .4, -3]]) if (P.hp && P.hp[k] < G.PARTS[k][1] * .35 && Math.random() < dt * 3) G.fx.sparks(a2.set(n * 3.6, y, -3).applyQuaternion(P.q).add(P.pos), 6, [5, 3, 1.2], 10);
};
/* the outside attitude: the whole machine tips into its own thrust, banks through a turn and rears back to brake. The cockpit view keeps its own, gentler motion */
const att = { x: 0, z: 0, vx: 0, vz: 0 }, attQ = new T.Quaternion(), attI = new T.Quaternion(), bv = new T.Vector3(), aimO = new T.Vector3(), piv = new T.Vector3();
P.tip = (dt, r) => {
  bv.copy(P.vel).applyQuaternion(P.qi); if (G.sim && !P.boosting) bv.multiplyScalar(1 / 80); else bv.multiplyScalar(1 / 168); bv.clampLength(0, 1); const ride = G.skiff && G.skiff.on, s = G.saga && G.saga.seq || P.form > 0 || P.cruise > .3 ? 0 : P.mel >= 0 ? .35 : P.landed ? P.slide ? .3 : .12 : ride ? .4 : 1;
  const wx = s * (bv.z * .42 + P.push.z * .34 + Math.max(0, -bv.y) * .1), wz = s * (-bv.x * .34 - P.push.x * .36 - G.clamp(P.yr, -2, 2) * -.12), h = Math.min(dt, .033);
  att.vx += ((wx - att.x) * 46 - att.vx * 8.6) * h; att.vz += ((wz - att.z) * 46 - att.vz * 8.6) * h; att.x = G.clamp(att.x + att.vx * h, -.8, .8); att.z = G.clamp(att.z + att.vz * h, -.7, .7);
  attQ.setFromEuler(E.set(att.x, 0, att.z)); attI.copy(attQ).invert(); if (P.landed || ride) { piv.set(0, -FEET, 0); r.position.add(bv.copy(piv).applyQuaternion(P.q)); piv.applyQuaternion(attQ).applyQuaternion(P.q); r.position.sub(piv); bv.copy(P.vel).applyQuaternion(P.qi).multiplyScalar(1 / 168).clampLength(0, 1); }
  r.quaternion.multiply(attQ); P.bv = bv;
};
P.pose = dt => {
  // guns stay up while there is anything to point them at, and for a moment after
  P.hot = P.inp.fire || P.inp.heavy || P.charge > 0 || P.sb > .02 || P.guard > .02 || P.target && P.tDist < 700 || G.enemies.some(e => e.alive && e.pos.distanceTo(P.pos) < 260) || G.guns.rl > 0 || G.guns.sw > 0 ? 2.2 : Math.max(0, (P.hot || 0) - dt);
  const ride = !!(G.skiff && G.skiff.on); if (ride) P.squat = G.damp(P.squat ?? .55, .55 + .75 * (P.rush || 0) + G.clamp(-P.spring, 0, 1.2) * .7 + Math.min(.5, P.push.length() * .5), 7, dt); else P.squat = .55;
  const m = P.mech, fp = G.view === 'cockpit', p = m.p, fl = P.flex, rs = P.boot >= 4 && fl < 3 ? Math.sin(G.clamp(fl / 3, 0, 1) * Math.PI) : 0;
  m.pose(G.time, dt, { big: true, fp, air: !P.landed && !(G.skiff && G.skiff.on), phase: P.walk, stride: P.stride, hipYaw: P.hipYaw, crouch: P.landed ? Math.max(0, -P.spring) * .9 : ride ? P.squat : 0, slide: P.slide, ride, quiet: ride, spin: { y: P.yr, p: P.pr }, calm: P.hot > 0 || G.duel.live ? 0 : 1, gas: fp ? null : P.vel, cruise: P.cruise, thrust: P.thr, push: P.push, vel: fp ? null : P.bv, aim: fp ? P.aimB : aimO.copy(P.aimB).applyQuaternion(attI), recoil: P.recoil, lower: P.lower, melee: P.mel, morph: P.form, guard: P.guard, cutDir: P.cutDir, saber: P.sb || 0, spread: P.boosting ? 1 : P.landed ? .1 : .5, raise: rs, curl: rs > .1 ? (Math.sin(fl * 7) > 0 ? 1 : .05) : .4 });
  p.chest.visible = p.head.visible = p.pelvis.visible = !fp; if (p.nose) p.nose.visible = !fp; p.wings.visible = !fp || P.form > .3; p.padL.visible = p.padR.visible = !fp; { const h = !(fp && P.form > .25); for (const n of ['uarmL', 'uarmR', 'farmL', 'farmR', 'handL', 'handR', 'thighL', 'thighR', 'shinL', 'shinR', 'footL', 'footR']) p[n].visible = h; if (!h) p.wings.children.forEach(w => { w.position.y -= 5.4 * P.form; }); } G.wreck.hide(m);
};
P.camera = (cam, dt) => {
  const s = P.trauma * P.trauma, t = G.time * 31, n = k => Math.sin(t * k) * .6 + Math.sin(t * k * 2.3 + k) * .4, buzz = P.boosting ? .0016 : 0;
  const mq = P.mel >= 0 ? G.smooth(.32, .56, P.mel) * (1 - G.smooth(.62, 1, P.mel)) : 0, mw = P.mel >= 0 ? G.smooth(0, .24, P.mel) * (1 - G.smooth(.32, .46, P.mel)) : 0, md = P.cutDir === 'r' ? -1 : P.cutDir === 'v' || P.cutDir === 's' ? 0 : 1, mz = (mq - mw * .6) * md; if (P.mel < 0) P.swr = 0; else P.swr = mz;
  E.set((P.cutDir === 'v' && P.mel >= 0 ? (mw * .5 - mq) * .055 : 0) + P.aimPitch + n(1.1) * .04 * s + n(3.1) * buzz + P.spring * .012, P.aimYaw + mz * .04 + n(1.37) * .04 * s + n(2.7) * buzz, P.camRoll + G.cockpit.seat.r.z + mz * .075 + n(.9) * .05 * s); cam.quaternion.setFromEuler(E);
  cam.position.copy(EYE).applyQuaternion(P.q).add(P.pos); cam.position.y += P.spring - 1.1 * P.cruise * (1 - P.form) - 3.6 * P.form + n(1.9) * .2 * s; cam.position.addScaledVector(a1.set(Math.cos(P.aimYaw), 0, -Math.sin(P.aimYaw)), (P.side || 0) * .1); if (G.view === 'cockpit') { a1.copy(G.cockpit.seat.p).multiplyScalar(2.4).applyQuaternion(P.q); cam.position.add(a1); }
  cam.fov = G.damp(cam.fov, G.baseFov + (P.boosting ? 6 : 0) + 7 * P.cruise + 9 * P.form - P.charge * Math.max(P.F.zoom, G.guns.cur().zoom || 0) + 16 * (P.rush || 0) - (G.desk.hov?.o ? 26 : G.desk.hov?.z ? 14 : 0) - (G.desk.zoom && !P.inp.look ? 30 : 0), 5, dt || .0001); cam.updateProjectionMatrix();
};
})();
