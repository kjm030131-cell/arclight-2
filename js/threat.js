// threat.js : radar warning receiver and own fire-control lock. One place decides, sound and displays both read it
(() => {
const T = window.THREE, G = window.G, R = G.rwr = { list: [], level: 0, dir: 0 }; let tw = 0, ta = 0, tb = 0, inh = false; const NAME = ['', '적 탐지', '추적당함', '조준당함', '미사일']; R.name = NAME;
const cam = new T.Vector3(), v = new T.Vector3();
R.reset = () => { R.list = []; R.level = 0; Object.assign(G.player, { acq: 0, acqT: null, fixed: false }); tw = ta = 0; tb = 2; };
R.update = dt => {
  const P = G.player, C = G.combat, l = []; if (!P.alive || P.boot < 3) { R.list = l; R.level = 0; G.audio.lockTone(false); return; }
  for (const e of G.enemies) { const D = e.pos.distanceTo(P.pos); if (D < 620 || e.kind === 'jang') l.push({ p: e.pos, lv: e.threat || 1, kind: e.kind, D }); }
  for (const m of C.missiles) if (!m.tgt) l.push({ p: m.p, lv: 4, kind: 'msl', D: m.p.distanceTo(P.pos) });
  for (const t of l) t.a = G.wrap(-(G.yawTo(t.p.x - P.pos.x, t.p.z - P.pos.z) - P.aimYaw));                       // 0 ahead, + to the right
  l.sort((a, b) => b.lv - a.lv || a.D - b.D); R.list = l; const top = l[0], lv = top ? top.lv : 0; if (lv > R.level) tw = 0; R.level = lv; R.dir = top ? top.a : 0;
  if (top && (tw -= dt) <= 0) { tw = [0, 2.4, .72, .17, .46][lv]; G.audio.warn('rwr' + lv, [0, .28, .5, .62, .85][lv], Math.sin(top.a) * .9); }
  // own lock: the sight must rest on one target before the gun will lead it
  const t = P.boot >= 4 ? P.target : null; if (t !== P.acqT) { if (P.fixed) G.audio.warn('lost', .4, 0); P.acqT = t; P.acq = 0; P.fixed = false; ta = 0; }
  if (t) { cam.copy(G.camera.position); const an = v.copy(t.mid()).sub(cam).angleTo(G.camera.getWorldDirection(cam.set(0, 0, 0))), good = an < .2; P.acq = G.clamp(P.acq + (good ? dt * (1 + .15 * (P.upLock || 0)) / ((P.hp.head > 0 ? .75 : 1.6) * (1 + .7 * G.world.squall + (G.world.static > 0 ? 1.5 : 0))) : -dt * .8), 0, 1); if (!P.fixed && P.acq >= 1) { P.fixed = true; G.audio.warn('fixed', .55, 0); } if (P.fixed && P.acq <= 0) { P.fixed = false; G.audio.warn('lost', .4, 0); } if (!P.fixed && good && (ta -= dt) <= 0) { ta = .36 - .2 * P.acq; G.audio.warn('acq', .32 + .12 * P.acq, 0); } }
  G.audio.lockTone(P.fixed);
  // breath in the helmet follows the load
  const load = G.clamp((P.g - 3) / 9, 0, 1) + (P.boosting ? .35 : 0) + (P.hitT < 2 ? .35 : 0); if ((tb -= dt) < 0) { inh = !inh; tb = (inh ? 1.15 : 1.7) * (1 - .42 * Math.min(1, load)); G.audio.play(inh ? 'inhale' : 'exhale', { gain: .05 + .3 * Math.min(1, load), rate: 1 + .25 * load }); }
};
})();
