// kit.js : bolt-on armour for the hero frame. Bought in the garage, worn over the sculpt, each with its own gain and its own weight
(() => {
const T = window.THREE, G = window.G, P = G.player, S = G.models.skin, V = (x, y, z) => new T.Vector3(x, y, z);
const K = G.kits = { SLOT: { back: '배낭', pad: '어깨', hip: '허리', leg: '정강이' }, /* the SWIFT changes plates instead of wearing more of them: each of these replaces a piece of its armour */ SWIFT: { head: '머리 안테나', pad: '어깨 장갑', arm: '팔 장갑', leg: '종아리' }, OPT: {
  ear: { only: 'nightjar', slot: 'head', alt: 'ear', name: '후퇴형 안테나', text: '머리 뒤로 눕힌 짧은 안테나. 공기 저항이 줄어 최고 속도 2% 증가', price: 1800, sl: .02 },
  cowl: { only: 'nightjar', slot: 'pad', alt: 'cowl', name: '겹장갑 어깨', text: '둥글게 덮는 이중 장갑. 양팔 내구도 25% 증가, 최고 속도 1% 감소', price: 4200, hp: { armL: .25, armR: .25 }, sl: -.01 },
  brace: { only: 'nightjar', slot: 'arm', alt: 'brace', name: '넓은 팔 방호판', text: '칼날 대신 넓은 방호판. 양팔 내구도 15% 증가', price: 2600, hp: { armL: .15, armR: .15 } },
  calf: { only: 'nightjar', slot: 'leg', alt: 'jet', name: '종아리 부스터', text: '종아리 바깥에 추진기를 더한다. 가속 7%, 상승력 6% 증가', price: 5200, ac: .07, jp: .06 },
  boost: { slot: 'back', name: '고기동 추진 배낭', text: '가속 9%, 최고 속도 7% 증가', price: 4200, ac: .09, sl: .07, w: .0 },
  rack: { slot: 'back', name: '중화력 미사일 배낭', text: '다중 미사일 4발 추가. 가속 4% 감소', price: 5200, darts: 4, ac: -.04 },
  heavy: { slot: 'pad', name: '중장갑 어깨', text: '양팔 내구도 30%, 몸통 8% 증가. 최고 속도 2% 감소', price: 3600, hp: { armL: .3, armR: .3, core: .08 }, sl: -.02 },
  binder: { slot: 'hip', name: '허리 추진기', text: '가속 6%, 상승력 8% 증가', price: 3200, ac: .06, jp: .08 },
  guard: { slot: 'leg', name: '무릎 방호판', text: '다리 내구도 40% 증가. 가속 2% 감소', price: 2400, hp: { leg: .4 }, ac: -.02 } } };
/* where each piece sits: rig part, position, size, turn */
const AT = K.AT = {
  boost: [['chest', 0, 2.3, 2.15, 4.1, 0, 0, 0, 1]], rack: [['chest', 0, 2.9, 1.9, 4.9, 0, 0, 0, 1]],
  heavy: [['padL', -1.15, .95, 0, 2.7, 0, 0, 0, 1], ['padR', 1.15, .95, 0, 2.7, 0, 0, 0, -1]],
  binder: [['pelvis', -2.0, -1.7, 1.15, 4.0, 0, 0, 0, 1], ['pelvis', 2.0, -1.7, 1.15, 4.0, 0, 0, 0, -1]],
  guard: [['shinL', 0, -1.6, -.42, 3.7, 0, 0, 0, 1], ['shinR', 0, -1.6, -.42, 3.7, 0, 0, 0, -1]] };
const N = { boost: 'boost', rack: 'rack', heavy: 'pad', binder: 'hip', guard: 'shin' };
/* the pack and the hip pods have real nozzles; the bells they cover go quiet */
const JET = { boost: [['chest', -1.02, .58, 3.72, .36, 6.0, [0, -.53, .85]], ['chest', 1.02, .58, 3.72, .36, 6.0, [0, -.53, .85]]], binder: [['pelvis', -2.0, -3.62, 2.6, .24, 4.2, [0, -.75, .66]], ['pelvis', 2.0, -3.62, 2.6, .24, 4.2, [0, -.75, .66]]] };
K.can = id => id === 'arclight' || id === 'nightjar'; K.slots = id => id === 'nightjar' ? K.SWIFT : K.SLOT; K.fits = (q, id) => (q.only || 'arclight') === id;
/* on: { back: id, pad: id, hip: id, leg: id } */
K.fit = (rig, on = {}) => { if (!rig) return; if (rig.coat) { const o = {}; for (const s in on) { const q = K.OPT[on[s]]; if (q && q.only === rig.frame) o[s] = q.alt; } rig.kit = on; G.swift.fit(rig, o); return; } const key = rig.frame === 'arclight' ? Object.keys(K.SLOT).map(s => on[s] || '').join() : ''; if ((rig.kitKey || '') === key) return; rig.kitKey = key; for (const o of rig.kits || []) o.parent?.remove(o); rig.kits = []; for (const f of rig.kitJ || []) { f.parent?.remove(f); const i = rig.flames.indexOf(f); if (i >= 0) rig.flames.splice(i, 1); } rig.kitJ = []; for (const f of rig.flames) f.mute = !!key && on.back === 'boost' && f.kind === 'main' && f.host === rig.p.chest; rig.kit = key ? on : {}; if (!key) return;
  for (const s in K.SLOT) { const id = on[s]; if (!AT[id]) continue; for (const [p, x, y, z, k, rx, ry, rz, m] of AT[id]) { const g = new T.Group(), o = S.piece('kit', N[id]); g.name = 'kit'; g.userData.id = id; g.position.set(x, y, z); g.rotation.set(rx, ry, rz); g.scale.set(k * m, k, k); g.add(o); rig.p[p].add(g); rig.kits.push(g); } for (const [p, x, y, z, r, l, d] of JET[id] || []) { const f = G.burn.add(rig, p, x, y, z, r, l, rig.D.flame.map(v => v * .8), 'main', d); if (f) rig.kitJ.push(f); } } };
})();
