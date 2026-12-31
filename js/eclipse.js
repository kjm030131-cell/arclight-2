// eclipse.js : the carrier Eclipse as shaped in Blender (tools/blender/eclipse.py). Corners carry baked shade and the number of their stuff;
// plates, seams, wear and lamps are worked out on the surface, so a hull half a kilometre long stays sharp from arm's length
(() => {
const T = window.THREE, G = window.G, K = G.korea, E = G.eclipse = { ok: false }, UN = 20; let M = null, M2 = null, opened = false;
E.u = { uEt: { value: 0 }, uEng: { value: 1 } };
const open = () => { if (!opened) { opened = true; G.vk.open(window.ECLIPSEPACK); window.ECLIPSEPACK = null; } };
const geo = n => { const d = G.vk.raw[n], N = d.p.length / 3, P = new Float32Array(N * 3), C = new Float32Array(N * 3), A = new Float32Array(N * 2); for (let i = 0; i < N; i++) { for (let k = 0; k < 3; k++) { P[i * 3 + k] = d.p[i * 3 + k] * UN / 1000; C[i * 3 + k] = (d.c[i * 4 + k] / 255) ** 2; } A[i * 2] = d.c[i * 4 + 3]; A[i * 2 + 1] = (d.n[i * 4 + 3] & 255) / 255; }
  const Q = new Float32Array(N * 3); for (let i = 0; i < N; i++) for (let k = 0; k < 3; k++) Q[i * 3 + k] = d.n[i * 4 + k] / 127; const g = new T.BufferGeometry(); g.setAttribute('position', new T.BufferAttribute(P, 3)); g.setAttribute('normal', new T.BufferAttribute(Q, 3)); g.setAttribute('color', new T.BufferAttribute(C, 3)); g.setAttribute('aE', new T.BufferAttribute(A, 2)); g.setIndex(new T.BufferAttribute(d.i, 1)); g.computeBoundingSphere(); g.computeBoundingBox(); delete G.vk.raw[n]; return g; };
const mat = E.mat = far => { if (far ? M2 : M) return far ? M2 : M; const m0 = new T.MeshStandardMaterial({ color: 0xffffff, vertexColors: true, metalness: 1, roughness: 1, envMapIntensity: 1.15 }); if (far) { M2 = m0; m0.defines.FAR = ''; } else M = m0;
  m0.onBeforeCompile = s => { Object.assign(s.uniforms, E.u, { uNoise: { value: G.noiseTex }, uWx: K.u.uWx });
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute vec2 aE; varying vec2 vE; varying vec3 vO,vNo;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvE=aE; vO=position; vNo=normal;');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>\nvarying vec2 vE; varying vec3 vO,vNo; uniform float uEt,uEng; uniform sampler2D uNoise; ${K.inner.WEAR} float eM,eR; vec3 eN,eG;
      float h2(vec2 p){ vec3 q=fract(vec3(p.xyx)*.1031); q+=dot(q,q.yzx+33.33); return fract((q.x+q.y)*q.z); }
      // rows of plates of uneven length: distance to the nearest seam, and the plate's own number
      vec3 plates(vec2 p,vec2 s){ float ry=p.y/s.y, rb=floor(ry/3.)*3., rf=ry-rb, k1=.55+.6*h2(vec2(rb,1.)), k2=k1+.7+.6*h2(vec2(rb,2.)), r=rb+step(k1,rf)+step(k2,rf), yd=min(min(rf,3.-rf),min(abs(rf-k1),abs(rf-k2)))*s.y, u=p.x/s.x*(.6+.8*h2(vec2(r,5.)))+h2(vec2(r,3.))*9., i=floor(u), f=fract(u); float cut=.3+.4*h2(vec2(i,r)); float a=step(cut,f); vec2 id=vec2(i*2.+a,r); float dx=min(min(f,1.-f),abs(f-cut))*s.x; return vec3(min(dx,yd),h2(id+.5),h2(id+7.5)); }`)
    .replace('#include <color_fragment>', `#include <color_fragment>
      { float m=floor(vE.x+.5); vec3 c=diffuseColor.rgb, n=abs(vNo); vec2 p=n.y>.72?vO.zx:n.x>n.z?vO.zy:vO.xy; float fw=max(fwidth(p.x),fwidth(p.y)), D=length(vViewPosition); eG=vec3(0.); eN=vec3(0.); eR=.5; eM=.1;
        float n1=texture2D(uNoise,p*.011).r, n2=texture2D(uNoise,p*.093).r, n3=texture2D(uNoise,p*.71).r; vec3 gr=wr(n.y>.72?3.:5.,n.y>.72?p/30.:vec2(p.x,-p.y)/26.,1.);
        if(m<1.5){ vec3 a=plates(p,vec2(27.,7.)), b=plates(p+41.,vec2(6.8,2.3)); float in_=step(.45,a.z); float w=.045+fw*.7, la=1.-smoothstep(w*.5,w*1.5,a.x), lb=(1.-smoothstep(.025,.025+fw*1.2,b.x))*in_*(1.-smoothstep(.12,.6,fw)); la*=min(1.,.09/(.045+fw*.5));
          float base=m<.5?1.:1.; c*=mix(.92,1.06,a.y)*mix(1.,mix(.95,1.05,b.y),in_); if(m<.5&&a.y>.9) c*=vec3(.66,.68,.72); // a few plates of another make
          c*=mix(vec3(1.),gr,.85)*(.90+.20*n1); float edge=smoothstep(.55,.72,n3+n2*.3)*(1.-smoothstep(.0,.28,a.x))*(1.-smoothstep(.05,.3,fw)); c=mix(c,vec3(.34,.35,.36),edge*(m<.5?.5:.16)); 
          float ht=step(.72,b.z)*in_; c*=1.-.10*ht; c*=1.-.46*la; c*=1.-.28*lb; eR=mix(m<.5?.50:.40,.72,n2*.7)+.12*(b.y-.5); eM=m<.5?.10:.22; eM=mix(eM,.8,edge*.6); eN=vec3(a.y-.5,a.z-.5,b.y-.5)*.022; }
        else if(m<2.5){ c*=.75+.5*n2; c*=mix(vec3(1.),gr,.6); eR=.34+.25*n3; eM=.82; }
        else if(m<3.5){ c*=.7+.6*n2; eR=.62; eM=.35; }
        else if(m>5.5&&m<6.5){ vec2 q=vO.zx; vec2 g=abs(fract(q/vec2(7.5,6.5))-.5)*vec2(7.5,6.5); float sd=min(3.75-g.x,3.25-g.y), l=(1.-smoothstep(.03,.05+fw,sd))*min(1.,.1/(.04+fw)); float tone=h2(floor(q/vec2(7.5,6.5))); vec3 rw=wr(0.,q/36.,.9); c*=(.84+.3*tone)*rw*(.86+.3*n1); c*=1.-.6*l; c*=.88+.24*n3*(1.-smoothstep(.05,.4,fw)); float sc=smoothstep(17.,6.,abs(vO.x))*smoothstep(-110.,-150.,vO.z); c*=1.-.45*sc*smoothstep(.35,.65,texture2D(uNoise,vec2(q.x*.004,q.y*.05)).r); eR=.78-.2*n2; eM=.05; }
        else if(m>6.5&&m<7.5){ c*=.8+.4*n2; eR=.36; eM=.7; }
        else if(m>8.5&&m<9.5){ c=mix(c,vec3(.13),smoothstep(.52,.74,n3*.6+n2*.5)*.75); eR=.7; eM=0.; }
        else if(m>3.5&&m<5.5){ eG=c*(m<4.5?2.1:2.6)*(.7+.5*n2); c*=.1; eR=.2; }
        else if(m>7.5&&m<8.5){ eG=vec3(.18,.62,1.6)*uEng*(1.4+.4*sin(uEt*9.+n2*6.)); c*=.3; }
        else if(m>12.5){ vec3 a=plates(p,vec2(15.,5.)); c*=mix(.86,1.08,a.y)*(.82+.36*n1)*mix(vec3(1.),gr,.6); c*=1.-.45*(1.-smoothstep(.03,.12+fw,a.x))*min(1.,.12/(.04+fw)); c=mix(c,vec3(.20,.19,.18),smoothstep(.58,.78,n3*.7+n2*.4)*.5); eR=.5+.2*n2; eM=.18; eN=vec3(a.y-.5,a.z-.5,0.)*.02; }
        else if(m>11.5){ vec3 b=n*n*n; b/=b.x+b.y+b.z; float r1=0.,h0=0.; vec2 q1=vO.zy,q2=vO.zx,q3=vO.xy; for(int i=0;i<4;i++){ float s=i==0?.0016:i==1?.0061:i==2?.027:.13, w=i==0?.36:i==1?.30:i==2?.22:.12; h0+=w*(texture2D(uNoise,q1*s).r*b.x+texture2D(uNoise,q2*s+.31).r*b.y+texture2D(uNoise,q3*s+.67).r*b.z); } r1=smoothstep(.30,.70,h0); c=mix(vec3(.105,.092,.082),vec3(.36,.325,.29),r1)*(.8+.4*n2); c=mix(c,vec3(.24,.15,.10),smoothstep(.55,.75,n1)*.4); eR=.96; eM=0.; eN=vec3(dFdx(h0),dFdy(h0),0.)*-min(3.,14./(1.+D*.06)); }
        else if(m>9.5&&m<10.5){ eG=c*(.35+5.*exp(-fract(uEt*.55)*7.)); c*=.1; } else if(m>10.5){ eG=c*2.4; c*=.1; }
        // the lamps of the bay fall on everything inside its mouth, and spill a little way out over the deck
        float bay=smoothstep(26.,24.,abs(vO.x))*step(12.,vO.y)*smoothstep(35.,33.,vO.y); 
#ifndef FAR
        if(uEng>.5){ float in2=bay*smoothstep(-118.,-100.,vO.z)*smoothstep(-39.,-42.,vO.z); eG+=c*vec3(1.,.94,.84)*in2*(.55+.75*vE.y); float sp=m>5.5&&m<6.5||m>8.5?smoothstep(-175.,-108.,vO.z)*smoothstep(48.,10.,abs(vO.x))*step(vO.z,-100.):0.; eG+=c*vec3(1.,.92,.80)*sp*sp*.9; }
#endif

        diffuseColor.rgb=c; }`)
    .replace('#include <roughnessmap_fragment>', 'float roughnessFactor=clamp(eR,.08,1.);').replace('#include <metalnessmap_fragment>', 'float metalnessFactor=clamp(eM,0.,1.);').replace('#include <normal_fragment_maps>', '#include <normal_fragment_maps>\nnormal=normalize(normal+eN);')
    .replace('#include <emissivemap_fragment>', 'totalEmissiveRadiance+=eG;').replace('#include <aomap_fragment>', 'reflectedLight.indirectDiffuse*=vE.y*vE.y; reflectedLight.indirectSpecular*=vE.y*vE.y; reflectedLight.directDiffuse*=.55+.45*vE.y; reflectedLight.directSpecular*=.4+.6*vE.y;'); }; m0.customProgramCacheKey = () => far ? 'eclipse2' : 'eclipse'; return m0; };
E.piece = (n, far) => { far || open(); const m = new T.Mesh(geo(n), mat(far)); m.name = n; m.castShadow = m.receiveShadow = true; return m; };
E.has = () => !!window.ECLIPSEPACK || opened;
E.build = () => { const g = new T.Group(); for (const n of ['bow', 'house', 'hull', 'spine', 'flank', 'keel', 'aft']) g.add(E.piece(n)); E.ok = true; return g; };
/* what can be walked on or run into: x, y (middle), z, width, height, length in metres */
E.boxes = [[0, -1.45, -202, 84, 27.1, 324], [31, 28, -64, 13, 32, 104], [-31, 28, -64, 13, 32, 104], [0, 39.5, -64, 76, 11.6, 104], [0, 28, -26, 50, 32, 28], [0, 58, -22, 32, 28, 72], [0, -3, 83, 104, 66, 246], [0, 33, 78, 26, 7, 176], [60.5, -1.5, 14, 27, 25, 80], [-60.5, -1.5, 14, 27, 25, 80], [60, -1.5, 123, 26, 24, 54], [-60, -1.5, 123, 26, 24, 54], [0, 0, 230, 62, 44, 50], [0, -43, 45, 10, 24, 150]];
})();
