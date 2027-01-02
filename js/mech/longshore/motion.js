// longshore/motion.js : the LONGSHORE. A hunter with a very long gun: one leg well ahead, shoulders rounded over the rifle, and a low, quiet walk that wastes nothing
(() => { const G = window.G; if (!G.motion) return; const mix = (a, b, w) => a + (b - a) * w, sin = Math.sin, cos = Math.cos;
const rest = (r, c) => r.rest = mix(r.rest || 0, c.still * (1 - c.bw), Math.min(1, c.dt * 3)), own = c => c.act && !c.air && !c.o.slide ? (1 - c.cw) * (1 - c.bw) : 0, free = (r, c) => c.o.raise || c.o.guard > .01 || r.lefty ? 0 : 1 - Math.max(r.two || 0, r.under || 0);
const low = G.low({ x: .13, y: .84, z: .30, reach: .86, swing: .16, dir: [-.05, -.60, -.80], ease: 2.4 });
G.motion('longshore', { pace: .97, gait: G.walk({ lift: .74, bob: .5, sink: .14, yaw: .8, roll: .55, turn: .55, toe: .85, duty: .65, run: { lift: .9, bob: .7, turn: .7 } }),
  trunk(r, c) { low.tick(r, c); const p = r.p, q = rest(r, c), cm = c.calm, gd = 1 - cm, br = sin(c.t * .8), s = sin(c.t * .17); c.my = -q * (.16 + .45 * gd); c.mz = q * (.16 * cm - .10 * gd); c.mx = q * .05 * s; p.pelvis.rotation.y -= q * (.24 + .18 * gd); p.chest.rotation.y -= q * (.10 * cm); p.chest.rotation.x -= q * (.060 + .012 * br + .05 * gd); p.chest.rotation.z += q * .025; p.head.rotation.x += q * .05; p.head.rotation.y += q * .10 * cm; const W = c.wg * own(c); p.chest.rotation.x -= W * .07 * (1 - c.rn); p.head.rotation.x += W * .05; p.chest.rotation.x += c.wg * own(c) * c.rn * .09; /* runs with a straighter back */ },
  foot(r, i, f, c) { if (c.air) return; const sd = i ? 1 : -1, q = r.rest || 0, gd = 1 - c.calm; f.x += sd * q * (.20 + .15 * gd); f.z += q * (i ? .62 + .55 * gd : -.85 - .45 * gd); c.out = q * (i ? .48 : .06); c.knee = q * (i ? .18 : .06); f.x -= sd * c.wg * .10; },
  hand(r, sd, at, c) { const q = (r.rest || 0) * c.calm * (sd < 0 ? free(r, c) : r.lefty ? 0 : 1); at.y += .18 * q; at.x -= sd * .15 * q; if (sd > 0) low.hand(r, c, at); },
  grip(r, sd, d, c) { if (sd > 0) low.grip(r, c, d); } });
})();
