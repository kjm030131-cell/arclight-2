// pano.js : flight symbols on the surrounding glass. Every line and figure lies on a sphere round the pilot's eye, far behind the cabin, so the seat,
// the hands and the displays cover it, it bends with the panorama, and it stays on the nose when the pilot looks round. The horizon ring is pinned to the world
(() => {
const T = window.THREE, G = window.G, N = G.pano = {}, D2 = Math.PI / 180, R0 = 1.56, FONT = '"Pretendard","IBM Plex Sans KR","Noto Sans CJK KR",sans-serif', cl = G.clamp;
const ICE = [.40, 1, .78], WH = [.80, 1, .94], AMB = [1, .56, .16], RED = [1, .19, .11];

/* ---------- figures: each letter is drawn once, core in red and a soft dark surround in green ---------- */
const S = 1024, CW = 64, CH = 78, PX = 50, book = new Map(); let ac, ax, at, slot = 0;
const atlas = () => { ac = document.createElement('canvas'); ac.width = ac.height = S; ax = ac.getContext('2d'); ax.fillStyle = '#000'; ax.fillRect(0, 0, S, S); at = G.tex(ac, false); at.anisotropy = 4; };
const glyph = ch => { let g = book.get(ch); if (g) return g; if (slot >= 16 * 13) { slot = 0; book.clear(); ax.fillStyle = '#000'; ax.fillRect(0, 0, S, S); }
  const X = slot % 16 * CW, Y = (slot / 16 | 0) * CH; slot++; ax.save(); ax.beginPath(); ax.rect(X, Y, CW, CH); ax.clip(); ax.font = `700 ${PX}px ${FONT}`; ax.textAlign = 'center'; ax.textBaseline = 'middle'; const w = ax.measureText(ch).width, cx = X + CW / 2, cy = Y + CH / 2 + 2;
  ax.globalCompositeOperation = 'lighter'; ax.lineJoin = 'round'; for (const [q, a] of [[11, .22], [7, .3], [3, .45]]) { ax.strokeStyle = `rgba(0,255,0,${a})`; ax.lineWidth = q; ax.strokeText(ch, cx, cy, 50); } ax.fillStyle = '#ff0'; ax.fillText(ch, cx, cy, 50); ax.restore(); at.needsUpdate = true;
  book.set(ch, g = { w: Math.min(50, w) / PX, u0: X / S, u1: (X + CW) / S, v0: 1 - Y / S, v1: 1 - (Y + CH) / S }); return g; };
const adv = ch => ch >= '0' && ch <= '9' ? .60 : glyph(ch).w;

/* ---------- one layer: quads on the sphere, written afresh every frame ---------- */
const MAX = 900; let mat;
const layer = () => { const g = new T.BufferGeometry(), pos = new Float32Array(MAX * 12), col = new Float32Array(MAX * 16), inf = new Float32Array(MAX * 16), ix = new Uint16Array(MAX * 6); for (let i = 0; i < MAX; i++) ix.set([i * 4, i * 4 + 1, i * 4 + 2, i * 4 + 2, i * 4 + 1, i * 4 + 3], i * 6);
  g.setIndex(new T.BufferAttribute(ix, 1)); for (const [n, a, s] of [['position', pos, 3], ['aC', col, 4], ['aI', inf, 4]]) { const b = new T.BufferAttribute(a, s); b.setUsage(T.DynamicDrawUsage); g.setAttribute(n, b); }
  const m = new T.Mesh(g, mat); m.frustumCulled = false; m.renderOrder = -4; let n = 0, dim = 1;
  // az, el in degrees: right and up of the layer's own axis
  const pt = (o, az, el) => { const a = az * D2, e = el * D2, c = Math.cos(e); pos[o] = Math.sin(a) * c * R0; pos[o + 1] = Math.sin(e) * R0; pos[o + 2] = -Math.cos(a) * c * R0; };
  const quad = (p, c, al, I) => { if (n >= MAX) return; const o = n * 12, k = n * 16; for (let i = 0; i < 4; i++) { pt(o + i * 3, p[i * 2], p[i * 2 + 1]); col[k + i * 4] = c[0]; col[k + i * 4 + 1] = c[1]; col[k + i * 4 + 2] = c[2]; col[k + i * 4 + 3] = al * dim; for (let j = 0; j < 4; j++) inf[k + i * 4 + j] = I[i * 4 + j]; } n++; };
  const L = { m, begin: d => { n = 0; dim = d; }, end: () => { g.setDrawRange(0, n * 6); for (const k in g.attributes) { const b = g.attributes[k]; b.clearUpdateRanges(); b.addUpdateRange(0, n * 4 * b.itemSize); b.needsUpdate = true; } m.visible = n > 0; } };
  /* w: width in degrees. The quad is wider than the stroke, the rest carries the dark edge */
  L.line = (x0, y0, x1, y1, c = ICE, al = 1, w = .13) => { w *= 1.35; const s = Math.max(.2, Math.cos((y0 + y1) / 2 * D2)), dx = (x1 - x0) * s, dy = y1 - y0, l = Math.hypot(dx, dy) || 1, h = w / 2 + .16, nx = -dy / l * h / s, ny = dx / l * h, ex = dx / l * w / 2 / s, ey = dy / l * w / 2; quad([x0 - ex + nx, y0 - ey + ny, x0 - ex - nx, y0 - ey - ny, x1 + ex + nx, y1 + ey + ny, x1 + ex - nx, y1 + ey - ny], c, al, [h, w / 2, 0, 0, -h, w / 2, 0, 0, h, w / 2, 0, 0, -h, w / 2, 0, 0]); };
  L.path = (p, c, al, w) => { for (let i = 0; i + 3 < p.length; i += 2) L.line(p[i], p[i + 1], p[i + 2], p[i + 3], c, al, w); };
  L.arc = (x, y, r, a0, a1, c, al, w, k = 14) => { let px, py; for (let i = 0; i <= k; i++) { const a = a0 + (a1 - a0) * i / k, X = x + Math.cos(a) * r, Y = y + Math.sin(a) * r; if (i) L.line(px, py, X, Y, c, al, w); px = X; py = Y; } };
  /* a filled block; three corners the same make a triangle */
  L.fill = (p, c, al, dark = 0) => quad(p, c, al, [0, 0, 1, dark, 0, 0, 1, dark, 0, 0, 1, dark, 0, 0, 1, dark]);
  L.width = (s, z) => { let w = 0; for (const ch of s) w += adv(ch); return w * z; };
  /* z: letter height in degrees, at: 0 left, .5 centre, 1 right */
  L.text = (s, x, y, z, c = ICE, a = .5, al = 1) => { s = String(s); z *= 1.12; const q = Math.max(.2, Math.cos(y * D2)); x -= L.width(s, z) * a / q; const hw = z * CW / PX / 2 / q, hh = z * CH / PX / 2; for (const ch of s) { const w = adv(ch) * z / q; if (ch !== ' ') { const g = glyph(ch), X = x + w / 2; quad([X - hw, y + hh, X - hw, y - hh, X + hw, y + hh, X + hw, y - hh], c, al, [g.u0, g.v0, 2, 0, g.u0, g.v1, 2, 0, g.u1, g.v0, 2, 0, g.u1, g.v1, 2, 0]); } x += w; } };
  return L; };

let A, W; const grp = {};
N.make = scene => { atlas(); mat = new T.ShaderMaterial({ transparent: true, depthWrite: false, side: T.DoubleSide, uniforms: { t: { value: at }, uE: { value: 1 }, uK: { value: .5 }, uT: { value: 0 }, uB: { value: 0 } },
  vertexShader: 'attribute vec4 aC,aI;varying vec4 c,i;void main(){c=aC;i=aI;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
  fragmentShader: `varying vec4 c,i;uniform sampler2D t;uniform float uE,uK,uT,uB;
  void main(){ float k,s; 
   if(i.z<.5){ float d=abs(i.x),p=fwidth(i.x)*.75+1e-6,h=max(i.y,p*.75); k=1.-smoothstep(h-p,h+p,d); s=(1.-smoothstep(h,h+.15,d))*.75; }
   else if(i.z<1.5){ k=1.-i.w; s=i.w; }
   else { vec2 q=texture2D(t,i.xy,-.6).rg; k=smoothstep(.30,.72,q.r); s=q.g; }
   k*=1.-uB*step(.45,fract(sin(dot(floor(gl_FragCoord.xy*vec2(.02,.25))+floor(uT*24.),vec2(12.99,78.23)))*43758.5));
   float a=max(k,s*uK)*c.a; if(a<.004)discard; gl_FragColor=vec4(c.rgb*uE*k/max(max(k,s*uK),1e-4),a); }` });
  A = layer(); W = layer(); scene.add(A.m, W.m); N.A = A; N.W = W; };

/* ---------- instruments ---------- */
const TX = 22, TY = 4.2, TH = 7.4, ease = f => 1 - (1 - cl(f, 0, 1)) ** 3; let on = 0, gs = 1;
const SPD = v => v < 900 ? [20, 100, .036] : v < 4500 ? [100, 500, .0072] : v < 20000 ? [500, 2500, .00144] : [2000, 10000, .00036], ALT = v => v < 1000 ? [10, 50, .072] : v < 5000 ? [50, 250, .0144] : [500, 2500, .00144];
/* a moving scale. sd: side the figures stand on. gr: value where the ground lies */
const tape = (X, v, [st, lb, per], sd, H, c, gr) => {
  if (H < .3) return; const n0 = Math.ceil((v - H / per) / st), n1 = Math.floor((v + H / per) / st), hw = L => L * sd; A.line(X, TY - H, X, TY + H, ICE, .55, .09);
  for (let n = n0; n <= n1; n++) { const u = n * st; if (u < 0) continue; const y = TY + (u - v) * per, big = n % Math.round(lb / st) === 0, f = cl((1 - Math.abs(y - TY) / H) * 4, 0, 1); A.line(X, y, X + hw(big ? 1.15 : .6), y, ICE, .85 * f, .10); if (big && Math.abs(y - TY) > 1.35) A.text(u.toLocaleString(), X + hw(1.6), y, 1.05, ICE, sd > 0 ? 0 : 1, .9 * f); }
  if (gr !== undefined) { const y = TY + (gr - v) * per; if (y > TY - H) { A.line(X, y, X - sd * 2.2, y, AMB, 1, .16); for (let i = 0; i < 5; i++) { const Y = y - .1 - i * .5; if (Y < TY - H) break; A.line(X - sd * (.2 + i % 2 * .5), Y, X - sd * (1 + i % 2 * .5), Y - .45, AMB, .75, .08); } } }
  const s = Math.round(v).toLocaleString(), w = Math.max(4.4, A.width(s, 1.75) + 1.0), a = X + hw(.25), b = X + hw(1.0), e = X + hw(1.0 + w), t = 1.22; A.fill([b, TY + t, b, TY - t, e, TY + t, e, TY - t], ICE, .62, 1); A.path([a, TY, b, TY + .55, b, TY + t, e, TY + t, e, TY - t, b, TY - t, b, TY - .55, a, TY], c, 1, .11); A.text(s, e - hw(.5), TY - .03, 1.75, c === ICE ? WH : c, sd > 0 ? 1 : 0); return [b, e]; };
const DIR = ['북', '북동', '동', '남동', '남', '남서', '서', '북서'];
const q0 = new T.Quaternion(), q1 = new T.Quaternion(), eu = new T.Euler(0, 0, 0, 'YXZ');
N.shown = () => on > 0;
N.draw = (dt, wcam) => {
  const P = G.player, sim = G.sim, orb = G.orbit.on, ok = G.view === 'cockpit' && G.state === 'play' && P.alive && P.boot >= 3 && G.cockpit.hatch >= .7 && G.desk.hud && !G.wreck.naked && !G.catapult.on && !G.free; on = ok ? Math.min(1, on + dt / 1.1) : 0; if (!ok) { A.m.visible = W.m.visible = false; return; }
  const day = G.world.day, u = mat.uniforms, look = Math.abs(P.hx || 0) + Math.abs(P.hy || 0) > .03, hurt = P.hp.head <= 0; u.uE.value = (.86 + .22 * day) / Math.max(.3, G.world.now.ex || 1); u.uK.value = .30 + .38 * day; u.uT.value = G.time % 100; u.uB.value = hurt ? .8 : Math.min(1, (G.cockpit.gl || 0) * 1.2);
  q0.copy(wcam.quaternion).invert(); W.m.quaternion.copy(q0); A.m.quaternion.copy(q0).multiply(q1.setFromEuler(eu.set(P.aimPitch, P.aimYaw, P.camRoll + G.cockpit.seat.r.z)));
  const e = ease(on), H = TH * e; A.begin(hurt && Math.random() < .2 ? .25 : 1); W.begin(e);
  // speed on the left
  const v = G.aero.speed(), kmh = v * 3.6, sb = tape(-TX, kmh, SPD(kmh), -1, H, ICE); if (e > .8) { const X = -TX - 1, Y = TY + TH + 1.7; A.text(orb && v > 300 ? `초속 ${(v / 1000).toFixed(1)} km` : '속도 km/h', X, Y, 1.15, ICE, 1, .85); gs = G.damp(gs, P.g || 1, 7, dt); const g = gs; A.text(`${g.toFixed(1)} G`, X, Y + 1.9, 1.5, g > 9 ? RED : g > 5 ? AMB : ICE, 1); if (!orb && v > 250) A.text(`마하 ${(v / 340).toFixed(1)}`, X, Y + 3.8, 1.5, ICE, 1); }
  // height on the right, with the ground drawn where it lies and the rate of climb beside it
  { const sea = sim ? P.pos.y - 8 : P.alt, h = orb ? (G.orbit.alt + P.pos.y) / 1000 : Math.max(0, sea), low = sim ? G.simu.pull : !P.landed && P.alt < 34 && P.vel.y < -22; tape(TX, h, orb ? [5, 25, .144] : ALT(h), 1, H, low ? RED : ICE, orb || !sim ? undefined : sea - Math.max(0, P.alt));
    if (e > .8) { const X = TX + 1, Y = TY + TH + 1.7; A.text(orb ? '고도 km' : sim ? '해발 m' : '고도 m', X, Y, 1.15, ICE, 0, .85); if (sim && !orb && P.alt < 1500) A.text(`지면 위 ${Math.round(Math.max(0, P.alt))} m`, X, Y + 1.9, 1.5, low ? RED : P.alt < 40 && !P.landed ? AMB : ICE, 0);
      if (!orb && !P.landed) { const vs = P.vel.y, y = Math.sign(vs) * Math.min(5.6, Math.sqrt(Math.abs(vs)) * .42), x = TX - 1.3; for (const t of [-5.6, -2.8, 0, 2.8, 5.6]) A.line(x - .35, TY + t, x + .05, TY + t, ICE, .6, .08); if (Math.abs(vs) > 2) { const c = low ? RED : ICE, d = Math.sign(vs) * .55; A.line(x - .85, TY, x - .85, TY + y, c, 1, .2); A.path([x - 1.25, TY + y - d, x - .85, TY + y, x - .45, TY + y - d], c, 1, .14); } } } }
  // bank: a short scale over the sight
  if (!P.landed && !G.duel.only()) { const r = 13.5; for (const a of [-45, -30, -20, -10, 0, 10, 20, 30, 45]) { const t = (90 - a) * D2, l = a % 30 ? .5 : .95; if (Math.abs(a) > 45 * e) continue; A.line(Math.cos(t) * r, Math.sin(t) * r, Math.cos(t) * (r + l), Math.sin(t) * (r + l), ICE, .6, .09); } const t = (90 - cl((P.camRoll + G.cockpit.seat.r.z) / D2, -45, 45)) * D2, c = Math.cos(t), s = Math.sin(t), p = [c * (r - .2), s * (r - .2), c * (r - 1) - s * .42, s * (r - 1) + c * .42, c * (r - 1) + s * .42, s * (r - 1) - c * .42]; A.path([...p, p[0], p[1]], ICE, .95, .10); }
  // heading: a scale along the crown of the view; it steps aside while the pilot looks round, for the ring does the same work
  const hd = ((-P.aimYaw / D2) % 360 + 360) % 360, place = G.op !== 'duel', cy = Math.min(50, wcam.fov / 2 - 2.6), per = .5, wd = 20 * e;
  if (!look && place) { for (let n = Math.ceil((hd - wd / per) / 5) * 5; n <= hd + wd / per; n += 5) { const x = (n - hd) * per, m = ((n % 360) + 360) % 360, f = cl((1 - Math.abs(x) / 20) * 3, 0, 1); A.line(x, cy, x, cy + (m % 15 ? .4 : .85), ICE, .85 * f, .10); if (m % 15 === 0 && Math.abs(x) > 3) A.text(m % 45 ? String(m).padStart(3, '0') : DIR[m / 45], x, cy - 1.15, m % 45 ? 1.0 : 1.3, m % 45 ? ICE : WH, .5, f); }
    A.fill([-2, cy - .35, -2, cy - 2.35, 2, cy - .35, 2, cy - 2.35], ICE, .62, 1); A.path([-2, cy - .35, 2, cy - .35, 2, cy - 2.35, -2, cy - 2.35, -2, cy - .35], ICE, 1, .10); A.text(String(Math.round(hd) % 360).padStart(3, '0'), 0, cy - 1.38, 1.6, WH); }
  const mark = (p, c) => { const b = G.yawTo(p.x - P.pos.x, p.z - P.pos.z), d = -G.wrap(b - P.aimYaw) / D2; if (!look && place) { const x = cl(d * per, -20, 20); A.fill([x, cy + 1.05, x - .5, cy + 1.95, x + .5, cy + 1.95, x + .5, cy + 1.95], c, 1); } if (Math.abs(d) > 26) { const a = -b / D2; W.fill([a, .55, a - .55, 1.55, a + .55, 1.55, a + .55, 1.55], c, 1); } };
  for (const o of G.enemies) mark(o.pos, o === P.target ? AMB : RED); if (G.mission.way) mark(G.mission.way, WH);
  // the world's own lines: rungs of height ahead, and the horizon with its bearings carried right round the panorama
  const yaw = -P.aimYaw / D2, pit = P.aimPitch / D2;
  if (!P.landed) for (let a = -80; a <= 80; a += 10) { const d = Math.abs(a - pit), f = cl((15 - d) / 5, 0, 1) * .85; if (f <= 0 || (!a && !sim && !orb)) continue; const c = Math.max(.17, Math.cos(a * D2)), i0 = (a ? 6.4 : 5) / c, i1 = (a ? 10.6 : 15.5) / c; for (const s of [-1, 1]) { if (a < 0) for (let i = 0; i < 4; i++) { const o = i0 + (i1 - i0) * i / 4, w = (i1 - i0) * .15; W.line(yaw + s * o, a, yaw + s * (o + w), a, ICE, f, .10); } else W.line(yaw + s * i0, a, yaw + s * i1, a, ICE, f, a ? .10 : .12); if (a) { W.line(yaw + s * i0, a, yaw + s * i0, a - Math.sign(a) * .75, ICE, f, .10); W.text(Math.abs(a), yaw + s * (i1 + 1 / c), a, 1.05, ICE, .5, f); } } }
  if (place && G.world) for (let m = 0; m < 360; m += 5) { const d = Math.abs(G.wrap((m - yaw) * D2) / D2), f = cl((d - (look ? 27 : 38)) / 6, 0, 1) * .8; if (f <= 0) continue; W.line(m, 0, m, m % 15 ? .5 : 1, ICE, f, .09); W.line(m, 0, m + 5, 0, ICE, f * .6, .07); if (m % 30 === 0 || m % 45 === 0) W.text(m % 45 ? String(m).padStart(3, '0') : DIR[m / 45], m, -1.5, m % 45 ? 1.4 : 2.0, m % 45 ? ICE : WH, .5, f); }
  A.end(); W.end();
};
})();
