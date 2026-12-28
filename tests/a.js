(async()=>{const s=await require('./shot.js')();console.log('ready');await s.p.evaluate(()=>{for(let i=0;i<20;i++)G.step(.03)});await s.snap('menu');
await s.p.evaluate(()=>{document.getElementById('go').click();for(let i=0;i<4;i++){G.time+=1;G.mission.boot()}for(let i=0;i<50;i++)G.step(.02)});await s.snap('dock');await s.done()})()
