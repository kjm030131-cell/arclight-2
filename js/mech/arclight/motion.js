// arclight/motion.js : the ARCLIGHT. A soldier at ease but ready: square to the front, feet under the shoulders, chest up, and an even, sure stride
(() => { const G = window.G; if (!G.motion) return; const mix = (a, b, w) => a + (b - a) * w, sin = Math.sin, cos = Math.cos;
const rest = (r, c) => r.rest = mix(r.rest || 0, c.still * (1 - c.bw), Math.min(1, c.dt * 3)), own = c => c.act && !c.air && !c.o.slide ? (1 - c.cw) * (1 - c.bw) : 0, free = (r, c) => c.o.raise || c.o.guard > .01 || r.lefty ? 0 : 1 - Math.max(r.two || 0, r.under || 0);
const low = G.low({ x: .17, y: .82, z: .34, reach: .88 });
G.motion('arclight', { pace: 1.02, gait: G.walk({ lift: 1, bob: .92, yaw: 1.05, roll: .8, turn: 1.1, toe: 1 }),
  trunk(r, c) { low.tick(r, c); const p = r.p, q = rest(r, c), cm = c.calm, br = sin(c.t * 1.2); c.my = -q * .08 * (1 + 2.2 * (1 - cm)); c.mx = q * cm * .05 * sin(c.t * .3); p.chest.rotation.x += q * (.040 * cm + .010 * br); p.head.rotation.x -= q * .03 * cm; p.pelvis.rotation.y -= q * (.05 * cm + .12 * (1 - cm)); p.chest.rotation.x += c.wg * own(c) * .03 * (1 - c.rn); p.chest.rotation.x += c.wg * own(c) * c.rn * .10; /* runs with a straighter back */ },
  foot(r, i, f, c) { if (c.air) return; const sd = i ? 1 : -1, q = r.rest || 0, gd = 1 - c.calm; f.x += sd * q * (.26 + .22 * gd); f.z += q * (i ? .10 + .55 * gd : -.14 - .55 * gd); c.out = q * (.17 + .08 * gd); c.knee = q * .12; },
  hand(r, sd, at, c) { const q = (r.rest || 0) * c.calm * (sd < 0 ? free(r, c) : r.lefty || !r.shield ? 0 : 1); at.x += sd * .22 * q; at.y -= .30 * q; at.z += .25 * q; if (sd > 0) low.hand(r, c, at); },
  grip(r, sd, d, c) { if (sd > 0) low.grip(r, c, d); } });
})();
