// plan.js : planned new towns. Inside them a missing height is filled in from the surveyed buildings round about and from the plot, and newer fronts are used
(() => {
const G = window.G, K = G.korea, W = G.town;
// longitude, latitude, reach in km, age (1: about 1990, 2: after 2000)
const Z = [[127.115, 37.200, 4.2, 2], [127.265, 36.495, 5.5, 2], [126.645, 37.385, 4.2, 2], [127.072, 36.800, 2, 2], [127.104, 36.796, 1.5, 2], [127.108, 36.813, 1.7, 2], [127.140, 36.845, 1.3, 2], [127.050, 37.288, 2.3, 2], [127.105, 37.394, 2.3, 2], [126.735, 37.722, 3, 2], [127.143, 37.477, 1.9, 2], [127.190, 37.565, 2, 2], [126.645, 37.535, 2.6, 2], [126.680, 37.643, 2.8, 2], [127.050, 37.050, 2.6, 2], [127.160, 37.618, 2, 2], [127.115, 37.648, 1.6, 2], [126.700, 37.600, 2, 2], [127.155, 37.505, 1, 2], [126.828, 37.563, 1.5, 2], [126.920, 37.640, 1.2, 2], [127.080, 37.277, 1, 2], [126.730, 37.372, 1.6, 2], [127.090, 37.820, 2, 2], [126.670, 36.660, 2, 2], [128.910, 35.100, 2, 2], [126.820, 35.190, 1.8, 2], [127.340, 36.330, 2, 2], [129.130, 35.170, 1.2, 2], [127.060, 35.840, 1.8, 2], [126.790, 35.020, 1.8, 2],
  [127.120, 37.365, 3.5, 1], [126.775, 37.660, 3, 1], [126.960, 37.390, 1.7, 1], [126.765, 37.503, 1.8, 1], [126.930, 37.360, 1.4, 1], [127.385, 36.352, 1.8, 1], [126.875, 37.527, 1.4, 1], [126.850, 35.152, 1, 1], [127.070, 37.255, 1.6, 1]]
  .map(([a, b, r, e]) => { const [x, z] = K.ll(a, b); return [x, z, (r * 1000) ** 2, e]; });
const rn2 = (a, b) => { let h = Math.imul(a | 0, 73856093) ^ Math.imul(b | 0, 19349663); h = Math.imul(h ^ h >>> 13, 1274126177); return ((h ^ h >>> 16) >>> 0) / 4294967296; };
W.era = (x, z) => { for (const q of Z) { const a = x - q[0], b = z - q[1]; if (a * a + b * b < q[2]) return q[3]; } return 0; };
W.fresh = (t, ar, x, z) => (t === 1 || t === 4 || t === 5 || t === 2 && ar > 110) && W.era(x, z) === 2;
const q = K.S / 4;
W.plan = c => { const D = c.b1, r = 6500; if (!Z.some(z => Math.abs(z[0] - c.gx - q / 2) < q / 2 + r && Math.abs(z[1] - c.gz - q / 2) < q / 2 + r)) return 0; const shops = [], flats = [], todo = []; let n = 0;
  for (let i = 0; i < D.n; i++) { const t = D.ty[i] & 15; if (D.ty[i] & 32) { if (W.era(c.gx + D.x[i], c.gz + D.z[i])) todo.push(i); } else if (t === 1 && D.h[i] > 250) flats.push(i); else if ((t === 4 || t === 5) && D.ar[i] > 220 && D.h[i] > 60) shops.push(i); }
  const close = (L, i, reach, k) => { let b = -1, bd = reach * reach; for (const j of L) { const a = D.x[j] - D.x[i], e = D.z[j] - D.z[i], s = D.ar[j] / D.ar[i]; if (s < 1 / k || s > k) continue; const d = a * a + e * e; if (d < bd) { bd = d; b = j; } } return b; };
  for (const i of todo) { const t = D.ty[i] & 15, a = D.ar[i], x = c.gx + D.x[i], z = c.gz + D.z[i], s = rn2(D.x[i] * 8, D.z[i] * 8), bl = rn2(x / 150, z / 150), use = c.lu[Math.min(2047, D.z[i] / q * 2048 | 0) * 2048 + Math.min(2047, D.x[i] / q * 2048 | 0)]; if (use === 9 || use === 8 || use === 2 || t > 5 && !(t === 6 && a > 300 && a < 2600 && use === 7)) continue; let h = 0, to = t;
    if (t === 1) { if (a < 120) h = 3.4; else if (a < 260) h = 7.2; else { const j = close(flats, i, 700, 2.6); h = j >= 0 ? D.h[j] / 10 : 2.9 * (17 + Math.floor(bl * 10) + Math.floor(s * 3)); } }
    else if (a >= 300) { const j = close(shops, i, 260, 2.6); to = 4; h = j >= 0 ? Math.min(33.5, D.h[j] / 10) : a > 2600 ? 4.6 + 4.2 * (2 + Math.floor(s * 3)) : 4.4 + 3.65 * (a < 520 ? 4 + Math.floor(bl * 2.4) : 5 + Math.floor(bl * 2.6 + s * .8)); }
    else if (a >= 125) { to = t === 3 ? 2 : t; h = 3.4 + 3 * (2 + (s < .55 ? 1 : 0)); } else continue; // small sheds and huts keep their guess
    D.h[i] = Math.round(h * 10); D.ty[i] = D.ty[i] & 240 | to; n++; }
  return n; };
})();
