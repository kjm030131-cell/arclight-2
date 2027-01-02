# swiftfit.py : what is fitted onto the SWIFT's armour. Second plates that follow the skin under them, coolers, hard points, bolts, pipes, sensors, and the nozzles of its engines.
# Finished size, measured from the joint of the whole part, like swiftplate.py
import swiftplate as SP,mech,surf;from swiftplate import *;from swiftmech import turn,boltring,ringprism,pol,prism
from mathutils.bvhtree import BVHTree
def skinof(n,subs=()):
  """the armour that is already on a part, at its finished size"""
  F=[]
  for q in (n,)+tuple(subs):
    k=root(q);o=V(mech.PIVOT.get(q,(0,0,0)))
    for m,t,_ in mech.N.get(q+'!',()):F.append([V((p[0]+o)[i]*k[i] for i in range(3)) for p in t])
  P=[tuple(p) for t in F for p in t];return BVHTree.FromPolygons(P,[(i,i+1,i+2) for i in range(0,len(P),3)]) if P else None
def frame_(at,yaw,pitch,roll):return Matrix.Translation(at)@Matrix.Rotation(math.radians(yaw),4,'Y')@Matrix.Rotation(math.radians(pitch),4,'X')@Matrix.Rotation(math.radians(roll),4,'Z')
def inpoly(p,P):
  r=False
  for a,b in zip(P,P[1:]+P[:1]):
    if (a[1]>p[1])!=(b[1]>p[1]) and p[0]<(b[0]-a[0])*(p[1]-a[1])/(b[1]-a[1])+a[0]:r=not r
  return r
