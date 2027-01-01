// swiftcab.js : what only the SWIFT has round its pilot. Shaped in Blender (tools/blender/swiftcab.py). Walls of its own, a change-over lever that follows the folding,
// a repeater that shows the shape and the heat of the hull, and a canopy arch that runs forward over the pilot as the machine becomes an aircraft
(() => {
const T = window.THREE, G = window.G, P = G.player, K = G.cockpit, S = G.swift, D = window.SWIFTCAB, sm = G.smooth, cl = G.clamp; if (!D || !S || !S.unpack) return;
const X = G.swiftcab = { on: false }, FONT = '"Pretendard","IBM Plex Sans KR","Noto Sans CJK KR",sans-serif'; let g = null, scr, tk = 0, was = -1, heat = 0; const trims = [];
const make = () => {
  const geo = S.unpack(D, {}), M = { ...S.coats() }, tint = (b, c, me, ro) => { const q = M[b].clone(); q.color.set(c); q.metalness = me; q.roughness = ro; return q; }, _ = Object.assign(M, { O: tint('T', 0xb07a48, .95, .34), Y: tint('H', 0xb98a1e, .05, .5), E: tint('H', 0x33485c, .05, .5), K: tint('H', 0x15171a, .0, .82) }), one = (n, s = 1) => { const o = new T.Group(); for (const d of geo[n]) { const m = new T.Mesh(S.shape(d, s), M[d.m] || M.D); m.castShadow = m.receiveShadow = d.m !== 'L'; o.add(m); } return o; };
  g = { hull: new T.Group(), cab: new T.Group() }; g.hull.scale.setScalar(.1); g.cab.scale.setScalar(.1);
  g.sill = new T.Group(); g.sill.add(one('sill', 1), one('sill', -1)); g.bow = one('bow'); g.hull.add(g.sill, g.bow);
  g.quad = one('quad'); g.lever = one('lever'); g.lever.position.set(0, .30, -.05); g.quad.add(g.lever); g.quad.position.set(0, -5.25, -4.35); g.quad.rotation.x = .18; g.quad.scale.setScalar(.56);
  g.gauge = one('gauge'); g.gauge.position.set(5.9, -3.4, -4.35); g.gauge.rotation.set(-.80, -.90, .0, 'YXZ'); g.gauge.scale.setScalar(.47); g.cab.add(g.quad, g.gauge);
  { const F = [[1.75, .95], [1.35, 1.30], [-1.35, 1.30], [-1.75, .95], [-1.90, -.60], [-1.20, -1.25], [1.20, -1.25], [1.90, -.60]], sh = new T.Shape(F.map(p => new T.Vector2(p[0] * .93, p[1] * .91))), e = new T.ShapeGeometry(sh), p = e.attributes.position, u = e.attributes.uv; for (let i = 0; i < p.count; i++) u.setXY(i, p.getX(i) / 3.8 + .5, (p.getY(i) + 1.25) / 2.55);
    const c = document.createElement('canvas'); c.width = 608; c.height = 408; scr = { c, x: c.getContext('2d'), t: G.tex(c) }; scr.t.anisotropy = 4; const m = new T.Mesh(e, new T.MeshBasicMaterial({ map: scr.t, color: new T.Color(.95, .95, .95) })); m.position.z = .02; g.gauge.add(m); }
  K.hull.add(g.hull); K.cab.add(g.cab);
  /* the seat shells and brackets take the colours of the machine */
  const want = { 0x9aa3a5: [0xd4d2cc, .40, .1], 0xa9b0ae: [0xdedcd6, .38, .1], 0x4a545a: [0x17191d, .36, .35], 0xb85a1e: [0xa80b16, .30, .45] }, seen = new Set(); K.cab.traverse(o => { const m = o.material; if (!m || !m.color || seen.has(m)) return; seen.add(m); const w = want[m.color.getHex()]; if (w) trims.push({ m, a: [m.color.clone(), m.roughness, m.metalness], b: [new T.Color(w[0]), w[1], w[2]] }); });
};
const dress = on => { X.on = on; if (!g) { if (!on) return; make(); } g.hull.visible = g.cab.visible = on; for (const { m, a, b } of trims) { const q = on ? b : a; m.color.copy(q[0]); m.roughness = q[1]; m.metalness = q[2]; } };
/* the repeater: the machine from above, drawn from the angle its wings really stand at */
const draw = () => {
  const { c, x, t } = scr, W = 608, H = 408, f = P.form, air = S.air(), ICE = '#dcebee', BL = '#8fdcec', AM = '#ffab47', hot = cl(heat / 900, 0, 1); x.setTransform(1, 0, 0, 1, 0, 0); x.fillStyle = '#04080b'; x.fillRect(0, 0, W, H);
  if (P.boot < 2) { t.needsUpdate = true; return; } x.fillStyle = 'rgba(120,196,214,.06)'; for (let i = 0; i < W; i += 24) x.fillRect(i, 0, 1, H); for (let i = 0; i < H; i += 24) x.fillRect(0, i, W, 1);
  x.save(); x.translate(178, 214); x.rotate(cl(P.roll || 0, -.5, .5)); x.lineJoin = 'round'; x.lineWidth = 3.5; x.strokeStyle = BL; const fill = `rgba(${Math.round(60 + 190 * hot)},${Math.round(130 - 40 * hot)},${Math.round(160 - 130 * hot)},.30)`; x.fillStyle = fill; const poly = L => { x.beginPath(); L.forEach((p, i) => i ? x.lineTo(...p) : x.moveTo(...p)); x.closePath(); x.fill(); x.stroke(); };
  for (const s of [-1, 1]) { const a = (1 - f) * 1.25; x.save(); x.translate(s * 26, -6); x.rotate(s * a); poly([[0, -26], [s * 78, 18], [s * 126, 52], [s * 122, 66], [s * 70, 44], [0, 40]]); x.restore(); const l = 62 + 74 * f; poly([[s * 8, 44], [s * 30, 44], [s * (32 + 6 * (1 - f)), 44 + l], [s * 12, 50 + l]]); x.fillStyle = f > .8 && P.boosting ? 'rgba(143,220,236,.9)' : fill; if (f > .8) { x.beginPath(); x.moveTo(s * 14, 54 + l); x.lineTo(s * 31, 54 + l); x.lineTo(s * 22, 66 + l + (P.boosting ? 26 + 8 * Math.sin(G.time * 40) : 8)); x.fill(); } x.fillStyle = fill; }
  poly([[0, -58 - 92 * f], [15, -44 - 20 * f], [30, -18], [30, 46], [-30, 46], [-30, -18], [-15, -44 - 20 * f]]); x.restore();
  x.textAlign = 'left'; const line = (n, v, y, col = ICE) => { x.fillStyle = '#7f979f'; x.font = `600 23px ${FONT}`; x.fillText(n, 352, y); x.fillStyle = col; x.font = `700 40px ${FONT}`; x.fillText(v, 352, y + 41); };
  const nm = f <= 0 ? '인간형' : f >= 1 ? '비행형' : '변형 중'; x.fillStyle = f > 0 && f < 1 ? AM : air ? BL : 'rgba(220,235,238,.16)'; x.beginPath(); x.roundRect(348, 46, 196, 54, 8); x.fill(); x.fillStyle = f > 0 && f < 1 || air ? '#04080b' : ICE; x.font = `700 34px ${FONT}`; x.textAlign = 'center'; x.fillText(nm, 446, 86); x.textAlign = 'left';
  line('마하', (P.vel.length() / 340).toFixed(2), 138); line('날개 각도', `${Math.round(72 - 72 * f)}°`, 218); line('선체 온도', `${Math.round(heat).toLocaleString()}°C`, 298, heat > 600 ? '#ff5a42' : heat > 250 ? AM : ICE);
  x.fillStyle = 'rgba(220,235,238,.16)'; x.fillRect(64, 372, 228, 8); x.fillStyle = f > 0 && f < 1 ? AM : BL; x.fillRect(64, 372, 228 * f, 8); t.needsUpdate = true;
};
const up0 = K.update; K.update = (dt, cam) => {
  const on = S.me(); if (on !== X.on && K.cab) dress(on); up0(dt, cam); if (!on || !g) return; const f = P.form, a = sm(.15, .95, f);
  g.bow.position.z = 9.5 - 21.5 * a; g.bow.visible = true; g.sill.position.set(0, -.9 + 1.0 * a, 2.2 - 2.2 * a); g.lever.rotation.x = .55 - 1.15 * sm(0, .35, P.formOn ? Math.max(f, .02) : f);
  if (a >= 1 && was < 1 && was >= 0) { K.knock?.(.5); G.audio.play('clang', { gain: .35, rate: 1.5 }); } was = a;
  heat = G.damp(heat, G.saga?.seq?.k === 'down' ? Math.max(0, (G.orbit.heat.value || 0) * 1620) : Math.max(G.orbit.on ? -60 : 15, Math.min(420, (G.aero?.temp ?? 15))), 1.5, dt);
  if ((tk -= dt) < 0) { tk = .1; draw(); }
};
})();
