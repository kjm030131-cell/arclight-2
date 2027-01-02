# swiftplate.py : the press the SWIFT's armour comes out of. A plate is drawn as it is seen: an outline, a few ridge points that stand higher, a thickness. Broad flat faces meet on hard lines; the rim is milled
BIG=dict(pelvis=(1.12,1.0,1.06),chest=(.85,.87,.90),head=(.88,.88,.88),pad=(.86,.92,.90),uarm=(1.0,1.05,1.0),farm=(1.02,1.05,1.02),palm=(.96,.96,.96),thigh=(1.20,1.0,1.20),shin=(1.24,1.27,1.24),foot=(1.14,1.08,1.14),wa=(1.05,1.05,1.05),wb=(1.08,1.08,1.05),nose=(1.05,1.05,1.05))
DRAWN=dict(BIG,chest=(.98,1.0,.98),head=(.92,.92,.92),pad=(.92,1.0,.96)) # the size these three were drawn at: they shrink with the frame under them
import numpy as np;import mech;from mech import *
import surf;from surf import bell,nozzle
from mathutils.geometry import delaunay_2d_cdt as cdt
neg=lambda c:(c[0],tuple(-x for x in c[1]))
def root(n):return DRAWN[n if n in DRAWN else n.split('.')[0].rstrip('2')]
def out(n,bm,tone=1):
  """everything here is drawn at the finished size, measured from the joint of the whole part; swift.py big() stretches what it is given, so it is given back shrunk"""
  k=root(n);o=V(mech.PIVOT.get(n,(0,0,0)));big_=[f for f in bm.faces if len(f.verts)>4]
  if big_:bmesh.ops.triangulate(bm,faces=big_) # mech.emit fans a face out from its first corner, which only holds for a convex one
  for v in bm.verts:v.co=V((v.co.x/k[0],v.co.y/k[1],v.co.z/k[2]))-o
  bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
  if bm.calc_volume(signed=True)<0:bmesh.ops.reverse_faces(bm,faces=bm.faces)
  mech.SOFT[0]=19;emit(n,bm,None,tone);mech.SOFT[0]=0
def crown(bm,amp,way=None,least=.05,ang=None):
  """sheet metal is never flat: every broad face is raised a hair in its middle and falls off towards its border, the border itself stays where it is"""
  lk=bm.faces.layers.int['k'];lm=bm.faces.layers.int['m'];bm.normal_update()
  for f in [f for f in bm.faces if f[lk]==0 and f.calc_area()>least and (way is None or f.normal.dot(way)>.25)]:
    q=f.normal.copy();c=f.calc_center_median();x=(f.verts[1].co-f.verts[0].co);x=(x-q*x.dot(q)).normalized();y=q.cross(x);P=[V(((v.co-c).dot(x),(v.co-c).dot(y))) for v in f.verts];k=len(P)
    if max(abs((v.co-c).dot(q)) for v in f.verts)>.012:continue
    A=f.calc_area();lo=[min(p[i] for p in P) for i in(0,1)];hi=[max(p[i] for p in P) for i in(0,1)];st=max(.13,math.sqrt(A)/5);E=[(P[i],P[(i+1)%k]) for i in range(k)];I=[]
    def far(p):
      m=9
      for a,b in E:d=b-a;t=max(0,min(1,(p-a).dot(d)/max(1e-9,d.length_squared)));m=min(m,(p-a-d*t).length)
      return m
    def inside(p):
      r=False
      for a,b in E:
        if (a.y>p.y)!=(b.y>p.y) and p.x<(b.x-a.x)*(p.y-a.y)/(b.y-a.y)+a.x:r=not r
      return r
    nx=int((hi[0]-lo[0])/st)+1;ny=int((hi[1]-lo[1])/st)+1
    for i in range(nx+1):
      for j in range(ny+1):
        p=V((lo[0]+(i+.5*(j%2))*st,lo[1]+j*st))
        if inside(p) and far(p)>st*.33:I.append((p,far(p)))
    if not I:continue
    R=max(d for _,d in I);h=min(amp,R*.11);vs,_,fs,ov,_,_=cdt(P+[p for p,_ in I],[(i,(i+1)%k) for i in range(k)],[list(range(k))],1,1e-6)
    if any(not o for o in ov):continue
    V_=[]
    for v,o in zip(vs,ov):
      if o[0]<k:V_.append(f.verts[o[0]])
      else:u=min(1,I[o[0]-k][1]/max(R,1e-6));V_.append(bm.verts.new(c+x*v.x+y*v.y+q*h*u*(2-u)))
    m=f[lm];bm.faces.remove(f)
    for t in fs:
      try:g=bm.faces.new([V_[i] for i in t])
      except ValueError:continue
      g[lm]=m;g[lk]=0
  bm.normal_update()
CROWN=[.017]
def finish(n,bm,m,cuts=(),mats='',b=.022,gap=.022,tone=1,ang=16,way=None,even=2.0):
  """cut: (point, way). Pieces come in order, each in its own stuff; '.' leaves one out"""
  L=[bm]
  for p,q in cuts:
    p=V(p);q=V(q).normalized();K=[]
    for x in L[:-1]:K.append(x)
    y=L[-1]
    for w in(1,-1):
      z=y.copy();half(z,p-q*w*gap/2,q*w);K.append(z)
    y.free();L=K
  for i,x in enumerate(L):
    c=mats[min(i,len(mats)-1)] if mats else m
    if c=='.' or len(x.faces)<4:x.free();continue
    paint(x,c);bmesh.ops.remove_doubles(x,verts=x.verts,dist=1e-4);bmesh.ops.dissolve_limit(x,angle_limit=math.radians(even),verts=x.verts,edges=x.edges);box=[max(abs(a) for a in v.co) for v in x.verts];lim=max(box)+.08
    if CROWN[0] and c in 'ABC':crown(x,CROWN[0],way)
    for k in(1,.5,.25,0):
      y=x.copy();mill(y,b*k,2,ang)
      if all(max(abs(a) for a in v.co)<lim for v in y.verts):break
      y.free()
    x.free();out(n,y,tone)
def bow(O,least=8,most=42,k=3):
  """an outline drawn with a spline where it only bends, and left sharp where it turns"""
  o=[];n=len(O);O=[tuple((*p,0)[:3]) for p in O]
  for i in range(n):
    a,p,c=[np.array(q,float) for q in(O[i-1],O[i],O[(i+1)%n])];u=p[:2]-a[:2];w=c[:2]-p[:2];lu,lw=np.linalg.norm(u),np.linalg.norm(w);t=math.degrees(math.acos(max(-1,min(1,float(u@w)/max(1e-9,lu*lw)))))
    if not least<t<most:o.append(tuple(p));continue
    r=min(lu,lw)*.44;A=p-(p-a)*r/lu;B=p+(c-p)*r/lw;M=p+((A+B)/2-p)*.16 # a little outside the corner, so the plate keeps its size
    for j in range(k+1):x=j/k;o.append(tuple(A*(1-x)**2+M*2*x*(1-x)+B*x*x))
  return o
