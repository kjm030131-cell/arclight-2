// displays rising at start-up: node ri.js  -> r0..r5
(async()=>{const s=await require('./shot.js')({vp:{width:1600,height:900}});const run=(f,a)=>s.p.evaluate(f,a);
await run(()=>{document.querySelector('[data-frame=nightjar]').click();document.querySelector('[value=port]').click();document.getElementById('go').click();for(let i=0;i<30;i++)G.step(.02);G.mission.boot()});
let n=0;for(const k of [28,18,18,50]){await run(k=>{for(let i=0;i<k;i++)G.step(.02)},k);await s.snap('r'+n++)}
await run(()=>{G.mission.boot();for(let i=0;i<45;i++)G.step(.02)});await s.snap('r4');
await run(()=>{G.mission.boot();for(let i=0;i<50;i++)G.step(.02)});await s.snap('r5');
await s.done()})()
