// tub.js : the cockpit's hard parts. Two side pods and arm rests on a floating seat; nothing but glass in front, so the pilot sees the ground between their feet
(() => {
const T = window.THREE, G = window.G, B = G.tub = {}, V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), FONT = '"Saira Condensed","IBM Plex Sans KR","Noto Sans CJK KR",sans-serif', PI2 = Math.PI / 2, ss = (a, b, x) => { x = G.clamp((x - a) / (b - a), 0, 1); return x * x * (3 - 2 * x); };

/* ---------- materials: grained soft-touch, powder-coated metal, rubber ---------- */
let M; const mats = () => {
  const r = G.rng(77), hide = G.canvas(512, 512, (c, w) => { c.fillStyle = '#808080'; c.fillRect(0, 0, w, w); for (let i = 0; i < 9000; i++) { const x = r() * w, y = r() * w, d = 1.6 + r() * 3.4, g = c.createRadialGradient(x, y, 0, x, y, d), v = r() < .6 ? 175 : 60; g.addColorStop(0, `rgba(${v},${v},${v},.55)`); g.addColorStop(1, `rgba(${v},${v},${v},0)`); c.fillStyle = g; c.fillRect(x - d, y - d, d * 2, d * 2); } });
  const coat = G.canvas(512, 512, (c, w) => { c.drawImage(G.noiseCanvas(512, 31, 64, 3), 0, 0); c.globalAlpha = .5; c.fillStyle = '#808080'; c.fillRect(0, 0, w, w); });
  const wear = G.canvas(1024, 1024, (c, w) => { c.fillStyle = '#d2d2d2'; c.fillRect(0, 0, w, w); c.globalAlpha = .30; c.globalCompositeOperation = 'multiply'; c.drawImage(G.noiseCanvas(512, 12, 4, 6), 0, 0, w, w); c.globalCompositeOperation = 'source-over'; for (let i = 0; i < 420; i++) { const x = r() * w, y = r() * w, a = r() * 6.28, l = 6 + r() ** 3 * 90; c.globalAlpha = .06 + r() * .20; c.strokeStyle = r() < .55 ? '#f6f4ee' : '#4c4740'; c.lineWidth = .6 + r() * 1.1; c.beginPath(); c.moveTo(x, y); c.lineTo(x + Math.cos(a) * l, y + Math.sin(a) * l); c.stroke(); } for (let i = 0; i < 90; i++) { c.globalAlpha = .25; c.fillStyle = '#f2efe6'; c.fillRect(r() * w, r() * w, 1 + r() * 4, 1 + r() * 3); } });
  const n1 = G.tex(G.normalFrom(hide, 1.6), false, true), n2 = G.tex(G.normalFrom(coat, 1.0), false, true), wm = G.tex(wear, true, true), rm = G.noiseTex;
  const m = (color, roughness, metalness, normalMap, k, o) => new T.MeshStandardMaterial({ color, roughness, metalness, normalMap, normalScale: new T.Vector2(k, k), vertexColors: true, side: T.DoubleSide, ...o });
  M = { soft: m(0x24292c, .86, .02, n1, .55), shell: m(0x8e989b, .50, .24, n2, .35, { map: wm }), plate: m(0x3a4246, .48, .42, n2, .30, { map: wm }), dark: m(0x15191b, .66, .3, n2, .3), rub: m(0x101315, .92, .02, n1, .4), bone: m(0xa9b0ae, .5, .22, n2, .25, { map: wm }), orange: m(0xb85a1e, .5, .15, n2, .2, { map: wm }), red: m(0x9c2416, .42, .1, n2, .15), steel: m(0xb4bcc0, .30, .95, n2, .12), leather: m(0x2f3538, .72, .02, n1, .8), glow: new T.MeshBasicMaterial({ color: new T.Color(.30, .42, .46) }), amber: new T.MeshBasicMaterial({ color: new T.Color(1.3, .62, .16) }) };
  return M;
};

/* ---------- surfaces ---------- */
/* rows of points: hard edges between columns, smooth along the rows. pick(j) names the material of the strip between column j and j + 1 */
const sheet = (k, rows, pick, closed) => {
  const m = rows[0].length, n = rows.length, by = new Map();
  for (let j = 0; j < (closed ? m : m - 1); j++) { const mt = pick(j); if (!mt) continue; if (!by.has(mt)) by.set(mt, [[], [], []]); const [P, N, U] = by.get(mt), j1 = (j + 1) % m, nor = [];
    for (let i = 0; i < n; i++) { const a = rows[Math.max(0, i - 1)], b = rows[Math.min(n - 1, i + 1)], t = V().subVectors(V(...b[j]).add(V(...b[j1])), V(...a[j]).add(V(...a[j1]))), e = V().subVectors(V(...rows[i][j1]), V(...rows[i][j])); nor.push(t.cross(e).normalize()); }
    let run = 0; for (let i = 0; i < n - 1; i++) { const a = rows[i][j], b = rows[i][j1], c = rows[i + 1][j], d = rows[i + 1][j1], len = V(...a).distanceTo(V(...c)) * .5 + V(...b).distanceTo(V(...d)) * .5, w = V(...a).distanceTo(V(...b)), u0 = run * k.s, u1 = (run + len) * k.s, v = w * k.s; run += len; P.push(...a, ...c, ...b, ...b, ...c, ...d); const A = nor[i].toArray(), C = nor[i + 1].toArray(); N.push(...A, ...C, ...A, ...A, ...C, ...C); U.push(u0, 0, u1, 0, u0, v, u0, v, u1, 0, u1, v); } }
  for (const [mt, [P, N, U]] of by) { const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(P, 3)); g.setAttribute('normal', new T.Float32BufferAttribute(N, 3)); g.setAttribute('uv', new T.Float32BufferAttribute(U, 2)); g.userData.keepUV = true; k.add(mt, g); }
};
const cap = (k, row, mt) => { const c = row.reduce((a, p) => a.add(V(...p)), V()).multiplyScalar(1 / row.length), P = [], n = V().subVectors(V(...row[1]), V(...row[0])).cross(V().subVectors(V(...row[row.length >> 1]), V(...row[0]))).normalize(), N = []; row.forEach((p, i) => { P.push(...p, ...row[(i + 1) % row.length], c.x, c.y, c.z); for (let q = 0; q < 3; q++) N.push(n.x, n.y, n.z); }); const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(P, 3)); g.setAttribute('normal', new T.Float32BufferAttribute(N, 3)); g.setAttribute('uv', new T.Float32BufferAttribute(new Float32Array(P.length / 3 * 2), 2)); k.add(mt, g); };
/* a bar of rectangular section with chamfered corners swept through points; w across, h towards the eye */
const spar = (k, pts, w, h, pick) => { const cv = new T.CatmullRomCurve3(pts.map(p => V(...p))), n = 26, rows = []; for (let i = 0; i <= n; i++) { const p = cv.getPoint(i / n), t = cv.getTangent(i / n), z = p.clone().negate().normalize(), x = V().crossVectors(t, z).normalize(), y = V().crossVectors(x, t).normalize(), c = Math.min(w, h) * .28; rows.push([[-w / 2, -h / 2], [w / 2, -h / 2], [w / 2, h / 2 - c], [w / 2 - c, h / 2], [-w / 2 + c, h / 2], [-w / 2, h / 2 - c]].map(q => p.clone().addScaledVector(x, q[0]).addScaledVector(y, q[1]).toArray())); } sheet(k, rows, pick, true); return cv; };