def plate(n,m,O,R=(),t=.09,at=(0,0,0),yaw=0,pitch=0,roll=0,cuts=(),mats='',b=.026,mir=False,under=True,gap=.030,tone=1,hole=(),crisp=False):
  """O: outline (u,v,h) as seen from outside, h how far the corner stands out; R: lines of points that stand higher, the ridges. Faces -z; yaw -90 looks out to the side (u runs aft), 180 looks back"""
  if R and not isinstance(R[0][0],(tuple,list)):R=[R]
  if not crisp:O=bow(O)
  P=[tuple((*p,0)[:3]) for p in O]+[tuple(p) for r in R for p in r];k=len(O);E=[(i,(i+1)%k) for i in range(k)];j=k
  for r in R:E+=[(j+i,j+i+1) for i in range(len(r)-1)];j+=len(r)
  vs,es,fs,ov,oe,of=cdt([V(p[:2]) for p in P],E,[list(range(k))],1,1e-5);H=[P[a[0]][2] if a else None for a in ov]
  M=Matrix.Translation(at)@Matrix.Rotation(math.radians(yaw),4,'Y')@Matrix.Rotation(math.radians(pitch),4,'X')@Matrix.Rotation(math.radians(roll),4,'Z')
  def make(d,t,s,sh=0):
    bm=new();c=V((sum(p[0] for p in O)/k,sum(p[1] for p in O)/k));T=[bm.verts.new((v.x+(c.x-v.x)*sh,v.y+(c.y-v.y)*sh,-(h-d))) for v,h in zip(vs,H)];B=[bm.verts.new((v.x+(c.x-v.x)*(sh+.05),v.y+(c.y-v.y)*(sh+.05),-(h-d-t))) for v,h in zip(vs,H)];cnt={}
    for f in fs:
      bm.faces.new([T[i] for i in f]);bm.faces.new([B[i] for i in reversed(f)])
      for a,b_ in zip(f,f[1:]+f[:1]):cnt[(a,b_)]=1
    for a,b_ in cnt:
      if (b_,a) not in cnt:bm.faces.new((T[b_],T[a],B[a],B[b_]))
    bm.transform(M)
    if s<0:bm.transform(Matrix.Scale(-1,4,(1,0,0)))
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    for h in hole:paint(bm,m);bm=carve(bm,hull([(Matrix.Scale(s,4,(1,0,0))@M)@V(p) for p in h]))
    return bm
  for s in((1,-1) if mir else(1,)):
    X=[(tuple((M@V((*p,0)[:3]))[i]*(s if i==0 else 1) for i in range(3)),tuple((M.to_3x3()@V((*q,0)[:3]))[i]*(s if i==0 else 1) for i in range(3))) for p,q in cuts]
    w=M.to_3x3()@V((0,0,-1));w.x*=s
    if cuts and under:u=make(.03,t*.8,s,.03);paint(u,'K');out(n,u,.8)
    finish(n,make(0,t,s),m,X,mats,b,gap,tone,way=w,even=3.0)
def twin(R,w,k=.94):
  """one ridge drawn apart into two: the plate gets a level face down its middle and a clean break each side of it"""
  return [[(x+e*q,y,h*k) for (x,y,h),q in zip(R,w)] for e in(-1,1)]
def block(n,m,pts,b=.03,cuts=(),mats='',mir=False,hole=(),ins=(),core=True,gap=.024,tone=1):
  """a closed body: pts wrapped tight. ins: (way, rim, depth, stuff) a sunk field on the broadest face that looks that way"""
  for s in((1,-1) if mir else(1,)):
    T=lambda p:V((p[0]*s,p[1],p[2]));bm=hull([T(p) for p in pts])
    for h in hole:paint(bm,m);bm=carve(bm,hull([T(p) for p in h]))
    for w,r,d,*c in ins:paint(bm,m);sink(bm,T(w),r,d,None)
    finish(n,bm,m,[(tuple(T(p)),tuple(T(q))) for p,q in cuts],mats,b,gap,tone)
def form(n,m,S,b=.03,cuts=(),mats='',mir=False,ins=(),gap=.024,tone=1,ang=22,ax='y',swell=.030,hard=()):
  """a body drawn through rings of corners, one ring above the other. The corners are joined by splines, so the long lines flow; across, every side is a shallow arch between two clean edges.
  S: [(height, [(x,z)..])..]; a height may be a function of (x,z) for a slanted end. hard: rings where the flow breaks on purpose"""
  for s in((1,-1) if mir else(1,)):
    k=len(S[0][1]);Z=lambda y,x,z:y(x,z) if callable(y) else y;G=np.array([[(x,Z(y,x,z),z) for x,z in R] for y,R in S],float);n_=len(G);h=[float(np.mean(np.abs(G[i+1,:,1]-G[i,:,1]))) or 1e-3 for i in range(n_-1)]
    def tang(i,side):
      if i==0:return (G[1]-G[0])/h[0]
      if i==n_-1:return (G[-1]-G[-2])/h[-1]
      a=(G[i]-G[i-1])/h[i-1];c=(G[i+1]-G[i])/h[i]
      if i in hard:return a if side<0 else c
      q=(a*h[i]+c*h[i-1])/(h[i]+h[i-1]);lim=3*np.minimum(np.abs(a),np.abs(c));flat=a*c<=0;q=np.clip(q,-lim,lim);q[...,[0,2]]=np.where(flat[...,[0,2]],q[...,[0,2]]*.35,q[...,[0,2]]);return q
    rows=[]
    for i in range(n_-1):
      st=max(1,min(4,round(h[i]/.22)));D0,D1=tang(i,1),tang(i+1,-1)
      for j in range(st+(i==n_-2)):u=j/st;rows.append(G[i]*(2*u**3-3*u*u+1)+D0*h[i]*(u**3-2*u*u+u)+G[i+1]*(3*u*u-2*u**3)+D1*h[i]*(u**3-u*u))
    bm=new();W=[];cw=None
    for r,g in enumerate(rows):
      c=g.mean(0);q=[]
      for i in range(k):
        p,e=g[i],g[(i+1)%k];d=e-p;L=math.hypot(d[0],d[2]);nn=np.array([d[2],0,-d[0]])/max(L,1e-9)
        if nn@((p+e)/2-c)<0:nn=-nn
        end=1 if 0<r<len(rows)-1 else .6;q.append(p)
        if L>.16:q.append((p+e)/2+nn*min(swell,L*.055)*end)
        else:q.append((p+e)/2)
      W.append([bm.verts.new((v[0]*s,v[1],v[2]) if ax=='y' else (v[0]*s,v[2],v[1])) for v in q])
    for a,c in zip(W,W[1:]):
      for i in range(2*k):
        q=[a[i],a[(i+1)%(2*k)],c[(i+1)%(2*k)],c[i]]
        if len(set(q))==4:bm.faces.new(q)
    bm.faces.new(W[0]);bm.faces.new(W[-1]);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-4);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);paint(bm,m)
    for w,r,d,c in ins:sink(bm,V((w[0]*s,w[1],w[2])),r,d,c)
    finish(n,bm,m,[((p[0]*s,p[1],p[2]),(q[0]*s,q[1],q[2])) for p,q in cuts],mats or m,b,gap,tone,ang,way=V(),even=.05)
