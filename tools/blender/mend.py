"""mend.py : the torn ends of a sculpted machine made good. Where a sculpt was cut into rig parts the cut ran along its triangles and left teeth.
Every open end gets a smooth line laid just inside the teeth, is trimmed to it, and the plate gets its thickness back: an edge, and a wall or a collar that goes on inside.
  python mend.py raw out colour.png orm.png   (raw.json + raw.bin from tools/hero2/open.cjs; every level of detail is trimmed along the same line)"""
import sys,json,numpy as np
from PIL import Image
import heapq
a=[x for x in sys.argv[1:] if x!='--'];pre,out,pic,orm=a[:4]
# part, where the torn end lies (heights), which way the metal goes on from it, thickness, inner wall: (length, inset), window and softness of the line in degrees
JOBS=[]
for s in 'LR':
  JOBS+=[('uarm'+s,(-2.26,-1.75),'up',.04,(-.05,.01),0,8),
         ('farm'+s,(-2.53,-1.86),'up',.04,(-.08,.01),0,8,None,0,.22),
         ('farm'+s,(-.40,.29),'down',.04,(-.05,.01),0,8)]
JOBS+=[('pelvis',(.55,1.04),'down',.06,(.30,.06),6,9),('chest',(.39,.87),'up',.06,(-.10,.02),4,9),('pelvis',(-1.30,-.55),'up',.05,(-.06,.01),6,9,None,-1,.26),('pelvis',(-1.30,-.55),'up',.05,(-.06,.01),6,9,None,1,.26)]
for s in 'LR':
  JOBS+=[('thigh'+s,(-2.62,-2.15),'up',.07,(-.34,.05),12,9),
         ('shin'+s,(.28,.84),'down',.05,(-.12,.02),2,8),
         ('shin'+s,(-3.23,-3.03),'up',.07,(.42,.03),10,12),
         ('shin'+s,(-3.385,-2.95),'down',.06,(-.24,.04),9,14,-3.05),
         ('shin'+s,(-4.56,-4.05),'up',.06,(-.05,.01),0,7)]
M=json.load(open(pre+'.json'));B=open(pre+'.bin','rb').read();o=0;P={}
for p in M:
  q=np.frombuffer(B,'<u2',p['nv']*8,o).reshape(-1,8);h=np.frombuffer(B,'<i2',p['nv']*8,o).reshape(-1,8);o+=p['nv']*16;I=np.frombuffer(B,'<u4',p['ni'],o).reshape(-1,3);o+=p['ni']*4
  lo,hi=np.array(p['lo']),np.array(p['hi']);I=I[(I[:,0]!=I[:,1])&(I[:,1]!=I[:,2])&(I[:,0]!=I[:,2])]
  P[p['n'],p['k']]=[np.hstack([lo+q[:,:3]/65535*(hi-lo),h[:,5:8]/1023.,q[:,3:5]/65535]),I.astype(np.int64),p]
img=np.asarray(Image.open(pic).convert('RGB').resize((1024,1024),Image.BOX)).astype(float)/255;lum=img.mean(2);rough=np.asarray(Image.open(orm).convert('RGB').resize((1024,1024),Image.BOX)).astype(float)/255
def weld(V,I):
  _,w=np.unique(np.round(V[:,:3],4),axis=0,return_inverse=True);return w.ravel()
def comps(w,I):
  n=w.max()+1;par=np.arange(n)
  T=w[I]
  while True: # label spreading, halved by pointer jumping
    m=par[T].min(1);old=par.copy()
    for c in range(3): np.minimum.at(par,T[:,c],m)
    par=par[par]
    if (par==old).all(): break
  return par
