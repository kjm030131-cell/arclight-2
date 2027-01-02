// world.js : Port Meridian, a fictional northern harbour drowned to its first floors. Flooded grid, red sandstone, mangrove, wet-season storm
(() => {
const T = window.THREE, G = window.G;
const P = 88, HALF = 5, RIVER = 2, RX = RIVER * P;            // block pitch, playable half-extent, river column
const W = G.world = { P, HALF, bx: 1120, z0: -1020, z1: 1500, buildings: [], blocks: new Map(), cars: [], u: {
  uTime: { value: 0 }, uCells: { value: null }, uFlash: { value: 0 }, uRefl: { value: null }, uReflM: { value: new T.Matrix4() }, uReflOn: { value: 1 }, uNoise: { value: null }, uAlert: { value: 0 }, uDay: { value: 0 }, uLit: { value: 1 }, uSq: { value: 0 }, uWet: { value: 1 }, uSunD: { value: new T.Vector3(0, 1, 0) }, uSunC: { value: new T.Color() }, uZen: { value: new T.Color() }, uHor: { value: new T.Color() }, uHorB: { value: new T.Color() } } };

const bridgeAt = z => { const j = Math.floor(z / P); return (j + 50) % 2 === 0 && Math.abs(z - (j + .5) * P) < 14; };
W.level = 1.6;                                              // flood level over the old streets
const cliffAt = (i, j) => i !== RIVER && (i < -7 || i > 8 || j < -8), marshAt = (i, j) => i !== RIVER && !cliffAt(i, j) && j < 5 && (i === -7 || i === 8 || j === -8 || (i === 7 && j > 1));
const rocks = [], trees = [];
W.inRiver = (x, z) => (Math.abs(x - RX) < 30 && !bridgeAt(z)) || z > P * 5.5;
W.ground = (x, z) => W.inRiver(x, z) ? -7 : 0;
const key = (i, j) => i * 100 + j;
W.blockList = (x, z) => W.blocks.get(key(Math.round(x / P), Math.round(z / P)));
W.at = (x, z, pad = 0) => { const l = W.blockList(x, z); if (l) for (const b of l) if (b.alive && Math.abs(x - b.x) < b.w / 2 + pad && Math.abs(z - b.z) < b.d / 2 + pad) return b; return null; };
// surface height below a body whose feet are at y. A small pad lets a foot hang over the parapet
W.floor = (x, z, y) => { let f = W.ground(x, z); const l = W.blockList(x, z); if (l) for (const b of l) if (b.alive && b.top <= y + 2.6 && b.top > f && Math.abs(x - b.x) < b.w / 2 + 1.4 && Math.abs(z - b.z) < b.d / 2 + 1.4) f = b.top; return f; };
// keep a body of radius r outside every wall it is not standing on. Returns the hardest contact
const shut = (p, x, z, feet) => { const b = W.at(p.x + x, p.z + z); return !!b && p.y - feet <= b.top - 2.6; };
W.collide = (p, v, r, feet, dt) => {
  let out = null; const l = W.blockList(p.x, p.z); if (!l) return null;
  for (const b of l) {
    if (!b.alive || p.y - feet > b.top - 2.6) continue; const dx = p.x - b.x, dz = p.z - b.z, px = b.w / 2 + r - Math.abs(dx), pz = b.d / 2 + r - Math.abs(dz); if (px <= 0 || pz <= 0) continue;
    let x = px < pz;
    // deep inside: the near way out may lead straight into the next block, which throws the body back on the next step. Take the other way, or climb out over the top
    if (Math.min(px, pz) > 1.6) { const sx = (Math.sign(dx) || 1) * px, sz = (Math.sign(dz) || 1) * pz; if (shut(p, x ? sx : 0, x ? 0 : sz, feet)) { if (Math.max(px, pz) > 9 || shut(p, x ? 0 : sx, x ? sz : 0, feet)) { p.y = Math.min(b.top + feet, p.y + 40 * dt); if (v.y < 0) v.y = 0; continue; } x = !x; } }
    const n = new T.Vector3(x ? Math.sign(dx) || 1 : 0, 0, x ? 0 : Math.sign(dz) || 1), pen = x ? px : pz, vn = -(v.x * n.x + v.z * n.z); p.addScaledVector(n, pen > 1.6 ? pen - 1.6 + Math.min(1.6, 24 * dt) : Math.min(pen, 24 * dt)); if (vn > 0) v.addScaledVector(n, vn * 1.08); if (!out || vn > out.v) out = { b, n, v: Math.max(0, vn) };
  }
  return out;
};
// first obstruction on a segment: {t, b|ground}
W.ray = (o, d, max, step = 3) => {
  for (let t = 0; t < max; t += step) {
    const x = o.x + d.x * t, y = o.y + d.y * t, z = o.z + d.z * t;
    if (y < W.ground(x, z)) return { t: Math.max(0, d.y < -1e-4 ? (W.ground(x, z) - o.y) / d.y : t), ground: true };
    if (y > 190) { if (d.y > 0) return null; continue; }
    const b = W.at(x, z); if (b && y < b.top) return { t: Math.max(0, t - step * .5), b };
  }
  return null;
};
W.los = (a, b) => { const d = b.clone().sub(a), l = d.length(); const h = W.ray(a, d.divideScalar(l), l - 4, 5); return !h; };

/* ---------- layout ---------- */
const inst = [];           // building box instances {x,y,z,w,h,d,seed,style,b}
function layout() {
  const r = G.rng(20461);
  for (let i = -13; i <= 13; i++) for (let j = -12; j <= 5; j++) {
    if (i === RIVER) continue;
    const play = !cliffAt(i, j) && !marshAt(i, j), list = []; W.blocks.set(key(i, j), list);
    if (j === 5) continue;                                     // quay
    if (play && ((i === 0 && j === 2) || (i === -3 && j === -2) || (i === 4 && j === 0) || (i === -5 && j === 2) || (i === 1 && j === -5))) continue;   // plazas
    const cx = i * P, cz = j * P; if (cliffAt(i, j)) { const e = Math.max(-7 - i, i - 8, -8 - j), h = 26 + e * 15 + r() * 26; rocks.push({ x: cx, z: cz, h, v: r() * 3 | 0, r: (r() * 4 | 0) * Math.PI / 2 }); list.push({ x: cx, z: cz, w: 87, d: 87, top: h * .97, hp: 1e9, alive: true, inst: [], props: [], signs: [], crate: true, rock: true }); continue; }
    if (marshAt(i, j)) { for (let q = 0; q < 17; q++) trees.push({ x: cx + (r() - .5) * 86, y: .4, z: cz + (r() - .5) * 86, r: r() * 6, sx: .8 + r() * .7, sy: .7 + r() * .7, sz: .8 + r() * .7 }); continue; }
    const core = Math.exp(-((i + 1) ** 2 + (j + 1.5) ** 2) / 14);
    const lot = (x, z, w, d, n) => {
      if (n > 0 && Math.max(w, d) > 30 && r() > .13) { const k = .36 + r() * .28; if (w > d) { lot(x - w / 2 + w * k / 2, z, w * k, d, n - 1); lot(x + w * k / 2, z, w * (1 - k), d, n - 1); } else { lot(x, z - d / 2 + d * k / 2, w, d * k, n - 1); lot(x, z + d * k / 2, w, d * (1 - k), n - 1); } return; }
      if (play && r() < .07) return;
      const bw = w - 3 - r() * 2, bd = d - 3 - r() * 2; let h = 9 + r() * 20 + core * (22 + r() * 95) * (r() < .75 ? 1 : .3);
      if (Math.hypot(i, j) > 5.5) h *= .62; if (!play) h = 18 + r() * 40;
      h = Math.round(h / 3.4) * 3.4;
      const b = { x, z, w: bw, d: bd, top: h, hp: 160 + bw * bd * .5 + h * 3, alive: true, inst: [], props: [], signs: [], play }; list.push(b); W.buildings.push(b);
      const seed = r(), style = r() * 4 | 0;
      b.inst.push(inst.push({ x, y: 0, z, w: bw, h, d: bd, seed, style, b }) - 1);
      if (h > 48 && r() < .6) { const k = .55 + r() * .25, h2 = Math.round(h * (.12 + r() * .2) / 3.4) * 3.4; b.inst.push(inst.push({ x, y: h, z, w: bw * k, h: h2, d: bd * k, seed, style, b }) - 1); b.crown = h2; }
    };
    lot(cx, cz, 58, 58, 3);
  }
}

/* ---------- building material: every window is computed, none is a texture ---------- */
function buildings() {
  const geo = new T.BoxGeometry(1, 1, 1); geo.translate(0, .5, 0);
  const n = inst.length, a = new Float32Array(n * 4), mat = new T.MeshStandardMaterial({ color: 0xffffff, roughness: .85, metalness: .05 });
  inst.forEach((o, i) => { a[i * 4] = o.w; a[i * 4 + 1] = o.h; a[i * 4 + 2] = o.d; a[i * 4 + 3] = o.seed + o.style; });
  geo.setAttribute('aDim', new T.InstancedBufferAttribute(a, 4));
  mat.onBeforeCompile = s => {
    Object.assign(s.uniforms, W.u);
    s.vertexShader = s.vertexShader.replace('#include <common>', `#include <common>
      attribute vec4 aDim; varying vec3 vL; varying vec3 vN0; varying vec4 vDim; varying vec3 vW; varying vec2 vCell;`)
      .replace('#include <begin_vertex>', `#include <begin_vertex>
      vL=position*aDim.xyz; vN0=normal; vDim=aDim; vW=(modelMatrix*instanceMatrix*vec4(position,1.)).xyz; vCell=(floor(instanceMatrix[3].xz/88.+.5)+16.5)/32.;`);
    s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>
      varying vec3 vL; varying vec3 vN0; varying vec4 vDim; varying vec3 vW; varying vec2 vCell;
      uniform float uTime,uFlash,uDay,uLit; uniform vec3 uZen,uHor; uniform sampler2D uCells,uNoise;
      float h1(vec3 p){p=fract(p*vec3(.1031,.1030,.0973));p+=dot(p,p.yxz+33.33);return fract((p.x+p.y)*p.z);}
      vec3 gEm; float gRough;`)
      .replace('#include <color_fragment>', `
      float style=floor(vDim.w), sd=fract(vDim.w); gEm=vec3(0.); gRough=.9;
      vec3 wall=mix(vec3(.17,.18,.19),vec3(.30,.27,.24),fract(sd*7.3)); if(sd>.7) wall=vec3(.12,.15,.17); if(sd<.12) wall=vec3(.30,.17,.13);
      float grime=texture2D(uNoise,vec2(vW.x+vW.z,vW.y*.35)*.021).r; wall*=.55+.75*grime;
      float power=texture2D(uCells,vCell).r;
      if(abs(vN0.y)<.5){
        float along=abs(vN0.x)>.5?vL.z:vL.x, wide=abs(vN0.x)>.5?vDim.z:vDim.x;
        float bay=style<.5?2.6:style<1.5?4.2:style<2.5?1.9:3.4, fl=3.4;
        float cols=max(1.,floor(wide/bay)); vec2 g=vec2((along/wide+.5)*cols,vL.y/fl), id=floor(g), f=fract(g);
        vec2 fw=fwidth(g); float far=smoothstep(.35,1.1,max(fw.x,fw.y));
        vec2 lo=style<.5?vec2(.16,.24):style<1.5?vec2(.03,.34):style<2.5?vec2(.22,.05):vec2(.12,.3), hi=style<.5?vec2(.84,.84):style<1.5?vec2(.97,.88):style<2.5?vec2(.78,.97):vec2(.88,.86);
        vec2 m=smoothstep(lo-fw,lo+fw,f)*(1.-smoothstep(hi-fw,hi+fw,f)); float win=m.x*m.y;
        float shop=step(id.y,.5);
        float face=dot(vN0,vec3(1.,0.,3.))+sd*91.;
        float rn=h1(vec3(id,face)), rf=h1(vec3(3.,id.y,face*.7+floor(sd*50.)));
        float occ=style>1.5&&style<2.5?.07+.08*fract(sd*17.):.07+.17*fract(sd*13.);
        float on=step(1.-occ,rn)*.8+step(.9,rf)*step(.25,rn)*.8; on=min(on,1.);
        float flick=step(.985,h1(vec3(id,face+floor(uTime*9.)*step(.97,rn))));
        float t=h1(vec3(id.yx,face+4.));
        vec3 tone=t<.62?vec3(1.,.66,.32):t<.88?vec3(1.,.86,.66):t<.96?vec3(.55,.82,1.):vec3(.95,.35,.5);
        float inner=.45+.55*smoothstep(lo.y,hi.y,f.y); inner*=.72+.28*step(.5,fract(f.x*2.+t));
        float lit=on*(.25+.75*h1(vec3(id*1.7,face+9.)))*(1.-flick*.7);
        if(shop>.5){ win=step(.06,f.x)*step(f.x,.94)*step(.12,f.y)*step(f.y,.78); lit=step(.5,rn)*1.3; }
        float avg=(hi.x-lo.x)*(hi.y-lo.y);
        gEm=tone*mix(win*inner*lit,avg*occ*.42,far)*power*uLit;
        float w2=mix(win,avg,far);
        wall=mix(wall,vec3(.016,.022,.028),w2); gRough=mix(.92,.12,w2*(1.-far));
        if(style>1.5&&style<2.5) wall*=1.-.35*step(.9,f.x);
        wall*=1.-.5*smoothstep(.93,1.,f.y)*(1.-far)*(1.-w2);
        float lampG=exp(-max(vW.y,0.)/7.5)*power;
        gEm+=vec3(1.,.55,.22)*lampG*.34*uLit*(wall*2.+.03);
        if(uDay>0.){ vec3 I=normalize(vW-cameraPosition), Rf=reflect(I,vN0); float fr=.10+.75*pow(1.-abs(dot(I,vN0)),3.); gEm+=mix(uHor,uZen,smoothstep(0.,.6,Rf.y))*step(0.,Rf.y+.15)*w2*fr*uDay*(.75+.5*h1(vec3(id,face+2.))); }
      } else { wall*=.55; vec2 e=min(vL.xz+vDim.xz*.5,vDim.xz*.5-vL.xz); wall*=1.+1.2*(1.-step(.8,min(e.x,e.y))); gRough=.45; }
      diffuseColor.rgb=wall;`)
      .replace('#include <roughnessmap_fragment>', 'float roughnessFactor=gRough;')
      .replace('#include <emissivemap_fragment>', 'totalEmissiveRadiance+=gEm; totalEmissiveRadiance+=diffuseColor.rgb*vec3(.5,.65,1.)*uFlash*max(0.,vN0.y*.8+.35);');
  };
  const mesh = W.bMesh = new T.InstancedMesh(geo, mat, n), m = new T.Matrix4(), q = new T.Quaternion();
  W.bMat = new T.Matrix4();
  inst.forEach((o, i) => mesh.setMatrixAt(i, m.compose(new T.Vector3(o.x, o.y, o.z), q, new T.Vector3(o.w, o.h, o.d))));
  mesh.castShadow = mesh.receiveShadow = true; mesh.frustumCulled = false; W.scene.add(mesh);
}

/* ---------- roof plant, street lamps, cars, signs ---------- */
const dummy = new T.Object3D();
function propMesh(geo, mat, list, colors) {
  const m = new T.InstancedMesh(geo, mat, Math.max(1, list.length));
  list.forEach((o, i) => { dummy.position.set(o.x, o.y, o.z); dummy.rotation.set(0, o.r || 0, 0); dummy.scale.set(o.sx || 1, o.sy || 1, o.sz || 1); dummy.updateMatrix(); m.setMatrixAt(i, dummy.matrix); if (colors) m.setColorAt(i, new T.Color(colors(o, i))); });
  m.frustumCulled = false; m.castShadow = m.receiveShadow = true; W.scene.add(m); return m;
}
const zero = new T.Matrix4().makeScale(0, 0, 0);
function props() {
  const r = G.rng(99), roof = [], tank = [], mast = [], beacon = [];
  for (const b of W.buildings) {
    if (!b.play && r() < .6) continue;
    const add = (l, o) => { b.props.push([l, l.push(o) - 1]); };
    for (let k = 0; k < 3; k++) if (!b.crown) add(roof, { x: b.x + (r() - .5) * b.w * .6, y: b.top, z: b.z + (r() - .5) * b.d * .6, sx: 2 + r() * 4, sy: 1.2 + r() * 2.4, sz: 2 + r() * 3 });
    if (!b.crown && r() < .4) add(tank, { x: b.x + b.w * .28, y: b.top, z: b.z - b.d * .25 });
    if (b.top > 40) { const y = b.top + (b.crown || 0), h = 6 + r() * 10; add(mast, { x: b.x, y, z: b.z, sy: h }); add(beacon, { x: b.x, y: y + h, z: b.z }); }
  }
  const std = (c, m = .3, ro = .8, o = {}) => new T.MeshStandardMaterial({ color: c, metalness: m, roughness: ro, ...o });
  const unit = new T.BoxGeometry(1, 1, 1).translate(0, .5, 0);
  roof.m = propMesh(unit, std(0x4a5054, .5), roof); tank.m = propMesh(new T.CylinderGeometry(1.5, 1.5, 3, 12).translate(0, 2, 0), std(0xd0a52a, .1), tank, () => r() < .5 ? 0xd9b13a : 0x4b8f7d);
  mast.m = propMesh(new T.CylinderGeometry(.08, .22, 1, 5).translate(0, .5, 0), std(0x777777, .8), mast);
  const bm = new T.MeshBasicMaterial({ color: new T.Color(7, .5, .25) }); W.beaconMat = bm; beacon.m = propMesh(new T.SphereGeometry(.55, 8, 6), bm, beacon);

  // lamps sit at positions the ground shader also knows
  const poles = [], heads = [];
  for (let i = -6; i <= 5; i++) for (let j = -6; j <= 4; j++) {
    const cx = (i + .5) * P, cz = (j + .5) * P;
    for (const [a, b] of [[11.5, 11.5], [11.5, 33], [33, 11.5]]) for (const sx of [-1, 1]) for (const sz of [-1, 1]) {
      const x = cx + a * sx, z = cz + b * sz; if (W.inRiver(x, z)) continue;
      const onZ = b > 12 || a < 12, o = { x, y: 0, z, r: onZ ? (sx > 0 ? Math.PI : 0) : (sz > 0 ? Math.PI / 2 : -Math.PI / 2), i, j };
      poles.push(o); heads.push(o);
    }
  }
  const pg = T.mergeGeometries([new T.CylinderGeometry(.09, .16, 9, 6).translate(0, 4.5, 0), new T.BoxGeometry(2.6, .1, .12).translate(1.2, 9, 0)].map(g => g.toNonIndexed()));
  propMesh(pg, std(0x59605f, .7), poles);
  W.lampHeads = heads; W.lampMesh = propMesh(new T.BoxGeometry(1.1, .14, .4).translate(2.2, 8.92, 0), new T.MeshBasicMaterial({ color: 0xffffff }), heads, () => 0xffffff); W.lampMesh.castShadow = false;
  W.refreshLamps();

  // cars
  const cars = W.cars, tint = [0xd8dad8, 0x20242a, 0x8d9396, 0x9c2f22, 0x2b4a68, 0xe0a32b, 0x3a4a3c];
  for (let i = -5; i <= 4; i++) for (let j = -5; j <= 4; j++) for (let k = 0; k < 5; k++) {
    const cx = (i + .5) * P, cz = (j + .5) * P, v = r() < .5, lane = (r() < .5 ? -1 : 1) * (4.2 + (r() < .5 ? 3.6 : 0)), t = 16 + r() * 54;
    const x = v ? cx + lane : cx + t, z = v ? cz + t : cz + lane; if (W.inRiver(x, z)) continue;
    cars.push({ x, y: .72, z, r: (v ? 0 : Math.PI / 2) + (r() < .15 ? r() : 0) + (lane > 0 ? 0 : Math.PI), sy: 1, sx: 1, sz: r() < .15 ? 1.7 : 1, tall: 0, lit: r() < .3 });
  }
  const body = T.mergeGeometries([new T.BoxGeometry(1.85, .65, 4.4).translate(0, .62, 0), new T.CylinderGeometry(1.0, 1.32, .62, 4, 1).rotateY(Math.PI / 4).scale(.95, 1, 1.35).translate(0, 1.24, .1)].map(g => g.toNonIndexed()));
  W.carMesh = propMesh(body, std(0xffffff, .5, .3), cars, () => tint[r() * tint.length | 0]);
  const lit = cars.filter(c => c.lit); W.carLit = lit;
  W.carLights = propMesh(T.mergeGeometries([new T.BoxGeometry(1.7, .14, .05).translate(0, .75, 2.24)].map(g => g.toNonIndexed())), new T.MeshBasicMaterial({ color: new T.Color(6, .35, .2) }), lit); W.carLights.castShadow = false;

  // Korean shop signs, drawn once into an atlas
  const words = ['HOTEL', 'CHANDLER', 'BAIT+ICE', 'DRY DOCK', 'PHARMACY', 'BAR 24H', 'MERIDIAN', 'CUSTOMS', 'OYSTERS', 'FREIGHT', 'CLINIC', 'NOODLES', 'PAWN', 'CINEMA', 'MARINE', 'DEPOT 9'];
  const cols = [['#0c1416', '#a9d8d4'], ['#2a0d08', '#ff9a62'], ['#cfc8b4', '#8c2418'], ['#10182a', '#9cbbe6'], ['#1c1412', '#ffd9a0'], ['#c99a34', '#1c1408'], ['#101a14', '#b8e0b0'], ['#d8d8d0', '#23406e']];
  const atlas = G.canvas(1024, 1024, c => { words.forEach((w, i) => {
    const x = i % 8 * 128, y = (i / 8 | 0) * 512, [bg, fg] = cols[(i * 3 + (i >> 3)) % 8]; c.fillStyle = bg; c.fillRect(x + 4, y + 4, 120, 504); c.strokeStyle = fg; c.lineWidth = 6; c.strokeRect(x + 12, y + 12, 104, 488);
    c.fillStyle = fg; c.textAlign = 'center'; c.textBaseline = 'middle'; const n = w.length, s = Math.min(92, 470 / n); c.font = `800 ${s}px "Saira Condensed","Arial Narrow",Arial,sans-serif`; [...w].forEach((ch, k) => c.fillText(ch, x + 64, y + 256 + (k - (n - 1) / 2) * Math.min(104, 460 / n)));
  }); });
  const signs = [];
  for (const b of W.buildings) if (b.play && b.top > 12) for (let k = 0; k < 2; k++) if (r() < .62) {
    const h = Math.min(b.top * .55, 9 + r() * 7), y = 5 + h / 2 + r() * Math.min(6, Math.max(0, b.top - h - 7)), side = r() * 4 | 0, off = (r() - .5) * .7, c = h / 4;
    const o = { y, h, w: c, u: signs.length * 7 % 16 };
    if (side < 2) { o.x = b.x + (side ? 1 : -1) * (b.w / 2 + c / 2 + .2); o.z = b.z + off * b.d; o.r = 0; } else { o.z = b.z + (side > 2 ? 1 : -1) * (b.d / 2 + c / 2 + .2); o.x = b.x + off * b.w; o.r = Math.PI / 2; }
    b.signs.push(signs.push(o) - 1);
  }
  const sg = new T.BoxGeometry(1, 1, .4), off = new Float32Array(signs.length * 4);
  signs.forEach((o, i) => { off[i * 4] = o.u % 8 / 8; off[i * 4 + 1] = 1 - ((o.u / 8 | 0) + 1) / 2; off[i * 4 + 2] = (Math.floor(o.x / P + .5) + 16.5) / 32; off[i * 4 + 3] = (Math.floor(o.z / P + .5) + 16.5) / 32; });
  sg.setAttribute('aOff', new T.InstancedBufferAttribute(off, 4));
  const sm = new T.ShaderMaterial({ uniforms: { ...W.u, map: { value: G.tex(atlas) }, ...T.UniformsUtils.clone(T.UniformsLib.fog) }, fog: true,
    vertexShader: `attribute vec4 aOff; varying vec2 vU; varying vec4 vO; varying float vZ;
      #include <fog_pars_vertex>
      void main(){ vU=abs(normal.z)>.5?uv:vec2(.02,.02); vO=aOff; vec4 mvPosition=modelViewMatrix*instanceMatrix*vec4(position,1.); gl_Position=projectionMatrix*mvPosition;
      #include <fog_vertex>
      }`,
    fragmentShader: `uniform sampler2D map,uCells; uniform float uTime,uLit,uDay; varying vec2 vU; varying vec4 vO;
      #include <fog_pars_fragment>
      void main(){ vec3 c=texture2D(map,vU*vec2(.125,.5)+vO.xy).rgb; float p=texture2D(uCells,vO.zw).r; float k=fract(vO.x*31.7+vO.z*77.3+vO.w*13.1); float f=k>.85?.55+.45*step(.3,fract(sin(floor(uTime*11.+k*90.))*43.7)):1.;
      gl_FragColor=vec4(c*(p*f*1.5*uLit+.015+.42*uDay),1.);
      #include <fog_fragment>
      }` });
  W.signMesh = new T.InstancedMesh(sg, sm, signs.length); signs.forEach((o, i) => { dummy.position.set(o.x, o.y, o.z); dummy.rotation.set(0, o.r, 0); dummy.scale.set(o.w, o.h, 1); dummy.updateMatrix(); W.signMesh.setMatrixAt(i, dummy.matrix); });
  W.signMesh.frustumCulled = false; W.scene.add(W.signMesh);
}

/* ---------- district power grid (blackouts) ---------- */
const cellData = new Uint8Array(32 * 32 * 4).fill(255), cellTex = new T.DataTexture(cellData, 32, 32); cellTex.magFilter = cellTex.minFilter = T.NearestFilter; W.u.uCells.value = cellTex;
W.power = (i, j, v) => { cellData[((j + 16) * 32 + i + 16) * 4] = v * 255; cellTex.needsUpdate = true; W.lampsDirty = true; };
W.powerAt = (i, j) => cellData[((j + 16) * 32 + i + 16) * 4] / 255;
W.resetPower = () => { const r = G.rng(5); for (let i = -16; i < 16; i++) for (let j = -16; j < 16; j++) W.power(i, j, r() < .36 ? .02 : .45 + r() * .55); };
W.refreshLamps = () => { const c = new T.Color(); W.lampHeads.forEach((h, i) => W.lampMesh.setColorAt(i, c.setRGB(1, .62, .28).multiplyScalar(.05 + 7 * W.u.uLit.value * W.powerAt(h.i, h.j)))); W.lampMesh.instanceColor.needsUpdate = true; W.lampsDirty = false; };

/* ---------- ground: wet asphalt with lamp pools, markings, puddles and a blurred mirror ---------- */
function ground() {
  const mat = new T.MeshStandardMaterial({ color: 0xffffff, roughness: .6, metalness: 0 });
  mat.onBeforeCompile = s => {
    Object.assign(s.uniforms, W.u);
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vW;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvW=(modelMatrix*vec4(position,1.)).xyz;');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>
      varying vec3 vW; uniform float uTime,uFlash,uReflOn,uLit,uWet; uniform sampler2D uRefl,uCells,uNoise; uniform mat4 uReflM; float gR; vec3 gE; vec2 gN;
      float h2(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
      vec2 ripple(vec2 p,float t){vec2 o=vec2(0.);for(int k=0;k<2;k++){vec2 i=floor(p),f=fract(p)-.5;float h=h2(i+float(k)*17.);float a=fract(t+h);vec2 c=f-(vec2(h,fract(h*9.7))-.5)*.5;float d=length(c);o+=c/max(d,.01)*sin((d-a*.45)*42.)*exp(-abs(d-a*.45)*22.)*(1.-a);p=p*1.7+3.1;}return o;}`)
      .replace('#include <color_fragment>', `
      vec2 r=mod(vW.xz,88.)-44., ar=abs(r); float dist=length(vW-cameraPosition);
      float road=max(step(ar.x,10.),step(ar.y,10.)), walk=max(step(ar.x,14.),step(ar.y,14.))*(1.-road), cross_=step(ar.x,10.)*step(ar.y,10.);
      float n1=texture2D(uNoise,vW.xz*.013).r, n2=texture2D(uNoise,vW.xz*.11).r, n3=texture2D(uNoise,vW.xz*.7).r;
      vec3 c=mix(vec3(.045,.046,.05),vec3(.075,.074,.072),n2); 
      float detail=1.-smoothstep(120.,320.,dist);
      vec2 tile=abs(fract(vW.xz/1.6)-.5); c=mix(c,vec3(.13,.125,.12)*(.7+.6*n2)*(1.-.35*detail*step(.46,max(tile.x,tile.y))),walk);
      c=mix(c,vec3(.09,.092,.09)*(.6+.8*n2),(1.-road)*(1.-walk));
      float lineX=(1.-cross_)*step(ar.y,10.)*step(ar.x,88.), lineZ=(1.-cross_)*step(ar.x,10.);
      float mk=0.; mk=max(mk,lineZ*(step(abs(ar.x-.22),.09)+step(abs(ar.x-5.1),.08)*step(.5,fract(vW.z/8.))+step(abs(ar.x-9.4),.08)));
      mk=max(mk,lineX*(step(abs(ar.y-.22),.09)+step(abs(ar.y-5.1),.08)*step(.5,fract(vW.x/8.))+step(abs(ar.y-9.4),.08)));
      float zebra=(step(abs(ar.y-13.),1.7)*lineZ*step(.5,fract(vW.x/1.3))+step(abs(ar.x-13.),1.7)*lineX*step(.5,fract(vW.z/1.3)));
      vec3 paint=(ar.x<.4||ar.y<.4)&&zebra<.5?vec3(.62,.42,.08):vec3(.5); c=mix(c,paint*(.5+.5*n3),clamp(mk+zebra,0.,1.)*.75*(.5+n2*.6));
      float curb=smoothstep(.25,0.,abs(min(ar.x,ar.y)-10.))*(1.-cross_); c*=1.-.45*curb;
      float pud=smoothstep(.47,.6,n1+.22*(n2-.5)+road*.03)*(1.-.4*walk);
      float wet=mix(.42,1.,pud);
      c*=mix(.8,.32,pud);
      vec2 rp=ripple(vW.xz*.55,uTime*1.4)*detail*pud*uWet; gN=rp*.16+(vec2(n3,n2)-.5)*(1.-pud)*.22;
      gR=mix(.5,.07,pud);
      vec2 cell=(floor(vW.xz/88.)+16.5)/32.; float pw=texture2D(uCells,cell).r;
      float d1=length(ar-vec2(9.6,10.6)),d2=length(ar-vec2(9.4,33.)),d3=length(ar-vec2(33.,9.4));
      float pool=1./(1.+d1*d1*.022)+1./(1.+d2*d2*.03)+1./(1.+d3*d3*.03);
      gE=vec3(1.,.55,.23)*pool*pw*uLit*(c*3.1+.005);
      diffuseColor.rgb=c;
      { vec3 V=normalize(cameraPosition-vW); float fr=pow(1.-clamp(V.y,0.,1.),3.6); vec4 q=uReflM*vec4(vW,1.); vec2 uv=q.xy/q.w; uv+=gN*vec2(.10,.16);
        float sp=mix(.05,.006,pud)*clamp(40./dist,.25,1.); vec3 m=vec3(0.); float w=0.; for(int k=-3;k<=3;k++){float a=float(k),g=exp(-a*a*.14);m+=min(texture2D(uRefl,clamp(uv+vec2((n3-.5)*sp*.6,a*sp*.5),.002,.998)).rgb,vec3(9.))*g;w+=g;}
        gE+=m/w*mix(.05,.93,fr)*wet*uReflOn*(1.+.25*pud); }
      gE+=c*uFlash*vec3(.5,.65,1.);`)
      .replace('#include <roughnessmap_fragment>', 'float roughnessFactor=gR;')
      .replace('#include <normal_fragment_maps>', '#include <normal_fragment_maps>\nnormal=normalize(normal+(viewMatrix*vec4(gN.x,0.,gN.y,0.)).xyz);')
      .replace('#include <emissivemap_fragment>', 'totalEmissiveRadiance+=gE;');
  };
  const quads = [], q = (x0, x1, z0, z1) => { const g = new T.PlaneGeometry(x1 - x0, z1 - z0); g.rotateX(-Math.PI / 2); g.translate((x0 + x1) / 2, 0, (z0 + z1) / 2); quads.push(g); };
  const S = P * 5.5; q(-1500, RX - 30, -1500, S); q(RX + 30, 1500, -1500, S);
  const slab = [];
  for (let j = -16; j <= 5; j++) { const z = (j + .5) * P; if (bridgeAt(z) && z < S) { q(RX - 30, RX + 30, z - 14, z + 14); slab.push({ x: RX, y: -2.2, z, sx: 60, sy: 2.15, sz: 28 }); } }
  const g = new T.Mesh(T.mergeGeometries(quads), mat); g.receiveShadow = true; W.ground3d = g; W.scene.add(g);
  const conc = new T.MeshStandardMaterial({ color: 0x3c3f3f, roughness: .9 }), unit = new T.BoxGeometry(1, 1, 1).translate(0, .5, 0);
  slab.push({ x: RX - 30.6, y: -9, z: S / 2 - 750, sx: 1.2, sy: 9.9, sz: S + 1500 }, { x: RX + 30.6, y: -9, z: S / 2 - 750, sx: 1.2, sy: 9.9, sz: S + 1500 }, { x: RX - 780, y: -9, z: S + .5, sx: 1500, sy: 9.7, sz: 1.2 }, { x: RX + 780, y: -9, z: S + .5, sx: 1500, sy: 9.7, sz: 1.2 });
  propMesh(unit, conc, slab);
  for (const o of slab.slice(0, 40)) if (o.sx === 60) W.bridges = (W.bridges || 0) + 1;

  const water = new T.ShaderMaterial({ uniforms: { ...W.u, ...T.UniformsUtils.clone(T.UniformsLib.fog) }, fog: true,
    vertexShader: `varying vec3 vW;
      #include <fog_pars_vertex>
      void main(){vW=(modelMatrix*vec4(position,1.)).xyz;vec4 mvPosition=viewMatrix*vec4(vW,1.);gl_Position=projectionMatrix*mvPosition;
      #include <fog_vertex>
      }`,
    fragmentShader: `varying vec3 vW; uniform sampler2D uRefl,uNoise,uCells; uniform mat4 uReflM; uniform float uTime,uFlash,uReflOn,uDay,uLit,uWet; uniform vec3 uSunC,uSunD;
      #include <fog_pars_fragment>
      float h2(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
      vec2 ripple(vec2 p,float t){vec2 o=vec2(0.);for(int k=0;k<2;k++){vec2 i=floor(p),f=fract(p)-.5;float h=h2(i+float(k)*17.);float a=fract(t+h);vec2 c=f-(vec2(h,fract(h*9.7))-.5)*.5;float d=length(c);o+=c/max(d,.01)*sin((d-a*.45)*42.)*exp(-abs(d-a*.45)*22.)*(1.-a);p=p*1.7+3.1;}return o;}
      void main(){ float dist=length(vW-cameraPosition), det=1.-smoothstep(70.,240.,dist);
      vec2 n=vec2(texture2D(uNoise,vW.xz*.045+uTime*.011).r+texture2D(uNoise,vW.zx*.16-uTime*.019).r,texture2D(uNoise,vW.zx*.05-uTime*.010).r+texture2D(uNoise,vW.xz*.17+uTime*.016).r)-1.; vec2 rp=ripple(vW.xz*.42,uTime*1.5)*det*uWet; n=n*.55+rp*.35;
      vec3 V=normalize(cameraPosition-vW); float fr=.03+.97*pow(1.-clamp(V.y+n.x*.12,0.,1.),4.2); vec4 q=uReflM*vec4(vW,1.); vec2 uv=q.xy/q.w+n*vec2(.045,.13)*clamp(90./dist,.25,1.); vec3 m=vec3(0.); float w=0.; for(int k=-3;k<=3;k++){float a=float(k),g=exp(-a*a*.16);m+=min(texture2D(uRefl,clamp(uv+vec2(0.,a*.011),.002,.998)).rgb,vec3(6.))*g;w+=g;} m/=w;
      float street=step(abs(vW.x),88.*8.5)*step(-88.*8.5,vW.z)*step(vW.z,88.*5.); vec2 ar=abs(mod(vW.xz,88.)-44.); float pw=texture2D(uCells,(floor(vW.xz/88.)+16.5)/32.).r*street; float d1=length(ar-vec2(9.6,10.6)),d2=length(ar-vec2(9.4,33.)),d3=length(ar-vec2(33.,9.4));
      float pool=1./(1.+d1*d1*.03)+1./(1.+d2*d2*.04)+1./(1.+d3*d3*.04); float silt=texture2D(uNoise,vW.xz*.02).r;
      vec3 body=vec3(.007,.0085,.0075)*(.6+silt)+vec3(1.,.55,.23)*pool*pw*uLit*.016*(.6+silt)+vec3(.030,.058,.050)*(.55+.9*silt)*uDay*(.35+.65*uSunC.g/2.8);
      gl_FragColor=vec4(body*(1.-fr)+m*mix(.07,1.,fr)*uReflOn+uFlash*vec3(.03,.04,.06)*(.5+n.y),1.);
      if(uDay>0.){ vec3 Nw=normalize(vec3(n.x*.22,1.,n.y*.22)), Hh=normalize(V+uSunD); gl_FragColor.rgb+=uSunC*pow(max(dot(Nw,Hh),0.),420.)*2.2*uDay; }
      #include <fog_fragment>
      }` });
  const w = new T.Mesh(new T.PlaneGeometry(3600, 3600).rotateX(-Math.PI / 2), water); w.position.y = W.level; W.water = w; W.ground3d.visible = false; W.scene.add(w);
}

/* ---------- quay: containers, gantry cranes, far suspension bridge ---------- */
function quay() {
  const r = G.rng(31), box = [], col = [0x9c3a2a, 0x2b5f7a, 0x3f7259, 0xc58b2d, 0x7d8386, 0x5b3148];
  for (let i = -5; i <= 5; i++) { if (i === RIVER || i === 0) continue; for (let a = 0; a < 3; a++) for (let b = 0; b < 3; b++) { const n = r() * 5 | 0; for (let k = 0; k < n; k++) box.push({ x: i * P - 18 + a * 18, y: k * 2.62, z: 5 * P - 14 + b * 7, sx: 12.2, sy: 2.6, sz: 2.45 }); if (n > 1) W.blocks.get(key(i, 5)).push({ x: i * P - 18 + a * 18, z: 5 * P - 14 + b * 7, w: 12.2, d: 2.6, top: n * 2.62, hp: 1e9, alive: true, inst: [], props: [], signs: [], crate: true }); } }
  propMesh(new T.BoxGeometry(1, 1, 1).translate(0, .5, 0), new T.MeshStandardMaterial({ color: 0xffffff, roughness: .7, metalness: .4, map: G.mat.celadon.map, normalMap: G.mat.celadon.normalMap }), box, () => col[r() * 6 | 0]);
  for (const x of [-300, -150, 105, 330]) {
    const k = new G.Kit(), z = P * 5.5 - 12;
    for (const a of [-11, 11]) for (const b of [-10, 8]) k.beam(G.mat.red, [x + a, 0, z + b], [x + a * .9, 46, z + b * .7], 1.6, 1.6);
    for (const a of [-10, 10]) { k.beam(G.mat.red, [x + a, 44, z - 34], [x + a, 44, z + 62], 1.5, 2.4); k.beam(G.mat.red, [x + a, 14, z - 10], [x + a, 14, z + 8], 1.2, 1.4); k.beam(G.mat.iron, [x + a * .9, 46, z], [x, 66, z], .9, .9); k.beam(G.mat.iron, [x, 66, z], [x + a, 45, z + 60], .3, .3); k.beam(G.mat.iron, [x, 66, z], [x + a, 45, z - 32], .3, .3); }
    for (let q = -30; q < 62; q += 9) k.beam(G.mat.iron, [x - 10, 44, z + q], [x + 10, 44, z + q], .6, .8);
    k.box(G.mat.bone, 7, 5, 8, x, 48, z - 14); k.box(G.mat.vermil, .8, .8, .8, x, 66.6, z); for (const a of [-10, 0, 10]) k.box(G.mat.white, 1.4, .3, .5, x + a, 43, z - 6);
    W.scene.add(k.build(false));
  }
  const k = new G.Kit(), bz = 1050; k.box(G.mat.iron, 2400, 4, 16, 0, 38, bz);
  for (const x of [-430, 430]) { for (const s of [-8, 8]) k.beam(G.mat.bone, [x, -5, bz + s], [x, 170, bz + s], 9, 7); k.box(G.mat.bone, 9, 6, 18, x, 120, bz); k.box(G.mat.vermil, 3, 3, 3, x, 174, bz); }
  const cable = []; for (let q = -40; q <= 40; q++) { const x = q * 21.5, y = 44 + 122 * (x / 430) ** 2 * (Math.abs(x) <= 430 ? 1 : 0); if (Math.abs(x) <= 430) { cable.push([x, y, bz]); } }
  k.pipe(G.mat.bone, cable, 1.4, 60); for (let x = -1100; x <= 1100; x += 24) k.box(x % 72 ? G.mat.amber : G.mat.green, 1.6, 1.6, 1.6, x, 42, bz - 9);
  for (const x of [-430, 430]) for (const jj of [11, 12, 13]) for (const ii of [Math.round(x / P)]) { const kk = key(ii, jj); W.blocks.set(kk, [{ x, z: bz, w: 11, d: 24, top: 172, hp: 1e9, alive: true, inst: [], props: [], signs: [], crate: true }]); }
  W.scene.add(k.build(false));
}

/* ---------- sandstone and mangrove ---------- */
function country() {
  const N = 40, mat = new T.MeshStandardMaterial({ color: 0xffffff, roughness: .82, flatShading: true });
  mat.onBeforeCompile = s => { s.uniforms.uNoise = W.u.uNoise; s.uniforms.uFlash = W.u.uFlash; s.uniforms.uDay = W.u.uDay; s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vW;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvW=(modelMatrix*instanceMatrix*vec4(position,1.)).xyz;');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vW; uniform sampler2D uNoise; uniform float uFlash; float gW; uniform float uDay;').replace('#include <color_fragment>', `float a=texture2D(uNoise,vec2(vW.x+vW.z,vW.y)*.013).r, b=texture2D(uNoise,vec2((vW.x-vW.z)*.05,vW.y*.012)).r; float band=.5+.5*sin(vW.y*1.15+a*9.)+.35*sin(vW.y*3.7+a*5.); vec3 c=mix(vec3(.17,.055,.028),vec3(.36,.17,.085),clamp(band*.6+a*.4-.2,0.,1.)); float streak=smoothstep(.5,.75,b); c*=mix(1.,.38,streak); if(uDay>0.){ float g1=texture2D(uNoise,vec2(vW.x+vW.z*.7,vW.y*1.7)*.05).r, g2=texture2D(uNoise,vec2(vW.x-vW.z,vW.y*.5)*.19).r, bd=.5+.5*sin(vW.y*.42+a*7.+g1*4.); vec3 d=mix(vec3(.25,.105,.055),vec3(.40,.215,.125),bd*.45+g1*.5); d*=.62+.7*g2; d*=mix(1.,.5,streak); c=mix(c,d,uDay); } gW=streak; diffuseColor.rgb=c;`).replace('#include <roughnessmap_fragment>', 'float roughnessFactor=mix(.85,.35,gW);').replace('#include <emissivemap_fragment>', 'totalEmissiveRadiance+=diffuseColor.rgb*vec3(.6,.75,1.)*uFlash*.6;'); };
  for (let v = 0; v < 3; v++) {
    const r = G.rng(300 + v), rad = Array.from({ length: N }, () => .9 + r() * .1), jag = Array.from({ length: N }, () => r()), lv = [0, .1, .12, .3, .34, .5, .52, .7, .75, .9, .93, 1], ins = [0, .01, .03, .035, .07, .08, .10, .105, .14, .15, .19, .24], pos = [];
    const at = (k, i) => { i = (i + N) % N; const a = i / N * 6.2832, c = Math.cos(a), s = Math.sin(a), q = Math.pow(Math.pow(Math.abs(c), 6) + Math.pow(Math.abs(s), 6), -1 / 6), R = .51 * q * (rad[i] - ins[k] * (.5 + jag[i])) * (1 - .05 * (jag[i] > .7) * (k > 1)); return [c * R, lv[k] * (k === 11 ? .97 + jag[i] * .05 : 1), s * R]; };
    for (let k = 0; k < 11; k++) for (let i = 0; i < N; i++) { const a = at(k, i), b = at(k, i + 1), c = at(k + 1, i), d = at(k + 1, i + 1); pos.push(...a, ...c, ...b, ...b, ...c, ...d); } for (let i = 0; i < N; i++) pos.push(0, .985, 0, ...at(11, i + 1), ...at(11, i));
    const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(pos, 3)); g.computeVertexNormals(); propMesh(g, mat, rocks.filter(o => o.v === v).map(o => ({ x: o.x, y: 0, z: o.z, r: o.r, sx: 90, sy: o.h, sz: 90 })));
  }
  const wood = [], leaf = [], r = G.rng(12), tube = (a, b, c, w) => { const g = new T.TubeGeometry(new T.CatmullRomCurve3([a, b, c].map(p => new T.Vector3(...p))), 3, w, 4); return g.toNonIndexed(); };
  for (let i = 0; i < 9; i++) { const a = i / 9 * 6.28, R = 1.5 + r() * 1.3; wood.push(tube([Math.cos(a) * .15, 3.2, Math.sin(a) * .15], [Math.cos(a) * R * .7, 2.5 + r() * .5, Math.sin(a) * R * .7], [Math.cos(a) * R, -.5, Math.sin(a) * R], .11)); } wood.push(tube([0, 2.4, 0], [.3, 4.6, .2], [.1, 7, -.2], .24)); for (let i = 0; i < 5; i++) { const a = i * 1.26 + .4; wood.push(tube([.2, 4.6, .1], [Math.cos(a) * 1.2, 5.8, Math.sin(a) * 1.2], [Math.cos(a) * 2.4, 6.8, Math.sin(a) * 2.4], .1)); }
  // crowns of leaf cards: a painted spray of leaves on small quads, each lit as part of the round mass it belongs to
  const cv = document.createElement('canvas'); cv.width = cv.height = 128; { const x = cv.getContext('2d'); for (let i = 0; i < 74; i++) { const a = r() * 6.28, d = Math.sqrt(r()) * 50, px = 64 + Math.cos(a) * d, py = 64 + Math.sin(a) * d, l = 40 + r() * 34; x.save(); x.translate(px, py); x.rotate(a + (r() - .5) * 1.8); x.fillStyle = `hsl(${84 + r() * 26},${34 + r() * 16}%,${l}%)`; x.beginPath(); x.ellipse(0, 0, 9 + r() * 4, 3.4 + r() * 1.6, 0, 0, 7); x.fill(); x.strokeStyle = 'rgba(20,28,12,.35)'; x.lineWidth = .8; x.beginPath(); x.moveTo(-9, 0); x.lineTo(9, 0); x.stroke(); x.restore(); } }
  const lt = new T.CanvasTexture(cv); lt.colorSpace = T.SRGBColorSpace; lt.anisotropy = 4;
  for (let i = 0; i < 6; i++) { const a = r() * 6.28, R = r() * 2.4, S = 1.7 + r() * .8, c = new T.Vector3(Math.cos(a) * R, 6.6 + r() * 1.5, Math.sin(a) * R); for (let k = 0; k < 20; k++) { const y = 1 - 2 * (k + .5) / 20, an = k * 2.4, h = Math.sqrt(1 - y * y), n = new T.Vector3(Math.cos(an) * h, y, Math.sin(an) * h), g = new T.PlaneGeometry(1.7 + r() * .7, 1.7 + r() * .7); g.rotateZ(r() * 6.28); g.rotateX((r() - .5) * 1.1); g.applyQuaternion(new T.Quaternion().setFromUnitVectors(new T.Vector3(0, 0, 1), n)); g.translate(n.x * S * .8, n.y * S * .55, n.z * S * .8); const p = g.attributes.position, m = g.attributes.normal, v = new T.Vector3(); for (let j = 0; j < 4; j++) { v.fromBufferAttribute(p, j); v.y = v.y * 1.4 + .5; v.normalize(); m.setXYZ(j, v.x, v.y, v.z); } g.translate(c.x, c.y, c.z); leaf.push(g.toNonIndexed()); } }
  const a = propMesh(T.mergeGeometries(wood), new T.MeshStandardMaterial({ color: 0x3a3029, roughness: .9 }), trees), b = propMesh(T.mergeGeometries(leaf), new T.MeshStandardMaterial({ map: lt, color: 0x6c765f, roughness: .8, alphaTest: .45, side: T.DoubleSide }), trees); a.castShadow = b.castShadow = false; W.bush = [a, b];
}