def oct8(a,b,zf,xo,z1,z2,c,zb,xi,w1=None):
  """a limb seen from above: flat front from -a to b, outer flank at xo from z1 to z2, flat back of half width c, inner flank at -xi"""
  return [(-a,zf),(b,zf),(xo,z1),(xo*.985,z2),(c,zb),(-c*.9,zb),(-xi*.985,z2),(-xi,z1)]
def sec(L):
  """a limb block from (y, x0,x1, z0,z1, chamfer)"""
  return [(x,y,z) for y,a,b,c,d,e in L for x,z in((a+e,c),(b-e,c),(b,c+e),(b,d-e),(b-e,d),(a+e,d),(a,d-e),(a,c+e))]
def vent(n,c,w,h,k,yaw=0,pitch=0,mir=False,m='B',d=.10):
  """a dark well with k slats across it"""
  for s in((1,-1) if mir else(1,)):
    M=Matrix.Translation((c[0]*s,c[1],c[2]))@Matrix.Rotation(math.radians(yaw*s),4,'Y')@Matrix.Rotation(math.radians(pitch),4,'X')
    def bx(a,x0,x1,y0,y1,z0,z1,b):
      bm=hull([M@V((x,y,z)) for x in(x0,x1) for y in(y0,y1) for z in(z0,z1)]);finish(n,bm,a,b=b)
    bx('K',-w/2,w/2,-h/2,h/2,-.004,d,.0)
    for i in range(k):
      y=-h/2+h*(i+.5)/k;q=h/k*.33;bm=hull([M@V(p) for p in [(a*w*.47,y+q,-.012) for a in(-1,1)]+[(a*w*.47,y-q*.4,-.035) for a in(-1,1)]+[(a*w*.47,y-q,-.02) for a in(-1,1)]+[(a*w*.47,y+q*.6,.05) for a in(-1,1)]+[(a*w*.47,y-q,.05) for a in(-1,1)]]);finish(n,bm,m,b=.006)
# ---- the machine ---------------------------------------------------------------------------------------------------------------------------
def thigh():
  n='thigh'
  # one body: full under the hip, drawn in to the knee, its lower edge cut up towards the back so that the leg can fold
  O=oct8;R=[(-.36,O(.26,.30,-.60,.52,-.34,.34,.30,.52,.44)),(-.92,O(.34,.42,-.95,.74,-.44,.46,.40,.76,.58)),(-1.62,O(.35,.45,-1.00,.82,-.46,.46,.40,.76,.62)),(-2.45,O(.31,.40,-.86,.74,-.38,.40,.34,.62,.56)),(-3.10,O(.27,.33,-.74,.60,-.32,.34,.30,.52,.50))]
  form(n,'A',R,.035,cuts=[((0,-2.52,0),(0,-1,.46)),((0,-2.60,0),(0,-1,.46)),((0,-2.74,0),(0,-1,.46))],mats='AAC.',ins=[((0,1,0),.07,.10,'K')])
  # plates that ride on it: the front shield, the dark flank, the plate behind
  plate(n,'A',[(-.27,-.62,.0),(.33,-.62,.0),(.40,-1.20,.03),(.33,-2.20,-.08),(.05,-2.62,-.14),(-.24,-2.20,-.08),(-.30,-1.20,.03)],twin([(.03,-.86,.08),(.04,-2.2,.01)],[.17,.11],1),.14,(0,0,-1.045),cuts=[((0,-1.86),(.16,-1))],mats='AA')
  plate(n,'C',[(-.40,-.62,-.02),(.06,-.80,.03),(.34,-1.35,.03),(.20,-2.18,-.04),(-.10,-2.46,-.08),(-.36,-1.70,.0)],[(-.10,-1.1,.05),(-.08,-1.9,.02)],.13,(.838,0,0),-90)
  plate(n,'C',[(-.34,-.74,.0),(.34,-.74,.0),(.38,-1.5,.0),(.24,-2.15,-.08),(-.24,-2.15,-.08),(-.38,-1.5,.0)],[(0,-1.,.06),(0,-1.9,-.01)],.13,(0,0,.822),180)
