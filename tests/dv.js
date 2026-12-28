// duel from the seat: guard, own cut, rival cut: node dv.js -> v0..v3
(async()=>{const s=await require('./shot.js')({vp:{width:1280,height:720}});const run=(f,a)=>s.p.evaluate(f,a);
await run(()=>{document.querySelector('[value=duel]').click();document.querySelector('[value=blade]').click();document.getElementById('foe').value='arclight';document.getElementById('arena').value='bay';document.getElementById('go').click();const P=G.player;for(let i=0;i<450;i++)G.step(.02)});await s.snap('v0');
await run(()=>{const P=G.player;P.inp.melee=false;P.guard=1;for(let i=0;i<10;i++){P.guard=1;G.step(.01)}});await s.snap('v1');
await run(()=>{const P=G.player;P.guard=0;P.cutDir='v';P.inp.melee=true;for(let i=0;i<50&&!(P.mel>.44);i++)G.step(.01)});await s.snap('v2');
await run(()=>{const e=G.enemies[0];for(let i=0;i<600&&!(e.mel>.42&&e.mel<.6);i++)G.step(.01)});await s.snap('v3');await s.done()})()
