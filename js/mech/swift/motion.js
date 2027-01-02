// swift/motion.js : how the SWIFT stands and moves, and nobody else. Tall and slender: it stands with its weight on one leg like somebody who has time, walks upright on long legs with its arms hanging, and only brings the rifle up, arm out straight, when it fires
(() => { const G = window.G; if (!G.motion) return; const mix = (a, b, w) => a + (b - a) * w, sin = Math.sin, cos = Math.cos;
/* how much of the pose is its own: nothing while it cuts, falls or folds */
const own = (r, c) => c.act && !c.air && !c.o.slide && !(c.o.morph > 0) ? (1 - c.cw) * (1 - c.bw) : 0;
/* ready: a hand's breadth ahead of the thigh, standing or walking. firing: the whole arm behind the gun, nearly straight */ const low = G.low({ still: 1, x: .21, y: .86, z: .29, reach: .90, ease: 3.2 });
G.motion('nightjar', { tall: 1.5, stride: 1.12, pace: 1.06, elbow: .95, gait: G.walk({ lift: .86, bob: .8, yaw: 1.7, roll: 1.5, turn: 1.15, toe: 1.1, duty: .60, run: { lift: 1.05, yaw: 1.2, roll: .8, turn: .8, toe: 1.15 } }),
  trunk(r, c) { const p = r.p, w = own(r, c), s = c.still * (1 - c.bw) * (1 - (c.o.morph || 0)), cm = c.calm, t = c.t, k = Math.min(1, c.dt * 3); r.rest = mix(r.rest || 0, s, k); const q = r.rest, gd = 1 - cm;
    const sh = sin(t * .23), br = sin(t * 1.05); /* the weight goes slowly over the right leg and back; the breath lifts the chest */
    c.mx = q * (cm * (.34 + .10 * sh) - gd * .10); c.mz = q * (cm * .10 - gd * .05); c.my = -q * (cm * .24 + gd * .56);
    p.pelvis.rotation.z += q * cm * (.060 + .016 * sh); p.pelvis.rotation.y += q * (-.15 * cm - .26 * gd); p.pelvis.rotation.x += q * .03 * cm;
    p.chest.rotation.z -= q * cm * (.034 + .012 * sh); p.chest.rotation.y += q * (.13 * cm - .05 * gd); p.chest.rotation.x += q * (cm * (.055 + .010 * br) - gd * .05);
    p.head.rotation.y += q * cm * -.06; p.head.rotation.x -= q * cm * .05; p.head.rotation.z += q * cm * .03;
    /* on the move: the back is straight. what the common run bends forward is taken back but for a trace */
    const W = c.wg * w; p.chest.rotation.x += W * (.035 * (1 - c.rn) + .125 * c.rn); p.pelvis.rotation.x += W * .055 * c.rn; p.head.rotation.x += W * .01;
    /* and the leg that carries is long: the body rises over the standing foot instead of sinking into the knee */ c.my += W * (.24 + .20 * c.rn) * (.5 + .5 * cos(2 * (c.th - 1.3)));
    low.tick(r, c); },
  foot(r, i, f, c) { const sd = i ? 1 : -1, q = r.rest || 0, cm = c.calm, gd = 1 - cm;
    if (c.air) { if (c.act && !(c.o.morph > 0)) { const h = Math.max(0, 1 - c.F * 1.4 - c.Bk - c.Dn); f.x -= sd * .18 * (1 - c.Bk); f.y -= (i ? .55 : .15) * h; f.z += (i ? .35 : -.25) * h; c.toe -= .16 * h; } return; }
    if (q > .001) { f.x += q * (i ? .95 * cm + 1.10 * gd : -(1.15 * cm + 1.15 * gd)); f.z += q * (i ? .12 * cm + .95 * gd : -(.62 * cm + .95 * gd)); c.out = q * (i ? .30 * cm + .50 * gd : .42 * cm + .16 * gd); c.knee = q * (i ? .14 : .26); c.toe *= 1 - q; }
    const W = c.wg * (1 - c.cw); f.x -= sd * W * (.34 - .10 * c.rn); c.out += W * .05; c.knee += W * .04; },
  hand(r, sd, at, c) { if (c.air && !(c.o.morph > 0) && !c.bw && !r.port) at.x += sd * .92 * Math.min(1, c.F || 0); if (c.air && sd > 0 && r.under > .01 && !(c.o.morph > 0)) { const q = r.under; at.y += .55 * q; at.z -= .55 * q; } /* clear of the hip plates when they stream back */ const sl = r.sld = G.damp(r.sld || 0, c.o.slide && !c.air && !c.bw ? 1 : 0, 7, c.dt * .5); if (sl > .002) { at.x += sd * .85 * sl; at.y += .25 * sl; } const o = c.o, w = own(r, c) * (sd < 0 ? (o.raise || o.guard > .01 || r.lefty ? 0 : 1) * (1 - (r.two || 0)) : 1) * (sd > 0 && !r.lefty ? c.calm : 1); if (w < .002 && (sd < 0 || c.calm > .998)) return; const [X, Y, Z] = c.S, t = c.t, g = c.wg, rn = c.rn, cs = cos(c.th), br = sin(t * 1.05);
    if (sd > 0) { if (r.lefty) return; 
      /* at ease: down by the thigh, swinging a little with the step */ const x = X + 1.30 - .12 * g, y = Y - 4.08 + .03 * br + rn * .10, z = -.40 - (.42 + .25 * rn) * g * cs + rn * .15; at.set(mix(at.x, x, w), mix(at.y, y, w), mix(at.z, z, w));
      low.hand(r, c, at); }
    else { const cm = c.calm, v = w * (.35 + .65 * Math.max(cm, g)), x = -X - 1.62 + .10 * g, y = Y - 4.10 + .03 * br + g * .10 * Math.max(0, -cs) + rn * .12, z = -.25 + (r.shield ? .70 : 1.10) * (1 + .15 * rn) * g * cs + rn * .10; at.set(mix(at.x, x, v), mix(at.y, y, v), mix(at.z, z, v)); } },
  grip(r, sd, d, c) { if (sd > 0 && r.sld > .002) { d.normalize(); d.x += .42 * r.sld; d.y += .10 * r.sld; } const ez = Math.max(c.calm, sd > 0 ? 0 : c.wg), w0 = own(r, c) * (sd < 0 && (c.o.raise || c.o.guard > .01 || r.lefty) ? 0 : 1); if (sd > 0) low.grip(r, c, d); const w = w0 * ez; if (w < .002) return; const a = sd > 0 ? [.14, -.70, -.70] : [.05, -.90, -.42]; d.normalize(); d.set(mix(d.x, a[0], w), mix(d.y, a[1], w), mix(d.z, a[2], w)).normalize(); } });
})();
