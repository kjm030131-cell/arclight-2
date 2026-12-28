// cockpit views: node ck.js
(async()=>{const s=await require('./shot.js')({vp:{width:1600,height:900}});const run=(f,a)=>s.p.evaluate(f,a);
await run(()=>{document.querySelector('[data-frame=nightjar]').click();document.querySelector('[value=port]').click();document.getElementById('go').click();const P=G.player;for(let i=0;i<30;i++)G.step(.02);P.boot=3;for(let i=0;i<32;i++){P.boot=3;G.step(.02)}});await s.snap('w0');
await run(()=>{const P=G.player;P.boot=4;P.flex=9;P.lower=0;G.mission.it=null;G.cockpit.hatch=1;P.pos.set(44,40,300);P.landed=false;const V=THREE.Vector3;G.combat.spawn('mang',new V(60,30,120));G.combat.spawn('wisp',new V(-60,80,80));G.combat.spawn('mang',new V(200,60,-60));P.inp.tz=1;P.inp.t_boost=true;for(let i=0;i<22;i++)G.step(.02);G.hud.quiet()});await s.snap('w1');
await run(()=>{const P=G.player;P.inp.tz=0;P.inp.t_boost=false;for(let i=0;i<30;i++)G.step(.02);window.LK=(x,y)=>{const o=P.glance;P.glance=(c,d)=>{P.hx=x;P.hy=y;P.inp.look=true;o(c,d)};for(let i=0;i<3;i++)G.step(.02);P.glance=o};LK(0,-.85)});await s.snap('w2');
await run(()=>{LK(1.5,-.35)});await s.snap('w3');
await s.done()})()