def shin():
  n='shin'
  O=oct8
  # the dark body of the leg, slim: everything white is hung on it
  form(n,'C',[(-.50,O(.30,.32,-.52,.50,-.30,.34,.30,.56,.46)),(-1.20,O(.36,.40,-.70,.64,-.50,.46,.34,.74,.58)),(-2.20,O(.36,.40,-.70,.62,-.52,.42,.32,.62,.58)),(-3.30,O(.28,.30,-.50,.50,-.26,.32,.28,.46,.48))],.03)
  # the calf: two full shells that close round the back of the leg, broadest a third of the way down, open between them for the burner
  C=[(lambda x,z:-.66-.30*max(z,0),[(.50,-.16),(.76,-.14),(.90,.20),(.80,.86),(.34,1.02),(.20,.70)]),(-1.42,[(.66,-.44),(1.0,-.36),(1.20,.22),(1.06,1.10),(.38,1.36),(.24,.76)]),(-3.05,[(.42,-.52),(.64,-.38),(.74,.16),(.66,.62),(.34,.78),(.22,.54)])]
  form(n,'A',C,.03,cuts=[((0,-2.28,0),(0,-1,.22))],mats='AA',ins=[((0,1,0),.06,.10,'K')])
  form(n,'A',[(y,[(-x*.80,z) for x,z in r]) for y,r in C],.03,cuts=[((0,-2.28,0),(0,-1,.22))],mats='AA',ins=[((0,1,0),.06,.10,'K')])
  # the long face down the front: a keel that starts under the knee and ends on the ankle guard
  plate(n,'A',[(-.26,-.52,.02),(.28,-.52,.02),(.50,-1.05,.02),(.52,-1.70,.03),(.30,-2.62,.03),(.0,-3.02,.02),(-.28,-2.62,.03),(-.48,-1.70,.03),(-.46,-1.05,.02)],twin([(.01,-.80,.27),(.01,-1.58,.37),(.01,-2.56,.21)],[.13,.21,.10],1),.12,(0,0,-.74),cuts=[((0,-1.16),(0,-1))],mats='AA')
  plate(n,'C',[(-.11,-1.72,.36),(.13,-1.72,.36),(.15,-2.1,.27),(.06,-2.52,.20),(-.04,-2.52,.20),(-.13,-2.1,.27)],[(.01,-1.85,.40),(.01,-2.4,.26)],.08,(0,0,-.765))
  # ankle guard: the leg opens again into a collar that stands over the foot
  form(n,'A',[(-2.86,O(.24,.26,-.58,.46,-.30,.36,.28,.52,.44)),(-3.30,O(.30,.33,-.74,.60,-.38,.42,.32,.62,.56)),(-3.98,O(.38,.42,-1.00,.80,-.52,.50,.38,.74,.74)),(lambda x,z:-4.22-.16*z,O(.34,.38,-.98,.76,-.50,.48,.36,.70,.70))],.03,cuts=[((0,-3.84,0),(0,-1,-.20))],mats='AA',ins=[((0,-1,0),.055,.62,'K')])
  plate(n,'C',[(-.20,-3.36,.79),(.23,-3.36,.79),(.29,-3.72,.93),(.18,-4.02,1.03),(-.15,-4.02,1.03),(-.26,-3.72,.93)],[(.015,-3.5,.87),(.015,-3.95,1.04)],.12)
  for q in(0,1,2):block(n,'K',[(x,-3.50-q*.13+e,-.80-.05*q-z) for x in(-.11,.14) for e in(.0,.05) for z in(0,.09)],.0)
  # a long blade each side of the heel: fins for the flight form, heat shields for the burner
  for s in(1,-1):
    o=(.50 if s>0 else -.44)
    plate(n,'A',[(-.30,-2.10,.0),(.18,-1.92,.04),(.46,-2.75,.05),(.40,-3.90,.03),(.08,-5.05,.0),(-.22,-3.85,.0),(-.40,-2.85,.0)],[(.06,-2.35,.10),(.06,-3.0,.15),(.08,-4.1,.09)],.07,(o,0,.98),-90 if s>0 else 90,cuts=[((0,-2.62),(.45 if s>0 else -.45,-1))],mats='CA') if s>0 else plate(n,'A',[(.30,-2.10,.0),(-.18,-1.92,.04),(-.46,-2.75,.05),(-.40,-3.90,.03),(-.08,-5.05,.0),(.22,-3.85,.0),(.40,-2.85,.0)],[(-.06,-2.35,.10),(-.06,-3.0,.15),(-.08,-4.1,.09)],.07,(o,0,.98),90,cuts=[((0,-2.62),(-.45,-1))],mats='CA')
    block(n,'D',[(o+x,y,z) for x in(-.10,.04) for y in(-2.9,-2.4) for z in(.50,1.02)],.02)
  # outer shield on its arm: a long kite that stands off the calf
  f='shin.flap'
  plate(f,'A',[(-.42,-.72,.0),(.16,-.30,.02),(.62,-.95,.02),(.66,-2.10,.02),(.20,-4.05,.0),(-.30,-2.95,.0),(-.58,-1.70,.0)],twin([(.06,-.78,.17),(.06,-1.66,.25),(.10,-3.0,.14)],[.12,.24,.10],1),.09,(1.36,0,.22),-90,0,7,cuts=[((0,-1.18),(.50,-1)),((0,-1.36),(.50,-1))],mats='CBA')
  plate(f,'C',[(-.34,-.90,.0),(.34,-.80,.0),(.46,-1.9,.0),(.14,-3.3,.0),(-.20,-2.7,.0),(-.42,-1.7,.0)],[(0,-1.2,.05),(.04,-2.5,.05)],.06,(1.26,0,.22),90,0,-7)
  block(f,'D',[(x,y,z) for x in(1.06,1.34) for y in(-1.95,-1.30) for z in(.02,.40)],.025)
  # the cowl over the burner
  b='shin.back'
  plate(b,'C',[(-.26,-.66,-.04),(.26,-.66,-.04),(.33,-1.15,.0),(.33,-1.85,.03),(.16,-2.35,-.02),(-.16,-2.35,-.02),(-.33,-1.85,.03),(-.33,-1.15,.0)],[(0,-.9,.10),(0,-1.9,.13)],.09,(0,0,1.28),180)
  block(b,'D',[(x,y,z) for x in(-.12,.12) for y in(-.98,-.74) for z in(.70,1.28)],.02)
  # the knee: it stands up before the joint
  k='shin.knee'
  # a faceted cap: a level face, cheeks that fall away to the joint, a dark boss let in, and the collar it is bolted to
  plate(k,'A',[(-.19,.60,.05),(.21,.60,.05),(.45,.28,-.10),(.47,-.16,-.14),(.25,-.74,.02),(-.23,-.74,.02),(-.45,-.16,-.14),(-.43,.28,-.10)],twin([(.01,.42,.28),(.01,-.30,.30)],[.20,.24],1),.15,(0,0,-.72),b=.030,cuts=[((0,-.42),(0,-1))],mats='AA')
  plate(k,'C',[(-.12,.34,.275),(.14,.34,.275),(.17,.02,.29),(.10,-.20,.295),(-.08,-.20,.295),(-.15,.02,.29)],[(.01,.24,.315),(.01,-.10,.325)],.07,(0,0,-.742),b=.012)
  form(k,'C',[(.44,[(-.16,-.76),(.18,-.76),(.30,-.62),(.30,-.50),(-.28,-.50),(-.28,-.62)]),(.20,[(-.30,-.74),(.32,-.74),(.47,-.60),(.47,-.42),(-.45,-.42),(-.45,-.60)]),(-.30,[(-.30,-.74),(.32,-.74),(.46,-.60),(.46,-.44),(-.44,-.44),(-.44,-.60)]),(-.62,[(-.16,-.70),(.18,-.70),(.28,-.60),(.26,-.50),(-.24,-.50),(-.26,-.60)])],.02)
  block(k,'D',[(x,y,z) for x in(-.30,.30) for y in(-.25,.30) for z in(-.56,-.24)],.02)
  block(n,'D',[(x,y,z) for x in(-.13,.13) for y,z in((-1.95,.50),(-2.55,.50),(-2.10,.95),(-2.45,1.0))],.03);bell('shin.jet',(0,-.08,.08),(PI/2-.74,0,0),.31,.66) # on a gimbal: folded for flight it turns until it looks straight aft
def foot():
  n='foot'
  block(n,'C',[(s*x,-1.08,z) for s in(1,-1) for x,z in((.60,-.86),(.66,-.2),(.62,.55),(.42,1.36))]+[(s*x,y,z) for s in(1,-1) for x,y,z in((.58,-.84,-.86),(.64,-.80,-.1),(.58,-.72,.55),(.34,-.62,1.30),(.30,-.40,.95))],.03)
  # instep: a steep white wedge with a flat down the middle
  block(n,'A',[(s*x,y,z) for s in(1,-1) for x,y,z in((.24,.16,-.46),(.34,.08,-.30),(.26,-.50,-1.22),(.50,-.62,-1.06),(.60,-.80,-.98),(.64,-.80,.10),(.50,-.10,.18),(.26,-.78,-1.26))],.03,cuts=[((0,-.34,0),(0,-1,.42))],mats='AA',hole=[[(x,y,z) for x in(-.40,.40) for y in(-.20,.6) for z in(-.34,.6)]])
  plate(n,'A',[(-.52,-.05,.02),(.12,.17,.02),(.46,.02,.0),(.42,-.50,.02),(-.10,-.84,.06),(-.60,-.60,.0)],[(-.14,-.08,.15),(-.06,-.52,.15)],.08,(.60,0,0),-90,mir=True)
  plate(n,'A',[(-.26,-.34,0),(.26,-.34,0),(.38,-.62,0),(0,-.92,.04),(-.40,-.55,0)],[(0,-.48,.10),(0,-.74,.11)],.07,(0,0,1.12),180,pitch=-18)
  f='foot.toe'
  block(f,'C',[(s*x,y,z) for s in(1,-1) for x,y,z in((.58,-1.08,-.88),(.52,-1.08,-1.75),(.24,-1.08,-2.52),(.54,-.72,-.90),(.44,-.80,-1.70),(.18,-.96,-2.50))],.03)
  block(f,'A',[(s*x,y,z) for s in(1,-1) for x,y,z in((.38,-.50,-1.02),(.20,-.46,-1.06),(.46,-.76,-1.0),(.34,-.82,-1.72),(.14,-.72,-1.70),(.10,-.90,-2.16),(.36,-.84,-1.0))],.025)
  nozzle(n,(0,-.955,.52),(0,-1,0),.12);nozzle(n,(.42,-.62,.35),(1,-.2,.2),.06,mir=True)
