// carrier: call, ride, rush gate, warp gate, leave, looks. node ri2.js
(async()=>{const s=await require('./shot.js')({keep:1});const ev=(f,a)=>s.p.evaluate(f,a);
await ev(async()=>{window.w=ms=>new Promise(r=>setTimeout(r,ms));document.querySelector('[name=op][value=world]').click();document.getElementById('go').click();while(G.simu.hold)await w(50);window.run=async(t,f=()=>{})=>{for(let i=0;i<t/.02;i++){f(i);G.step(.02);if(i%12==0)await w(1)}};for(let i=0;i<4;i++){G.mission.bt=0;G.mission.boot();await run(.6)}window.kd=c=>dispatchEvent(new KeyboardEvent('keydown',{code:c}));window.ku=c=>dispatchEvent(new KeyboardEvent('keyup',{code:c}));window.sp=()=>Math.round(G.player.vel.length())});
await ev(()=>{G.view='chase'});
console.log('ground',await ev(async()=>{const o=[];kd('KeyZ');ku('KeyZ');o.push(G.skiff.st);await run(1.2);return o}));await s.snap('r_come');
console.log('on',await ev(async()=>{await run(2);return[G.skiff.on,G.player.alt|0,G.player.landed]}));await s.snap('r_on');
console.log('fly',await ev(async()=>{const o={};kd('KeyW');G.player.aimPitch=.25;await run(3);o.w3=sp();G.player.aimPitch=0;kd('ShiftLeft');await run(3);o.r3=sp();await run(5);o.r8=sp();o.alt=G.player.alt|0;return o}));await s.snap('r_rush');
console.log('off',await ev(async()=>{const o={};kd('KeyZ');ku('KeyZ');await run(1);o.on=G.skiff.on;await run(3);o.solo=sp();await run(6);o.solo9=sp();o.st=G.skiff.st;ku('ShiftLeft');ku('KeyW');await run(1);return o}));
console.log('fire',await ev(async()=>{kd('KeyZ');ku('KeyZ');await run(3);const n=G.guns.label(G.guns.i).n;G.player.inp.t_fire=true;await run(1);G.player.inp.t_fire=false;return[n,G.guns.label(G.guns.i).n,G.skiff.on]}));
await ev(()=>{document.querySelectorAll('#hud,#radio').forEach(e=>e.style.opacity=0);G.view='drone';window.vw=[2.5,.18,40];G.chase.update=cam=>{const P=G.player.pos,[a,e,d]=vw,y=G.player.yaw+a;cam.position.set(P.x+Math.sin(y)*Math.cos(e)*d,P.y-5+Math.sin(e)*d,P.z+Math.cos(y)*Math.cos(e)*d);cam.up.set(0,1,0);cam.lookAt(P.x,P.y-5,P.z);cam.fov=42;cam.updateProjectionMatrix()}});
for(const[n,v]of[['a',[2.5,.18,40]],['b',[.7,.35,40]],['c',[1.2,-.5,40]],['d',[2.2,.7,30]]]){await ev(v=>{vw=v;return run(.06)},v);await s.snap('r_v'+n)}
console.log('down',await ev(async()=>{kd('ControlLeft');let t=0;while(!G.player.landed&&t<20){await run(.2);t+=.2}ku('ControlLeft');return[t.toFixed(1),G.player.landed,G.skiff.st,G.skiff.on]}));
console.log('warp',await ev(async()=>{const p=G.simu.PTS.find(p=>p.n==='김포국제공항');const d=G.saga.data();if(!d.bases.includes(p.n))d.bases.push(p.n);const o=[G.saga.canWarp(p)];G.saga.warp(p);o.push(G.skiff.st);await run(4);await w(300);while(G.simu.hold)await w(50);await run(1);o.push(G.simu.far(p)|0,G.state,G.skiff.st);return o}));
await s.done()})()