/* ---------- sky, search beams, rain ---------- */
function sky() {
  Object.assign(W.u, { uCA: { value: null }, uCB: { value: null }, uCm: { value: 0 }, uCk: { value: 0 } });
  const m = new T.ShaderMaterial({ side: T.BackSide, depthWrite: false, uniforms: W.u, vertexShader: 'varying vec3 vD;void main(){vD=position;vec4 p=projectionMatrix*mat4(mat3(modelViewMatrix))*vec4(position,1.);gl_Position=p.xyww;}',
    fragmentShader: `varying vec3 vD; uniform sampler2D uNoise,uCA,uCB; uniform float uCm,uCk; uniform float uTime,uFlash,uAlert,uDay,uSq; uniform vec3 uSunD,uSunC,uZen,uHor,uHorB; void main(){ vec3 d=normalize(vD); float h=max(d.y,0.); vec2 p=d.xz/(h+.16);
      if(uDay>0.){ // sun, haze and broken monsoon cloud lit from the sun side
        float s=max(dot(d,uSunD),0.); vec3 hz=mix(uHorB,uHor,pow(clamp(dot(normalize(d.xz+1e-4),normalize(uSunD.xz))*.5+.5,0.,1.),1.6)); vec3 a=mix(hz,uZen,pow(smoothstep(0.,.8,h),.55));
        a+=uSunC*(pow(s,7.)*.05+pow(s,160.)*.22+smoothstep(.99955,.9998,s)*9.)*(1.-uSq*.9);
        if(uCk>.5){ // ice cloud very high up, then the heaps below it
          vec2 hi=d.xz/(h+.09); float ci=texture2D(uNoise,hi*vec2(.021,.075)+uTime*.0003).r*.6+texture2D(uNoise,hi*vec2(.06,.19)+.4).r*.4; ci=smoothstep(.50,.86,ci)*smoothstep(.04,.30,h)*(1.-uSq)*.34; a=mix(a,uSunC*.21+uZen*.35,ci);
          vec2 u=d.xz/(1.+h)*.5+.5; vec4 k=vec4(0.); for(int i=0;i<4;i++){ vec2 o=u+vec2(i<2?-.65:.65,i==0||i==2?-.65:.65)/1280.; k+=mix(texture2D(uCA,o),texture2D(uCB,o),uCm)*.25; } k.a=mix(1.,k.a,step(0.,d.y+.01)); a=a*k.a+k.rgb*step(0.,d.y+.01); a+=uFlash*vec3(.45,.6,1.)*.25; a*=mix(1.,.30,smoothstep(-.05,-.3,d.y)); gl_FragColor=vec4(a,1.); return; }
        vec2 w=uTime*vec2(.0014,.0006), q=uSunD.xz*.10; 
        #define CL(v) (texture2D(uNoise,(v)*.045+w).r*.60+texture2D(uNoise,(v)*.13-w*.7).r*.28+texture2D(uNoise,(v)*.41+w).r*.12)
        float n=CL(p), n2=CL(p+q*3.5), lo=mix(.475,.18,uSq), c=smoothstep(lo,lo+.13,n), th=clamp(.6+(n-n2)*7.,0.,1.)*mix(1.,.62,smoothstep(lo+.12,lo+.34,n));
        vec3 lit=uSunC*.26+uZen*.5, sh=mix(hz,uZen,.45)*.62+.02; vec3 cl=mix(sh,lit,th*(1.-.8*uSq)); cl=mix(cl,hz,smoothstep(.22,.02,h)*.75); cl+=uSunC*pow(s,24.)*.25*(1.-c);
        a=mix(a,cl,c*mix(.94,1.,uSq)*smoothstep(.0,.07,h)); a+=uFlash*vec3(.45,.6,1.)*.25; a*=mix(1.,.30,smoothstep(-.05,-.3,d.y)); gl_FragColor=vec4(a,1.); return; }
      float c=texture2D(uNoise,p*.05+uTime*.0012).r*.65+texture2D(uNoise,p*.13-uTime*.002).r*.45; c=smoothstep(.38,.85,c);
      vec3 glow=mix(vec3(.026,.016,.013),vec3(.07,.010,.007),uAlert); vec3 a=mix(glow,vec3(.0022,.0042,.0075),smoothstep(0.,.42,h)); vec3 sg=floor(d*210.), sf=fract(d*210.)-.5; float sh=fract(sin(dot(sg,vec3(12.9898,78.233,37.719)))*43758.5453), sb=pow(fract(sh*91.7),7.); a+=mix(vec3(.75,.85,1.),vec3(1.,.86,.7),fract(sh*13.))*step(.985,sh)*(1.-smoothstep(.05,.32,length(sf)))*(.02+.42*sb)*smoothstep(.04,.35,h)*(1.-c);
      { vec3 md=normalize(vec3(90.,190.,60.)); float ma=dot(d,md); float dk=smoothstep(.99988,.99991,ma); float mr=texture2D(uNoise,(d.xz-md.xz)*9.).r; a+=vec3(.95,.93,.86)*dk*(.55+.6*mr)*(1.-c*.8)+vec3(.05,.06,.075)*pow(max(ma,0.),420.); }
      a+=c*mix(vec3(.026,.018,.015),vec3(.008,.011,.016),smoothstep(0.,.7,h));
      a+=uFlash*vec3(.45,.6,1.)*(.12+c*c*1.1); gl_FragColor=vec4(a,1.); }` });
  const s = new T.Mesh(new T.SphereGeometry(10, 32, 20), m); s.frustumCulled = false; s.renderOrder = -10; W.sky = s; W.scene.add(s);

  const bg = new T.CylinderGeometry(16, 1.2, 420, 24, 1, true).translate(0, 210, 0);
  const bm = new T.ShaderMaterial({ transparent: true, depthWrite: false, blending: T.AdditiveBlending, side: T.DoubleSide, vertexShader: 'varying vec2 vU;varying vec3 vN,vV;void main(){vU=uv;vec4 p=modelViewMatrix*vec4(position,1.);vN=normalize(normalMatrix*normal);vV=normalize(-p.xyz);gl_Position=projectionMatrix*p;}', fragmentShader: 'varying vec2 vU;varying vec3 vN,vV;void main(){float e=pow(abs(dot(normalize(vN),normalize(vV))),2.);gl_FragColor=vec4(vec3(.5,.68,.85)*e*pow(1.-vU.y,1.6)*.05,1.);}' });
  W.beams = [[-420, -330], [370, -400], [-300, 380], [460, 120], [40, -470]].map(([x, z], i) => { const b = new T.Mesh(bg, bm); b.position.set(x, 0, z); b.userData.p = i * 2.1; W.scene.add(b); return b; });

  const N = G.quality === 'low' ? 2500 : 6500, g = new T.InstancedBufferGeometry(), a = new Float32Array(N * 3); for (let i = 0; i < a.length; i++) a[i] = Math.random();
  g.setAttribute('position', new T.Float32BufferAttribute([-1, 0, 0, 1, 0, 0, 1, 1, 0, -1, 0, 0, 1, 1, 0, -1, 1, 0], 3)); g.setAttribute('aP', new T.InstancedBufferAttribute(a, 3)); g.instanceCount = N;
  W.rainU = { uS: { value: 1 }, uRk: { value: 1 }, uT: { value: 0 }, uV: { value: new T.Vector3() }, uC: { value: new T.Vector3() }, uFlash: W.u.uFlash, uWet: W.u.uWet, uDay: W.u.uDay };
  const rm = new T.ShaderMaterial({ transparent: true, depthWrite: false, side: T.DoubleSide, blending: T.AdditiveBlending, uniforms: W.rainU,
    vertexShader: `attribute vec3 aP; uniform float uT,uS; uniform vec3 uV,uC; varying float vA; varying float vY; varying float vK; void main(){ vec3 B=vec3(70.,50.,70.)*uS; float gs=sin(uT*.37)+.6*sin(uT*1.13+1.); vec3 w=vec3(5.+4.*sin(1.7),-36.,2.); vec3 p=aP*B+w*uT*(.85+.3*aP.x); p=mod(p-uC,B)-B*.5+uC; vec3 v=w-uV; vec3 a=p, b=p-v*(.010+.012*fract(aP.x*37.))*uS; vK=.35+.65*fract(aP.z*53.)+.25*gs*fract(aP.y*19.); vec4 A=viewMatrix*vec4(a,1.),C=viewMatrix*vec4(b,1.); vec2 d=normalize(C.xy/-min(C.z,-.1)-A.xy/-min(A.z,-.1)+1e-5); vec4 q=mix(A,C,position.y); q.xy+=vec2(-d.y,d.x)*position.x*(.0035+.00085*-q.z); vA=smoothstep(1.,6.,-q.z)*(1.-smoothstep(22.*uS,36.*uS,-q.z)); vY=position.y; gl_Position=projectionMatrix*q; }`,
    fragmentShader: 'varying float vA,vY,vK; uniform float uFlash,uWet,uDay,uRk; void main(){ gl_FragColor=vec4(vec3(.42,.5,.58)*uRk*vA*(.04+uFlash*.25+.10*uDay)*uWet*max(vK,.1)*vY*(1.-vY)*3.4,1.); }' });
  W.rain = new T.Mesh(g, rm); W.rain.frustumCulled = false; W.scene.add(W.rain);
}

