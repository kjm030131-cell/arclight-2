// orbital sniping and the deck gun. node lan.js snipe|deck
(async()=>{const s=await require('./shot.js')({vp:{width:1280,height:720}});const run=(f,a)=>s.p.evaluate(f,a),v=process.argv[2]||'snipe';
await run(()=>{localStorage.setItem('im-saga',JSON.stringify({done:['m1','m2'],base:'eclipse',boost:false,shield:false,track:null,seen:[],bases:['인천국제공항','eclipse'],forts:[],con:[]}));document.querySelector('[value=world]').click();document.getElementById('go').click()});
await s.p.waitForFunction(()=>G.orbit.on&&!G.simu.hold,null,{timeout:90000});
await run(()=>{const P=G.player,K=G.cockpit;P.boot=4;P.flex=9;K.hatch=1;K.wt=99;K.cal=2;for(let i=0;i<30;i++)G.step(.02)});
if(v==='snipe'){const f=await run(()=>{const f=G.saga.FORTS.find(f=>!f.sp);window.F=f;return{n:f.n,can:G.lance.can(f),k:f.k}});console.log(JSON.stringify(f));
 await run(()=>{G.lance.snipe(F)});await s.p.waitForFunction(()=>G.lance.on||(!G.lance.busy),null,{timeout:40000});
 await run(()=>{for(let i=0;i<40;i++)G.step(.02)});await s.snap('lan1');
 await run(()=>{const s=G.lance.on;s.zoom();for(let i=0;i<40;i++)G.step(.02)});await s.snap('lan2');
 for(let n=0;n<6;n++){const o=await run(()=>{const s=G.lance.on;if(!s||s.st)return 0;const q=s.T.find(q=>q.alive);if(!q)return 0;const lay=()=>{const w=q.w!==undefined?q.w:q.sp||0,a=q.a+(q.rad?Math.abs(w)/q.rad*Math.sign(w)*1.72:0),p=q.rad?{x:Math.sin(a)*q.rad,y:q.p.y,z:Math.cos(a)*q.rad}:q.p,y=q.p.y+(q.move==='fly'?0:5);const dx=p.x-s.drift.x-s.eye.x,dy=y-s.eye.y,dz=p.z-s.drift.z-s.eye.z;s.y=Math.atan2(-dx,-dz);while(s.y-s.yc>3.2)s.y-=6.2832;while(s.y-s.yc<-3.2)s.y+=6.2832;s.p=Math.atan2(dy,Math.hypot(dx,dz))};for(let i=0;i<90;i++){lay();G.step(.02)}lay();s.trig=true;G.step(.02);s.trig=false;for(let i=0;i<87;i++)G.step(.02);return s.kills+'/'+s.T.length+' '+q.kind});console.log(o);if(n<2)await s.snap(`lan${n+3}`);}
 await run(()=>{for(let i=0;i<200&&G.lance.on;i++)G.step(.02);if(G.lance.on)G.lance.on.leave();for(let i=0;i<20;i++)G.step(.02)});await s.snap('lan5');
 console.log(JSON.stringify(await run(()=>({last:G.lance.last,orbit:G.orbit.on,on:!!G.lance.on,busy:G.simu.busy(),pos:G.player.pos.toArray().map(n=>+n.toFixed(1)),soft:G.saga.data().soft,view:G.view}))));
}else{await run(()=>{G.lance.deck();for(let i=0;i<30;i++)G.step(.02)});await s.snap('lan1');
 for(let k=0;k<4;k++){await run(k=>{const s=G.lance.on;for(let i=0;i<(k?420:260)&&G.lance.on;i++){const q=s.T.filter(q=>q.alive).sort((a,b)=>a.p.distanceTo(s.eye)-b.p.distanceTo(s.eye))[0];if(q){const d=q.p.distanceTo(s.eye),t=d/1150,x=q.p.x+q.v.x*t-s.eye.x,y=q.p.y+q.v.y*t-s.eye.y,z=q.p.z+q.v.z*t-s.eye.z;s.y=Math.atan2(-x,-z);s.p=Math.atan2(y,Math.hypot(x,z));s.trig=d<900}else s.trig=false;G.step(.02)}},k);await s.snap(`lan${k+2}`)}
 console.log(JSON.stringify(await run(()=>{const s=G.lance.on;return s?{wave:s.wave,k:s.kills,hp:s.hp}:G.lance.last})));}
await s.done();process.exit(0)})();
