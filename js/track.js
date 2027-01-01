// track.js : what the linear seat runs on, shaped in Blender (tools/blender/gear.py). Two tracks stand beside the seat, four shoes run along them and four
// struts reach across to the pods, so every shove on the seat can be seen travelling through them. Also the fittings bolted to the pods
(() => {
const T = window.THREE, G = window.G, B = G.track = {}, V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), S = .1, RX = 1.36, RY = -.52, UP = V(0, 1, 0); let gim, arms = [], mat;
/* coated, bare, rubber, glass and lit parts in one surface, scuffed where hands and boots go */
const stuff = () => { if (mat) return mat; mat = new T.MeshStandardMaterial({ vertexColors: true, roughness: .5, metalness: .2, side: T.DoubleSide, envMapIntensity: 1.15 }); mat.onBeforeCompile = s => { s.uniforms.uNz = { value: G.noiseTex }; s.uniforms.uPw = B.pw;
  s.vertexShader = 'attribute float aM; varying float vM; varying vec3 vO,vON;\n' + s.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\nvM=aM; vO=position; vON=normal;');
  s.fragmentShader = 'uniform sampler2D uNz; uniform float uPw; varying float vM; varying vec3 vO,vON;\n' + s.fragmentShader
    .replace('#include <map_fragment>', `#include <map_fragment>
      float gm=floor(vM+.5); vec3 ga=abs(vON); vec2 gu=ga.x>ga.y&&ga.x>ga.z?vO.zy:ga.y>ga.z?vO.xz:vO.xy; float n1=texture2D(uNz,gu*.21).r,n2=texture2D(uNz,gu*1.7+.3).r,n3=texture2D(uNz,vec2(gu.x*.35+gu.y*4.,gu.y*.25)).r;
      if(gm>5.5&&gm<6.5){ diffuseColor.rgb*=.82+.36*n1; diffuseColor.rgb=mix(diffuseColor.rgb,diffuseColor.rgb*1.5+.05,smoothstep(.64,.74,n2)*smoothstep(.5,.62,n1)*.55); } else if(gm>2.5&&gm<3.5) diffuseColor.rgb*=.80+.35*n3;`)
    .replace('#include <roughnessmap_fragment>', 'float roughnessFactor=gm<1.5?.07:gm<2.5?.80:gm<3.5?.20+.28*n3:gm<6.5?.42+.26*n1:.6;')
    .replace('#include <metalnessmap_fragment>', 'float metalnessFactor=gm>2.5&&gm<3.5?.95:gm>5.5&&gm<6.5?.25:0.;')
    .replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\nif(gm>6.5&&gm<7.5) totalEmissiveRadiance+=vColor.rgb*vColor.rgb*(.25+2.2*uPw);'); }; return mat; };
B.pw = { value: 0 };
const part = n => { const m = new T.Mesh(G.vk.geo(n), stuff()); m.castShadow = m.receiveShadow = true; return m; };
B.make = (root, cab) => { if (!window.GEARPACK && !G.vk.has('rail')) return; G.vk.open(window.GEARPACK); window.GEARPACK = null;
  gim = B.gim = new T.Group(); root.add(gim); arms = [];
  for (const s of [-1, 1]) { const r = part('rail'); r.scale.set(S * s, S, S); r.position.set(s * RX, RY, .05); gim.add(r);
    for (const [z, off, k] of [[-.06, -.20, 0], [.40, .17, 1]]) { const c = part('carr'), b = part('barrel'), q = part('rod'); c.scale.set(S * s, S, S); b.scale.setScalar(S * .72); q.scale.setScalar(S * .72); gim.add(c, b, q); arms.push({ s, c, b, q, off, k, at: V(s * .925, RY + .01, z), z: z + off, vz: 0 }); } }
  // the pods: a stitched bolster along the lip, and fittings on the shoulder
  const on = (a, j, u, up, sc = S, sy = sc) => { const m = G.tub.on(a, j, u, 0), x = V(), y = V(), n = V(); m.extractBasis(x, y, n); if (n.y < 0) { x.negate(); n.negate(); } return new T.Matrix4().makeBasis(x.multiplyScalar(sc), y.multiplyScalar(sy), n.clone().multiplyScalar(sy)).setPosition(V().setFromMatrixPosition(m).addScaledVector(n, up)); };
  const L = [], STEP = .05; for (const s of [-1, 1]) { let a = 1.13; while (a < 2.02) { const st = a < 1.5708 ? STEP / .46 : STEP; L.push(on(s * (a + st / 2), 4, .35, .002, STEP * 1.02, .085)); a += st; } }
  const m = new T.InstancedMesh(G.vk.geo('roll'), stuff(), L.length); L.forEach((q, i) => m.setMatrixAt(i, q)); m.castShadow = m.receiveShadow = true; m.frustumCulled = false; cab.add(m);
  for (const [n, a, j, u, up, sc] of B.fit) { const o = part(n); o.applyMatrix4(on(a, j, u, up, sc)); cab.add(o); }
  { const o = part('eject'); o.position.set(0, -.60, -.20); o.rotation.set(-Math.PI / 2 + .30, 0, 0); o.scale.setScalar(.068); cab.add(o); B.loop = o; }
};
B.fit = [['fins', -1.77, 10, .55, .006, .070], ['conn', -1.98, 10, .55, .006, .075], ['gauge', 1.435, 10, .50, .006, .058], ['conn', 1.98, 10, .55, .006, .075]];
/* the tracks belong to the machine but are levelled with the seat: they stay put while it is thrown about between them */
const e = new T.Euler(0, 0, 0, 'YXZ'), q = new T.Quaternion(), p = V(), a = V(), c = V(), d = V(); let last = 0;
B.link = () => { if (!gim) return; const K = G.cockpit, st = K.seat, w = st.show || 0, dt = Math.min(.05, Math.max(0, G.time - last)); last = G.time; B.pw.value = G.player.boot >= 2 ? 1 : .12;
  gim.quaternion.copy(K.cab.quaternion).multiply(q.setFromEuler(e.set(-st.r.x, -st.r.y, -st.r.z))); gim.position.copy(p.copy(st.p).add(a.set(0, -.22 * w, .55 * w))).multiplyScalar(-1).applyQuaternion(gim.quaternion).add(K.cab.position);
  q.setFromEuler(e).invert();
  for (const o of arms) { c.copy(o.at).applyQuaternion(q).add(p); o.vz += ((c.z + o.off - o.z) * 420 - o.vz * 30) * dt; o.z = G.clamp(o.z + o.vz * dt, -.88, .98); if (Math.abs(o.z - c.z - o.off) > .25) { o.z = G.clamp(c.z + o.off, -.88, .98); o.vz = 0; }
    o.c.position.set(o.s * RX, RY, o.z); a.set(o.s * (RX - .060), RY + .005, o.z); d.copy(c).sub(a); const len = d.length(); d.divideScalar(len); o.b.position.copy(a); o.q.position.copy(c); o.b.quaternion.setFromUnitVectors(UP, d); o.q.quaternion.copy(o.b.quaternion); o.q.scale.y = S * .72 * Math.max(.55, Math.min(1.5, (len - .06) / .36)); } };
})();