def pelvis():
  n='pelvis'
  block(n,'C',[(s*x,y,z) for s in(1,-1) for x,y,z in((.52,1.0,-.52),(1.02,.84,-.48),(1.06,.25,-.50),(.40,-.55,-.50),(.52,1.0,.50),(1.02,.84,.56),(1.06,.2,.58),(.40,-.55,.44))],.035)
  plate(n,'A',[(-.40,.86,.0),(.40,.86,.0),(.48,.34,-.04),(.30,-.75,.02),(.0,-1.95,.08),(-.30,-.75,.02),(-.48,.34,-.04)],twin([(0,.66,.28),(0,.02,.38),(0,-.95,.28)],[.15,.19,.08],1),.10,(0,0,-.58),cuts=[((0,.30),(0,-1))],mats='AA')
  block(n,'D',[(x,y,z) for x in(-.16,.16) for y,z in((.6,-.70),(-.9,-.62),(.6,-.4),(-.9,-.3))],.02)
  vent(n,(.68,.58,-.53),.30,.26,3,0,0,True,'I')
  plate(n,'C',[(-.46,.86,0),(.46,.86,0),(.40,-.10,.02),(.0,-.85,.10),(-.40,-.10,.02)],[(0,.6,.16),(0,-.2,.18)],.08,(0,0,.62),180)
  for f,z0 in(('pelvis.skf',-.46),('pelvis.skb',.46)): # the ears their hinge pins turn in
    o=mech.PIVOT[f]
    for x in(-.155,.155):block(n,'D',[(o[0]+x+q,y,z) for q in(-.030,.030) for y,z in((o[1]-.16,z0),(o[1]+.14,z0),(o[1]-.07,o[2]*1.06),(o[1]+.07,o[2]*1.06))],.010,mir=True)
  # two narrow blades beside the keel
  f='pelvis.skf'
  plate(f,'C',[(.46,.62,.0),(.98,.66,-.04),(1.06,.10,-.10),(.92,-.72,-.04),(.66,-1.55,.04),(.46,-.80,.0)],twin([(.74,.40,.13),(.76,-.30,.17),(.70,-1.05,.11)],[.13,.14,.07],1),.08,(0,0,-.92),cuts=[((.7,.12),(.15,-1))],mats='AC')
  block('pelvis.skb','D',[(-x,y,z) if 0 else (x,y,z) for x in(.60,.98) for y in(.05,.45) for z in(.70,.98)],.02)
  # the long kite on the hip: it stands off the thigh, half turned to the front
  f='pelvis.sks'
  plate(f,'A',[(-.40,.42,.0),(.30,.56,.02),(.74,.02,.02),(.78,-1.10,.03),(.24,-3.05,.02),(-.30,-1.85,.0),(-.62,-.80,-.02),(-.66,-.04,.0)],twin([(.0,.22,.11),(.06,-.62,.17),(.16,-1.95,.13)],[.16,.26,.11],1),.085,(1.95,.02,-.02),-66,13,12,cuts=[((.1,-1.75),(.30,-1))],mats='AC')
  plate(f,'C',[(-.24,.30,.0),(.50,.40,.0),(.86,-.10,.0),(.78,-1.30,.0),(.42,-2.45,.0),(-.06,-1.2,.0)],[(.30,.1,.05),(.40,-1.1,.08)],.07,(1.91,.0,.34),-112,13,-8)
  block(f,'D',[(x,y,z) for x in(1.34,1.78) for y in(-.20,.22) for z in(-.14,.22)],.02)
  f='pelvis.skb'
  plate(f,'A',[(-1.30,.66,-.05),(-.34,.70,.0),(-.28,-.35,.02),(-.62,-1.72,.08),(-1.06,-1.05,.0),(-1.36,-.15,-.06)],twin([(-.80,.40,.15),(-.76,-.95,.17)],[.22,.12],1),.08,(0,0,.92),180,cuts=[((-.7,-.92),(.15,-1))],mats='AC')
INT=((.735,3.54),(1.135,3.40),(.985,2.945),(.650,2.815)) # the mouth, as seen from ahead: it follows the break lines of the breast plate
def intake(n):
  """a deep mouth let into the breast: a thin raised rim, a black duct behind it, three swept guide vanes that stand in it"""
  q=np.linalg.lstsq(np.array([(x,y,1.) for x,y in((.66,3.66),(1.24,3.46),(1.06,2.86),(.56,2.66))]),np.array([.38,.28,.16,.24]),rcond=None)[0];Z=lambda x,y:-.94-(q[0]*x+q[1]*y+q[2])
  c=V((sum(x for x,_ in INT)/4,sum(y for _,y in INT)/4));R=lambda k:[tuple(c+(V(p)-c)*k) for p in INT];In,Out=R(.98),R(1.20)
  for i in range(4): # the rim, a little proud of the plate, its inner side falls away into the duct
    a,b_=In[i],In[(i+1)%4];d,e=Out[i],Out[(i+1)%4];P=[(x,y,Z(x,y)-.035) for x,y in(a,b_)]+[(x,y,Z(x,y)-.012) for x,y in(d,e)]+[(x,y,Z(x,y)+.05) for x,y in(a,b_,d,e)]+[(c.x+(x-c.x)*.96,c.y+(y-c.y)*.96,Z(x,y)+.20) for x,y in(a,b_)];block(n,'D',P,.010,mir=True)
  block(n,'K',[(x,y,Z(x,y)+z) for x,y in R(1.16) for z in(.17,.36)],0,mir=True)
  L=lambda t:(V(INT[0]).lerp(V(INT[3]),t),V(INT[1]).lerp(V(INT[2]),t))
  for t in(.24,.50,.76):
    a,b_=L(t);u=.030;P=[]
    for x,y in(a,b_):P+=[(x,y+u,Z(x,y)-.004),(x,y+u-.060,Z(x,y)+.012),(x,y-.050,Z(x,y)+.19),(x,y-.095,Z(x,y)+.19)]
    block(n,'I',P,.010,mir=True)
