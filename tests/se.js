// the seat: node se.js -> e0 level, e1 boost right, e2 stop, e3 fast turn, e4 looking down, e5 start-up slide; prints travel
(async()=>{const s=await require('./shot.js')({vp:{width:1280,height:720}});const run=(f,a)=>s.p.evaluate(f,a);const L=async n=>console.log(n,await run(()=>{const q=G.cockpit.seat;return JSON.stringify({p:q.p.toArray().map(v=>+v.toFixed(3)),r:q.r.toArray().map(v=>+(v*57.3).toFixed(1)),dep:+q.dep.toFixed(2)})}));
await run(()=>{document.querySelector('[value=port]').click();document.getElementById('go').click();for(let i=0;i<20;i++)G.step(.02);G.mission.boot();for(let i=0;i<70;i++)G.step(.02);G.mission.boot();for(let i=0;i<30;i++)G.step(.02)});await s.snap('e5');await L('start');
await run(()=>{G.mission.it=null;G.hud.quiet();const P=G.player;P.boot=4;P.flex=9;P.lower=0;G.cockpit.hatch=1;P.pos.set(44,30,300);P.landed=false;for(let i=0;i<150;i++){P.inp.t_up=P.alt<30;G.step(.02)}});await s.snap('e0');await L('level');
await run(()=>{const P=G.player;for(let i=0;i<16;i++){P.inp.t_boost=true;P.inp.tx=1;G.step(.02)}});await s.snap('e1');await L('right');
await run(()=>{const P=G.player;P.inp.tx=0;for(let i=0;i<50;i++){P.inp.tz=1;G.step(.02)}P.inp.t_boost=false;P.inp.tz=-1;for(let i=0;i<14;i++)G.step(.02)});await s.snap('e2');await L('brake');
await run(()=>{const P=G.player;P.inp.tz=0;for(let i=0;i<50;i++)G.step(.02);for(let i=0;i<12;i++){P.look(-.07,0);G.step(.02)}});await s.snap('e3');await L('turn');
await run(()=>{const P=G.player;for(let i=0;i<60;i++)G.step(.02);for(let i=0;i<14;i++){P.inp.t_boost=true;P.inp.tx=-1;G.step(.02)}const o=P.glance;P.glance=(c,d)=>{P.hx=0;P.hy=-.85;P.inp.look=true;o(c,d)};for(let i=0;i<3;i++)G.step(.02);P.glance=o});await s.snap('e4');await L('down');
await s.done()})()
