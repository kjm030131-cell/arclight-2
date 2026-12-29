// boarding: node bd.js frame tod t0,t1,... prefix
(async()=>{const [,,fr='nightjar',tod='day',ts='-4.4,-2.8,-1.5,-.4,2.8,5.5,8.7,9.6,11.4',pre='b']=process.argv;const s=await require('./shot.js')({vp:{width:1600,height:900},board:1});
await s.p.evaluate(([f,t])=>{document.querySelector(`[data-frame=${f}]`).click();document.querySelector(`[value=${t}]`).click();document.getElementById('go').click()},[fr,tod]);let t=-5.4,n=0;for(const x of ts.split(',').map(Number)){const st=await s.p.evaluate(k=>{for(let i=0;i<k;i++)G.step(.02);return G.state},Math.round((x-t)/.02));t=x;console.log(x,st);
await s.p.evaluate(()=>{for(let i=0;i<8;i++)G.render(.02)});await s.p.screenshot({path:`/tmp/${pre}${n++}.jpg`,type:'jpeg',quality:85})}await s.done()})()
