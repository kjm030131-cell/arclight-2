(async()=>{const s=await require('./shot.js')({vp:{width:1920,height:1080}});const run=(f,a)=>s.p.evaluate(f,a);const w=process.argv[2];
await run(()=>{document.getElementById('go').click();G.diff.dmg=0;G.mission.it=null;const P=G.player;P.boot=4;P.flex=9;G.cockpit.hatch=1;G.phase='x';P.pos.set(44,8,330);for(let i=0;i<20;i++)G.step(.02)});
if(w=='a'){for(const[n,m]of[['k1',.3],['k2',.45],['k3',.56],['k4',.75]]){await run(m=>{const P=G.player;P.mel=0;P.melN=1;P.melTgt=null;while(P.mel<m&&P.mel>=0)G.step(.02)},m);await s.snap(n)}}
else{await run(()=>{const P=G.player;P.inp.tz=1;P.inp.t_boost=true;for(let i=0;i<50;i++)G.step(.02)});await s.snap('k5');await run(()=>{const P=G.player;P.inp.t_boost=false;const v=P.pos.clone().add(G.camera.getWorldDirection(new THREE.Vector3()).multiplyScalar(45));G.fx.boom(v,1.5);P.hurt(1,new THREE.Vector3(1,0,0),'beam');for(let i=0;i<30;i++)G.step(.02)});await s.snap('k6')}
await s.done()})()
