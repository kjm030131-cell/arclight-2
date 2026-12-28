// the pilot's hands: node pl.js -> p0 grip and fire, p1 reach left, p2 reach main, p3 hard turn and boost, p4 hit, p5 first start-up press
(async()=>{const s=await require('./shot.js')({vp:{width:1600,height:900}});const run=(f,a)=>s.p.evaluate(f,a);
await run(()=>{document.querySelector('[data-frame=nightjar]').click();document.querySelector('[value=port]').click();document.getElementById('go').click();for(let i=0;i<20;i++)G.step(.02);G.mission.boot();for(let i=0;i<12;i++)G.step(.02)});await s.snap('p5');
await run(()=>{G.mission.it=null;const P=G.player;P.boot=4;P.flex=9;P.lower=0;G.cockpit.hatch=1;P.pos.set(44,30,300);P.landed=false;for(let i=0;i<150;i++){P.inp.t_up=P.alt<30;G.step(.02)}G.hud.quiet();for(let i=0;i<14;i++){P.inp.t_fire=true;P.inp.t_up=P.alt<30;G.step(.02)}});await s.snap('p0');
await run(()=>{G.player.inp.t_fire=false;G.av.page('L');for(let i=0;i<14;i++)G.step(.02)});await s.snap('p1');
await run(()=>{for(let i=0;i<40;i++)G.step(.02);G.av.power(1);for(let i=0;i<14;i++)G.step(.02)});await s.snap('p2');
await run(()=>{const P=G.player;for(let i=0;i<40;i++){P.inp.t_boost=true;P.inp.tx=1;P.inp.tz=1;P.look(-.03,0);G.step(.02)}});await s.snap('p3');
await run(()=>{const P=G.player;P.inp.t_boost=false;P.inp.tx=P.inp.tz=0;P.hurt(40,new THREE.Vector3(1,0,.4).normalize(),'missile');for(let i=0;i<5;i++)G.step(.02)});await s.snap('p4');
await s.done()})()
