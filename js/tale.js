// tale.js : the story around the fights. A prologue, letters from home, the evening news, records that fill up, and three more errands
(() => {
const T = window.THREE, G = window.G, S = G.saga, P = G.player, K = G.korea, O = G.orbit, Z = G.simu, A = G.tale = { on: false }, q = S.kit, { say, talk, goal, put, clear, supply, hold, mark, prop, unprop, spot, did, far, AIR, OP, CO, BA } = q, V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), R = (a, b) => a + Math.random() * (b - a), SIS = '동생의 문자', TV = '저녁 뉴스', ARG = '아르고스 조종사';

/* ---------- prologue ---------- */
const CARDS = [['title', '2189년, 궤도 전쟁 3년째.\n지구 전력의 70%는 하늘 위의 발전망, 헬리오스에서 내려온다.'], ['title', '3년 전, 아르고스 연합이 헬리오스를 점거하고 송전을 끊었다.\n사람들은 그날을 제로 데이라고 부른다.'], [0, '정부는 저 위에서 싸우는 것이 무인기뿐이라고 말한다.\n교전이 있는 밤이면 뉴스는 날씨처럼 전한다. 오늘 밤, 유성우 예보.'], [2, '사람들은 그것이 부서진 기체의 잔해라는 걸 안다.\n그래도 떨어지는 불빛에 소원을 빈다.'], [3, '하지만 그들은 모른다.\n그 조종석에, 사람이 타고 있다는 걸.']];
const el = document.getElementById('tale'), bg = el.children[0], tx = el.children[1], hint = el.children[2]; let n = 0, tm = 0;
const card = () => { clearTimeout(tm); el.classList.remove('on'); tm = setTimeout(() => { const [p, t] = CARDS[n]; bg.style.backgroundImage = p === 'title' ? 'url(skin/title.jpg)' : 'url(skin/art.jpg)'; bg.style.backgroundSize = p === 'title' ? 'cover' : '100% 500%'; bg.style.backgroundPosition = p === 'title' ? '50% 30%' : `0 ${p * 25}%`; tx.textContent = t; hint.textContent = G.touch ? '누르면 다음' : '아무 키나 누르면 다음, Esc로 건너뛰기'; el.classList.add('on'); tm = setTimeout(next, 7600); }, n ? 650 : 60); };
const end = () => { clearTimeout(tm); A.on = false; el.hidden = true; el.classList.remove('on'); }, next = () => { if (++n >= CARDS.length) end(); else card(); };
A.show = again => { if (window.__TEST && !window.__TALE && !again) return; n = 0; A.on = true; el.hidden = false; document.exitPointerLock?.(); card(); };
const key = e => { if (!A.on) return; e.preventDefault(); e.stopImmediatePropagation(); if (e.type === 'keydown' && !e.repeat) e.key === 'Escape' ? end() : next(); }; addEventListener('keydown', key, true); addEventListener('keyup', key, true); el.addEventListener('pointerdown', e => { e.stopPropagation(); next(); });

/* ---------- what arrives after a quest ---------- */
const MAIL = {
  s11: '대피소에서 옆자리 할머니가 귤을 나눠 주셨어. 위에서 쿵쿵 울릴 때마다 다들 네 이야기를 했어. 이름은 모르면서.',
  m1: '뉴스 봤어. 인천 앞바다에 불빛이 떨어졌대. 밥은 먹고 다니는 거지?', m2: '오늘은 하늘이 맑아서 이클립스가 보였어. 손 흔들었는데 봤어?', m3: '어젯밤에 잠깐 전기가 들어왔어! 온 동네가 소리를 질렀어. 혹시 이거, 알고 있었어?', m4: '부산 친구가 유성을 엄청 많이 봤대. 다들 소원 빌었다는데, 나는 그냥 무사하라고만 빌었어.', m5: '설악산에 불이 번쩍였다고 난리야. 답장 늦어도 되니까 읽었다는 표시만 해 줘.', m6: '전기가 하루 종일 들어와. 이제 집에 올 수 있는 거야? 방은 그대로 있어.', s8: '대전에 떨어질 뻔한 불빛이 하늘에서 사라졌대. 누군가 막아 준 거라고 다들 그래.', s10: '이상한 꿈을 꿨어. 저 위에 있는 사람들이 전부 집에 돌아가는 꿈.' };
let queue = [], wait = 0, news = 260; const PORT = [['오늘 밤, 유성우 예보가 있습니다. 창문을 닫고, 소원은 마음껏 비셔도 좋습니다.'], ['서해안 전력 제한이 밤 11시까지 이어집니다. 따뜻하게 입고 주무세요.'], ['정부는 궤도 전선에 투입된 것은 모두 무인기라고 거듭 밝혔습니다.']];
A.after = id => { if (MAIL[id]) queue.push([SIS, MAIL[id], 6.5]); const k = G.stats.kills; if (k > 2) queue.push([TV, `어젯밤 관측된 유성은 모두 ${k}개였습니다.`, 5]); wait = 7; };
/* the first fights teach the controls: one line at a time, only when it is useful, and never twice */
let seen = {}; try { seen = JSON.parse(localStorage.getItem('im-coach') || '{}') || {}; } catch (e) {} let gap = 0, held = 0, ft = 0; const kn = k => G.keys.name(k);
const COACH = [
  ['fire', () => ft > 1.2, () => `좌클릭으로 사격. ${kn('w1')}, ${kn('w2')}로 총을 바꿉니다`],
  ['guard', () => G.enemies.some(e => e.alive && e.kind === 'mang') && P.hp.core < G.PARTS.core[1] * .8, () => `${kn('guard')}를 누르고 있으면 쉴드로 막습니다. ${kn('boost')}를 짧게 누르면 회피`],
  ['flare', () => G.combat.nearest < 420, () => `미사일이 다가오면 ${kn('flare')}로 교란탄을 뿌리세요`],
  ['saber', () => G.enemies.some(e => e.alive && e.kind === 'mang' && e.pos.distanceTo(P.pos) < 90), () => `${kn('melee')}로 광선검을 꺼내고 좌클릭으로 벱니다`],
  ['multi', () => ft > 5 && P.darts > 0 && G.enemies.filter(e => e.alive).length > 1, () => '우클릭을 누른 채 적을 훑고 놓으면 여러 적에게 미사일이 갑니다'],
  ['heavy', () => ft > 16, () => `${kn('heavy')}를 누르고 있다가 놓으면 차지샷이 나갑니다`],
  ['fix', () => P.landed && !Z.fight && P.kits > 0 && Object.keys(P.hp).some(k => P.hp[k] < G.PARTS[k][1] * .45), () => `땅에 멈춰 서서 ${kn('fix')}를 누르면 응급 수리`]
];
A.coach = dt => { ft = Z.fight ? ft + dt : 0; if (G.touch || G.padOn || P.boot < 4 || !P.alive || S.seq || (gap -= dt) > 0) return; if (document.getElementById('alert').classList.contains('on')) { gap = .4; return; } for (const [k, on, t] of COACH) if (!seen[k] && on()) { seen[k] = 1; try { localStorage.setItem('im-coach', JSON.stringify(seen)); } catch (e) {} gap = 6.5; G.hud.alert(t(), 4200); return; } };
let sm = 0; A.tick = dt => { A.coach(dt); for (const p of S.props) if (p.smoke && (sm -= dt) < 0) { sm = .09; const o = p.o.position; G.fx.smoke.add({ x: o.x + R(-2, 2), y: o.y + 2, z: o.z + R(-2, 2), vx: R(1, 4), vy: R(5, 9), vz: R(-1, 1), drag: .2, life: R(4, 7), s0: 2, s1: 11, a: .4, c: [.05, .047, .045], k: 1, w: R(-.3, .3) }); } if (Z.fight || S.seq || S.act || !P.alive || P.boot < 4) return; if (queue.length) { if ((wait -= dt) < 0) { const m = queue.shift(); say(...m); wait = 9; G.audio.play('switch', { gain: .5 }); } return; } if ((news -= dt) < 0) { news = R(420, 700); say(TV, G.pick(PORT)[0], 5.5); } };

/* ---------- records: read at any base ---------- */
const LOG = [
  [null, '제로 데이', '3년 전, 아르고스 연합이 헬리오스의 송전을 끊은 날. 지구는 사흘 동안 불이 꺼졌고, 전쟁이 시작되었다.'], [null, '테라 궤도방위군', '지상 국가들의 연합군. 모함 이클립스를 중심으로 헬리오스 방위선을 지킨다. 우리엘은 그 선봉 편대의 이름이다.'], [null, 'TA-07 ARCLIGHT', '테라 아머 7호기. 원격 조종을 전제로 설계했다가 조종석을 다시 넣은 첫 기체다. 그래서 가슴 해치가 이 기체에만 두 겹이다.'],
  ['m1', '재밍', '궤도 전역에 깔린 전파 교란. 먼 곳에서 기체를 조종할 수 없다. 단순한 드론만 스스로 움직이고, 나머지에는 사람이 탄다. 이것은 기밀이다.'], ['m2', '모함 이클립스', '이진태 대령이 지휘하는 테라의 기함. 전투 정보실의 최지우 중위가 우리엘 편대의 무전을 맡는다.'], ['m3', '헬리오스', '짓고 운영한 것은 아르고스의 사람들이었다. 그들은 묻는다. 우리가 만든 태양을 왜 지상이 가져가느냐고.'],
  ['m4', '유성우 예보', '격추된 기체는 대기권에서 탄다. 뉴스는 그것을 유성우라고 부른다. 관측된 유성의 수는 언제나 그날의 격추 수와 같다.'], ['m5', '바엘', '아르고스의 에이스. 헬리오스 건설 노동자의 아들로 알려져 있다. 붉은 칠은 자신을 먼저 노리라는 뜻이라고 한다.'], ['m6', '케르고그모스', '헬리오스의 전력을 직접 마시는 지휘기. 조종석이 있었지만, 처음 탄 사람이 내렸다는 기록은 없다.'],
  ['s5', '검투기', '아르고스의 주력 유인기. 근접전을 두려워하지 않게 훈련받은 조종사가 탄다. 그들도 누군가의 가족이다.'], ['s7', '중계 위성', '재밍 속에서도 모함과 기체를 잇는 좁은 통로. 이것이 없으면 무전은 침묵한다.'], ['s9', '백 개의 눈', '아르고스의 궤도 감시위성망. 이름과 달리 실제로는 예순네 개였다. 이제 조금 더 줄었다.'], ['s10', '이름 없는 조종사', '태백산에서 구조된 아르고스 조종사는 포로 명단에 오르지 않았다. 최지우 중위는 보고서에 무인기 회수라고 적었다.'], ['s11', '강남 대피 기록', '경보에서 대피 완료까지 11분. 지하 상가에는 우산 3,200개가 남았다. 주인을 찾아간 것은 그중 절반이다.']];
A.html = () => { const L = LOG.filter(l => !l[0] || did(l[0])), M = Object.keys(MAIL).filter(did); return `<button data-tale="1"><b>도입부 다시 보기</b><small>전쟁이 시작된 이야기</small></button>` + L.map(l => `<div class="log"><b>${l[1]}</b>${l[2]}</div>`).join('') + M.map(k => `<div class="log"><b>${SIS}</b>${MAIL[k]}</div>`).join('') + (L.length < LOG.length ? `<div class="log"><small>아직 열리지 않은 기록 ${LOG.length - L.length}개</small></div>` : ''); };

/* ---------- three more errands ---------- */
const EYE = { n: '백 개의 눈 감시 위성', ...O.at(-9000, 900, -16000) };
const more = [
  { id: 's8', w: 'earth', n: '유성우 예보', where: '대전 상공', p: spot(127.385, 36.350, 700), text: '궤도에서 부서진 기체의 잔해가 대전 도심으로 떨어진다. 땅에 닿기 전에 쏘아 부숴라.', cr: 3000, *run() {
    yield* talk(OP, '격추된 기체의 잔해예요. 다 타지 못한 조각이 도심으로 떨어지고 있어요. 공중에서 부숴 주세요.', 4.6); let miss = 0, hit = 0;
    for (let w = 0; w < 3; w++) { goal(`떨어지는 잔해 격추 ${w + 1}/3`); const L = []; for (let i = 0; i < 4; i++) { const a = P.aimYaw + (i - 1.5) * .42 + R(-.1, .1), d = R(280, 460), e = G.combat.spawn('wisp', V(P.pos.x - Math.sin(a) * d, P.pos.y + R(240, 420), P.pos.z - Math.cos(a) * d)); L.push(e); const v = V(R(-14, 14), -R(30, 42) - w * 6, R(-14, 14)); let s = 0; e.hp = Math.min(e.hp, 60);
      e.update = dt => { if (!e.alive) return; e.pos.addScaledVector(v, dt); e.root.position.copy(e.pos); e.root.rotation.x += 1.7 * dt; e.root.rotation.z += 1.1 * dt; if ((s -= dt) < 0) { s = .05; G.fx.fire.add({ x: e.pos.x, y: e.pos.y, z: e.pos.z, vx: R(-4, 4), vy: 12, vz: R(-4, 4), drag: .4, life: R(.5, 1), s0: 7, s1: 1.5, a: .9, c: [4.4, 1.9, .5] }); G.fx.dust(e.pos.x, e.pos.y + 6, e.pos.z, 6, [.09, .08, .075]); } if (e.pos.y < K.floor(e.pos.x, e.pos.z, e.pos.y + 5) + 8) { miss++; e.alive = false; G.fx.boom(e.pos, 1.6); G.audio.play('bigboom', { pos: e.pos, gain: .7 }); G.scene.remove(e.root); G.enemies.splice(G.enemies.indexOf(e), 1); G.hud.alert('잔해 하나가 떨어졌습니다'); } }; }
      yield clear; yield 1.6; }
    yield* talk(OP, miss ? `${12 - miss}개를 막았어요. 떨어진 쪽은 구조대가 갔어요. 다친 사람은 없대요.` : '전부 막았어요. 저 아래 사람들은 오늘 유성이 유난히 밝았다고만 기억할 거예요.', 5); } },
  { id: 's9', w: 'space', n: '백 개의 눈', where: '아르고스 감시 위성망', p: { ...EYE }, text: '아르고스의 감시 위성이 이클립스의 움직임을 읽고 있다. 위성 6기를 부수고 호위대를 물리쳐라.', cr: 4000, *run() {
    yield* talk(CO, '저 눈들이 떠 있는 한 우리는 숨을 곳이 없다. 전부 감겨 줘라.', 4.2); goal('감시 위성 6기 파괴'); for (let i = 0; i < 6; i++) { const a = P.aimYaw + (i - 2.5) * .5, d = R(320, 620), e = G.combat.spawn('wisp', V(P.pos.x - Math.sin(a) * d, P.pos.y + R(-160, 200), P.pos.z - Math.cos(a) * d)); for (const c of e.root.children) c.visible = false; const sat = G.models.skin.piece('foe', 'eye'), ax = V(); e.root.add(sat); e.name = '감시 위성'; e.radius = 8; e.max = e.hp *= 2.2; e.hits = () => { ax.set(0, 0, -1).applyQuaternion(e.root.quaternion); return [-10, -3, 4, 11].map(k => ({ c: e.pos.clone().addScaledVector(ax, k), r: 5 })); }; let t = R(0, 2); e.root.rotation.set(R(-.3, .3), R(0, 6.28), R(-.4, .4)); /* its eye follows you, slowly */ const tq = new T.Quaternion(), tm = new T.Matrix4(); e.update = dt => { e.root.position.copy(e.pos); tq.setFromRotationMatrix(tm.lookAt(e.pos, P.pos, ax.set(0, 1, 0))); e.root.quaternion.rotateTowards(tq, .16 * dt); if ((t += dt) > 2.2) { t = 0; if (e.pos.distanceTo(P.pos) < 900) G.fx.flash(ax.set(0, 0, -15.5).applyQuaternion(e.root.quaternion).add(e.pos).clone(), 7, [5, .8, .4], .14); } }; } put('wisp', 4, 300); yield clear; supply(); yield 1;
    say(OP, '호위 검투기 2기! 위성이 부른 것 같아요.', 3); goal('호위 검투기 격파'); put('mang', 2, 280); yield clear; yield* talk(OP, '위성망에 구멍이 났어요. 당분간 이클립스는 보이지 않을 거예요.', 4.4); } },
  { id: 's10', w: 'earth', n: '조종석의 사람', where: '태백산 능선', p: spot(128.915, 37.098, 1720), text: '태백산에서 알 수 없는 구조 신호가 잡힌다. 군용 주파수지만 우리 쪽 암호가 아니다.', cr: 3500, *run() {
    const s = spot(128.917, 37.0995); s.alt = K.land(s.gx - K.ox, s.gz - K.oz) + 5.2; yield* talk(OP, '구조 신호예요. 그런데 이 주파수는... 아르고스예요. 조심해서 다가가 주세요.', 4.6); const m = G.models.mang(); for (let i = 0; i < 50; i++) m.pose(0, .05, { air: false, stride: 0, crouch: 1, thrust: 0, spread: 0, lower: 1, melee: -1, aim: V(.2, -.6, -1).normalize(), curl: .3 }); m.root.rotation.set(-1.05, .7, .32); m.root.traverse(o => { if (o.material?.isShaderMaterial) o.visible = false; }); const w = prop(m.root, s, 1e-6); w.smoke = true; goal('추락한 기체 확인'); yield* hold({ ...s, alt: s.alt + 20 }, 80, 4, '신호 확인');
    yield* talk(ARG, '...쏘지 마라. 무기는 버렸다. 다리가 끼어서 나갈 수가 없어.', 5); yield* talk(OP, '조종석에 사람이 있어요. 우리랑... 똑같네요.', 4.4); say(OP, '접근하는 기체가 있어요. 구조대가 아니에요. 기밀을 지키려고 지우러 온 거예요!', 4.4); goal('추락한 조종사 지키기'); put('wisp', 4, 300, 90); put('mang', 2, 320, 70); yield clear; supply(); yield 1.4;
    goal('조종석을 열어 구조'); yield* hold({ ...s, alt: s.alt + 20 }, 60, 6, '조종사 구조'); G.audio.play('hatch', { gain: .8 }); yield* talk(ARG, '왜 돕는 거지. 나는 너희 불빛을 셋이나 떨어뜨렸다.', 4.6); const a = AIR.map(p => [far(p), p]).sort((a, b) => a[0] - b[0])[0][1]; mark({ gx: a.gx, gz: a.gz, alt: 60 }, a.n); S.free = true; goal(`${a.n}에 내려 조종사 인계`); yield () => P.landed && far(a) < 2600; if (S.props.includes(w)) unprop(w);
    yield* talk(ARG, '저 위에서 다시 만나면, 서로 모른 척하자. ...고맙다.', 5); yield* talk(OP, '보고서에는 무인기 회수라고 적을게요. 이건 우리만 아는 걸로 해요.', 4.6); } },
  { id: 's11', w: 'earth', n: '비 내리는 강남', where: '강남대로', p: spot(127.0276, 37.4980, 150), text: '비구름에 숨은 아르고스 기체들이 강남대로에 내려앉았다. 시민은 모두 지하로 대피했다. 건물을 방패로 삼아 싸워라.', cr: 4500, *run() {
    const Q = G.roles, top = (x, z) => K.floor(x, z, 1e5), roof = (d0, d1, from) => { let best = null; for (let i = 0; i < 90; i++) { const a = from + R(-1.1, 1.1), d = R(d0, d1), x = P.pos.x - Math.sin(a) * d, z = P.pos.z - Math.cos(a) * d, y = top(x, z), h = y - K.land(x, z); if (h > 24 && h < 170 && (!best || h > best.h)) best = { x, y, z, h }; } return best || { x: P.pos.x - Math.sin(from) * d0, y: P.pos.y, z: P.pos.z - Math.cos(from) * d0 }; };
    const unit = (kind, q) => { Q.force = kind; const e = G.combat.spawn('mang', V(q.x, q.y + 9, q.z)); Q.force = null; return e; };
    G.weather.quest = .95; yield* talk(OP, '대피는 끝났어요. 지금 저 거리에는 사람이 한 명도 없어요. 신호등만 켜져 있네요.', 4.6); yield* talk(OP, '옥상에 저격형이 둘 있어요. 조준선이 보이면 건물 뒤로 숨으세요. 콘크리트가 막아 줄 거예요.', 4.8);
    goal('옥상 저격형 2기 격파'); unit('gun', roof(230, 420, P.aimYaw - .5)); unit('gun', roof(230, 420, P.aimYaw + .5)); G.audio.warn('rwr2', .5, 0); yield clear; supply(); yield 1.2;
    say(OP, '골목 쪽에서 더 와요. 방패를 든 기체가 앞장섰어요. 옆이나 뒤를 노리세요.', 4.2); goal('강하 부대 격파'); unit('guard', roof(150, 260, P.aimYaw)); unit('none', roof(180, 300, P.aimYaw + 1)); unit('none', roof(180, 300, P.aimYaw - 1)); G.audio.warn('rwr2', .5, 0); yield clear; supply(); yield 1.4;
    yield* talk(ARG, '이 도시는 비가 오면 예쁘다고 들었다. 정말이군.', 4.2); say(OP, '지휘기예요. 혼자 남았는데도 물러서지 않아요.', 3.4); goal('지휘기 격파'); const b = unit('none', roof(200, 320, P.aimYaw)); b.name = '강하 지휘기'; b.max = b.hp *= 2.4; put('wisp', 3, 260, 70); yield clear; yield 1;
    G.weather.quest = .12; yield* talk(OP, '끝났어요. 비도 그치려나 봐요. 사람들이 올라오면 제일 먼저 하늘을 볼 거예요.', 5); } }
];
for (const m of more) Object.assign(m.p, { n: m.n, k: 'sub', q: m, sp: m.w === 'space' }); S.QUESTS.push(...more);
S.show();
})();
