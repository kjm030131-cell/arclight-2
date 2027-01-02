// sheen.js : how matter answers light. The town and the ground are lit as matt surfaces; this adds the other half of a real material, the part that mirrors:
// a rough one for asphalt, paving and stone, a tight one for glass, with the sun's own shadow taken into account and a strength that grows at a flat angle.
(() => {
const G = window.G, S = G.sheen = {}, T = window.THREE;
/* gRo: roughness, gF0: what is mirrored head-on, gSun: how much of the sun's gleam this spot may show */
S.DEF = 'float gRo=.9,gF0=.04,gSun=0.;';
S.PARS = `
float sheenD(float a2,float nh){ float d=nh*nh*(a2-1.)+1.; return a2/(3.14159*d*d); }
vec3 sheen(vec3 n,vec3 v,vec3 l,vec3 col){ if(gSun<=0.) return vec3(0.); float nl=dot(n,l); if(nl<=0.) return vec3(0.); vec3 h=normalize(l+v); float nv=max(dot(n,v),.02), nh=max(dot(n,h),0.), vh=max(dot(v,h),0.), a=max(gRo*gRo,.006), a2=a*a;
  // pixels that hold many little slopes get a wider gleam, so that it does not sparkle while the camera moves
  vec3 dn=fwidth(n); a2=min(1.,a2+min(.18,.5*dot(dn,dn)));
  float g=.5/max(nl*sqrt(nv*nv*(1.-a2)+a2)+nv*sqrt(nl*nl*(1.-a2)+a2),1e-4), f=gF0+(1.-gF0)*pow(1.-vh,5.);
  return min(col*sheenD(a2,nh)*g*f*nl*gSun,vec3(9.)); }
// the open sky in a rough surface: next to nothing from above, a pale film towards the horizon
float skyFilm(float nv){ vec4 r=gRo*vec4(-1.,-.0275,-.572,.022)+vec4(1.,.0425,1.04,-.04); float a=min(r.x*r.x,exp2(-9.28*nv))*r.x+r.y; vec2 e=vec2(-1.04,1.04)*a+r.zw; return gF0*e.x+e.y; }
`;
const C = T.ShaderChunk.lights_lambert_pars_fragment, at = 'reflectedLight.directDiffuse += irradiance * BRDF_Lambert( material.diffuseColor );';
S.ok = C.includes(at);
/* into a shader made by the city: `def` goes before main, the values are set by the colour step */
S.fit = s => { if (!S.ok || !s.fragmentShader.includes('#include <lights_lambert_pars_fragment>')) return; s.fragmentShader = s.fragmentShader.replace('#include <lights_lambert_pars_fragment>', S.DEF + S.PARS + C.replace(at, at + '\n\treflectedLight.directDiffuse += sheen( geometryNormal, geometryViewDir, directLight.direction, directLight.color );')); };
})();
