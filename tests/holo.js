// the status figure on the welcome and on the left page: node holo.js -> /tmp/holo_*.jpg
(async()=>{const s=await require('./shot.js')({vp:{width:1280,height:720},keep:1}),run=(f,a)=>s.p.evaluate(f,a);
await run(async()=>{document.querySelector('[value=port]').click();const b=document.getElementById('board');b.checked=false;b.onchange({target:b});document.getElementById('go').click();window.R=t=>{for(let i=0;i<t/.02;i++)G.step(.02)};R(1);G.hud.quiet&&G.hud.quiet();await G.models.skin.set('arclight').ready;await new Promise(r=>setTimeout(r,1500));for(let i=0;i<3;i++){G.mission.bt=0;G.mission.boot();R(.8)}});
for(const [n,t]of[['a',.6],['b',1.2],['c',2.4],['d',2.5]]){await run(t=>{if(t===2.5){G.mission.bt=0;G.mission.boot()}R(t)},t);await s.snap('holo_'+n)}await s.done()})()
