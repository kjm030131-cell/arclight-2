# wounds.py : what is left where a machine has been hit hard. Torn collars with the armour peeled back, broken girders, cable, piston rods; burst holes; crumpled plates that fly off
# -> js/woundpack.js     usage: wounds.py p (look) | w (write).  Units of the rig. stuff 0 = the machine's own paint, 3 bare metal, 6 dull, 2 rubber
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import vk;from vk import *
import random
from mathutils import noise
IR=(.115,.118,.125);SO=(.030,.028,.027);RW=(.34,.33,.31);RED=(.30,.045,.02);YE=(.42,.27,.05);BL=(.03,.07,.17);BK=(.022,.022,.024);PT=(1.,1.,1.)
def sheet(n,f,nu,nv,c,m,t=.05,edge=None): # a skin given by f(u,v) -> point, thick like armour; the outside keeps its paint, the torn rim and the inside are bare
  bm=bmesh.new();V=[[bm.verts.new(f(i/nu,j/nv)) for j in range(nv+1)] for i in range(nu+1)];[bm.faces.new((V[i][j],V[i+1][j],V[i+1][j+1],V[i][j+1])) for i in range(nu) for j in range(nv)];bm.normal_update();N={v:v.normal.copy() for v in bm.verts}
  B=[[bm.verts.new(V[i][j].co-N[V[i][j]]*t) for j in range(nv+1)] for i in range(nu+1)];me=bmesh.new()
  W=lambda L:[me.verts.new(x) for x in L]
  for i in range(nu): # back face
    for j in range(nv):pass
  me.free();fr=bm.copy();bm.free()
  # three bodies: painted face, bare back, bright rim
  P=[[v.to_tuple() for v in [Vector(f(i/nu,j/nv)) for j in range(nv+1)]] for i in range(nu+1)];fr.free();P=[[Vector(p) for p in r] for r in P]
  def nor(i,j):
    a=P[min(i+1,nu)][j]-P[max(i-1,0)][j];b=P[i][min(j+1,nv)]-P[i][max(j-1,0)];k=a.cross(b);return k.normalized() if k.length>1e-9 else Vector((0,0,1))
  Q=[[P[i][j]-nor(i,j)*t for j in range(nv+1)] for i in range(nu+1)]
  for S,cc,mm,fl in((P,c,m,0),(Q,SO if m==0 else IR,6,1)):
    b=bmesh.new();A=[[b.verts.new(p) for p in r] for r in S];[b.faces.new((A[i][j],A[i+1][j],A[i+1][j+1],A[i][j+1]) if not fl else (A[i][j+1],A[i+1][j+1],A[i+1][j],A[i][j])) for i in range(nu) for j in range(nv)];raw(n,b,cc,mm)
  b=bmesh.new();rim=[(i,0) for i in range(nu)]+[(nu,j) for j in range(nv)]+[(i,nv) for i in range(nu,0,-1)]+[(0,j) for j in range(nv,0,-1)];k=len(rim)
  for q in range(k):a=rim[q];d=rim[(q+1)%k];b.faces.new([b.verts.new(x) for x in(P[a[0]][a[1]],Q[a[0]][a[1]],Q[d[0]][d[1]],P[d[0]][d[1]])])
  raw(n,b,RW,3)
def raw(n,bm,c,m): # as drawn, without turning faces over
  me=bpy.data.meshes.new(n);bm.to_mesh(me);bm.free();o=bpy.data.objects.new(n,me);SC.collection.objects.link(o);o['c']=[*c];o['m']=m;OBJ.setdefault(n,[]).append(o)
def petals(n,R,r0,y0,L,k,sq=1.,out=.75,seed=1,cut=.10): # strips of skin peeled back round a hole; y is the way out of the wound
  g=random.Random(seed)
  for q in range(k):
    a0=2*PI*(q+.04)/k;a1=2*PI*(q+.96)/k;l=L*g.uniform(.55,1.2);cu=out*g.uniform(.5,1.35);tw=g.uniform(-.5,.5);p1=g.uniform(0,9)
    def f(u,v):
      w=1-v**1.6*(.55+.25*math.sin(p1));a=(a0+a1)/2-(a1-a0)*(u-.5)*w+.10*tw*v;jag=.16*noise.noise(Vector((u*6,p1,v*2)))*v;h=l*(v+jag);b=cu*v;r=R+math.sin(min(b,2.3))*l*v*.72;y=y0+math.cos(min(b,2.3))*h*.85;r+=.04*noise.noise(Vector((u*3,v*4,p1)));x,z=r*math.cos(a),r*math.sin(a)*sq;return(x,y,z)
    sheet(n,f,5,5,PT,0,.055)
