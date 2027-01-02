// dev.js : the maker's own panel. Left out of the public copy by tools/build.py --public
(() => {
const T = window.THREE, G = window.G, P = G.player, K = G.korea, O = G.orbit, Z = G.simu, S = G.saga, B = G.gear, KEY = 'al-dev';
const get = () => { try { return JSON.parse(localStorage.getItem(KEY) || '{}') || {}; } catch (e) { return {}; } };
const D = G.dev = { on: false, god: false, ammo: false, stat: false, ...get() }, save = () => { try { localStorage.setItem(KEY, JSON.stringify({ on: D.on, god: D.god, ammo: D.ammo, stat: D.stat })); } catch (e) {} };
/* money never runs out while it is on, and the pilot's real balance comes back when it is off */
const RICH = 99999999;
const purse = () => { if (D.on) { if (B.real == null) B.real = B.d.cr; B.d.cr = RICH; } else if (B.real != null) { B.d.cr = B.real; B.real = null; } };
{ const r = B.reload; B.reload = () => { B.real = null; r(); purse(); }; }
const all = () => { B.d.frames = Object.keys(B.FR); B.d.weps = Object.keys(G.WEAPONS); for (const f of B.d.frames) { B.d.up[f] = {}; for (const k in { arm: 1, eng: 1, gun: 1, mag: 1, msl: 1, lock: 1 }) B.d.up[f][k] = 5; } B.save(); };
const hurt = P.hurt; P.hurt = (...a) => { if (D.on && D.god) return; hurt(...a); };
/* go anywhere on the map that is picked */
const can = S.canWarp, warp = S.warp, open = p => p && p.gx !== undefined && !S.seq && !Z.hold;
const far = p => Math.abs(p.gx - O.X0) < 2e5 && Math.abs(p.gz - O.X0) < 2e5; // a place in orbit
S.canWarp = p => D.on ? !!open(p) : can(p);
S.warp = p => D.on ? jump(p) : warp(p);
const jump = async p => { if (!open(p)) return; Z.map(false); G.combat.clear(); G.skiff.reset(); P.rush = 0; P.formOn = false; P.boot = 4; if (far(p)) { if (!O.on) await O.prepare(); const d = p.k === 'orb' && p.n.includes('헬리오스') ? 900 : 260; O.enter(p.gx - O.X0, (p.alt || 0) + 60, p.gz - O.X0 + d); P.vel.set(0, 0, 0); P.yaw = P.aimYaw = P.pitch = P.aimPitch = 0; P.landed = false; G.chase.cut(); Z.dest = null; S.guide(); G.hud.alert(`${p.n || '목적지'} 도착`); return; } if (O.on) O.off(); await Z.begin({ gx: p.gx + 60, gz: p.gz + 260, yaw: 0 }); P.boot = 4; P.pos.y = Math.max(P.pos.y, K.floor(P.pos.x, P.pos.z, 1e5) + 60); P.landed = false; G.hud.alert(`${p.n || '목적지'} 도착`); };
const space = async () => { if (!O.on) { await O.prepare(); if (K.root && !K.root.parent) G.scene.add(K.root); O.enter(0, 0, 0); P.pos.set(0, 900, -3000); P.vel.set(0, 0, 0); P.landed = false; P.boot = 4; G.chase.cut(); } else { O.off(); const [gx, gz] = K.ll(126.95, 37.51); if (!await Z.begin({ gx, gz, yaw: 0 })) return; P.boot = 4; P.pos.y += 300; P.landed = false; } Z.dest = null; G.mission.way = null; if (Z.world) S.guide(); };
const kill = () => { let n = 0; for (const e of [...G.enemies]) if (e.alive && !e.over) { n++; if (e.kind === 'ace' || e.K) { e.ph = 9; e.wall = 0; e.die(); } else { e.hp = 1; e.hurt(99999, e.mid(), e.hits()[0]); if (e.alive) e.die(); } } return n; };
/* call up an opponent anywhere: a named ace for a rematch, or a handful of ordinary machines */
const RV = G.rival, C = G.combat, sm = D.sm = { ace: 'iska', k: '1', en: 'mang', n: '3', foe: null, t: 0 }, KIND = { mang: ['일반형', 'mang', 'none'], gun: ['저격형', 'mang', 'gun'], guard: ['방패형', 'mang', 'guard'], wisp: ['드론', 'wisp', null], jang: ['대형기', 'jang', null], mix: ['섞어서', '', null] };
/* the panel frees the mouse and holds the world still; whatever acts on the world closes it first */
const why = () => G.state !== 'play' && G.state !== 'pause' ? '먼저 메뉴에서 출격하세요' : Z.hold ? '지도를 불러오는 중입니다. 끝나면 다시 누르세요' : S.seq ? '이동 장면이 끝난 뒤 사용할 수 있습니다' : !P.alive ? '기체가 파괴된 상태입니다' : Z.dock ? '정비 화면을 닫고 사용하세요' : '';
const free = (kind = '') => { const no = why() || (kind === 'sim' && !G.sim ? '오픈월드나 자유 비행에서 쓸 수 있습니다' : kind === 'world' && !(G.sim && Z.world) ? '오픈월드에서 쓸 수 있습니다' : ''); if (no) { say(no); return false; } if (G.state === 'pause') G.resume(); if (P.boot < 4) P.boot = 4; return true; };
const say = t => { note = t; const q = el.querySelector('.no'); if (q) { q.textContent = t; q.hidden = !t; } }; let note = '';
const quit = () => { const e = sm.foe; sm.foe = null; if (!e) return; G.duel.live = false; G.duel.hook = null; e.alive = false; G.scene.remove(e.root); const i = G.enemies.indexOf(e); if (i >= 0) G.enemies.splice(i, 1); if (RV.e === e) S.foe = RV.e = null; G.audio.heat = 0; };
D.ace = (key = sm.ace, k = +sm.k) => { if (!free('sim')) return; if (S.act || RV.e && RV.e !== sm.foe) { const t = '진행 중인 임무나 결투를 끝낸 뒤 소환하세요'; return say(t); } quit(); const w = RV.WHO.find(q => q.key === key), e = RV.begin(w, k); sm.foe = e; sm.t = 0; S.card = { a: w.ttl, b: w.n, t: 3 }; S.kit.say(w.n, w.say[0], 3.2); D.show(false); return e; };
D.mob = (en = sm.en, n = +sm.n) => { if (!free()) return; const L = []; n = Math.min(n, 24 - G.enemies.length); if (n < 1) return say('적이 이미 너무 많습니다'); for (let i = 0; i < n; i++) { const q = KIND[en === 'mix' ? ['mang', 'gun', 'guard', 'wisp'][i % 4] : en], a = P.aimYaw + (i - (n - 1) / 2) * .2, d = 220 + Math.random() * 110, x = P.pos.x - Math.sin(a) * d, z = P.pos.z - Math.cos(a) * d, y = O.on ? P.pos.y + (Math.random() - .5) * 80 : Math.max((G.sim ? K.floor(x, z, 1e5) : G.world.floor(x, z, 1e5)) + (q[1] === 'mang' ? 10 : 70), P.pos.y - 30); const f = G.roles.force; G.roles.force = q[2]; L.push(C.spawn(q[1], new T.Vector3(x, y, z))); G.roles.force = f; } G.audio.warn('rwr2', .5, 0); D.show(false); return L; };
/* the beaten one goes down after its last line; one left behind or cleared away is let go */
D.tick = dt => { const e = sm.foe; if (!e) return; if (!G.enemies.includes(e) && !e.fell) return quit(); if (e.fell) { if (!sm.t) S.kit.say(e.name, e.w.say[3], 3); if ((sm.t += dt) > 2.2) { sm.foe = null; RV.gone(e); const i = G.enemies.indexOf(e); if (i >= 0) G.enemies.splice(i, 1); } } else if (!P.alive || G.state === 'menu' || e.pos.distanceTo(P.pos) > 3000) quit(); };
const tods = { day: '낮', dusk: '노을', night: '밤', dawn: '새벽', noon: '한낮' }, times = () => Object.keys(G.world.TIMES).map(k => `<option value="${k}" ${G.world.tod === k ? 'selected' : ''}>${tods[k] || k}</option>`).join('');

/* ---------- the scene shelf: every scene made so far, played where it belongs, without touching the save ---------- */
const at = id => S.QUESTS.find(q => q.id === id).p, HEL = { gx: O.X0 + O.HELIOS[0], gz: O.X0 + O.HELIOS[2], alt: O.HELIOS[1], n: '태양광망 헬리오스', k: 'orb' };
const REEL = [
  ['이야기', [['tale', '프롤로그: 제로 데이'], ['open', '지상 기지의 아침'], ['board', '격납고 탑승'], ['gate', '인천 앞바다의 침입자'], ['ship', '모함 이클립스'], ['helios', '태양광망 헬리오스'], ['drop', '불타는 하강'], ['bael', '붉은 검투사 바엘 등장'], ['fall', '바엘 격파'], ['kerg', '케르고그모스 등장'], ['win', '임무를 마치고'], ['end', '엔딩 1: 유성우 예보'], ['home', '엔딩 2: 불이 돌아온 밤']]],
  ['에이스', RV.WHO.flatMap(w => [['rv_' + w.key, `${w.n} 등장`], ['rf_' + w.key, `${w.n} 격파`]])],
  ['이동 장면', [['cat', '캐터펄트 발진'], ['climb', '대기권 돌파'], ['dive', '대기권 돌입']]]];
const until = (f, ms = 180000) => new Promise(r => { const t = performance.now(), i = setInterval(() => { if (f() || performance.now() - t > ms) { clearInterval(i); r(); } }, 60); });
const near = p => Math.hypot(P.pos.x + K.ox - p.gx, P.pos.z + K.oz - p.gz) < 3000 && !!O.on === !!far(p);
const stand = () => { P.vel.set(0, 0, 0); P.pos.y = Math.max(K.floor(P.pos.x, P.pos.z, 1e5), 0) + 8.1; P.landed = true; P.pitch = P.aimPitch = 0; };
const foeOf = id => { let e; if (id === 'kerg') { const p = P.pos.clone().addScaledVector(G.fwd(P.aimYaw, 0), 300); p.y += 50; e = C.spawn('jang', p); return e; } const w = RV.WHO.find(q => q.key === id.slice(3)); if (w) e = RV.begin(w, 1); else { const U = G.duel, f = U.rigFor, p = P.pos.clone().addScaledVector(G.fwd(P.aimYaw, 0), 230); p.y = Math.max(K.floor(p.x, p.z, 1e5), 0) + 8; U.rigFor = () => G.models.mang(); Object.assign(U, { centre: P.pos, size: 1e5 }); e = new U.Ace('falcon', p, Object.keys(G.DIFF).find(k => G.DIFF[k] === G.diff)); U.rigFor = f; e.name = '바엘'; e.root.scale.setScalar(1.12); G.enemies.push(e); } G.duel.live = false; G.audio.heat = 0; return e; };
const back = () => { G.cine.force = false; D.hold = false; D.playing = ''; if (G.state === 'play' || G.state === 'menu') D.show(true, 'cine'); };
D.reel = async id => {
  if (D.playing) return; const tale = id === 'tale'; if (G.state === 'menu' && !tale) { if (S.fresh()) return say('오픈월드를 한 번 시작한 뒤에 볼 수 있습니다'); document.querySelector('[name=op][value=world]').click(); D.show(false); D.playing = id; D.hold = true; G.launch(0); await until(() => !Z.hold && G.state === 'play' && P.landed); if (G.state !== 'play' || Z.hold) return back(); P.boot = 4; D.playing = ''; }
  else if (!tale) { if (!free('world')) return; if (S.act || Z.fight || RV.e && RV.e !== sm.foe) return say('진행 중인 임무나 전투를 끝낸 뒤에 볼 수 있습니다'); }
  D.playing = id; D.hold = true; D.show(false); quit(); if (!tale) { G.combat.clear(); G.skiff.reset(); fix(); }
  try {
    if (tale) { G.tale.show(true); await until(() => !G.tale.on, 6e5); return back(); }
    if (id === 'board') { D.hold = false; return G.boardNow(true, back); }
    if (id === 'cat') { await S.place('eclipse'); P.boot = 4; D.hold = false; G.regrab(); if (!G.catapult.start(() => setTimeout(back, 1500))) back(); return; }
    if (id === 'climb' || id === 'dive') { const d = S.data(), b = d.boost, s = d.shield; if (id === 'climb') { if (O.on) await jump({ ...at('s1'), n: '서울 상공' }); P.landed = false; P.pos.y = Math.max(P.pos.y, K.floor(P.pos.x, P.pos.z, 1e5) + 600); O.fit('boost', true); } else { if (!O.on) await space(); else if (Math.hypot(P.pos.x + K.ox - O.X0, P.pos.z + K.oz - O.X0) < 1500) { P.pos.z -= 3000; P.pos.y = Math.max(P.pos.y, 900); } P.landed = false; } D.hold = false; G.regrab(); S[id](); await until(() => !S.seq || !P.alive || G.state === 'menu', 4e5); d.boost = b; d.shield = s; S.save(); O.fit('boost', !!b && !O.on); return back(); }
    if (id === 'home') { const tod = G.world.tod; await G.path.stage(); G.hud.alert(''); G.cine.force = true; G.cine.play(null, G.cine.SCENES.home(), () => { G.path.unstage(tod); back(); }); return; }
    const w = RV.WHO.find(q => q.key === id.slice(3)), p = id === 'ship' ? { gx: O.X0, gz: O.X0, alt: 0, n: '모함 이클립스' } : ['helios', 'kerg', 'end'].includes(id) ? HEL : id === 'gate' ? at('m1') : id === 'drop' ? at('m4') : ['bael', 'fall'].includes(id) ? at('m5') : w ? w.p : null;
    if (id === 'open' || !p && O.on) await S.place('인천국제공항'); else if (id === 'ship') await S.place('eclipse'); else if (p && !near(p)) await jump(p);
    P.boot = 4; P.vel.set(0, 0, 0); if (id === 'win' || w || ['bael', 'fall'].includes(id)) stand(); P.place(); G.hud.alert('');
    const e = w || ['bael', 'fall', 'kerg'].includes(id) ? foeOf(id) : null; if (e) G.cine.face(e); const L = G.cine.SCENES[id](e); G.cine.force = true;
    if (!G.cine.play(null, L, () => { if (e) { sm.foe = e; quit(); } back(); })) return;
  } catch (x) { console.error(x); back(); say('장면을 불러오지 못했습니다'); }
};

/* ---------- the panel ---------- */
const css = document.createElement('style'); css.textContent = '#dev{position:fixed;z-index:90;right:14px;top:56px;width:300px;padding:14px;background:#0c1216f5;color:#e6eef0;font:500 13px/1.45 inherit;border:1px solid #35505a;border-radius:6px;display:none;pointer-events:auto;cursor:default}#dev.open{display:block;max-height:calc(100vh - 80px);overflow-y:auto}#dev .h{display:block;margin:12px 0 0}#dev h3{margin:0 0 8px;font-size:15px}#dev .g{display:grid;grid-template-columns:1fr 1fr;gap:6px;margin:8px 0}#dev .t{display:grid;grid-template-columns:repeat(3,1fr);gap:6px;margin:8px 0}#dev .t .sel{background:#d8e6ea;color:#0c1216}#dev button,#dev select{width:100%;min-height:34px;background:#1a262c;color:inherit;border:1px solid #35505a;border-radius:4px;font:inherit;cursor:pointer}#dev button:hover{background:#26363e}#dev .t .sel:hover{background:#d8e6ea}#dev label{display:flex;justify-content:space-between;align-items:center;padding:4px 0;cursor:pointer}#dev .no{margin:6px 0;color:#ffb27a}#dev small{display:block;opacity:.75}#devS{position:fixed;z-index:59;left:14px;bottom:14px;color:#9fe0c0;font:12px/1.4 ui-monospace,monospace;white-space:pre;pointer-events:none;text-shadow:0 1px 2px #000}'; document.head.append(css);
const el = document.createElement('div'); el.id = 'dev'; document.body.append(el); const st = document.createElement('div'); st.id = 'devS'; document.body.append(st);
const pickr = (k, L) => `<select data-s="${k}">${L.map(([v, n]) => `<option value="${v}" ${sm[k] === v ? 'selected' : ''}>${n}</option>`).join('')}</select>`, btn = (k, n) => `<button data-b="${k}">${n}</button>`;
const fix = () => { for (const k in P.hp) P.hp[k] = G.PARTS[k][1]; G.wreck.update(0); G.melt?.heal?.(P.mech); P.darts = P.F.darts; P.flares = 4; P.kits = 2; P.prop = 100; P.shB = 0; const s = G.sword.SHIELDS[G.sword.id]; if (s) P.shHp = s.hp; G.arms.refill(true); G.guns.fill(); };
const PARTN = { armR: '오른팔', armL: '왼팔', leg: '다리', head: '머리', wing: '추진기' }; let tab = 'tool';
/* what each button does. A line back means it is done and the panel stays up; nothing back means it has closed or spoken for itself */
const DO = {
  close: () => D.show(false), all: () => { all(); if (G.sim && Z.world) G.gear.equip(); return '기체와 무장을 모두 해금했습니다. 정비 화면에서 고를 수 있습니다'; },
  kill: () => { if (!free()) return; const n = kill(); if (!n) return '격파할 적이 없습니다'; D.show(false); },
  space: async () => { if (!free('sim')) return; if (S.act || Z.fight) return '진행 중인 임무나 전투를 끝낸 뒤 이동하세요'; quit(); G.combat.clear(); G.skiff.reset(); D.show(false); await space(); },
  done: () => { if (!free('world')) return; const n = S.skip(); if (!n) return '지도에서 퀘스트를 골라 추적한 뒤 누르세요'; D.show(false); },
  mods: () => { if (!free('world')) return; const d = S.data(); d.boost = d.shield = true; S.save(); if (!O.on) O.fit('boost', true); return '돌파 부스터와 돌입 장비를 달았습니다'; },
  heal: () => { if (!free()) return; fix(); return '수리와 보급을 마쳤습니다'; }, ace: () => D.ace(), mob: () => D.mob()
};
for (const k in PARTN) DO[k] = () => { if (!free()) return; const off = P.hp[k] > 0; P.hp[k] = off ? 0 : G.PARTS[k][1]; G.wreck.update(0); draw(); return `${PARTN[k]} ${off ? '파손' : '복구'}`; };
const draw = () => {
  const chk = (k, n) => `<label>${n}<input type="checkbox" data-d="${k}" ${D[k] ? 'checked' : ''}></label>`, key = '`';
  const T1 = () => chk('god', '피해 없음') + chk('ammo', '탄약 무한') + chk('stat', '프레임 표시') + `<label>시간대<select data-t style="width:130px">${times()}</select></label><div class="g">${btn('heal', '수리와 보급')}${btn('all', '전부 해금')}${btn('space', O.on ? '지구로 이동' : '우주로 이동')}${btn('mods', '부스터·돌입 장비')}</div>${btn('done', '퀘스트 완료 처리')}<b class="h">부위 파손과 복구</b><div class="g">${Object.keys(PARTN).map(k => btn(k, `${PARTN[k]} ${P.hp && P.hp[k] <= 0 ? '복구' : '파손'}`)).join('')}</div><small>지도에서 아무 곳이나 고르고 "탑승기로 빠른 이동"을 누르면 바로 이동합니다. 끄면 원래 크레딧으로 돌아옵니다.</small>`;
  const T2 = () => `<b class="h">에이스 소환</b><div class="g">${pickr('ace', RV.WHO.map(w => [w.key, w.n]))}${pickr('k', [['.6', '약하게'], ['1', '원래 세기'], ['1.6', '강하게']])}</div>${btn('ace', '에이스와 1대1')}<b class="h">적기 소환</b><div class="g">${pickr('en', Object.keys(KIND).map(k => [k, KIND[k][0]]))}${pickr('n', [1, 2, 3, 5, 8, 12].map(n => [String(n), n + '기']))}</div>${btn('mob', '적기 부르기')}<div style="height:12px"></div>${btn('kill', '적 모두 격파')}`;
  const T3 = () => REEL.map(([h, L]) => `<b class="h">${h}</b><div class="g">${L.map(([k, n]) => `<button data-c="${k}">${n}</button>`).join('')}</div>`).join('') + '<small>장면이 벌어지는 곳으로 이동해 재생하고, 끝나면 이 목록으로 돌아옵니다. 아무 키나 길게 누르면 건너뜁니다. 저장된 진행은 바뀌지 않습니다.</small>';
  el.innerHTML = `<h3>개발자 모드</h3><p class="no" ${note ? '' : 'hidden'}>${note}</p>${chk('on', '켜기 (크레딧 무한)')}${D.on ? `<div class="t">${[['tool', '도구'], ['foe', '적 소환'], ['cine', '컷씬']].map(([k, n]) => `<button data-tab="${k}" class="${tab === k ? 'sel' : ''}">${n}</button>`).join('')}</div>` + (tab === 'foe' ? T2() : tab === 'cine' ? T3() : T1()) : ''}<div style="margin-top:12px">${btn('close', `닫기 (${key} 또는 Esc)`)}</div>`;
  el.querySelectorAll('[data-d]').forEach(i => i.onchange = () => { D[i.dataset.d] = i.checked; if (i.dataset.d === 'on') { purse(); B.save(); } save(); draw(); }); el.querySelectorAll('[data-s]').forEach(i => i.onchange = () => { sm[i.dataset.s] = i.value; }); const t = el.querySelector('[data-t]'); if (t) t.onchange = () => { if (O.on) { G.world.tod = t.value; say('우주에서는 지구로 돌아갈 때 적용됩니다'); } else G.world.setTime(t.value); };
  el.querySelectorAll('[data-tab]').forEach(b => b.onclick = () => { tab = b.dataset.tab; note = ''; draw(); el.scrollTop = 0; }); el.querySelectorAll('[data-c]').forEach(b => b.onclick = () => D.reel(b.dataset.c)); el.querySelectorAll('[data-b]').forEach(b => b.onclick = async () => { say(''); const r = await DO[b.dataset.b](); if (typeof r === 'string') say(r); });
};
/* open: in flight the world holds still and the mouse is free at once. Closing hands the mouse straight back */
D.open = false; D.hold = false; D.playing = '';
D.show = (v, page) => { v ??= !D.open; if (page) tab = page; if (v && G.state === 'board') return; const was = D.open; D.open = v; el.classList.toggle('open', v); if (v) { note = ''; if (!was && G.state === 'play') { G.setState('play'); G.audio.silence(); } draw(); if (document.pointerLockElement) document.exitPointerLock(); } else if (was) { document.activeElement?.blur?.(); if (G.state === 'play' && !D.hold) G.regrab(); } };
D.still = (dt, cam) => { if (G.sim) K.stream(); G.world.update(dt, cam, null); };
const inside = e => el.contains(e.target), eat = e => { if (!D.open) return; if (e.type === 'keydown' && !e.repeat && (e.code === 'Escape' || e.code === 'Backquote')) { e.preventDefault(); e.stopImmediatePropagation(); return D.show(false); } if (G.state === 'play') e.stopImmediatePropagation(); };
addEventListener('keydown', eat, true); addEventListener('keyup', eat, true); addEventListener('mousemove', e => { if (D.open && G.state === 'play') e.stopImmediatePropagation(); }, true); addEventListener('wheel', e => { if (D.open && G.state === 'play') e.stopImmediatePropagation(); }, { capture: true, passive: true });
/* a click on the game itself goes back to it */
for (const n of ['pointerdown', 'mousedown']) addEventListener(n, e => { if (!D.open || G.state !== 'play' || inside(e)) return; e.preventDefault(); e.stopImmediatePropagation(); if (n === 'mousedown') D.show(false); }, true);
addEventListener('keydown', e => { if (e.code === 'Backquote' && !e.repeat && !D.playing && !document.querySelector('dialog[open]')) { e.preventDefault(); D.show(); } });
{ const b = document.createElement('button'); b.textContent = '개발자 모드'; b.className = 'wide'; b.onclick = () => { document.getElementById('opts').close(); D.show(true); }; document.querySelector('#opts h2').after(b); }
let n = 0, t0 = performance.now(), worst = 0, last = t0; const loop = () => { requestAnimationFrame(loop); const t = performance.now(); if (G.state === 'play' && !D.open && !D.hold) D.tick(Math.min(.1, (t - last) / 1000)); worst = Math.max(worst, t - last); last = t; n++; { const i = G.renderer.info; i.autoReset = !(D.on && D.stat); if (!i.autoReset) { D.tri = i.render.triangles; D.calls = i.render.calls; i.reset(); } } if (D.on && D.ammo && G.state === 'play') { const Q = G.guns, A = G.arms; Q.am?.forEach((v, i) => { const m = Q.mag(G.WEAPONS[Q.ids[i]]); if (v < m) Q.am[i] = m; }); P.darts = P.F.darts; P.flares = 4; P.kits = Math.max(P.kits || 0, 2); } if (D.on && D.god && G.state === 'play' && G.op === 'duel' && G.duel.live) G.duel.me = 100; if (t - t0 > 500) { if (D.on && B.d.cr < RICH) B.d.cr = RICH; if (D.on && D.stat) { st.textContent = `${Math.round(n * 1000 / (t - t0))} fps   최악 ${worst.toFixed(0)} ms\n${((D.tri || 0) / 1000).toFixed(0)}k 삼각형   ${D.calls || 0} 호출`; } else st.textContent = ''; n = 0; worst = 0; t0 = t; } }; loop();
if (D.on) purse();
})();
