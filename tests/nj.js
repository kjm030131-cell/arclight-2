(async()=>{const s=await require('./shot.js')({vp:{width:1600,height:900}});const run=(f,a)=>s.p.evaluate(f,a),w=process.argv[2];
if(w=='h'){let n=1;for(const f of['nightjar','falcon','longshore','breakwater']){await run(f=>{document.querySelector(`[data-frame=${f}]`).click();const H=G.hangar;for(let i=0;i<50;i++)G.step(.02);H.yaw=.55;H.vy=0;H.update(0,G.camera)},f);await s.snap('n'+n++)}}
else{await run(()=>{document.getElementById('go').click();G.diff.dmg=0;G.mission.it=null;const P=G.player;P.boot=4;P.flex=9;G.cockpit.hatch=1;P.inp.tz=1;for(let i=0;i<20;i++)G.step(.02)});await s.snap('n5');
await run(()=>{G.player.inp.t_boost=true;for(let i=0;i<70;i++)G.step(.02)});await s.snap('n6');
await run(()=>{G.view='drone';for(let i=0;i<10;i++)G.step(.02)});await s.snap('n7');
await run(()=>{const P=G.player,c=G.camera;for(let i=0;i<8;i++)G.step(.02);c.position.copy(P.pos).add(new THREE.Vector3(14,-1.5,-15));c.lookAt(P.pos.x,P.pos.y-3,P.pos.z);c.updateMatrixWorld()});await s.snap('n8')}
await s.done()})()
