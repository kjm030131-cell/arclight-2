// scar.js : what a round leaves behind over the country. Real buildings stop fire and give cover; walls and ground keep a scorch that cools.
(() => {
const G = window.G, T = window.THREE, K = G.korea, F = G.fx, R = (a, b) => a + Math.random() * (b - a), N = 180, UP = new T.Vector3(0, 1, 0);
/* the wall or roof of a real building at a point, or nothing */
const wall = (x, y, z) => { let h = null; K.each(x, z, 0, (tp, a, b, w, d, c, s) => { if (y > tp || h && h.top > tp) return; const f = w - Math.abs(a) < d - Math.abs(b), u = f ? Math.sign(a) || 1 : 0, q = f ? 0 : Math.sign(b) || 1; h = { top: tp, nx: u * c - q * s, nz: u * s + q * c }; }); return h; };
const ground = K.ray, tall = 330;
K.ray = (o, d, max, step = 6) => {
  if (G.orbit.on) return ground(o, d, max, step); const g = ground(o, d, max, step), end = g ? g.t : max, st = Math.min(step, 5); let out = false;
  if (G.town && o.y - K.land(o.x, o.z) < 1600) for (let t = 0, last = false; !last; t += t > 420 ? st * 1.6 : st) { if (t >= end) { t = end; last = true; } const x = o.x + d.x * t, y = o.y + d.y * t, z = o.z + d.z * t; if (y > tall + 700 || y - K.land(x, z) > tall) { out = true; continue; } const h = wall(x, y, z); if (!h) { out = true; continue; } if (!out) continue;
    let a = Math.max(0, t - st * 1.6), b = t, w = h; for (let i = 0; i < 6; i++) { const m = (a + b) / 2, q = wall(o.x + d.x * m, o.y + d.y * m, o.z + d.z * m); if (q) { b = m; w = q; } else a = m; }
    const roof = o.y + d.y * a > w.top && wall(o.x + d.x * a, w.top - .5, o.z + d.z * a); return { t: b, b: K.block, n: roof ? UP.clone() : new T.Vector3(w.nx, 0, w.nz) }; }
  return g;
};
const see = new T.Vector3(); K.los = (a, b) => { see.subVectors(b, a); const l = see.length(); return !K.ray(a, see.divideScalar(l), Math.max(1, l - 7), 5); };

/* ---------- scorch marks: one mesh, oldest reused ---------- */
let m = null, at = 0, ax = 0, az = 0, now = { value: 0 }; const M = new T.Matrix4(), Q = new T.Quaternion(), Z = new T.Vector3(0, 0, 1), P3 = new T.Vector3(), S3 = new T.Vector3(), spin = new T.Quaternion(), hot = [];
const make = () => { const g = new T.PlaneGeometry(1, 1), b = new Float32Array(N * 3).fill(-1e4); g.setAttribute('aB', new T.InstancedBufferAttribute(b, 3).setUsage(T.DynamicDrawUsage));
  const mat = new T.ShaderMaterial({ transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -4, polygonOffsetUnits: -4, uniforms: { uN: now, uNoise: G.world.u.uNoise },
    vertexShader: 'attribute vec3 aB; varying vec2 u; varying vec3 b; varying float far; void main(){ u=uv*2.-1.; b=aB; vec4 p=modelViewMatrix*instanceMatrix*vec4(position,1.); far=-p.z; gl_Position=projectionMatrix*p; }',
    fragmentShader: 'uniform float uN; uniform sampler2D uNoise; varying vec2 u; varying vec3 b; varying float far; void main(){ float age=uN-b.x; if(age<0.||age>b.z) discard; float r=length(u), an=atan(u.y,u.x), n=texture2D(uNoise,u*.21+b.y).r, k=texture2D(uNoise,vec2(an*.42+b.y,b.y*.7)).r; float e=r+(n-.5)*.5+(k-.5)*.55; float a=smoothstep(.95,.18,e), core=smoothstep(.42,.08,e); vec3 c=mix(vec3(.035,.031,.028),vec3(.012),core); float h=core*exp(-age*.75)*(.4+1.2*n); c+=vec3(3.2,.85,.16)*h; a=max(a*.88*(1.-smoothstep(b.z*.7,b.z,age)),h*.6)*(1.-smoothstep(1100.,1500.,far)); if(a<.01) discard; gl_FragColor=vec4(c,a); }' });
  m = new T.InstancedMesh(g, mat, N); m.frustumCulled = false; m.renderOrder = 3; M.makeScale(0, 0, 0); for (let i = 0; i < N; i++) m.setMatrixAt(i, M); };
const put = (p, n, size, life = 75) => { if (!K.root) return; if (!m) make(); if (m.parent !== K.root) K.root.add(m); const gx = p.x + K.ox, gz = p.z + K.oz; if (Math.hypot(gx - ax, gz - az) > 6000) { ax = Math.round(gx); az = Math.round(gz); m.geometry.attributes.aB.array.fill(-1e4); m.geometry.attributes.aB.needsUpdate = true; } m.position.set(ax, 0, az);
  Q.setFromUnitVectors(Z, n).multiply(spin.setFromAxisAngle(Z, R(0, 6.28))); M.compose(P3.set(gx - ax + n.x * .14, p.y + n.y * .14, gz - az + n.z * .14), Q, S3.set(size, size * R(.8, 1.15), 1)); m.setMatrixAt(at, M); m.instanceMatrix.needsUpdate = true; m.geometry.attributes.aB.setXYZ(at, now.value, Math.random() * 9, life * R(.8, 1.1)); m.geometry.attributes.aB.needsUpdate = true; at = (at + 1) % N; };
/* w is the ray's answer; size is metres across */
const lay = new T.Vector3(), slope = p => { const e = 2, h = K.land(p.x, p.z); return lay.set(h - K.land(p.x + e, p.z), e, h - K.land(p.x, p.z + e)).normalize(); };
const chips = (p, n, s) => { const c = [.21, .20, .19]; for (let i = 0; i < 3 + s; i++) F.smoke.add({ x: p.x, y: p.y, z: p.z, vx: n.x * R(4, 16) + R(-5, 5), vy: n.y * R(4, 14) + R(-3, 7), vz: n.z * R(4, 16) + R(-5, 5), drag: 1.8, life: R(1.2, 3), s0: .5 + s * .15, s1: R(1.6, 3) + s * .9, a: .42, c, k: 1, w: R(-.5, .5) }); for (let i = 0; i < 4 + s * 1.5; i++) F.fire.add({ x: p.x, y: p.y, z: p.z, vx: n.x * R(6, 26) + R(-9, 9), vy: n.y * R(8, 26) + R(-2, 14), vz: n.z * R(6, 26) + R(-9, 9), g: -26, drag: .4, life: R(.5, 1.2), s0: .22, s1: .1, a: 1, c: [1.7, 1.1, .6], cool: 1 }); };
G.scar = (w, p, size = 2) => {
  if (!K.on || G.orbit.on || !w) return false; if (w.b) { put(p, w.n, size); chips(p, w.n, size); if (size > 4.5) hot.push({ x: p.x + K.ox + w.n.x, y: p.y, z: p.z + K.oz + w.n.z, t: R(9, 16), s: size, e: 0 }); return true; }
  const y = K.land(p.x, p.z); if (K.wet(p.x, p.z)) { for (let k = 0; k < 7; k++) F.spray(p.x, Math.max(p.y, y), p.z, 5); return true; } const n = slope(p); P3.set(p.x, y, p.z); const q = P3.clone(); if (p.y - y < 3) put(q, n, size * 1.2); chips(q, n, size); if (size > 4.5) hot.push({ x: q.x + K.ox, y, z: q.z + K.oz, t: R(9, 16), s: size, e: 0 }); return true;
};
/* a blast in the open: mark whatever stands within reach */
const DIR = [[1, 0], [-1, 0], [0, 1], [0, -1], [.7, .7], [-.7, .7], [.7, -.7], [-.7, -.7]]; G.scar.near = (p, size) => {
  if (!K.on || G.orbit.on) return; const o = p.clone(), d = new T.Vector3(); if (wall(o.x, o.y, o.z)) { for (const [x, z] of DIR) if (!wall(o.x + x * 9, o.y, o.z + z * 9)) { o.x += x * 9; o.z += z * 9; break; } }
  for (const [x, z] of DIR) { const w = K.ray(o, d.set(x, 0, z), size * 1.1, 2); if (w && w.b) { G.scar(w, o.clone().addScaledVector(d, w.t), size); return; } } const y = K.floor(o.x, o.z, o.y); if (o.y - y < size) { const land = K.land(o.x, o.z); G.scar(y > land + 3 ? { b: K.block, n: UP } : { ground: true }, P3.set(o.x, y, o.z).clone(), size); }
};
const upd = K.update; K.update = (dt, cam, v) => { upd(dt, cam, v); now.value += dt; for (let i = hot.length - 1; i >= 0; i--) { const h = hot[i]; h.t -= dt; h.e -= dt; if (h.t < 0 || hot.length > 14 && i === 0) { hot.splice(i, 1); continue; } const X = h.x - K.ox, Z2 = h.z - K.oz; if (h.e < 0 && Math.hypot(X - cam.position.x, Z2 - cam.position.z) < 900) { h.e = R(.22, .4); const k = Math.min(1, h.t / 6); F.smoke.add({ x: X + R(-1, 1), y: h.y + 1, z: Z2 + R(-1, 1), vx: R(1, 4), vy: R(5, 9), vz: R(-1, 2), drag: .25, life: R(4, 7), s0: 1.4 + h.s * .2, s1: h.s * R(1.3, 2.3), a: .52 * k, c: [.030, .028, .027], k: 1, w: R(-.3, .3) }); if (h.t > 6 && Math.random() < .7) F.fire.add({ x: X + R(-1, 1), y: h.y, z: Z2 + R(-1, 1), vx: 0, vy: R(3, 6), vz: 0, drag: .6, life: R(.4, .8), s0: h.s * .22, s1: .3, a: .6, c: [3.2, 1.2, .3], cool: 1, k: 1 }); } } };
const bye = K.leave; K.leave = () => { hot.length = 0; if (m) { m.geometry.attributes.aB.array.fill(-1e4); m.geometry.attributes.aB.needsUpdate = true; } bye(); };
G.scar.list = hot; G.scar.wall = wall; G.scar.put = put; G.scar.mesh = () => m;
})();