/* ---------- destruction ---------- */
const rubbleMax = 90; let rubbleN = 0; const falling = [];
W.damageBuilding = (b, dmg, at) => {
  if (!b.alive || b.crate || !b.play) return; b.hp -= dmg; if (b.hp > 0) return;
  b.alive = false; b.t = 0; b.tilt = [(Math.random() - .5) * .16, (Math.random() - .5) * .16]; falling.push(b);
  for (const i of b.signs) W.signMesh.setMatrixAt(i, zero); W.signMesh.instanceMatrix.needsUpdate = true;
  for (const [l, i] of b.props) { l.m.setMatrixAt(i, zero); l.m.instanceMatrix.needsUpdate = true; }
  for (let k = 0; k < 5; k++) { const s = .28 + Math.random() * .3; dummy.position.set(b.x + (Math.random() - .5) * b.w * .7, -.4, b.z + (Math.random() - .5) * b.d * .7); dummy.rotation.set(Math.random() * 3, Math.random() * 3, Math.random()); dummy.scale.set(b.w * s, 3 + Math.random() * 3, b.d * s); dummy.updateMatrix(); W.rubble.setMatrixAt(rubbleN++ % rubbleMax, dummy.matrix); } W.rubble.instanceMatrix.needsUpdate = true;
  G.fx?.collapse(b); G.audio?.play('collapse', { pos: b, gain: 1.3 });
};
W.crushCar = (x, z, rad) => { let hit = 0; W.cars.forEach((c, i) => { if (c.sy === 1 && (c.x - x) ** 2 + (c.z - z) ** 2 < rad * rad) { c.sy = .24; hit++; dummy.position.set(c.x, .5, c.z); dummy.rotation.set(0, c.r, 0); dummy.scale.set(1.15, .24, c.sz * 1.05); dummy.updateMatrix(); W.carMesh.setMatrixAt(i, dummy.matrix); W.carMesh.instanceMatrix.needsUpdate = true; if (c.lit) { W.carLights.setMatrixAt(W.carLit.indexOf(c), zero); W.carLights.instanceMatrix.needsUpdate = true; } G.fx?.sparks({ x: c.x, y: 1, z: c.z }, 14); } }); return hit; };

