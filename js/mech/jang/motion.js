// jang/motion.js : the command machine of Argos. It does not walk and does not hurry: it hangs upright, legs closed like a lance, arms a little open, and looks down on whoever is there
(() => { const G = window.G; if (!G.motion) return; const mix = (a, b, w) => a + (b - a) * w, sin = Math.sin, cos = Math.cos;
const rest = (r, c) => r.rest = mix(r.rest || 0, c.still * (1 - c.bw), Math.min(1, c.dt * 3)), own = c => c.act && !c.air && !c.o.slide ? (1 - c.cw) * (1 - c.bw) : 0, free = (r, c) => c.o.raise || c.o.guard > .01 || r.lefty ? 0 : 1 - Math.max(r.two || 0, r.under || 0);
G.motion('jang', { pace: 1, gait: G.walk({ lift: .9, bob: .8, yaw: .8, roll: .6 }),
  trunk(r, c) { if (!c.act) return; const p = r.p, h = c.air ? Math.max(0, 1 - c.F * 1.2 - c.Bk) * (1 - c.bw) : 0; r.rest = mix(r.rest || 0, h, Math.min(1, c.dt * 2.5)); const q = r.rest; p.chest.rotation.x += q * (.07 + .012 * sin(c.t * .8)); p.head.rotation.x -= q * .12; p.pelvis.rotation.y += q * .05 * sin(c.t * .31); },
  foot(r, i, f, c) { if (!c.air || !c.act) return; const q = r.rest || 0, sd = i ? 1 : -1; f.x = mix(f.x, sd * .62, q * .85); f.z = mix(f.z, i ? .42 : .05, q * .85); f.y -= q * (i ? .75 : 1.05); c.toe -= .22 * q; },
  hand(r, sd, at, c) { const o = c.o, q = (r.rest || 0) * (sd < 0 ? free(r, c) : r.lefty ? 0 : c.calm); at.x += sd * .75 * q; at.y += (.15 + .05 * sin(c.t * .8 + 1)) * q; at.z += (sd > 0 ? .1 : -.25) * q; } });
})();
