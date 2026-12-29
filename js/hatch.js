// hatch.js : the chest hatch as a machine. A tall opening through the armour, closed by a pressure door that is held by eight bolts and runs up its rails,
// and beyond it the outer armour in two slabs: the upper one is lifted by rams, the lower one folds down into a step.
// The shapes come from Blender (tools/blender/hatch.py). One number m runs the whole sequence, forwards or backwards
(() => {
const T = window.THREE, G = window.G, H = G.hatch = { m: 0 }, V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), UP = V(0, 1, 0);
const S = (a, b, x) => G.smooth(a, b, x), CY = -.375, BY = [1.05, .05, -.95, -1.95], TOP = 2.25, FOOT = -2.59, ZD = -3.07;
/* a heavy thing on a screw: slow start, steady run, a small knock against the stop */
const run = (a, b, x) => { x = G.clamp((x - a) / (b - a), 0, 1); const y = x < .82 ? (x = x / .82, x * x * (1.6 - .6 * x)) : 1 - .012 * Math.sin((x - .82) / .18 * 6.283) * (1 - x) / .18; return y; };
H.eye = m => S(.66, .95, m);
let g, door, bolts = [], upper, lower, rams = [], leds, puffs = [], beam, last = null;
H.make = hull => {
  const K = G.models.skin, P = n => { const o = new T.Group(); o.add(K.piece('hatch', n)); return o; };
  g = H.g = new T.Group(); g.visible = false; hull.add(g); g.add(P('frame'));
  door = P('door'); g.add(door); for (const s of [-1, 1]) BY.forEach((y, i) => { const b = P('bolt'); b.rotation.z = s < 0 ? Math.PI : 0; if (s < 0) b.children[0].rotation.x = Math.PI; b.position.set(s * 1.24, y - CY, .095); b.userData = { s, i }; door.add(b); bolts.push(b); });
  upper = P('upper'); upper.position.set(0, TOP, -3.93); lower = P('lower'); lower.position.set(0, FOOT, -3.93); g.add(upper, lower);
  const ram = (k, a, b, on) => { const o = { B: P('bigB'), R: P('bigR'), a, b, on }; o.B.scale.setScalar(k); o.R.scale.setScalar(k); g.add(o.B, o.R); rams.push(o); };
  for (const s of [-1, 1]) { ram(1, V(s * 1.36, -.10, -3.52), V(s * 1.50, -.62, .14), upper); ram(.7, V(s * 1.36, -1.0, -3.52), V(s * 1.50, .60, .14), lower); }
  leds = new T.MeshBasicMaterial({ color: 0xff7a1a }); const k = new G.Kit(1); for (let i = -1; i <= 1; i++) for (let j = -2; j <= 2; j++) k.box(leds, .085, .026, .01, i * .74 + j * .105, 2.025, -2.553, 0, 0, 0, 0); g.add(k.build(false));
  // vapour where the pressure lets go
  const c = G.canvas(64, 64, (x, w) => { const q = x.createRadialGradient(32, 32, 0, 32, 32, 32); q.addColorStop(0, 'rgba(255,255,255,.55)'); q.addColorStop(.5, 'rgba(255,255,255,.18)'); q.addColorStop(1, 'rgba(255,255,255,0)'); x.fillStyle = q; x.fillRect(0, 0, w, w); }), tx = G.tex(c);
  for (let i = 0; i < 18; i++) { const s = new T.Sprite(new T.SpriteMaterial({ map: tx, transparent: true, depthWrite: false, opacity: 0, color: 0xaab4b8 })); s.visible = false; g.add(s); puffs.push({ s, t: 9, v: V() }); }
  beam = new T.PointLight(0xffa040, 0, 9, .9); beam.position.set(0, .75, -1.35); hull.add(beam); H.set(0, 0, 0);
};
const gas = () => puffs.forEach((p, i) => { p.t = -Math.random() * .14; const s = i % 2 ? 1 : -1, y = -1.6 + (i >> 1) / 8 * 3.4; p.s.position.set(s * 1.33, y, -2.80); p.v.set(-s * (.5 + Math.random() * .7), .1 + Math.random() * .3, .45 + Math.random() * .4); p.s.material.rotation = Math.random() * 6; });
/* [when, sound going out, sound coming back, how hard the frame knocks] */
const CUE = [[.03, ['panel', .4, .7], null, 0], [.13, ['servoUp', .35, 1.1], ['switch', .5, .8], 0], [.27, ['servoUp', .55, .75], ['servoUp', .4, .7], 0], [.31, ['clamp', .4, 1.3], ['clamp', .55, 1.0], .15], [.335, ['clamp', .4, 1.2], ['clamp', .5, 1.1], .15], [.36, ['clamp', .45, 1.35], ['clamp', .5, 1.2], .15], [.45, ['vent', .75, 1], null, .1], [.50, ['hatch', .9, .95], ['clang', .7, .7], .5], [.62, ['clang', .55, .6], ['clamp', .8, .7], .45], [.66, ['servoUp', .7, .5], ['hatch', .7, 1.15], 0], [.945, ['clamp', .8, .65], ['servoUp', .7, .5], .4]];
const B = V(), F = V(), tie = (o, a, b) => { F.copy(b).sub(a).normalize(); o.B.position.copy(a); o.R.position.copy(b); o.B.quaternion.setFromUnitVectors(UP, F); o.R.quaternion.copy(o.B.quaternion); };
/* put every part where it belongs at m; loud plays what is passed on the way */
H.set = (m, dt = 0, day = 0, loud = true) => {
  if (!g) return; const was = last ?? m, dir = m - was; last = H.m = m; if (dir && loud && Math.abs(dir) < .3) for (const [t, o, c, k] of CUE) if (dir > 0 ? was < t && m >= t : was >= t && m < t) { const q = dir > 0 ? o : c; if (q) G.audio.play(q[0], { gain: q[1], rate: q[2] }); if (k) G.cockpit.knock(k); if (t === .45 && dir > 0) gas(); }
  g.visible = m > .1; if (!g.visible) { beam.intensity = 0; return; } const T0 = G.time;
  for (const b of bolts) { const { s, i } = b.userData, q = run(.28 + i * .025, .36 + i * .025, m); b.position.x = s * (1.24 - .16 * q); }
  const u = run(.50, .74, m); door.position.set(0, CY + 4.55 * u, ZD - .035 * S(.43, .48, m) + (dir && m > .5 && m < .74 ? Math.sin(T0 * 90) * .003 : 0)); door.visible = u < .985;
  const lift = S(.60, .64, m) * .04; upper.rotation.x = lift + 1.92 * run(.65, .95, m); lower.rotation.x = -lift - 1.5 * run(.62, .88, m); upper.position.z = lower.position.z = -3.93 - .06 * S(.60, .64, m);
  for (const r of rams) { r.on.updateMatrix(); tie(r, r.a, B.copy(r.b).applyMatrix4(r.on.matrix)); }
  for (const p of puffs) { p.t += dt; const l = p.t / .9; p.s.visible = l > 0 && l < 1; if (p.s.visible) { p.s.position.addScaledVector(p.v, dt); p.v.multiplyScalar(Math.exp(-dt * 2)); p.s.scale.setScalar(.35 + 1.5 * l); p.s.material.opacity = .42 * (1 - l) * Math.min(1, l * 8); } }
  const live = m > .12 && m < .955, sw = Math.max(0, Math.sin(T0 * 7)) ** 3; leds.color.set(m >= .955 ? 0x2f9f58 : m > .42 ? 0xff8a1e : 0xc8341a).multiplyScalar(live ? .6 + 1.4 * sw : 1); beam.color.setRGB(1, .82 - .22 * sw, .62 - .36 * sw); beam.intensity = live ? 13 + 7 * sw : 2.5;
};
H.reset = () => { last = null; H.set(0); };
})();
