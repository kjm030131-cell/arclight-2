// orbit views: node ob.js name x y z yaw pitch [alt] [mods]
(async()=>{const [,,...jobs]=process.argv;const s=await require('./shot.js')({vp:{width:1000,height:562},keep:1});
await s.p.evaluate(async()=>{const w=ms=>new Promise(r=>setTimeout(r,ms));document.querySelector('[name=op][value=sim]').click();document.getElementById('go').click();while(G.simu.hold)await w(50);await G.orbit.prepare();G.player.boot=4;G.player.flex=9;G.view='drone';});
for(const j of jobs){const [n,x,y,z,yaw,pit,alt,mods]=j.split(',');await s.p.evaluate(([x,y,z,yaw,pit,alt,mods])=>{const O=G.orbit,P=G.player,c=G.camera;O.enter(+x,+y,+z);if(alt)O.alt=+alt*1000;P.vel.set(0,0,0);P.landed=false;P.yaw=P.aimYaw=+yaw;P.pitch=0;P.aimPitch=+pit;for(const m of (mods||'').split('+'))if(m){O.fit(m.replace('!',''),true);if(m.includes('!'))O.open(O.mods.shield,1)}
P.place();P.pose(.1);P.mech.root.updateMatrixWorld();c.position.copy(P.pos).add(new THREE.Vector3(8,6,25).applyEuler(new THREE.Euler(P.aimPitch*.8,P.aimYaw,0,'YXZ')));c.rotation.set(P.aimPitch,P.aimYaw,0);c.updateMatrixWorld();G.world.update(.01,c);G.korea.stream();},[x,y,z,yaw,pit,alt,mods]);await s.snap(n);}
await s.done()})()
