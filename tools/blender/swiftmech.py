# swiftmech.py : the small machinery inside the SWIFT: bearings with their rollers, gears with teeth, wound motors, sprung dampers, cable looms in clamps, cooling fins, valve blocks.
# Everything is a body of its own, set on a point and looking along a direction. O is copper and brass, Y the marked cable
import mech
from surf import *
def _q(d,up=None):return V(d).to_track_quat('Z','Y')
def turn(n,m,P,at,d=(0,1,0),k=16,mir=False,soft=32): # lathe work that looks along d
  for s in((1,-1) if mir else(1,)):w=(d[0]*s,d[1],d[2]);lath(n,m,P,(at[0]*s,at[1],at[2]),k=k,rot=tuple(_q(w).to_euler()),soft=soft)
def prism(n,m,L,h0,h1,at,d,bevel=0): # an outline in the plane across d, from h0 to h1
  bm=new();R=[[bm.verts.new((x,y,h)) for x,y in L] for h in(h0,h1)];k=len(L);[bm.faces.new((R[0][i],R[0][(i+1)%k],R[1][(i+1)%k],R[1][i])) for i in range(k)];bm.faces.new(R[0]);bm.faces.new(R[1])
  paint(bm,m);R_=_q(d).to_matrix().to_4x4();bmesh.ops.transform(bm,matrix=R_,verts=bm.verts);mech.true(bm,R_,n);bmesh.ops.translate(bm,vec=at,verts=bm.verts);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);emit(n,bm,30)
def ringprism(n,m,A,B,h0,h1,at,d): # the same with a hole: two outlines of equal count
  bm=new();k=len(A);R=[[bm.verts.new((x,y,h)) for x,y in L] for L,h in((A,h0),(A,h1),(B,h1),(B,h0))]
  for a in range(4):[bm.faces.new((R[a][i],R[a][(i+1)%k],R[(a+1)%4][(i+1)%k],R[(a+1)%4][i])) for i in range(k)]
  paint(bm,m);R_=_q(d).to_matrix().to_4x4();bmesh.ops.transform(bm,matrix=R_,verts=bm.verts);mech.true(bm,R_,n);bmesh.ops.translate(bm,vec=at,verts=bm.verts);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);emit(n,bm,30)
def pol(r,a):return (math.cos(a)*r,math.sin(a)*r)
def gear(n,at,d,r,w,z=18,m='T',bore=.6,mir=False):
  """teeth cut for real, a bored hub"""
  h=min(.18*r,2.2*r/z);A=[];B=[]
  for i in range(z):
    a=2*PI*i/z;p=2*PI/z
    for f,q in((0,r-h),(.28,r-h),(.40,r),(.72,r)):A.append(pol(q,a+f*p));B.append(pol(r*bore,a+f*p))
  for s in((1,-1) if mir else(1,)):ringprism(n,m,A,B,-w/2,w/2,(at[0]*s,at[1],at[2]),(d[0]*s,d[1],d[2]))
def bearing(n,at,d,r,w,k=14,mir=False):
  """outer race, a cage of rollers you can see between the races, inner race, circlip"""
  for s in((1,-1) if mir else(1,)):
    c=(at[0]*s,at[1],at[2]);e=(d[0]*s,d[1],d[2]);h=w/2
    turn(n,'TIIIT',[(r*.86,h),(r*.98,h),(r,h*.8),(r,-h*.8),(r*.98,-h),(r*.86,-h)],c,e,28);turn(n,'DD',[(r*.88,-h*.5),(r*.50,-h*.5)],c,e,20);turn(n,'DD',[(r*.50,h*.35),(r*.88,h*.35)],c,e,20)
    turn(n,'TTT',[(r*.62,-h),(r*.62,h),(r*.50,h),(r*.50,-h)],c,e,24);M=_q(e).to_matrix()
    for i in range(k):a=2*PI*i/k;p=V(c)+mech.press(n,e,M@V((*pol(r*.74,a),0)));turn(n,'TT',[(0,-h*.8),(r*.095,-h*.8),(r*.095,h*.8),(0,h*.8)][1:],p,e,7)
def boltring(n,at,d,r,k,q=.03,off=0,mir=False):
  for s in((1,-1) if mir else(1,)):
    e=(d[0]*s,d[1],d[2]);M=_q(e).to_matrix()
    for i in range(k):p=V((at[0]*s,at[1],at[2]))+mech.press(n,e,M@V((*pol(r,2*PI*(i+off)/k),0)));turn(n,'TT',[(q,-.02),(q,.02),(q*.5,.022)],p,e,6)