/* ---------- the console: one section, morphed from the dash in front to the bench at the side ---------- */
//             under        knee        lip                                          shelf       face        hood                                        shoulder     outside
const FRONT = [[.80, -1.03], [.66, -.57], [.478, -.478], [.458, -.458], [.464, -.426], [.478, -.417], [.672, -.405], [.700, -.226], [.664, -.209], [.662, -.194], [.690, -.183], [.86, -.237], [.97, -.32], [1.02, -1.03]];
const SIDE = [[.60, -1.03], [.51, -.70], [.462, -.622], [.446, -.602], [.452, -.558], [.466, -.548], [.722, -.524], [.752, -.470], [.742, -.462], [.744, -.448], [.768, -.440], [.85, -.462], [.90, -.52], [.92, -1.03]];
/* s: angle round the pilot up to a quarter turn, then metres straight back */
const at = (s, q, side = Math.sign(s) || 1) => { const a = Math.abs(s), f = ss(.30, .95, a), P = FRONT.map((p, i) => [p[0] + (SIDE[i][0] - p[0]) * f, p[1] + (SIDE[i][1] - p[1]) * f]); const an = Math.min(a, PI2), z = Math.max(0, a - PI2), S = Math.sin(an) * side, C = Math.cos(an); const [r, y] = Array.isArray(q) ? [P[q[0]][0] + (P[q[0] + 1][0] - P[q[0]][0]) * q[1], P[q[0]][1] + (P[q[0] + 1][1] - P[q[0]][1]) * q[1]] : P[q]; return [S * r, y, -C * r + z]; };
const END = PI2 + .46;

