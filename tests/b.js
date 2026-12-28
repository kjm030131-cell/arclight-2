(async()=>{const s=await require('./shot.js')();const w=process.argv[2];
await s.p.evaluate(()=>{document.getElementById('go').click();G.diff.dmg=0;G.mission.it=null;G.player.boot=4;G.phase='fight';});
const run=(f,a)=>s.p.evaluate(f,a);
if(w=='1'){await run(()=>{for(let i=0;i<30;i++)G.step(.02)});await s.snap('dock');
 await run(()=>{const P=G.player;P.pos.set(-44,120,330);P.landed=false;P.aimPitch=-.12;for(let i=0;i<5;i++)G.combat.spawn(i<2?'mang':'wisp',new THREE.Vector3(-90+i*25,110+i*6,150));P.inp.t_paint=true;P.inp.tz=.3;for(let i=0;i<70;i++)G.step(.02)});await s.snap('lock');
 await run(()=>{const P=G.player;P.inp.t_paint=false;P.inp.t_fire=true;for(let i=0;i<75;i++)G.step(.02)});await s.snap('darts')}
if(w=='2'){await run(()=>{const P=G.player;P.pos.set(-44,95,300);P.landed=false;P.aimPitch=-.2;P.inp.tz=1;P.inp.t_boost=true;for(let i=0;i<110;i++)G.step(.02)});await s.snap('boost');
 await run(()=>{const P=G.player;P.inp.t_boost=false;P.inp.tz=0;P.pos.set(-44,70,400);P.vel.set(0,0,0);P.aimPitch=.05;const e=G.combat.spawn('jang',new THREE.Vector3(-60,110,170));e.fireT=99;for(let i=0;i<30;i++)G.step(.02);e.warn=.2;e.bd=G.player.pos.clone().sub(e.pos).normalize();for(let i=0;i<35;i++)G.step(.02)});await s.snap('boss');
 await run(()=>{G.view='drone';G.player.inp.t_heavy=true;for(let i=0;i<70;i++)G.step(.02);G.player.inp.t_heavy=false;for(let i=0;i<5;i++)G.step(.02)});await s.snap('drone')}
if(w=='3'){for(const k of ['mang','jang','wisp']){await run(k=>{G.hud.draw=()=>{};G.state='menu';G.enemies.slice().forEach(e=>{e.root.visible=false});const e=G.combat.spawn(k,new THREE.Vector3(44,70,330));e.root.position.copy(e.pos);e.m.pose(1,.8);const d={mang:22,jang:48,wisp:9}[k];G.camera.fov=45;G.camera.updateProjectionMatrix();G.camera.position.set(44-d*.7,72,330-d);G.camera.lookAt(e.pos);G.camera.updateMatrixWorld();document.body.dataset.state='x'},k);await s.snap(k)}}
await s.done()})()
