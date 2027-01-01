// strip.js : in the bay the SWIFT's armour can be taken off to see the frame, and put back on. On the quay-side shop and in the hangar alike; nowhere else
(() => {
const G = window.G, P = G.player, S = G.swift, H = G.hangar, Z = G.simu, $ = i => document.getElementById(i); if (!S?.strip) return; const A = G.strip = { want: 0, k: 0 }; let seen = 0, last = 0;
const html = () => `<button data-bare="0" class="${A.want ? '' : 'sel'}">외장 장착</button><button data-bare="1" class="${A.want ? 'sel' : ''}">외장 탈거</button>`, els = [];
const draw = () => { const on = P.F?.id === 'nightjar'; for (const e of els) { e.hidden = !on; e.querySelectorAll('button').forEach(b => b.classList.toggle('sel', +b.dataset.bare === A.want)); } };
const add = (host, before, cls, head) => { if (!host) return; const d = document.createElement('div'); d.className = cls; d.innerHTML = head ? `<h3>외장</h3><div class="row">${html()}</div><p>외장을 떼면 늑골, 구동기, 배선과 실린더가 보입니다.</p>` : html(); host.insertBefore(d, before); els.push(d); d.querySelectorAll('button').forEach(b => b.onclick = () => A.set(+b.dataset.bare)); };
A.set = v => { if (A.want === v) return; A.want = v; G.audio.play('servoUp', { gain: .5, rate: v ? .8 : 1 }); G.audio.play('vent', { gain: .25 }); draw(); };
add($('dock'), $('dockL'), 'seg bare', false); { const g = document.querySelector('.pg.frame .colR'); add(g, g?.querySelector('.guns'), 'opts bare', true); }
/* the plates move only while somebody is looking at them in a bay */
const step = dt => { const r = P.mech; if (!r?.coat) return; seen = 3; const to = A.want, v = A.k; A.k = G.clamp(v + Math.sign(to - v) * dt / 2.4, 0, 1); if (A.k !== v || (r.bareK || 0) !== A.k) { S.strip(r, A.k); const n = Math.floor(A.k * 9); if (n !== last) { last = n; G.audio.play(to ? 'servoUp' : 'clamp', { gain: .22, rate: 1.1 + n * .05 }); } if (A.k === to && v !== to) G.audio.play(to ? 'switch' : 'clang', { gain: .4 }); } };
const st = H.stand; H.stand = (dt, calm) => { if (calm) A.off(); else step(dt); st(dt, calm); draw1(); }; let was = ''; const draw1 = () => { const q = P.F?.id + A.want; if (q !== was) { was = q; draw(); } };
const sl = G.saga.still; let dk = false; G.saga.still = dt => { if (Z.dock) { if (!dk) { dk = true; G.melt.heal(P.mech); } step(dt); draw1(); } return sl(dt); };
A.off = () => { A.want = A.k = 0; for (const k in P.rigs) if (P.rigs[k].bareK) S.strip(P.rigs[k], 0); };
const pp = P.pose; P.pose = dt => { if (!Z.dock) { dk = false; if (A.k || A.want) A.off(); } return pp(dt); };
})();
