// weather.js : cloud and rain over the country. It drifts in and out on its own, or stays as chosen in the menu. Above the clouds it is always clear.
(() => {
const G = window.G, T = window.THREE, K = G.korea, O = G.orbit, X = G.weather = { mode: 'auto', w: 0, to: 0, t: 0, force: null, quest: null }, grey = new T.Color(), wet = new T.Color().setRGB(.40, .46, .52);
const sm = G.smooth;
/* a slot of weather lasts a few minutes: mostly clear, sometimes cloud, sometimes rain */
const pick = () => { const r = Math.random(); X.t = 200 + Math.random() * 220; X.to = r < .60 ? 0 : r < .80 ? .32 + Math.random() * .1 : .75 + Math.random() * .25; if (X.last > .5 && X.to > .5) X.to = 0; X.last = X.to; };
X.begin = () => { X.mode = window.__TEST ? 'clear' : (document.querySelector('[name=wx]:checked') || {}).value || 'auto'; X.t = 0; X.last = 0; if (X.mode === 'auto') { pick(); if (X.to > .5) X.to = .35; } else X.to = X.mode === 'rain' ? .9 : 0; X.w = X.to; X.said = X.w > .5; };
let noise = null, gain = null, hiss = null;
const sound = (v, dt) => {
  const A = G.audio, c = A && A.ctx; if (!c || !A.bus.ext) return;
  if (!noise) { const n = c.sampleRate * 3 | 0, b = c.createBuffer(2, n, c.sampleRate); for (let k = 0; k < 2; k++) { const d = b.getChannelData(k); let y = 0; for (let i = 0; i < n; i++) { const r = Math.random() * 2 - 1; y += (r - y) * .35; d[i] = y * .5 + (Math.random() < .0009 ? r * .9 : 0); } for (let i = 0; i < 2000; i++) { const f = i / 2000; d[i] = d[i] * f + d[n - 2000 + i] * (1 - f); } }
    noise = c.createBufferSource(); noise.buffer = b; noise.loop = true; noise.loopEnd = (n - 2000) / c.sampleRate; hiss = c.createBiquadFilter(); hiss.type = 'lowpass'; hiss.frequency.value = 2600; gain = c.createGain(); gain.gain.value = 0; noise.connect(hiss).connect(gain).connect(A.bus.ext); noise.start(); }
  gain.gain.setTargetAtTime(v, c.currentTime, .4); hiss.frequency.setTargetAtTime(G.view === 'cockpit' ? 1500 : 5200, c.currentTime, .3);
};
let bolt = 14; const base = K.update, u0 = 1 / 52000;
K.update = (dt, cam, vel) => {
  base(dt, cam, vel); const W = G.world, u = W.u, N = W.now, d = N.day, P = G.player;
  if (X.mode === 'auto' && (X.t -= dt) < 0) pick(); if (X.quest !== null && !G.saga.act) X.quest = null; const goal = X.force ?? X.quest ?? X.to; X.w += G.clamp(goal - X.w, -dt * (X.quest !== null ? .09 : .035), dt * (X.quest !== null ? .09 : .035)); if (X.force !== null) X.w = X.force;
  const alt = Math.max(0, cam.position.y), s = O.on ? 0 : X.w * (1 - sm(1700, 3600, alt)), rain = sm(.45, .85, s); X.rain = rain; W.squall = rain * .5; K.u.uRain.value = rain; K.u.uHaze.value = u0 * (1 + 7 * s);
  W.rain.visible = rain > .02 && G.quality !== 'low' || rain > .3; sound(G.state === 'play' ? rain * .34 : 0, dt); if (O.on || s < .004) { W.rain.visible = false; return; }
  u.uSq.value = d ? s * .8 : 0; u.uWet.value = rain * (d ? .95 : 1); const r = W.rainU; r.uS.value = 2.2; r.uRk.value = d ? 2.6 : 3.4; r.uT.value += dt; r.uC.value.copy(cam.position); r.uV.value.copy(P.vel).clampLength(0, 90);
  if (d) { grey.copy(wet).multiplyScalar(d); const k = s * .78; u.uHor.value.lerp(grey, k); u.uHorB.value.lerp(grey, k); u.uZen.value.lerp(grey, k * .75); u.uSunC.value.multiplyScalar(1 - s * .68); W.moon.intensity *= 1 - s * .84; W.hemi.intensity *= 1 + s * .42; W.scene.environmentIntensity *= 1 - s * .22; }
  if (rain > .7 && (bolt -= dt) < 0) { bolt = 16 + Math.random() * 30; X.fl = .34 * (1 - .45 * d); const far = 1300 + Math.random() * 2600; setTimeout(() => G.state === 'play' && G.audio?.play('thunder', { gain: .42 }), far); } X.fl = G.damp(X.fl || 0, 0, 5, dt); u.uFlash.value = X.fl;
  if (G.state === 'play' && P.boot >= 4 && !G.enemies.length && !G.saga.act) { if (rain > .25 && !X.said) { X.said = true; G.saga.on !== false && G.simu.world && G.saga.kit.say(G.saga.kit.OP, '비가 오기 시작했어요. 비구름은 고도 3km 정도까지예요. 그 위는 맑습니다.', 5); } else if (s < .15) X.said = false; }
};
const enter = K.enter, leave = K.leave; K.enter = (...a) => { const on = K.on; enter(...a); if (!on) { X.begin(); G.world.rain.visible = false; } };
K.leave = () => { leave(); K.u.uRain.value = 0; K.u.uHaze.value = u0; G.world.rainU.uS.value = G.world.rainU.uRk.value = 1; sound(0, 0); };
 { let was = 'auto'; try { was = localStorage.getItem('im-wx') || 'auto'; } catch (e) { } for (const q of document.querySelectorAll('[name=wx]')) { q.checked = q.value === was; q.addEventListener('change', () => { try { localStorage.setItem('im-wx', q.value); } catch (e) { } }); } }
})();
