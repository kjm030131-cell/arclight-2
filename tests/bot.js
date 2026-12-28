(async()=>{const s=await require('./shot.js')({vp:{width:320,height:180}});const r=await s.p.evaluate(async d=>{
 const [dd,fr,op]=d;document.querySelector(`[value=${dd}]`).checked=true;document.querySelector(`[data-frame=${fr}]`).click();document.querySelector(`[value=${op}]`).checked=true;document.getElementById('go').click();const P=G.player,I=P.inp,log=[],D0=e=>e.pos.distanceTo(P.pos);if(d[3])document.querySelector(`[data-opt=${d[3]}]`).click();let st=-1,t=0,ph=0,falls=0,f0=false,nan=0,maxE=0;const st0=setTimeout;window.setTimeout=(f,ms)=>st0(f,Math.min(ms||0,ms/60));const T0=Date.now();
 while(G.state==='play'&&t<900&&Date.now()-T0<75000){t+=.02;if(P.boot<4)G.mission.boot();
  if(st!==G.mission.stage){st=G.mission.stage;log.push([st,Math.round(t),Object.values(P.hp).map(Math.round).join('/')])}
  const E=G.enemies.slice().sort((a,b)=>a.pos.distanceTo(P.pos)-b.pos.distanceTo(P.pos))[0],c=t%16;I.tx=I.tz=0;
  if(!E){I.tz=1;I.t_up=c>7&&c<9;I.t_down=c>9;I.t_boost=c<6}
  else{const g=P.lead||E.pos,q=g.clone().sub(G.camera.position),y=G.yawTo(q.x,q.z),p=Math.atan2(q.y,Math.hypot(q.x,q.z));P.look(-G.wrap(y-P.aimYaw)*.12,(P.aimPitch-p)*.12);const D=q.length();const far=P.F.id==='breakwater'?70:240,nr=P.F.id==='breakwater'?0:90;I.tz=D>far?1:D<nr?-1:0;I.tx=Math.sin(t*.8);
   I.t_up=c<11&&P.pos.y<70;I.t_down=c>11;I.t_boost=P.prop>50&&Math.sin(t)>.5;if(E.kind==='mang'&&D<(P.F.id==='breakwater'?110:24)&&t%3<.02)I.melee=true}
  
  if(E&&P.F.under&&t%2<.02)I.under=true;if(E&&D0(E)<220&&t%3<.02)I.opt=true;I.t_fire=!!E;ph+=.02;I.t_paint=ph%6<1.4&&!!E;if(G.combat.nearest<120){I.flare=true;I.dash=true}
  G.step(.02);if(!isFinite(P.pos.x+P.pos.y+P.pos.z))nan++;for(const e of G.enemies)if(!isFinite(e.pos.x+e.pos.y+e.pos.z))nan++;if(Math.floor(t/.02)%400===0)await new Promise(r=>st0(r));}
 return {log,t:Math.round(t),state:G.state,title:document.getElementById('rTitle').textContent,rank:document.getElementById('rRank').textContent,rows:document.getElementById('rRows').innerText.replace(/\n+/g,' '),falls,nan,left:G.enemies.map(e=>[e.kind,Math.round(e.hp),e.pos.toArray().map(Math.round)]),pos:P.pos.toArray().map(Math.round),ms:Date.now()-T0}},[process.argv[2]||'normal',process.argv[3]||'falcon',process.argv[4]||'port']);console.log(process.argv.slice(2).join(' '),JSON.stringify(r));await s.done()})()
