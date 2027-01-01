// veil.js : what stands in front is measured first, so the costly fronts of buildings are worked out only where they can be seen.
// Nothing here puts a colour on the screen: it fills the depth of the picture, and every hidden point is then turned away by the card itself
(() => {
const T = window.THREE, G = window.G, K = G.korea, _ = K.inner, Z = G.veil = { on: true, wall: true, far: true, n: 0 };
const dull = o => new T.ShaderMaterial({ colorWrite: false, vertexShader: `void main(){ vec3 transformed=position; ${_.BEND} vec4 mvPosition=vec4(transformed,1.); mvPosition=modelViewMatrix*mvPosition; gl_Position=projectionMatrix*mvPosition; }`, fragmentShader: 'void main(){ gl_FragColor=vec4(1.); }', ...o });
/* the same walls once more, as bare shapes that share their points with the real ones */
const S = new T.Scene(), mine = new Map(); S.matrixWorldAutoUpdate = false; let near = null, seal = null, round = 0;
const walls = cam => { if (!near) { near = dull({ polygonOffset: true, polygonOffsetFactor: 1, polygonOffsetUnits: 2 }); seal = dull({}); } round++; let n = 0; const c = cam.position;
  for (const s of G.town.slots.values()) { const m = s.mesh; if (!m || !s.ok || !m.visible || m.parent !== K.root) continue; const b = m.geometry.boundingSphere, x = K.root.position.x + m.position.x + b.center.x - c.x, z = K.root.position.z + m.position.z + b.center.z - c.z, d = Math.hypot(x, b.center.y + m.position.y - c.y, z) - b.radius; if (d > 950) continue;
    let p = mine.get(m); if (!p) { p = new T.Mesh(m.geometry, near); p.matrixAutoUpdate = p.matrixWorldAutoUpdate = false; mine.set(m, p); S.add(p); } p.round = round; p.matrixWorld.copy(m.matrixWorld); p.geometry = m.geometry; n++; }
  for (const [m, p] of mine) if (p.round !== round) { mine.delete(m); S.remove(p); } return n; };
const draw = (R, cam, mat) => { for (const p of mine.values()) p.material = mat; R.render(S, cam); };

/* the world is drawn in two depths, far then near. Each gets its veil before its first colour: in the far one the near walls stand as if against the lens, for whatever they cover is painted over a moment later */
const ready = () => Z.on && K.root && !G.orbit.on && G.town.slots.size > 0;
Z.back = (R, cam) => { if (!Z.far || !ready()) return; const gl = R.getContext(), f = cam.far, e = cam.near; cam.near = .4; cam.far = 940; cam.updateProjectionMatrix(); cam.updateMatrixWorld(); if (walls(cam)) { gl.depthRange(0, 0); draw(R, cam, seal); gl.depthRange(0, 1); } cam.near = e; cam.far = f; cam.updateProjectionMatrix(); };
Z.front = (R, cam) => { if (Z.wall && ready() && walls(cam)) draw(R, cam, near); };

/* ---------- one picture: places worked out once, empty sets passed over, the two great shadows never on the same picture ---------- */
let hooked = null; const hook = R => { hooked = R; G.ready.hook(R); const f = R.renderBufferDirect; R.renderBufferDirect = function (c, s, g, m, o, gr) { if (o.isInstancedMesh ? o.count === 0 : g && g.isInstancedBufferGeometry && g.instanceCount === 0) return; if (G.ready.wait(R, s, m, o)) return; f.call(this, c, s, g, m, o, gr); }; };
Z.open = R => { if (hooked !== R) hook(R); G.ready.open(R); if (!Z.on || !G.sim) return; const S0 = G.scene, W = G.world; S0.updateMatrixWorld(); S0.matrixWorldAutoUpdate = false; if (W.sun2 && W.moon.shadow.map) W.moon.shadow.autoUpdate = !W.sun2.shadow.needsUpdate; };
Z.close = () => { G.scene.matrixWorldAutoUpdate = true; G.world.moon.shadow.autoUpdate = true; };
{ const l = K.leave; K.leave = () => { for (const p of mine.values()) S.remove(p); mine.clear(); l(); }; }
})();