def walk(pos,e,src,lim=1.0):
  e=np.unique(np.sort(e,1),axis=0);l=np.linalg.norm(pos[e[:,0]]-pos[e[:,1]],axis=1);G={}
  for (a,b),d in zip(e.tolist(),l.tolist()): G.setdefault(a,[]).append((b,d));G.setdefault(b,[]).append((a,d))
  D=np.full(len(pos),9.);H=[(0.,q) for q in set(src)];
  for _,q in H: D[q]=0
  while H:
    d,q=heapq.heappop(H)
    if d>D[q]: continue
    for b,w in G.get(q,()):
      if d+w<D[b] and d+w<lim: D[b]=d+w;heapq.heappush(H,(d+w,b))
  return D
def loops(V,I):
  w=weld(V,I);T=w[I];E=np.sort(np.concatenate([T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]),1);ok=E[:,0]!=E[:,1];u,c=np.unique(E[ok],axis=0,return_counts=True);b=u[c==1]
  par={}
  def f(x):
    while par.setdefault(x,x)!=x: x=par[x]
    return x
  for x,y in b: par[f(x)]=f(y)
  pos=np.zeros((w.max()+1,3));pos[w]=V[:,:3];g={}
  for x,y in b: g.setdefault(f(x),[]).append((x,y))
  return w,pos,[np.array(v) for v in g.values()]
def circ(h,win,soft,up):
  n=len(h);k=int((win+1.1*soft)/360*n);ix=(np.arange(n)[:,None]+np.arange(-k,k+1)[None])%n;h=h[ix].max(1) if up else h[ix].min(1)
  s=soft/360*n;r=int(3*s);g=np.exp(-.5*(np.arange(-r,r+1)/s)**2);g/=g.sum();return (h[(np.arange(n)[:,None]+np.arange(-r,r+1)[None])%n]*g).sum(1)
N=720;LID=('shinL','shinR') # a joint that opens when it bends gets a dark lid over what is inside
def line(part,band,way,win,soft,side=0):
  V,I,_=P[part,0];w,pos,L=loops(V,I);best=None
  for l in L:
    y=pos[l.ravel(),1]
    if side and pos[l.ravel(),0].mean()*side<0: continue
    if y.min()>=band[0] and y.max()<=band[1] and len(l)>60 and (best is None or len(l)>len(best)): best=l
  q=pos[best.ravel()];c=(q.max(0)+q.min(0))/2;cp=comps(w,I);k0=cp[best[0,0]]
  L=[l for l in L if cp[l[0,0]]==k0 and len(l)>15 and pos[l.ravel(),1].min()>=band[0]-.05 and pos[l.ravel(),1].max()<=band[1]+.2 and not (side and pos[l.ravel(),0].mean()*side<0)]
  q=np.concatenate([pos[l[:,0]]*(1-t)+pos[l[:,1]]*t for l in L for t in np.linspace(0,1,9)]);th=np.arctan2(q[:,2]-c[2],q[:,0]-c[0]);b=((th+np.pi)/(2*np.pi)*N).astype(int)%N;up=way=='up'
  h=np.full(N,np.nan)
  for i,y in zip(b,q[:,1]): h[i]=y if np.isnan(h[i]) else (max if up else min)(h[i],y)
  i=np.arange(N);k=~np.isnan(h);h=np.interp(i,np.concatenate([i[k]-N,i[k],i[k]+N]),np.tile(h[k],3))
  s=circ(h,win,soft,up)
  if part[:4]=='shin' and band[1]>.5: a=np.abs((np.arange(N)/N*360-180+90+180)%360-180);k=np.clip((a-38)/25,0,1);k=k*k*(3-2*k);s=s*(1-k)+circ(h,13,13,up)*k # behind the knee cap the rim runs even
  s=s+(.03 if up else -.03);return c,s,np.unique(np.concatenate([pos[l.ravel()] for l in L]),axis=0)
