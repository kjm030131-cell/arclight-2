// react.js : what the body does about what has just happened to it. A wall, another machine, the ground from high up, a charge going off beside it, the shield held out, an empty magazine, and quiet when it is over.
// The clips are in js/mooddata.js; a machine that has an answer of its own keeps it in js/mech/<id>/acts.js. Also the pace of everybody else in a fight
(() => {
const T = window.THREE, G = window.G, P = G.player, C = G.combat, X = G.acts, W = G.weight, cl = G.clamp, V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), v = V(), n = V();
const S = G.react = { PACE: { mang: .84, jang: .84, ace: .90 }, n: { wall: 0, ram: 0, land: 0, blast: 0, brace: 0, reload: 0, clear: 0, spent: 0 } }, A = () => X.of(P.mech);
const busy = () => G.saga?.seq || G.orbit.on || G.skiff?.on || P.form > 0 || P.formOn || P.boot < 4 || !P.alive || G.duel.only?.() || W.down, free = a => !a.k || a.out || ['clear', 'spent', 'brace'].includes(a.id), shield = () => P.guard > .35;
const go = (k, o, stun) => { const a = A(); a.play([[k, 0]], o); W.sit = false; S.n[k] = (S.n[k] || 0) + 1; if (stun) { P.stun = Math.max(P.stun, stun); P.mel = -1; } };
/* something that does not give way */
let wallT = 0; S.wall = h => { if (G.time < wallT || busy() || !P.landed) return; wallT = G.time + 2.5; S.n.wall++; if (shield()) { P.sv -= 1.5; return; } if (h.v > 44) { const s = Math.sin(P.yaw), c = Math.cos(P.yaw); W.fall(v.set(h.n.x * c - h.n.z * s, 0, h.n.x * s + h.n.z * c).normalize()); return; } go('crash', { sp: 1 }, .9); };
/* two machines running into each other: the lighter or the slower one goes over, the other one is thrown out of its step */
let ramT = 0; const ram = () => { if (G.time < ramT || busy() || P.mel >= 0) return; for (const e of G.enemies) { if (e.kind !== 'mang' || !e.alive || e.bk > 0) continue; n.copy(e.pos).sub(P.pos); if (Math.abs(n.y) > 12) continue; n.y = 0; const D = n.length() || 1; if (D > 15) continue; n.divideScalar(D); const k = (P.vel.x - e.vel.x) * n.x + (P.vel.z - e.vel.z) * n.z; if (k < 34) continue;
  ramT = G.time + 1.6; S.n.ram++; const m = e.mid(), s = shield(); G.audio.play('crash', { gain: 1.1, rate: .75 }); G.audio.play('clash', { pos: e.pos, gain: .7, rate: .6 }); G.fx.sparks(m.addScaledVector(n, -4), 40, [5, 3.2, 1.2], 44); G.fx.light(m, 0xffc890, 420, 9); G.hitstop = Math.max(G.hitstop || 0, .08); P.kick(.5); P.sv -= 2; G.hud.note(s ? '방패 돌진' : '충돌', 1);
  e.hurt(k * (s ? 1.1 : .7), m, false, true); if (e.alive) { e.hitD = n.clone(); e.vel.addScaledVector(n, k * .55); e.vel.y += 5; if (k > 52 || s) W.broke(e); } P.vel.addScaledVector(n, -k * (s ? .55 : .85)); if (P.landed && !s) { if (k > 105) W.fall(v.set(0, 0, 1)); else go('crash', { sp: 1.05 }, .7); } return; } };
/* a fight leaves its mark on the spirit too: what it does when nobody asks anything of it */
let was = 0, calm = 0, over = 0, rest = 0, fallV = 0, rl = 0; const idle = i => Math.abs(i.mx || 0) + Math.abs(i.mz || 0) < .05 && !i.up && !i.down && !i.boost && !i.fire && !i.heavy && !i.melee && !i.dash && !i.guard && P.mel < 0 && Math.abs(P.yr) < .25;
const up = P.update; P.update = dt => { const i = P.inp, land0 = P.landed, vy = P.vel.y; ram(); const a = A(), q = idle(i); fallV = land0 ? 0 : Math.min(fallV * .9, vy);
  if (a.k && !a.out) { if ((a.id === 'clear' || a.id === 'spent') && !q) a.out = true; if (['crash', 'land', 'blast'].includes(a.id) && a.u > .58 && !q) a.out = true; if (a.id === 'brace' && (!shield() || !P.landed || Math.hypot(P.vel.x, P.vel.z) > 7 || busy())) a.out = true; if (['crash', 'land', 'blast'].includes(a.id) && !P.landed && a.u > .1) a.out = true; }
  up(dt); if (busy()) { calm = 0; was = 0; X.armTick(P.mech, dt, true); return; }
  if (!land0 && P.landed && !P.whl && -fallV > 31 && free(a) && !P.slide) { fallV = 0; go('land', { fade: .07 }, .95); S.land = G.time; }
  /* the shield held out on the spot: the feet go wide and the weight goes low behind it */
  if (shield() && P.mech.shield && P.landed && (!a.k || a.out) && !W.sit && Math.hypot(P.vel.x, P.vel.z) < 4) { a.play([['brace', 1e9]], { fade: .2 }); a.legs = true; S.n.brace++; }
  const foes = G.enemies.reduce((k, e) => k + (e.alive && e.kind !== 'wisp' ? 1 : 0), 0); if (was && !foes) over = 9; was = foes; over = Math.max(0, over - dt); calm = q && P.landed && !foes ? calm + dt : 0; rest = Math.max(0, rest - dt);
  if (over > 0 && calm > 1.1 && !a.k) { over = 0; rest = 14; S.n.clear++; a.play([['clear', 0]], { fade: .45 }); } else if (calm > 7 && rest <= 0 && !a.k && P.frac('core') < .4) { rest = 16; S.n.spent++; a.play([['spent', 0]], { fade: .5 }); }
  /* an empty gun: the free hand does it */
  const g = G.guns, r0 = rl; rl = g.rl; if (rl > 0 && r0 <= 0 && !P.mech.lefty && P.hp.armL > 0 && !(P.sb > .1)) { S.n.reload++; X.arm(P.mech, 'reload', Math.max(1.1, rl)); } X.armTick(P.mech, dt, G.view === 'cockpit' || shield() || g.rl <= 0 || g.sw > 0 || P.hp.armL <= 0 || P.mel >= 0); };
const ph = P.hurt; P.hurt = (d, dir, type) => { const t0 = G.stats.taken; ph(d, dir, type); const t = G.stats.taken - t0, a = A(); if (type === 'missile' && t > 13 && !busy() && P.landed && a.k && !a.out && /^hit[FB]$/.test(a.id) && a.u < .05 && !shield()) { if (a.id === 'hitF') go('blast', { sp: 1.05, fade: .1 }, .75); } };
/* the others: everything they do takes a little longer, the steps, the shots and the falls alike, so that it looks as heavy as it is */
const sp = C.spawn; C.spawn = (kind, p) => { const e = sp(kind, p), k = S.PACE[kind]; if (!e || !k) return e; const u = e.update, h = e.hurt; e.update = dt => u.call(e, dt * k); if (kind === 'mang' && e.m?.p) e.hurt = (d, at, x, dart) => { h.call(e, d, at, x, dart); const a = e.m.acts; if (d > 75 && e.alive && a && a.k && !a.out && a.id === 'hitF' && a.u < .05) { a.play([['blast', 0]], { sp: 1, fade: .1 }); S.n.blast++; e.fireT = Math.max(e.fireT || 0, 1.8); } }; return e; };
const rs = P.reset; P.reset = () => { rs(); was = calm = over = rest = 0; rl = 0; P.mech.armAct = null; };
})();