def tube(n,c,m,P,r,k=7):
  bm=bmesh.new();Rg=[]
  for i,p in enumerate(P):
    a=Vector(P[max(i-1,0)]);b=Vector(P[min(i+1,len(P)-1)]);d=(b-a).normalized();s=d.cross(Vector((.13,.2,.97))).normalized();u=s.cross(d);Rg.append([bm.verts.new(Vector(p)+(s*math.cos(2*PI*j/k)+u*math.sin(2*PI*j/k))*r) for j in range(k)])
  for A,B in zip(Rg,Rg[1:]):[bm.faces.new((A[j],A[(j+1)%k],B[(j+1)%k],B[j])) for j in range(k)]
  bm.faces.new(Rg[0]);bm.faces.new(Rg[-1]);put(n,bm,c,m)
def cable(n,g,p,d,l,r,c,fr=True): # hangs, kinks, ends in bare copper strands
  P=[];q=Vector(p);v=Vector(d).normalized();s=l/9
  for i in range(10):P.append(tuple(q));v=(v+Vector((g.uniform(-.28,.28),g.uniform(-.25,.25),g.uniform(-.28,.28)))).normalized();q=q+v*s
  tube(n,c,2,P,r)
  if fr:
    for i in range(5):e=Vector(P[-1]);w=(v+Vector((g.uniform(-.7,.7),g.uniform(-.7,.7),g.uniform(-.7,.7)))).normalized();tube(n,(.50,.19,.05),3,[tuple(e),tuple(e+w*r*2.2),tuple(e+w*r*3.6+Vector((0,-r*.8,0)))],r*.16,4)
def girder(n,a,b,w,c=IR,rip=True): # a broken I section, its end torn open
  a,b=Vector(a),Vector(b);d=b-a;L=d.length;q=d.to_track_quat('Y','Z').to_matrix().to_4x4();M=Matrix.Translation(a)@q
  for bx in((w,L,.18*w,0,0,.5*w),(w,L,.18*w,0,0,-.5*w),(.16*w,L*.93,w,0,-.03*L,0)):
    bm=bmesh.new();bmesh.ops.create_cube(bm,size=1);bmesh.ops.scale(bm,vec=bx[:3],verts=bm.verts);bmesh.ops.subdivide_edges(bm,edges=bm.edges,cuts=3,use_grid_fill=True)
    for v in bm.verts:
      v.co+=Vector((bx[3],L/2+bx[4],bx[5]));t=max(0,v.co.y/L-.72)/.28
      if rip and t>0:v.co+=Vector((noise.noise(v.co*4+Vector((a.x*9,0,0)))*.8,noise.noise(v.co*6)*1.5-.2,noise.noise(v.co*5+Vector((0,7,0)))*.8))*w*t
      v.co=M@v.co
    put(n,bm,c,3,ang=30)
def piston(n,a,b,r):
  a,b=Vector(a),Vector(b);m=a.lerp(b,.55);tube(n,IR,3,[tuple(a),tuple(m)],r,10);tube(n,(.66,.66,.68),3,[tuple(m),tuple(b)],r*.55,9);tube(n,(.2,.2,.21),3,[tuple(a.lerp(b,.50)),tuple(a.lerp(b,.58))],r*1.2,10)
def stump(n,seed,core,neck=False): # the frame of a limb that has parted, for a limb of radius 1; y = out. No skin: the limb brings its own, cut where it broke
  g=random.Random(seed);tube(n,IR,3,[(0,-.5,0),(0,.16,0)],core,14);tube(n,(.16,.16,.17),3,[(0,.06,0),(0,.15,0)],core*1.28,14);girder(n,(.04,.05,0),(.12,.62,.04),core*.95)
  for i in range(5):a=2*PI*i/5+g.uniform(-.2,.2);r=.70;girder(n,(r*math.cos(a),-.4,r*math.sin(a)),(r*.96*math.cos(a+.08),g.uniform(.05,.26),r*.96*math.sin(a+.08)),.12)
  piston(n,(.44,-.4,.20),(.50,.42,.25),.085);piston(n,(-.42,-.4,-.18),(-.50,.22,-.22),.075)
  for i in range(8):
    a=g.uniform(0,2*PI);r=g.uniform(.28,.62);c=g.choice((BK,BK,BK,(.10,.10,.11),RED,YE,BL));cable(n,g,(r*math.cos(a),-.1,r*math.sin(a)),(math.cos(a)*.5,g.uniform(.8,1.5),math.sin(a)*.5),g.uniform(.35,.80),g.choice((.035,.045,.06)),c)
  for i in range(3):a=g.uniform(0,6.28);tube(n,(.32,.33,.34),3,[(.5*math.cos(a),-.3,.5*math.sin(a)),(.52*math.cos(a),.12,.52*math.sin(a)),(.60*math.cos(a+.2),.25,.60*math.sin(a+.2))],.045,8)
  if neck:cyl(n,IR,3,.78,.34,(0,-.22,0),'y',20,rot=(-PI/2,0,0));cyl(n,SO,6,.66,.04,(0,-.03,0),'y',20,rot=(-PI/2,0,0))
