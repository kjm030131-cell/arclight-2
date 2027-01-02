// breakwater/motion.js : the BREAKWATER. A wall that walks: planted wide, arms held off the plating, every step put down whole while the mass rolls over it
(() => { const G = window.G; if (!G.motion) return; const mix = (a, b, w) => a + (b - a) * w, sin = Math.sin, cos = Math.cos;
const rest = (r, c) => r.rest = mix(r.rest || 0, c.still * (1 - c.bw), Math.min(1, c.dt * 3)), own = c => c.act && !c.air && !c.o.slide ? (1 - c.cw) * (1 - c.bw) : 0, free = (r, c) => c.o.raise || c.o.guard > .01 || r.lefty ? 0 : 1 - Math.max(r.two || 0, r.under || 0);
const low = G.low({ x: .34, y: .80, z: .30, reach: .82, swing: .20, dir: [.02, -.46, -.88], ease: 2.2 });
G.motion('breakwater', { pace: .86, gait: G.walk({ lift: .80, bob: 1.25, sink: .06, yaw: .7, roll: 2.1, turn: .8, toe: .55, duty: .67, run: { lift: .85, roll: 1.8, toe: .7, duty: .50 } }),
  trunk(r, c) { low.tick(r, c); const p = r.p, q = rest(r, c), gd = 1 - c.calm, br = sin(c.t * .7); c.my = -q * (.26 + .30 * gd + .035 * br); c.mz = -q * .06; p.chest.rotation.x -= q * (.035 - .010 * br + .05 * gd); p.head.rotation.x += q * .03; const W = c.wg * own(c), s = Math.cos(c.th - 1.76); c.mx = -W * .17 * s * (1 - .6 * c.rn); p.chest.rotation.z += W * .045 * s; p.chest.rotation.x -= W * .03; p.chest.rotation.x += c.wg * own(c) * c.rn * .08; /* runs with a straighter back */ },
  foot(r, i, f, c) { const sd = i ? 1 : -1; if (c.air) { if (c.act) f.x += sd * .20 * (1 - Math.min(1, c.F)); return; } const q = r.rest || 0; f.x += sd * q * (.62 + .18 * (1 - c.calm)); f.z += q * (i ? .12 : -.10); c.out = q * .30; c.knee = q * .30; const W = c.wg * (1 - c.cw); f.x += sd * W * .20; c.out += W * .10; c.knee += W * .08; },
  hand(r, sd, at, c) { const q = own(c) * c.calm * (sd < 0 ? free(r, c) : r.lefty ? 0 : 1); at.x += sd * .42 * q; at.y += .30 * q; at.z -= .10 * q; if (sd > 0) low.hand(r, c, at); },
  grip(r, sd, d, c) { if (sd > 0) low.grip(r, c, d); } });
})();
