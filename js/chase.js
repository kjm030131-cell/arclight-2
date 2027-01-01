// chase.js : the outside camera. Follows close and steady in a fight, orbits freely on request, and frames the climb to space and the fall back
(() => {
const T = window.THREE, G = window.G, P = G.player, cl = G.clamp, H = G.chase = { dist: 27, k: 1 }, V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), E = new T.Euler(0, 0, 0, 'YXZ'), q = new T.Quaternion(), p = V(), to = V(), lag = V(), rt = V();
let side = 5.5, dist = 27, up = 4.6, yaw = 0, pit = 0, fresh = true, cine = 0, C = null, pad = null, near = 0, low = 0, foe = null; H.cut = () => { fresh = true; C = null; cine = 0; };
/* shots by phase: [az round the machine from dead astern, height angle, distance, field of view] */
const shot = s => {
  if (s.k === 'cat') return s.g >= 0 ? [.95 - s.g * .12, .10, 26 + s.g * 15, 70] : s.st === 0 ? [2.3 - s.t * .07, .42, 11.6, 84] : s.st === 1 ? [2.35 - s.t * .03, -.04, 25, 46] : [.98, .02, 25, 56];
  if (s.k === 'up') return s.t < 1.5 ? [2.35, -.12, 25, 48] : s.t < 2.4 ? [.55, -.05, 17, 50] : s.t < 5.4 ? [0, 0, 0, 58, 1] : s.t < 9.5 ? [2.62, .30, 34, 60] : s.t < 16 ? [.62, .46, 46, 62] : P.pos.y < 25000 ? [1.5, .06, 58, 50] : P.pos.y < 31500 ? [1.05, .16, 44, 58] : P.pos.y < 40000 ? [2.7, .62, 40, 64] : [1.25 - (s.t - 17) * .012, .14, 66, 52];
  if (s.k === 'coast') return s.t < 5.5 ? [1.7 - s.t * .06, .16, 58, 50] : [0, .13, 30, 60]; const u = s.heat || 0, o = G.orbit.on;
  return s.t < 3.6 ? [2.35, .06, 27, 52] : o && u < .10 ? [.75, .30, 36, 58] : o && u < .75 ? [1.45, .10, 58, 52] : o || P.pos.y > 33000 ? [2.25 + Math.sin(s.t * .14) * .2, .34, 60, 54] : P.pos.y > 18500 ? [.95, .30, 62, 56] : P.pos.y > 12600 ? [2.3, .16, 40, 58] : [.25, .24, 34, 64]; };
/* blades out and somebody within reach: the camera steps out to the right, so both machines stand side by side in the picture and no stroke happens behind my own back */
const blades = (dt, orbit) => {
  if (foe && !G.enemies.includes(foe)) foe = null; const reach = e => e && e.alive && e.pos.distanceToSquared(P.pos) < (e === foe ? 46 * 46 : 34 * 34); let on = 0;
  if (P.saber && !G.orbit.on && !(P.rush > .3)) { if (!reach(foe)) { foe = null; let b = 1e9; for (const e of G.enemies) if (reach(e)) { const d = e.pos.distanceToSquared(P.pos); if (d < b) { b = d; foe = e; } } } if (foe) { const a = Math.atan2(P.pos.x - foe.pos.x, P.pos.z - foe.pos.z); on = cl(1.9 - Math.abs(G.wrap(a - P.aimYaw)) * 1.5, 0, 1); } } else foe = null;
  near = fresh ? on : near + cl(on * (1 - orbit) - near, -dt * .9, dt * 1.7); return near * near * (3 - 2 * near); };
const damp = (a, b, k, dt) => a + (b - a) * (1 - Math.exp(-k * dt));
H.update = (cam, dt) => {
  const s = G.saga.seq, i = P.inp, free = !!i.look, tr = P.trauma * P.trauma, t = G.time * 31, n = k => (Math.sin(t * k) * .6 + Math.sin(t * k * 2.3 + k) * .4) * tr;
  if (!free) { const k = Math.exp(-7 * dt); P.hx = G.wrap(P.hx) * k; P.hy *= k; if (Math.abs(P.hx) + Math.abs(P.hy) < .004) P.hx = P.hy = 0; }
  const orbit = Math.min(1, (Math.abs(G.wrap(P.hx)) + Math.abs(P.hy)) * 1.6); H.on = !!s; H.k = 1 - orbit;
  // the load the machine feels pushes the view the other way for a moment, so a burst of thrust reads as weight
  lag.lerp(p.copy(P.push).multiplyScalar(-3.4), 1 - Math.exp(-5 * dt));
  if (s) {
    const S = shot(s), a = P.yaw, K = G.korea; if (S[4]) { // the camera stays where it was and lets the machine go
      if (!pad) { p.set(Math.sin(a + .8) * 30, -15, Math.cos(a + .8) * 30).add(P.pos); pad = { x: p.x + K.ox, y: Math.max(p.y, K.land(p.x, p.z) + 4), z: p.z + K.oz }; } cam.position.set(pad.x - K.ox + n(1.9) * .5, pad.y + n(1.3) * .5, pad.z - K.oz); to.copy(P.pos); const D = cam.position.distanceTo(to); cam.fov = cl(2 * Math.atan(Math.max(17, D * .10) / D) * 57.3, 13, 62); cam.up.set(0, 1, 0); cam.lookAt(to); fresh = true; C = null; cine = 1; return cam.updateProjectionMatrix(); } pad = null; if (!C) C = [0, .16, 27, 62]; const k = fresh ? 99 : s.t < .3 && s.k !== 'coast' ? 5 : 1.25; C = C.map((v, j) => j ? damp(v, S[j], k, dt) : v + G.wrap(S[0] - v) * (1 - Math.exp(-k * dt)));
    const az = a + C[0] + P.hx, el = cl(C[1] - P.hy, -1.35, 1.35), R = C[2] * (H.zoom || 1); p.set(Math.sin(az) * Math.cos(el), Math.sin(el), Math.cos(az) * Math.cos(el)).multiplyScalar(R); cam.position.copy(P.pos).add(p); to.copy(P.pos); to.y += s.k === 'up' && s.t > 2.4 ? 2 : 3.6; cam.fov = C[3];
    cam.position.x += n(1.9) * .35; cam.position.y += n(1.3) * .35; cam.up.set(0, 1, 0); cam.lookAt(to); cam.rotateZ(n(.9) * .012); fresh = false; cine = 1; side = 0; dist = R; H.C = C; return cam.updateProjectionMatrix();
  }
  if (cine > 0) cine = Math.max(0, cine - dt / 1.6); const c = cine * cine * (3 - 2 * cine), form = P.form || 0, sp = P.vel.length();
  yaw = P.aimYaw + P.hx; pit = cl(P.aimPitch + P.hy, -1.3, 1.3);
  const bl = blades(dt, orbit); H.blades = bl;
  /* standing on its wheels the body lies far lower than one that stands on its feet: the camera sinks with it and steps back, so the tail stays in the picture */ { const on = P.whl && P.landed ? 1 - orbit : 0; low = fresh ? on : damp(low, on, 2.2, dt); }
  const wantD = ((P.landed || G.skiff.on ? 24 : 27) + 9 * (P.rush || 0) + 4 * form + (G.simu.world && !G.orbit.on && G.saga.data()?.boost ? 9 : 0) + (G.skiff.on ? 10 : P.landed ? 0 : 2) + 3 * Math.min(1, sp / 170)) * (1 + (H.zoom ? H.zoom - 1 : 0) * orbit) + 5 * orbit + 2 * bl + 6 * low, aim = P.target && P.target.alive ? 1 : 0, wantS = (7.6 + 1.8 * aim) * (1 - orbit) * (1 - .7 * (P.rush || 0)) * (P.charge > .2 ? 1.25 : 1); dist = fresh ? wantD : damp(dist, wantD, 3.2, dt); side = fresh ? wantS : damp(side, wantS, 5, dt); up = damp(up, 8.2 + 1.5 * aim - (3 + 1.5 * aim) * orbit - 3.2 * bl - 3.6 * low, 4, dt);
  E.set(pit * .92 + n(1.1) * .03, yaw + .62 * bl + n(1.37) * .03, (P.camRoll || 0) * .35 + n(.9) * .03); q.setFromEuler(E); p.set(side + lag.x * (1 - orbit), up + lag.y * .6, dist + lag.z).applyQuaternion(q);
  // never behind a wall or under the ground: shorten the arm to whatever is clear
  const L = p.length(); rt.copy(p).divideScalar(L); to.copy(P.pos); to.y += 4.5; if (!G.orbit.on) { const h = G.world.ray(to, rt, L + 3, 3); if (h && !h.ground && h.t < L + 2) p.multiplyScalar(cl((h.t - 2.5) / L, .3, 1)); } cam.position.copy(P.pos).add(p); if (!G.orbit.on) { const f = G.sim ? Math.max(G.korea.land(cam.position.x, cam.position.z), G.korea.floor(cam.position.x, cam.position.z, cam.position.y) || -1e5) + 2.5 : 3; if (cam.position.y < f && f < 1e5) cam.position.y = f; }
  cam.quaternion.copy(q); if (orbit > .02) { const m = cam.quaternion.clone(); cam.lookAt(to); cam.quaternion.slerpQuaternions(m, cam.quaternion.clone(), Math.min(1, orbit * 1.4)); }
  if (c > 0 && C) { const az = P.yaw + C[0], el = C[1]; to.set(Math.sin(az) * Math.cos(el), Math.sin(el), Math.cos(az) * Math.cos(el)).multiplyScalar(C[2]).add(P.pos); cam.position.lerp(to, c); const m = cam.quaternion.clone(); cam.lookAt(P.pos); cam.quaternion.slerpQuaternions(m, cam.quaternion.clone(), c); } else C = null;
  cam.fov = (fresh ? 1 : 0) ? 62 : damp(cam.fov, 62 + (P.boosting ? 4 : 0) + 15 * (P.rush || 0) - P.charge * 8 * (1 - orbit), 5, dt || .001); cam.updateProjectionMatrix(); fresh = false;
};
})();