def dark(V,I): # a spot of bare machinery on this part's own sheet
  uv=V[np.unique(I),6:8];x=(uv*1023).astype(int);l=lum[x[:,1],x[:,0]];r=img[x[:,1],x[:,0]];g=np.where((l>.07)&(l<.16)&(r.max(1)-r.min(1)<.03))[0];best=None
  for j in g[::max(1,len(g)//400)]:
    a,b=x[j];s=lum[max(0,b-3):b+4,max(0,a-3):a+4].std()+.25*(1-rough[b,a,1])+.1*rough[b,a,2] # dull: a polished spot would mirror the sky
    if best is None or s<best[0]: best=(s,uv[j])
  return best[1]
def steel(V,I): # and a spot of worn grey, for the edge of a plate
  uv=V[np.unique(I),6:8];x=(uv*1023).astype(int);l=lum[x[:,1],x[:,0]];c_=img[x[:,1],x[:,0]];g=np.where((l>.30)&(l<.46)&(c_.max(1)-c_.min(1)<.05))[0];best=None
  for j in g[::max(1,len(g)//400)]:
    a,b=x[j];s=lum[max(0,b-4):b+5,max(0,a-4):a+5].std()
    if best is None or s<best[0]: best=(s,uv[j])
  return best[1]
def trim(V,I,c,s,way,seed,thick,wall,dk,lid,top=None,lt=None,REACH=.75):
  up=way=='up';w=weld(V,I);cp=comps(w,I);pos=np.zeros((w.max()+1,3));pos[w]=V[:,:3];near=[int(np.argmin(((pos-q)**2).sum(1))) for q in seed[::max(1,len(seed)//150)]];k=cp[near[0]];mine=(cp[w[I[:,0]]]==k)
  T=w[I];e=np.concatenate([T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]);far=walk(pos,e,near) # how far along the surface from the tear: what is not near it is left alone
  th=np.arctan2(V[:,2]-c[2],V[:,0]-c[0]);f=(th+np.pi)/(2*np.pi)*N;i0=np.floor(f).astype(int);t=f-i0;ln=s[i0%N]*(1-t)+s[(i0+1)%N]*t;d=(V[:,1]-ln)*(1 if up else -1) # above nought stays
  if REACH<3: d=np.maximum(d,far[w]-REACH)
  keep=I[~mine].tolist();V=V.tolist();new=[];cut={};cross=[]
  def mid(a,b):
    K=(min(a,b),max(a,b))
    if K not in cut:
      a,b=K;t=d[a]/(d[a]-d[b]);va,vb=np.array(V[a]),np.array(V[b]);v=va+(vb-va)*t;v[3:6]/=np.linalg.norm(v[3:6])+1e-9;cut[K]=len(V);V.append(v.tolist())
    return cut[K]
  n0=0
  for T in I[mine]:
    g=d[T]>=0;n=g.sum()
    if n==3: new.append(T.tolist());continue
    n0+=1
    if n==0: continue
    if n==1: j=int(np.argmax(g));a,b,e=T[j],T[(j+1)%3],T[(j+2)%3];x,y=mid(a,b),mid(a,e);new.append([a,x,y]);cross.append((x,y))
    else: j=int(np.argmin(g));a,b,e=T[j],T[(j+1)%3],T[(j+2)%3];x,y=mid(a,b),mid(a,e);new+=[[x,b,e],[x,e,y]];cross.append((y,x))
  # the edge: along the cut, inward by the thickness, and on inside
  V=np.array(V);key=lambda i:tuple(np.round(V[i,:3],4));nb={}
  for x,y in cross:
    for i in (x,y): nb.setdefault(key(i),[]).append(V[i,3:6])
  din={}
  for q,v in nb.items():
    n=np.mean(v,0);n[1]=0;l=np.linalg.norm(n);r=np.array([q[0]-c[0],0,q[2]-c[2]]);r/=np.linalg.norm(r)+1e-9;n=n/l if l>.2 else r
    if n@r<-.2 : n=-n if False else n # an inner face keeps its own way in
    din[q]=-n
  # neighbours agree on the way in, so the edge has no folds
  ring={}
  for x,y in cross: a,b=key(x),key(y);ring.setdefault(a,set()).add(b);ring.setdefault(b,set()).add(a)
  # a rim that is torn right through is closed: loose ends reach for the nearest other loose end
  at={};[at.setdefault(key(i),i) for e in cross for i in e];ends=[q for q in ring if len(ring[q])==1]
  pr=sorted((float(np.linalg.norm(np.array(a)-b)),a,b) for n,a in enumerate(ends) for b in ends[n+1:] if b not in ring[a]);used=set()
  for l,a,b in pr:
    if l<.3 and a not in used and b not in used: used|={a,b};cross.append((at[a],at[b]));ring[a].add(b);ring[b].add(a)
  for _ in range(6): din={q:(lambda m:m/(np.linalg.norm(m)+1e-9))(din[q]*2+sum(din[r] for r in ring[q])) for q in din}
  add=[];F=[];L,inset=wall;sg=-1 if up else 1;ny=np.array([0,sg,0.])
  def quad(p,n,uv,flip):
    b=len(V)+len(add)
    for a_,u_ in zip(p,uv): add.append(np.concatenate([a_,n if np.ndim(n)==1 else n[len(add)-b+len(V)],u_]))
    F.extend([[b,b+2,b+1],[b,b+3,b+2]] if flip else [[b,b+1,b+2],[b,b+2,b+3]])
  for x,y in cross:
    p,q=V[x,:3],V[y,:3];a_,b_=din[key(x)],din[key(y)];ux,uy=V[x,6:8],V[y,6:8]
    if np.linalg.norm(p-q)<1e-5: continue
    if top is not None: # metal that was missing: the plate goes on to an even rim
      pt,qt=p+[0,max(0,top-p[1]),0],q+[0,max(0,top-q[1]),0];n=-(a_+b_);n/=np.linalg.norm(n)+1e-9
      if max(pt[1]-p[1],qt[1]-q[1])>.004: fn=np.cross(q-p,qt-p);uy=uy if np.abs(ux-uy).max()<.03 else ux;quad([p,q,qt,pt],[-a_,-b_,-b_,-a_],[ux,uy,uy,ux],fn@n<0)
      p,q=pt,qt
    p2,q2=p+a_*thick,q+b_*thick
    def home(v,t): # the wall inside always leans to the middle, also where the plate itself turns away from it
      i=np.array([c[0]-t[0],0,c[2]-t[2]]);i/=np.linalg.norm(i)+1e-9;return v if v@i>.5 else i
    a_,b_=home(a_,p),home(b_,q);p4,q4=p+a_*thick,q+b_*thick
    fn=np.cross(q-p,p2-p);quad([p,q,q2,p2],[ny*.6-a_*.8,ny*.6-b_*.8,ny,ny],[lt]*4,fn[1]*sg<0)
    e=sg*L;far_=.16 if L<-.2 else 0;p3,q3=p4+a_*(inset+far_)+[0,e,0],q4+b_*(inset+far_)+[0,e,0]
    inner=L<0 # a wall back up inside looks inward, a collar that goes on looks outward
    if lid: # two slopes to the middle, so it reads as a housing and not as a hole
      m=np.array([c[0],0,c[2]]);h=s.mean()-sg*.16;u=lambda r:np.array([c[0]+(r[0]-c[0])*.62,h,c[2]+(r[2]-c[2])*.62]);e1,e2=u(p3),u(q3);cc=np.array([c[0],h+sg*.05,c[2]])
      for quadp in ([p3,q3,e2,e1],[e1,e2,cc,cc]): fn=np.cross(quadp[1]-quadp[0],quadp[2]-quadp[0]);quad(quadp,ny,[dk]*4,fn[1]*sg<0)
    for (r1,r2) in ((p2,q2),):
      n=(a_+b_)*(1 if inner else -1);n=n/(np.linalg.norm(n)+1e-9);fn=np.cross(r2-r1,q3-r1);quad([r1,r2,q3,p3],n,[dk]*4,fn@n<0)
  return np.vstack([V,np.array(add)]),np.array(keep+new+F,np.int64),n0,len(cross)
def trails(l,pos): # a torn edge crosses itself: it is taken apart into runs that go straight on at every crossing
  nb={};use=set();R=[]
  for x,y in l.tolist(): nb.setdefault(x,[]).append(y);nb.setdefault(y,[]).append(x)
  for x0,y0 in l.tolist():
    if (min(x0,y0),max(x0,y0)) in use: continue
    o=[x0,y0];use.add((min(x0,y0),max(x0,y0)))
    for _ in range(2):
      while o[-1]!=o[0]:
        c,p=o[-1],o[-2];n=[q for q in nb[c] if (min(q,c),max(q,c)) not in use]
        if not n: break
        a=pos[c]-pos[p];q=max(n,key=lambda q:(a@(pos[q]-pos[c]))/(np.linalg.norm(pos[q]-pos[c])+1e-9));use.add((min(q,c),max(q,c)));o.append(q)
      if o[-1]==o[0]: break
      o.reverse()
    R.append(o)
  return R
def drawn(q,closed,soft,h=.01):
  d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))];n=max(4,int(d[-1]/h));t=np.linspace(0,d[-1],n,endpoint=not closed);R=np.stack([np.interp(t,d,q[:,c]) for c in range(3)],1);r=int(3*soft/h);g=np.exp(-.5*(np.arange(-r,r+1)*h/soft)**2);g/=g.sum();ix=np.arange(n)[:,None]+np.arange(-r,r+1)[None]
  if closed: return (R[ix%n]*g[None,:,None]).sum(1)
  E=np.where((ix<0)[...,None],2*R[0]-R[np.clip(-ix,0,n-1)],np.where((ix>=n)[...,None],2*R[-1]-R[np.clip(2*(n-1)-ix,0,n-1)],R[np.clip(ix,0,n-1)]));return (E*g[None,:,None]).sum(1)
def relax(part,soft,reach,thick,y=(-9,9),out_=0): # an opening that lies aslant and bends: its edge is drawn smooth where it is, and the metal next to it gives way with it
  ref=None;out=[];lt=steel(*P[part,0][:2])
  for k in range(4):
    V,I,_=P[part,k];V=V.copy();w,pos,L=loops(V,I);L=[l for l in L if len(l)>6 and pos[l.ravel(),1].min()>=y[0] and pos[l.ravel(),1].max()<=y[1] and abs(pos[l.ravel(),0]).min()>=out_];R=[o for l in L for o in trails(l,pos) if len(o)>6]
    if ref is None: ref=np.vstack([drawn(pos[o],o[0]==o[-1],soft) for o in R])  # the smooth edge is found once, on the finest step, and every step goes to it
    o=np.unique(np.concatenate(R));q=pos[o]
    if k==0:
      to={}
      for r in R:
        D=drawn(pos[r],r[0]==r[-1],soft);d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(pos[r],axis=0),axis=1))];t=(d/d[-1]*(len(D)-(0 if r[0]==r[-1] else 1))).astype(int)%len(D)
        for v_,x in zip(r,t): to.setdefault(v_,[]).append(D[x])
      near=np.array([np.mean(to[v_],0) for v_ in o])
    else: near=np.array([ref[((ref-x)**2).sum(1).argmin()] for x in q])
    mv=near-q;T=w[I];e=np.concatenate([T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]);far=walk(pos,e,o.tolist(),reach+.1);hit=np.where(far<reach)[0];pos2=pos.copy();f=np.clip(1-far[hit]/reach,0,1);f=f*f*(3-2*f)
    for a in range(0,len(hit),2000): h=hit[a:a+2000];W=1/(((pos[h][:,None]-q[None])**2).sum(2)+1e-5)**1.5;W/=W.sum(1)[:,None];pos2[h]+=(W@mv)*f[a:a+2000,None]
    pos2[o]=near;V[:,:3]=pos2[w];nr=np.zeros((len(pos),3));np.add.at(nr,w,V[:,3:6]);nr/=np.linalg.norm(nr,axis=1)[:,None]+1e-9;F=[];add=[]
    G_=np.zeros((len(pos),3));np.add.at(G_,e[:,0],pos2[e[:,1]]-pos2[e[:,0]]);np.add.at(G_,e[:,1],pos2[e[:,0]]-pos2[e[:,1]]) # away from the edge, into the metal
    for r in R:
      r=np.array(r);n=len(r);m=np.array([nr[r[np.clip(np.arange(-5,6)+i,0,n-1)]].mean(0) for i in range(n)]);m/=np.linalg.norm(m,axis=1)[:,None]+1e-9;a_=pos2[r];b_=a_-m*thick
      for i in range(n-1):
        j=i+1
        if np.linalg.norm(a_[i]-a_[j])<1e-5 or np.linalg.norm(b_[i]-b_[j])>2.2*np.linalg.norm(a_[i]-a_[j])+.004: continue
        fn=np.cross(a_[j]-a_[i],b_[i]-a_[i]);fn/=np.linalg.norm(fn)+1e-9;fl=fn@(G_[r[i]]+G_[r[j]])>0;fn=-fn if fl else fn;b=len(V)+len(add)
        for p_ in (a_[i],a_[j],b_[j],b_[i]): add.append(np.concatenate([p_,fn,lt]))
        F+=[[b,b+2,b+1],[b,b+3,b+2]] if fl else [[b,b+1,b+2],[b,b+2,b+3]]
    P[part,k][0]=np.vstack([V,np.array(add)]);P[part,k][1]=np.vstack([I,np.array(F,np.int64)]);out.append((len(R),len(o),round(float(np.linalg.norm(mv,axis=1).max()),2)))
  print(part,'drawn smooth',out)
for part,band,way,thick,wall,win,soft,*top in JOBS:
  c,s,seed=line(part,band,way,win,soft,top[1] if len(top)>1 else 0);dk=dark(*P[part,0][:2]);lt=steel(*P[part,0][:2]);r=[]
  for (n,k),e in P.items():
    if n!=part: continue
    V,I,cn,m=trim(e[0],e[1],c,s,way,seed,thick,wall,dk,part[:5] in LID and band[1]>.5 or part[:5]=='thigh',top[0] if top else None,lt,top[2] if len(top)>2 else .75 if part in ('pelvis','chest') or 'arm' in part else 9);e[0],e[1]=V,I;r.append((cn,m))
  print(part,band,'line %.2f..%.2f'%(s.min(),s.max()),r,flush=True)
for s in 'LR':
  relax('pad'+s,.14,.4,.05);relax('uarm'+s,.09,.3,.04,(-.55,.1));relax('thigh'+s,.10,.3,.05,(-.95,.0));relax('foot'+s,.08,.25,.04,(-.2,.36))
relax('chest',.10,.3,.05,(1.5,3.4),1.2)
bufs=[];meta=[]
for (n,k),(V,I,p) in P.items():
  ix=np.unique(I,return_inverse=True);V=V[ix[0]];I=ix[1].reshape(-1,3);lo,hi=np.array(p['lo']),np.array(p['hi']);q=np.zeros((len(V),8),'<i4')
  # the same corner may come from several triangles: one is enough
  q[:,:3]=np.round(np.clip((V[:,:3]-lo)/(hi-lo),0,1)*65535);q[:,3:5]=np.round(np.clip(V[:,6:8],0,1)*65535);nn=V[:,3:6]/(np.linalg.norm(V[:,3:6],axis=1)[:,None]+1e-9);q[:,5:8]=np.round(nn*1023).astype(int)&0xffff
  u,w=np.unique(q,axis=0,return_inverse=True);I=w.ravel()[I];I=I[(I[:,0]!=I[:,1])&(I[:,1]!=I[:,2])&(I[:,0]!=I[:,2])];bufs+=[u.astype('<u2').tobytes(),I.astype('<u4').tobytes()];meta.append({**p,'nv':len(u),'ni':int(I.size)})
open(out+'.bin','wb').write(b''.join(bufs));json.dump(meta,open(out+'.json','w'))
