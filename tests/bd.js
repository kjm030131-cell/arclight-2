// boarding: node bd.js frame tod t0,t1,... prefix
(async()=>{const [,,fr='nightjar',tod='day',ts='0.6,2.5,4.4,5.3,6.9,8.2,9.2,10.4,12',pre='b']=process.argv;const s=await require('./shot.js')({vp:{width:1600,height:900},board:1});
await s.p.evaluate(([f,t])=>{document.querySelector(`[data-frame=${f}]`).click();document.querySelector(`[value=${t}]`).click();document.getElementById('go').click()},[fr,tod]);let t=0,n=0;for(const x of ts.split(',').map(Number)){const st=await s.p.evaluate(k=>{for(let i=0;i<k;i++)G.step(.02);return G.state},Math.round((x-t)/.02));t=x;console.log(x,st);
await s.p.evaluate(()=>{for(let i=0;i<8;i++)G.render(.02)});await s.p.screenshot({path:`/tmp/${pre}${n++}.jpg`,type:'jpeg',quality:85})}await s.done()})()
