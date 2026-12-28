(async()=>{const s=await require('./shot.js')();const run=(f,a)=>s.p.evaluate(f,a);
await run(()=>{document.getElementById('go').click();G.diff.dmg=0;G.mission.it=null;const P=G.player;P.boot=4;P.flex=9;G.cockpit.hatch=1;G.phase='x';P.pos.set(44,60,40);P.landed=false;P.yaw=P.aimYaw=1.0;P.aimPitch=-.1;for(let i=0;i<40;i++)G.step(.016)});await s.snap('f1');
await run(()=>{const P=G.player;P.pos.set(-600,46,-420);P.yaw=P.aimYaw=1.2;P.vel.set(0,0,0);for(let i=0;i<30;i++)G.step(.016)});await s.snap('f2');
await run(()=>{const P=G.player;G.view='drone';P.pos.set(44,8,240);P.landed=true;P.yaw=P.aimYaw=.5;P.aimPitch=.05;P.inp.tz=1;for(let i=0;i<70;i++)G.step(.016)});await s.snap('f3');await s.done()})()
