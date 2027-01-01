# surf.py : body panels the way a coachbuilder draws them. A skin is run over a few sections; each section is a soft closed curve that is pulled tight where a crease is wanted,
# and the run from section to section is smooth. Panels are cut out of that one skin by planes, so neighbours stay flush and every shut line follows the curve.
import mech;from mech import *
bell0=mech.bell
BELL=[] # every engine that burns: (joint, mouth x,y,z, way out dx,dy,dz, radius), in the joint's own space
def bell(n,at,rot,r,l,mir=False): # engines belong to the frame, and stay when the armour comes off
  q=mech.LAYER[0];mech.LAYER[0]='';bell0(n,at,rot,r,l,mir);mech.LAYER[0]=q;M=E3(rot);p=V(at)+M@V((0,0,l*.45));d=M@V((0,0,1));BELL.append((n,*[round(c,3) for c in(*p,*d)],r,int(mir)))
VERN=[] # small nozzles, likewise
AX={'y':lambda a,b,t:V((a,t,b)),'z':lambda a,b,t:V((a,b,t)),'x':lambda a,b,t:V((t,b,a))}
def curve(P,k):
  """closed rational spline over control points (a,b,w): w 1 is round, 4 and up reads as a crease"""
  o=[];n=len(P)
  for i in range(n):
    p,q,r=P[i-1],P[i],P[(i+1)%n];A=((p[0]+q[0])/2,(p[1]+q[1])/2);B=((r[0]+q[0])/2,(r[1]+q[1])/2);w=q[2]
    for j in range(k):
      t=j/k
      if w>2.5:t=.5+.5*(abs(2*t-1)**(1/1.6))*(1 if t>.5 else -1) # more points near the crease
      a=(1-t)**2;b=2*t*(1-t)*w;c=t*t;d=a+b+c;o.append(((a*A[0]+b*q[0]+c*B[0])/d,(a*A[1]+b*q[1]+c*B[1])/d))
  return o
def flow(S,k):
  """S: [(t,[control points])] -> many, smooth from one to the next"""
  T=[s[0] for s in S];F=[np.array([[*p,1][:3] if len(p)<3 else p[:3] for p in s[1]],float) for s in S];n=len(S);D=[]
  for i in range(n):
    if 0<i<n-1:h0=T[i]-T[i-1];h1=T[i+1]-T[i];D.append(((F[i]-F[i-1])/h0*h1+(F[i+1]-F[i])/h1*h0)/(h0+h1))
    elif i==0:D.append((F[1]-F[0])/(T[1]-T[0]))
    else:D.append((F[-1]-F[-2])/(T[-1]-T[-2]))
  o=[]
  for i in range(n-1):
    h=T[i+1]-T[i]
    for j in range(k+(i==n-2)):
      u=j/k;a=2*u**3-3*u*u+1;b=u**3-2*u*u+u;c=-2*u**3+3*u*u;d=u**3-u*u;f=F[i]*a+D[i]*h*b+F[i+1]*c+D[i+1]*h*d;f[:,2]=np.maximum(1,f[:,2]);o.append((T[i]+u*h,f))
  return o
Q=[1.0]
def body(S,ax='y',ku=5,kv=5,grow=0,s=1):
  bm=new();R=[];M=AX[ax];ku=max(2,round(ku*Q[0]));kv=max(2,round(kv*Q[0]))
  for t,f in flow(S,kv):
    c=curve(f.tolist(),ku);cx=sum(p[0] for p in c)/len(c);cy=sum(p[1] for p in c)/len(c)
    if grow<-.1: # far inside: drawn smaller, which never folds over itself
      R0=sum(math.hypot(a-cx,b-cy) for a,b in c)/len(c);q=max(.25,1+grow/R0);c=[(cx+(a-cx)*q,cy+(b-cy)*q) for a,b in c]
    elif grow:
      n=len(c);e=[]
      for i in range(n):
        d=V((c[(i+1)%n][0]-c[i-1][0],c[(i+1)%n][1]-c[i-1][1]));q=V((d.y,-d.x));q=q.normalized() if q.length>1e-9 else q
        if q.dot(V((c[i][0]-cx,c[i][1]-cy)))<0:q=-q
        e.append((c[i][0]+q.x*grow,c[i][1]+q.y*grow))
      c=e
    P=[M(a,b,t) for a,b in c];R.append([bm.verts.new((p.x*s,p.y,p.z)) for p in P])
  for A,B in zip(R,R[1:]):
    for i in range(len(A)):bm.faces.new((A[i-1],A[i],B[i],B[i-1]))
  for A in(R[0],R[-1]):bm.faces.new(A)
  bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=2e-4);bmesh.ops.dissolve_degenerate(bm,edges=bm.edges,dist=1e-4);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);return bm
def shut(bm,p,n,c):
  """cut behind a plane and ease the new edge by c"""
  n=n.normalized();lk=bm.faces.layers.int['k'];half(bm,p,n)
  if len(bm.faces)<4:return
  if c>0:bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],dist=1e-5,plane_co=p-n*c,plane_no=n)
  bm.normal_update();cap=[f for f in bm.faces if f.normal.dot(n)>.9999 and abs((f.verts[0].co-p).dot(n))<1e-4];C=set(cap);mv={}
  for f in cap:
    for v in f.verts:
      q=V()
      for g in v.link_faces:
        if g not in C:q+=g.normal*g.calc_area()
      q-=n*q.dot(n)
      if q.length>1e-9:mv[v]=q.normalized()
  for v,q in mv.items():
    for g in v.link_faces:
      if g not in C:g[lk]=1
    v.co-=q*c
