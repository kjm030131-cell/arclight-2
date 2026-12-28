// avionics in a fight: node av.js -> a0..a4
(async()=>{const s=await require('./shot.js')({vp:{width:1920,height:1080}});const run=(f,a)=>s.p.evaluate(f,a);
await run(()=>{document.querySelector('[data-frame=nightjar]').click();document.querySelector('[value=port]').click();document.getElementById('go').click();G.mission.it=null;const P=G.player;P.boot=4;P.flex=9;P.lower=0;G.cockpit.hatch=1;P.pos.set(44,30,300);P.landed=false;P.hurt=()=>{};for(let i=0;i<130;i++){P.inp.t_up=P.alt<30;G.step(.02)}const V=THREE.Vector3;G.combat.spawn('mang',new V(48,40,190));G.combat.spawn('wisp',new V(-30,60,120));G.combat.spawn('mang',new V(140,40,60));for(let i=0;i<60;i++){P.inp.t_up=P.alt<30;const t=G.enemies[0];if(t){const d=t.mid().sub(G.camera.position);P.aimYaw=G.yawTo(d.x,d.z);P.aimPitch=Math.atan2(d.y,Math.hypot(d.x,d.z))}G.step(.02);if(i%6==0)G.av.shoot(G.renderer)}G.hud.quiet()});await s.snap('a0');
await run(()=>{const P=G.player;P.hp.armR=0;P.hp.leg*=.4;P.heat=84;P.prop=15;G.av.page('L');G.av.page('R');G.av.power(1);G.av.power(1);for(let i=0;i<12;i++)G.step(.02)});await s.snap('a1');
await run(()=>{G.av.page('L');const P=G.player;for(let i=0;i<8;i++)G.step(.02);window.LK=(x,y)=>{const o=P.glance;P.glance=(c,d)=>{P.hx=x;P.hy=y;P.inp.look=true;o(c,d)};for(let i=0;i<3;i++)G.step(.02);P.glance=o};LK(0,-.8)});await s.snap('a2');
await run(()=>LK(-.9,-.75));await s.snap('a3');
console.log(await run(()=>JSON.stringify({said:G.av.said,f:G.av.faults,pw:G.player.pw})));
await s.done()})()