/* the frame of a plate lying on strip j of the console at s, u of the way across it */
const on = (s, j, u, lift = .003, turn = 0) => { const p = V(...at(s, [j, u])), t = V(...at(s + .02, [j, u], Math.sign(s) || 1)).sub(V(...at(s - .02, [j, u], Math.sign(s) || 1))).normalize(), f = V(...at(s, j + 1)).sub(V(...at(s, j))).normalize(); if (s < 0) t.negate(); if (Math.abs(s) < 1e-4) t.set(1, 0, 0); f.addScaledVector(t, -f.dot(t)).normalize(); const n = V().crossVectors(t, f).normalize(); if (n.y < 0 && j < 6) { t.negate(); n.negate(); } if (turn) { const q = new T.Quaternion().setFromAxisAngle(n, turn); t.applyQuaternion(q); f.applyQuaternion(q); } return new T.Matrix4().makeBasis(t, f, n).setPosition(p.addScaledVector(n, lift)); };
const facing = (az, el, r, up = 0) => { const d = V(Math.sin(az) * Math.cos(el), Math.sin(el), -Math.cos(az) * Math.cos(el)), n = d.clone().negate(), x = V().crossVectors(V(0, 1, 0), n).normalize(), y = V().crossVectors(n, x); return new T.Matrix4().makeBasis(x, y, n).setPosition(d.multiplyScalar(r)); };

