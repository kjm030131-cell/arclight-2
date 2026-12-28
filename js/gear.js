// gear.js : money and what it buys. Frames, guns, tuning and paint, all kept in the browser
(() => {
const T = window.THREE, G = window.G, P = G.player, W = G.WEAPONS, $ = i => document.getElementById(i), cl = G.clamp;
const B = G.gear = { pop: 0, popT: 0, world: false };
const FR = B.FR = { arclight: 0, falcon: 8000, longshore: 12000, breakwater: 16000, nightjar: 30000 }, OPT = B.OPT = { none: 0, smoke: 1500, gaff: 2000, mortar: 3000, siege: 5000 }, SHD = () => G.sword.SHIELDS;
/* five steps each */
const UP = B.UP = { arm: ['장갑', '부위 내구도 10% 증가'], eng: ['추진기', '가속과 최고 속도 6% 증가'], gun: ['무장 출력', '모든 주무장과 차지샷 위력 8% 증가'], mag: ['탄창', '장탄수 12% 증가, 재장전 빨라짐'], msl: ['미사일', '다중 미사일 2발 추가'], lock: ['조준 장치', '락온 속도 15% 증가'] }, STEP = [800, 1600, 3000, 5200, 8500];
const SLOT = { A: '주 장갑', B: '보조 장갑', S: '장식', L: '발광부' }, COL = { A: ['#b6b3ab', '#5d6a72', '#1f2428', '#6e1c22', '#1d3a5c', '#20483c', '#8f7440', '#7a4a2e'], B: ['#1d2b45', '#24282d', '#8d1f24', '#14474e', '#7d6a3a', '#54345e', '#a39f95', '#3f4a24'], S: ['#9a6c26', '#8b9298', '#a8431b', '#2c6f86', '#5c2a6b', '#23252b'], L: ['#4fd2ff', '#ff4a30', '#7dff9a', '#ffb23c', '#c08bff', '#fff1d8'] }, PAINT = 300;
const FRESH = () => ({ cr: 1500, frames: ['arclight'], weps: ['beam', 'rifle'], opts: ['none', 'smoke'], shields: ['none', 'kite'], cur: 'arclight', load: {}, up: {}, paint: {}, earned: 0 });
const read = () => { let d = null; try { d = JSON.parse(localStorage.getItem('al-gear') || 'null'); } catch (e) {} if (d) return { ...FRESH(), ...d }; d = FRESH(); try { // pilots from before there was money are paid for what they had already done
  const o = JSON.parse(localStorage.getItem('im-saga') || 'null'), n = o && o.done ? o.done.length : 0; if (n) { d.cr += n * 2500; const f = localStorage.getItem('im-pick'); if (f in FR && !d.frames.includes(f)) { d.frames.push(f); d.cur = f; } } } catch (e) {} return d; };
let D = B.d = read(); const save = B.save = () => { try { localStorage.setItem('al-gear', JSON.stringify(B.real != null ? { ...D, cr: B.real } : D)); } catch (e) {} };
B.reload = () => { D = B.d = read(); }; B.reset = () => { D = B.d = FRESH(); save(); };
B.lv = (k, f = P.F.id) => (D.up[f] || {})[k] || 0; B.hasS = k => D.shields.includes(k) || k === 'tower' && D.frames.includes('breakwater'); B.loadout = (f = D.cur) => { const L = { a: 'beam', b: 'rifle', o: 'smoke', ...D.load[f] }; if (L.s === undefined || !SHD()[L.s]) L.s = G.sword.usual(f); return L; };
B.earn = (n, why) => { n = Math.round(n); if (!n) return; D.cr = Math.max(0, D.cr + n); if (n > 0) D.earned += n; B.pop = B.popT > 0 && !why && !B.why ? B.pop + n : n; B.why = why || ''; B.popT = why ? 3.4 : 2.2; save(); G.audio.play('coin', { gain: n > 900 ? .7 : .4, rate: n > 900 ? .9 : 1.15 }); };
B.kill = e => B.earn(({ wisp: 60, mang: 300, jang: 5000 })[e.kind] || 0);

/* ---------- making the machine match the garage ---------- */
const SRC = { A: 'A', B: 'B', S: 'S', L: 'L' }, mats = {};
B.paint = () => { const r = P.mech; if (!r || !r.frame) return; const pal = G.models.palettes[r.frame], id = r.frame, want = B.world || B.show ? D.paint[id] || {} : {}, mine = mats[id] ||= {}; if (!r.tagged || r.taggedGun !== r.gun) { r.root.traverse(o => { if (!o.isMesh || o.userData.slot !== undefined) return; o.userData.slot = null; for (const k in SRC) if (o.material === pal[k]) { o.userData.slot = k; o.userData.base = o.material; break; } }); r.tagged = true; r.taggedGun = r.gun; }
  for (const k in SRC) { const c = want[k]; if (!c) continue; const m = mine[k] ||= pal[k].clone(); if (pal[k].onBeforeCompile) m.onBeforeCompile = pal[k].onBeforeCompile; m.color.set(c); if (k === 'L') m.color.multiplyScalar(2.6); }
  G.models.skin.paint(r, want.A, want.B);
  r.root.traverse(o => { if (o.isMesh && o.userData.slot) o.material = want[o.userData.slot] ? mine[o.userData.slot] : o.userData.base; }); const l = want.L; P.beamC = l ? new T.Color(l).multiplyScalar(3.4).toArray().map(v => v + .5) : null; };
let parts = null;
B.off = () => { B.world = B.show = false; if (parts) { for (const k in parts) G.PARTS[k][1] = parts[k]; parts = null; } P.gk = 1; P.upMag = P.upEng = P.upLock = 0; };
/* the owned machine, tuned. keep: leave damage and ammunition as they are */
B.equip = () => { const id = D.frames.includes(D.cur) ? D.cur : 'arclight', L = B.loadout(id), u = k => B.lv(k, id); if (parts) for (const k in parts) G.PARTS[k][1] = parts[k]; B.world = true; if (G.sword.id !== L.s) G.sword.fit(L.s); if (P.F?.id !== id || G.arms.id !== L.o || !P.F.world) { P.setFrame(id); G.arms.fit(L.o); } parts = {}; const base = G.FRAMES[id]; for (const k in G.PARTS) { parts[k] = G.PARTS[k][1]; G.PARTS[k][1] = Math.round(parts[k] * (1 + .1 * u('arm'))); }
  const e = 1 + .06 * u('eng'), w = 1 - G.arms.OPT[G.arms.id].w - SHD()[G.sword.id].w; P.F = { ...P.F, world: true, ac: base.ac * e * w, sl: base.sl * e * w, jp: base.jp * w * (1 + .03 * u('eng')), darts: base.darts + 2 * u('msl') }; P.gk = 1 + .08 * u('gun'); P.upMag = u('mag'); P.upEng = u('eng'); P.upLock = u('lock'); G.guns.fit(L.a, L.b); B.paint(); document.body.dataset.under = P.F.under ? 1 : ''; document.body.dataset.opt = G.arms.OPT[G.arms.id].n ? 1 : ''; };

/* ---------- the counter ---------- */
const num = n => n.toLocaleString(), pay = (n, f) => { if (D.cr < n) { G.audio.play('liftFail', { gain: .5 }); note(`크레딧이 ${num(n - D.cr)} 모자랍니다`); return false; } D.cr -= n; f(); save(); G.audio.play('coin', { gain: .6 }); return true; }, note = s => { const e = $('dockS'); e.textContent = s; e.classList.add('warn'); setTimeout(() => e.classList.remove('warn'), 1600); };
const bars = (l, v) => `<span class="bars">${l.map((n, i) => `<i>${n}<u style="--v:${v[i] * 10}%"></u></i>`).join('')}</span>`;
const setLoad = o => { D.load[D.cur] = { ...B.loadout(), ...o }; save(); };
/* host: { swap(fn): keep place while the machine changes } */
B.html = (tab, host) => {
  const L = B.loadout(), btn = (id, on, own, t, sub, price, extra = '') => `<button data-i="${id}" class="${on ? 'on' : ''}"><b>${t}</b><em>${on ? '장착 중' : own ? '선택' : `${num(price)} C`}</em><small>${sub}</small>${extra}</button>`;
  if (tab === 'frame') return Object.keys(FR).map(k => { const F = G.FRAMES[k]; return btn(k, D.cur === k, D.frames.includes(k), F.name, F.role, FR[k], bars(['장갑', '기동', '사거리', '격투'], F.bars)); }).join('');
  if (tab === 'gun') return `<div class="seg"><button data-s="a" class="${B.slot !== 'b' ? 'sel' : ''}">1번: ${W[L.a].name}</button><button data-s="b" class="${B.slot === 'b' ? 'sel' : ''}">2번: ${W[L.b].name}</button></div>` + Object.keys(W).map(k => btn(k, L[B.slot === 'b' ? 'b' : 'a'] === k, D.weps.includes(k), W[k].name, W[k].text, W[k].price, bars(['위력', '연사', '사거리'], W[k].bars))).join('') + '<h3>쉴드. 필요할 때만 장착</h3>' + Object.keys(SHD()).map(k => { const s = SHD()[k]; return btn('s_' + k, L.s === k, B.hasS(k), s.name, s.text, s.price, k === 'none' ? '' : bars(['내구', '회복', '가벼움'], s.bars)); }).join('') + '<h3>보조 무장</h3>' + Object.keys(OPT).map(k => btn('o_' + k, L.o === k, D.opts.includes(k), G.arms.OPT[k].name, G.arms.OPT[k].text, OPT[k])).join('');
  if (tab === 'up') return Object.entries(UP).map(([k, [n, s]]) => { const v = B.lv(k); return `<button data-i="${k}" ${v > 4 ? 'disabled' : ''}><b>${n}</b><em>${v > 4 ? '최대' : `${num(STEP[v])} C`}</em><small>${s}</small><span class="pips">${[0, 1, 2, 3, 4].map(i => `<i class="${i < v ? 'y' : ''}"></i>`).join('')}</span></button>`; }).join('');
  if (tab === 'paint') { const c = D.paint[D.cur] || {}; return Object.entries(SLOT).map(([k, n]) => `<h3>${n}</h3><div class="cols">${COL[k].map(h => `<button data-c="${k}" data-h="${h}" class="${c[k] === h ? 'sel' : ''}" style="background:${h}" aria-label="${n} 색"></button>`).join('')}<button data-c="${k}" data-h="" class="${c[k] ? '' : 'sel'}">기본</button></div>`).join('') + `<p>한 번 칠하는 데 ${PAINT} C. 기본색으로 되돌리는 것은 무료. 발광부 색은 빔 색도 바꿉니다.</p>`; }
  return ''; };
B.bind = (tab, el, host) => {
  const re = f => host.swap(() => { f && f(); B.equip(); }); el.querySelectorAll('[data-s]').forEach(b => b.onclick = () => { B.slot = b.dataset.s; host.draw(); });
  el.querySelectorAll('[data-c]').forEach(b => b.onclick = () => { const { c, h } = b.dataset, o = D.paint[D.cur] ||= {}; if ((o[c] || '') === h) return; const go = () => { if (h) o[c] = h; else delete o[c]; }; if (h ? pay(PAINT, go) : (go(), save(), true)) { B.paint(); G.audio.play('vent', { gain: .3 }); host.draw(); } });
  el.querySelectorAll('[data-i]').forEach(b => b.onclick = () => { const k = b.dataset.i;
    if (tab === 'frame') { if (D.cur === k) return; if (!D.frames.includes(k)) { if (!pay(FR[k], () => D.frames.push(k))) return; } D.cur = k; if (!D.load[k]) D.load[k] = { ...B.loadout(k) }; save(); re(); G.audio.play('hatch', { gain: .8 }); }
    else if (tab === 'up') { const o = D.up[D.cur] ||= {}, v = o[k] || 0; if (v > 4 || !pay(STEP[v], () => o[k] = v + 1)) return; re(); G.audio.play('clang', { gain: .7 }); }
    else if (k.startsWith('o_')) { const o = k.slice(2); if (!D.opts.includes(o) && !pay(OPT[o], () => D.opts.push(o))) return; setLoad({ o }); re(); G.audio.play('clang', { gain: .6 }); }
    else if (k.startsWith('s_')) { const s = k.slice(2); if (!B.hasS(s) && !pay(SHD()[s].price, () => D.shields.push(s))) return; setLoad({ s }); re(); G.audio.play(s === 'none' ? 'servoUp' : 'clamp', { gain: .7 }); }
    else { if (!D.weps.includes(k) && !pay(W[k].price, () => D.weps.push(k))) return; const L = B.loadout(), s = B.slot === 'b' ? 'b' : 'a', q = s === 'a' ? 'b' : 'a', n = { [s]: k }; if (L[q] === k) n[q] = L[s]; setLoad(n); re(); if (s === 'b') { G.guns.i = 1; G.guns.show(); } G.audio.play('swap', { gain: .8 }); }
    host.draw(); });
};
})();
