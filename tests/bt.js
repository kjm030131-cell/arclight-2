// the start-up, filmed: node bt.js [day|night]   frames bt_<n>.jpg
(async()=>{const s=await require('./shot.js')({vp:{width:1280,height:720}});const run=(f,a)=>s.p.evaluate(f,a);
await run(t=>{document.querySelector('[value=port]').click();document.querySelector('[name=tod][value='+t+']').click();const b=document.getElementById('board');b.checked=false;b.onchange({target:b});document.getElementById('go').click();window.run_=t=>{for(let i=0;i<t/.02;i++)G.step(.02)};run_(1);G.hud.quiet()},process.argv[2]||'day');
const F=[['k',.45],['',.4],['',1.5],['k',.3],['',1.8],['k',.35],['',1.2],['',1.2],['',.55],['',.35],['',.5],['k',.8]];let n=0;for(const[k,t]of F){await run(([k,t])=>{if(k)G.mission.boot();run_(t);G.hud.quiet()},[k,t]);console.log(n,JSON.stringify(await run(()=>[G.player.boot,+G.cockpit.wt.toFixed(2),+G.cockpit.hatch.toFixed(2)])));if(!process.argv[3]||process.argv[3].split(',').includes(String(n)))await s.snap('bt_'+n);n++}
await s.done()})()
