// skin/<id>.jpg -> raw.json + raw.bin, every level of detail as stored, for tools/blender/mend.py
const fs=require('fs'),zlib=require('zlib'),vm=require('vm');const R=require('path').resolve(__dirname,'../..')+'/';const w={};const c={window:w,G:{},performance,console};w.G=c.G;vm.createContext(c);
vm.runInContext(fs.readFileSync(R+'skin/arclight.js','utf8'),c);vm.runInContext(fs.readFileSync(R+'js/unpack.js','utf8'),c);
const src=w.SKINS.arclight,D=c.G.unpack||w.G.unpack,f=fs.readFileSync(R+'skin/arclight.jpg');const b=new Uint8Array(zlib.gunzipSync(f.subarray(src.geo[0],src.geo[0]+src.geo[1])));let o=0;const out=[],bufs=[];
for(const p of src.parts)for(let k=0;k<p.l.length;k++){const[nv,ni,lv,li]=p.l[k],W=new Uint8Array(nv*16),I4=new Uint8Array(ni*4);D.decodeVertexBuffer(W,nv,16,b.subarray(o,o+lv));o+=lv;D.decodeIndexBuffer(I4,ni,4,b.subarray(o,o+li));o+=li;
bufs.push(Buffer.from(W),Buffer.from(I4));out.push({n:p.n,k,nv,ni,lo:p.lo,hi:p.hi,d:p.d});}
fs.writeFileSync('raw.bin',Buffer.concat(bufs));fs.writeFileSync('raw.json',JSON.stringify(out));const {parts,...m}=src;console.log(JSON.stringify(m).slice(0,900));for(const p of out)if(p.k==0)console.log(p.n,p.nv,p.ni/3,p.lo.map(x=>x.toFixed(2)).join(),p.hi.map(x=>x.toFixed(2)).join());
