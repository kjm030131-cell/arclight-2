// skin.js : sculpted armour for the articulated rig. The mesh comes from skin/<id>.js, already cut at the joints, with several levels of detail
(() => {
const T = window.THREE, G = window.G, X = G.models, K = X.skin = {}, sets = {};
const HEAD = `varying vec3 vL; varying vec3 vM; uniform vec3 uA, uB; uniform sampler2D uFine, uFineN, uGr; uniform float uWear, uPat, uAge; uniform vec3 uP;
vec2 bx(vec3 p, vec3 n) { n = abs(n); return n.x > n.y && n.x > n.z ? p.zy : n.y > n.z ? p.xz : p.xy; }
/* painted patterns, laid in the part's own metres */
float patn(vec3 p, vec3 n) { if (uPat < .5) return 0.; vec2 q = bx(p, n);
  if (uPat < 1.5) { vec2 g = q * .85; float a = sin(g.x * 2.1 + g.y * 1.3) , b = sin(g.x * -1.4 + g.y * 2.6 + 1.7), c = sin((g.x + g.y) * 1.1 + 4.); return step(.12, max(min(a, b), min(b, c) - .1)); }
  if (uPat < 2.5) { float y = p.y + p.z * .18; return step(.80, fract(y * .46 + .22)); }
  if (uPat < 3.5) { vec2 g = floor(q * 5.) / 5.; float v = texture2D(uGr, g * .085 + .13).r + .5 * texture2D(uGr, g * .31).r; return step(.80, v); }
  float e = abs(fract((q.x + q.y) * .55) - .5); return step(.33, e) * step(.55, texture2D(uGr, floor(q * .35) * .37 + .21).r); }\n`;
const look = o => ({ uPat: { value: o.pat || 0 }, uAge: { value: o.age || 0 }, uP: { value: new T.Color(o.P || '#5d6a72').multiplyScalar(1.7) } });
/* one painted surface: the picture gives colour and wear, its brightness tells armour from machinery, and shut lines are laid over it at true scale */
K.make = (id, A, B, o = {}) => {
  const s = sets[id], m = new T.MeshStandardMaterial({ map: s.tex, metalness: 1, roughness: 1, side: T.DoubleSide, envMapIntensity: 1.2 }), u = { uA: { value: new T.Color(1, 1, 1) }, uB: { value: new T.Color(1, 1, 1) }, uFine: { value: G.mat.gold.map }, uFineN: { value: G.fineN }, uGr: { value: G.noiseTex }, uWear: { value: 0 }, ...look(o) };
  if (A) u.uA.value.set(A).multiplyScalar(1.7); if (B) u.uB.value.set(B).multiplyScalar(9); m.userData = { skin: id, u };
  if (s.src.nrm) { m.normalMap = s.nrm ||= cut(id, s, s.src.pics.main[2], false, '#8080ff'); m.normalScale.set(.9, .9); }
  m.onBeforeCompile = c => { Object.assign(c.uniforms, u);
    c.vertexShader = 'varying vec3 vL; varying vec3 vM;\n' + c.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\nvL = position; vM = normal;');
    c.fragmentShader = HEAD + c.fragmentShader.replace('#include <map_fragment>', `#include <map_fragment>
      vec3 sk = diffuseColor.rgb; float lu = dot(sk, vec3(.333)), arm = smoothstep(.09, .26, lu), brass = smoothstep(1.7, 2.6, sk.r / max(sk.b, .01)) * step(.02, lu); vec2 fu = bx(vL, normalize(vM)) * .23; vec3 fn = texture2D(uFine, fu).rgb;
      float dye = smoothstep(1.25, 1.7, sk.b / max(sk.r, .004)) * step(.012, lu); sk = mix(sk * mix(vec3(1.), uB, dye) * .8, sk * mix(uA, uP, patn(vL, normalize(vM))) * ${s.src.nrm ? ".68" : ".5"}, arm); sk *= mix(1., .3 + 1.05 * fn.g, .85); float wr = max(uWear, uAge); if (wr > .01) { float gr = texture2D(uGr, bx(vL, normalize(vM)) * .12 + .31).r + .25 * texture2D(uGr, bx(vL, normalize(vM)) * .53).r, eg = .86 - wr * .27, sc = smoothstep(eg, eg + .09, gr), rim = smoothstep(eg - .035, eg, gr) * (1. - sc); sk = mix(sk, sk * .1 + vec3(.012, .011, .01), sc * .9); sk = mix(sk, vec3(.4, .39, .37), rim * .55 * arm); arm *= 1. - sc; } if (!gl_FrontFacing) { sk *= .1; arm = 0.; } diffuseColor.rgb = sk;`)
      .replace('#include <roughnessmap_fragment>', 'float roughnessFactor = clamp(mix(.52, .46, arm) + (.6 - lu) * .12 * arm - brass * .08, .2, 1.);')
      .replace('#include <metalnessmap_fragment>', 'float metalnessFactor = mix(.62, .1, arm) + brass * .4;')
      .replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>
      { vec2 e = texture2D(uFineN, fu).xy * 2. - 1.; vec3 q0 = dFdx(-vViewPosition), q1 = dFdy(-vViewPosition); vec2 s0 = dFdx(fu), s1 = dFdy(fu); vec3 q1p = cross(q1, normal), q0p = cross(normal, q0), t = q1p * s0.x + q0p * s1.x, b = q1p * s0.y + q0p * s1.y; float dt = max(dot(t, t), dot(b, b)), sc = dt == 0. ? 0. : inversesqrt(dt); normal = normalize(normal + (t * e.x + b * e.y) * sc * .55 * faceDirection); }`); };
  m.customProgramCacheKey = () => 'skin'; return m;
};
const read = async (id, S) => {
  const raw = await roll(id, S)(...S.src.geo);
  const b = new Uint8Array(await new Response(raw.stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer()), D = G.unpack; let o = 0, t0 = performance.now();
  for (const p of S.src.parts) for (let k = 0; k < p.l.length; k++) { const [nv, ni, lv, li] = p.l[k], W = new Uint8Array(nv * 16), I4 = new Uint8Array(ni * 4); D.decodeVertexBuffer(W, nv, 16, b.subarray(o, o + lv)); o += lv; D.decodeIndexBuffer(I4, ni, 4, b.subarray(o, o + li)); o += li;
    const q = new Uint16Array(W.buffer), h = new Int16Array(W.buffer), P = new Float32Array(nv * 3), N = new Int16Array(nv * 4), U = new Uint16Array(nv * 2), sx = (p.hi[0] - p.lo[0]) / 65535, sy = (p.hi[1] - p.lo[1]) / 65535, sz = (p.hi[2] - p.lo[2]) / 65535;
    for (let i = 0, a = 0, c = 0, d = 0; i < nv; i++, a += 8, c += 3, d += 4) { P[c] = p.lo[0] + q[a] * sx; P[c + 1] = p.lo[1] + q[a + 1] * sy; P[c + 2] = p.lo[2] + q[a + 2] * sz; U[i * 2] = q[a + 3]; U[i * 2 + 1] = q[a + 4]; N[d] = h[a + 5] * 32; N[d + 1] = h[a + 6] * 32; N[d + 2] = h[a + 7] * 32; }
    const g = S.geo[p.n][k], I = new Uint32Array(I4.buffer); g.setAttribute('position', new T.BufferAttribute(P, 3)); g.setAttribute('normal', new T.BufferAttribute(N, 4, true)); g.setAttribute('uv', new T.BufferAttribute(U, 2, true)); g.setIndex(new T.BufferAttribute(nv > 65535 ? I : new Uint16Array(I), 1)); g.setDrawRange(0, Infinity); g.computeBoundingSphere(); g.computeBoundingBox();
    if (performance.now() - t0 > 12) { await new Promise(r => setTimeout(r)); t0 = performance.now(); } }
  S.done = true;
};
/* rigs are built at once with empty shapes, and the shapes fill in when the file has been read */
K.set = id => { if (sets[id]) return sets[id]; const src = window.SKINS[id], S = sets[id] = { src, geo: {}, of: {}, mats: {} }; if (!src.pbr) { S.tex = cut(id, S, src.pics.main[0], true, '#8a8c90'); S.mat = K.make(id); }
  for (const p of src.parts) { S.of[p.n] = p; S.geo[p.n] = p.l.map(() => { const g = new T.BufferGeometry(); g.setAttribute('position', new T.BufferAttribute(new Float32Array(9), 3)); g.setAttribute('normal', new T.BufferAttribute(new Float32Array(9), 3)); g.setAttribute('uv', new T.BufferAttribute(new Float32Array(6), 2)); g.setDrawRange(0, 0); return g; }); } S.ready = read(id, S); return S; };
const small = !!(navigator.maxTouchPoints && innerWidth < 1100), blank = srgb => { const t = new T.Texture(); t.flipY = false; t.anisotropy = 12; if (srgb) t.colorSpace = T.SRGBColorSpace; return t; };
/* skin/<id>.jpg holds the shapes and all the pictures of a pack end to end; each piece is handed over as soon as its bytes are in */
const roll = (id, S) => S.roll ||= (() => { const wait = [], chunks = []; let got = 0, all = null, fin = false; const slice = (o, n, type) => { if (!all || all.size < o + n) all = new Blob(chunks); return all.slice(o, o + n, type); }, serve = () => { for (let i = wait.length - 1; i >= 0; i--) { const w = wait[i]; if (got >= w.o + w.n) { wait.splice(i, 1); w.f(slice(w.o, w.n, w.type)); } } };
  (async () => { for (let k = 0; k < 4 && !fin; k++) try { const r = (await fetch(`skin/${id}.jpg`)).body.getReader(); got = 0; chunks.length = 0; all = null; for (;;) { const { done, value } = await r.read(); if (done) break; chunks.push(value); got += value.length; serve(); } fin = true; } catch (e) { await new Promise(r => setTimeout(r, 1500 * (k + 1))); } })();
  return (o, n, type = '') => new Promise(f => { wait.push({ o, n, f, type }); serve(); }); })();
const flat = c => { const k = document.createElement('canvas'); k.width = k.height = 4; const g = k.getContext('2d'); g.fillStyle = c; g.fillRect(0, 0, 4, 4); return k; };
const cut = (id, S, [o, n, w], srgb, till) => { const t = blank(srgb); t.image = flat(till); t.needsUpdate = true; roll(id, S)(o + S.src.base, n, 'image/webp').then(b => createImageBitmap(b, { colorSpaceConversion: 'none', premultiplyAlpha: 'none', ...(small && w > 1024 ? { resizeWidth: w / 2, resizeHeight: w / 2, resizeQuality: 'high' } : {}) })).then(i => { t.dispose(); t.image = i; t.needsUpdate = true; }); return t; };
/* a sculpt with its own full set of pictures: colour, roughness and metal, relief */
K.pbr = (id, S, n) => { const k = S.of[n].t; return S.mats[k] ||= (() => { const [c, o, m] = S.src.pics[k], r = cut(id, S, o, false, '#009966'); return new T.MeshStandardMaterial({ map: cut(id, S, c, true, '#6d7076'), roughnessMap: r, metalnessMap: r, normalMap: cut(id, S, m, false, '#8080ff'), metalness: .75, roughness: 1, side: T.DoubleSide }); })(); };
const steps = (id, n) => { const S = K.set(id), m = S.src.pbr ? K.pbr(id, S, n) : S.mat, one = g => { const o = new T.Mesh(g, m); o.castShadow = o.receiveShadow = true; o.name = n; return o; }; if (S.geo[n].length < 2) return one(S.geo[n][0]); const l = new T.LOD(); S.geo[n].forEach((g, k) => l.addLevel(one(g), S.of[n].d[k], .08)); l.name = n; return l; };
K.piece = steps; K.part = (id, n) => { if (!K.set(id).geo[n]) return null; const l = steps(id, n); l.name = 'skin'; return l; };
/* burns and bared metal: each part shows how much of it is left */
K.wear = (r, f) => { if (!r.worn) { r.worn = {}; for (const n in r.p) for (const l of r.p[n].children) if (l.name === 'skin') l.traverse(o => { if (o.isMesh) o.onBeforeRender = (a, b, c, d, m) => { const u = m.userData.u; if (u) { u.uWear.value = r.worn[n] || 0; m.uniformsNeedUpdate = true; } }; }); } for (const n in r.p) r.worn[n] = f(n); };
K.paint = (r, A, B, o = {}) => { const id = r.frame, plain = !A && !B && !o.pat && !o.age, key = plain ? '' : [A, B, o.pat, o.P, o.age].join('|'); if (sets[id] && (r.skinKey || '') !== key) { r.skinKey = key; const S = sets[id], m = plain ? S.mat : (S.dyed ||= {})[key] ||= K.make(id, A, B, o); r.root.traverse(q => { if (q.isMesh && q.material.userData?.skin === id) q.material = m; }); }
  for (const g of r.kits || []) g.traverse(q => { if (!q.isMesh) return; q.userData.m0 ||= q.material; if (q.userData.dye === key) return; q.userData.dye = key; const m0 = q.userData.m0, D = m0.userData.dyed ||= {}; q.material = plain ? m0 : D[key] ||= dyed(m0, A, B, o); }); };
/* bolt-on parts keep their own pictures: only the white plates and the navy ones take the paint */
const dyed = (m0, A, B, o) => { const m = m0.clone(); m.userData = {}; const u = { uA: { value: A ? new T.Color(A).multiplyScalar(1.7) : new T.Color(1, 1, 1) }, uB: { value: B ? new T.Color(B).multiplyScalar(9) : new T.Color(1, 1, 1) }, uFine: { value: G.mat.gold.map }, uFineN: { value: G.fineN }, uGr: { value: G.noiseTex }, uWear: { value: 0 }, ...look(o) };
  m.onBeforeCompile = c => { Object.assign(c.uniforms, u); c.vertexShader = 'varying vec3 vL; varying vec3 vM;\n' + c.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\nvL = position * 4.; vM = normal;'); c.fragmentShader = HEAD + c.fragmentShader.replace('#include <map_fragment>', `#include <map_fragment>
    { vec3 sk = diffuseColor.rgb; float lu = dot(sk, vec3(.333)), arm = smoothstep(.16, .34, lu), dye = smoothstep(1.3, 1.8, sk.b / max(sk.r, .004)) * step(.012, lu) * (1. - arm); sk = mix(sk * mix(vec3(1.), uB, dye), sk * mix(uA, uP, patn(vL, normalize(vM))), arm); if (uAge > .01) { float gr = texture2D(uGr, bx(vL, normalize(vM)) * .12 + .31).r + .25 * texture2D(uGr, bx(vL, normalize(vM)) * .53).r, eg = .86 - uAge * .27; sk = mix(sk, sk * .15, smoothstep(eg, eg + .09, gr) * .85); } diffuseColor.rgb = sk; }`); }; m.customProgramCacheKey = () => 'kitdye'; return m; };
})();
