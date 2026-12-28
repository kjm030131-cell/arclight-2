// head guns: model, firing, damage, reload. node hv.js
(async()=>{const s=await require('./shot.js')({keep:1});const ev=(f,a)=>s.p.evaluate(f,a);
await ev(async()=>{window.w=ms=>new Promise(r=>setTimeout(r,ms));document.querySelector('[name=op][value=world]').click();document.getElementById('go').click();while(G.simu.hold)await w(50);window.run=async(t,f=()=>{})=>{for(let i=0;i<t/.02;i++){f(i);G.step(.02);if(i%12==0)await w(1)}};for(let i=0;i<4;i++){G.mission.bt=0;G.mission.boot();await run(.6)}});
const key=c=>ev(c=>dispatchEvent(new KeyboardEvent('keydown',{code:c})),c),up=c=>ev(c=>dispatchEvent(new KeyboardEvent('keyup',{code:c})),c);
await key('KeyB');await ev(()=>run(.5));await s.snap('hv_fp');console.log('fired',await ev(()=>[G.arms.pd,G.arms.pdUse]));
if(!process.argv[2]){await ev(()=>run(17));console.log('empty',await ev(()=>[G.arms.pd,G.arms.pdR.toFixed(1)]));await ev(()=>run(5));console.log('reloaded',await ev(()=>G.arms.pd));await up('KeyB');
}
await ev(()=>{G.view='drone';window.vw=[2.6,.1,4.2];G.chase.update=cam=>{const h=G.player.mech.p.head.getWorldPosition(new THREE.Vector3()),[a,e,d]=vw,y=G.player.yaw+a;cam.position.set(h.x+Math.sin(y)*Math.cos(e)*d,h.y+Math.sin(e)*d,h.z+Math.cos(y)*Math.cos(e)*d);cam.up.set(0,1,0);cam.lookAt(h);cam.fov=42;cam.updateProjectionMatrix()};document.querySelectorAll('#hud,#radio').forEach(e=>e.style.opacity=0)});
for(const f of['arclight','nightjar','falcon','longshore','breakwater']){await ev(async f=>{G.player.setFrame(f);G.player.mech.root.traverse(o=>{if(o.isMesh)o.frustumCulled=false});await run(.1)},f);await s.snap('hv_'+f)}
await s.done()})()
