// fighting among real buildings: node bc.js -> cover, hits on walls and streets, marks. /tmp/bc_*.jpg
(async()=>{const s=await require('./shot.js')({vp:{width:1100,height:620},keep:1}),p=s.p,sh=n=>p.screenshot({path:`/tmp/bc_${n}.jpg`,type:'jpeg',quality:86});
console.log(JSON.stringify(await p.evaluate(async()=>{const w=ms=>new Promise(r=>setTimeout(r,ms));localStorage.setItem('im-saga',JSON.stringify({done:['m1'],base:'인천국제공항',track:null,seen:['x'],bases:['인천국제공항'],forts:[],con:[]}));document.querySelector('[name=op][value=world]').click();document.getElementById('go').click();while(G.simu.hold)await w(50);const P=G.player,K=G.korea,V=(x,y,z)=>new THREE.Vector3(x,y,z);P.boot=4;P.flex=9;P.lower=0;G.cockpit.hatch=1;G.cockpit.wt=99;G.cockpit.cal=2;P.hurt=()=>{};G.view='drone';const[x,z]=K.ll(127.0276,37.4980);P.landed=false;P.pos.set(x-K.ox,220,z-K.oz);P.vel.set(0,0,0);K.rebase?.();for(let i=0;i<260;i++){K.stream();G.time+=.05;await w(9);if(i>50&&K.ready())break}if(G.city.wait)await G.city.wait();P.pos.y=K.land(P.pos.x,P.pos.z)+26;
window.still=n=>{for(let i=0;i<n;i++){P.vel.set(0,0,0);G.step(.02)}};still(20);
// rays all round: how far to a wall
const o=P.pos.clone(),R=[];for(let a=0;a<24;a++){const d=V(Math.cos(a/24*6.283),0,Math.sin(a/24*6.283)),r=K.ray(o,d,500,4);R.push(r?(r.b?'w':'g')+Math.round(r.t):'-')}
let t0=performance.now();for(let i=0;i<200;i++)K.ray(o,V(Math.cos(i),-.02,Math.sin(i)).normalize(),1000,4);const ms=(performance.now()-t0)/200;
// a wall 40 to 140 m ahead: put an enemy just behind it and shoot
let best=null;for(let a=0;a<120;a++){const d=V(Math.cos(a/120*6.283),0,Math.sin(a/120*6.283)),r=K.ray(o,d,150,4);if(r&&r.b&&r.t>45&&-r.n.dot(d)>.8){best={d,r};break}}window.B=best;P.aimYaw=P.yaw=Math.atan2(-best.d.x,-best.d.z);P.aimPitch=0;
const e=G.combat.spawn('mang',o.clone().addScaledVector(best.d,best.r.t+90));e.shy=true;const hp=e.hp;e.ai=e.update;e.update=()=>{};const los=K.los(e.mid(),P.pos);
let hits=0;const sc=G.scar;for(let k=0;k<14;k++){G.combat.bolt({p:o.clone(),v:best.d.clone().multiplyScalar(620),own:true,dmg:40,w:.3,c:[1.5,2.6,4],life:2});still(6)}
return {R:R.join(' '),ms:+ms.toFixed(3),wall:Math.round(best.r.t),los,enemy:[hp,e.hp],shots:G.shots.length}})));
await p.evaluate(()=>{G.player.vel.set(0,0,0);for(let i=0;i<6;i++)G.render(.15)});await sh('wall');
await p.evaluate(()=>{const P=G.player;G.enemies.forEach(e=>e.pos.y+=0);const at=P.pos.clone().addScaledVector(B.d,B.r.t-1);G.combat.blast(at,22,100);G.combat.blast(P.pos.clone().add({x:B.d.x*30-B.d.z*16,y:-22,z:B.d.z*30+B.d.x*16}),20,100);still(8);G.render(.02)});await sh('blast');
await p.evaluate(()=>{still(220);G.render(.02)});await sh('after');
await p.evaluate(()=>{G.player.aimPitch=-.7;still(40);G.render(.02)});await sh('ground');await s.done()})()
