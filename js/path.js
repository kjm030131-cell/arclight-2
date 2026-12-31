// path.js : what to do now. The next chapter is always pointed at, the way there is spelled out step by step, and the story has an end
(() => {
const T = window.THREE, G = window.G, S = G.saga, P = G.player, K = G.korea, O = G.orbit, Z = G.simu, C = G.cine, q0 = S.kit, { say, did, far, ORB, OP, CO, dockAt } = q0, A = G.path = {}, V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z);
const MAIN = S.QUESTS.filter(q => q.main), SIS = '동생의 문자', SUBS = () => S.QUESTS.filter(q => !q.main), chap = A.chap = q => MAIN.indexOf(q) + 1, all = () => MAIN.every(q => did(q.id)), kn = k => G.touch ? { use: '행동 버튼', boost: '급가속', up: '상승 버튼', map: '지도 버튼' }[k] : G.keys.name(k);

/* ---------- the steps: read off the state of the machine, so they are right whatever the pilot does in between ---------- */
let tr = 0, held = 0; const near = q => Math.hypot(far(q.p), O.on ? q.p.alt - P.pos.y : 0) < 2800;
const steps = q => {
  if (q.w === (O.on ? 'space' : 'earth')) {
    if (q.id === 'm1') return ['첫 비행', [`${kn('up')}를 눌러 이륙`, `${kn('boost')}를 누르고 있기: 급가속`, '노란 표시를 따라 인천대교 앞바다로', `${kn('use')}로 임무 시작`], near(q) ? 3 : tr];
    return [`${q.n}`, near(q) ? [`${kn('use')}로 시작`] : null, 0]; }
  if (q.w === 'space') return ['궤도로 가는 방법', ['공항이나 우리 기지에 착륙', `${kn('use')}로 정비창을 열고 돌파 부스터 장착`, '이륙해서 고도 300m 위로', `${kn('use')}로 부스터 점화`], D().boost ? P.landed || P.alt < 300 ? 2 : 3 : dockAt() ? 1 : 0];
  return ['지구로 가는 방법', ['이클립스 갑판에 착륙', `${kn('use')}로 정비창을 열고 돌입 장비 장착`, '발진해서 700m 이상 떨어지기', `${kn('use')}로 대기권 돌입`], D().shield ? far(ORB[0]) < 700 || P.landed ? 2 : 3 : dockAt() ? 1 : 0]; };
const D = () => S.data(), el = document.createElement('section'); el.id = 'path'; el.setAttribute('aria-live', 'off'); document.getElementById('goal').after(el); let last = '';
const cur = () => S.act?.main ? S.act : S.track ? S.QUESTS.find(q => q.id === S.track) : S.lead();
const draw = () => { const q = cur(), on = q && !S.act && !S.seq && !S.card && !Z.fight && !Z.hold && !Z.dock && !C.on && P.boot >= 4 && !G.catapult.on, s = on && !did(q.id) && steps(q), h = !s ? '' : `<small>${q.main ? `${chap(q)}장 ${q.n}` : '서브 퀘스트'}</small>` + (s[1] ? `<b>${s[0]}</b><ol>${s[1].map((t, i) => `<li class="${i < s[2] ? 'ok' : i === s[2] ? 'now' : ''}">${t}</li>`).join('')}</ol>` : q.main ? '' : `<b>${q.n}</b>`); if (h !== last) { last = el.innerHTML = h; } };

/* ---------- between chapters ---------- */
const HINT = {
  m1: '왼쪽 위에 지금 할 일을 띄워 둘게요. 첫 임무는 인천대교 앞바다예요.', m2: '이제 궤도로 올라갈 차례예요. 공항에 내려서 정비창을 열고 돌파 부스터부터 달아 주세요.', m3: '다음은 헬리오스예요. 준비되면 발진해 주세요. 잃어버린 불이 전부 거기 있어요.', m4: '부산으로 가려면 내려가야 해요. 이클립스 갑판에서 탑승기 돌입 장비를 달아 주세요.', m5: '설악산에서 바엘이라는 조종사가 기다린대요. 가는 길에 들르고 싶은 곳이 있으면 들러도 괜찮아요.', m6: '이제 남은 건 케르고그모스 하나예요. 다시 궤도로 올라가 주세요.' };
let pend = 0, fin = 0, told = false; A.after = q => { if (q.main) { pend = all() ? 0 : 2; fin = 0; } };
const quiet = () => !S.act && !S.seq && !S.card && !C.on && !Z.fight && !Z.hold && !Z.dock && !G.transit?.on && P.alive && P.boot >= 4 && G.state === 'play';
let tk = 0; A.tick = dt => {
  if (P.boot >= 4 && !did('m1')) { if (!tr && !P.landed && P.alt > 40) tr = 1; if (tr === 1) { held = P.rush > .1 || P.vel.length() > 120 ? held + dt : 0; if (held > .8) { tr = 2; G.audio.play('ready', { gain: .5 }); } } }
  if (quiet()) { if (pend && (pend -= dt) <= 0) { pend = 0; const q = S.lead(); if (q) { S.card = { a: `${chap(q)}장`, b: q.n, c: `다음 목적지: ${q.where}`, t: 4.6 }; G.audio.play('quest', { gain: .6 }); say(OP, HINT[q.id], 5); } }
    if (!told && !D().done.length) { told = true; say(OP, HINT.m1, 4.4); }
    if (all() && !(D().cut || []).includes('home') && (!window.__TEST || window.__CINE) && (fin += dt) > 5) { fin = 0; A.ending(); } }
  if ((tk -= dt) < 0) { tk = .2; draw(); } };
const t0 = G.tale.tick; G.tale.tick = dt => { t0(dt); A.tick(dt); };
const s0 = S.reset; S.reset = () => { s0(); tr = held = pend = fin = 0; told = false; }; const p0 = S.stop; S.stop = () => { p0(); el.innerHTML = last = ''; pend = fin = 0; U.w = 0; roll(false); };

/* the chapters on the pause sheet, and what is left once they are all done */
const L = S.kit.left = () => [['서브 퀘스트', SUBS().filter(q => !did(q.id)).length], ['전초기지', S.fortsN() - D().forts.length], ['명소', S.seeN()[1] - S.seeN()[0]]].filter(r => r[1] > 0).map(r => `${r[0]} ${r[1]}`).join(', ');
A.text = () => { const q = S.lead(); return q ? `${chap(q)}장 ${q.n}: ${S.goal || q.text}` : all() ? `이야기를 모두 마쳤습니다.${L() ? ` 남은 일: ${L()}` : ''}` : ''; };
A.strip = () => { const q = S.act?.main ? S.act : S.lead(); return MAIN.map((m, i) => `<li class="${did(m.id) ? 'ok' : m === q ? 'now' : ''}"><i>${i + 1}</i>${m.n}</li>`).join(''); };

/* ---------- the end: the night the power comes back, the morning after, and the names ---------- */
const U = K.u.uPw.value, SEOUL = K.ll(126.9335, 37.5292), HOMEY = -1.12, cd = document.createElement('section'); cd.id = 'fin'; cd.hidden = true; document.getElementById('stage').after(cd);
const grade = () => { const b = D().best || {}, o = 'SABC'; return MAIN.map(m => `<dt>${chap(m)}장 ${m.n}</dt><dd>${b[m.id] ? `평가 ${b[m.id]}` : '완료'}</dd>`).join(''); };
const roll = (on, s = 24) => { cd.hidden = !on; if (!on) return cd.innerHTML = ''; cd.style.setProperty('--t', s + 's'); const n = S.seeN(); cd.innerHTML = `<div><h2>ARCLIGHT 2</h2><p>유성우 예보</p><h3>우리엘 1의 기록</h3><dl>${grade()}<dt>서브 퀘스트</dt><dd>${SUBS().filter(q => did(q.id)).length} / ${SUBS().length}</dd><dt>해방한 전초기지</dt><dd>${D().forts.length} / ${S.fortsN()}</dd><dt>발견한 명소</dt><dd>${n[0]} / ${n[1]}</dd></dl><h3>나온 사람들</h3><dl><dt>조종사</dt><dd>우리엘 1</dd><dt>관제</dt><dd>최지우 중위</dd><dt>이클립스 지휘관</dt><dd>이진태 대령</dd><dt>아르고스의 붉은 검투사</dt><dd>바엘</dd><dt>옥상에서 손을 흔든 사람</dt><dd>동생</dd></dl><h3>그리고</h3><p>불이 꺼진 3년을 견딘 모두에게</p></div>`; };
const pow = r => { U.set(P.pos.x - 900, P.pos.z + 300, r, 1); };
const morning = () => { G.black(1); U.w = 0; G.world.setTime('day'); };
const home = C.SCENES.home = () => [
  { d: 8.6, yaw: HOMEY, a: [-260, 420, -900], b: [-120, 330, -420], ta: [0, 60, 2600], tb: [0, 40, 2600], fov: 52, fov2: 46, big: ['서울, 그날 밤', '제로 데이로부터 3년째'], on: () => { pow(0); }, tick: () => pow(0) },
  { d: 9.6, yaw: HOMEY, a: [-120, 330, -420], b: [60, 250, -100], ta: [0, 40, 2600], tb: [0, 30, 2600], fov: 46, fov2: 52, cut: 0, say: [OP, '송전선 연결 확인. 전력, 보냅니다. 셋, 둘, 하나.'], tick: (dt, t) => { const u = Math.max(0, t - 3); pow(u * u * 150 + u * 260); if (u && u - dt <= 0) { G.audio.play('lift', { gain: .7 }); G.audio.play('chargeUp', { gain: .5, rate: .6 }); } } },
  { d: 7, yaw: HOMEY, a: [-300, 120, 700], b: [-120, 86, 1000], ta: [100, 50, 2600], tb: [200, 70, 2600], fov: 44, fov2: 40, say: [SIS, '불 들어왔다! 엘리베이터도 움직여! 밖에서 다들 울면서 웃고 있어.'], on: () => { U.w = 0; }, tick: dt => C.meteors(dt, 5, 1300, 260) },
  { d: 6.4, yaw: HOMEY, a: [9, 6, 24], b: [6, 8, 18], ta: [0, 5, 0], tb: [0, 7.4, 0], fov: 40, fov2: 34, say: [CO, '이클립스 전원에게 귀환 명령이 내려왔다. 우리엘 1, 네가 연 길로 내려간다. 고생했다.'], tick: dt => C.meteors(dt, 4, 1300, 260) },
  { d: 7.4, yaw: HOMEY, a: [-40, -5, 46], m: [-20, -4, 52], b: [4, -2, 50], ta: [0, 2, 0], tb: [0, 3, 0], fov: 46, fov2: 40, say: [SIS, '강가에 하얀 로봇이 서 있대서 뛰어가는 중이야. 저기 탄 사람, 혹시 너야?'], on: morning },
  { d: 5.6, yaw: HOMEY, a: [3.2, 8.2, 13], b: [2, 8.3, 10.6], ta: [0, 8.1, 0], fov: 30, fov2: 27, say: ['우리엘 1', '응. 다녀왔어.'] },
  { d: 25, yaw: HOMEY, a: [30, 6, 60], m: [150, 90, -40], b: [-60, 260, -420], ta: [0, 2, 0], tb: [0, 20, 700], fov: 44, fov2: 52, on: () => roll(true, 24), off: () => roll(false) }];
A.stage = async () => { const d = V(5, 0, -2.4); G.world.setTime('night'); await S.place({ gx: SEOUL[0], gz: SEOUL[1], yaw: G.yawTo(d.x, d.z) }); P.boot = 4; P.flex = 9; P.lower = 0; P.vel.set(0, 0, 0); for (let i = 0; i < 4; i++) G.step(.033); S.card = null; pow(0); };
A.unstage = tod => { U.w = 0; roll(false); if (G.world.tod !== tod) G.world.setTime(tod); };
let busy = false; A.ending = async () => { if (busy) return; busy = true; const tod = G.world.tod; if (localStorage.getItem('im-cine') === '0') { (D().cut ||= []).push('home'); S.save(); busy = false; S.card = { a: '이야기의 끝', b: '유성우 예보', c: '하늘은 계속 열려 있습니다', t: 7 }; return; }
  G.combat.clear(); G.black(1); try { await A.stage(); if (G.state !== 'play') return A.unstage(tod); G.view = 'cockpit'; if (!C.play('home', home(), () => { A.unstage(tod); S.guide(); S.card = { a: '이야기의 끝', b: '하늘은 계속 열려 있습니다', c: L() ? `남은 일: ${L()}` : '모든 일을 마쳤습니다', t: 7 }; })) A.unstage(tod); } catch (e) { console.error(e); A.unstage(tod); } finally { busy = false; } };
/* watching it again from the records */
const l0 = C.list; C.list = () => [...l0(), ...(all() && (D().cut || []).includes('home') ? [['home', '엔딩: 불이 돌아온 밤']] : [])];
A.again = () => { D().cut = D().cut.filter(c => c !== 'home'); A.ending(); };
})();