def lay(n,m,O,at=(0,0,0),yaw=0,pitch=0,roll=0,t=.028,b=.012,mir=False,far=1.0,deep=.9,step=.13,on=(),crisp=False,cuts=(),mats='',hole=(),drop=.05,tone=1,rise=0,soft=3):
  """a second plate that lies on whatever is under it. O: outline (u,v) seen from outside, laid out as in plate(); it is let down along the view until it touches, and takes the shape it finds"""
  O=[tuple(p[:2]) for p in (O if crisp else bow(O))];k0=len(O);B=[]
  for i,p in enumerate(O):
    q=O[(i+1)%k0];L=math.dist(p,q);c=max(1,math.ceil(L/step));B+=[(p[0]+(q[0]-p[0])*j/c,p[1]+(q[1]-p[1])*j/c) for j in range(c)]
  k=len(B);lo=[min(p[i] for p in B) for i in(0,1)];hi=[max(p[i] for p in B) for i in(0,1)];I=[]
  for i in range(int((hi[0]-lo[0])/step)+2):
    for j in range(int((hi[1]-lo[1])/step)+2):
      p=(lo[0]+(i+.5*(j%2))*step,lo[1]+j*step)
      if inpoly(p,B) and min(math.dist(p,q) for q in B)>step*.45:I.append(p)
  vs,_,fs,_,_,_=cdt([V(p) for p in B+I],[(i,(i+1)%k) for i in range(k)],[list(range(k))],1,1e-6);M0=frame_(at,yaw,pitch,roll);done=0
  for s in((1,-1) if mir else(1,)):
    bv=skinof(n,on);S=Matrix.Scale(s,4,(1,0,0));M=S@M0;R=M.to_3x3();d=R@V((0,0,1));H=[]
    for v in vs:
      h=bv.ray_cast(M@V((v.x,v.y,-far)),d,far+deep)[0] if bv else None;H.append((M0.inverted()@(S@h)).z if h else None)
    ok=[h for h in H if h is not None]
    if len(ok)<len(H)*.4:print('no skin for',n,m,at,yaw,len(ok),'/',len(H));continue
    nb={i:set() for i in range(len(vs))}
    for f in fs:
      for a,b_ in zip(f,f[1:]+f[:1]):nb[a].add(b_);nb[b_].add(a)
    med=sorted(ok)[len(ok)//2]
    for _ in range(40):
      if None not in H:break
      H=[h if h is not None else (lambda q:sum(q)/len(q)+.01 if q else None)([H[j] for j in nb[i] if H[j] is not None]) for i,h in enumerate(H)]
    H=[med if h is None else h for h in H]
    for _ in range(soft):H=[min(h,h*.5+.5*sum(H[j] for j in nb[i])/max(1,len(nb[i]))) for i,h in enumerate(H)] # it bridges small hollows, as a pressed sheet does, and never sinks in
    for _ in range(3): # a ridge that passes between the points lifts the sheet off it
      Y={}
      for f in fs:
        for g in (tuple(f),)+tuple(zip(f,f[1:]+f[:1])):
          w=1/len(g);v=sum((vs[i] for i in g),V((0,0)))*w;h=bv.ray_cast(M@V((v.x,v.y,-far)),d,far+deep)[0]
          if not h:continue
          e=sum(H[i] for i in g)*w-t*.45-(M0.inverted()@(S@h)).z
          if e>0 and e<.2:
            for i in g:Y[i]=max(Y.get(i,0),e)
      if not Y:break
      for i,e in Y.items():H[i]-=e
    bm=new();cx=sum(p[0] for p in B)/k;cy=sum(p[1] for p in B)/k;T=[bm.verts.new(M@V((v.x,v.y,h-t-rise))) for v,h in zip(vs,H)];U=[bm.verts.new(M@V((v.x+(v.x-cx)*.02,v.y+(v.y-cy)*.02,h+drop))) for v,h in zip(vs,H)];cn=set()
    for f in fs:
      bm.faces.new([T[i] for i in f]);bm.faces.new([U[i] for i in reversed(f)])
      for a,b_ in zip(f,f[1:]+f[:1]):cn.add((a,b_))
    for a,b_ in cn:
      if (b_,a) not in cn:bm.faces.new((T[b_],T[a],U[a],U[b_]))
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    for h in hole:paint(bm,m);bm=carve(bm,hull([M@V(p) for p in h]))
    X=[(tuple(M@V((*p,0)[:3])),tuple(R@V((*q,0)[:3]))) for p,q in cuts];c0=CROWN[0];CROWN[0]=0;finish(n,bm,m,X,mats,b,.016,tone,30,even=.4);CROWN[0]=c0;done+=1
  return done
def fin(n,f,*a,armour=True,**k):
  """a tool of mech.py used at the finished size"""
  l=mech.LAYER[0];mech.LAYER[0]='!' if armour else '';key=n+mech.LAYER[0];i=len(mech.N.get(key,()));f(n,*a,**k);mech.LAYER[0]=l;q=root(n);o=V(mech.PIVOT.get(n,(0,0,0)));L=mech.N.get(key,[])
  for j in range(i,len(L)):m,t,c=L[j];L[j]=(m,[(V(p[e]/q[e] for e in range(3))-o,V(w[e]*q[e] for e in range(3)).normalized()) for p,w in t],c)
def down(n,p,d,on=(),reach=1.0):
  """the point of the skin that is hit from p along d"""
  bv=skinof(n,on);h=bv.ray_cast(V(p),V(d).normalized(),reach*2) if bv else (None,);return h[0],h[1] if h[0] else None
def screws(n,P,d,r=.030,mir=False,on=()):
  """cap screws with a hex in them, each seated square on the skin"""
  bv=skinof(n,on)
  for s in((1,-1) if mir else(1,)):
    D=V((d[0]*s,d[1],d[2])).normalized()
    for p in P:
      h=bv.ray_cast(V((p[0]*s,p[1],p[2])),D,2.5)
      if not h[0]:continue
      q=h[1].normalized();q=-q if q.dot(D)>0 else q;c=h[0]-q*.006
      fin(n,turn,'TTTTK',[(r*1.0,-.01),(r*1.0,r*.30),(r*.85,r*.42),(r*.52,r*.42),(r*.45,r*.10)],tuple(c),tuple(q),10)
def pipe(n,P,r,d,m='T',mir=False,lift=1.15,clip=.42,on=(),soft=3):
  """a line that runs over the skin in saddles"""
  bv=skinof(n,on)
  for s in((1,-1) if mir else(1,)):
    D=V((d[0]*s,d[1],d[2])).normalized();Q=[]
    pts=[V((p[0]*s,p[1],p[2])) for p in P];W=[]
    for a,b in zip(pts,pts[1:]):c=max(1,round((b-a).length/.16));W+=[a+(b-a)*i/c for i in range(c)]
    for p in W+[pts[-1]]:
      h=bv.ray_cast(p,D,2.5)
      if h[0]:Q.append(h[0]-D*r*lift)
    if len(Q)<3:print('no run for pipe',n,P[0]);continue
    for _ in range(soft):Q=[Q[0]]+[q if (q-D*0).dot(-D)>((a+b)/2).dot(-D) else q+(-D)*(((a+b)/2-q).dot(-D)) for a,q,b in zip(Q,Q[1:],Q[2:])]+[Q[-1]]
    fin(n,tube,m,[tuple(Q[0]+D*r*2.2)]+[tuple(q) for q in Q]+[tuple(Q[-1]+D*r*2.2)],r,7,2);l=0
    for a,b in zip(Q,Q[1:]):
      l+=(b-a).length
      if l>clip:l=0;t=(b-a).normalized();x=t.cross(D).normalized();block(n,'I',[tuple(a+t*i*r*.8+x*j*r*1.9+D*e*r) for i in(1,-1) for j in(1,-1) for e in(.9,1.5)]+[tuple(a+t*i*r*.8+x*j*r*1.1-D*r*1.25) for i in(1,-1) for j in(1,-1)],.004)
def cooler(n,c,w,h,k,yaw=0,pitch=0,roll=0,mir=False,m='T',rim='D',d=.10,lean=.55,lip=.030,sit=True,on=()):
  """a louvre let into the plate: a raised rim with rounded corners, a black duct, k blades that lean"""
  for s in((1,-1) if mir else(1,)):
    M=Matrix.Translation((c[0]*s,c[1],c[2]))@Matrix.Rotation(math.radians(yaw*s),4,'Y')@Matrix.Rotation(math.radians(pitch),4,'X')@Matrix.Rotation(math.radians(roll*s),4,'Z')
    if sit: # let down square onto the skin
      bv=skinof(n,on);D=(M.to_3x3()@V((0,0,1))).normalized();Hs=[bv.ray_cast(M@V((x*w*.42,y*h*.42,-.5)),D,1.2) for x,y in((0,0),(1,1),(-1,1),(1,-1),(-1,-1))];Hs=[z for z in Hs if z[0] and z[1].dot(D)<-.3]
      if Hs:
        q=sum((z[1] for z in Hs),V()).normalized();p0=sum((z[0] for z in Hs),V())/len(Hs);e=max((z[0]-p0).dot(q) for z in Hs);p=V(c);p.x*=s;t=(p0+q*e-p).dot(q)/max(.2,-D.dot(q));p=p-D*t;x=(M.to_3x3()@V((1,0,0)));z_=-q;x=(x-z_*x.dot(z_)).normalized();y=z_.cross(x);M=Matrix.Translation(p)@Matrix((x,y,z_)).transposed().to_4x4()
    q=min(w,h)*.18;ring=lambda a,b_,e:[(a*i-(e if i>0 else -e)*(z==0),b_*j-(e if j>0 else -e)*(z==1)) for i,j,z in((-1,-1,0),(1,-1,0),(1,-1,1),(1,1,1),(1,1,0),(-1,1,0),(-1,1,1),(-1,-1,1))]
    A=ring(w/2+lip*1.5,h/2+lip*1.5,q*1.15);A2=ring(w/2+lip,h/2+lip,q);B_=ring(w/2,h/2,q*.8);bm=new();L=[[bm.verts.new(M@V((x,y,z))) for x,y in P] for P,z in((A,.03),(A,-.012),(A2,-d*.8),(B_,-d*.8),(B_,.0))]
    for a,b_ in zip(L,L[1:]+L[:1]):
      for i in range(8):bm.faces.new((a[i],a[(i+1)%8],b_[(i+1)%8],b_[i]))
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces);finish(n,bm,rim,b=.005,ang=40)
    bm=hull([M@V((x,y,z)) for x,y in B_ for z in(-.006,.03)]);finish(n,bm,'K',b=0)
    for i in range(k):
      y=-h/2+h*(i+.5)/k;g=h/k*.5;bm=hull([M@V((x*w*.498,y+a*g*.30+e*g*lean,z)) for x in(-1,1) for a in(1,-1) for z,e in((-d*.74,-.9),(-.004,.9))]);finish(n,bm,m,b=.003)
