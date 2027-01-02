// the recorded sounds in the real game: everything loads, every name in the pack can be played, the music follows the danger, and the synth takes over when the pack is missing. node rec.js [none]
(async () => {
  const none = process.argv[2] === 'none', set = process.argv[3], s = await require('./shot.js')({ vp: { width: 320, height: 180 }, keep: 1, init: `window.__NO=${none};${set ? `localStorage.setItem('al-snd','${set}');` : ''}if(window.__NO){const f=window.fetch;window.fetch=(u,...a)=>/snd\\.bin|mus-/.test(u)?Promise.resolve(new Response('',{status:404})):f(u,...a);}` }), p = s.p;
  console.log(JSON.stringify(await p.evaluate(async () => {
    const A = G.audio, w = ms => new Promise(r => setTimeout(r, ms)), o = { set: A.set, rec: A.rec ? Object.keys(A.rec).length : 0 }; A.start(); await w(600); const c = A.ctx; o.state = c.state;
    const an = c.createAnalyser(), mu = c.createAnalyser(); an.fftSize = mu.fftSize = 8192; A.bus.sfx.connect(an); A.bus.warn.connect(an); A.bus.music.connect(mu); const d = new Float32Array(8192), rms = a => { a.getFloatTimeDomainData(d); let q = 0, m = 0; for (const v of d) { q += v * v; m = Math.max(m, Math.abs(v)); } return [+Math.sqrt(q / 8192).toFixed(4), +m.toFixed(2)]; };
    A.setVol('music', 0); G.state = 'test'; await w(300); o.names = {}; o.silent = [];
    for (const n of ['step','servoUp','joint','hullhit','hit','dash','jetOn','jetOff','gat','railG','chargeUp','lance','beamH','bolt','bmh','gun90','shotg','pd','rocketG','plasmaG','raiderShot','utShot','spinUp','reload','swap','missile','dartOut','flare','flyby','charge','bossBeam','saberOn','saberOff','swing','brand','talon','cut','clash','boom','bigboom','collapse','glass','thunder','boot1','boot2','boot3','boot4','lock','overheat','scan','land','crash','clang','switch','ready']) { if (n === 'swing' && !A.rec || n === 'bmh' && !A.rec) continue; A.play(n, { gain: .8 }); let b = [0, 0]; for (let i = 0; i < 4; i++) { await w(90); const r = rms(an); if (r[0] > b[0]) b = r; } A.stop(n); o.names[n] = b[0]; if (b[0] < .002) o.silent.push(n); await w(120); }
    for (const n of ['rwr1','rwr2','rwr3','rwr4','acq','fixed','lost']) { A.warn(n, .6, 0); await w(70); o.names[n] = rms(an)[0]; await w(200); }
    await w(900); o.quiet = rms(an)[0]; A.lockTone(true); await w(300); o.tone = rms(an)[0]; A.lockTone(false); await w(300);
    for (const n of ['thrust','wind','servo']) { A.loop(n, 1); await w(900); o[n] = rms(an)[0]; A.loop(n, 0); await w(900); }
    A.setVol('music', .4); o.music = []; for (const h of [0, 1, 2, 0]) { A.heat = h; await w(h === 2 ? 4500 : 3200); const r = rms(mu); o.music.push([h, A.score.mode, ...r]); } return o;
  })));
  await s.done();
})();
