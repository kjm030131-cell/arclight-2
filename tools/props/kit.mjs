// thins every part to its steps of detail and packs it the way js/skin.js reads (meshopt vertex and index streams, then gzip)
import {MeshoptSimplifier as S} from 'meshoptimizer';import {MeshoptEncoder as E} from 'meshoptimizer';import fs from 'fs';import zlib from 'zlib';await S.ready;await E.ready;
// parts: [{n, v, f, l:[[triangles, error, distance], ...]}], floats in <base>.bin
export function pack(base,parts,{lock=true}={}){const b=fs.readFileSync(base+'.bin'),A=b.buffer.slice(b.byteOffset,b.byteOffset+b.length);let o=0;const bufs=[],H=[],sum=[],take=(C,n)=>{const a=new C(A,o,n);o+=n*4;return a};
for(const p of parts){const n=p.v,P=take(Float32Array,n*3),N=take(Float32Array,n*3),U=take(Float32Array,n*2),F=take(Uint32Array,p.f*3),at=new Float32Array(n*5);for(let i=0;i<n;i++){at.set(N.subarray(i*3,i*3+3),i*5);at.set(U.subarray(i*2,i*2+2),i*5+3)}
 const lo=[1e9,1e9,1e9],hi=[-1e9,-1e9,-1e9];for(let i=0;i<n;i++)for(let c=0;c<3;c++){lo[c]=Math.min(lo[c],P[i*3+c]);hi[c]=Math.max(hi[c],P[i*3+c])}
 const h={n:p.n,lo:lo.map(v=>+v.toFixed(5)),hi:hi.map(v=>+v.toFixed(5)),d:p.l.map(x=>x[2]),l:[]};let src=F,line=p.n+' '+p.f;
 p.l.forEach(([want,err],k)=>{let ix=src;if(src.length>want*3){const w=k?[.1,.1,.1,.6,.6]:[.3,.3,.3,1,1];ix=S.simplifyWithAttributes(src,P,3,at,5,w,null,Math.floor(want)*3,err,p.perm?(k?['Prune','Permissive']:['Permissive']):k?['Prune']:lock?['LockBorder']:[])[0]}
  ix=new Uint32Array(ix);const [re,nv]=E.reorderMesh(ix,true,true),B=new ArrayBuffer(nv*16),q=new Uint16Array(B),s=new Int16Array(B);
  for(let i=0;i<n;i++){const j=re[i];if(j===0xffffffff)continue;for(let c=0;c<3;c++)q[j*8+c]=Math.round((P[i*3+c]-lo[c])/Math.max(hi[c]-lo[c],1e-9)*65535);for(let c=0;c<2;c++)q[j*8+3+c]=Math.round(Math.min(1,Math.max(0,U[i*2+c]))*65535);
   let x=N[i*3],y=N[i*3+1],z=N[i*3+2],m=Math.hypot(x,y,z)||1;x/=m;y/=m;z/=m;for(const [c,v] of [x,y,z].entries())s[j*8+5+c]=Math.round(v*1023)} // ten bits a side is past what the eye sees
  const v=E.encodeVertexBuffer(new Uint8Array(B),nv,16),t=E.encodeIndexBuffer(new Uint8Array(ix.buffer,ix.byteOffset,ix.byteLength),ix.length,4);bufs.push(Buffer.from(v),Buffer.from(t));h.l.push([nv,ix.length,v.length,t.length]);sum[k]=(sum[k]||0)+ix.length/3;line+=' > '+ix.length/3});console.log(line);H.push(h)}
 const raw=Buffer.concat(bufs),gz=zlib.gzipSync(raw,{level:9});console.log('steps',sum.join(' '),'bytes',raw.length,gz.length);return{parts:H,gz}}
// one file for a pack: a small picture (so that it is served as one), the shapes, then every texture
export function bind(gz,roll,out){const t=fs.readFileSync(new URL('./tiny.jpg',import.meta.url));fs.writeFileSync(out,Buffer.concat([t,gz,fs.readFileSync(roll)]));return{geo:[t.length,gz.length],base:t.length+gz.length}}
