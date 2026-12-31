// impact.js : ground that gives way under a machine. Plates cut in Blender (tools/blender/crack.py) keep the very surface they were part of, tip into the hole or
// ride up round it, and the dust goes out low and fast before it stands
(() => {
const T = window.THREE, G = window.G, K = G.korea, F = G.fx, W = G.town, _ = K.inner, R = (a, b) => a + Math.random() * (b - a), D = window.CRACKPACK, X = G.impact = { n: 0 };
const raw = s => Uint8Array.from(atob(s), c => c.charCodeAt(0)).buffer;
const FIELD = D.f.map(f => ({ p: Float32Array.from(new Int16Array(raw(f.p)), v => v / 12000), s: new Uint8Array(raw(f.s)), k: new Uint8Array(raw(f.k)), i: new Uint16Array(raw(f.i)), c: f.c }));
/* lumps for the rigid bodies, one unit across, with flat faces */
X.lump = n => { const g = new T.BufferGeometry(), p = Float32Array.from(new Int16Array(raw(D.l[n].p)), v => v / 30000); g.setAttribute('position', new T.BufferAttribute(p, 3)); g.computeVertexNormals(); return g; };
X.net = { value: new T.DataTexture(new Uint8Array(4), 1, 1) }; X.net.value.needsUpdate = true; { const im = new Image(); im.onload = () => { const t = new T.Texture(im); t.generateMipmaps = true; t.minFilter = T.LinearMipmapLinearFilter; t.anisotropy = 8; t.needsUpdate = true; X.net.value = t; }; im.src = D.net; }

/* what the ground is made of here. soft ground throws earth and turf, hard ground breaks in slabs */
const SOFT = { 1: 1, 2: 1, 3: 1, 5: 2, 9: 1, 11: 1, 12: 2, 15: 1 };
const kind = X.kind = (x, z) => { const u = W ? W.use(x, z) : -1, s = u < 0 ? 1 : SOFT[u] || 0; return { u, soft: s > 0, road: u === 14, side: s === 2 ? [.30, .25, .17] : s ? [.105, .078, .052] : u === 14 ? [.092, .092, .094] : [.215, .208, .195], dust: s === 2 ? [.25, .215, .16] : s ? [.135, .112, .085] : [.185, .178, .165], lump: s === 2 ? [.26, .22, .15] : s ? [.115, .086, .058] : u === 14 ? [.165, .165, .168] : [.25, .243, .23] }; };

/* ---------- plates ---------- */
const mats = new WeakMap(), skin = (t, x, z) => {
  const q = (x - t.gx > K.S / 2 ? 1 : 0) + (z - t.gz > K.S / 2 ? 2 : 0), b = t.sh?.[q]?.m || t.mat; let m = mats.get(b); if (m) return m; m = _.ground({}); Object.assign(m.userData.u, b.userData.u); m.userData.side = { value: new T.Vector3() }; m.userData.org = { value: new T.Vector3() }; const f = m.onBeforeCompile;
  m.onBeforeCompile = s => { f(s); s.uniforms.uSide = m.userData.side; s.uniforms.uOrg = m.userData.org; s.vertexShader = s.vertexShader.replace('varying vec2 vP;', 'varying vec2 vP; attribute vec2 aE; varying vec2 vE; uniform vec3 uOrg;').replace('vP=position.xz;', 'vP=position.xz+uOrg.xy; vE=aE;');
    s.fragmentShader = s.fragmentShader.replace('if(dot(q,q)<uCr[i].z) discard;', '').replace('varying vec2 vP;', 'varying vec2 vP; varying vec2 vE; uniform vec3 uSide;').replace('normal=normalize(normal+(viewMatrix', `{ float cu=smoothstep(.02,.30,vE.x), g1=texture2D(uNoise,vec2(vW.x+vW.z,vW.y*1.7)*.9).r, g2=texture2D(uNoise,vec2(vW.x-vW.z,vW.y*1.3)*3.1).r; float near2=1.-smoothstep(.15,1.15,vE.y+(n3-.5)*.5);
      diffuseColor.rgb=mix(diffuseColor.rgb*mix(1.,.80+.35*n4,near2),uSide*1.25,near2*.42*smoothstep(.35,.65,n4*.6+n3*.4)); diffuseColor.rgb=mix(diffuseColor.rgb,uSide*(.45+.75*g1+.45*(g2-.5))*(1.-.45*smoothstep(.5,1.,vE.x)),cu);
      if(cu>.5){ normal=normalize(cross(dFdx(vViewPosition),dFdy(vViewPosition))); normal=normalize(normal+vec3(g1-.5,g2-.5,0.)*.5); gTilt=vec2(0.); } }
      normal=normalize(normal+(viewMatrix`); };
  m.customProgramCacheKey = () => 'krplate'; m.side = T.DoubleSide; mats.set(b, m); return m; };
const live = [], q0 = new T.Quaternion(), q1 = new T.Quaternion(), v0 = new T.Vector3(), UP = new T.Vector3(0, 1, 0), nn = new T.Vector3();
/* c: the pit it belongs to, whose mesh carries it. p: where, in the world as drawn */
X.plates = (c, p, r, d, on) => {
  const t = _.tileAt(c.x, c.z); if (!t || !t.mat) return; const w = kind(c.x, c.z), f = FIELD[X.n++ % 3], turn = R(0, 6.283), cs = Math.cos(turn), sn = Math.sin(turn), s = r * .97, up = w.road ? .22 : .04, y0 = K.land(p.x, p.z) + d, cell = f.c.map(([cx, cz, q, h, a, b]) => {
    const x = (cx * cs - cz * sn) * s, z = (cx * sn + cz * cs) * s, e = .5, h0 = K.land(p.x + x, p.z + z), hard = w.soft ? .7 : 1; if (w.soft && (q > 1.42 || q > 1.1 && h < .35) || q < .3 && h < .3) return null;
    nn.set(K.land(p.x + x - e, p.z + z) - K.land(p.x + x + e, p.z + z), 2 * e, K.land(p.x + x, p.z + z - e) - K.land(p.x + x, p.z + z + e)).normalize(); const ux = x / (q * s || 1), uz = z / (q * s || 1);
    /* inside they lie broken on the slope; at the rim they stand up, leaning away; further out they are only shifted */
    const rim = Math.exp(-(((q - 1.06) / .20) ** 2)), out = q > 1.25 ? 1 : 0, k = (rim * (.14 + .36 * h) * hard) * Math.min(1, d / 1.1) + (out ? .035 * h * Math.exp(-(q - 1.25) * 3) : 0); nn.x += ux * k * 1.5 + a * (out ? .012 : .13 * (1 - rim * .4)); nn.z += uz * k * 1.5 + b * (out ? .012 : .13 * (1 - rim * .4)); nn.normalize();
    return { x, z, y: h0 + (q < 1 ? .17 + .06 * h : up) + rim * (.15 + .6 * h) * d * .42 * hard + (out ? .05 * h : 0) , q: new T.Quaternion().setFromUnitVectors(UP, nn), d: q, h, fl: y0 }; });
  const N = f.p.length / 3, pos = new Float32Array(N * 3), nor = new Float32Array(N * 3), ed = new Float32Array(N * 2), I = []; for (let i = 0; i < f.i.length; i += 3) if (cell[f.k[f.i[i]]]) I.push(f.i[i], f.i[i + 1], f.i[i + 2]);
  for (let i = 0; i < N; i++) { const a = f.c[f.k[i]]; ed[i * 2] = f.s[i] ? Math.min(1, .3 - f.p[i * 3 + 1] * 7) : 0; ed[i * 2 + 1] = Math.hypot(f.p[i * 3], f.p[i * 3 + 2]); }
  const g = new T.BufferGeometry(); g.setAttribute('position', new T.BufferAttribute(pos, 3)); g.setAttribute('normal', new T.BufferAttribute(nor, 3)); g.setAttribute('aE', new T.BufferAttribute(ed, 2)); g.setIndex(I); g.boundingSphere = new T.Sphere(new T.Vector3(0, y0, 0), r * 2 + 4);
  const M = skin(t, c.x, c.z), m = new T.Mesh(g, M), ox = c.x - t.gx, oz = c.z - t.gz; m.receiveShadow = m.castShadow = true; m.renderOrder = 4; m.onBeforeRender = () => { M.userData.org.value.set(ox, oz, 0); M.userData.side.value.set(...w.side); M.uniformsNeedUpdate = true; }; c.m.add(m); c.m.geometry.addEventListener('dispose', () => g.dispose());
  const o = { g, f, cell, cs, sn, s, t: 0, pos, nor }; lay(o, on ? 0 : 9); if (on) live.push(o); return m; };
/* t: seconds since the blow. The wave runs out from the middle, each plate jumps, overshoots and settles */
const lay = (o, t) => { const { f, cell, cs, sn, s, pos, nor } = o, P = f.p; for (const c of cell) if (c) { const a = Math.max(0, t - c.d * .035), k = a <= 0 ? 0 : Math.min(1.25, 1 - Math.exp(-11 * a) * Math.cos(a * 17)), hop = a > 0 && a < .5 ? Math.sin(a / .5 * Math.PI) * (.25 + .9 * c.h) * Math.exp(-((c.d - .95) ** 2) * 5) * .55 : 0; c.k = k; q1.identity().slerp(c.q, Math.min(1, k)); (c.r ||= new T.Quaternion()).copy(q1); c.Y = c.fl + (c.y - c.fl) * k + hop; }
  for (let i = 0, n = P.length / 3; i < n; i++) { const c = cell[f.k[i]]; if (!c) continue; const e = f.c[f.k[i]], lx = P[i * 3] - e[0], lz = P[i * 3 + 2] - e[1]; v0.set((lx * cs - lz * sn) * s, P[i * 3 + 1] * s, (lx * sn + lz * cs) * s).applyQuaternion(c.r); pos[i * 3] = v0.x + c.x; pos[i * 3 + 1] = v0.y + c.Y; pos[i * 3 + 2] = v0.z + c.z; v0.copy(UP).applyQuaternion(c.r); nor[i * 3] = v0.x; nor[i * 3 + 1] = v0.y; nor[i * 3 + 2] = v0.z; } o.g.attributes.position.needsUpdate = o.g.attributes.normal.needsUpdate = true; };

/* ---------- dust ---------- */
/* v: how hard. A skirt that races out along the ground, a slow body that stands up behind it, jets out of the cracks, and grit that falls back */
X.dust = (p, v, c, e = 1) => {
  const S = F.smoke, k = Math.min(1, Math.max(0, (v - 6) / 38)), q = G.quality === 'low' ? .55 : 1, y = p.y; if (k <= 0) return; const tone = j => c.map(n => n * j), n1 = (16 + 34 * k) * q | 0, a0 = R(0, 6.28);
  for (let i = 0; i < n1; i++) { const a = a0 + (i + R(-.4, .4)) / n1 * 6.283, sp = (16 + 34 * k) * R(.7, 1.25) * e, r0 = R(2, 4); S.add({ x: p.x + Math.cos(a) * r0, y: y + R(.3, 1), z: p.z + Math.sin(a) * r0, vx: Math.cos(a) * sp, vy: R(.4, 2.6), vz: Math.sin(a) * sp, drag: R(2, 2.9), life: R(1.5, 3.4), s0: 1.2, s1: R(3.6, 6.4) * (.6 + .6 * k), a: R(.34, .56), c: tone(R(.85, 1.1)), k: 1, nc: 1, w: R(-.7, .7) }); }
  for (let i = 0; i < (7 + 15 * k) * q; i++) { const a = R(0, 6.28), sp = R(3, 13); S.add({ x: p.x + Math.cos(a) * R(1, 5), y: y + R(.5, 2), z: p.z + Math.sin(a) * R(1, 5), vx: Math.cos(a) * sp, vy: R(2, 6 + 6 * k), vz: Math.sin(a) * sp, drag: 1.5, life: R(3, 6.5), s0: 2.4, s1: R(6, 11) * (.55 + .6 * k), a: R(.18, .34), c: tone(R(.8, 1)), k: 1, nc: 1, w: R(-.25, .25) }); }
  if (k > .25) for (let j = 0, n = (6 + 7 * k) * q | 0; j < n; j++) { const a = a0 + (j + R(-.35, .35)) / n * 6.283, el = R(.5, 1.2), sp = R(15, 30) * (.5 + .6 * k), ch = Math.cos(el), sh = Math.sin(el), r0 = R(3, 5.5); for (let i = 0; i < 7; i++) { const u = .35 + i / 7 * .75; S.add({ x: p.x + Math.cos(a) * r0, y: y + .3, z: p.z + Math.sin(a) * r0, vx: Math.cos(a) * ch * sp * u, vy: sh * sp * u, vz: Math.sin(a) * ch * sp * u, g: -15, drag: 1.1, life: R(1, 1.9), s0: .35, s1: 1 + i * .30, a: .62, c: tone(R(.55, .8)), k: 1, nc: 1, w: R(-1, 1) }); } }
  for (let i = 0; i < (18 + 70 * k) * q; i++) { const a = R(0, 6.28), h = R(5, 26) * (.35 + .65 * k), sp = R(4, 24) * (.35 + .65 * k); S.add({ x: p.x + Math.cos(a) * R(2, 5), y: y + .3, z: p.z + Math.sin(a) * R(2, 5), vx: Math.cos(a) * sp, vy: h, vz: Math.sin(a) * sp, g: -26, drag: .25, life: R(.7, 1.7), s0: R(.07, .22), s1: R(.05, .16), a: 1, c: tone(R(.35, .7)), k: 0, nc: 1 }); }
};
/* touch-down of the player's machine */
X.land = (p, v, fl) => { if (!G.sim || G.orbit.on) return false; const at = v0.set(p.x, fl, p.z).clone(), roof = fl > K.land(p.x, p.z) + 2.5; X.dust(at, v, roof ? [.19, .185, .175] : kind(p.x + K.ox, p.z + K.oz).dust); if (v > 26) G.post?.shock?.(at, 26 + v * .5, .7, .35); return true; };
/* loose pieces thrown out of a new hole: many small, few large */
X.throw = (p, r, d, c) => { const H = G.phys, n = (G.quality === 'low' ? 8 : 13) + r * 2.4; for (let i = 0; i < n; i++) { const a = R(0, 6.283), q = r * R(.35, 1.05), u = Math.random(), s = u < .62 ? R(.10, .22) : u < .92 ? R(.24, .42) : R(.48, .74), f = Math.min(1, .3 / s) * .6 + .4, j = R(.8, 1.15), x = p.x + Math.cos(a) * q, z = p.z + Math.sin(a) * q; H.add('rub', { x, y: K.land(x, z) + .5 + s, z, hx: s * R(.9, 1.4), hy: s * R(.45, .8), hz: s, q: q0.setFromEuler(new T.Euler(R(-.6, .6), R(0, 6.28), R(-.6, .6))), v: { x: Math.cos(a) * R(3, 13) * f, y: R(4, 13) * f, z: Math.sin(a) * R(3, 13) * f }, w: { x: R(-6, 6) * f, y: R(-3, 3), z: R(-6, 6) * f }, c: c.map(n => n * j) }); } };
const upd = K.update; K.update = (dt, cam, v) => { upd(dt, cam, v); for (let i = live.length - 1; i >= 0; i--) { const o = live[i]; o.t += dt; lay(o, o.t); if (o.t > 1.1) live.splice(i, 1); } };
})();