/* ---------- time of day: one table drives sky, sun, haze, windows and lamps ---------- */
const C3 = (r, g, b) => new T.Color().setRGB(r, g, b);
W.TIMES = {
  day: { name: '낮', day: 1, lit: .02, env: 1.1, ex: 1.03, sun: [.46, .70, .54], sunC: C3(5.2, 4.55, 3.65), sunI: 1, hemi: [0xc0d5ea, 0x9a8c76, 1.6], up: .12, zen: C3(.070, .180, .41), hor: C3(.54, .66, .77), horB: C3(.43, .57, .72), haze: C3(.42, .54, .66), dens: .00062, dust: 3.4 },
  dusk: { name: '노을', day: .62, lit: .80, env: 1.15, ex: 1.04, sun: [-.86, .24, -.45], sunC: C3(2.9, 1.22, .42), sunI: .95, hemi: [0x9a90c0, 0x6a4a34, 1.15], up: .25, zen: C3(.040, .060, .165), hor: C3(.95, .36, .12), horB: C3(.24, .16, .24), haze: C3(.36, .19, .16), dens: .0011, dust: 1.7 },
  night: { name: '밤', day: 0, lit: 1, env: .34, ex: 1, sun: [90, 190, 60], sunC: null, sunI: .95, hemi: [0x3a5262, 0x2e1c10, .5], up: .22, haze: new T.Color(0x06090c), dens: .0016, dust: 1 }
};
W.tod = 'night'; W.day = 0; W.now = W.TIMES.night; W.sunAt = new T.Vector3(90, 190, 60); const envs = {}, grey = new T.Color(), wetG = C3(.27, .31, .34);
const weather = () => { const N = W.now, s = W.squall, d = N.day, u = W.u, f = 1 - s * .82 * Math.min(1, d * 1.6); W.scene.fog.density = N.dens + .0026 * s; u.uSq.value = d ? s : 0; u.uWet.value = d ? G.smooth(.08, .5, s) : 1; if (!d) return;
  grey.copy(wetG).multiplyScalar(d); W.scene.fog.color.copy(N.haze).lerp(grey, s * .85); u.uHor.value.copy(N.hor).lerp(grey, s * .85); u.uHorB.value.copy(N.horB).lerp(grey, s * .85); u.uZen.value.copy(N.zen).lerp(grey, s * .7); u.uSunC.value.copy(N.sunC).multiplyScalar(f); W.moon.intensity = N.sunI * f; W.hemi.intensity = N.hemi[2] * (1 - .45 * s); W.scene.environmentIntensity = N.env * (1 - .5 * s); };
