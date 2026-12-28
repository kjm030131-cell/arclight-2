// the hand leaving the stick for a switch and for a knob. node rch.js
(async()=>{const s=await require('./shot.js')({vp:{width:1280,height:720}});const run=(f,a)=>s.p.evaluate(f,a);
await run(()=>{document.querySelector('[value=port]').click();document.getElementById('go').click();G.mission.it=null;const P=G.player;P.boot=4;P.flex=9;P.lower=0;G.cockpit.hatch=1;G.cockpit.wt=99;G.cockpit.cal=2;P.pos.set(44,30,300);P.landed=false;for(let i=0;i<120;i++){P.inp.t_up=P.alt<30;G.step(.02)}G.hud.quiet();window.GL=P.glance;P.glance=(c,d)=>{P.hx=.75;P.hy=-.75;P.inp.look=true;GL(c,d)};for(let i=0;i<4;i++)G.step(.02)});
const go=(p,i,n)=>run(([p,i,n])=>{const o=G.desk.panels[p].it[i],v=new THREE.Vector3(o.x,o.y,.014).applyMatrix4(o.p.g.matrix);for(let q=0;q<60;q++)G.step(.02);G.pilot.tap(v.x>0?0:1,v.x,v.y,v.z);for(let q=0;q<n;q++)G.step(.016)},[p,i,n]);
const quick=s.snap;
await go(1,0,17);await quick('rc_2');await s.done()})()
