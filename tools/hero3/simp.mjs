import {pack,bind} from './kit.mjs';import fs from 'fs';const D=process.argv[2],{meta,parts}=JSON.parse(fs.readFileSync(D+'/parts.json'));
for(const p of parts){const b=p.n==='head'?1.4:1;p.l=[[p.f*.5*b,.004,0],[p.f*.17*b,.01,26],[p.f*.035,.05,90],[p.f*.009,.2,260]]}
const r=pack(D+'/parts',parts);for(const k in meta)if(typeof meta[k]==='number')meta[k]=+meta[k].toFixed(3);
const pics=JSON.parse(fs.readFileSync('/tmp/arclight.pics.json')),f=bind(r.gz,'/tmp/arclight.roll',process.argv[3].replace(/js$/,'jpg'));
fs.writeFileSync(process.argv[3],`// made by tools/hero2/pack.py : ARCLIGHT armour, cut into rig parts\n(window.SKINS ||= {}).arclight = ${JSON.stringify({...meta,...f,pics,parts:r.parts})};\n`);
