// mission.js : sortie script, checkpoints, results
(() => {
const T = window.THREE, G = window.G, M = G.mission = { way: null, stage: 0 }, $ = i => document.getElementById(i);
G.DIFF = { easy: { label: '훈련', hp: .75, dmg: .5, err: .06, rate: 1.4 }, normal: { label: '실전', hp: 1, dmg: 1.2, err: .035, rate: 1 }, hard: { label: '정예', hp: 1.25, dmg: 1.8, err: .018, rate: .72 } }; G.diff = G.DIFF.normal;
const near = (r, h = 90, k = 0) => { const P = G.player, a = P.aimYaw + k + (Math.random() - .5) * .9; return new T.Vector3(G.clamp(P.pos.x - Math.sin(a) * r, -1050, 1050), h + Math.random() * 60, G.clamp(P.pos.z - Math.cos(a) * r, -960, 1400)); };
const wave = (k, n, r, h) => { for (let i = 0; i < n; i++) G.combat.spawn(k, near(r + Math.random() * 120, h, (i - (n - 1) / 2) * .3)); };
const clear = () => G.enemies.length === 0, resupply = () => { const P = G.player; P.flares = 4; P.kits = 2; P.darts = P.F.darts; G.arms.refill(); G.guns.fill(); for (const k in P.hp) P.hp[k] = Math.min(G.PARTS[k][1], P.hp[k] + G.PARTS[k][1] * .45); G.audio.play('ready', { gain: .6 }); G.hud.alert('재보급 완료. 장갑 일부 복구'); };
const say = (...a) => G.hud.radio(...a), OP = '최지우 중위', CO = '이진태 대령', CALL = () => '우리엘 1', goal = s => G.hud.goal(s);
const KEYS = () => G.touch;
function* script(from) {
  const P = G.player, tt = KEYS();
  if (from <= 0) {
    M.stage = 0; goal(tt ? '화면을 눌러 순서대로 시동' : `${G.keys.name('use')} 또는 클릭으로 순서대로 시동`); say(OP, '우리엘 1, 이클립스 CIC입니다. 아르고스 부대가 전력 수신 항만을 점거했어요. 시동해 주세요.', 4.4); yield () => P.boot >= 4; yield 2.6;
    say(CALL(), '전 계통 정상. 출격한다.', 3); goal(tt ? '왼쪽 스틱으로 걸어서 정비대 이탈' : 'W로 걸어서 정비대 이탈'); const z0 = P.pos.z; yield () => Math.abs(P.pos.z - z0) > 22;
    goal(tt ? '급가속을 누른 채 이동해 수면 활주' : `${G.keys.name('boost')}를 누른 채 이동해 수면 활주`); say(OP, '도로 위는 얕아요. 활주로 빠르게 움직이세요. 짧게 누르면 회피예요.', 3.4); let s = 0, t = G.time; yield () => { if (P.slide) s += G.time - t; t = G.time; return s > .9; };
    goal(tt ? '상승으로 점프해 호버링, 하강으로 옥상 착지' : `${G.keys.name('up')}로 점프해 호버링, ${G.keys.name('down')}로 옥상 착지`); say(OP, '공중에서는 원하는 만큼 떠 있을 수 있어요. 급가속만 부스트를 씁니다.', 4.2); let up = false; yield () => { if (!P.landed && P.alt > 9) up = true; return up && P.landed; };
  } else P.boot = 4;
  if (from <= 1) { M.stage = 1; G.phase = 'fight'; G.audio.heat = 1; goal('정찰 드론 격추'); say(OP, '접촉. 아르고스 드론 4기. 조준을 유지하면 락온돼요. 앞쪽 원을 노려 쏘세요. 사격을 허가합니다.', 4.6); wave('wisp', 4, 220, 60); yield clear; yield 1.2; say(OP, tt ? '6기 더 옵니다. 미사일을 누른 채 표적을 훑고, 놓으면 발사돼요.' : '6기 더 옵니다. '+ G.keys.name('paint') + '를 누른 채 표적을 훑고, 놓으면 다중 미사일이 나가요.', 4.4); wave('wisp', 6, 260, 60); yield clear; resupply(); yield 3; }
  if (from <= 2) { M.stage = 2; G.phase = 'fight'; G.audio.heat = 1; goal('검투기 격파'); say(OP, '검투기 1기 접근. 옥상을 타고 움직여요. 착지한 직후를 노리세요.', 4); wave('mang', 1, 210, 70); yield clear; yield 1.5; say(OP, tt ? '2기 추가. 붙으면 검으로 받아치세요.' : '2기 추가. 붙으면 검으로 받아치세요. 검이 부딪히면 적이 균형을 잃어요.', 4.8); wave('mang', 2, 230, 70); yield clear; say(CALL(), '3기 격파. 더 있나?', 3); resupply(); yield 3; }
  if (from <= 3) { M.stage = 3; G.phase = 'fight'; G.audio.heat = 1.4; goal('혼성 편대 저지'); say(OP, '있어요. 검투기 3기, 드론 4기. 폭우로 센서가 흐려집니다. 조심하세요.', 4); wave('mang', 3, 240, 70); wave('wisp', 4, 240, 70); yield clear; resupply(); yield 2; }
  M.stage = 4; G.phase = 'fight'; G.audio.heat = .2; goal('대기'); say(OP, '항만 전력이 끊기고 있어요. 누가 수신소 전력을 빨아들이고 있습니다. 그 자리에서 대기하세요.', 4.6);
  const cells = []; for (let i = -14; i < 14; i++) for (let j = -13; j < 6; j++) cells.push([i, j, Math.hypot(i + .5, j + 2)]); cells.sort((a, b) => a[2] - b[2]); for (let n = 0; n < cells.length; n++) { G.world.power(cells[n][0], cells[n][1], .03); if (n % 9 === 0) { yield .07; if (n % 45 === 0) G.audio.play('switch', { gain: .6, rate: .5 }); } }
  const p = new T.Vector3(G.clamp(G.player.pos.x - 60, -700, 700), 190, G.clamp(G.player.pos.z - 240, -900, 300)), e = G.combat.spawn('jang', p); e.goal.copy(p); G.world.u.uFlash.value = .55; G.audio.play('thunder', { gain: 1 }); G.audio.heat = 2; G.hud.alert('대형 표적 접근: 케르고그모스'); goal('지휘기 케르고그모스 격파'); say(CO, '케르고그모스다. 등 뒤 고리의 붉은 포드 셋이 장갑을 지킨다. 포드부터 부숴라.', 5); M.boss = e;
  yield () => !e.alive || e.hp < e.max * .55 || e.rage; if (e.alive) { say(OP, '주포를 쏘는 동안 가슴이 열려요. 지금, 차지샷.', 4.6); wave('mang', 1, 220, 70); } yield () => !e.alive; M.safe = true; for (const q of [...G.enemies]) q.die(); M.boss = null; G.audio.heat = 0; goal(''); say(OP, '케르고그모스 격파. 항만에 불이 다시 들어와요. 오늘 밤 유성우가 보이겠네요.', 4.6);
  for (let n = cells.length - 1; n >= 0; n--) { G.world.power(cells[n][0], cells[n][1], .75 + Math.random() * .25); if (n % 9 === 0) yield .05; } say(CALL(), '우리엘 1, 임무 완료. 귀환한다.', 3); yield 3; M.end(true);
}
/* RED SHELF: sandstone ledges over a drowned mangrove flat. No tutorial, no city to hide in */
function* shelf(from) {
  const P = G.player, W = G.world; P.boot = 4; W.storm = from >= 3 ? 1 : 0; const stage = n => { M.stage = n; G.phase = 'fight'; G.audio.heat = n > 2 ? 2 : 1; };
  const ledge = n => { for (let i = 0; i < n; i++) { const e = G.combat.spawn('mang', near(190 + i * 40, 90, (i - 1) * .4)); e.pos.x = Math.max(e.pos.x, -840); } };
  if (from <= 1) { stage(1); goal('습지의 드론 격추'); say(OP, '붉은 절벽 진입. 왼쪽은 절벽, 아래는 습지예요. 정찰 드론부터 격추하세요.', 5); yield 2.5; wave('wisp', 6, 240, 50); yield clear; resupply(); yield 2; }
  if (from <= 2) { stage(2); goal('절벽 위 검투기 격파'); say(OP, '절벽 위에 검투기 3기. 방법은 우리엘 1에게 맡길게요.', 4.6); ledge(3); yield clear; resupply(); yield 2.5; }
  stage(3); goal('폭우 속 증원 저지'); say(OP, '폭우가 옵니다. 락온이 느려져요. 위협 표시로 방향을 보세요.', 4.6); for (let k = 0; k < 30; k++) { W.storm = k / 30; yield .1; } W.u.uFlash.value = .4; G.audio.play('thunder', { gain: 1 }); ledge(3); wave('wisp', 4, 240, 60); yield () => G.enemies.length <= 2; say(OP, '마지막 증원 4기. 꼭 살아서 돌아와요.', 3); ledge(2); wave('wisp', 2, 260, 60); yield clear;
  M.safe = true; W.storm = 0; G.audio.heat = 0; goal(''); say(OP, '붉은 절벽 확보. 표적이 모두 사라졌어요. 돌아오세요.', 3.4); yield 3.6; M.end(true);
}
M.start = (from = 0) => { G.duel.on = false; if (G.sim) { M.way = M.boss = null; M.safe = true; M.wait = null; M.t = M.time = 0; M.bt = 0; G.phase = ''; G.audio.heat = 0; G.stats = { shots: 0, hits: 0, kills: 0, score: 0, taken: 0, darts: 0, retry: 0 }; M.it = G.simu.world ? G.saga.run() : G.simu.run(); if (G.simu.world) M.safe = false; return; } if (G.op === 'duel') { G.world.storm = G.world.day ? .12 : .35; M.way = M.boss = null; M.safe = true; M.wait = null; M.t = M.time = 0; G.stats = { shots: 0, hits: 0, kills: 0, score: 0, taken: 0, darts: 0, retry: 0 }; M.it = G.duel.run(); return; } const sh = G.op === 'shelf'; if (sh) from = Math.max(1, from); G.world.storm = 0; M.way = null; M.boss = null; M.safe = false; G.phase = ''; M.bt = 0; M.it = sh ? shelf(from) : script(from); M.wait = null; M.t = 0; G.stats = from > (sh ? 1 : 0) ? Object.assign(G.stats, { retry: (G.stats.retry || 0) + 1 }) : { shots: 0, hits: 0, kills: 0, score: 0, taken: 0, darts: 0, retry: 0 }; if (sh) { G.player.pos.set(-616, 8, 260); G.player.boot = 4; } else if (from) G.player.pos.set(44, 8, 396); if (from <= (sh ? 1 : 0)) M.time = 0; };
M.update = dt => { M.time += dt; if (!M.it) return; if (typeof M.wait === 'number') { if ((M.wait -= dt) > 0) return; } else if (M.wait && !M.wait()) return; const r = M.it.next(); if (r.done) M.it = null; else M.wait = r.value; };
M.fail = () => { if (G.simu.world) return G.saga.fall(); M.it = null; setTimeout(() => G.state === 'play' && M.end(false), 2600); };
M.end = win => { M.safe = false;
  const s = G.stats, acc = s.shots ? Math.min(1, s.hits / (s.shots + s.darts * 2)) : 0, t = Math.round(M.time), sc = Math.round(s.score * (G.op === 'shelf' ? 1.9 : 1) + acc * 3000 + Math.max(0, 600 - t) * 9 - s.taken * 6 - s.retry * 1200), rank = !win ? '격추됨' : sc > 16000 ? 'S' : sc > 13000 ? 'A' : sc > 9000 ? 'B' : 'C';
  G.setState('result'); $('rTitle').textContent = win ? (G.op === 'shelf' ? '붉은 절벽 확보' : '수신 항만 확보') : `${CALL()} 신호 두절`; $('rRank').textContent = rank; $('rRows').innerHTML = [['격추', s.kills], ['명중률', Math.round(acc * 100) + '%'], ['미사일 발사', s.darts], ['피해량', Math.round(s.taken)], ['작전 시간', `${t / 60 | 0}분 ${t % 60}초`], ['점수', Math.max(0, sc).toLocaleString()]].map(([a, b]) => `<div><dt>${a}</dt><dd>${b}</dd></div>`).join(''); $('retry').hidden = win; $('retry').dataset.stage = M.stage;
  if (win) try { const b = +localStorage.getItem('im-best') || 0; if (sc > b) localStorage.setItem('im-best', sc); } catch (e) {}
};
M.boot = () => { const P = G.player; if (P.boot >= 4 || M.bt > G.time) return; P.boot++; M.bt = G.time + [0, 1.5, 1.7, 4, 1.2][P.boot]; G.audio.play('switch'); G.audio.play('boot' + P.boot, { gain: .8 }); G.audio.loop('hum', P.boot / 4); if (P.boot === 3) G.audio.play('scan', { gain: .7, rate: .8 }); if (P.boot === 2) { G.audio.play('servoUp'); P.sv -= 1.6; } G.hud.alert(['', '동력로 점화', '유압 가압', '전방위 화면 가동', '무장 활성화'][P.boot]); G.av.bootVoice(P.boot); if (P.boot === 4) P.kick(.25); };
})();
