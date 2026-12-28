(async()=>{const s=await require('./shot.js')({vp:{width:1600,height:900}});const run=(f,a)=>s.p.evaluate(f,a),w=process.argv[2];
await run(w=>document.querySelector(`[data-frame=${w}]`).click(),w);await run(()=>{for(let i=0;i<60;i++)G.step(.02)});await s.snap(w+'1');await run(()=>{G.hangar.yaw=2.7;G.hangar.pose=1;for(let i=0;i<60;i++)G.step(.02)});await s.snap(w+'2');
await run(()=>{document.querySelector('[value=shelf]').checked=true;document.getElementById('go').click();G.diff.dmg=0;G.mission.it=null;const P=G.player;P.flex=9;P.yaw=P.aimYaw=.5;for(let i=0;i<60;i++)G.step(.02)});await s.snap(w+'3');
await run(()=>{const P=G.player;P.mel=0;P.melN=1;P.melTgt=null;for(let i=0;i<19;i++)G.step(.02)});await s.snap(w+'4');await s.done()})()
