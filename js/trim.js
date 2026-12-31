// trim.js : the finish of the cockpit. A real housing round the glass, a serviceable column under it, fasteners, piping and light along the pods,
// and the cloth and shells the pilot wears
(() => {
const T = window.THREE, G = window.G, B = G.trim = {}, V = (x, y, z) => new T.Vector3(x, y, z), X90 = Math.PI / 2; let glass;
const O = new T.Matrix4(), q = new T.Quaternion(), p = V(), s1 = V(), e = new T.Euler();
const put = (k, mat, geo, M) => { M.decompose(p, q, s1); e.setFromQuaternion(q); k.add(mat, geo, p.x, p.y, p.z, e.x, e.y, e.z); };
/* one display: rails top and bottom that follow the curve, posts at the ends, a row of keys, and a pane in front that mirrors the room */
B.screen = (g, n, a0, a1, at, wide, sheet) => {
  const M = G.tub.M, k = new G.Kit(9), N = 20, line = (m, f, o, w, h, i0 = 0, i1 = N) => { let c = null; for (let i = i0; i <= i1; i++) { const r = at(a0 + (a1 - a0) * i / N, f, o); if (c) k.beam(m, c, r, w, h); c = r; } };
  line(M.shell, -.060, .013, .020, .0075); line(M.dark, -.078, .020, .030, .006); line(M.shell, 1.062, .010, .018, .011); line(M.dark, 1.10, .018, .028, .008); line(M.steel, 1.036, .001, .0016, .0016);
  const post = (a, w, m) => { const c = at(a, -.075, .012), d = at(a, 1.09, .012); k.beam(m, c, d, w, .022); return [c, d]; }, sg = Math.sign(a0 + a1);
  for (const [a, out] of [[a0, n === 'left'], [a1, n === 'right']]) { post(a + (out ? sg * .006 : 0), out ? .013 : .0055, out ? M.shell : M.dark); for (const f of [.02, .98]) { const r = at(a + (a === a0 ? .010 : -.010), f < .5 ? -.060 : 1.062, .001); k.cyl(M.steel, .0032, .0032, .006, r[0], r[1], r[2], X90 - .235, 0, 0, 6); } if (!out) for (const f of [-.03, 1.05]) { const r = at(a, f, .016); k.cyl(M.steel, .0065, .0065, .030, ...r, 0, 0, 0, 14); } }
  if (n !== 'main') { const a = (n === 'left' ? a0 : a1) + sg * .030, t = at(a, .16, .014), b = at(a, .84, .014), o = sg * .020; k.pipe(M.dark, [t, [t[0] + o, t[1] - .010, t[2] + .004], [b[0] + o, b[1] + .010, b[2] + .004], b], .0055, 26); for (const c of [t, b]) k.box(M.shell, .020, .018, .020, c[0] - sg * .006, c[1], c[2], 0, -a * wide, 0, .004); }
  // keys on the lower rail, each with its own pip
  const nk = n === 'main' ? 9 : 5, lit = B.pip ||= new T.MeshBasicMaterial({ color: new T.Color(.35, .95, 1.15) }), am = B.pipA ||= new T.MeshBasicMaterial({ color: new T.Color(1.5, .7, .18) }); for (let i = 0; i < nk; i++) { const a = a0 + (a1 - a0) * (.5 + (i - (nk - 1) / 2) * .072), r = at(a, 1.066, -.0005); k.box(M.dark, .021, .0062, .006, r[0], r[1], r[2], -.235, -a * wide, 0, .0012); const z = at(a, 1.066, -.0040); k.box(i % 4 === 3 ? am : lit, .0055, .0012, .0008, z[0], z[1], z[2], -.235, -a * wide, 0, 0); }
  // housing behind
  const back = sheet(a0, a1, .030, .012); g.add(k.build(true)); { const h = new G.Kit(8); h.add(M.dark, back); g.add(h.build(false)); }
  glass ||= B.glass = new T.ShaderMaterial({ transparent: true, depthWrite: false, side: T.DoubleSide, blending: T.AdditiveBlending, uniforms: { uL: { value: new T.Color(.5, .6, .7) } }, vertexShader: 'varying vec3 vN,vV,vP;void main(){vec4 m=modelViewMatrix*vec4(position,1.);vP=position;vN=normalMatrix*normal;vV=m.xyz;gl_Position=projectionMatrix*m;}', fragmentShader: 'varying vec3 vN,vV,vP;uniform vec3 uL;void main(){vec3 n=normalize(vN),v=normalize(vV);if(dot(n,v)>0.)n=-n;vec3 r=reflect(v,n);float f=.035+.965*pow(1.-max(dot(-v,n),0.),5.);float s=smoothstep(-.1,.9,r.y+.35*r.x),b=smoothstep(.0,.10,abs(fract(vP.x*.9-vP.y*.8+.2)-.5)-.36);gl_FragColor=vec4(uL*f*(.35+1.5*s)*(1.+1.5*b),1.);}' }); const w = new T.Mesh(sheet(a0, a1, -.0016), glass); w.renderOrder = 3; w.raycast = () => {}; g.add(w);
};
/* the column the display stands on: a machined arm with a boot at each joint and its loom beside it */
B.column = g => {
  const M = G.tub.M, k = new G.Kit(9), A = [0, -.300, -.676], C = [0, -.49, -.735], D = [0, -.855, -.56], E = [0, -.93, -.10];
  k.beam(M.plate, A, C, .044, .022); k.beam(M.shell, [0, -.305, -.668], [0, -.470, -.720], .026, .012); k.beam(M.plate, C, D, .036, .030); for (const s of [-1, 1]) { k.beam(M.shell, [s * .021, -.505, -.722], [s * .021, -.835, -.566], .006, .040); k.pipe(M.rub, [[s * .034, -.31, -.690], [s * .040, -.49, -.752], [s * .036, -.66, -.672], [s * .042, -.85, -.585], [s * .040, -.92, -.30]], .0048, 44); k.pipe(M.orange, [[s * .043, -.33, -.690], [s * .050, -.50, -.742], [s * .045, -.67, -.660], [s * .050, -.85, -.570], [s * .049, -.92, -.30]], .0026, 44); k.beam(M.shell, [s * .026, -.862, -.54], [s * .026, -.932, -.10], .007, .034); }
  k.beam(M.plate, D, E, .046, .026); for (const J of [C, D]) { k.cyl(M.steel, .020, .020, .076, ...J, 0, 0, X90, 24); k.cyl(M.dark, .032, .032, .050, ...J, 0, 0, X90, 28); for (const s of [-1, 1]) { k.cyl(M.shell, .026, .026, .006, s * .029, J[1], J[2], 0, 0, X90, 24); k.cyl(M.dark, .008, .008, .004, s * .040, J[1], J[2], 0, 0, X90, 6); } }
  for (let i = 0; i < 5; i++) { const f = .16 + i * .17, y = C[1] + (D[1] - C[1]) * f, z = C[2] + (D[2] - C[2]) * f; k.box(M.dark, .098, .012, .014, 0, y, z - .004, -1.13, 0, 0, .003); k.cyl(M.steel, .0035, .0035, .004, .0, y + .012, z + .016, .45, 0, 0, 6); } for (let i = 0; i < 4; i++) k.box(M.dark, .016, .004, .055, 0, -.868 - i * .0195, -.47 + i * .10, .15, 0, 0, .001); g.add(k.build(true));
};
/* along both pods: fasteners, a second light line, hose runs, and a warning at the edge that is stepped over */
B.pods = cab => {
  const M = G.tub.M, on = G.tub.on, k = new G.Kit(7), hex = () => new T.CylinderGeometry(.0040, .0044, .0036, 6).rotateX(X90), R = 1.02 + .10, Z = X90 + .44;
  for (const s of [-1, 1]) { for (let i = 0; i < 12; i++) { const a = s * (R + (Z - R) * i / 11); for (const [j, u] of [[10, .22], [11, .80], [4, .5]]) put(k, M.steel, hex(), on(a, j, u, .001)); if (i < 11 && i % 2 === 0) { put(k, M.plate, new T.BoxGeometry(.120, .040, .006), on(a + s * .055, 10, .60, .002)); for (const x of [-.05, .05]) put(k, M.dark, new T.CylinderGeometry(.003, .003, .004, 6).rotateX(X90), on(a + s * .055, 10, .60, .006).multiply(O.makeTranslation(x, 0, 0))); } }
    for (const [r, y0, m] of [[.0075, 0, M.rub], [.0055, .016, M.rub], [.0040, .028, M.orange]]) { const c = []; for (let i = 0; i <= 9; i++) { const a = s * (1.12 + (Z - 1.12) * i / 9), h = on(a, 1, .30 + y0 * 6, .010 + r); c.push([h.elements[12], h.elements[13] + Math.sin(i * 1.7 + y0 * 90) * .003, h.elements[14]]); } k.pipe(m, c, r, 60); }
    for (let i = 1; i < 6; i++) put(k, M.shell, new T.BoxGeometry(.014, .11, .024), on(s * (1.12 + (Z - 1.12) * i / 6), 1, .45, .012)); }
  // light tucked under the lip of each pod
  const L = B.lip = new T.MeshBasicMaterial({ color: new T.Color(.40, .72, .82) }); for (const s of [-1, 1]) { let c = null; for (let i = 0; i <= 36; i++) { const h = on(s * (R + (Z - R) * i / 36), 2, .55, .003).elements, r = [h[12], h[13], h[14]]; if (c) k.beam(L, c, r, .0030, .0030); c = r; } }
  cab.add(k.build(true));
};
/* the suit: closely woven cloth that takes light softly, hard shells on the joints, nothing that shines like wax */
B.wear = () => {
  const weave = G.tex(G.normalFrom(G.canvas(256, 256, (x, w) => { x.fillStyle = '#6a6a6a'; x.fillRect(0, 0, w, w); for (let i = 0; i < 32; i++) for (let j = 0; j < 32; j++) { const v = (i + j) % 2, g = x.createLinearGradient(i * 8, j * 8, i * 8 + (v ? 8 : 0), j * 8 + (v ? 0 : 8)); g.addColorStop(0, '#5a5a5a'); g.addColorStop(.5, '#d0d0d0'); g.addColorStop(1, '#5a5a5a'); x.fillStyle = g; x.fillRect(i * 8 + .6, j * 8 + .6, 6.8, 6.8); } }), 1.4), false, true); weave.anisotropy = 8;
  const S = G.models.skin.set('pit'), dress = (n, body) => { const m = G.models.skin.pbr('pit', S, n); m.onBeforeCompile = c => { c.uniforms.uWv = { value: weave }; c.vertexShader = 'varying vec3 vLp,vLn;\n' + c.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\nvLp=position;vLn=normal;'); c.fragmentShader = 'uniform sampler2D uWv;varying vec3 vLp,vLn;float cloth;\n' + c.fragmentShader
      .replace('#include <map_fragment>', '#include <map_fragment>\n{ vec3 a=diffuseColor.rgb; float l=dot(a,vec3(.3,.55,.15)); ' + body + ' }')
      .replace('#include <roughnessmap_fragment>', '#include <roughnessmap_fragment>\nroughnessFactor=mix(max(roughnessFactor,.46),max(roughnessFactor,.88),cloth);')
      .replace('#include <metalnessmap_fragment>', '#include <metalnessmap_fragment>\nmetalnessFactor*=.35*(1.-cloth);')
      .replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>
      { vec3 n=abs(normalize(vLn)); vec2 u=(n.x>n.y&&n.x>n.z?vLp.zy:n.y>n.z?vLp.xz:vLp.xy)*34.; vec2 e=(texture2D(uWv,u).xy*2.-1.)*cloth; vec3 p0=dFdx(-vViewPosition),p1=dFdy(-vViewPosition); vec2 s0=dFdx(u),s1=dFdy(u); vec3 a=cross(p1,normal),b=cross(normal,p0),t=a*s0.x+b*s1.x,q=a*s0.y+b*s1.y; float d=max(dot(t,t),dot(q,q)); normal=normalize(normal+(t*e.x+q*e.y)*(d==0.?0.:inversesqrt(d))*.45*faceDirection); }`)
      .replace('#include <opaque_fragment>', 'outgoingLight+=diffuseColor.rgb*cloth*pow(1.-clamp(dot(normal,normalize(vViewPosition)),0.,1.),3.)*.35*(.4+dot(reflectedLight.indirectDiffuse,vec3(.33)));\n#include <opaque_fragment>'); }; m.customProgramCacheKey = () => 'wear-' + n; m.needsUpdate = true; };
  // trousers and sleeves: slate cloth. Whatever is much paler in the picture is a shell and stays hard
  dress('body', 'cloth=1.-smoothstep(.30,.42,l); float t=l/(1.+7.*l)*1.35+.010; a=mix(a/max(l,.004),vec3(1.),.80); diffuseColor.rgb=mix(a*t*vec3(.92,1.02,1.12),a*l*.80*vec3(1.05,1.08,1.10),1.-cloth);');
  dress('boot-r', 'cloth=0.; a=mix(a,vec3(l),.55); diffuseColor.rgb=a*1.25;');
  // gloves: the cuff is an off-white composite shell, the fingers are dark
  dress('grip', 'float sh=smoothstep(.13,.28,l); cloth=1.-sh; a=mix(a,vec3(l),.82); diffuseColor.rgb=mix(a*vec3(1.05,1.12,1.2),a*vec3(1.45,1.44,1.38),sh);'); dress('point', 'float sh=smoothstep(.13,.28,l); cloth=1.-sh; a=mix(a,vec3(l),.82); diffuseColor.rgb=mix(a*vec3(1.05,1.12,1.2),a*vec3(1.45,1.44,1.38),sh);');
};
B.make = cab => { B.wear(); B.pods(cab); };
})();
