// keys.js : one table of controls. Every prompt, help line and key press reads from here, and the pilot can change it
(() => {
const G = window.G, X = G.keys = {};
/* id: [section, what it does, default key] */
const A = X.A = {
  fwd: ['이동', '앞으로', 'KeyW'], back: ['이동', '뒤로', 'KeyS'], left: ['이동', '왼쪽', 'KeyA'], right: ['이동', '오른쪽', 'KeyD'], up: ['이동', '점프, 상승', 'Space'], down: ['이동', '하강, 착지. 급가속과 같이 누르면 급강하해 옥상을 뚫음', 'KeyC'], boost: ['이동', '짧게 누르면 회피, 누르고 있으면 급가속. 탑승기 위에서는 초고속 비행', 'ShiftLeft'], morph: ['이동', 'SWIFT 변형', 'Tab'],
  heavy: ['전투', '차지샷. 누르고 있다가 놓기', 'KeyQ'], melee: ['전투', '광선검 꺼내기, 넣기', 'KeyF'], paint: ['전투', '다중 미사일. 누른 채 적을 훑고 놓기', 'KeyT'], guard: ['전투', '막기 (우클릭과 같음)', 'KeyI'], reload: ['전투', '재장전', 'KeyR'], w1: ['전투', '주무장 1', 'Digit1'], w2: ['전투', '주무장 2', 'Digit2'], opt: ['전투', '보조 무장', 'Digit3'], under: ['전투', '원격 포대 (SWIFT)', 'Digit4'], flare: ['전투', '교란탄', 'KeyG'], ciws: ['전투', '헤드 발칸. 가까운 미사일은 자동 요격', 'KeyB'], fix: ['전투', '응급 수리. 착지해 멈춘 상태', 'KeyH'],
  sup: ['전투', '궤도 지원 사격 (지상)', 'KeyU'],
  hatch: ['행동과 시점', '조종석 해치 열고 닫기', 'KeyO'], wheel: ['행동과 시점', '빠른 명령. 누르고 있는 동안 고르기', 'Digit5'],
  use: ['행동과 시점', '시동, 상점 열기, 퀘스트 시작, 대기권 돌파와 돌입', 'KeyE'], ride: ['행동과 시점', '탑승기 부르기, 내리기', 'KeyZ'], map: ['행동과 시점', '지도', 'KeyM'], scan: ['행동과 시점', '주변 탐색', 'KeyY'], free: ['행동과 시점', '자유 시점. 누르는 동안 둘러보기, 짧게 누르면 고정', 'KeyX'], view: ['행동과 시점', '1인칭과 3인칭 전환', 'KeyV'], dL: ['행동과 시점', '왼쪽 화면 넘기기', 'KeyJ'], dM: ['행동과 시점', '가운데 화면 넘기기', 'KeyK'], dR: ['행동과 시점', '오른쪽 화면 넘기기', 'KeyL'], names: ['행동과 시점', '지명 표시', 'KeyN'], pause: ['행동과 시점', '일시 정지', 'KeyP']
};
const NAME = { Space: 'Space', Tab: 'Tab', ShiftLeft: 'Shift', ShiftRight: '오른쪽 Shift', AltLeft: 'Alt', AltRight: '오른쪽 Alt', ControlLeft: 'Ctrl', CapsLock: 'CapsLock', Enter: 'Enter', Backquote: '`', ArrowUp: '↑', ArrowDown: '↓', ArrowLeft: '←', ArrowRight: '→', Comma: ',', Period: '.', Slash: '/', Semicolon: ';', Quote: "'", BracketLeft: '[', BracketRight: ']', Minus: '-', Equal: '=', Backslash: '\\' };
let map = {}, rev = {}; const index = () => { rev = {}; for (const k in A) { map[k] = map[k] || A[k][2]; rev[map[k]] = k; } };
try { map = JSON.parse(localStorage.getItem('al-keys') || '{}') || {}; } catch (e) {} for (const k in map) if (!A[k]) delete map[k]; /* Ctrl held with W is the browser's own 'close this tab', and no page can refuse it: Ctrl carries nothing any more */ for (const k in map) if (/^Control/.test(map[k])) delete map[k]; if (map.guard === 'KeyT' && !map.paint) delete map.guard; if (map.down === 'KeyX') delete map.down; if (map.free === 'KeyC') delete map.free; { const u = new Set(Object.values(map)); for (const k in A) if (!map[k] && u.has(A[k][2])) { const q = ['KeyC', 'KeyX', 'CapsLock', 'Comma', 'Period', 'Slash', 'Semicolon', 'Quote'].find(c => !u.has(c) && !Object.keys(A).some(n => !map[n] && n !== k && A[n][2] === c)); map[k] = q; u.add(q); } } if (map.scan === 'KeyT' && !map.guard) delete map.scan; index();
const save = () => { try { localStorage.setItem('al-keys', JSON.stringify(map)); } catch (e) {} };
X.code = a => map[a]; X.act = code => rev[code] || (code === 'ShiftRight' && map.boost === 'ShiftLeft' ? 'boost' : null);
X.name = a => { const c = map[a]; return NAME[c] || c.replace(/^(Key|Digit|Numpad)/, ''); };
/* give a key to an action; whatever had it takes the old one, so nothing is ever left without a key */
X.set = (a, code) => { const o = rev[code], was = map[a]; if (o && o !== a) map[o] = was; map[a] = code; index(); save(); };
X.reset = () => { map = {}; index(); save(); };
X.ok = c => !/^(Escape|F\d+|Meta|OS|Control|ContextMenu|PrintScreen)/.test(c);
const list = edit => { let s = '', last = ''; for (const a in A) { const [g, n] = A[a]; if (g !== last) { s += `${last ? '</div>' : ''}<h3>${g}</h3><div class="keys">${!edit && g === '전투' ? `<div><kbd>좌클릭</kbd>주무장</div><div><kbd>우클릭</kbd>방패 들기. 총을 든 채로도 막고 쏠 수 있습니다. 방패가 없으면 다중 미사일</div><div><kbd>광선검</kbd>꺼낸 동안 좌클릭은 연속 베기, 우클릭은 막기, 막으면서 좌클릭은 방패 치기, ${X.name('heavy')}는 돌진 찌르기</div><div><kbd>휠</kbd>주무장 바꾸기. 휠을 누르면 헤드 발칸</div>` : ''}`; last = g; } if (!edit && ['back', 'left', 'right'].includes(a)) continue; s += edit ? `<div><button data-k="${a}">${X.name(a)}</button>${n}</div>` : a === 'fwd' ? `<div>${['fwd', 'left', 'back', 'right'].map(q => `<kbd>${X.name(q)}</kbd>`).join('')}이동. 마우스로 조준</div>` : `<div><kbd>${X.name(a)}</kbd>${n}</div>`; } return s + '</div>'; };
X.html = list;
/* the editing sheet: press a row, then the new key */
X.edit = el => { const draw = () => { el.innerHTML = list(true); el.querySelectorAll('[data-k]').forEach(b => b.onclick = () => { el.querySelectorAll('.wait').forEach(q => { q.classList.remove('wait'); q.textContent = X.name(q.dataset.k); }); b.classList.add('wait'); b.textContent = '새 키 누르기'; X.wait = b.dataset.k; }); }; draw(); X.draw = draw; };
addEventListener('keydown', e => { if (!X.wait) return; e.preventDefault(); e.stopImmediatePropagation(); if (e.code !== 'Escape' && X.ok(e.code)) X.set(X.wait, e.code); X.wait = null; X.draw?.(); }, true);
})();