def jet(n,at,rot,r,l,k=14,mir=False,collar=True):
  """a nozzle with two rows of leaves: a gimbal ring, the actuators that close the leaves, a pale lip, a ribbed throat with the injector plate at its end"""
  L=mech.LAYER[0];mech.LAYER[0]='';q0=root(n);o=V(mech.PIVOT.get(n,(0,0,0)))
  # drawn in the small size of the frame, as bell() is
  for s in((1,-1) if mir else(1,)):
    M=E3(rot);M=(Matrix.Scale(s,3,(1,0,0))@M);A=V((at[0]*s,at[1],at[2]));T=lambda x,y,z:A+M@V((x,y,z));d=tuple(M@V((0,0,1)))
    turn(n,'DDIIIID',[(r*.42,-l*.72),(r*.70,-l*.68),(r*.74,-l*.46),(r*.94,-l*.40),(r*.94,-l*.24),(r*.80,-l*.20),(r*.70,-l*.10)],tuple(A),d,30)
    if collar:boltring(n,tuple(T(0,0,-l*.23)),d,r*.84,12,r*.045)
    turn(n,'KKKOOK',[(r*.90,l*.50),(r*.70,l*.12),(r*.56,-l*.12),(r*.44,-l*.14),(r*.18,-l*.12),(0,-l*.12)],tuple(A),d,30) # the throat, seen from behind
    turn(n,'KK',[(r*.70,-l*.15),(r*.95,l*.55)],tuple(A),d,30)
    for i in range(k):
      a=2*PI*(i+.5)/k;w=PI/k;c=lambda e,R,z:T(math.cos(a+e)*R,math.sin(a+e)*R,z)
      # leaf: broad at the root, its edges tucked under the next one
      P=[c(e*w*1.04,R,z) for e in(-1,1) for R,z in((r*.84,-l*.20),(r*.76,-l*.20),(r*1.04,l*.30),(r*.95,l*.30),(r*1.0,l*.60),(r*.94,l*.60))]+[c(0,r*1.085,l*.28),c(0,r*.90,-l*.18)]
      bm=hull(P);paint(bm,'I' if i%2 else 'D');mill(bm,r*.012,1,30);put_(n,bm,o)
      P=[c(e*w*.34,R,z) for e in(-1,1) for R,z in((r*.96,-l*.10),(r*1.06,l*.02),(r*1.13,l*.30),(r*1.02,l*.34))];bm=hull(P);paint(bm,'T' if i%2 else 'I');mill(bm,r*.010,1,30);put_(n,bm,o) # hinge strap
      if i%2==0:tube(n,'T',[tuple(c(0,r*.90,-l*.30)-0*o),tuple(c(0,r*1.02,-l*.06))],r*.035,6,1)
    turn(n,'SSS',[(r*.985,l*.585),(r*1.005,l*.60),(r*1.0,l*.63),(r*.94,l*.625)],tuple(A),d,30)
  mech.LAYER[0]=L;M=E3(rot);p=V(at)+M@V((0,0,l*.45));d=M@V((0,0,1));surf.BELL.append((n,*[round(c,3) for c in(*p,*d)],r,int(mir)))
def put_(n,bm,o):
  mech.SOFT[0]=0;emit(n,bm,None,1)
def lens(n,at,d,r,mir=False):
  """a camera under glass, in a hood"""
  for s in((1,-1) if mir else(1,)):fin(n,turn,'DIIDKGGG',[(r*1.25,-r*.8),(r*1.30,0),(r*1.18,r*.25),(r*1.0,r*.25),(r*.95,-r*.1),(r*.90,0),(r*.60,r*.16),(0,r*.24)],(at[0]*s,at[1],at[2]),(d[0]*s,d[1],d[2]),18)
def grip(n,a,b,d,r=.016,h=.07,mir=False):
  """a rung for whoever climbs on it"""
  for s in((1,-1) if mir else(1,)):
    A,B=[V((p[0]*s,p[1],p[2])) for p in(a,b)];D=V((d[0]*s,d[1],d[2])).normalized()*h;fin(n,tube,'T',[tuple(A-D*.5),tuple(A+D*.8),tuple(A+D+(B-A)*.12),tuple(B+D-(B-A)*.12),tuple(B+D*.8),tuple(B-D*.5)],r,6,2)
