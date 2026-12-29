// node simp.mjs <base of .bin and .json> <out.js> <pack> [extra fields]
import {pack,bind} from './kit.mjs';import fs from 'fs';const [,,B,O,id,m]=process.argv,parts=JSON.parse(fs.readFileSync(B+'.json')),r=pack(B,parts);r.parts.forEach((h,i)=>h.t=parts[i].t);const f=bind(r.gz,`/tmp/${id}.roll`,O.replace(/js$/,'jpg'));
fs.writeFileSync(O,`// made by tools/cockpit/fit.py : the sculpted parts of the cockpit\n(window.SKINS ||= {})["${id}"] = ${JSON.stringify({...JSON.parse(m||'{}'),pbr:1,...f,parts:r.parts})};\n`);
