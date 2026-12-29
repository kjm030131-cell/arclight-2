// core.js : shared namespace, maths helpers, geometry kit, procedural textures and materials
(() => {
const T = window.THREE;
const G = window.G = { time: 0, enemies: [], shots: [], quality: 'high', touch: false };
/* three.js copies userData by writing it out as text, and a picture kept in there is packed as a whole PNG each time: 60 ms for one hit on the armour. Plain facts are copied, things are not */
{ const plain = (v, d) => v === null || typeof v !== 'object' ? (typeof v === 'function' ? undefined : v) : v.isTexture || v.isMaterial || v.isObject3D || v.isBufferGeometry || v.isBufferAttribute || v instanceof Map || v instanceof Set || v instanceof Element || d > 5 ? undefined : ArrayBuffer.isView(v) ? undefined : Array.isArray(v) ? v.map(x => plain(x, d + 1) ?? null) : Object.fromEntries(Object.entries(v).map(([k, x]) => [k, plain(x, d + 1)]).filter(e => e[1] !== undefined));
  for (const C of [T.Material, T.Object3D]) { const copy = C.prototype.copy; C.prototype.copy = function (o, ...a) { const u = o.userData; o.userData = {}; try { copy.call(this, o, ...a); } finally { o.userData = u; } this.userData = u ? plain(u, 0) || {} : {}; return this; }; } }

G.clamp = (v, a, b) => v < a ? a : v > b ? b : v;
G.lerp = (a, b, t) => a + (b - a) * t;
G.damp = (a, b, k, dt) => a + (b - a) * (1 - Math.exp(-k * dt));
G.smooth = (a, b, v) => { const t = G.clamp((v - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); };
G.wrap = a => { a = (a + Math.PI) % (Math.PI * 2); return (a < 0 ? a + Math.PI * 2 : a) - Math.PI; };
G.rand = (a = 1, b) => b === undefined ? Math.random() * a : a + Math.random() * (b - a);
G.pick = a => a[Math.random() * a.length | 0];
G.rng = seed => () => { seed |= 0; seed = seed + 0x6D2B79F5 | 0; let t = Math.imul(seed ^ seed >>> 15, 1 | seed); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
G.fwd = (yaw, pitch = 0, out = new T.Vector3()) => out.set(-Math.sin(yaw) * Math.cos(pitch), Math.sin(pitch), -Math.cos(yaw) * Math.cos(pitch));
G.yawTo = (dx, dz) => Math.atan2(-dx, -dz);

/* ---------- procedural textures ---------- */
G.canvas = (w, h, draw) => { const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h); return c; };
G.tex = (c, srgb = true, repeat = false) => { const t = new T.CanvasTexture(c); if (srgb) t.colorSpace = T.SRGBColorSpace; if (repeat) t.wrapS = t.wrapT = T.RepeatWrapping; t.anisotropy = 4; return t; };

// tileable value noise, several octaves, used by smoke, asphalt and clouds
G.noiseCanvas = (size, seed = 1, base = 4, oct = 5) => {
  const r = G.rng(seed), out = new Float32Array(size * size);
  let amp = 0.5;
  for (let o = 0, f = base; o < oct; o++, f *= 2, amp *= 0.5) {
    const g = new Float32Array(f * f).map(() => r());
    for (let y = 0; y < size; y++) for (let x = 0; x < size; x++) {
      const u = x / size * f, v = y / size * f, i = u | 0, j = v | 0;
      let a = u - i, b = v - j; a = a * a * (3 - 2 * a); b = b * b * (3 - 2 * b);
      const i1 = (i + 1) % f, j1 = (j + 1) % f;
      out[y * size + x] += amp * ((g[j * f + i] * (1 - a) + g[j * f + i1] * a) * (1 - b) + (g[j1 * f + i] * (1 - a) + g[j1 * f + i1] * a) * b);
    }
  }
  return G.canvas(size, size, c => {
    const im = c.createImageData(size, size);
    for (let i = 0; i < out.length; i++) { const v = out[i] * 255; im.data[i * 4] = im.data[i * 4 + 1] = im.data[i * 4 + 2] = v; im.data[i * 4 + 3] = 255; }
    c.putImageData(im, 0, 0);
  });
};

G.normalFrom = (cv, strength) => {
  const w = cv.width, h = cv.height, s = cv.getContext('2d').getImageData(0, 0, w, h).data;
  return G.canvas(w, h, c => {
    const im = c.createImageData(w, h), at = (x, y) => s[(((y + h) % h) * w + (x + w) % w) * 4] / 255;
    for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
      const dx = (at(x - 1, y) - at(x + 1, y)) * strength, dy = (at(x, y + 1) - at(x, y - 1)) * strength, l = 1 / Math.hypot(dx, dy, 1), i = (y * w + x) * 4;
      im.data[i] = (dx * l * .5 + .5) * 255; im.data[i + 1] = (-dy * l * .5 + .5) * 255; im.data[i + 2] = (l * .5 + .5) * 255; im.data[i + 3] = 255;
    }
    c.putImageData(im, 0, 0);
  });
};

/* ---------- geometry kit: collects parts per material, merges into a few meshes ---------- */
const boxUV = (g, s) => {
  const p = g.attributes.position, n = g.attributes.normal, uv = new Float32Array(p.count * 2);
  for (let i = 0; i < p.count; i++) {
    const x = p.getX(i), y = p.getY(i), z = p.getZ(i), ax = Math.abs(n.getX(i)), ay = Math.abs(n.getY(i)), az = Math.abs(n.getZ(i));
    if (ax >= ay && ax >= az) { uv[i * 2] = z * s; uv[i * 2 + 1] = y * s; }
    else if (ay >= az) { uv[i * 2] = x * s; uv[i * 2 + 1] = z * s; }
    else { uv[i * 2] = x * s; uv[i * 2 + 1] = y * s; }
  }
  g.setAttribute('uv', new T.BufferAttribute(uv, 2));
};
const M4 = new T.Matrix4(), Q = new T.Quaternion(), E = new T.Euler();
G.Kit = class {
  constructor(uvScale = 0.16) { this.parts = new Map(); this.s = uvScale; }
  add(mat, geo, x = 0, y = 0, z = 0, rx = 0, ry = 0, rz = 0, sx = 1, sy = 1, sz = 1) {
    let g = geo.index ? geo.toNonIndexed() : geo;
    { // machined edges catch the light: bevel faces are paler, each part has its own slight tint
      const n = g.attributes.normal, c = new Float32Array(n.count * 3), tint = .9 + Math.random() * .2, bev = geo.userData.bev; for (let i = 0; i < n.count; i++) { const z = Math.abs(n.getZ(i)), v = bev && z > .3 && z < .95 ? tint * 2.1 : tint; c[i * 3] = c[i * 3 + 1] = c[i * 3 + 2] = v; } g.setAttribute('color', new T.BufferAttribute(c, 3)); }
    for (const k of Object.keys(g.attributes)) if (k !== 'color' && k !== 'position' && k !== 'normal' && k !== 'uv') g.deleteAttribute(k);
    if (!geo.userData.keepUV) boxUV(g, this.s);
    M4.compose(new T.Vector3(x, y, z), Q.setFromEuler(E.set(rx, ry, rz)), new T.Vector3(sx, sy, sz));
    g.applyMatrix4(M4);
    if (sx * sy * sz < 0) for (const a of Object.values(g.attributes)) {
      const n = a.itemSize, d = a.array;
      for (let i = 0; i < a.count; i += 3) for (let k = 0; k < n; k++) { const t = d[(i + 1) * n + k]; d[(i + 1) * n + k] = d[(i + 2) * n + k]; d[(i + 2) * n + k] = t; }
    }
    if (!this.parts.has(mat)) this.parts.set(mat, []);
    this.parts.get(mat).push(g);
    return this;
  }
  // chamfered box
  box(mat, w, h, d, x, y, z, rx, ry, rz, b) {
    b = b === undefined ? Math.min(w, h, d) * 0.12 : b;
    return this.plate(mat, [[-w / 2, -h / 2], [w / 2, -h / 2], [w / 2, h / 2], [-w / 2, h / 2]], d, x, y, z, rx, ry, rz, b);
  }
  // bevelled extruded polygon (points in XY, extruded along Z, centred)
  plate(mat, pts, d, x, y, z, rx, ry, rz, b = 0.08, sx = 1) {
    let cx = 0, cy = 0; for (const p of pts) { cx += p[0] / pts.length; cy += p[1] / pts.length; }
    const s = new T.Shape();
    pts.forEach((p, i) => { const vx = p[0] - cx, vy = p[1] - cy, l = Math.hypot(vx, vy) || 1, k = Math.max(0.2, 1 - b * 1.3 / l); s[i ? 'lineTo' : 'moveTo'](cx + vx * k, cy + vy * k); });
    s.closePath();
    const g = new T.ExtrudeGeometry(s, { depth: Math.max(0.001, d - 2 * b), bevelEnabled: b > 0, bevelThickness: b, bevelSize: b, bevelSegments: 1, steps: 1 });
    g.translate(0, 0, -(d - 2 * b) / 2); g.userData.bev = b > .02;
    return this.add(mat, g, x, y, z, rx, ry, rz, sx);
  }
  cyl(mat, r1, r2, h, x, y, z, rx, ry, rz, seg = 16, open = false) { return this.add(mat, new T.CylinderGeometry(r1, r2, h, seg, 1, open), x, y, z, rx, ry, rz); }
  sph(mat, r, x, y, z, sx = 1, sy = 1, sz = 1, seg = 16) { return this.add(mat, new T.SphereGeometry(r, seg, seg * .75 | 0), x, y, z, 0, 0, 0, sx, sy, sz); }
  tor(mat, r, t, x, y, z, rx, ry, rz, arc = Math.PI * 2, seg = 24) { return this.add(mat, new T.TorusGeometry(r, t, 8, seg, arc), x, y, z, rx, ry, rz); }
  // beam of box section between two points
  beam(mat, a, b, w, h) {
    const A = new T.Vector3(...a), B = new T.Vector3(...b), L = A.distanceTo(B);
    const g = new T.BoxGeometry(w, h, L), m = new T.Matrix4().lookAt(A, B, new T.Vector3(0, 1, 0.001)).setPosition(A.clone().add(B).multiplyScalar(.5));
    boxUV(g, this.s); const n = g.toNonIndexed(); n.applyMatrix4(m); n.userData.keepUV = true;
    return this.add(mat, n);
  }
  pipe(mat, pts, r, seg = 24) { return this.add(mat, new T.TubeGeometry(new T.CatmullRomCurve3(pts.map(p => new T.Vector3(...p))), seg, r, 7)); }
  decal(i, w, h, x, y, z, rx, ry, rz) { const g = new T.PlaneGeometry(w, h).toNonIndexed(), u = g.attributes.uv; for (let k = 0; k < u.count; k++) u.setXY(k, (i % 4 + u.getX(k)) / 4, 1 - ((i / 4 | 0) + 1 - u.getY(k)) / 2); g.userData.keepUV = true; return this.add(G.mat.decal, g, x, y, z, rx, ry, rz); }
  build(shadow = true) {
    const g = new T.Group();
    for (const [mat, list] of this.parts) { const m = new T.Mesh(T.mergeGeometries(list), mat); m.castShadow = shadow && !mat.isMeshBasicMaterial; m.receiveShadow = shadow; g.add(m); }
    return g;
  }
};

/* ---------- materials ---------- */
G.initMaterials = () => {
  const r = G.rng(7);
  const panel = G.canvas(512, 512, (c, w) => {
    c.fillStyle = '#bbb'; c.fillRect(0, 0, w, w);
    const cut = (x, y, a, b, d) => {
      if (d > 0 && (a > 70 || b > 70) && r() > .12) { const k = .3 + r() * .4; if (a > b) { cut(x, y, a * k, b, d - 1); cut(x + a * k, y, a * (1 - k), b, d - 1); } else { cut(x, y, a, b * k, d - 1); cut(x, y + b * k, a, b * (1 - k), d - 1); } return; }
      const v = 175 + r() * 26 | 0; c.fillStyle = `rgb(${v},${v},${v})`; c.fillRect(x, y, a, b);
      c.strokeStyle = '#444'; c.lineWidth = 2.5; c.strokeRect(x + .5, y + .5, a, b);
      if (a > 44 && b > 44) for (const [px, py] of [[9, 9], [a - 9, 9], [9, b - 9], [a - 9, b - 9]]) { c.fillStyle = '#666'; c.beginPath(); c.arc(x + px, y + py, 2.4, 0, 7); c.fill(); }
      if (r() < .16 && a > 60 && b > 40) for (let i = 0; i < 5; i++) { c.fillStyle = '#555'; c.fillRect(x + a * .25, y + b * .3 + i * 6, a * .5, 3); }
    };
    cut(0, 0, w, w, 5);
  });
  // factory finish for the lead machines: fine shut lines, flush fasteners, service ports, almost no wear
  const fine = G.canvas(1024, 1024, (c, w) => { const q = G.rng(21); c.fillStyle = '#c4c4c4'; c.fillRect(0, 0, w, w); const cut = (x, y, a, b, d) => { if (d > 0 && (a > 150 || b > 150) && q() > .1) { const k = .32 + q() * .36; if (a > b) { cut(x, y, a * k, b, d - 1); cut(x + a * k, y, a * (1 - k), b, d - 1); } else { cut(x, y, a, b * k, d - 1); cut(x, y + b * k, a, b * (1 - k), d - 1); } return; } const v = 190 + q() * 14 | 0; c.fillStyle = `rgb(${v},${v},${v})`; c.fillRect(x, y, a, b); const n = Math.min(26, a * .2, b * .2), m = q() < .5; c.strokeStyle = '#3c3c3c'; c.lineWidth = 2.4; c.beginPath(); c.moveTo(x + (m ? n : 0), y); c.lineTo(x + a, y); c.lineTo(x + a, y + b - (m ? n : 0)); c.lineTo(x + a - (m ? n : 0), y + b); c.lineTo(x, y + b); c.lineTo(x, y + (m ? n : 0)); c.closePath(); c.stroke(); if (a > 110 && b > 90) { if (q() < .3) { c.strokeStyle = '#666'; c.lineWidth = 1.6; c.strokeRect(x + a * .3, y + b * .3, 34, 20); } if (q() < .35) for (let i = 0; i < 3; i++) { c.fillStyle = '#777'; c.beginPath(); c.arc(x + 16 + i * 13, y + b - 15, 2, 0, 7); c.fill(); } if (q() < .2) for (let i = 0; i < 4; i++) { c.fillStyle = '#555'; c.fillRect(x + a * .55, y + b * .35 + i * 8, a * .28, 3); } } }; cut(0, 0, w, w, 6); });
  const grimeSrc = G.noiseCanvas(512, 3, 4, 6);
  const wear = G.canvas(512, 512, (c, w) => {
    c.drawImage(grimeSrc, 0, 0); c.globalCompositeOperation = 'soft-light'; c.drawImage(panel, 0, 0); c.globalCompositeOperation = 'source-over';
    const im = c.getImageData(0, 0, w, w), d = im.data;
    for (let i = 0; i < d.length; i += 4) { const v = G.clamp((d[i] - 70) * 1.25 + 95, 0, 255); d[i] = d[i + 1] = d[i + 2] = v; }
    c.putImageData(im, 0, 0);
    for (let i = 0; i < 260; i++) { const x = r() * w, y = r() * w, l = 4 + r() * 26; c.strokeStyle = `rgba(${r() < .5 ? '20,16,12' : '235,235,225'},${.1 + r() * .3})`; c.lineWidth = .6 + r() * 1.4; c.beginPath(); c.moveTo(x, y); c.lineTo(x + (r() - .5) * 8, y + l); c.stroke(); }
  });
  const map = G.tex(wear, true, true), normalMap = G.tex(G.normalFrom(panel, 1.6), false, true), roughnessMap = G.tex(grimeSrc, false, true);
  G.noiseTex = G.tex(grimeSrc, false, true);
  const std = (color, metalness, roughness, o = {}) => new T.MeshStandardMaterial({ color, metalness, roughness, map, normalMap, roughnessMap, normalScale: new T.Vector2(.8, .8), vertexColors: true, ...o });
  const fineC = G.canvas(1024, 1024, (c, w) => { c.drawImage(fine, 0, 0); c.globalAlpha = .55; c.globalCompositeOperation = 'soft-light'; c.drawImage(grimeSrc, 0, 0, w, w); c.globalCompositeOperation = 'source-over'; const q = G.rng(5); for (let i = 0; i < 520; i++) { const x = q() * w, y = q() * w, l = 4 + q() * 34; c.globalAlpha = .1 + q() * .3; c.strokeStyle = q() < .6 ? '#4a3a2a' : '#f2eee4'; c.lineWidth = .7 + q() * 1.8; c.beginPath(); c.moveTo(x, y); c.lineTo(x + (q() - .5) * 9, y + l); c.stroke(); } for (let i = 0; i < 46; i++) { const x = q() * w, y = q() * w, r0 = 14 + q() * 46, g = c.createRadialGradient(x, y, 0, x, y, r0); g.addColorStop(0, 'rgba(92,66,40,.5)'); g.addColorStop(1, 'rgba(92,66,40,0)'); c.globalAlpha = .5; c.fillStyle = g; c.fillRect(x - r0, y - r0, r0 * 2, r0 * 2); } }), fMap = G.tex(fineC, true, true), fNor = G.fineN = G.tex(G.normalFrom(fine, 1.1), false, true), fRgh = G.tex(G.canvas(512, 512, (c, w) => { c.fillStyle = '#c8c8c8'; c.fillRect(0, 0, w, w); c.globalAlpha = .3; c.drawImage(grimeSrc, 0, 0); }), false, true); for (const t of [fMap, fNor, fRgh]) { t.repeat.set(.62, .62); t.anisotropy = 8; }
  const cleanC = G.canvas(1024, 1024, (c, w) => { c.fillStyle = '#c2c2c2'; c.fillRect(0, 0, w, w); c.globalAlpha = .5; c.globalCompositeOperation = 'soft-light'; c.drawImage(grimeSrc, 0, 0, w, w); c.globalCompositeOperation = 'source-over'; const q = G.rng(9); for (let i = 0; i < 260; i++) { const x = q() * w, y = q() * w, l = 4 + q() * 40; c.globalAlpha = .06 + q() * .2; c.strokeStyle = q() < .6 ? '#4a3a2a' : '#f4f1e8'; c.lineWidth = .7 + q() * 1.5; c.beginPath(); c.moveTo(x, y); c.lineTo(x + (q() - .5) * 7, y + l); c.stroke(); } for (let i = 0; i < 70; i++) { c.globalAlpha = .35 + q() * .4; c.fillStyle = q() < .7 ? '#3d3a36' : '#8a7a60'; c.beginPath(); const x = q() * w, y = q() * w, r = 1.5 + q() * 5; for (let j = 0; j < 7; j++) { const a = j / 7 * 6.28, d = r * (.5 + q() * .8); c.lineTo(x + Math.cos(a) * d, y + Math.sin(a) * d * .7); } c.fill(); } }), pMap = G.tex(cleanC, true, true); pMap.repeat.set(.55, .55); pMap.anisotropy = 8;
  const coat = (color, metalness, roughness) => new T.MeshStandardMaterial({ color, metalness, roughness, map: pMap, roughnessMap: fRgh, vertexColors: true, envMapIntensity: 1.25 });
  const lamp = (c, k) => new T.MeshBasicMaterial({ color: new T.Color(c).multiplyScalar(k) });
  G.mat = {
    milk: coat(0xb6b3ab, .12, .55), ivory: coat(0xa39f95, .16, .58), navy: coat(0x1d2b45, .3, .55), coal: coat(0x24282d, .4, .58), tealc: coat(0x14474e, .3, .55), sandc: coat(0x8f8468, .12, .62), wine: coat(0x661a22, .3, .5), onyx: coat(0x23252b, .5, .45), steelg: coat(0x4a5058, .4, .55), gold: coat(0x9a6c26, .75, .42), cyan: lamp(0x4fd2ff, 2.6), ember: lamp(0xff2a22, 3.4),
    night: coat(0x27313e, .32, .62), pearl: coat(0x83898c, .14, .6), gilt: coat(0x8a6a36, .7, .52), petrol: coat(0x15424a, .3, .58), copperc: coat(0x96502c, .6, .52), dune: coat(0x7f765f, .1, .66), graph: coat(0x2a2f33, .4, .62), signal: coat(0xa8431b, .15, .6), basalt: coat(0x434a52, .3, .64), oxide: coat(0x66231a, .2, .62), ice: lamp(0x9fe4ff, 2.6), celadon: std(0x8fa39a, .35, .72), teal: std(0x3a3f43, .28, .78), copper: std(0x6f7476, .55, .62), ink: std(0x323a43, .42, .6), ash: std(0x858a8b, .3, .62), smoke: std(0x4d4757, .55, .5), ochre: std(0x5e2f1c, .4, .62), sand: std(0x7d7263, .15, .7), volt: lamp(0xc9b8ff, 2.2), silver: std(0xa9adb0, .85, .32), slate: std(0x4a453d, .22, .84), iron: std(0x25292c, .6, .72), dark: std(0x121416, .5, .85), brass: std(0x8c7a52, .6, .6), red: std(0x7c2c1e, .3, .7),
    bone: std(0x8f8265, .2, .82), rust: std(0x565842, .3, .82), black: std(0x1b1d1c, .5, .75), wood: std(0x41432f, .25, .85), steel: std(0x9aa4a8, .95, .38), pale: std(0xb9bab2, .2, .75),
    decal: new T.MeshStandardMaterial({ map: G.tex(G.canvas(1024, 256, c => { const cell = (i, f) => { c.save(); c.translate(i % 4 * 256, (i / 4 | 0) * 128); c.beginPath(); c.rect(2, 2, 252, 124); c.clip(); c.fillStyle = '#d8d6c8'; c.textAlign = 'center'; c.textBaseline = 'middle'; f(); c.restore(); }, t = (s, y, z) => { c.font = `700 ${z}px "Saira Condensed","Arial Narrow",sans-serif`; c.fillText(s, 128, y); };
      cell(0, () => t('07', 68, 132)); cell(1, () => { t('TERRA', 40, 62); t('ARMOR', 94, 50); }); cell(2, () => { c.strokeStyle = '#d8d6c8'; c.lineWidth = 5; c.strokeRect(10, 24, 236, 80); t('NO STEP', 66, 58); }); cell(3, () => { for (let k = -2; k < 9; k++) { c.fillStyle = k % 2 ? '#141414' : '#c79a3c'; c.beginPath(); c.moveTo(k * 34, 128); c.lineTo(k * 34 + 34, 128); c.lineTo(k * 34 + 90, 0); c.lineTo(k * 34 + 56, 0); c.fill(); } }); cell(4, () => { c.fillStyle = '#d9a045'; t('DANGER', 38, 58); t('JET BLAST', 92, 46); }); cell(5, () => { c.fillStyle = '#d9a045'; c.beginPath(); c.moveTo(128, 10); c.lineTo(200, 118); c.lineTo(56, 118); c.fill(); c.fillStyle = '#17191b'; t('!', 78, 84); }); cell(6, () => { for (let k = 0; k < 5; k++) t(['LIFT PT 04  MAX 38T', 'HYD 280 BAR', 'INSPECT Q-114', 'GND BEFORE SERVICE', 'NLX 2291-07'][k], 18 + k * 23, 20); }); cell(7, () => { t('ECLIPSE', 52, 56); t('URIEL FLIGHT', 98, 34); }); }), true), transparent: true, roughness: .85, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2, vertexColors: false }),
    glass: new T.MeshStandardMaterial({ color: 0x0b1a1c, metalness: .9, roughness: .08 }),
    arcA: lamp(0xffd9a0, 5.5), arcB: lamp(0xc8b8ff, 5.5), amber: lamp(0xffa030, 5), white: lamp(0xfff0d0, 5), blue: lamp(0x59b8ff, 5), vermil: lamp(0xff3a18, 6), green: lamp(0xffcf8a, 2.6), hot: lamp(0xff6a22, 3), hot2: lamp(0xffb36a, 2.2), lens: new T.MeshStandardMaterial({ color: 0x05080a, metalness: 1, roughness: .06 })
  };
};
})();
