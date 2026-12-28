// skin.js : sculpted armour for the articulated rig. The mesh comes from skin/<id>.js, already cut at the joints, with three levels of detail
(() => {
const T = window.THREE, G = window.G, X = G.models, K = X.skin = {}, FAR = [0, 70, 260], sets = {};
const HEAD = `varying vec3 vL; varying vec3 vM; uniform vec3 uA, uB; uniform sampler2D uFine, uFineN, uGr; uniform float uWear;
vec2 bx(vec3 p, vec3 n) { n = abs(n); return n.x > n.y && n.x > n.z ? p.zy : n.y > n.z ? p.xz : p.xy; }\n`;
/* one painted surface: the picture gives colour and wear, its brightness tells armour from machinery, and shut lines are laid over it at true scale */
K.make = (id, A, B) => {
  const s = sets[id], m = new T.MeshStandardMaterial({ map: s.tex, metalness: 1, roughness: 1, side: T.DoubleSide, envMapIntensity: 1.2 }), u = { uA: { value: new T.Color(1, 1, 1) }, uB: { value: new T.Color(1, 1, 1) }, uFine: { value: G.mat.gold.map }, uFineN: { value: G.fineN }, uGr: { value: G.noiseTex }, uWear: { value: 0 } };
  if (A) u.uA.value.set(A).multiplyScalar(1.7); if (B) u.uB.value.set(B).multiplyScalar(9); m.userData = { skin: id, u };
  if (s.src.nrm) { m.normalMap = s.nrm ||= pic(`skin/${id}-n.jpg`); m.normalScale.set(.9, .9); }
  m.onBeforeCompile = c => { Object.assign(c.uniforms, u);
    c.vertexShader = 'varying vec3 vL; varying vec3 vM;\n' + c.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\nvL = position; vM = normal;');
    c.fragmentShader = HEAD + c.fragmentShader.replace('#include <map_fragment>', `#include <map_fragment>
      vec3 sk = diffuseColor.rgb; float lu = dot(sk, vec3(.333)), arm = smoothstep(.09, .26, lu), brass = smoothstep(1.7, 2.6, sk.r / max(sk.b, .01)) * step(.02, lu); vec2 fu = bx(vL, normalize(vM)) * .23; vec3 fn = texture2D(uFine, fu).rgb;
      float dye = smoothstep(1.25, 1.7, sk.b / max(sk.r, .004)) * step(.012, lu); sk = mix(sk * mix(vec3(1.), uB, dye) * .8, sk * uA * ${s.src.nrm ? ".68" : ".5"}, arm); sk *= mix(1., .3 + 1.05 * fn.g, .85); if (uWear > .01) { float gr = texture2D(uGr, bx(vL, normalize(vM)) * .12 + .31).r + .25 * texture2D(uGr, bx(vL, normalize(vM)) * .53).r, eg = .86 - uWear * .27, sc = smoothstep(eg, eg + .09, gr), rim = smoothstep(eg - .035, eg, gr) * (1. - sc); sk = mix(sk, sk * .1 + vec3(.012, .011, .01), sc * .9); sk = mix(sk, vec3(.4, .39, .37), rim * .55 * arm); arm *= 1. - sc; } if (!gl_FrontFacing) { sk *= .1; arm = 0.; } diffuseColor.rgb = sk;`)
      .replace('#include <roughnessmap_fragment>', 'float roughnessFactor = clamp(mix(.52, .46, arm) + (.6 - lu) * .12 * arm - brass * .08, .2, 1.);')
      .replace('#include <metalnessmap_fragment>', 'float metalnessFactor = mix(.62, .1, arm) + brass * .4;')
      .replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>
      { vec2 e = texture2D(uFineN, fu).xy * 2. - 1.; vec3 q0 = dFdx(-vViewPosition), q1 = dFdy(-vViewPosition); vec2 s0 = dFdx(fu), s1 = dFdy(fu); vec3 q1p = cross(q1, normal), q0p = cross(normal, q0), t = q1p * s0.x + q0p * s1.x, b = q1p * s0.y + q0p * s1.y; float dt = max(dot(t, t), dot(b, b)), sc = dt == 0. ? 0. : inversesqrt(dt); normal = normalize(normal + (t * e.x + b * e.y) * sc * .55 * faceDirection); }`); };
  m.customProgramCacheKey = () => 'skin'; return m;
};
const open = async (id, S) => {
  const raw = Uint8Array.from(atob(S.src.data), c => c.charCodeAt(0)), buf = await new Response(new Blob([raw]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer(); S.src.data = null; let o = 0; const take = (C, n) => { const a = new C(buf.slice(o, o + n * C.BYTES_PER_ELEMENT)); o += n * C.BYTES_PER_ELEMENT; return a; };
  for (const p of S.src.parts) p.l.forEach(([nv, ni], k) => { const q = take(Uint16Array, nv * 3), uv = take(Uint16Array, nv * 2), ix = take(Uint16Array, ni), nr = take(Int8Array, nv * 3), P = new Float32Array(nv * 3); for (let i = 0; i < nv * 3; i++) { const c = i % 3; P[i] = p.lo[c] + q[i] / 65535 * (p.hi[c] - p.lo[c]); }
    const g = S.geo[p.n][k]; g.setAttribute('position', new T.BufferAttribute(P, 3)); g.setAttribute('normal', new T.BufferAttribute(nr, 3, true)); g.setAttribute('uv', new T.BufferAttribute(uv, 2, true)); g.setIndex(new T.BufferAttribute(ix, 1)); g.setDrawRange(0, Infinity); g.computeBoundingSphere(); g.computeBoundingBox(); }); S.done = true;
};
/* rigs are built at once with empty shapes, and the shapes fill in when the file has been read */
K.set = id => { if (sets[id]) return sets[id]; const src = window.SKINS[id], S = sets[id] = { src, geo: {}, tex: src.pbr ? new T.Texture() : new T.TextureLoader().load(`skin/${id}.jpg`) }; S.tex.colorSpace = T.SRGBColorSpace; S.tex.flipY = false; S.tex.anisotropy = 8; for (const p of src.parts) S.geo[p.n] = p.l.map(() => { const g = new T.BufferGeometry(); g.setAttribute('position', new T.BufferAttribute(new Float32Array(9), 3)); g.setAttribute('normal', new T.BufferAttribute(new Float32Array(9), 3)); g.setAttribute('uv', new T.BufferAttribute(new Float32Array(6), 2)); g.setDrawRange(0, 0); return g; }); S.mat = src.pbr ? K.pbr(id, S) : K.make(id); S.ready = open(id, S); return S; };
/* a sculpt with its own full set of pictures: colour, roughness and metal, relief */
const small = !!(navigator.maxTouchPoints && innerWidth < 1100), pic = (u, srgb) => { const t = new T.Texture(); t.flipY = false; t.anisotropy = 8; if (srgb) t.colorSpace = T.SRGBColorSpace; const i = new Image(); i.onload = () => { if (small && i.width > 2048) { const c = document.createElement('canvas'); c.width = c.height = 2048; c.getContext('2d').drawImage(i, 0, 0, 2048, 2048); t.image = c; } else t.image = i; t.needsUpdate = true; }; i.src = u; return t; };
K.pbr = (id, S) => { S.tex.dispose(); const I = S.src.img || { c: `skin/${id}.jpg`, o: `skin/${id}-orm.jpg`, n: `skin/${id}-n.jpg` }, o = pic(I.o); return new T.MeshStandardMaterial({ map: pic(I.c, true), roughnessMap: o, metalnessMap: o, normalMap: pic(I.n), metalness: .75, roughness: 1, side: T.DoubleSide }); };
K.piece = (id, n) => { const S = K.set(id), m = new T.Mesh(S.geo[n][0], S.mat); m.castShadow = m.receiveShadow = true; m.name = n; return m; };
K.part = (id, n) => { const S = K.set(id); if (!S.geo[n]) return null; const l = new T.LOD(); S.geo[n].forEach((g, k) => { const m = new T.Mesh(g, S.mat); m.castShadow = m.receiveShadow = true; l.addLevel(m, FAR[k], .08); }); l.name = 'skin'; return l; };
/* paint one machine without touching its sisters */
/* burns and bared metal: each part shows how much of it is left */
K.wear = (r, f) => { if (!r.worn) { r.worn = {}; for (const n in r.p) for (const l of r.p[n].children) if (l.name === 'skin') l.traverse(o => { if (o.isMesh) o.onBeforeRender = (a, b, c, d, m) => { const u = m.userData.u; if (u) { u.uWear.value = r.worn[n] || 0; m.uniformsNeedUpdate = true; } }; }); } for (const n in r.p) r.worn[n] = f(n); };
K.paint = (r, A, B) => { const id = r.frame; if (!sets[id]) return; const key = (A || '') + '|' + (B || ''); if (r.skinKey === key) return; r.skinKey = key; const S = sets[id], m = A || B ? ((S.dyed ||= {})[key] ||= K.make(id, A, B)) : S.mat; r.root.traverse(o => { if (o.isMesh && o.material.userData?.skin) o.material = m; }); };
})();