def motor(n,a,b,r,mir=False,plug=True):
  """a wound motor: ribbed can, copper seen in a slot, end bells, terminal box"""
  for s in((1,-1) if mir else(1,)):
    A=V((a[0]*s,a[1],a[2]));B=V((b[0]*s,b[1],b[2]));d=B-A;l=d.length;P=[(r*.45,0),(r*.9,.02*l),(r*.9,.13*l),(r,.14*l),(r,.20*l)];m='IIDT'
    for i in range(7):u=.22+.05*i;P+=[(r*.86,l*u),(r*1.0,l*(u+.012)),(r*1.0,l*(u+.03)),(r*.86,l*(u+.042))];m+='DIII'
    P+=[(r*.80,l*.58)]+[(r*(.80 if i%2 else .90),l*(.60+.018*i)) for i in range(9)]+[(r*.8,l*.765),(r,l*.77),(r,l*.86),(r*.7,l*.87),(r*.7,l*.93),(r*.34,l*.94),(r*.34,l)];m+='D'+'O'*9+'DTIIDTT'
    turn(n,m+'T'*(len(P)-1-len(m)),P,A,d,16);e=d.normalized()
    if plug:t=e.orthogonal().normalized();t=V((t.x*s,t.y,t.z));p=A+d*.34+t*r*1.02;q=t.to_track_quat('Z','Y').to_euler();box(n,'D',(r*.62,r*.62,r*.34),tuple(p),tuple(q),.01);turn(n,'OO',[(r*.16,0),(r*.16,r*.42),(r*.08,r*.44)],p,t,8)
def spring(n,a,b,r,w,turns=8,m='T',mir=False):
  for s in((1,-1) if mir else(1,)):
    A=V((a[0]*s,a[1],a[2]));B=V((b[0]*s,b[1],b[2]));d=B-A;M=d.to_track_quat('Z','Y').to_matrix();k=int(turns*9);P=[A+M@V((*pol(r,2*PI*turns*i/k),d.length*i/k)) for i in range(k+1)]
    tube(n,m,P,w,5,1)
def damper(n,a,b,r,mir=False,turns=7,m='O'):
  """oil damper with its spring round it"""
  for s in((1,-1) if mir else(1,)):
    A=V((a[0]*s,a[1],a[2]));B=V((b[0]*s,b[1],b[2]));d=B-A;rod(n,tuple(A),tuple(B),r*.48);e=d.normalized();l=d.length
    for u in(.16,.84):turn(n,'DID',[(r*.5,-.02),(r*1.12,-.02),(r*1.12,.02),(r*.5,.02)],A+d*u,e,14)
    spring(n,A+d*.17,A+d*.83,r*.94,r*.15,turns,m)
def loom(n,P,k=4,r=.022,side=(1,0,0),cols='HYHEH',mir=False,clamps=3,plugs=True):
  """cables laid side by side, in clamps, with a screwed plug on each end"""
  S=V(side).normalized();Q=[V(p) for p in P]
  for i in range(k):
    o=S*((i-(k-1)/2)*r*2.15);L=[q+o+V((0,0,0)) for q in Q];tube(n,cols[i%len(cols)],L,r,6,4,mir)
    if plugs:
      for a,b in((L[0],L[1]),(L[-1],L[-2])):turn(n,'TOOD',[(r*.9,-.01),(r*1.5,0),(r*1.5,r*1.6),(r*1.25,r*1.8),(r*1.25,r*3.6)],a,(b-a).normalized(),8,mir)
  for j in range(clamps):
    t=(j+1)/(clamps+1)*(len(Q)-1);i=int(t);f=t-i;p=Q[i].lerp(Q[i+1],f);d=(Q[i+1]-Q[i]).normalized();u=(S-d*S.dot(d)).normalized();w=u.cross(d);M=Matrix((u,d,w)).transposed()
    for s in((1,-1) if mir else(1,)):
      R=M if s>0 else Matrix.Scale(-1,3,(1,0,0))@M@Matrix.Scale(-1,3,(1,0,0));box(n,'I',(k*r*2.15+.03,.05,r*2+.035),(p.x*s,p.y,p.z),tuple(R.to_euler()),.01)
def sink(n,at,s,k,ax='y',m='I',mir=False):
  """a stack of cooling fins on a base"""
  i='xyz'.index(ax)
  for j in range(k):
    o=list(at);z=list(s);o[i]+=(j-(k-1)/2)*s[i]/k;z[i]=s[i]/k*.36;box(n,m,z,o,None,.004,mir)
  z=[q*.62 for q in s];z[i]=s[i]*.98;box(n,'D',z,at,None,.01,mir)
def valves(n,at,s,d=(0,0,-1),k=3,mir=False):
  """a valve block: body, brass unions on its face, a gland either side"""
  box(n,'I',s,at,None,.02,mir);D=V(d);t=V((0,1,0)) if abs(D.y)<.5 else V((1,0,0));h=abs(V(s).dot(V([abs(c) for c in D])))/2;L=abs(V(s).dot(t))
  for i in range(k):p=V(at)+D*h*.95+t*((i-(k-1)/2)*L/k);turn(n,'TOOOK',[(.045,0),(.045,.03),(.034,.035),(.034,.075),(.022,.08),(.018,.05)],p,D,10,mir)
