// a whole flight: boot, take off from Incheon, cruise, autopilot to Busan at gear 3, land; then back to the port and check nothing leaked
(async()=>{const s=await require('./shot.js')({vp:{width:960,height:540}});
const r=await s.p.evaluate(async()=>{const P=G.player,K=G.korea,Z=G.simu,W=G.world,w=ms=>new Promise(r=>setTimeout(r,ms)),out=[];const f0=[W.ground,W.floor,W.ray,W.update].map(f=>f.toString().length),vis0=W.own.filter(o=>o.visible).length;
 document.querySelector('[name=op][value=sim]').click();document.getElementById('from').value='incheon';document.getElementById('from').onchange({target:{value:'incheon'}});document.getElementById('go').click();while(Z.hold)await w(30);
 const run=async(t,f=()=>{},stop)=>{let nan=0,mx=0;const n=t/.02;for(let i=0;i<n;i++){f(i);G.step(.02);mx=Math.max(mx,P.vel.length());if(!isFinite(P.pos.x+P.pos.y+P.pos.z))nan++;if(i%12==0)await w(4);if(stop&&stop())break;}return {nan,mx:Math.round(mx*3.6)}};
 for(let i=0;i<4;i++){G.mission.bt=0;G.mission.boot();await run(1.3)} out.push(['boot',P.boot,P.landed,P.pos.y.toFixed(1)]);
 P.inp.up=true; const up=()=>{P.inp.t_up=true}; await run(6,up);P.inp.t_up=false; out.push(['up',P.alt.toFixed(0)]);
 const c=Z.STARTS,PT=n=>{const [gx,gz]=K.ll(...n);return{n:'부산',gx,gz,k:'mark',alt:0}}; 
 Z.dest=PT([129.12,35.13]);G.mission.way=null; Z.key('KeyR'); const t0=G.time; let lowest=1e9,miss=0,N=0; const a=await run(420,()=>{lowest=Math.min(lowest,P.pos.y-K.land(P.pos.x,P.pos.z));N++; const gx=P.pos.x+K.ox,gz=P.pos.z+K.oz,t=K.tiles.get(Math.floor(gx/K.S)+Math.floor(gz/K.S)*32); if(K.data.tiles.includes(Math.floor(gx/K.S)+Math.floor(gz/K.S)*32)&&(!t||t.state!==2))miss++;},()=>!Z.dest); out.push(['arrive',(G.time-t0).toFixed(0)+'s',a,'lowest '+lowest.toFixed(0),'missing '+(miss/N).toFixed(3),'local '+Math.hypot(P.pos.x,P.pos.z).toFixed(0),'tiles '+K.tiles.size,'alt '+P.alt.toFixed(0),'fuel',P.prop,P.heat]);
 P.inp.t_down=true; const l=await run(60,()=>{},()=>P.landed);P.inp.t_down=false; out.push(['land',P.landed,l,(P.pos.y-8).toFixed(1),K.wet(P.pos.x,P.pos.z)]);
 // crash into a mountain at speed
 {const [gx,gz]=K.ll(127.72,35.30);K.ox=Math.round(gx);K.oz=Math.round(gz);P.pos.set(0,900,0);P.landed=false;P.aimYaw=P.yaw=0;P.aimPitch=0;for(let i=0;i<80&&!K.ready();i++){K.stream(true);G.time+=.3;await w(40)} Z.cruise=true;Z.gear=3;let und=0,q=0;const m=await run(20,()=>{if(q++>3)und=Math.min(und,P.pos.y-8-K.land(P.pos.x,P.pos.z))}); out.push(['mountain',m,'under '+und.toFixed(1),P.pos.y.toFixed(0)]);}
 // north limit
 {const [gx,gz]=K.ll(127.5,38.1);K.ox=Math.round(gx);K.oz=Math.round(gz);P.pos.set(0,3000,0);P.aimYaw=P.yaw=0;P.aimPitch=0;Z.cruise=true;await run(30);out.push(['limit',K.geo(P.pos.x+K.ox,P.pos.z+K.oz)[1].toFixed(3),P.edge]);}
 const mem=G.renderer.info.memory; G.setState('menu'); out.push(['menu',G.sim,K.on,K.tiles.size,W.own.filter(o=>o.visible).length===vis0,JSON.stringify([W.ground,W.floor,W.ray,W.update].map(f=>f.toString().length))===JSON.stringify(f0),W.wet===undefined]);
 document.querySelector('[name=op][value=shelf]').click();document.getElementById('go').click();await run(3);out.push(['shelf',G.op,G.state,P.pos.y.toFixed(1),G.enemies.length]);
 return out});for(const l of r)console.log(JSON.stringify(l));await s.snap('sf');await s.done()})()
