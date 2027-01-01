// frames.js : the hangar line-up. the Terra Armor series
(() => {
const T = window.THREE, G = window.G, X = G.models, { Rig, hand, sword, piston, pair, fingers } = X.parts;
/* handling. arm: armour, wk/sl/jp/ac: walk, slide, leap, air thrust, ld: lift drain, dr/dt/bd/bv/bl: gun period, damage, speed, life */
const base = X.parts.base = { arm: 1, wk: 1, sl: 1, jp: 1, ac: 1, ld: 1, prop: 1, dt: .24, bd: 30, bv: 1000, blife: 1.1, bh: 3, bw: .4, blen: 22, n: 1, sp: 0, rec: 1, rate: 1, gun: '빔 라이플', hv: 300, ht: 1.15, hr: 1000, hcd: 1.6, hh: 24, zoom: 9, heavy: '차지샷', darts: 12, cut: 280, rch: 0, lun: 95 };
G.FRAMES = {
  nightjar: { ...base, id: 'nightjar', code: 'TA-09', name: 'SWIFT', role: '최상위 가변 전술기', text: '비행형으로 변형하면 탑승기 없이 초고속으로 날고, 우주에서 그대로 대기권에 돌입합니다. 돌파에는 부스터가 필요합니다. 전용 라이플과 쌍열 캐논, 칼날 쉴드를 갖췄습니다.', bars: [8, 10, 9, 10], cruise: true, morph: true, under: 6, arm: 1.12, wk: 1.12, sl: 1.14, jp: 1.14, ac: 1.12, ld: .85, dt: .2, bd: 27, bv: 1150, hv: 330, ht: 1.0, cut: 340, rch: 1.5, lun: 125, gun: '중입자 장포신 라이플' },
  arclight: { ...base, id: 'arclight', code: 'TA-07', name: 'ARCLIGHT', role: '범용 주력기', text: '테라 아머 7호기, 우리엘 1의 기체. 방패로 정면 피해를 줄이고, 라이플과 검을 고루 씁니다.', bars: [7, 8, 7, 8], shield: .72, arm: 1.12, wk: 1.05, sl: 1.06, jp: 1.05, ac: 1.05, dt: .22, bd: 31, bv: 1080, hv: 340, cut: 330, rch: 1, lun: 115, gun: '빔 카빈' },
  falcon: { ...base, id: 'falcon', code: 'TA-05', name: 'HALCYON', role: '고속 강습기', text: '빠르고 균형 잡힌 기체. 빔 라이플과 다중 미사일 12발을 씁니다.', bars: [6, 9, 6, 6] },
  longshore: { ...base, id: 'longshore', code: 'TA-11', name: 'LONGSHORE', role: '장거리 저격기', text: '장거리 저격포를 듭니다. 차지샷을 모으면 조준경처럼 확대됩니다. 장갑이 얇고 느립니다.', bars: [4, 5, 10, 3], arm: .85, wk: .9, sl: .84, jp: 1.12, ac: .82, ld: .75, dt: .92, bd: 150, bv: 1900, blife: .8, bh: 9, bw: .55, blen: 46, rec: 2.4, rate: .62, gun: '저격포', hv: 620, ht: 1.7, hr: 1600, hcd: 2.4, hh: 34, zoom: 34, darts: 8, cut: 170, lun: 60 },
  breakwater: { ...base, id: 'breakwater', code: 'TA-04', name: 'BREAKWATER', role: '근접 중장갑기', text: '두꺼운 장갑과 방패, 4연장 샷건을 갖췄습니다. 블레이드가 길어 멀리서도 파고듭니다. 원거리에 약합니다.', bars: [10, 6, 4, 10], arm: 1.65, wk: .84, sl: 1.0, jp: .86, ac: .95, ld: 1.35, dt: .7, bd: 17, bv: 760, blife: .34, bh: 8, bw: .32, blen: 12, n: 9, sp: .05, rec: 2.2, rate: .72, gun: '4연장 샷건', hv: 460, ht: .8, hr: 170, hcd: 1.4, hh: 22, zoom: 4, heavy: '근접 차지샷', darts: 6, cut: 560, rch: 5, lun: 145 } };
})();