def out(S,y,a,g=.1): # where the section of a run lies at height y, in direction a (0 ahead, 90 outward), g under its skin
  c=curve(at_(S,y),4);d=(math.sin(math.radians(a)),-math.cos(math.radians(a)));b=max(c,key=lambda p:(p[0]*d[0]+p[1]*d[1])/(math.hypot(*p[:2])+1e-6));l=math.hypot(b[0],b[1])-g;return (d[0]*l,y,d[1]*l)
def at_(S,y):return min(flow(S,12),key=lambda q:abs(q[0]-y))[1].tolist()
def lattice(n,S,Y,A=(45,135,225,315),w=38,g=.13,r=.022):
  """crossed braces from rib to rib"""
  for y0,y1 in zip(Y,Y[1:]):
    for a in A:
      for s in(1,-1):tube(n,'T',[out(S,y0,a-w/2*s,g),out(S,y1,a+w/2*s,g)],r,5,1)
      p=V(out(S,(y0+y1)/2,a,g));turn(n,'II',[(r*2.2,-.02),(r*2.2,.02),(r,.03)],p,V((p.x,0,p.z)),8)
def studs(n,S,Y,k=10,g=.075,q=.026): # bolts round the edge of each rib
  for y in Y:
    for i in range(k):a=360*(i+.5)/k;p=V(out(S,y,a,g));turn(n,'TT',[(q,-.03),(q,.018),(q*.5,.02)],p,V((p.x,0,p.z)),6)
def ball(n,r,z=40):
  """the great joint: two polished shells on a toothed slewing ring, trunnions through the sides"""
  turn(n,'DIITTTII',[(r*.30,-r*.92),(r*.52,-r*.88),(r*.56,-r*.80),(r*.60,-r*.78),(r*.80,-r*.56),(r*.93,-r*.30),(r*.95,-r*.20),(r*.84,-r*.19),(r*.84,0)],(0,0,0),k=36)
  turn(n,'IITTTIID',[(r*.84,0),(r*.84,r*.19),(r*.95,r*.20),(r*.93,r*.30),(r*.80,r*.56),(r*.60,r*.78),(r*.56,r*.80),(r*.52,r*.88),(r*.30,r*.92)],(0,0,0),k=36)
  gear(n,(0,0,0),(0,1,0),r*.99,r*.20,z,'I',.8)
  for i in range(8):a=2*PI*i/8;c=V((math.cos(a),0,math.sin(a)));[turn(n,'TTK',[(r*.05,-.02),(r*.05,.016),(r*.03,.018),(r*.025,.0)],c*r*.88+V((0,s*r*.42,0)),c+V((0,s*.55,0)),7) for s in(1,-1)]
  for s in(1,-1):bearing(n,(0,s*r*.84,0),(0,s,0),r*.52,r*.16,12)
def hub(n,at,r,w,ax='x',mir=False):
  """a hinge drum: grooved, strapped and bolted round its barrel; on each end a toothed sector, rollers between the races, and a cap"""
  c=V(at);D=V((1,0,0))
  for s in((1,-1) if mir else(1,)):
    d=D*s;h=w/2
    turn(n,'IIIDDIIIDDITTIIID',[(r*.90,0),(r*.90,h*.10),(r*.97,h*.12),(r*.97,h*.30),(r*.88,h*.33),(r*.88,h*.42),(r*.97,h*.45),(r*.97,h*.62),(r*1.0,h*.64),(r*.90,h*.66),(r*.90,h*.76),(r,h*.78),(r,h*.93),(r*.96,h),(r*.90,h),(r*.89,h-.05),(r*.5,h-.05)],c,d,36)
    gear(n,c+d*(h*.71),d,r*.985,h*.10,40,'I',.85);bearing(n,c+d*(h-.03),d,r*.84,.10,18)
    turn(n,'ITTIDOOK',[(r*.44,h-.04),(r*.44,h+.05),(r*.40,h+.07),(r*.30,h+.07),(r*.28,h+.03),(r*.20,h+.03),(r*.18,h+.06),(r*.10,h+.06),(r*.08,h)],c,d,26);boltring(n,c+d*(h+.07),d,r*.35,8,r*.045)
    for x in(.21,.535):boltring_(n,c+d*(h*x),d,r*.97,12,r*.035)
def boltring_(n,at,d,r,k,q): # bolts set into a barrel, looking outward
  M=_q(d).to_matrix()
  for i in range(k):e=M@V((*pol(1,2*PI*(i+.5)/k),0));turn(n,'TTK',[(q,-.02),(q,.016),(q*.6,.018),(q*.5,.004)],V(at)+e*r,e,7)