def chest():
  n='chest'
  # breasts: two dark wedges that turn away to the sides, a vent in each
  plate(n,'C',[(.36,4.02,-.02),(1.40,4.06,-.20),(1.74,3.66,-.42),(1.52,3.02,-.50),(.94,2.36,-.34),(.36,2.16,.0)],[(.66,3.66,.38),(1.24,3.46,.28),(1.06,2.86,.16),(.56,2.66,.24)],.10,(0,0,-.94),mir=True,hole=[[(x,y,z) for x,y in INT for z in(-.9,.05)]])
  intake(n)
  plate(n,'C',[(-.52,3.70,.04),(.60,3.66,.02),(.92,3.05,.0),(.50,2.15,-.42),(-.20,2.10,-.42),(-.58,2.80,-.02)],[(-.1,3.2,.17),(.2,2.75,.10)],.09,(1.52,0,0),-90,mir=True)
  # collar: white, from the neck out over the shoulder, a sharp front edge
  block(n,'A',[(.40,4.46,-.40),(.42,4.56,.30),(1.66,4.44,-.30),(1.70,4.44,.34),(.34,3.84,-1.34),(1.36,4.06,-1.10),(1.78,4.04,-.56),(1.80,4.06,.36),(.34,3.74,-1.00),(1.3,3.94,-.95),(.40,4.05,.36),(.40,3.72,-.8)],.03,mir=True,cuts=[((1.02,0,0),(1,0,.25))],mats='AA')
  block(n,'C',[(s*x,y,z) for s in(1,-1) for x,y,z in((.38,4.38,-.20),(.30,3.95,-1.02),(.38,4.48,.34),(.3,4.0,.3))],.02)
  # back
  plate(n,'C',[(-1.30,4.20,0),(1.30,4.20,0),(1.46,3.40,-.04),(1.0,2.20,-.10),(-1.0,2.20,-.10),(-1.46,3.40,-.04)],[(-.4,3.8,.12),(-.34,2.7,.12)],.09,(0,0,.80),180)
  # waist: a dark core as broad as the hips, and on it three rows of lapped plates a side that close round it, each row tucked under the one above
  for y,w,z in((2.26,1.00,-.72),(1.84,.90,-.64),(1.50,.80,-.52)):
    block(n,'D',[(s*x,a,b) for s in(1,-1) for a in(y+.20,y-.16) for x,b in((w*.45,z),(w*.86,z+.16),(w,z+.44),(w,.36),(w*.7,.56))],.03)
  def lap(m,w0,w1,z0,z1,top,low):
    # one plate of the row: corners from beside the keel round to the flank, upper edge and lower edge each given as heights there
    R=lambda w,z,h:[(.24,h[0],z-.02),(w*.62,h[1],z+.06),(w,h[2],z+.50),(w,h[3],.22),(w-.16,h[3],.24),(w*.56,h[1],z+.34),(.24,h[0],z+.22)]
    block(n,m,R(w0,z0,top)+R(w1,z1,low),.035,mir=True)
  lap('A',1.24,1.15,-.88,-.84,(2.30,2.30,2.26,2.26),(1.62,1.72,1.92,1.98))
  lap('A',1.13,1.03,-.80,-.70,(1.58,1.68,1.87,1.93),(1.35,1.36,1.47,1.52))
  block(n,'C',[(x,y,b) for y in(1.84,1.44) for x,b in((1.08-(y<1.6)*.1,.10),(1.10-(y<1.6)*.1,.46),(.70,.72),(.22,.76),(.22,.5),(.8,.2))],.035,mir=True)
  # the keel: white, from the throat to the belly. It is the pilot's door, in two leaves: the upper one lifts for the pilot, both swing in for the nose wheel
  f='chest.hatch'
  plate(f,'A',[(-.30,3.86,.0),(.30,3.86,.0),(.60,3.40,-.06),(.455,2.645,-.02),(.165,2.645,.365),(-.165,2.645,.365),(-.455,2.645,-.02),(-.60,3.40,-.06)],twin([(0,3.70,.26),(0,3.16,.48),(0,2.72,.395)],[.16,.23,.175],1),.12,(0,0,-1.16))
  plate(f,'C',[(-.13,3.74,.26),(.13,3.74,.26),(.17,3.36,.40),(.0,2.92,.54),(-.17,3.36,.40)],[(0,3.60,.36),(0,3.2,.53)],.08,(0,0,-1.185),b=.012)
  # its inner side: a pressed pan with ribs, the seal round it, two bolts that lock into the sill, a handle
  block(f,'D',[(s*x,y,z) for s in(1,-1) for x,y in((.20,3.70),(.31,3.58),(.31,2.82),(.24,2.70)) for z in(-1.30,-1.07)],.02)
  for y in(2.86,3.06,3.26,3.46):block(f,'I',[(s*.27,y+e,z) for s in(1,-1) for e in(-.028,.028) for z in(-1.10,-1.035)],.010)
  for s in(1,-1):
    block(f,'T',[(s*x,y,z) for x in(.10,.15) for y in(2.655,2.80) for z in(-1.11,-1.05)],.008);block(f,'H',[(s*x,y,z) for x in(.285,.315) for y in(2.76,3.60) for z in(-1.10,-1.03)],.008)
  block(f,'T',[(s*.09,3.16+e,z) for s in(1,-1) for e in(-.014,.014) for z in(-1.03,-.985)],.006)
  for s in(1,-1):block(f,'T',[(s*x,3.16+e,z) for x in(.07,.09) for e in(-.014,.014) for z in(-1.10,-1.0)],.005)
  f='chest.step'
  plate(f,'A',[(.453,2.60,-.02),(.0,1.42,.06),(-.453,2.60,-.02),(-.160,2.60,.358),(.160,2.60,.358)],twin([(0,2.52,.345),(0,2.20,.285)],[.145,.085],1),.10,(0,0,-1.16))
  block(f,'D',[(s*x,y,z) for s in(1,-1) for x,y in((.36,2.56),(.27,2.24),(.06,1.66)) for z in(-1.22,-1.055)],.018)
  bell(n,(1.18,1.96,1.14),(1.06,0,0),.34,.72,True)
