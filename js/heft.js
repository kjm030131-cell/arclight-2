// heft.js : a fight between heavy machines. Plates that turn a shot aside or let it through by where and how it lands, guns that push back, and a frame that turns as slowly as it weighs
(() => {
const T = window.THREE, G = window.G, C = G.combat, P = G.player, cl = G.clamp, H = G.heft = { n: { skip: 0, rear: 0, side: 0 } }, a = new T.Vector3(), b = new T.Vector3(); let said = 0, told = 0;
const note = s => { if (G.time > said) { said = G.time + .9; G.hud.note(s, 1); } };
/* front plates are thick, the flanks thinner, the back is machinery. A light round that lands on the edge of a front plate slides off */
H.plate = (e, at, d, dart) => {
  a.copy(at).sub(e.pos); const s = Math.sin(e.yaw), k = Math.cos(e.yaw), x = a.x * k - a.z * s; b.copy(at).sub(P.pos).setY(0).normalize(); const face = b.x * s + b.z * k; // 1: met head on, -1: from behind
  const edge = Math.abs(x) > 1.7 || a.y > 5.6 || a.y < -4.6; if (face < -.45) { H.n.rear++; note('후면 관통'); return 1.6; } if (face < .4) { H.n.side++; return 1.12; }
  if (!dart && d < 45 && edge && Math.random() < .42) { H.n.skip++; note('도탄'); G.audio.play('clang', { pos: at, gain: .55, rate: 1.5 }); b.negate(); b.x += (Math.random() - .5) * 1.4; b.y += Math.random() * .8; for (let i = 0; i < 6; i++) G.fx.fire.add({ x: at.x, y: at.y, z: at.z, vx: b.x * 60 + (Math.random() - .5) * 26, vy: b.y * 60 + Math.random() * 20, vz: b.z * 60 + (Math.random() - .5) * 26, g: -30, life: .35, s0: .3, s1: .05, a: 1, c: [5, 3, 1.2] }); return .22; }
  return .86; };
const sp = C.spawn; C.spawn = (kind, p) => { const e = sp(kind, p); if (kind !== 'mang') return e; const hurt = e.hurt; e.hurt = (d, at, h, dart) => { if (e.alive && at && !C.ally && !P.cutting && !(e.bk > 0) && d < 9000) { const k = H.plate(e, at, d, dart); d *= k; if (k > 1.5 && !told) { told = 1; G.hud.radio?.('최지우 중위', '등 쪽은 장갑이 얇아요. 옆으로 돌아서 뒤를 노려 보세요.', 4); } } hurt.call(e, d, at, h, dart); }; return e; };
/* what the frame carries: 1 is the bare machine with its own rifle */
H.mass = () => { const w = G.guns.cur(), o = G.kit?.mass || 0; let m = 1 + (1 - (w.heavy || 1)) * 1.6 + (G.sword.id && G.sword.id !== 'none' ? G.sword.id === 'tower' ? .14 : .06 : 0) + o; if (P.hp.armL <= 0) m -= .04; return cl(m, .9, 1.5); };
/* a shot shoves the machine the other way: planted feet take most of it, in the air and in orbit nothing does */
H.kick = (d, rec) => { const k = rec * (G.orbit.on ? 2.6 : P.landed ? P.slide ? 1.5 : .7 : 2.1) / H.mass(); P.vel.addScaledVector(d, -k); P.pr += rec * (P.landed ? .035 : .05); P.yr -= rec * .022; if (rec > 2) { P.sv -= rec * .5; P.kick(.10 * rec); if (P.landed && !G.orbit.on) for (let i = 0; i < 6; i++) G.fx.dust(P.pos.x + (Math.random() - .5) * 5, P.floor + .5, P.pos.z + (Math.random() - .5) * 5, 3); } };
/* a hard hit also knocks the sights off */
const ph = P.hurt; P.hurt = (d, dir, type) => { const was = G.stats.taken; ph(d, dir, type); const t = G.stats.taken - was; if (t > 6 && type !== 'stream' && P.alive) { const k = Math.min(.05, t * .0016) * (P.hp.armR <= 0 ? 1.5 : 1); P.look?.((Math.random() - .5) * 2 * k, (Math.random() - .3) * k); } };
/* the state of the machine being looked at, for the target screen */
H.parts = e => { if (!e || !e.brawl) return null; const L = { head: .15, armR: .20, armL: .20, leg: .24, pack: .26 }, o = {}; for (const k in L) o[k] = e.off[k] || k === 'armL' && e.lost ? 0 : cl(1 - (e.lh[k] || 0) / (e.max * L[k]), .05, 1); o.core = cl(e.hp / e.max, 0, 1); return o; };
})();