/* the pods, the arm rests, the seat and the foot rests. Everything that can be pressed is added by desk.js */
B.make = cab => {
  mats(); B.M = M; const k = new G.Kit(7), A0 = 1.02;
  for (const s of [-1, 1]) {
    const rows = [], N = 40; for (let i = 0; i <= N; i++) { const a = s * (A0 + (END - A0) * i / N), nose = ss(0, .16, i / N); rows.push(FRONT.map((_, j) => { const p = at(a, j), c = at(a, 5); return [c[0] + (p[0] - c[0]) * (.72 + .28 * nose), j === 0 || j === 13 ? -.60 - .30 * nose : c[1] + (p[1] - c[1]) * (.72 + .28 * nose), p[2]]; })); }
    sheet(k, rows, j => [M.dark, M.dark, M.shell, M.shell, M.shell, M.plate, M.dark, M.dark, M.soft, M.soft, M.shell, M.shell, M.shell][j]); for (const r of [rows[0], rows[N]]) cap(k, r, M.shell);
    const line = (j, u, a0, a1, m, w, h, up = .0004, n = 40) => { let p; for (let i = 0; i <= n; i++) { const q = at(s * (a0 + (a1 - a0) * i / n), [j, u]); q[1] += up; if (p) k.beam(m, p, q, w, h); p = q; } };
    line(6, .55, A0 + .08, END - .03, M.glow, .0022, .0022); line(11, .5, A0 + .06, END, M.dark, .003, .003); line(3, .5, A0 + .06, END, M.orange, .0035, .0016, .0008);
    for (const a of [1.36, 1.72]) for (const j of [3, 4, 10, 11]) k.beam(M.dark, at(s * a, j), at(s * a, j + 1), .0024, .0024);
    // arm rest: a slim beam that carries the stick at its end and leaves the front open
    const P0 = [s * .392, -.625, .20], P1 = [s * .372, -.600, -.10], P2 = [s * .318, -.532, -.28], P3 = [s * .276, -.500, -.440]; spar2(k, [P0, P1, P2, P3], .092, .040, j => [M.dark, M.shell, M.plate, M.soft, M.plate, M.shell][j]);
    k.box(M.leather, .078, .024, .20, s * .383, -.584, .035, .09, s * .06, 0, .011); k.beam(M.dark, [s * .39, -.63, .10], [s * .50, -.74, .14], .05, .035); k.beam(M.steel, [s * .33, -.565, -.24], [s * .43, -.72, -.10], .014, .014); k.sph(M.dark, .016, s * .33, -.565, -.24); k.pipe(M.dark, [[s * .276, -.525, -.42], [s * .32, -.59, -.30], [s * .40, -.68, -.16], [s * .47, -.75, .0]], .0065, 30);
    // foot rest on its own strut
    k.box(M.shell, .150, .020, .330, s * .195, -.868, -.930, .52, 0, 0, .008); k.box(M.rub, .128, .012, .296, s * .195, -.856, -.923, .52, 0, 0, .005); for (let i = 0; i < 6; i++) { const f = (i - 2.5) * .044; k.box(M.steel, .112, .004, .006, s * .195, -.848 - f * -.497, -.919 + f * .868, .52, 0, 0, .001); } k.box(M.shell, .150, .060, .018, s * .195, -.965, -.775, .20, 0, 0, .006); k.beam(M.shell, [s * .195, -.905, -.93], [s * .15, -.965, -.45], .042, .030); k.beam(M.shell, [s * .15, -.965, -.45], [s * .13, -.93, -.10], .050, .034); k.sph(M.dark, .030, s * .15, -.965, -.45); k.beam(M.steel, [s * .195, -.890, -.86], [s * .150, -.930, -.55], .013, .013);
  }
  // pans either side of the seat close off the view of the machine's own chest
  for (const s of [-1, 1]) { k.box(M.plate, .26, .016, .66, s * .40, -.842, .12, 0, 0, s * .10, .006); k.box(M.shell, .012, .05, .66, s * .285, -.850, .12, 0, 0, 0, .004); for (let i = 0; i < 6; i++) k.box(M.dark, .17, .004, .010, s * .40, -.832, -.10 + i * .075, 0, 0, s * .10, 0); }
  /* ---- seat ---- */
  for (let i = 0; i < 4; i++) k.box(M.leather, .33, .075, .118, 0, -.822 + i * .012, .22 - i * .125, .12, 0, 0, .022); for (const s of [-1, 1]) { k.box(M.leather, .085, .12, .50, s * .205, -.785, .04, .10, 0, s * .25, .026); for (let i = 0; i < 5; i++) k.box(M.leather, .078, .125, .10, s * .20, -.66 + i * .135, .315 + i * .020, -.16, -s * .45, 0, .024); } for (let i = 0; i < 5; i++) k.box(M.leather, .30, .124, .08, 0, -.66 + i * .135, .345 + i * .020, -.16, 0, 0, .022);
  k.box(M.shell, .54, .05, .58, 0, -.885, .05, .08, 0, 0, .014); k.box(M.plate, .30, .07, .40, 0, -.925, .04, 0, 0, 0, .020); k.box(M.shell, .54, .80, .045, 0, -.34, .425, -.16, 0, 0, .016); k.box(M.leather, .24, .17, .08, 0, .05, .30, -.1, 0, 0, .028); for (const s of [-1, 1]) { k.box(M.leather, .06, .19, .17, s * .155, .045, .25, -.1, s * .32, 0, .022); k.box(M.shell, .022, .22, .20, s * .195, .04, .27, -.1, s * .32, 0, .007); k.beam(M.shell, [s * .24, -.90, .10], [s * .56, -.74, .16], .05, .04); k.box(M.orange, .006, .08, .05, s * .285, -.86, -.12, 0, 0, 0, .002); }
  const g = k.build(true); cab.add(g); return g;
};
/* a flat bar through points, its top always level */
const spar2 = (k, pts, w, h, pick) => { const cv = new T.CatmullRomCurve3(pts.map(p => V(...p))), n = 20, rows = [], up = V(0, 1, 0); for (let i = 0; i <= n; i++) { const p = cv.getPoint(i / n), t = cv.getTangent(i / n), x = V().crossVectors(t, up).normalize(), y = V().crossVectors(x, t).normalize(), c = h * .30, f = 1 - .18 * i / n; rows.push([[-w / 2 * .7, -h / 2], [w / 2 * .7, -h / 2], [w / 2, h / 2 - c], [w / 2 - c, h / 2], [-w / 2 + c, h / 2], [-w / 2, h / 2 - c]].map(q => p.clone().addScaledVector(x, q[0] * f).addScaledVector(y, q[1]).toArray())); } sheet(k, rows, pick, true); cap(k, rows[n], M.shell); };
B.on = on;
})();
