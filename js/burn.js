// burn.js : every flame on a machine comes out of a real nozzle, and only when that nozzle would help.
// Main bells and sole jets answer the push the frame needs; the small attitude jets fire in short puffs, for sliding and turning in space
(() => {
const T = window.THREE, G = window.G, X = G.models, B = G.burn = {}, V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), cl = G.clamp;
const geo = (() => { const g = new T.CylinderGeometry(1, 1, 1, 18, 10, true).rotateX(Math.PI / 2).translate(0, 0, .5); return g; })();   // nozzle at z = 0, tail at z = 1
const VS = 'varying float a;varying vec3 n,v;varying float c;void main(){a=position.z;c=atan(position.y,position.x);float w=mix(.86,1.12,smoothstep(0.,.16,a))*(1.-smoothstep(.12,1.,a)*.82);vec3 q=vec3(position.xy*w,position.z);n=normalize(mat3(modelViewMatrix)*vec3(position.xy,0.));vec4 p=modelViewMatrix*vec4(q,1.);v=normalize(-p.xyz);gl_Position=projectionMatrix*p;}';
const FS = `varying float a;varying vec3 n,v;varying float c;uniform float uK,uT,uD;uniform vec3 uC;
void main(){float f=abs(dot(normalize(n),normalize(v)));float e=pow(f,1.7);float t=uT*46.;
float fl=.84+.10*sin(a*23.-t+c*2.)+.08*sin(a*51.-t*1.9-c*3.);
float dia=uD*pow(max(0.,cos(a*22.-.5)),6.)*exp(-a*3.6)*smoothstep(.55,1.,f);
float body=pow(1.-a,1.9)*e*fl;float core=exp(-a*6.)*pow(f,5.);
gl_FragColor=vec4((uC*(body*1.15+dia*.8)+(uC*.5+vec3(1.5))*core*1.15)*uK,1.);}`;
const uT = { value: 0 }; B.time = uT;
const cone = (r, len, col, dia = 1) => { const m = new T.Mesh(geo, new T.ShaderMaterial({ transparent: true, depthWrite: false, blending: T.AdditiveBlending, side: T.DoubleSide, vertexShader: VS, fragmentShader: FS, uniforms: { uK: { value: 0 }, uT, uD: { value: dia }, uC: { value: new T.Color(...col) } } })); m.scale.set(r, r, len); m.renderOrder = 4; return m; };
const GAS = [.62, .78, 1.0], z1 = V(0, 0, 1), e = V(), r = V(), w = V(), tq = V(), q = V(), aa = V(), dq = new T.Quaternion();
/* attitude jets: [part, x, y, z, exhaust direction] in the part's own axes */
const RCS = D => { const l = []; for (const s of ['L', 'R']) { const k = s === 'L' ? -1 : 1; l.push(['pad' + s, k * 1.0, .1, 0, [k, 0, 0]], ['pad' + s, k * .5, .1, -.85, [0, 0, -1]], ['pad' + s, k * .5, .1, .85, [0, 0, 1]], ['pad' + s, k * .5, .85, 0, [0, 1, 0]], ['shin' + s, k * .75, -1.2, 0, [k, 0, 0]], ['shin' + s, 0, -1.0, -.8, [0, 0, -1]]); } return l; };
const add = (rig, part, x, y, z, rad, len, col, kind, dir, rx) => {
  const noz = part.match(/^(w[ab])([LR])$/), [pa, sub] = part.split('.'), wing = part[0] === 'w' && part.length === 2, host = noz ? rig.p.wings?.children.find(c => c.userData.kind === noz[1] && c.userData.s === (noz[2] === 'L' ? -1 : 1)) : sub ? rig.p[pa]?.getObjectByName(sub) : wing ? rig.p.wings && rig.p.wings.children[+part[1]] : rig.p[part]; if (!host) return null;
  const f = new T.Group(); f.add(cone(rad, len, col, kind === 'rcs' ? 0 : 1)); f.position.set(x, y, z); if (dir) f.quaternion.setFromUnitVectors(z1, V(...dir).normalize()); else f.rotation.x = rx || 0; host.add(f); f.visible = false;
  Object.assign(f, { k: 0, kind, host, wing, top: sub ? rig.p[pa] : null, u: f.children[0].material.uniforms.uK, d: V(0, 0, 1).applyQuaternion(f.quaternion), at: 0 }); return f;
};
B.add = (rig, ...a) => { const f = add(rig, ...a); if (f) rig.flames.push(f); return f; };
B.fit = rig => {
  const D = rig.D, L = rig.flames; const c = D.flame.map(v => v * .8);
  if (D.noz) { /* a machine whose nozzles are modelled: nothing is guessed and nothing is moved. A small nozzle makes a small flame */ for (const [part, x, y, z, d, r, kind, alt, std] of D.noz) { const f = kind === 'rcs' ? add(rig, part, x, y, z, r * .82, r * 9, GAS, 'rcs', d) : add(rig, part, x, y, z, r * (kind === 'sole' ? .9 : .84), r * (kind === 'sole' ? 11 : 17), c, kind, d); if (!f) continue; f.alt = alt; f.std = std; if (alt) f.dead = true; L.push(f); } rig.seated = true; G.swift?.show(rig); return; }
  for (const [part, x, y, z, rad, len, rx] of D.jets) L.push(add(rig, part, x, y, z, rad, len, c, 'main', null, rx));
  if (rig.p.footL) for (const s of ['L', 'R']) for (const [x, y, z, rad, len] of D.soles || [[0, -.9, -.45, .3, 3.0], [0, -.9, .55, .24, 2.4]]) L.push(add(rig, 'foot' + s, x, y, z, rad, len, c, 'sole', null, Math.PI / 2));
  if (rig.p.padL) for (const [part, x, y, z, d] of D.rcs || RCS(D)) { const f = add(rig, part, x, y, z, .19, 1.5, GAS, 'rcs', d); if (f) L.push(f); }
};
/* small jets are moved onto the skin of the machine once its shape is known: a line is shot at the armour from outside, and a jet that meets none stays off */
const port = new T.CylinderGeometry(1, .82, .5, 20, 1, true).rotateX(Math.PI / 2).translate(0, 0, .1), hole = new T.CircleGeometry(.86, 20), bowl = new T.RingGeometry(.42, .84, 20), black = new T.MeshBasicMaterial({ color: 0x050506 }), rc = new T.Raycaster(), box = new T.Box3(), inv = new T.Matrix4(), m4 = new T.Matrix4(), seats = {};
/* the sole of a foot, read from its own shape: the flat plates that touch the ground, one under the toes and one under the heel */
const plate = (rig, foot) => {
  const P = []; foot.updateWorldMatrix(true, true); inv.copy(foot.matrixWorld).invert(); for (const c of foot.children) { if (c.kind || c.isPort || Object.values(rig.p).includes(c)) continue; (c.isLOD ? c.levels[0].object : c).traverse(q => { const g = q.isMesh && q.geometry.attributes.position; if (!g) return; m4.multiplyMatrices(inv, q.matrixWorld); for (let i = 0; i < g.count; i++) P.push(aa.fromBufferAttribute(g, i).applyMatrix4(m4).clone()); }); }
  if (P.length < 30) return null; let lo = 1e9; for (const v of P) lo = Math.min(lo, v.y); const F = P.filter(v => v.y < lo + .16), z0 = Math.min(...F.map(v => v.z)), z1 = Math.max(...F.map(v => v.z)), L = z1 - z0, mid = (l, z) => { const h = l.filter(v => Math.abs(v.z - z) < L * .09); if (h.length < 4) return null; const x0 = Math.min(...h.map(v => v.x)), x1 = Math.max(...h.map(v => v.x)); return { x: (x0 + x1) / 2, y: lo, z, w: x1 - x0 }; };
  return [mid(F, z0 + L * .85), mid(F, z0 + L * .47)];   // heel, ball
};
B.seat = rig => {
  const sk = window.SKINS[rig.frame] && G.models.skin.set(rig.frame); if (sk && !sk.done) return; rig.seated = true; const own = rig === G.player.mech, at = seats[rig.frame] ||= [];
  for (const n of ['footL', 'footR']) { const S = rig.flames.filter(f => f.kind === 'sole' && f.host === rig.p[n]); if (!S.length) continue; const k = 's' + n, pl = at[k] ||= plate(rig, rig.p[n]) || []; S.forEach((f, i) => { const q = pl[i]; if (!q) return; const r = Math.min(q.w * .30, i ? .30 : .26); f.pl = V(q.x, q.y + .02, q.z); f.children[0].scale.set(r, r, i ? 3.2 : 2.6); }); }
  rig.flames.forEach((f, i) => { if (f.wing || f.kind === 'main' && f.host !== rig.p.shinL && f.host !== rig.p.shinR) return;
    let s = f.pl || at[i]; if (!s) { f.host.updateWorldMatrix(true, true); inv.copy(f.host.matrixWorld).invert(); let best = 1e9; const o = f.position.clone(), d = f.d, from = o.clone().addScaledVector(d, 5);
      for (const c of f.host.children) { if (c.kind || c.isPort || c.name === 'gun' || c.name === 'shield' || Object.values(rig.p).includes(c)) continue; (c.isLOD ? c.levels[Math.min(1, c.levels.length - 1)].object : c).traverse(q => { if (!q.isMesh || !q.geometry.attributes.position) return; m4.multiplyMatrices(inv, q.matrixWorld); const w = q.matrixWorld.clone(); q.matrixWorld.copy(m4); rc.set(from, d.clone().negate()); rc.far = 7; const h = []; T.Mesh.prototype.raycast.call(q, rc, h); q.matrixWorld.copy(w); for (const t of h) if (t.distance < best) best = t.distance; }); }
      s = at[i] = best < 7 ? from.addScaledVector(d, -best) : false; }
    if (!s) { f.dead = true; return; } f.position.copy(s);
    if (own) { const g = new T.Group(), r = f.children[0].scale.x * (f.kind === 'rcs' ? .55 : 1); g.isPort = true; g.position.copy(s); g.quaternion.copy(f.quaternion); const a = new T.Mesh(port, G.mat.dark), b = new T.Mesh(hole, black); b.position.z = .02; if (f.kind === 'sole') { a.scale.z = .5; const h = new T.Mesh(bowl, f.glow = new T.MeshBasicMaterial({ color: 0, side: T.DoubleSide })); h.position.z = .05; g.add(h); } g.add(a, b); g.scale.setScalar(r * 1.15); f.host.add(g); } });
};
/* o: thrust, push, vel, air, slide, quiet (no engine at all), spin {y, p} turn rates, wing carriers etc. */
B.run = (rig, o, dt) => {
  if (!rig.seated) B.seat(rig); const turn = (f, v) => { v.applyQuaternion(f.host.userData.aim || f.host.quaternion); /* aim: where a wing really points, for a machine that sets its wings after this */ return f.top ? v.applyQuaternion(f.top.quaternion) : v; }, from = (f, v) => { v.copy(f.position).applyQuaternion(f.host.quaternion).add(f.host.position); return f.top ? v.applyQuaternion(f.top.quaternion).add(f.top.position) : v; };
  const L = rig.flames, th = o.thrust || 0, live = !o.quiet && (o.air || o.slide || th > .5), sp = G.orbit && G.orbit.on, mo = o.morph || 0, D = rig.D, up = 1 - Math.exp(-dt * 22), dn = 1 - Math.exp(-dt * 9);
  w.set(0, 0, 0); if (live) { if (o.push) w.copy(o.push).multiplyScalar(o.air || o.slide ? 1.25 : .5); if (o.vel) w.addScaledVector(rig.fv, th * (sp ? .55 : .9)); else if (o.air || o.slide) w.addScaledVector(o.push || w, th * .4); if (o.air && !sp) w.y += .34; }
  // turning: the change of turn rate is what the attitude jets must supply
  const s = o.spin; tq.set(0, 0, 0); if (s && dt) { rig.s0 = rig.s0 || { y: 0, p: 0 }; tq.set((s.p - rig.s0.p) / dt * .07, (s.y - rig.s0.y) / dt * .07, 0).clampLength(0, 1.2); rig.s0.y = s.y; rig.s0.p = s.p; }
  const small = !o.quiet && mo < .2 && (sp || o.air && th > .25), g = 1 - .25 * Math.random();
  for (let i = 0; i < L.length; i++) {
    const f = L[i]; let t = 0;
    if (f.kind === 'rcs') {
      if (small && !f.off && !f.dead) { turn(f, e.copy(f.d)); from(f, r); q.crossVectors(r, e).multiplyScalar(-.22); const lin = -(w.x * e.x * 1.1 + (sp ? w.y * e.y + Math.max(0, w.z) * Math.min(0, e.z) - Math.max(0, -w.z) * Math.max(0, e.z) * .5 : 0)), rot = q.dot(tq) * (sp ? 1 : .5);
        const want = lin + rot; if (want > (sp ? .16 : .34) && f.at <= 0) f.at = .07 + Math.random() * .07 + Math.min(.12, want * .1); else if (sp && f.at <= 0 && Math.random() < dt * .05) f.at = .07; }
      if (f.at > -.06) f.at -= dt; if (f.at > 0) { t = 1; if (f.k < .3) { f.fresh = true; } } f.k += (t - f.k) * (1 - Math.exp(-dt * 40));
      if (f.fresh && f.k > .3) { f.fresh = false; if (o.gas) { f.updateWorldMatrix(true, false); f.getWorldPosition(aa); e.copy(f.d).applyQuaternion(f.host.getWorldQuaternion(dq)); for (let j = 0; j < 3; j++) G.fx.fire.add({ x: aa.x + e.x * j * .5, y: aa.y + e.y * j * .5, z: aa.z + e.z * j * .5, vx: o.gas.x + e.x * (13 + j * 5), vy: o.gas.y + e.y * (13 + j * 5), vz: o.gas.z + e.z * (13 + j * 5), drag: 0, life: .35 + .12 * j, s0: .3, s1: 1.7, a: .13, c: [.7, .82, 1], k: 1 }); rig.puff = (rig.puff || 0) + 1; } }
    } else {
      if (live && !f.off && !f.dead && !f.mute && !(mo > .4 && D.noJet && D.noJet.includes(i))) { if (mo > .4) t = f.kind === 'main' ? th : 0; else { turn(f, e.copy(f.d)); const c = -w.dot(e); t = cl((c - .07) * (f.kind === 'sole' ? 1.35 : 1.9), 0, 1); if (f.host.userData.aim) t *= cl((c / (w.length() || 1) - (f.host.userData.gate ?? .45)) / .15, 0, 1); /* a wing bell that looks off to the side would only push it round: it stays shut */ } }
      f.k += (t - f.k) * (t > f.k ? up : dn);
    }
    const v = f.k; if (f.glow) f.glow.color.setRGB(.05 + v * .9, .08 + v * 1.5, .1 + v * 2.2); f.visible = v > .03; if (!f.visible) continue; if (v > .35 && f.r !== 0) { const e9 = f.matrixWorld.elements; G.post.heat({ x: e9[12] + e9[8] * -0, y: e9[13], z: e9[14] }, 2.2 + v * 1.6, v * .8); } f.u.value = Math.min(1, v * 1.25) * (.9 + .1 * g); f.scale.set(.82 + v * .2, .82 + v * .2, Math.max(.05, (.18 + .82 * v) * (.92 + .16 * Math.random())));
  }
};
})();