W.setTime = id => {
  const N = W.now = W.TIMES[id] || W.TIMES.night, u = W.u, d = N.day; W.tod = id; W.day = d; u.uDay.value = d; u.uLit.value = N.lit; W.squall = 0; const v = new T.Vector3(...N.sun); if (d) { v.normalize(); u.uSunD.value.copy(v); W.sunAt.copy(v).multiplyScalar(215); } else W.sunAt.copy(v);
  W.moon.color.set(0x9cc0e4); if (d) W.moon.color.copy(N.sunC); W.moon.intensity = N.sunI; W.hemi.color.set(N.hemi[0]); W.hemi.groundColor.set(N.hemi[1]); W.hemi.intensity = N.hemi[2]; W.up.intensity = N.up; W.scene.fog.color.copy(N.haze); W.beams.forEach(b => b.visible = d < .5); W.lampsDirty = true; W.carLights.visible = d < 1; G.fx.light0(N.dust);
  W.scene.environmentIntensity = N.env; W.scene.environment = G.env; if (d) { weather(); if (!envs[id]) { const s = new T.Scene(), p = W.sky.position.clone(); s.add(W.sky); W.sky.position.set(0, 0, 0); const g = new T.PMREMGenerator(G.renderer); envs[id] = g.fromScene(s, .02).texture; g.dispose(); W.sky.position.copy(p); W.scene.add(W.sky); } W.scene.environment = envs[id]; }
};
let flashT = 6;
W.update = (dt, cam, vel) => {
  const u = W.u; u.uTime.value += dt; W.rainU.uT.value += dt; W.rainU.uC.value.copy(cam.position); if (vel) W.rainU.uV.value.copy(vel);
  W.sky.position.copy(cam.position);
  W.beams.forEach(b => { const t = u.uTime.value * .13 + b.userData.p; b.rotation.set(Math.sin(t) * .5, 0, Math.cos(t * 1.31) * .5); });
  W.beaconMat.color.setRGB(7, .5, .25).multiplyScalar((Math.sin(u.uTime.value * 2.4) > .1 ? 1 : .06) * (1 - .6 * W.day));
  flashT -= dt; if (flashT < 0 && W.day > .4 && W.squall < .35) flashT = 4; if (flashT < 0) { flashT = 9 + Math.random() * 20; u.uFlash.value = (.25 + Math.random() * .25) * (1 - .5 * W.day); W.static = .9; setTimeout(() => G.audio?.play('thunder', { gain: .5 }), 1200 + Math.random() * 1800); }
  u.uFlash.value = G.damp(u.uFlash.value * (Math.random() < .12 ? 1.3 : 1), 0, 5, dt);
  { const q = .5 + .5 * Math.sin(u.uTime.value * .075 - 1.2); W.squall = Math.max(W.storm || 0, G.smooth(.55, .95, q)); weather(); W.static = Math.max(0, (W.static || 0) - dt); }
  if (W.lampsDirty) W.refreshLamps();
  for (let k = falling.length - 1; k >= 0; k--) {
    const b = falling[k]; b.t += dt; const drop = 3.2 * b.t * b.t + 1.5 * b.t, s = G.smooth(0, 2, b.t); let gone = true;
    for (const i of b.inst) { const o = inst[i]; dummy.position.set(o.x, o.y - drop, o.z); dummy.rotation.set(b.tilt[0] * s, 0, b.tilt[1] * s); dummy.scale.set(o.w, o.h, o.d); dummy.updateMatrix(); if (o.y + o.h - drop > -2) gone = false; W.bMesh.setMatrixAt(i, gone ? zero : dummy.matrix); }
    W.bMesh.instanceMatrix.needsUpdate = true; if (Math.random() < dt * 24) G.fx?.dust(b.x + (Math.random() - .5) * b.w * 1.2, 2, b.z + (Math.random() - .5) * b.d * 1.2, 16);
    if (gone) falling.splice(k, 1);
  }
  W.near(cam, 0); W.far(cam);
};
/* the sharp shadow lies where the camera looks, mostly ahead of it, and moves in whole texels so that edges do not crawl while the camera does */
const nx = new T.Vector3(), ny = new T.Vector3(), nz = new T.Vector3(); W.AHEAD = 56;
W.near = (cam, y) => { const k = W.moon, c = k.shadow.camera, t = k.target.position, K = G.korea, ox = K?.on ? K.ox : 0, oz = K?.on ? K.oz : 0, e = cam.matrixWorld.elements, s = (c.right - c.left) / k.shadow.mapSize.x; nz.copy(W.sunAt).normalize(); nx.set(nz.z, 0, -nz.x).normalize(); ny.crossVectors(nz, nx);
  t.set(cam.position.x - e[8] * W.AHEAD, y ?? cam.position.y, cam.position.z - e[10] * W.AHEAD); const u = (t.x + ox) * nx.x + (t.z + oz) * nx.z, v = (t.x + ox) * ny.x + t.y * ny.y + (t.z + oz) * ny.z; t.addScaledVector(nx, Math.round(u / s) * s - u).addScaledVector(ny, Math.round(v / s) * s - v); k.position.copy(t).add(W.sunAt); k.target.updateMatrixWorld(); };