def hole(n,R,seed,inn): # a burst in a plate, y = outward normal. Skin folded both ways round it, ribs and pipes showing
  g=random.Random(seed);petals(n,R,0,-.02,R*.30,9,1.,.95 if not inn else 1.2,seed);b=bmesh.new();K=24
  P=[(R*1.02,.0),(R*.94,-.16*R),(R*.80,-.42*R),(R*.45,-.58*R)];A=[[b.verts.new((r*math.cos(2*PI*i/K),y,r*math.sin(2*PI*i/K))) for i in range(K)] for r,y in P];[b.faces.new((X[i],Y[i],Y[(i+1)%K],X[(i+1)%K])) for X,Y in zip(A,A[1:]) for i in range(K)];b.faces.new(A[-1][::-1]);b.normal_update();raw(n,b,SO,6)
  for i in range(3):z=(i-1)*.55*R;e=math.sqrt(max(.05,1-(z/R)**2))*R*.9;girder(n,(-e,-.34*R,z),(-.10*R+g.uniform(-.2,.2)*R,-.20*R,z+g.uniform(-.1,.1)*R),.10*R);girder(n,(e,-.34*R,z),(.22*R+g.uniform(-.2,.2)*R,-.12*R,z),.10*R)
  for i in range(7):a=g.uniform(0,6.28);cable(n,g,(R*.75*math.cos(a),-.32*R,R*.75*math.sin(a)),(-math.cos(a),g.uniform(.0,1.3),-math.sin(a)),R*g.uniform(.6,1.3),R*g.choice((.03,.045)),g.choice((BK,RED,YE,BL,BK)))
def shard(n,w,h,seed,bend): # a plate torn off: crumpled, one corner folded, ribs on the back
  g=random.Random(seed);o=Vector((seed*3.1,0,0))
  def f(u,v):
    x,y=(u-.5)*w,(v-.5)*h;e=min(u,1-u,v,1-v);j=.16*noise.noise(Vector((u*5,v*5,0))+o)*(1 if e<.02 else 0);z=bend*(x/w)**2*w+.22*w*noise.noise(Vector((u*1.7,v*1.7,2))+o)+.10*w*noise.noise(Vector((u*4,v*4,5))+o);t=max(0,u+v-1.55);return(x*(1+j)-t*.5*w,y*(1+j)-t*.5*h,z+t*1.1*w)
  sheet(n,f,11,11,PT,0,.06)
  for i in range(2):
    v=.3+.4*i;tube(n,IR,3,[tuple(Vector(f(k/6,v))-Vector((0,0,.10))) for k in range(1,6)],.045,6)
  for i in range(3):cable(n,g,(g.uniform(-.3,.3)*w,g.uniform(-.3,.3)*h,-.1),(g.uniform(-1,1),g.uniform(-1,1),-1),w*.5,.022,BK)
def frame_(n,seed): # a piece of skeleton that falls out
  g=random.Random(seed);girder(n,(0,-.7,0),(.1,.8,0),.20);girder(n,(.05,.1,0),(.65,.45,.1),.13);tube(n,IR,3,[(-.05,-.5,.16),(0,.5,.18)],.07,9);piston(n,(-.16,-.5,-.1),(-.2,.75,-.12),.06);[cable(n,g,(.0,.2*i,.1),(1,g.uniform(-1,1),.6),.6,.025,(RED,YE,BK)[i]) for i in range(3)]
S=dict(stArm=lambda n:stump(n,3,.20),stLeg=lambda n:stump(n,8,.24),stNeck=lambda n:stump(n,5,.22,True),hole1=lambda n:hole(n,.5,2,False),hole2=lambda n:hole(n,.5,11,True),shard1=lambda n:shard(n,1.5,1.1,1,.35),shard2=lambda n:shard(n,1.0,1.5,4,-.25),shard3=lambda n:shard(n,.8,.7,7,.5),bone=lambda n:frame_(n,6))
A=sys.argv[1:] or['w']
for n,f in S.items():f(n)
if 'p' in A:
  preview(['stArm','stLeg','stNeck','bone'],'/tmp/wd0.jpg',step=2.9,cam=(2.5,2.6,-9),look=(0,.3,0),lens=40,paint=((.66,.67,.69),(.10,.16,.34),(.42,.08,.05),(.6,.6,.6)));
  for o in list(SC.objects):
    if o.type in('MESH','LIGHT','CAMERA') and o.name not in [x.name for L in OBJ.values() for x in L]:bpy.data.objects.remove(o)
  preview(['hole1','hole2','shard1','shard2','shard3'],'/tmp/wd1.jpg',step=2.0,cam=(1.5,4.6,-6.5),look=(0,0,0),lens=38,paint=((.66,.67,.69),(.10,.16,.34),(.42,.08,.05),(.66,.67,.69),(.15,.2,.14)))
if 'w' in A:
  f=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../js/woundpack.js');vk.save(list(S),f,'WOUNDPACK',ground=False,dist=.9)
