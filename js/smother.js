// smother.js : the camera is a thing in the world, and dust closes over it. Whoever goes through a wall or a roof, or stands too near when something comes down, sees nothing but lit dust for a moment,
// with grit driving past the lens, and then the street comes back out of it. The clouds themselves fade before they touch the lens; this is what it is like inside one
(() => {
const T = window.THREE, G = window.G, X = G.post, F = G.fx, K = G.korea, S = G.smother = { k: 0, want: 0, force: null }, v = new T.Vector3(), c0 = new T.Color(.17, .16, .15), c1 = new T.Color(), R = (a, b) => a + Math.random() * (b - a);
const U = X.U; U.uSm = { value: new T.Vector4() }; U.uSmC = { value: new T.Color() }; U.tSm = { value: G.noiseTex };
X.HEAD += 'uniform vec4 uSm;uniform vec3 uSmC;uniform sampler2D tSm;';
/* uSm: how thick, how fast it thickens with distance, run of the clock, turn. Three sheets of it come at the lens one after another, so it streams past and never stands like a pane */
X.SHADE += `if(uSm.x>.004){ float sz=uAO>.5?min(texture2D(tAO,vU+o).g,300.):45.; vec2 sq=(vU-.5)*vec2(uA,1.); float cs=cos(uSm.w),sn=sin(uSm.w); sq=mat2(cs,sn,-sn,cs)*sq; float sn0=0.,sw=0.;
   for(int i=0;i<3;i++){ float f=fract(uSm.z+float(i)/3.),w=sin(f*3.1416); w*=w; vec2 e=sq*mix(.62,.16,f)+vec2(.37,.61)*(float(i)+floor(uSm.z+float(i)/3.)*3.); float a=texture2D(tSm,e).r*.62+texture2D(tSm,e*2.7+.3).r*.38; sn0+=a*w; sw+=w; }
   sn0=smoothstep(.22,.78,sn0/sw); float sk=1.-exp(-uSm.x*(.30+1.5*sn0)*(.45+sz*uSm.y)); vec3 sc=uSmC*(.62+.75*sn0)*(1.+.28*(vU.y-.4)); col=mix(col,sc,clamp(sk,0.,.985)); }`;

/* grit: small lumps that go by close to the lens. They belong to the same air, so they run only while it is thick */
const N = 70, P = []; let gm = null; const M = new T.Matrix4(), q = new T.Quaternion(), e = new T.Euler(), s3 = new T.Vector3(), last = new T.Vector3(), cv = new T.Vector3();
const grit = (dt, cam, sc) => { const k = S.k; if (!gm) { if (k < .15 || !sc) return; gm = new T.InstancedMesh(new T.TetrahedronGeometry(1, 0), new T.MeshLambertMaterial({ color: 0x8d8880 }), N); gm.frustumCulled = false; gm.castShadow = false; for (let i = 0; i < N; i++) P.push({ t: 0, p: new T.Vector3(), v: new T.Vector3() }); sc.add(gm); }
  if (k < .08) { if (gm.visible) { gm.visible = false; for (const g of P) g.t = 0; } return; } gm.visible = true; cv.copy(cam.position).sub(last).divideScalar(Math.max(dt, .004)).clampLength(0, 60);
  P.forEach((g, i) => { if ((g.t -= dt) < 0) { if (i / N > k * 1.2) { M.makeScale(0, 0, 0); gm.setMatrixAt(i, M); return; } g.t = R(.5, 1.5); g.s = Math.random() ** 3 * .11 + .012; g.w = R(3, 14); g.a = R(0, 6); v.set(R(-7, 7), R(-3, 5), -R(4, 15)).applyQuaternion(cam.quaternion); g.p.copy(cam.position).add(v).addScaledVector(cv, .25); g.v.set(R(-7, 7), R(-2, 5), R(-7, 7)); }
    g.v.y -= 9.8 * dt; g.p.addScaledVector(g.v, dt); g.a += g.w * dt; M.compose(g.p, q.setFromEuler(e.set(g.a, g.a * .7, i)), s3.set(g.s, g.s * .6, g.s * 1.3)); gm.setMatrixAt(i, M); }); gm.instanceMatrix.needsUpdate = true; };

/* how deep the lens is in any of it */
let hold = 0, vy = 0, was = true, sheet = 0, run = 0; c1.copy(c0);
S.hit = (k, c) => { hold = Math.max(hold, k); if (c) c1.setRGB(...c); };
const read = (dt, cam) => { const pl = G.player, B = G.brk, in_ = B && G.time - (B.inT || -9) < .14; if (in_) { hold = Math.max(hold, G.view === 'cockpit' ? .62 : .5); c1.lerp(c0, .2); if ((sheet -= dt) < 0) { sheet = .16; B.paper?.(pl.pos.x, pl.pos.y + R(-5, 6), pl.pos.z, 3, 5, { x: pl.vel.x * .12, z: pl.vel.z * .12 }); } }
  if (!pl.landed) vy = pl.vel.y; else if (!was && vy < -16) { const k = Math.min(1, (-vy - 14) / 40); let c = [.17, .16, .15]; try { c = G.impact.kind(pl.pos.x + K.ox, pl.pos.z + K.oz).dust; } catch (x) {} const near = Math.max(0, 1 - Math.max(0, cam.position.distanceTo(pl.pos) - 14) / 50); S.hit((.12 + .8 * k) * near, c); } was = pl.landed;
  if (B && B.deepT > G.time) hold = Math.max(hold, .85);
  let d = 0; for (const o of F.gasses) { if (o.k !== 1 && o.k !== 2) continue; const r = (o.s || 0) * (.45 + .55 * Math.min(1, o.t / o.life * 3)); if (r < 4) continue; v.set(o.x, o.y + r * .6, o.z); const q = cam.position.distanceTo(v) / r; if (q < 1.05) { const u = o.t / o.life, a = o.a * (1 - q * q * .9) * Math.min(1, o.t * 3) * (1 - u) ** .7; if (a > d) { d = a; if (o.c) c1.lerp(s3c.setRGB(...o.c), .15); } } } return Math.min(.8, d * .75); }, s3c = new T.Color();
const go = X.run; X.run = (dt, cam, hang) => { go(dt, cam, hang); S.step(dt, cam, hang); }; S.step = (dt, cam, hang) => { const on = !hang && G.sim && K?.on && !G.orbit.on && G.state !== 'hangar'; let w = on ? read(dt, cam) : 0; hold = on ? Math.max(0, hold - dt * (.16 + hold * .75)) : 0; w = Math.max(w, hold); if (S.force !== null) w = S.force; S.want = w; S.k = on ? G.damp(S.k, w, w > S.k ? 13 : 2.2, dt) : 0; if (S.k < .004) S.k = 0;
  const k = S.k; U.uSm.value.set(k * k * 2.6 + k * .5, .030 + .05 * k, run = (run + dt * (.42 + .5 * k)) % 1000, .35); if (k) { const L = F.smoke?.m?.material.uniforms.uK?.value ?? 1; U.uSmC.value.copy(c1).multiplyScalar(L * .82); U.tSm.value = G.noiseTex; } grit(dt, cam, G.world.scene); last.copy(cam.position); };
})();
