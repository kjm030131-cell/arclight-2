// swiftcoat.js : the SWIFT's skin. One lacquer for the whole machine: pearl, candy and black under a clear coat, bare metal where there is no paint, and everything a sortie leaves
// on it: chipped edges, hairline scratches down to the metal, soot, dust that settles on what faces the sky. Colour and finish of every region can be changed in the garage
(() => {
const T = window.THREE, G = window.G, X = G.models, C = G.coat = {}, touch = !!(navigator.maxTouchPoints && innerWidth < 1100), V3 = () => new T.Vector3();
/* regions of a shape: A body, B accent, C black, S bright trim, K lining, D dark iron, I iron, T steel, H hose, L light, G glass, R warning red */
const REG = C.REG = 'ABCSKDITHLGR', BASE = C.BASE = { A: '#dfddd7', B: '#a80b16', C: '#0b0c0f', S: '#c3c9cf', K: '#0d0e10', D: '#31373e', I: '#6b747d', T: '#c2c9ce', H: '#5a2810', L: '#4fd2ff', G: '#05080a', R: '#7a1610' };
/* finish: metal, roughness, clear coat, flake */
const FIN = C.FIN = { g: [.02, .34, 1, .0], p: [.10, .36, 1, .35], m: [.58, .36, 1, 1], s: [.08, .62, 0, 0], c: [1, .17, 0, 0] }, FN = { A: 'p', B: 'm', C: 'g' }, BARE = { S: [1, .24, 0, 0], K: [.3, .66, 0, 0], D: [.55, .56, 0, 0], I: [.72, .44, 0, 0], T: [1, .22, 0, 0], H: [.05, .62, 0, 0], L: [0, .5, 0, 0], G: [.9, .07, 0, 0], R: [.3, .45, 0, 0] };
const HEAD = `varying float vR; varying vec3 vL, vM; uniform vec3 uC[12], uP; uniform vec4 uF[12]; uniform sampler2D uFine, uFineN, uGr; uniform float uWear, uPat, uAge; uniform vec4 uSoil;
vec2 bx(vec3 p, vec3 n) { n = abs(n); return n.x > n.y && n.x > n.z ? p.zy : n.y > n.z ? p.xz : p.xy; }
float h2(vec2 p) { vec3 q = fract(vec3(p.xyx) * .1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }
float patn(vec2 q, float y) { if (uPat < .5) return 0.;
  if (uPat < 1.5) { vec2 g = q * .85; float a = sin(g.x * 2.1 + g.y * 1.3), b = sin(g.x * -1.4 + g.y * 2.6 + 1.7), c = sin((g.x + g.y) * 1.1 + 4.); return step(.12, max(min(a, b), min(b, c) - .1)); }
  if (uPat < 2.5) return step(.80, fract(y * .46 + .22));
  if (uPat < 3.5) { vec2 g = floor(q * 5.) / 5.; return step(.80, texture2D(uGr, g * .085 + .13).r + .5 * texture2D(uGr, g * .31).r); }
  float e = abs(fract((q.x + q.y) * .55) - .5); return step(.33, e) * step(.55, texture2D(uGr, floor(q * .35) * .37 + .21).r); }\n`;
const SKIN = `int ri = int(vR + .5); vec3 cc = uC[ri]; vec4 ff = uF[ri]; float ao = clamp(vColor.r, 0., 1.35), pnt = step(vR, 2.5), lite = step(8.5, vR) * step(vR, 9.5);
  vec3 n0 = normalize(vM), nv = normalize(vNormal); vec2 fq = bx(vL, n0), fu = fq * .23; float px = length(fwidth(vViewPosition)), near = 1. - smoothstep(.015, .07, px), vd = clamp(abs(dot(nv, normalize(vViewPosition))), 0., 1.);
  float edge = smoothstep(7., 22., length(fwidth(nv)) / max(px, 1e-4)) * (1. - smoothstep(.03, .12, px));
  if (ri == 0) cc = mix(cc, uP, patn(fq, vL.y + vL.z * .18));
  vec3 fn = texture2D(uFine, fu).rgb; cc *= mix(1., .28 + 1.34 * fn.g, pnt > .5 ? .44 : .75);
  float sp = pow(h2(floor(fq * 260.)), 9.) * (1. - smoothstep(.003, .012, px)); cc += (cc * .9 + .02) * sp * ff.w; /* flake in the lacquer */
  cc *= mix(1., .42 + .62 * vd, ff.w * pnt * step(.5, ff.x)); cc = mix(cc, cc * vec3(.80, .90, 1.10), pow(1. - vd, 2.) * ff.w * pnt * step(ff.x, .5)); /* candy deepens toward the rim, pearl turns cool */
  float gr = texture2D(uGr, fq * .12 + .31).r + .25 * texture2D(uGr, fq * .53).r, g2 = texture2D(uGr, fq * .61 + .17).r, hurt = max(uWear, uAge), W = max(hurt, uSoil.z * .75), bareM = 0.;
  if (W > .01 && lite < .5) {
    float ch = edge * smoothstep(.86 - .62 * W, .96 - .62 * W, g2 + .16 * gr) * pnt; /* edges lose their paint first */
    float ln = texture2D(uGr, vec2(fq.x * 3.1 + fq.y * .55, fq.y * .09)).r, l3 = texture2D(uGr, vec2(fq.x * .07 + .4, fq.y * 2.3 - fq.x * .8)).r, sm = smoothstep(.62 - .30 * W, .95 - .30 * W, gr), sl = (smoothstep(.80 - .10 * W, .84 - .10 * W, ln) + smoothstep(.81 - .10 * W, .85 - .10 * W, l3)) * sm * near; 
    bareM = clamp(ch + sl * .8 * pnt, 0., 1.); cc = mix(cc, vec3(.36, .36, .35) * (.7 + .5 * g2), bareM); ff = mix(ff, vec4(.85, .42, 0., 0.), bareM);
    if (hurt > .01) { float eg = .90 - hurt * .30, sc = smoothstep(eg, eg + .09, gr), rim = smoothstep(eg - .035, eg, gr) * (1. - sc); cc = mix(cc, cc * .10 + vec3(.012, .011, .01), sc * .9); cc = mix(cc, vec3(.4, .39, .37), rim * .5 * pnt); ff = mix(ff, vec4(.25, .78, 0., 0.), sc); } }
  vec3 wn = inverseTransformDirection(nv, viewMatrix); float low = clamp(1.15 - ao, 0., 1.);
  if (uSoil.y > .01 && lite < .5) { float st = texture2D(uGr, vec2(fq.x * .55, fq.y * .11) + .07).r, so = uSoil.y * clamp(smoothstep(.72 - .42 * uSoil.y, 1.05 - .30 * uSoil.y, st + .30 * g2) + low * .8, 0., 1.); cc *= 1. - .84 * so; ff = mix(ff, vec4(ff.x * .5, .80, 0., 0.), so * .9); }
  if (uSoil.x > .01 && lite < .5) { float up = clamp(wn.y * .75 + .25, 0., 1.), du = clamp(uSoil.x * (.34 + .66 * up * up + .5 * low) * (.45 + .95 * gr), 0., .88); cc = mix(cc, vec3(.245, .205, .155) * (.75 + .5 * g2), du); ff = mix(ff, vec4(0., .94, 0., 0.), du); }
  if (uSoil.w > .01) { float ht = uSoil.w * smoothstep(-.2, .9, -wn.y) * (.5 + .8 * g2); cc = mix(cc, cc * vec3(.30, .20, .16), clamp(ht, 0., .8)); ff.z *= 1. - clamp(ht, 0., 1.); }
  if (!gl_FrontFacing) cc *= .25; diffuseColor.rgb = lite > .5 ? vec3(0.) : cc * ao;`;
const lin = c => new T.Color(c), u0 = () => ({ uC: { value: [...REG].map(k => lin(BASE[k])) }, uF: { value: [...REG].map(k => new T.Vector4(...(BARE[k] || FIN[FN[k]]))) }, uP: { value: lin('#5d6a72') }, uFine: { value: G.mat.gold.map }, uFineN: { value: G.fineN }, uGr: { value: G.noiseTex }, uWear: { value: 0 }, uPat: { value: 0 }, uAge: { value: 0 }, uSoil: { value: new T.Vector4() } });
C.make = () => { const u = u0(), m = new (touch ? T.MeshStandardMaterial : T.MeshPhysicalMaterial)({ color: 0xb8b6b0, vertexColors: true, metalness: .1, roughness: .35, envMapIntensity: 1.3 }); if (!touch) { m.clearcoat = 1; m.clearcoatRoughness = .05; } m.userData = { coat: 1, u }; C.dye(u, {});
  m.onBeforeCompile = c => { Object.assign(c.uniforms, u); c.vertexShader = 'attribute float aR; varying float vR; varying vec3 vL, vM;\n' + c.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\nvL = position; vM = normal; vR = aR;');
    c.fragmentShader = HEAD + c.fragmentShader.replace('#include <color_fragment>', SKIN).replace('#include <roughnessmap_fragment>', 'float roughnessFactor = clamp(ff.y + (fn.g - .55) * .16, .05, 1.);').replace('#include <metalnessmap_fragment>', 'float metalnessFactor = ff.x;').replace('#include <emissivemap_fragment>', 'totalEmissiveRadiance += uC[9] * lite * 2.6;')
      .replace('#include <lights_physical_fragment>', '#include <lights_physical_fragment>\n#ifdef USE_CLEARCOAT\n material.clearcoat *= ff.z;\n#endif')
      .replace('#include <normal_fragment_maps>', `{ vec2 e = texture2D(uFineN, fu).xy * 2. - 1.; vec3 q0 = dFdx(-vViewPosition), q1 = dFdy(-vViewPosition); vec2 s0 = dFdx(fu), s1 = dFdy(fu); vec3 q1p = cross(q1, normal), q0p = cross(normal, q0), t = q1p * s0.x + q0p * s1.x, b = q1p * s0.y + q0p * s1.y; float dt = max(dot(t, t), dot(b, b)), sc = dt == 0. ? 0. : inversesqrt(dt); normal = normalize(normal + (t * e.x + b * e.y) * sc * (pnt > .5 ? .22 : .5) * faceDirection); }`); };
  m.customProgramCacheKey = () => 'swiftcoat'; return m; };
/* o: { A, B, C, S, L colours, fA, fB, fC finishes, pat, P, age } */
C.dye = (u, o) => { [...REG].forEach((k, i) => { u.uC.value[i].set(o[k] || BASE[k]); if (FN[k]) u.uF.value[i].set(...(FIN[o['f' + k]] || FIN[FN[k]])); }); u.uPat.value = +o.pat || 0; u.uAge.value = +o.age || 0; u.uP.value.set(o.P || '#5d6a72'); };
C.base = () => C.mat0 ||= C.make();
/* every machine has lacquer of its own, and each part of it shows its own damage and dirt */
const LOW = { footL: 1.25, footR: 1.25, shinL: 1, shinR: 1, thighL: .75, thighR: .75, pelvis: .6 }, GUN = { handR: 1.5, farmR: 1.3, uarmR: 1.1, chest: .9 };
C.own = r => { const m = r.coat ||= C.make(); for (const n in r.p) r.p[n].traverse(o => { if (!o.isMesh || !o.material.userData?.coat || o.userData.cn === n && o.material !== C.mat0) return; o.userData.cn = n; if (o.material === C.mat0 || o.material.userData.u !== m.userData.u) o.material = m; const lo = LOW[n] || .42, gu = GUN[n] || .8;
  o.onBeforeRender = (a, b, c, d, q) => { const u = q.userData.u; if (!u) return; const s = r.soil; u.uWear.value = r.worn?.[n] || 0; if (s) u.uSoil.value.set(Math.min(1, s.dust * lo), Math.min(1, s.soot * gu), s.scr, s.burn); else u.uSoil.value.set(0, 0, 0, 0); q.uniformsNeedUpdate = true; }; }); return m; };
const pt = X.skin.paint; X.skin.paint = (r, A, B, o = {}) => { if (!r.coat) return pt(r, A, B, o); C.own(r); const key = JSON.stringify([A, B, o]); if (r.coatKey !== key) { r.coatKey = key; C.dye(r.coat.userData.u, { ...o, A, B }); } };
})();