W.FAR = 950; const fa = new T.Vector3(1e9, 0, 0), fd = new T.Vector3(); let ft = 0; W.far = cam => { const L = W.sun2, K = G.korea; if (!L) return; const gx = cam.position.x + (K.on ? K.ox : 0), gz = cam.position.z + (K.on ? K.oz : 0); ft++; const mv = Math.hypot(gx - fa.x, gz - fa.z, cam.position.y - fa.y), re = L.userData.ox !== K.ox || L.userData.oz !== K.oz || L.userData.tod !== W.tod; if (!re && mv < 60 && ft < 45) return; ft = 0; fa.set(gx, cam.position.y, gz); L.userData.ox = K.ox; L.userData.oz = K.oz; L.userData.tod = W.tod; const y = K.on ? K.land(cam.position.x, cam.position.z) : 0; L.target.position.set(cam.position.x, y, cam.position.z); fd.copy(W.sunAt).normalize(); L.position.copy(L.target.position).addScaledVector(fd, 2000); L.target.updateMatrixWorld(); L.updateMatrixWorld(); L.shadow.needsUpdate = G.gfx.n('shadow') > 1024; };
W.reset = () => {
  falling.length = 0; rubbleN = 0; W.resetPower(); W.u.uAlert.value = 0; const q = new T.Quaternion(), m = new T.Matrix4();
  for (const b of W.buildings) if (!b.alive) { b.alive = true; b.hp = 160 + b.w * b.d * .5 + b.top * 3; }
  for (const b of W.buildings) if (b.play) b.hp = 160 + b.w * b.d * .5 + b.top * 3;
  inst.forEach((o, i) => W.bMesh.setMatrixAt(i, m.compose(new T.Vector3(o.x, o.y, o.z), q, new T.Vector3(o.w, o.h, o.d)))); W.bMesh.instanceMatrix.needsUpdate = true;
  for (let i = 0; i < rubbleMax; i++) W.rubble.setMatrixAt(i, zero); W.rubble.instanceMatrix.needsUpdate = true;
  for (const [mesh, src] of W.saved) { mesh.instanceMatrix.array.set(src); mesh.instanceMatrix.needsUpdate = true; } W.cars.forEach(c => c.sy = 1);
};

