// fx.js : particles, ribbons, beam bolts, continuous beams, explosion lights
(() => {
const T = window.THREE, G = window.G, F = G.fx = {};
const MAX = 2600, v = new T.Vector3();
class Pool {
  constructor(add) {
    this.p = []; this.g = new T.InstancedBufferGeometry(); this.g.setAttribute('position', new T.Float32BufferAttribute([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, -1, 0, 1, 1, 0, -1, 1, 0], 3));
    this.a = new Float32Array(MAX * 4); this.c = new Float32Array(MAX * 4); this.k = new Float32Array(MAX * 3);
    for (const [n, a, s] of [['aP', this.a, 4], ['aC', this.c, 4], ['aK', this.k, 3]]) { const b = new T.InstancedBufferAttribute(a, s); b.setUsage(T.DynamicDrawUsage); this.g.setAttribute(n, b); }
    this.m = new T.Mesh(this.g, new T.ShaderMaterial({ transparent: true, depthWrite: false, blending: add ? T.AdditiveBlending : T.NormalBlending, uniforms: { uN: { value: G.noiseTex }, uClear: { value: add ? 0 : 1 }, uK: { value: 1 }, uL: { value: new T.Vector3(.3, .8, .4) } },
      vertexShader: `uniform float uClear;attribute vec4 aP,aC;attribute vec3 aK;varying vec2 vU,vW;varying vec4 vC;varying vec3 vK;void main(){vU=position.xy;vC=aC;vK=aK;float c=cos(aK.x),s=sin(aK.x);vec4 p=modelViewMatrix*vec4(aP.xyz,1.);float S=abs(aP.w); if(S<1.&&uClear<.5&&aK.y<.5) S=min(S,max(.03,-p.z*.016)); vW=mat2(c,s,-s,c)*position.xy; p.xy+=vW*S;float z=-p.z;vC.a*=smoothstep(1.,7.,z);if(aP.w<0.) vC.a*=smoothstep(S*.35+1.,S*.9+9.,z); /* dust off the ground stays thick, the rest thins out in front of the sights */ else if(uClear>.5){vec4 o=modelViewMatrix*vec4(aP.xyz,1.);vC.a*=smoothstep(aP.w*.8+4.,aP.w*1.6+34.,-o.z);float off=length(o.xy)/max(-o.z,.1);vC.a*=mix(mix(mix(.1,.7,smoothstep(26.,80.,-o.z)),1.,smoothstep(.16,.6,off)),1.,smoothstep(170.,420.,-o.z));}gl_Position=projectionMatrix*p;
       /* a puff that meets the ground is not cut by it */ if(aK.y>.5){vec4 q=projectionMatrix*vec4(p.xy,p.z+min(S*.75,z*.5),1.);gl_Position.z=q.z/q.w*gl_Position.w;}}`,
      fragmentShader: `varying vec2 vU,vW;varying vec3 vK;varying vec4 vC;uniform sampler2D uN;uniform float uK,uClear;uniform vec3 uL;void main(){float d=length(vU);if(d>1.)discard;float a;vec3 c=vC.rgb*uK;if(vK.y<.5)a=pow(1.-d,2.4)+.55*exp(-d*d*42.);else if(vK.y<1.5){
       /* rolling gas: the noise is bent by itself, and drifts outward as the puff ages */
       vec2 o=vec2(vK.x*.37,vK.x*.71); float e=vK.z; vec2 q=vU*(.21-.05*e)+o, w=vec2(texture2D(uN,q*.9+.13).r,texture2D(uN,q.yx*.9+.57).r)-.5; q+=w*.10; float n=texture2D(uN,q).r*.55+texture2D(uN,q*2.7-o.yx+e*.04).r*.29+texture2D(uN,q*6.1+w*.2).r*.16; float m=1.-d*d*.92+(n-.5)*2.3;
       if(uClear<.5){ a=smoothstep(.20+e*.60,.60+e*.52,m)*smoothstep(1.,.70,d); float h=clamp(m*.85-e*.72+(n-.5)*.9,0.,1.); /* white heart, orange folds, red skin, soot in the creases */ vec3 t=mix(vec3(.30,.05,.015),vec3(.92,.42,.16),smoothstep(.08,.42,h)); t=mix(t,vec3(1.12,1.0,.86),smoothstep(.45,.95,h)); c*=t*(.35+1.15*h); }
       else{ a=smoothstep(.16+e*.5,.72+e*.42,m)*smoothstep(1.,.66,d); vec2 l=uL.xy; vec2 lt=vec2(dot(l,vec2(cos(vK.x),-sin(vK.x))),dot(l,vec2(sin(vK.x),cos(vK.x)))); float n2=texture2D(uN,q+lt*.030).r*.62+texture2D(uN,q*2.7-o.yx+e*.04+lt*.05).r*.38; float dome=sqrt(max(0.,1.-d*d)); float lit=clamp(.62+dot(vW,l)*.42+dome*uL.z*.30+(n-n2)*3.0,.20,1.9); float thin=1.-smoothstep(.2,.7,a); c*=lit*mix(vec3(.80,.90,1.08),vec3(1.10,1.02,.90),clamp(lit*.8,0.,1.))*(.82+.5*(n-.5)); c+=c*thin*max(-uL.z,0.)*1.6; /* fire still inside the smoke lights its folds */ float ht=(vK.y-1.)*2.2; if(ht>.01) c+=vec3(3.4,1.05,.20)*ht*smoothstep(.45,1.05,m)*pow(1.-e,5.)*(.4+n); }
      }else a=smoothstep(.12,0.,abs(d-.86));gl_FragColor=vec4(c,a*vC.a);}` }));
    this.m.frustumCulled = false; this.m.renderOrder = add ? 6 : 5;
  }
  add(o) { if (this.p.length >= MAX) this.p.shift(); o.t = 0; o.r = o.r ?? Math.random() * 6; this.p.push(o); }
  update(dt) {
    let n = 0; const l = this.p;
    for (let i = 0; i < l.length; i++) {
      const o = l[i]; o.t += dt; if (!(o.t < o.life)) continue; l[n] = o;
      const k = o.t / o.life; if (o.drag) { const e = Math.exp(-o.drag * dt); o.vx *= e; o.vy *= e; o.vz *= e; } o.vy += (o.g || 0) * dt; o.x += o.vx * dt; o.y += o.vy * dt; o.z += o.vz * dt; o.r += (o.w || 0) * dt;
      const s = o.s0 + (o.s1 - o.s0) * (1 - (1 - k) ** 2), a = o.a * (k < .08 ? k / .08 : 1 - (k - .08) / .92) , h = o.cool ? Math.max(.05, 1 - k * o.cool) : 1;
      this.a.set([o.x, o.y, o.z, o.nc ? -s : s], n * 4); this.c.set([o.c[0] * h, o.c[1] * h * (o.cool ? h : 1), o.c[2] * h * (o.cool ? h * h : 1), a], n * 4); this.k.set([o.r, (o.k || 0) + (o.hot || 0), k], n * 3); n++;
    }
    l.length = n; this.g.instanceCount = n; for (const k of ['aP', 'aC', 'aK']) { const b = this.g.attributes[k]; b.clearUpdateRanges(); b.addUpdateRange(0, n * b.itemSize); b.needsUpdate = true; }
  }
}
const R = (a, b) => a + Math.random() * (b - a);

/* ribbons: camera-facing trails for darts, missiles, thrusters */
const RN = 56, RP = 26;
F.ribbon = (color, width, life = .7) => { const r = F.ribs.find(r => !r.on && !r.pts.length); if (!r) return null; Object.assign(r, { on: true, color, width, life, pts: [] }); return r; };
function ribbons(dt, cam) {
  let n = 0; const P = F.rp, C = F.rc;
  for (const r of F.ribs) {
    for (const p of r.pts) p.t += dt; while (r.pts.length && r.pts[r.pts.length - 1].t > r.life) r.pts.pop();
    const l = r.pts; let px, py, pz, pa;
    for (let i = 0; i < l.length; i++) {
      const a = l[Math.max(0, i - 1)], b = l[Math.min(l.length - 1, i + 1)], p = l[i]; let dx = b.x - a.x, dy = b.y - a.y, dz = b.z - a.z; const ex = cam.x - p.x, ey = cam.y - p.y, ez = cam.z - p.z;
      let sx = dy * ez - dz * ey, sy = dz * ex - dx * ez, sz = dx * ey - dy * ex; const w = r.width * (1 - p.t / r.life * .75) / (Math.hypot(sx, sy, sz) || 1); sx *= w; sy *= w; sz *= w; const al = (1 - p.t / r.life) ** 1.5;
      if (i) { P.set([px[0], px[1], px[2], py[0], py[1], py[2], p.x + sx, p.y + sy, p.z + sz, py[0], py[1], py[2], p.x - sx, p.y - sy, p.z - sz, p.x + sx, p.y + sy, p.z + sz], n * 18); const c = r.color; for (let k = 0; k < 6; k++) { const q = k === 0 || k === 1 || k === 3 ? pa : al; C.set([c[0] * q, c[1] * q, c[2] * q], n * 18 + k * 3); } n++; }
      px = [p.x + sx, p.y + sy, p.z + sz]; py = [p.x - sx, p.y - sy, p.z - sz]; pa = al;
    }
  }
  F.rg.setDrawRange(0, n * 6); F.rg.attributes.position.needsUpdate = F.rg.attributes.color.needsUpdate = true;
}
F.feed = (r, p) => { if (!r) return; const h = r.pts[0]; if (h && (h.x - p.x) ** 2 + (h.y - p.y) ** 2 + (h.z - p.z) ** 2 < 4) return; r.pts.unshift({ x: p.x, y: p.y, z: p.z, t: 0 }); if (r.pts.length > RP) r.pts.pop(); };
F.drop = r => { if (r) r.on = false; };

/* light round a line: a strip along it, turned to the eye, brightest on the axis, with a slow shiver running down it */
F.hs = []; F.halo = inst => { const m = new T.ShaderMaterial({ transparent: true, depthWrite: false, side: T.DoubleSide, blending: T.AdditiveBlending, uniforms: { uT: { value: 0 }, uN: { value: G.noiseTex }, uC: { value: new T.Color() }, uA: { value: 1 } },
  vertexShader: `varying vec2 v; varying vec3 c; varying float L; uniform vec3 uC; void main(){ mat4 M=modelMatrix; ${inst ? 'M=M*instanceMatrix; c=instanceColor;' : 'c=uC;'} vec3 o=(M*vec4(0.,0.,position.y${inst ? '' : '+.5'},1.)).xyz, d=M[2].xyz; float r=length(M[0].xyz); L=length(d)/max(r,.01)+2.4; vec3 s=cross(normalize(d),cameraPosition-o); s=normalize(s+1e-5); v=vec2(position.x*.5,position.y+.5); /* the strip runs a little past both ends */ o+=normalize(d)*position.y*r*2.4; gl_Position=projectionMatrix*viewMatrix*vec4(o+s*position.x*r,1.); }`,
  fragmentShader: `varying vec2 v; varying vec3 c; varying float L; uniform float uT,uA; uniform sampler2D uN; void main(){ float x=abs(v.x)*2., e=min(v.y,1.-v.y)*L; x=length(vec2(x,max(0.,1.2-e)/1.2)); if(x>1.) discard; float n=texture2D(uN,vec2(v.y*L*.018-uT*1.7,v.x*.12+.3)).r; float g=pow(1.-x,2.2)*(.55+.9*n)+exp(-x*x*38.)*1.1; gl_FragColor=vec4(c*g*.55*uA,1.); }` }); F.hs.push(m); return m; };
F.init = scene => {
  F.fire = new Pool(true); F.smoke = new Pool(false); scene.add(F.fire.m, F.smoke.m);
  F.ribs = Array.from({ length: RN }, () => ({ on: false, pts: [] })); F.rp = new Float32Array(RN * RP * 18); F.rc = new Float32Array(RN * RP * 18); F.rg = new T.BufferGeometry(); F.rg.setAttribute('position', new T.BufferAttribute(F.rp, 3)); F.rg.setAttribute('color', new T.BufferAttribute(F.rc, 3));
  const rm = new T.Mesh(F.rg, new T.MeshBasicMaterial({ vertexColors: true, blending: T.AdditiveBlending, transparent: true, depthWrite: false, side: T.DoubleSide, fog: false })); rm.frustumCulled = false; scene.add(rm);
  F.bolt = new T.InstancedMesh(new T.CylinderGeometry(1, 1, 1, 7).rotateX(Math.PI / 2), new T.MeshBasicMaterial({ color: 0xffffff, fog: false }), 240); F.bolt.frustumCulled = false; F.bolt.count = 0; F.bolt.setColorAt(0, new T.Color()); scene.add(F.bolt); F.glow = new T.InstancedMesh(new T.PlaneGeometry(2, 1), F.halo(true), 240); F.glow.frustumCulled = false; F.glow.count = 0; F.glow.setColorAt(0, new T.Color()); scene.add(F.glow);
  F.lights = Array.from({ length: 5 }, () => { const l = new T.PointLight(0xffaa66, 0, 190, 1.5); l.userData.k = 0; scene.add(l); return l; });
  F.beams = Array.from({ length: 6 }, () => { const g = new T.Group(), c = new T.CylinderGeometry(1, 1, 1, 14, 1, true).rotateX(Math.PI / 2).translate(0, 0, .5); const mk = (o, s) => { const m = new T.Mesh(c, new T.MeshBasicMaterial({ blending: T.AdditiveBlending, transparent: true, depthWrite: false, side: T.DoubleSide, fog: false, opacity: o })); m.scale.set(s, s, 1); m.frustumCulled = false; g.add(m); return m; }; g.core = mk(1, .35); g.halo = new T.Mesh(new T.PlaneGeometry(2, 1), F.halo(false)); g.halo.scale.set(2.6, 2.6, 1); g.halo.frustumCulled = false; g.add(g.halo); g.visible = false; scene.add(g); return g; });
};
F.light = (p, c, power, decay = 6) => { let l = F.lights.reduce((a, b) => b.intensity < a.intensity ? b : a); l.position.set(p.x, p.y, p.z); l.color.set(c); l.intensity = power; l.userData.k = decay; };
F.sparks = (p, n = 10, c = [5, 2.6, .9], sp = 26) => { for (let i = 0; i < n; i++) F.fire.add({ x: p.x, y: p.y, z: p.z, vx: R(-sp, sp), vy: R(-sp * .4, sp), vz: R(-sp, sp), g: -26, drag: .8, life: R(.3, 1.1), s0: .35, s1: .08, a: 1, c, cool: .6 }); };
/* v: speed of whatever the flash sits on, so that it stays at the muzzle of a machine on the move */
F.flash = (p, s, c = [6, 4, 2.4], life = .1, v = null) => F.fire.add({ x: p.x, y: p.y, z: p.z, vx: v ? v.x : 0, vy: v ? v.y : 0, vz: v ? v.z : 0, drag: 0, life, s0: s * .7, s1: s, a: 1, c });
/* smoke is lit by the hour of the day */
F.light0 = k => { F.smoke.m.material.uniforms.uK.value = k; };
F.dust = (x, y, z, s = 8, c = [.10, .095, .09]) => F.smoke.add({ x, y, z, vx: R(-7, 7), vy: R(1, 7), vz: R(-7, 7), drag: .7, life: R(2, 4.5), s0: s * .4, s1: s * 1.6, a: .34, c, k: 1, w: R(-.3, .3) });
F.ring = (x, y, z, vx, vz, wet) => (wet ? F.fire : F.smoke).add({ x, y, z, vx, vy: R(1, 5), vz, drag: 1.7, life: R(1, 2.1), s0: 2, s1: R(6, 10), a: wet ? .16 : .42, c: wet ? [.3, .4, .45] : [.085, .08, .075], k: 1, w: R(-.4, .4) });
F.spray = (x, y, z, s = 5) => F.fire.add({ x, y, z, vx: R(-9, 9), vy: R(8, 22), vz: R(-9, 9), g: -22, drag: .5, life: R(.6, 1.3), s0: s * .4, s1: s * 1.5, a: .11 * (1 + 1.6 * G.world.day), c: [.2, .24, .25], k: 1 });
F.boom = (p, s = 1, tint) => {
  const h = tint || [5, 2.3, .7], P = (o, S2 = F.fire) => S2.add({ x: p.x + R(-1.6, 1.6) * s, y: p.y + R(-1.6, 1.6) * s, z: p.z + R(-1.6, 1.6) * s, ...o }), v = k => ({ vx: R(-k, k) * s, vy: R(-k * .6, k) * s, vz: R(-k, k) * s }); F.flash(p, 11 * s, [5, 3.6, 2.2], .1);
  // a hot heart, then rolling fire that darkens as it opens
  for (let i = 0; i < 6 + 4 * s; i++) P({ ...v(11), drag: 4, life: R(.22, .5), s0: 2.2 * s, s1: R(4, 6) * s, a: .85, c: [h[0] * 1.2, h[1] * 1.5, h[2] * 1.8], cool: 1.2, k: 1, w: R(-2, 2) });
  for (let i = 0; i < 18 + 13 * s; i++) P({ ...v(30), drag: 3.2, life: R(.55, 1.6), s0: 1.2 * s, s1: R(3.6, 9) * s, a: .72, c: h, cool: 1.35, k: 1, w: R(-1.4, 1.4) });
  for (let i = 0; i < 9 + 8 * s; i++) P({ x: p.x + R(-4, 4) * s, y: p.y + R(-2, 4) * s, z: p.z + R(-4, 4) * s, vx: R(-11, 11) * s, vy: R(3, 15) * s, vz: R(-11, 11) * s, drag: 1.3, life: R(2.4, 6), s0: 3 * s, s1: R(9, 19) * s, a: .5, c: Math.random() < .6 ? [.040, .037, .036] : [.085, .066, .052], k: 1, hot: R(.15, .45), w: R(-.35, .35) }, F.smoke);
  // burning pieces thrown clear, each pulling its own smoke
  if (s > .4) for (let i = 0; i < 3 + 5 * s && F.bits.length < 48; i++) F.bits.push({ x: p.x, y: p.y, z: p.z, vx: R(-42, 42) * s ** .5, vy: R(2, 46) * s ** .5, vz: R(-42, 42) * s ** .5, t: R(.7, 1.7), e: 0, s: R(.5, 1) * Math.min(1.5, s ** .5) });
  F.fire.add({ x: p.x, y: p.y, z: p.z, vx: 0, vy: 0, vz: 0, life: .26, s0: 3 * s, s1: 24 * s, a: .045, c: [1.6, 1.3, 1.1], k: 2 }); F.sparks(p, 26 * s | 0, [6, 3, 1], 56 * s); for (let i = 0; i < 10 * s; i++) F.fire.add({ x: p.x + R(-5, 5) * s, y: p.y + R(-2, 6) * s, z: p.z + R(-5, 5) * s, vx: R(-9, 9), vy: R(3, 14), vz: R(-9, 9), g: -1.2, drag: .9, life: R(1.4, 3.6), s0: .16, s1: .05, a: 1, c: [5, 1.9, .5], cool: .7 }); F.light(p, 0xff9a50, 3400 * s, 3.6);
};
F.bits = []; const bits = dt => { const air = G.orbit.on ? 0 : 1; for (let i = F.bits.length - 1; i >= 0; i--) { const b = F.bits[i]; if ((b.t -= dt) < 0) { F.bits.splice(i, 1); continue; } b.vy -= 30 * air * dt; const k = Math.exp(-.5 * air * dt); b.vx *= k; b.vz *= k; b.x += b.vx * dt; b.y += b.vy * dt; b.z += b.vz * dt; if ((b.e -= dt) < 0) { b.e = .028; F.fire.add({ x: b.x, y: b.y, z: b.z, vx: 0, vy: 0, vz: 0, life: .2, s0: 1.1 * b.s, s1: .3, a: .9, c: [5, 2.3, .8], cool: 1 }); F.smoke.add({ x: b.x, y: b.y, z: b.z, vx: R(-1, 1), vy: R(0, 2), vz: R(-1, 1), drag: 1, life: R(.9, 1.7), s0: .6 * b.s, s1: 2.4 * b.s, a: .38, c: [.06, .055, .052], k: 1, w: R(-.5, .5) }); } } };
/* the motor of a missile: a hard flame and a pale line of smoke */
F.motor = (o, p, v, dt, c = [5, 3, 1.4]) => { const l = v.length() || 1, x = v.x / l, y = v.y / l, z = v.z / l; F.fire.add({ x: p.x - x * 1.9, y: p.y - y * 1.9, z: p.z - z * 1.9, vx: v.x * .6, vy: v.y * .6, vz: v.z * .6, life: .05, s0: 1.15, s1: .5, a: 1, c }); o.trl = (o.trl || 0) + l * dt; let n = 0; while (o.trl > 2.6 && n++ < 4) { o.trl -= 2.6; F.smoke.add({ x: p.x - x * (2.6 + o.trl), y: p.y - y * (2.6 + o.trl), z: p.z - z * (2.6 + o.trl), vx: R(-1, 1), vy: R(-.6, 1), vz: R(-1, 1), drag: 1, life: R(.8, 1.3), s0: .85, s1: R(1.6, 2.3), a: .4, c: [.46, .46, .47], k: 1, w: R(-.6, .6) }); } };
F.collapse = b => { for (let i = 0; i < 46; i++) F.dust(b.x + R(-.7, .7) * b.w, R(0, b.top * .5), b.z + R(-.7, .7) * b.d, R(9, 20), [.12, .11, .1]); F.light({ x: b.x, y: b.top * .4, z: b.z }, 0x88bbff, 2600, 3); F.sparks({ x: b.x, y: b.top * .6, z: b.z }, 40, [2, 4, 6], 40); };
// continuous beam for one frame-set: slot index, from, to, radius, colour, opacity
F.beam = (i, a, b, r, c, o = 1) => { const m = F.beams[i]; m.visible = true; m.ttl = .05; m.position.copy(a); m.lookAt(b); m.scale.set(r, r, a.distanceTo(b)); m.core.material.color.setRGB(c[0] * .6 + 3 * o, c[1] * .6 + 3 * o, c[2] * .6 + 3 * o); m.halo.material.uniforms.uC.value.setRGB(...c); m.core.material.opacity = o; m.halo.material.uniforms.uA.value = o * 1.3; };
const M = new T.Matrix4(), Qn = new T.Quaternion(), S = new T.Vector3(), Z = new T.Vector3(0, 0, 1), col = new T.Color();
F.update = (dt, cam) => {
  F.smoke.m.material.uniforms.uL.value.copy(G.world.sunAt).normalize().transformDirection(cam.matrixWorldInverse);
  for (const m of F.hs) m.uniforms.uT.value = G.time % 100; F.fire.update(dt); F.smoke.update(dt); wreck(dt); bits(dt); ribbons(dt, cam.position);
  for (const l of F.lights) l.intensity = l.intensity < 1 ? 0 : l.intensity * Math.exp(-l.userData.k * dt);
  for (const b of F.beams) if (b.visible && (b.ttl -= dt) < 0) b.visible = false;
  let n = 0; const CAMP = G.camera.position; for (const s of G.shots) { if (n >= 240) break; v.copy(s.v).normalize(); Qn.setFromUnitVectors(Z, v); /* a round that passes the eye stays a streak and never fills the screen */ S.copy(CAMP).sub(s.p); const al = Math.max(-s.len / 2, Math.min(s.len / 2, S.dot(v))), nr = Math.min(1, S.addScaledVector(v, -al).length() * .035 / s.w); M.compose(s.p, Qn, S.set(s.w * nr, s.w * nr, s.len)); F.bolt.setMatrixAt(n, M); F.bolt.setColorAt(n, col.setRGB(...s.c)); const g = (s.pd ? 3 : 6.5) * nr; M.compose(s.p, Qn, S.set(s.w * g, s.w * g, s.len * 1.12)); F.glow.setMatrixAt(n, M); F.glow.setColorAt(n, col); n++; }
  const nb = n; // a beam leaves its path burning for a moment
  for (const s of G.shots) if (!s.pd && !s.kind || s.kind === 'beam') { if (!s.wk) F.wakes.push(s.wk = { a: s.p.clone(), b: new T.Vector3(), c: s.c, w: s.w, t: 0 }); s.wk.b.copy(s.p); s.wk.t = 0; }
  for (let i = F.wakes.length - 1; i >= 0; i--) { const w = F.wakes[i]; if ((w.t += dt) > .22) { F.wakes.splice(i, 1); continue; } v.copy(w.b).sub(w.a); let l = v.length(); if (l < 1 || n >= 240) continue; v.divideScalar(l); const m = Math.min(l, 260), k = 1 - w.t / .22; S.copy(w.b).addScaledVector(v, -m / 2); Qn.setFromUnitVectors(Z, v); const cd = Math.max(.06, Math.min(1, S.distanceTo(CAMP) / m)); p1.copy(S); M.compose(p1, Qn, S.set(w.w * 2.2 * k * cd, w.w * 2.2 * k * cd, m)); F.glow.setMatrixAt(n, M); F.glow.setColorAt(n, col.setRGB(w.c[0] * 1.5 * k, w.c[1] * 1.5 * k, w.c[2] * 1.5 * k)); n++; }
  F.glow.count = n; F.glow.instanceMatrix.needsUpdate = true; F.glow.instanceColor.needsUpdate = true;
  F.bolt.count = nb; F.bolt.instanceMatrix.needsUpdate = true; F.bolt.instanceColor.needsUpdate = true;
};
// limbs and wreckage
F.wakes = []; const p1 = new T.Vector3(); F.debris = []; F.shed = (o, v) => { G.scene.attach(o); F.debris.push({ o, v: v.clone().add(new T.Vector3(R(-16, 16), R(2, 24), R(-16, 16))), w: new T.Vector3(R(-4, 4), R(-4, 4), R(-4, 4)), t: R(3, 5) }); };
const wreck = dt => { for (let i = F.debris.length - 1; i >= 0; i--) { const d = F.debris[i]; d.t -= dt; d.v.y -= (G.orbit.on ? 0 : 24) * dt; d.o.position.addScaledVector(d.v, dt); d.o.rotation.x += d.w.x * dt; d.o.rotation.y += d.w.y * dt; d.o.rotation.z += d.w.z * dt; const f = G.world.floor(d.o.position.x, d.o.position.z, d.o.position.y) + .8; if (d.o.position.y < f) { d.o.position.y = f; if (d.v.y < -14) { F.dust(d.o.position.x, f, d.o.position.z, 4); G.audio.play('clang', { pos: d.o.position, gain: .5, rate: .6 }); } d.v.multiplyScalar(.35); d.v.y = Math.abs(d.v.y) * .5; d.w.multiplyScalar(.4); } if (d.t > 1.5 && Math.random() < dt * 9) F.dust(d.o.position.x, d.o.position.y, d.o.position.z, 2.4, [.05, .045, .04]); if (d.t < 0) { G.scene.remove(d.o); F.debris.splice(i, 1); } } };
F.clear = () => { F.debris.forEach(d => G.scene.remove(d.o)); F.debris.length = F.bits.length = F.wakes.length = 0; F.fire.p.length = F.smoke.p.length = 0; F.ribs.forEach(r => { r.on = false; r.pts.length = 0; }); };
})();
