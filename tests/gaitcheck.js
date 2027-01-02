// the walk at every speed must be a number: a machine standing almost still used to vanish
(()=>{const bad=[];for(const id of Object.keys(G.motions))for(let h=0;h<80;h+=.01)for(const r of [0,.5,1]){const v=G.models.gait(h,r,{M:G.motions[id]});if(!isFinite(v)||v>60)bad.push([id,h.toFixed(2),r,v])}return bad.length?bad.slice(0,20):'gait ok'})()
