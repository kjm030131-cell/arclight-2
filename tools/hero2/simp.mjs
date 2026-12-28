import {MeshoptSimplifier as S} from 'meshoptimizer';import fs from 'fs';import zlib from 'zlib';await S.ready;
const {meta,parts}=JSON.parse(fs.readFileSync('parts.json')),b=fs.readFileSync('parts.bin'),A=b.buffer.slice(b.byteOffset,b.byteOffset+b.length);let o=0;const bufs=[],H=[];const tot=[0,0,0];
const share=[.17,.028,.008];
for(const p of parts){const n=p.v,P=new Float32Array(A,o,n*3);o+=n*12;const N=new Float32Array(A,o,n*3);o+=n*12;const U=new Float32Array(A,o,n*2);o+=n*8;const F=new Uint32Array(A,o,p.f*3);o+=p.f*12;
 const at=new Float32Array(n*5);for(let i=0;i<n;i++){at.set(N.subarray(i*3,i*3+3),i*5);at.set(U.subarray(i*2,i*2+2),i*5+3)}
 let lo=[9,9,9],hi=[-9,-9,-9];for(let i=0;i<n;i++)for(let c=0;c<3;c++){lo[c]=Math.min(lo[c],P[i*3+c]);hi[c]=Math.max(hi[c],P[i*3+c])}
 const big=p.n==='head'?1.6:1,h={n:p.n,lo:lo.map(v=>+v.toFixed(4)),hi:hi.map(v=>+v.toFixed(4)),l:[]};
 share.forEach((q,k)=>{const [ix]=S.simplifyWithAttributes(F,P,3,at,5,k?[.15,.15,.15,.6,.6]:[.4,.4,.4,1,1],null,(p.f*q*(k<2?big:1)|0)*3,.2,k?['Prune']:[]);const [re,un]=S.compactMesh(ix);const nv=un;
  const q3=new Uint16Array(nv*3),nq=new Int8Array(nv*3),uq=new Uint16Array(nv*2);for(let i=0;i<n;i++){const j=re[i];if(j===0xffffffff)continue;for(let c=0;c<3;c++){q3[j*3+c]=Math.round((P[i*3+c]-lo[c])/(hi[c]-lo[c])*65535);nq[j*3+c]=Math.round(N[i*3+c]*127)}for(let c=0;c<2;c++)uq[j*2+c]=Math.round(Math.min(1,Math.max(0,U[i*2+c]))*65535)}
  // planar bytes pack better
  bufs.push(Buffer.from(q3.buffer),Buffer.from(uq.buffer),Buffer.from(new Uint16Array(ix).buffer),Buffer.from(nq.buffer));if(nv>65535)throw 1;h.l.push([nv,ix.length]);tot[k]+=ix.length/3});H.push(h)}
const raw=Buffer.concat(bufs),gz=zlib.gzipSync(raw,{level:9});console.log(tot,raw.length,gz.length);
for(const k in meta)if(typeof meta[k]==='number')meta[k]=+meta[k].toFixed(3);
fs.writeFileSync(process.argv[2],`// made by tools/hero/pack.py : ARCLIGHT armour, cut into rig parts\n(window.SKINS ||= {}).arclight = ${JSON.stringify({...meta,parts:H})};window.SKINS.arclight.data="${gz.toString('base64')}";\n`);
