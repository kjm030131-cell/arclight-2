// climb to space and the fall back, both views. node aero.js up|down <tag> t1,t2,...
(async()=>{const [,,job,tag,ts,vs]=process.argv,s=await require('./shot.js')({vp:{width:1280,height:720},keep:1}),T=ts.split(',').map(Number),V=(vs||'drone,cockpit').split(',');
await s.p.evaluate(async job=>{localStorage.setItem('im-saga',JSON.stringify({done:['m1','m2'],seen:[1],n0:1}));window.w=ms=>new Promise(r=>setTimeout(r,ms));document.querySelector('[name=op][value=world]').click();document.getElementById('go').click();while(G.simu.hold)await w(50);
window.nan=0;window.run=async(t,stop)=>{for(let i=0;i<t/.02;i++){G.step(.02);const P=G.player;if(!isFinite(P.pos.x+P.pos.y+P.pos.z))nan++;if(i%25==0)await w(1);if(stop&&stop())break;}};
const P=G.player,O=G.orbit;P.boot=4;P.flex=9;P.lower=0;P.landed=false;const D=G.saga.data();D.boost=D.shield=true;
if(job==='down'){await O.prepare();O.enter(4000,900,-9000);await run(.3);}else{P.pos.y+=700;O.fit('boost',true);await run(.3);P.vel.set(0,0,0);}
G.saga.near=null;G.saga.ask();},job);
let t=0;for(const u of T){const r=await s.p.evaluate(async([d])=>{G.view='drone';await run(d);return JSON.stringify({q:G.saga.seq&&{k:G.saga.seq.k,t:+G.saga.seq.t.toFixed(1),st:G.saga.seq.st,heat:G.saga.seq.heat},y:G.player.pos.y|0,alt:G.orbit.alt|0,on:G.orbit.on,v:G.player.vel.length()|0,hp:G.player.hp,nan})},[u-t]);t=u;console.log(u,r);for(const v of (process.env['V'+u]||V.join()).split(',')){await s.p.evaluate(async v=>{G.view=v;await run(.06)},v);await s.snap(`ae_${tag}_${u}_${v[0]}`);}}
await s.done()})()