def head():
  n='head'
  # the crown: a dark wedge that runs from the brow back over the skull and ends in a point
  form(n,'C',[(-.90,[(-.07,.52),(.07,.52),(.09,.62),(-.09,.62)]),(-.62,[(-.15,.50),(.15,.50),(.15,.86),(-.15,.86)]),(-.25,[(-.19,.50),(.19,.50),(.17,1.05),(-.17,1.05)]),(.25,[(-.20,.50),(.20,.50),(.16,1.14),(-.16,1.14)]),(.72,[(-.17,.60),(.17,.60),(.12,1.12),(-.12,1.12)]),(1.16,[(-.08,.84),(.08,.84),(.05,1.02),(-.05,1.02)])],.016,ax='z')
  block(n,'D',[(x,y,z) for x in(-.05,.05) for y,z in((.95,-.44),(1.00,-.44),(1.12,-.18),(1.06,-.10))],.01) # the eye of the rear-view camera rides in here
  # the helm: one shell each side, its lower edge is the upper edge of the visor
  for s in(1,-1):
    form(n,'A',[(-.84,[(s*.10,.50),(s*.17,.515),(s*.17,.60),(s*.10,.63)]),(-.52,[(s*.14,.50),(s*.38,.565),(s*.35,.74),(s*.17,.84)]),(-.16,[(s*.14,.50),(s*.50,.62),(s*.44,.84),(s*.19,1.00)]),(.28,[(s*.14,.40),(s*.50,.52),(s*.42,.88),(s*.18,1.06)]),(.70,[(s*.12,.44),(s*.36,.56),(s*.32,.86),(s*.15,1.02)]),(.94,[(s*.08,.60),(s*.20,.66),(s*.18,.84),(s*.10,.92)])],.016,ax='z')
  # skull behind it, down to the neck
  block(n,'C',[(s*x,y,z) for s in(1,-1) for x,y,z in((.36,.56,-.10),(.38,.10,-.06),(.24,-.16,.06),(.36,.56,.52),(.34,.14,.50),(.18,-.08,.40))],.02)
  # the visor: one pane from temple to temple, swept back from a low point in the middle. A black frame holds it, the glass lies in the frame
  W=[(.0,.38,-.90),(.17,.415,-.79),(.345,.465,-.55),(.47,.525,-.22)];h=(.085,.085,.080,.055)
  for s in(1,-1):
    for (a,b_),(p,q) in zip(zip(W,W[1:]),zip(h,h[1:])):
      P=lambda g,o,i:[(s*(x-.9*o*(x>0)),y+k*(t+g),z+d) for (x,y,z),t in((a,p),(b_,q)) for k in(1,-1) for d in(o,o+i)]
      block(n,'K',P(.045,.035,.26),.0);block(n,'G',P(.006,.006,.05),.0)
      Q=[(s*(x+.004),y+k*.011-.016,z-.008+o) for (x,y,z),t in((a,p),(b_,q)) for k in(1,-1) for o in(0,.03)];block(n,'L',Q,.0)
  # the brow that shades it, thin and sharp
  for s in(1,-1):
    for (a,b_) in zip(W,W[1:]):block(n,'A',[(s*x,y+.105+e,z+o) for x,y,z in(a,b_) for e in(.0,.05) for o in(-.055 if e<.01 else -.02,.16)],.006)
  # mask: a narrow prow, no mouth and no nose, two cooling slots
  form(n,'A',[(.265,[(0,-.84),(.14,-.72),(.27,-.50),(.22,-.30),(-.22,-.30),(-.27,-.50),(-.14,-.72)]),(.06,[(0,-.93),(.15,-.74),(.26,-.50),(.20,-.28),(-.20,-.28),(-.26,-.50),(-.15,-.74)]),(-.18,[(0,-.91),(.10,-.72),(.18,-.50),(.14,-.28),(-.14,-.28),(-.18,-.50),(-.10,-.72)]),(-.34,[(0,-.80),(.04,-.70),(.10,-.54),(.08,-.36),(-.08,-.36),(-.10,-.54),(-.04,-.70)])],.014)
  # jaw guards: they run from the temple down to the chin and leave a dark gap beside the mask
  for s in(1,-1):
    form(n,'A',[(-.10,[(s*.36,.36),(s*.52,.34),(s*.50,-.16),(s*.34,-.10)][::1]),(-.36,[(s*.32,.30),(s*.44,.28),(s*.40,-.22),(s*.28,-.16)]),(-.64,[(s*.20,-.02),(s*.27,-.04),(s*.25,-.28),(s*.18,-.25)]),(-.78,[(s*.13,-.19),(s*.16,-.20),(s*.15,-.31),(s*.12,-.29)])],.012,ax='z')
    block(n,'K',[(s*x,y,z) for x,y,z in((.20,.22,-.52),(.34,.28,-.30),(.34,-.10,-.24),(.18,-.22,-.50),(.2,.2,-.1),(.3,.2,.0),(.2,-.1,-.1))],0)
    block(n,'C',[(s*x,y,z) for x,y,z in((.40,.52,-.14),(.57,.46,-.10),(.58,.10,-.02),(.40,-.02,-.08),(.40,.54,.40),(.55,.46,.44),(.56,.16,.40),(.40,.06,.34))],.016)
    cyl(n,'D',.13,.07,(s*.555,.29,.18),'x',20,.012);cyl(n,'K',.085,.08,(s*.56,.29,.18),'x',16,.004)
  f='head.fin';plate(f,'A',[(-.10,.24,0),(.36,.22,.02),(.84,.98,.09),(1.22,1.66,.14),(.50,1.04,.09)],[(.24,.50,.05),(.70,1.06,.10)],.045,(.575,0,0),-90,b=.01)
def pad():
  n='pad';arm=[(x,y,z*s) for x,s in((-1.1,.84),(.10,1),(.86,1)) for y,z in((-2,.66),(-.14,.62),(.30,.42)) for s in(s,-s)]
  # the shoulder: one wedge that grows outward and ends in a raked face, hollow below for the arm
  R=[(-.20,[(.12,-.62),(.60,-.50),(.66,.0),(.60,.50),(.12,.62),(-.14,.54),(-.14,-.54)]),(.24,[(-.14,-.78),(.70,-.60),(.78,.0),(.70,.60),(-.14,.78),(-.36,.64),(-.36,-.64)]),(.86,[(-.34,-.80),(.82,-.58),(.90,.0),(.82,.58),(-.34,.80),(-.52,.66),(-.52,-.66)]),(1.30,[(-.10,-.62),(.90,-.42),(.95,.0),(.90,.42),(-.10,.62),(-.34,.50),(-.34,-.50)]),(1.48,[(.24,-.38),(.84,-.28),(.88,.0),(.84,.28),(.24,.38),(.10,.30),(.10,-.30)])]
  bm=new();W=[[bm.verts.new((x,y,z)) for y,z in r] for x,r in R]
  for u,w in zip(W,W[1:]):
    for i in range(7):q=[u[i],u[(i+1)%7],w[(i+1)%7],w[i]];bm.faces.new(q[:3]);bm.faces.new((q[0],q[2],q[3]))
  bm.faces.new(W[0]);bm.faces.new(W[-1]);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);paint(bm,'A');bmesh.ops.dissolve_limit(bm,angle_limit=math.radians(3.5),verts=bm.verts,edges=bm.edges);bm=carve(bm,hull([V(p) for p in arm]));bm=carve(bm,hull([V((x,y,z)) for x in(-1.1,.84) for y in(-2,-.14) for z in(-2,2)]))
  finish(n,bm,'A',[(V((1.10,0,0)),V((1,-.18,0)))],'AA',.03)
  # the dark plate let into its outer face, and the apron that hangs over the arm
  plate(n,'C',[(-.26,.74,-.03),(.26,.74,-.03),(.32,.10,.04),(.22,-.50,-.10),(-.22,-.50,-.10),(-.32,.10,.04)],[(0,.5,.05),(0,-.1,.05)],.12,(1.46,0,0),-90)
  for s in(1,-1):
    for q in(0,1,2):block(n,'K',[(x+q*.10,y,s*z) for x,y,z in((.50,.54,.655),(.55,.54,.655),(.455,.36,.694),(.505,.36,.694),(.50,.54,.5),(.55,.54,.5),(.455,.36,.5),(.505,.36,.5))],0) # slits of the cooler behind
  for s in(1,-1):nozzle(n,(1.02,.30,s*.655),(.25,0,s),.085)
  f='pad.top';plate(f,'C',[(-.30,.84,0),(.30,.84,0),(.40,1.02,0),(.10,1.0,0)],[(.05,.92,.03)],.05,(.60,0,0),-90,b=.01)
  # the cooler on its top: a low housing with a raked front lip and five deep slots. It lies flush and looks the same in both forms
  f='pad.duct';O=[(.06,-.34),(.06,.34),(.20,.46),(.94,.44),(1.10,.28),(1.10,-.28),(.94,-.44),(.20,-.46)];c=(.56,0)
  block(f,'C',[(c[0]+(x-c[0])*k,1.0+y,z*k) for y,k in((-.26,1.0),(-.045,1.0),(.02,.88)) for x,z in O],.022,hole=[[(x+q+y*.35,.94+y,z) for q in(0,.060) for y in(.0,.12) for z in(-.25,.25)] for x in(.20,.34,.48,.62,.76)])
