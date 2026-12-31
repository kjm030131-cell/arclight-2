// gfx.js : every picture setting by itself, and the sets they come in. Read by the frame pipeline, the city and the weather
(() => {
const G = window.G, X = G.gfx = {}, get = (k, d) => { try { return localStorage.getItem(k) ?? d; } catch (e) { return d; } }, put = (k, v) => { try { localStorage.setItem(k, v); } catch (e) {} };
/* key: name, choices, [low, middle, high, best], how heavy, what it does */
const L3 = [['low', '낮음'], ['high', '높음'], ['ultra', '최고']], OF = [['0', '끔'], ['1', '켬']];
X.LIST = [['화면', [
  ['scale', '해상도 배율', [['50', '50%'], ['75', '75%'], ['a', '자동'], ['100', '100%'], ['125', '125%'], ['150', '150%']], ['75', 'a', 'a', '100'], 3, '낮추면 가장 크게 빨라집니다'],
  ['dyn', '자동 해상도', OF, ['1', '0', '0', '0'], 0, '켜면 느릴 때 해상도를 80%까지 낮춥니다. 끄면 항상 원본 화질입니다'],
  ['aa', '안티에일리어싱', [['0', '끔'], ['f', 'FXAA'], ['2', 'MSAA 2x'], ['4', 'MSAA 4x'], ['8', 'MSAA 8x']], ['f', '2', '4', '4'], 2, '계단처럼 보이는 가장자리를 다듬습니다'],
  ['cap', '프레임 제한', [['30', '30'], ['60', '60'], ['120', '120'], ['0', '없음']], ['0', '0', '0', '0'], 0, ''],
  ['fps', '프레임 표시', OF, null, 0, ''],
  ['fov', '시야각', [60, 100, 1, '°'], null, 0, '']]],
 ['빛과 그림자', [
  ['shadow', '그림자 해상도', [['0', '끔'], ['1024', '낮음'], ['2048', '보통'], ['3072', '높음'], ['4096', '최고']], ['1024', '2048', '3072', '4096'], 2, ''],
  ['soft', '그림자 가장자리', [['0', '또렷하게'], ['1', '부드럽게'], ['2', '거리에 따라']], ['0', '1', '2', '2'], 1, '거리에 따라: 물체에서 멀수록 흐려집니다'],
  ['ao', '앰비언트 오클루전', [['0', '끔'], ['1', '보통'], ['2', '높음']], ['0', '1', '1', '2'], 1, '틈과 모서리의 그늘'],
  ['gi', '간접광 레이트레이싱', [['0', '끔'], ['1', '보통'], ['2', '높음']], ['0', '1', '1', '2'], 2, '햇빛을 받은 벽과 땅의 색이 주변 그늘로 번집니다'],
  ['cs', '접촉 그림자', OF, ['0', '1', '1', '1'], 1, '작은 물체와 틈까지 그림자가 집니다'],
  ['ssr', '화면 공간 반사', [['0', '끔'], ['1', '보통'], ['2', '높음']], ['0', '0', '1', '2'], 2, '젖은 바닥, 강과 바다, 유리창에 주변이 비칩니다'],
  ['mir', '유리창 거울 반사', [['0', '끔'], ['1', '보통'], ['2', '높음'], ['3', '최고']], ['0', '1', '2', '3'], 2, '유리 건물에 맞은편 건물과 거리, 내 기체가 거울처럼 비칩니다'],
  ['fog', '볼류메트릭 안개', [['0', '끔'], ['1', '보통'], ['2', '높음']], ['0', '1', '1', '2'], 2, '안개에 빛줄기와 건물 그림자가 집니다'],
  ['ray', '햇살', OF, ['0', '1', '1', '1'], 1, ''],
  ['bloom', '블룸', [0, 150, 10, '%'], ['70', '100', '100', '100'], 1, '밝은 빛이 번지는 정도'],
  ['ae', '자동 노출', OF, ['0', '1', '1', '1'], 0, '어두운 곳과 밝은 곳에 눈이 적응합니다']]],
 ['세계', [
  ['view', '시야 거리', L3, ['low', 'high', 'high', 'ultra'], 3, '건물과 지형이 보이는 거리'],
  ['detail', '사물 디테일', L3, ['low', 'high', 'high', 'ultra'], 2, '창틀, 거리 소품, 파편의 양'],
  ['traffic', '교통량', [['low', '적음'], ['high', '많음']], ['low', 'high', 'high', 'high'], 1, ''],
  ['nm', '노멀맵', OF, ['0', '1', '1', '1'], 1, '벽돌, 석재, 콘크리트의 요철']]],
 ['카메라 효과', [
  ['mb', '모션 블러', [['0', '끔'], ['1', '약하게'], ['2', '강하게']], ['0', '1', '1', '1'], 1, '빠르게 움직일 때 풍경만 흐려집니다'],
  ['dof', '피사계 심도', OF, ['0', '1', '1', '1'], 1, '컷씬, 격납고, 사진 모드의 배경 흐림'],
  ['sharp', '선명도', [0, 100, 10, '%'], ['50', '30', '30', '30'], 0, ''],
  ['grain', '필름 입자', OF, ['0', '1', '1', '1'], 0, ''],
  ['ca', '색수차', OF, ['0', '1', '1', '1'], 0, ''],
  ['vig', '비네트', OF, ['1', '1', '1', '1'], 0, '화면 모서리를 어둡게 합니다']]]];
const ALL = X.LIST.flatMap(g => g[1]), TIER = ['low', 'mid', 'high', 'ultra'], v = X.v = {}; X.NAMES = { low: '낮음', mid: '보통', high: '높음', ultra: '최고', own: '사용자 지정' };
const def = { fps: '0', fov: '78' };
X.preset = t => { const i = TIER.indexOf(t); if (i < 0) return; for (const [k, , , p] of ALL) if (p) v[k] = p[i]; X.save(); };
X.tier = () => TIER.find((t, i) => ALL.every(([k, , , p]) => !p || k === 'cap' || k === 'dyn' || v[k] === p[i])) || 'own';
X.save = () => { put('al-gfx', JSON.stringify(v)); X.on(); };
/* the older one-word setting still tells the rest of the game how rich the scene may be */
X.on = () => { G.quality = v.detail; G.baseFov = +v.fov; }; X.cut = {}; X.n = k => { const a = +v[k] || 0, c = X.cut[k]; return c === undefined || a <= c ? a : c; };
let old = null; try { old = JSON.parse(get('al-gfx', 'null')); } catch (e) {}
const t0 = { low: 'low', ultra: 'high' }[get('hdc-q', G.touch ? 'low' : 'high')] || 'mid', i0 = Math.max(0, TIER.indexOf(t0)); for (const [k, , o, p] of ALL) { const s = old && old[k], ok = s != null && (typeof o[0] === 'number' ? +s >= o[0] && +s <= o[1] : o.some(q => q[0] === String(s))); v[k] = ok ? String(s) : p ? p[i0] : def[k]; } /* a setting that is new since the last visit takes the value of the set the others belong to */ if (old) { const t = TIER.findIndex((t, i) => ALL.every(([k, , , p]) => !p || k === 'cap' || k === 'dyn' || old[k] == null || String(old[k]) === p[i])); if (t >= 0) for (const [k, , , p] of ALL) if (p && old[k] == null) v[k] = p[t]; } if (old && old.mir === '1' && !old.mv) v.mir = String(1 + (+v.ssr || 0)); if (!(old?.mv >= 2) && v.scale !== '75') v.dyn = '0'; v.mv = 2; X.on();

/* ---------- the page ---------- */
X.build = (el, apply) => {
  const pr = document.createElement('div'); pr.className = 'gfxP'; const body = document.createElement('div'); body.className = 'gfxB'; el.append(pr, body); const upd = [];
  const show = () => { const t = X.tier(); pr.querySelectorAll('button').forEach(b => { const on = b.dataset.t === t; b.classList.toggle('sel', on); b.setAttribute('aria-pressed', on); }); upd.forEach(f => f()); };
  for (const t of [...TIER, 'own']) { const b = document.createElement('button'); b.type = 'button'; b.dataset.t = t; b.textContent = X.NAMES[t]; if (t === 'own') b.disabled = true; b.onclick = () => { X.preset(t); apply(); show(); }; pr.append(b); }
  for (const [h, items] of X.LIST) { const s = document.createElement('section'), H = document.createElement('h3'); H.textContent = h; s.append(H);
    for (const [k, name, o, , w, tip] of items) { const l = document.createElement('label'), a = document.createElement('span'); a.innerHTML = `<b></b><i></i>`; a.firstChild.textContent = name; a.lastChild.textContent = [tip, w ? `성능 영향 ${['', '작음', '중간', '큼'][w]}` : ''].filter(Boolean).join('. '); l.append(a); let c;
      if (typeof o[0] === 'number') { const r = document.createElement('div'); c = document.createElement('input'); c.type = 'range'; [c.min, c.max, c.step] = o; const n = document.createElement('output'); r.append(c, n); l.append(r); c.oninput = () => { v[k] = c.value; n.textContent = c.value + o[3]; X.save(); apply(k); show(); }; upd.push(() => { c.value = v[k]; n.textContent = v[k] + o[3]; }); }
      else { c = document.createElement('select'); for (const [q, n] of o) c.add(new Option(n, q)); l.append(c); c.onchange = () => { v[k] = c.value; X.save(); apply(k); show(); }; upd.push(() => { c.value = v[k]; }); }
      c.id = 'gf_' + k; s.append(l); }
    body.append(s); }
  X.show = show; show(); };
})();