def skin(n,m,S,clip=(),ax='y',ku=5,kv=5,grow=0,gap=.018,ease=.022,mir=False,hole=(),soft=34,tone=1,ends=True,loc=False):
  """one panel. clip: (point, way) keeps what lies behind; hole: bodies (S,ax,grow) or point clouds taken out"""
  for s in((1,-1) if mir else(1,)):
    bm=body(S,ax,ku,kv,grow,s);paint(bm,m);T=lambda p:V((p[0]*s,p[1],p[2]))
    if ends and ease:
      e=AX[ax](0,0,1)
      for t,w in((S[0][0],-1 if S[0][0]<S[-1][0] else 1),(S[-1][0],1 if S[0][0]<S[-1][0] else -1)):q=T(e);shut(bm,q*(t-w*1e-3),q*w,ease)
    for p,q in clip:
      q=T(q).normalized();shut(bm,T(p)-q*gap,q,ease)
      if len(bm.faces)<4:break
    if len(bm.faces)<4:bm.free();continue
    for h in hole:
      c=body(h[0],h[1],ku,kv,h[2] if len(h)>2 else 0,s) if isinstance(h[1],str) else hull([T(p) for p in h]);paint(c,m);bm=carve(bm,c)
    if len(bm.faces)>3:
      o=V(mech.PIVOT[n]) if n in mech.PIVOT and not loc else V()
      if o.length:bmesh.ops.translate(bm,vec=-o,verts=bm.verts)
      if not hole:bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
      emit(n,bm,soft,tone)
    else:bm.free()
def foil(n,m,S,ax='x',t=.5,clip=(),mir=False,kv=4,**k):
  """a blade: S is (span, lead, trail, height, thickness); lead and trail run along z, or along y when it stands"""
  L=[]
  for s,a,b,h,d in S:
    c=b-a;L.append((s,[(a,h,5),(a+c*.16,h+d*.62,1),(a+c*.45,h+d*.62,1),(b,h+.004,6),(b,h-.004,6),(a+c*.45,h-d*.62,1),(a+c*.16,h-d*.62,1)]))
  skin(n,m,L,clip,ax,4,kv,mir=mir,soft=30,**k)
SEAT={}
def seat(n,p,d,reach=.55):
  """put a point down on the skin it was meant for; nothing under it: None"""
  L=mech.N.get(n+mech.LAYER[0],[]);c=SEAT.get(n)
  if not c or c[0]!=len(L):P=[tuple(q[0]) for _,t,_ in L for q in t];c=SEAT[n]=(len(L),mech.BVHTree.FromPolygons(P,[(i,i+1,i+2) for i in range(0,len(P),3)]) if P else None)
  if not c[1]:return None
  h=c[1].ray_cast(p+d*reach,-d,reach*2);return h[0]
def nozzle(n,at,d,r,l=None,mir=False,log=True,glow=False):
  """a vernier: collar let into the skin, turned bell, black throat"""
  l=l or r*1.1
  for s in((1,-1) if mir else(1,)):
    p=V((at[0]*s,at[1],at[2]));q=V((d[0]*s,d[1],d[2])).normalized();R=q.to_track_quat('Y','X').to_matrix();rot=tuple(R.to_euler('XYZ'));o=V(mech.PIVOT.get(n,(0,0,0)));h=seat(n,p-o,q)
    if h is None:print('no seat',n,at);continue
    a=tuple(h-q*r*.10)
    lath(n,'DDIITTTKKK',[(r*1.30,-l*.9),(r*1.34,0),(r*1.26,l*.06),(r*1.08,l*.06),(r*.92,-l*.10),(r*1.0,l*.42),(r*.93,l*.43),(r*.74,-l*.15),(r*.45,-l*.5),(0,-l*.55)],a,'y',20,rot=rot)
    if glow:lath(n,'LL',[(r*.34,-l*.44),(r*.30,-l*.40),(0,-l*.38)],a,'y',16,rot=rot)
    if log and s>0:VERN.append((n,*[round(c,3) for c in(*(V(a)+q*l*.25),*q)],r,int(mir)))
def strip(n,m,P,w,d,h=.03,mir=False,loc=False):
  """a thin line of trim or light that follows points on a skin; d is the way it faces"""
  if m=='L' and n!='head':return # the only light on the machine is the one it sees by
  for s in((1,-1) if mir else(1,)):
    o=V() if loc else V(mech.PIVOT.get(n,(0,0,0)));L=[V((a*s,b,c))-o for a,b,c in P];D=V((d[0]*s,d[1],d[2])).normalized()
    if n!='head':
      L=[seat(n,q,D) for q in L]
      if None in L:print('no seat',n,P[0]);continue
    for a,b in zip(L,L[1:]):
      t=(b-a).normalized();x=t.cross(D).normalized()*w/2;solid(n,m,[tuple(p+x*i+D*j) for p in(a-t*.002,b+t*.002) for i in(1,-1) for j in(h,-h)],0)
