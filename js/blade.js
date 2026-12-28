// blade.js : the light a blade leaves behind. Swept trails, molten cut marks, and first-person sword arm poses
(() => {
const T = window.THREE, G = window.G, B = G.blade = {}, N = 30, LIFE = .14, V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z);
const mat = c => new T.ShaderMaterial({ transparent: true, depthWrite: false, side: T.DoubleSide, blending: T.AdditiveBlending, uniforms: { c: { value: new T.Vector3(...c) } }, vertexShader: 'attribute vec2 a;varying vec2 v;void main(){v=a;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}', fragmentShader: 'varying vec2 v;uniform vec3 c;void main(){float f=v.x*v.x, e=smoothstep(0.,.25,v.y)*(.25+.75*pow(v.y,2.5));gl_FragColor=vec4(c*f*e,1.);}' });
const sets = new Map(), tip = rig => { let z = 0; const b = new T.Box3(), inv = rig.p.blade.matrixWorld.clone().invert(), m = new T.Matrix4(); rig.p.blade.traverse(o => { if (o.isMesh) { o.geometry.computeBoundingBox(); b.copy(o.geometry.boundingBox).applyMatrix4(m.multiplyMatrices(inv, o.matrixWorld)); z = Math.min(z, b.min.z); } }); return Math.abs(z) > 2 && Math.abs(z) < 30 ? -z : 8; };
/* the trail lives in the machine's own space, so a charging machine does not smear it across the city */
B.trail = (rig, on, dt, foe) => {
  let s = sets.get(rig); if (!s) { if (!on) return; const g = new T.BufferGeometry(); g.setAttribute('position', new T.BufferAttribute(new Float32Array(N * 6), 3)); g.setAttribute('a', new T.BufferAttribute(new Float32Array(N * 4), 2)); const ix = []; for (let i = 0; i < N - 1; i++) { const q = i * 2; ix.push(q, q + 1, q + 2, q + 1, q + 3, q + 2); } g.setIndex(ix); const m = new T.Mesh(g, mat(foe ? [.3, .2, .85] : [.85, .36, .1])); m.frustumCulled = false; m.renderOrder = 6; rig.root.add(m); s = { m, g, pts: [], len: 0 }; sets.set(rig, s); }
  for (const p of s.pts) p.t += dt; while (s.pts.length && (s.pts[s.pts.length - 1].t > LIFE || s.pts.length >= N)) s.pts.pop();
  if (on) { const b = rig.p.blade; if (!s.len) { b.scale.setScalar(1); b.updateMatrixWorld(true); s.len = tip(rig); } b.updateMatrix(); s.pts.unshift({ a: V(0, 0, -1.1).applyMatrix4(b.matrix), b: V(0, 0, -s.len).applyMatrix4(b.matrix), t: 0 }); }
  const P = s.g.attributes.position, A = s.g.attributes.a, n = s.pts.length; s.m.visible = n > 1; if (n < 2) return; s.pts.forEach((p, i) => { P.setXYZ(i * 2, p.a.x, p.a.y, p.a.z); P.setXYZ(i * 2 + 1, p.b.x, p.b.y, p.b.z); const f = 1 - p.t / LIFE; A.setXY(i * 2, f, 0); A.setXY(i * 2 + 1, f, 1); }); P.needsUpdate = A.needsUpdate = true; s.g.setDrawRange(0, (n - 1) * 6);
};
/* a cut: a bright line laid across the target that cools from white to red */
const cuts = [], cg = new T.PlaneGeometry(1, 1, 24, 1); { const p = cg.attributes.position; for (let i = 0; i < p.count; i++) p.setY(i, p.getY(i) * (1 - (2 * p.getX(i)) ** 2)); }
const cm = () => new T.ShaderMaterial({ transparent: true, depthWrite: false, depthTest: false, side: T.DoubleSide, blending: T.AdditiveBlending, uniforms: { k: { value: 0 }, u: { value: 0 } }, vertexShader: 'varying vec2 v;void main(){v=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}', fragmentShader: 'varying vec2 v;uniform float k,u;void main(){float x=step(v.x,u);float e=1.-abs(v.y*2.-1.);vec3 c=mix(vec3(1.6,.2,.03),vec3(4.5,2.8,1.5),k);gl_FragColor=vec4(c*pow(e,1.6)*x*min(1.,k*2.4),1.);}' });
B.cut = (at, dir, len, e) => { let q = cuts.find(c => c.t <= 0); if (!q) { if (cuts.length > 5) return; q = { m: new T.Mesh(cg, cm()), t: 0 }; q.m.frustumCulled = false; q.m.renderOrder = 7; cuts.push(q); } if (!q.m.parent) G.scene.add(q.m); q.t = q.T = .55; q.len = len; q.a = Math.atan2(dir.y, dir.x); q.e = e; { const w = e ? e.mid() : at.clone(); w.addScaledVector(G.camera.position.clone().sub(w).normalize(), 3); w.y += 1.6; q.o = e ? w.sub(e.pos) : w; } q.m.visible = true; };
B.update = dt => { for (const q of cuts) { if (q.t <= 0) continue; q.t -= dt; const k = q.t / q.T, m = q.m; if (q.t <= 0) { m.visible = false; continue; } m.position.copy(q.o); if (q.e) m.position.add(q.e.pos); m.quaternion.copy(G.camera.quaternion).multiply(new T.Quaternion().setFromAxisAngle(V(0, 0, 1), q.a)); m.scale.set(q.len, .10 + .42 * k * k, 1); m.material.uniforms.k.value = k; m.material.uniforms.u.value = Math.min(1, (1 - k) * 9); } };
B.clear = () => { for (const q of cuts) { q.t = 0; q.m.visible = false; } };
/* what the pilot sees of the sword arm. The hand rides high enough to clear the console, and the blade crosses the whole view. c: '' or h left to right, r right to left, v overhead, s thrust */
const ph = (d, f, z) => d.set(Math.cos(f), Math.sin(f), z), mixv = (o, a, b, q) => o.set(a[0] + (b[0] - a[0]) * q, a[1] + (b[1] - a[1]) * q, a[2] + (b[2] - a[2]) * q);
const SW = { h: [[-2.1, 5.35, -4.7], [1.5, 3.9, -4.9], 1.95, -.62], r: [[1.0, 5.2, -4.8], [-2.7, 4.05, -4.8], .95, 3.72], v: [[-3.3, 5.9, -5.3], [-1.9, 3.7, -5.8], 0, 0], s: [[-2.0, 3.8, -3.5], [-.9, 4.2, -6.3], 0, 0] };
B.pose = (L, dir, up, c, m) => {
  const w = G.smooth(0, .24, m), q = G.smooth(.32, .56, m), r = G.smooth(.70, 1, m), s = SW[c] || SW.h; mixv(L, s[0], s[1], q); L.y -= (1 - w) * 2.6 + r * 2.4; L.x -= r * 1.2; L.z -= Math.sin(q * Math.PI) * .7;
  if (c === 's') dir.set(.13 - q * .08, .12 + (1 - q) * .25, -1); else if (c === 'v') { const u = -.35 + q * 2.15; dir.set(.42 - q * .12, Math.cos(u), -Math.sin(u) - .12); } else ph(dir, s[2] + (s[3] - s[2]) * q, -.38 - Math.sin(q * Math.PI) * .75);
  up.set(-.5, .4, .8);
};
B.dirOf = c => c === 'v' ? { x: .15, y: -1 } : c === 'r' ? { x: -1, y: -.35 } : c === 's' ? { x: .4, y: .12 } : { x: 1, y: -.55 };
})();