/* ---------- planar mirror ---------- */
const mir = new T.PerspectiveCamera(), rt = new T.WebGLRenderTarget(512, 288, { type: T.HalfFloatType });
W.u.uRefl.value = rt.texture;
W.renderMirror = (renderer, cam) => {
  const L = W.level;
  if (!W.u.uReflOn.value) return;
  const p = cam.getWorldPosition(new T.Vector3()), f = cam.getWorldDirection(new T.Vector3()), up = new T.Vector3(0, 1, 0).applyQuaternion(cam.quaternion);
  mir.position.set(p.x, 2 * L - p.y, p.z); mir.up.set(up.x, -up.y, up.z).negate(); mir.up.set(-up.x, up.y, -up.z); mir.up.set(up.x, -up.y, up.z).multiplyScalar(-1);
  mir.lookAt(p.x + f.x, 2 * L - p.y - f.y, p.z + f.z); mir.projectionMatrix.copy(cam.projectionMatrix); mir.updateMatrixWorld(); mir.matrixWorldInverse.copy(mir.matrixWorld).invert();
  W.u.uReflM.value.set(.5, 0, 0, .5, 0, .5, 0, .5, 0, 0, .5, .5, 0, 0, 0, 1).multiply(mir.projectionMatrix).multiply(mir.matrixWorldInverse);
  const hide = [W.water, W.rain, ...W.bush]; hide.forEach(o => o.visible = false); const sh = renderer.shadowMap.autoUpdate; renderer.shadowMap.autoUpdate = false; W.sky.position.copy(mir.position);
  renderer.setRenderTarget(rt); renderer.clear(); renderer.render(W.scene, mir); renderer.setRenderTarget(null);
  renderer.shadowMap.autoUpdate = sh; hide.forEach(o => o.visible = true); W.sky.position.copy(p);
};
W.setMirror = (w, h, on) => { rt.setSize(w, h); W.u.uReflOn.value = on ? 1 : 0; };