def uarm():
  n='uarm';O=oct8
  form(n,'A',[(-.70,O(.18,.24,-.48,.46,-.24,.26,.18,.40,.34)),(-.98,O(.22,.30,-.61,.60,-.28,.30,.22,.52,.44)),(-1.34,O(.21,.29,-.58,.57,-.27,.29,.21,.50,.42)),(-1.78,O(.17,.22,-.39,.40,-.20,.22,.17,.38,.33))],.026,cuts=[((0,-1.44,0),(0,-1,.25))],mats='AC',ins=[((0,1,0),.05,.08,'K'),((0,-1,0),.05,.08,'K')])
def farm():
  n='farm';O=oct8
  form(n,'A',[(-.34,O(.18,.24,-.42,.42,-.24,.26,.18,.40,.34)),(-.74,O(.24,.32,-.62,.60,-.34,.34,.24,.56,.42)),(-1.16,O(.23,.30,-.60,.56,-.32,.32,.23,.53,.41)),(-1.98,O(.17,.21,-.42,.38,-.22,.24,.18,.38,.33))],.028,cuts=[((0,-1.50,0),(0,-1,.35))],mats='AA',ins=[((0,1,0),.05,.08,'K')])
  form(n,'C',[(-2.00,O(.17,.21,-.40,.36,-.21,.23,.17,.36,.31)),(-2.14,O(.15,.19,-.36,.33,-.19,.21,.15,.33,.29))],.02)
  plate(n,'C',[(-.14,-.50,.62),(.20,-.50,.62),(.25,-1.1,.665),(.12,-1.78,.52),(-.08,-1.78,.52),(-.19,-1.1,.665)],[(.03,-.70,.72),(.03,-1.6,.60)],.08,(0,0,0))
  f='farm.fin'
  plate(f,'A',[(-.32,-.26,.0),(.08,.42,.05),(.42,-.05,.02),(.46,-1.05,.02),(.14,-2.20,.05),(-.26,-1.45,.02)],twin([(.07,.02,.17),(.08,-.85,.21),(.11,-1.65,.14)],[.10,.16,.07],1),.08,(.64,0,0),-90,cuts=[((0,-.10),(.35,1))],mats='AC')
  block(f,'D',[(x,y,z) for x in(.46,.70) for y in(-1.2,-.3) for z in(-.16,.24)],.02)
def blade(n,P,R,m='A',cuts=(),mats='',b=.018):
  """a flat blade from above: planform P (x,z) at the edge, ridge R (x,z,h) on both faces"""
  block(n,m,[(x,0,z) for x,z in P]+[(x,s*h,z) for x,z,h in R for s in(1,-1)]+[(x,s*.014,z) for x,z in P for s in(1,-1)],b,cuts,mats)
def wa():
  n='wa'
  block(n,'C',[(x,y,z) for y in(1,-1) for x,y,z in((.02,.16*y,-1.60),(1.02,.16*y,-1.60),(.0,.34*y,-1.0),(1.18,.34*y,-1.0),(.0,.36*y,1.2),(1.18,.36*y,1.2),(.12,.26*y,1.95),(1.05,.26*y,1.95))],.03,cuts=[((0,0,-.9),(0,0,1))],mats='AC')
  blade(n,[(.95,-1.50),(4.10,-.40),(4.10,1.70),(.95,1.96)],[(1.1,-.35,.26),(4.05,.25,.17),(1.1,.95,.24),(4.05,1.05,.14)],'A',[((1.0,0,-.62),(-.18,0,1)),((1.0,0,-.52),(-.18,0,1))],'CDA')
  # the dark winglet that rides on its back edge
  block(n,'C',[(x,y,z) for x,z in((2.2,1.45),(3.3,2.12),(4.7,2.34),(6.3,2.05),(4.6,1.50)) for y in(.10,.24)]+[(3.4,.34,1.85),(4.6,.32,1.95)],.025,cuts=[((3.0,0,0),(1,0,.6))],mats='AC')
  for s in(1,-1):plate(n,'A',[(1.35,-.62,.20),(3.55,.10,.13),(3.35,.62,.13),(1.35,.58,.20)],[(1.8,.05,.27),(3.1,.34,.20)],.05,(0,0,0),pitch=90*s) if s<0 else plate(n,'A',[(1.35,.62,.20),(3.55,-.10,.13),(3.35,-.62,.13),(1.35,-.58,.20)],[(1.8,-.05,.27),(3.1,-.34,.20)],.05,(0,0,0),pitch=90)
  blade('wa.slat',[(1.34,-1.60),(3.3,-.80),(3.3,-.66),(1.34,-1.42)],[(1.42,-1.50,.03),(3.2,-.72,.02)],'C')
  blade('wa.tip',[(4.04,-.46),(5.4,.30),(7.0,1.45),(7.35,1.95),(6.0,1.95),(4.04,1.66)],[(4.3,.10,.15),(5.6,.90,.10),(6.9,1.65,.03)],'A',[((4.6,0,0),(1,0,1.6))],'CA')
  bell(n,(.65,0,1.98),(0,0,0),.30,.55);nozzle(n,(.65,.36,.2),(0,1,0),.08);nozzle(n,(.65,-.36,.2),(0,-1,0),.08)
def wb():
  n='wb'
  block(n,'C',[(x,y,z) for s in(1,-1) for x,y,z in((-.10,s*.34,-2.5),(.60,s*.34,-2.5),(-.04,s*.24,-3.1),(.5,s*.24,-3.1),(-.20,s*.40,-.6),(.66,s*.40,-.6),(-.16,s*.38,1.5),(.62,s*.38,1.5),(-.02,s*.30,2.2),(.52,s*.30,2.2))],.035)
  for i in range(6):block(n,'D',[(x,s*.44,-2.1+i*.36+z) for x in(-.02,.50) for s in(1,-1) for z in(-.07,.07)],.015)
  # the tall white slab before it, cut off square at the top: with the wing below it makes one face
  plate(n,'A',[(-4.10,.34,.0),(-3.95,.86,.02),(-2.9,1.36,.02),(-.6,1.62,.0),(1.5,1.50,.0),(2.3,.74,.02),(1.5,.10,.0),(-1.0,.02,.0),(-3.6,.06,.0)],[(-3.5,.50,.16),(-1.2,.78,.28),(1.2,.76,.20)],.11,(.66,0,0),-90,cuts=[((-3.25,0),(1,.10))],mats='AA')
  bell(n,(.24,-.01,2.50),(0,0,0),.33,.70)
