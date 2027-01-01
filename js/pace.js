// pace.js : how much of each picture's time goes into building the country. One purse per picture, and whatever is over is done while the graphics card draws
(() => {
const G = window.G, Z = G.pace = { on: false, idle: 0, debt: 0 }, ric = window.requestIdleCallback; let purse = 0, t0 = 0, spare = 0, wait = 0;
/* a new picture: the purse is small when the quiet moments are enough, and larger when there are none */
Z.frame = raw => { Z.on = !!ric && G.sim && !G.simu.hold; const d = spare; spare = 0; Z.idle += (d - Z.idle) * .12; purse = Z.idle > 3 ? 3.2 : Z.idle > 1.2 ? 4.5 : 6; };
/* what may still be spent now, never more than the asker wants */
Z.left = want => { const a = Math.max(.4, Math.min(want, purse)); return a; };
Z.spend = ms => { purse -= ms; };
const run = d => { wait = 0; if (!G.sim || G.state !== 'play' || G.simu.hold) return; const a = performance.now(), ms = Math.min(12, d.timeRemaining() - 1.5); if (ms < .8) return; spare += ms; try { G.city?.work?.(ms) || G.town?.work?.(ms - (performance.now() - a)); } catch (e) { console.error(e); } };
Z.rest = () => { if (Z.on && !wait) wait = ric(run); };
})();