W.init = scene => {
  W.scene = scene; W.u.uNoise.value = G.noiseTex; W.resetPower();
  scene.fog = new T.FogExp2(0x06090c, .0017); 
  scene.add(W.hemi = new T.HemisphereLight(0x3a5262, 0x2e1c10, .5)); const up = W.up = new T.DirectionalLight(0xffa060, .22); up.position.set(-.5, -.75, .6); scene.add(up);
  const moon = W.moon = new T.DirectionalLight(0x9cc0e4, .95); moon.castShadow = true; moon.shadow.mapSize.set(2048, 2048); const c = moon.shadow.camera; c.left = c.bottom = -115; c.right = c.top = 115; c.far = 420; moon.shadow.bias = -.0006; moon.shadow.normalBias = .3; scene.add(moon, moon.target);
  /* a second, wider shadow for the streets beyond: redrawn now and then, joined to the near one in the shader. The light itself adds nothing */
  if (!T.ShaderChunk.lights_fragment_begin.includes('NUM_DIR_LIGHT_SHADOWS > 1')) { const L = T.ShaderChunk.lights_fragment_begin.split('\n'), i = L.findIndex(l => l.includes('directionalShadowMap[ i ]')), g = n => `getShadow( directionalShadowMap[ ${n} ], directionalLightShadows[ ${n} ].shadowMapSize, directionalLightShadows[ ${n} ].shadowIntensity, directionalLightShadows[ ${n} ].shadowBias, directionalLightShadows[ ${n} ].shadowRadius, vDirectionalShadowCoord[ ${n} ] )`; L[i] = `#if NUM_DIR_LIGHT_SHADOWS > 1\n#if UNROLLED_LOOP_INDEX == 0\nif ( directLight.visible && receiveShadow && dot( geometryNormal, directLight.direction ) > 0. ) { vec2 fs = abs( vDirectionalShadowCoord[ 0 ].xy / vDirectionalShadowCoord[ 0 ].w - .5 ); float fe = max( fs.x, fs.y ); directLight.color *= fe < .42 ? ${g(0)} : fe > .49 ? ${g(1)} : mix( ${g(0)}, ${g(1)}, ( fe - .42 ) / .07 ); }\n#endif\n#else\n${L[i]}\n#endif`; T.ShaderChunk.lights_fragment_begin = L.join('\n'); }
  const sun2 = W.sun2 = new T.DirectionalLight(0xffffff, 0); sun2.castShadow = true; sun2.shadow.mapSize.set(2048, 2048); { const c = sun2.shadow.camera; c.left = c.bottom = -W.FAR; c.right = c.top = W.FAR; c.near = 10; c.far = 4200; } sun2.shadow.bias = -.0009; sun2.shadow.normalBias = 1.4; sun2.shadow.autoUpdate = false; scene.add(sun2, sun2.target);
  const n0 = scene.children.length; layout(); buildings(); props(); ground(); quay(); country(); sky();
  W.rubble = new T.InstancedMesh(new T.DodecahedronGeometry(.6), new T.MeshStandardMaterial({ color: 0x4b4743, roughness: .95 }), rubbleMax); W.rubble.frustumCulled = false; W.rubble.receiveShadow = true; for (let i = 0; i < rubbleMax; i++) W.rubble.setMatrixAt(i, zero); scene.add(W.rubble);
  { const g = G.hangar.gantry(); g.position.set(44, 0, 452); scene.add(g); }
  W.own = scene.children.slice(n0);
  W.saved = [W.signMesh, W.carMesh, W.carLights, ...new Set(W.buildings.flatMap(b => b.props.map(p => p[0].m)))].map(m => [m, m.instanceMatrix.array.slice()]);
};
})();
