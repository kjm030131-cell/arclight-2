// the cockpit interior from the pilot's eyes: node cp.js [views: f forward, d down, l left console, r right console, u overhead, s start-up] [port|world]
(async()=>{const vs=(process.argv[2]||'f,d,l,r,u').split(',');const s=await require('./shot.js')({vp:{width:1280,height:720}});const run=(f,a)=>s.p.evaluate(f,a);
const A={dd:[.0,-1.15],bk:[2.3,-.25],kl:[.75,-.85],f:[0,0],d:[0,-.75],l:[.95,-.6],r:[-.95,-.6],u:[0,.85],sl:[1.1,0],sr:[-1.1,0]};
await run(t=>{document.querySelector('[value=port]').click();document.querySelector('[name=tod][value='+t+']').click();document.getElementById('go').click();G.mission.it=null;const P=G.player;P.boot=4;P.flex=9;P.lower=0;G.cockpit.hatch=1;G.cockpit.wt=99;G.cockpit.cal=2;P.pos.set(44,30,300);P.landed=false;for(let i=0;i<200;i++){P.inp.t_up=P.alt<30;G.step(.02)}G.hud.quiet();window.GL=P.glance},process.argv[3]||'day');
for(const v of vs){await run(([y,p])=>{const P=G.player;P.inp.look=!1;P.glance=(c,d)=>{P.hx=y;P.hy=p;P.inp.look=!!(y||p);GL(c,d)};for(let i=0;i<4;i++){P.inp.t_up=P.alt<30;G.step(.02)}},A[v]);await s.snap('cp_'+(process.argv[3]==='night'?'n':'')+v)}
console.log(await run(()=>{const R=G.renderer||G.R;let n=0,m=0;G.cockpit.scene.traverse(o=>{if(o.isMesh&&o.visible){m++;n+=(o.geometry.index?o.geometry.index.count:o.geometry.attributes.position.count)/3}});return 'cockpit meshes '+m+' tris '+Math.round(n)}));
await s.done()})()
