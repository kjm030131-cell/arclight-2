(async()=>{const s=await require('./shot.js')({vp:{width:1280,height:720}});await s.snap('m3');await s.done()})()
