// phone cockpit, display on: node tc.js
(async()=>{const s=await require('./shot.js')({vp:{width:844,height:390},touch:true});await s.p.evaluate(()=>{document.getElementById('go').click();G.mission.it=null;const P=G.player;P.boot=4;P.flex=9;P.lower=0;G.cockpit.hatch=1;G.hud.quiet();for(let i=0;i<150;i++)G.step(.02)});await s.snap('tc');await s.done()})()
