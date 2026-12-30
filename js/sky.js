// sky.js : cloud with body. A dome of cumulus is marched through a little at a time into a picture of the sky, light and shade included,
// and the sky shows the last finished picture moving over into the next. One small tile a frame, so it costs next to nothing
(() => {
const T = window.THREE, G = window.G, W = G.world, U = W.u, N = 1280, TI = 8, Z = G.clouds = { n: 0, on: true };
let A = null, B = null, C = null, k = 0, cam, sc, mat, key = '';
const FS = `precision highp float; varying vec2 vU; uniform sampler2D uNoise; uniform float uT,uDay,uSq; uniform vec3 uSunD,uSunC,uZen,uHor,uHorB;
 const float Y0=1150.,Y1=3100.; float tx(vec2 p){ return texture2D(uNoise,p).r; }
 float bil(vec2 p){ return 1.-abs(tx(p)*2.2-1.1); }
 float dens(vec3 p,bool fine){ float f=(p.y-Y0)/(Y1-Y0); if(f<0.||f>1.) return 0.; vec2 q=p.xz+uT*vec2(9.,4.); float c=tx(q*.0000470)*.58+tx(q*.0001400+.31)*.42; float lo=mix(.535,.20,uSq); float cov=smoothstep(lo,lo+.15,c); if(cov<=.004) return 0.; float top=.10+.90*cov*(.35+.85*tx(q*.00009+.6));
   vec2 s=vec2(p.y*1.35,p.y*-1.05); float e=bil((q+s)*.00052)*.42+bil((p.zx*vec2(1.,-1.)-s*1.7+uT*13.)*.00131)*.36; if(fine) e+=bil((q-s.yx*2.3)*.0041)*.22; else e+=.10; float edge=min(cov*1.5,(top-f)*3.2); edge=min(edge,1.); return clamp((edge-(1.-e)*mix(.55,.95,f)+.02)*1.5,0.,1.)*smoothstep(0.,.05,f); }
 float hg(float c,float g){ float g2=g*g; return (1.-g2)/pow(1.+g2-2.*g*c,1.5)*.0796; }
 void main(){ vec2 p=vU*2.-1.; float r2=dot(p,p); if(r2>1.08){ gl_FragColor=vec4(0.,0.,0.,1.); return; } r2=min(r2,.9992); float h=(1.-r2)/(1.+r2); vec3 d=normalize(vec3(p.x*(1.+h),max(h,.010),p.y*(1.+h)));
   // the layer bends down with the ground, so it closes at the horizon instead of running out for ever
   float R=2.2e5, b=R*d.y, t0=-b+sqrt(b*b+2.*R*Y0+Y0*Y0), t1=-b+sqrt(b*b+2.*R*Y1+Y1*Y1); t1=min(t1,t0+7000.); float n=128., st=(t1-t0)/n, j=fract(52.98*fract(dot(gl_FragCoord.xy,vec2(.0671,.00584)))), T1=1.; vec3 c=vec3(0.); float mu=dot(d,uSunD), ph=mix(hg(mu,.72),hg(mu,-.18),.42)*2.6+.16, wd=0., ws=0.;
   vec3 sun=uSunC*.62, amb=mix(uHorB,uZen,.55)*.82+uSunC*.030, hz=mix(uHorB,uHor,pow(clamp(dot(normalize(d.xz+1e-4),normalize(uSunD.xz))*.5+.5,0.,1.),1.6));
   for(int i=0;i<128;i++){ float t=t0+(float(i)+.38+.24*j)*st; vec3 q=d*t; q.y+=dot(q.xz,q.xz)/(2.*R); float de=dens(q,true); if(de<.004) continue; float sh=0., ls=55.; vec3 l=q; for(int m=0;m<5;m++){ l+=uSunD*ls; sh+=dens(l,m<2)*ls; ls*=1.7; } float od=sh*.0060, f=clamp((q.y-Y0)/(Y1-Y0),0.,1.); float li=max(exp(-od),.42*exp(-od*.28))*(1.-.55*exp(-de*7.)); vec3 s=sun*li*ph*(1.-.85*uSq)+amb*(.34+.80*f); float a=1.-exp(-de*st*.019); c+=T1*a*s; wd+=T1*a*t; ws+=T1*a; T1*=1.-a; if(T1<.02) break; }
   float al=1.-T1; if(ws>0.){ float dist=wd/ws, fo=1.-exp(-dist/26000.); c=mix(c,hz*al,fo*.92); } al*=smoothstep(.012,.05,h); c*=smoothstep(.012,.05,h); gl_FragColor=vec4(c,1.-al); }`;
Z.step = R => { const day = U.uDay.value > 0 && Z.on && !(G.orbit?.on); if (!day || !U.uNoise.value) { U.uCk.value = 0; key = ''; return; }
  if (!A) { const o = { type: T.HalfFloatType, depthBuffer: false, generateMipmaps: false }; A = new T.WebGLRenderTarget(N, N, o); B = A.clone(); C = A.clone(); mat = new T.ShaderMaterial({ depthTest: false, depthWrite: false, uniforms: { uNoise: U.uNoise, uT: { value: 0 }, uDay: U.uDay, uSq: U.uSq, uSunD: U.uSunD, uSunC: U.uSunC, uZen: U.uZen, uHor: U.uHor, uHorB: U.uHorB }, vertexShader: 'varying vec2 vU;void main(){vU=uv;gl_Position=vec4(position.xy,0.,1.);}', fragmentShader: FS }); sc = new T.Scene(); const q = new T.Mesh(new T.PlaneGeometry(2, 2), mat); q.frustumCulled = false; sc.add(q); cam = new T.Camera(); }
  const k2 = W.tod; const tiles = f => { const ac = R.autoClear, sh = R.shadowMap.autoUpdate; R.autoClear = false; R.shadowMap.autoUpdate = false; const n = N / TI; if (f) { C.scissorTest = false; } else { C.scissorTest = true; C.scissor.set(k % TI * n, (k / TI | 0) * n, n, n); } R.setRenderTarget(C); R.render(sc, cam); R.setRenderTarget(null); R.autoClear = ac; R.shadowMap.autoUpdate = sh; }, turn = () => { const a = A; A = B; B = C; C = a; U.uCA.value = A.texture; U.uCB.value = B.texture; };
  if (key !== k2) { key = k2; k = 0; for (let i = 0; i < 2; i++) { mat.uniforms.uT.value = (U.uTime.value % 6000) - 64 / 60 * (1 - i); tiles(true); turn(); } U.uCk.value = 1; mat.uniforms.uT.value = U.uTime.value % 6000 + 1; }
  tiles(false); k++; U.uCm.value = k / (TI * TI); if (k >= TI * TI) { k = 0; turn(); U.uCm.value = 0; mat.uniforms.uT.value = U.uTime.value % 6000 + 1; Z.n++; } };
})();
