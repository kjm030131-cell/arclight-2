"""orbitals.py : three places in orbit, shaped in Blender with the tools of eclipse.py. Original designs.
the station Haeoreum (hcore, hring), an Argos shipyard (yard, tank), a mined asteroid with a tunnel through it (rock, mine), and a rescue pod (pod)
usage: orbitals.py <font.otf> one <out.jpg> "<cam>,<look>,<lens>" parts | orbitals.py <font.otf> pack"""
import os,sys
HERE=os.path.dirname(os.path.abspath(__file__));_s=open(os.path.join(HERE,'eclipse.py')).read();_a,_b=_s.split("exec(open(os.path.join(HERE,'eclipse_parts.py')).read())\n");exec(_a);exec(_b.split("BODY=['bow'")[0])
from mathutils import noise
COL[12]=(.30,.27,.245);COL[13]=(.40,.055,.045)
def ringbox(m,r0,r1,z0,z1,k,y=0,b=.3,c=None,gap=0,p=0):
  """a ring of k flat-sided blocks about the z axis"""
  for i in range(k):
    a0=(i+gap)/k*2*PI;a1=(i+1-gap)/k*2*PI;bm=bmesh.new();q=[]
    for z in(z0,z1):
      for a,r in((a0,r0),(a1,r0),(a1,r1),(a0,r1)):q.append(bm.verts.new((math.cos(a)*r,y+math.sin(a)*r,z)))
    for f in((0,1,2,3),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)):bm.faces.new([q[j] for j in f])
    if p:cut(bm,p,1.,.4,(30,1e9))
    put(bm,m,c if not callable(c) else c(i),b=b)
def truss(m,A_,B_,s=6,n=10,r=.35,c=None):
  """a square lattice girder from A_ to B_"""
  A_,B_=Vector(A_),Vector(B_);d=(B_-A_);L=d.length;d/=L;u=d.cross(Vector((0,1,0)));u=u.normalized() if u.length>.01 else Vector((1,0,0));v=u.cross(d);C=[(u*x+v*y)*s/2 for x,y in((-1,-1),(1,-1),(1,1),(-1,1))]
  for q in C:beam(m,[A_+q,B_+q],r*2.4,c=c)
  for i in range(n+1):
    p=A_+d*L*i/n
    for a,b_ in zip(C,C[1:]+C[:1]):
      beam(m,[p+a,p+b_],r*1.4,c=c)
      if i<n:beam(m,[p+(a if i%2 else b_),p+d*L/n+(b_ if i%2 else a)],r*1.2,c=c)
# ================ Haeoreum: a hub on the z axis at y 26, a landing deck under its nose with its top at y 0
HY=26
part('hcore')
prism(6,[(-38,-206),(38,-206),(44,-196),(44,-96),(30,-78),(-30,-78),(-44,-96),(-44,-196)],-2.4,0,'y',.2)
prism(0,[(-36,-200),(36,-200),(41,-192),(41,-98),(28,-82),(-28,-82),(-41,-98),(-41,-192)],-7,-2.4,'y',.5);loft(3,[[(-30,-7,z),(30,-7,z),(k,-7-d,z),(-k,-7-d,z)] for z,k,d in((-190,18,5),(-140,20,12),(-84,18,16))],.4,rings=(.5,1.5,.5,(60,1e9)))
for i in range(4):box(1,(.9,3.4,20),(41.6,-4.6,-184+i*25),b=.2,mir=True);box(7,(.4,.5,20),(42.2,-3.2,-184+i*25),b=.05,mir=True)
for z in range(-196,-92,8):box(11 if z%16 else 5,(.6,.3,1.6),(42.4,.15,z),b=0,mir=True)
for x in range(-32,33,8):box(5,(1.6,.3,.6),(x,.15,-204),b=0)
def paint(P,m=9,c=None,mir=False,y=0):prism(m,P,y+.02,y+.07,'y',0,mir,c)
def ringp(r0,r1,k,cz,m=9,c=None):
  for i in range(k):a=i/k*2*PI;e=(i+.62)/k*2*PI;paint([(math.cos(a)*r0,cz+math.sin(a)*r0),(math.cos(e)*r0,cz+math.sin(e)*r0),(math.cos(e)*r1,cz+math.sin(e)*r1),(math.cos(a)*r1,cz+math.sin(a)*r1)],m,c)
ringp(23,24.2,30,-150);ringp(15,15.8,24,-150,7,1.4);text('해오름',11,(0,.05,-150),(1,0,0),(0,0,-1),9,.9)
for s in(-1,1):paint([(s*32,-196),(s*33,-196),(s*33,-102),(s*32,-102)],7,1.3)
for s in(-1,1): # hold rows: containers of many makes
  for i in range(5):
    for j in range(R.randint(1,3)):box(R.choice((0,1,7,13,3)),(7.4,3.2,14),(s*(36.5 if i%2 else 36),1.7+j*3.4,-116-i*0-(-i*0)+0) if 0 else (s*36,1.7+j*3.4,-190+i*16+R.uniform(-.4,.4)),b=.15,c=R.uniform(.7,1.2))
# the reception hall behind the deck
loft(0,[[(-30,0,-84),(30,0,-84),(30,12,-84),(20,20,-84),(-20,20,-84),(-30,12,-84)],[(-26,0,-52),(26,0,-52),(26,14,-52),(17,24,-52),(-17,24,-52),(-26,14,-52)]],.5,rings=(.4,1.4,.5,(80,1e9)))
box(3,(34,12.5,1),(0,6.6,-84.2),b=.1);box(0,(16.2,11.6,1.2),(-8.4,6.2,-84.6),b=.3);box(0,(16.2,11.6,1.2),(8.4,6.2,-84.6),b=.3);box(5,(34,.5,.5),(0,13.3,-84.9),b=0)
for s in(-1,1):box(4,(9,1.6,.4),(s*23,9,-84.4),b=0);box(4,(9,.8,.4),(s*23,6.2,-84.4),b=0)
windows((-17,16.4,-84.3),(34,0,0),14,(0,0,-1),(1.7,1.),p=.95);text('해오름 정거장',3.2,(0,18.6,-84.3),(-1,0,0),(0,1,0),4,None,.12)
# hub: a long drum with collars, tanks and a glazed nose
lathe(0,[(0,-92),(9,-91),(13,-87),(14.5,-80),(14.5,-58),(17,-56),(17,-22),(15,-20),(15,14),(19,16),(19,64),(15,66),(15,112),(18,114),(18,150),(12,158),(0,159)],(0,HY,0),k=28,b=.3)
lathe(4,[(9.4,-91.2),(13.3,-87.3),(13.6,-86),(9.6,-90)],(0,HY,0),k=28,c=.45)
for z in(-70,-38,-8,34,46,88,130):lathe(2 if z%4 else 7,[(15,z-1.4),(19.6,z-1.2),(19.6,z+1.2),(15,z+1.4)],(0,HY,0),k=28,b=.1)
for i in range(12):
  a=i/12*2*PI;c,s=math.cos(a),math.sin(a);box(1 if i%3 else 0,(5.4,1.4,30),(c*17.4,HY+s*17.4,-39),(0,0,a-PI/2),.3);box(3,(4.6,2.,34),(c*16,HY+s*16,90),(0,0,a-PI/2),.3)
  for q in range(8):
    if R.random()<.75:box(4,(1.1,.3,1.6),(c*18.2,HY+s*18.2,-51+q*3.4),(0,0,a-PI/2),0)
  if i%2:lathe(0,[(0,100),(2.6,101),(3.3,104),(3.3,132),(2.6,135),(0,136)],(c*21,HY+s*21,0),k=14,c=.9);pipe(2,[(c*17,HY+s*17,96),(c*21,HY+s*21,99)],.5)
truss(2,(0,HY,158),(0,HY,236),7,9,.3);lathe(0,[(0,236),(7,237),(8.5,241),(8.5,250),(4,254),(0,254)],(0,HY,0),k=20,b=.2);box(10,(1.6,1.6,1.6),(0,HY,256),b=.2)
for s in(-1,1): # panel wings on the tail girder
  for z,w in((178,1),(214,1)):
    beam(2,[(s*4,HY,z),(s*132,HY,z)],1.5)
    for i in range(8):box(1,(14.4,.35,26),(s*(16+i*15.4),HY,z),b=.05,c=(.05,.09,.2));box(2,(14.8,.5,.5),(s*(16+i*15.4),HY,z-13.2),b=.05);box(2,(14.8,.5,.5),(s*(16+i*15.4),HY,z+13.2),b=.05)
    for i in range(8):
      for q in(-1,0,1):box(3,(.25,.45,26),(s*(16+i*15.4+q*3.6),HY,z),b=0)
beam(2,[(0,HY+17,-30),(0,HY+62,-30)],1.2);beam(2,[(0,HY+17,-30),(5,HY+44,-30)],.5);lathe(9,[(.6,0),(5,1),(9,3.4),(11.5,7)],(0,HY+50,-31),'z',24,c=1.);cyl(2,.25,9,(0,HY+50,-27),'z',8);box(10,(1.1,1.1,1.1),(0,HY+63,-30),b=.1)
beam(0,[(0,HY-15,-60),(0,0,-66)],9,12);plant((-13,HY+15.6,-20),(26,0,0),(0,0,30),(0,1,0),6,8,.5,2.,(1.4,4))
part('hring')  # turns about the z axis, centred on the hub
K=30;RR=118
ringbox(0,RR-11,RR+9,-13,13,K,c=lambda i:R.uniform(.88,1.05),gap=.012,b=.5,p=.35);ringbox(1,RR+8.6,RR+11,-9,9,K,gap=.09,b=.3);ringbox(3,RR-12.4,RR-10.6,-10,10,K,b=.1);ringbox(7,RR+3.4,RR+4.4,-13.5,13.5,K*2,gap=.04,b=.05)
for i in range(K):
  a=(i+.5)/K*2*PI;c,s=math.cos(a),math.sin(a)
  for z in(-1,1):
    for y in(-6.4,-1.6):
      for q in range(-4,5):
        if R.random()<.74:e=a+q*.0205;ce,se=math.cos(e),math.sin(e);r=RR+y;box(4 if R.random()<.9 else 5,(1.5,1.2,.3),(ce*r,se*r,z*13.1),(0,0,a-PI/2),0,c=R.uniform(.6,1.1))
  if i%3==0:box(2,(6,2.4,12),(c*(RR+12),s*(RR+12),0),(0,0,a-PI/2),.3)
  if i%5==0:box(0,(9,5,20),(c*(RR-13.6),s*(RR-13.6),0),(0,0,a-PI/2),.6,c=.85);box(10,(.9,.9,.9),(c*(RR+14.4),s*(RR+14.4),0),b=0)
  if i%2:box(4,(6,.3,14),(c*(RR-12.8),s*(RR-12.8),0),(0,0,a-PI/2),0,c=(.55,.95,.62)) # gardens under glass on the inner face
for i in range(6):
  a=i/6*2*PI+PI/30;c,s=math.cos(a),math.sin(a);P=lambda r,z:(c*r,s*r,z);beam(0,[P(18,0),P(RR-11,0)],7,7);beam(2,[P(20,-6),P(RR-14,-6)],1.1);beam(2,[P(20,6),P(RR-14,6)],1.1)
  for r in range(28,100,12):beam(2,[P(r,-6),P(r+6,0),P(r,6)],.6);ringq=box(5 if r%24==4 else 4,(1.4,.3,3),(c*r-s*3.7,s*r+c*3.7,0),(0,0,a),0)
lathe(1,[(15.4,-7),(20.6,-6),(20.6,6),(15.4,7)],(0,0,0),k=30,b=.3)
# ================ the Argos shipyard: an open cradle of frames about the z axis, red and bare
part('yard')
for i,z in enumerate(range(-200,201,50)):
  part('yard' if i<5 else 'yard2')
  W,H=62,48;c=1. if i%2 else .85
  for s in(-1,1):truss(2,(s*W,-H,z),(s*W,H,z),9,6,.5);beam(13,[(s*(W+6.4),-H-4,z),(s*(W+6.4),H+4,z)],2.4,10,c=c,up=(0,0,1))
  for s in(-1,1):truss(2,(-W,s*H,z),(W,s*H,z),9,7,.5)
  for sx in(-1,1):
    for sy in(-1,1):box(13,(15,15,13),(sx*W,sy*H,z),(0,0,PI/4),1.2,c=c);box(10 if (i+sx*sy)%2 else 5,(1.4,1.4,1.4),(sx*(W+9),sy*(H+9),z),b=.1)
part('works')
for sx in(-1,1):
  for sy in(-1,1):beam(3,[(sx*62,sy*48,-206),(sx*62,sy*48,206)],6,6);beam(7,[(sx*58,sy*44,-206),(sx*58,sy*44,206)],.9);pipe(2,[(sx*67,sy*44,-200),(sx*67,sy*44,200)],1.1)
for z in(-150,-50,50,150): # travelling cranes with lamps
  for s in(-1,1):box(13,(9,8,17),(s*52,40,z),b=.8);beam(2,[(s*50,37,z),(s*22,26,z+6)],2.2);box(3,(5,5,7),(s*21,25,z+6),b=.5);box(5,(3,.6,4),(s*21,22.2,z+6),b=0);box(4,(.6,2.4,10),(s*47.3,38,z),b=0)
for s in(-1,1): # workshops along one flank, the control tower over the other
  loft(0 if s>0 else 13,[[(s*72,y0,z),(s*96,y0+2,z),(s*98,y1-4,z),(s*90,y1,z),(s*72,y1,z)] for z,y0,y1 in((-130,-22,8),(-40,-26,12),(70,-26,12),(120,-20,6))],.6,rings=(.45,1.6,.6,(80,1e9)),c=.8 if s>0 else None);windows((s*98.2,-6,-110),(0,0,210),40,(s,0,0),(2.2,1.2),p=.6,rows=2,V=(0,-5,0),m=5);plant((s*74,11,-110),(s*16,0,0),(0,0,200),(0,1,0),3,22,1,4,(3,7))
loft(13,[[(66,48,-20),(90,48,-20),(90,48,20),(66,48,20)],[(70,74,-14),(86,74,-14),(86,74,14),(70,74,14)],[(64,78,-19),(92,78,-19),(92,78,19),(64,78,19)],[(66,87,-16),(89,87,-16),(89,87,16),(66,87,16)]],.6);windows((63.8,82.5,-15),(0,0,30),9,(-1,.05,0),(2.6,3.4),m=5,p=1);beam(2,[(78,87,0),(78,120,0)],1.1);box(10,(1.6,1.6,1.6),(78,121,0),b=.1)
text('11',26,(98.6,0,60),(0,0,-1),(0,1,0),9,.8,.2);text('11',26,(-98.6,0,60),(0,0,1),(0,1,0),9,.8,.2)
# the unfinished ship: ribs, a spine, and plates on the after half
for i in range(23):
  z=-150+i*13;w=16+13*math.sin(min(1,(i+3)/16)*PI/2);h=w*.8;P=[(math.cos(a)*w*(1 if abs(math.cos(a))>.5 else .9),math.sin(a)*h,z) for a in[q/14*2*PI for q in range(15)]];beam(2,P,1.5,2.2,up=(0,0,1))
for a in range(8):t=(a+.5)/8*2*PI;beam(2,[(math.cos(t)*(16+13*math.sin(min(1,(i+3)/16)*PI/2))*.97,math.sin(t)*(16+13*math.sin(min(1,(i+3)/16)*PI/2))*.77,-150+i*13) for i in range(0,23,2)],1.)
loft(3,[[(-7,-5,z),(7,-5,z),(7,6,z),(-7,6,z)] for z in(-160,0,136)],.5)
for i in range(11):
  for q in range(8):
    if R.random()<.30+.075*i:
      z=0+i*12.4;a0,a1=q/8*2*PI+.03,(q+1)/8*2*PI-.03;w=30;h=24;put_=[];bm=bmesh.new()
      for r in(1.,1.05):
        for a,zz in((a0,z),(a1,z),(a1,z+12),(a0,z+12)):put_.append(bm.verts.new((math.cos(a)*w*r,math.sin(a)*h*r,zz)))
      for f in((0,1,2,3),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)):bm.faces.new([put_[j] for j in f])
      put(bm,R.choice((13,13,3,0)),R.uniform(.75,1.1),b=.2)
for x,y in((-10,-8),(10,-8),(0,9)):lathe(3,[(0,128),(8,129),(8,146),(5,150),(9,166),(8,166),(4,151),(0,150)],(x,y,0),k=20)
part('tank') # a fuel tank of the yard: what the raid is after. Centre at the origin
lathe(0,[(0,-24),(8,-23),(13,-19),(14,-12),(14,12),(13,19),(8,23),(0,24)],(0,0,0),k=24,b=.3,c=.85)
for z in(-14,-5,5,14):lathe(13,[(14,z-1.6),(15.2,z-1.4),(15.2,z+1.4),(14,z+1.6)],(0,0,0),k=24)
for i in range(6):
  a=i/6*2*PI;c,s=math.cos(a),math.sin(a);beam(2,[(c*15.3,s*15.3,-18),(c*15.3,s*15.3,18)],1.2);box(5,(.6,2.4,7),(c*14.6,s*14.6,0),(0,0,a),0)
for s in(-1,1):lathe(2,[(3,s*23),(5,s*24),(5,s*28),(3,s*29)],(0,0,0),k=16);box(10,(1.4,1.4,1.4),(0,0,s*30),b=0)
# ================ the asteroid: a tunnel cut by miners runs through it along a bent line
TUN=[(-40,-30,460),(-30,-10,300),(20,20,130),(30,10,0),(-10,-24,-140),(-40,-10,-300),(-20,20,-460)];TR=46
def rad(d):
  n=noise.fractal(d*1.5+Vector((3.1,7.7,1.3)),1.,2.1,5)*58+noise.noise(d*.9+Vector((9,2,5)))*46;k=0
  for i in range(16):
    v=Vector((noise.noise(Vector((i*3.3,.5,.1))),noise.noise(Vector((.2,i*2.7,.8))),noise.noise(Vector((.6,.4,i*4.1))))).normalized();w=.18+.22*abs(noise.noise(Vector((i*1.7,3,3))));t=d.angle(v)/w
    if t<1.35:k+=(-34*w/.3*(1-t*t) if t<1 else 9*math.sin((t-1)/.35*PI))
  return 330+n+k
part('rock');bm=bmesh.new();bmesh.ops.create_icosphere(bm,subdivisions=6,radius=1)
for v in bm.verts:d=v.co.normalized();v.co=d*rad(d)
rk=put(bm,12);rk.modifiers.clear();tb=bmesh.new();L=[]
def cat(P,t):
  t*=len(P)-1;i=min(int(t),len(P)-2);f=t-i;p=[Vector(P[max(0,min(len(P)-1,i+q))]) for q in(-1,0,1,2)];return .5*((2*p[1])+(p[2]-p[0])*f+(2*p[0]-5*p[1]+4*p[2]-p[3])*f*f+(3*p[1]-p[0]-3*p[2]+p[3])*f**3)
NS=64;LINE=[cat(TUN,i/NS) for i in range(NS+1)]
for i,p in enumerate(LINE):
  row=[]
  for q in range(28):a=q/28*2*PI;o=Vector((math.cos(a),math.sin(a),0));e=TR+4+7*noise.fractal((p+o*TR)*.03,1.,2.,3);row.append(tb.verts.new(p+o*e))
  L.append(row)
for P,Q in zip(L,L[1:]):
  for q in range(28):tb.faces.new((P[q],P[(q+1)%28],Q[(q+1)%28],Q[q]))
tb.faces.new(L[0]);tb.faces.new(L[-1]);OBJ['cutter']=[];part('cutter');ct=put(tb,12);part('rock')
q=rk.modifiers.new('t','BOOLEAN');q.operation='DIFFERENCE';q.object=ct;q.solver='EXACT';ct.hide_render=True
def inside(p):return p.length<rad(p.normalized())
part('mine') # props and lamps in the tunnel, rigs at both mouths
IN=[i for i in range(NS+1) if inside(LINE[i]+Vector((0,TR,0))) and inside(LINE[i]+Vector((0,-TR,0))) and inside(LINE[i]+Vector((TR,0,0))) and inside(LINE[i]-Vector((TR,0,0)))]
for i in IN[::3]:
  p=LINE[i];P=[(p.x+math.cos(a)*(TR+1),p.y+math.sin(a)*(TR+1),p.z) for a in[k/16*2*PI for k in range(17)]];beam(2,P,2.2,3.4,up=(0,0,1))
  for a in(.25,.75,1.25,1.75):x,y=math.cos(a*PI),math.sin(a*PI);box(13,(5,3.4,5.4),(p.x+x*(TR-.6),p.y+y*(TR-.6),p.z),(0,0,a*PI-PI/2),.4);box(5,(3,.5,3),(p.x+x*(TR-2.5),p.y+y*(TR-2.5),p.z),(0,0,a*PI-PI/2),0)
for a in(.1,.9,1.5):pipe(3 if a>1 else 2,[LINE[i]+Vector((math.cos(a*PI)*(TR-1),math.sin(a*PI)*(TR-1),0)) for i in IN],1.2)
for i in(IN[0],IN[-1]):
  p=LINE[i];z=1 if p.z>0 else -1
  for k in range(8):
    a=(k+.5)/8*2*PI;x,y=math.cos(a),math.sin(a);q=p+Vector((x*(TR+8),y*(TR+8),z*14));box(13 if k%2 else 7,(13,9,30),q,(0,0,a-PI/2),1.);box(10,(1.4,1.4,1.4),p+Vector((x*(TR+8),y*(TR+8),z*30.5)),b=0)
  s=1 if i==IN[0] else -1;q=p+Vector((s*(TR+42),34,z*26));truss(2,q+Vector((0,-60,-z*20)),q+Vector((0,40,0)),9,9,.5);box(0,(26,16,20),q+Vector((0,40,0)),b=1.);windows(q+Vector((-10,42,z*10.2)),(20,0,0),7,(0,0,z),(2,2.4),p=1);beam(2,[q+Vector((0,50,0)),q+Vector((-s*50,62,z*8)),q+Vector((-s*66,34,z*10))],2.4);box(5,(6,.6,6),q+Vector((0,31.6,0)),b=0);beam(2,[q+Vector((0,48,0)),q+Vector((0,76,0))],.9);box(10,(1.5,1.5,1.5),q+Vector((0,77,0)),b=0)
part('pod') # an escape pod
lathe(0,[(0,-3.4),(1.5,-3.2),(2.2,-2.3),(2.3,1.2),(2.9,2.2),(2.7,3.),(0,3.1)],(0,0,0),k=18,b=.1);lathe(5,[(2.32,-.5),(2.42,-.4),(2.42,.2),(2.32,.3)],(0,0,0),k=18);cyl(4,.62,.2,(0,0,-3.34),'z',14)
for i in range(4):a=i/4*2*PI+PI/4;box(13,(1.,.8,2.),(math.cos(a)*2.5,math.sin(a)*2.5,1.6),(0,0,a),.12);box(10,(.3,.3,.3),(math.cos(a)*2.95,math.sin(a)*2.95,1.2),b=0)
part('ferry') # the last ship home: a blunt hull under rows of cabins, nose at -z, 150 metres
def fs(z,w,t,k):return [(-w,-k*.5,z),(-w*.72,-k,z),(w*.72,-k,z),(w,-k*.5,z),(w,t*.5,z),(w*.66,t,z),(-w*.66,t,z),(-w,t*.5,z)]
loft(0,[fs(-78,4,3,4),fs(-70,9,7,7),fs(-52,13,10.5,9),fs(20,14,11,10),fs(48,12.5,10,9.5),fs(60,9,8,8)],.6,rings=(.4,1.2,.4,(40,1e9)))
loft(1,[fs(-50,14.3,-1,8.6),fs(18,15.2,-1,9.4),fs(44,13.6,-1,9)],.4)
loft(4,[[(-6.4,5.2,-73),(6.4,5.2,-73),(5.6,8,-66),(-5.6,8,-66)],[(-6.2,4.8,-73.6),(6.2,4.8,-73.6),(5.4,8.6,-66.4),(-5.4,8.6,-66.4)]],0)
for s in(-1,1):windows((s*13.6,2.2,-46),(s*.6,0,62),30,(s,0,0),(1.3,.9),p=.95,rows=2,V=(-s*.6,3.4,0))
for i in range(5):box(R.choice((0,7,13,1)),(17,5,11),(0,13.2,-38+i*12.6),b=.3);box(2,(18,.8,1),(0,11.4,-44.6+i*12.6),b=.1)
for x,y in((-8,-3),(8,-3),(0,5.4)):lathe(3,[(0,52),(4.6,54),(5.2,60),(3.4,66),(5.8,78),(5.2,78),(2.8,67),(0,66)],(x,y,0),k=20);lathe(8,[(0,69),(3,69.2),(3.2,70)],(x,y,0),k=16)
for s in(-1,1):beam(2,[(s*13,0,24),(s*30,0,34)],2,.8);box(1,(2.4,.5,26),(s*30,0,34),b=.1);[box(1,(10,.35,24),(s*(36+q*10.6),0,34),b=.05,c=(.05,.09,.2)) for q in(0,1)];box(10 if s<0 else 11,(1.,1.,1.),(s*52,0,34),b=0)
text('해오름 7호',4.2,(14.9,-3.6,-14),(0,0,-1),(0,1,0),9,.9,.15);text('해오름 7호',4.2,(-14.9,-3.6,-14),(0,0,1),(0,1,0),9,.9,.15);box(10,(1,1,1),(0,17,-50),b=0);beam(2,[(0,10,-50),(0,17,-50)],.4)
# ================ out
ALL_=['hcore','hring','yard','yard2','works','tank','rock','mine','pod','ferry']
if A[1]=='pack':
  O=pack(bake(['hcore'],['hcore'],24),20);O.update(pack(bake(['hring'],['hring'],20),20));O.update(pack(bake(['yard','yard2','works'],['yard','yard2','works'],30),20));O.update(pack(bake(['tank'],['tank'],10),20));O.update(pack(bake(['rock'],['rock'],90,64),20));O.update(pack(bake(['mine'],['mine','rock'],40),20));O.update(pack(bake(['pod'],['pod'],2),20));O.update(pack(bake(['ferry'],['ferry'],10),20))
  NU,NV=96,48;M_=[]
  for j in range(NV+1):
    t=j/NV*PI
    for i in range(NU):p=i/NU*2*PI;M_.append(round(rad(Vector((math.sin(t)*math.cos(p),math.cos(t),math.sin(t)*math.sin(p))))))
  f=os.path.join(HERE,'../../js/orbitpack.js');open(f,'w').write('window.ORBITPACK='+json.dumps(O,separators=(',',':'))+';');os.system(f'{sys.executable} {HERE}/vkzip.py {f}')
  open(f,'a').write('\nwindow.ORBITROCK='+json.dumps(dict(nu=NU,nv=NV,r=M_,tr=TR,line=[[round(c,1) for c in p] for p in LINE[::2]]),separators=(',',':'))+';\n')
else:
  MT={}
  def mk(m,c):
    k=(m,tuple(round(q,3) for q in c))
    if k in MT:return MT[k]
    x=bpy.data.materials.new('p');x.use_nodes=True;b=x.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*[min(q,1) for q in c],1);b.inputs['Roughness'].default_value=.5;b.inputs['Metallic'].default_value=.7 if m==2 else .1
    if m in(4,5,10,11):b.inputs['Emission Color'].default_value=(*c,1);b.inputs['Emission Strength'].default_value=3
    MT[k]=x;return x
  show=A[4].split(',')
  for n,L in OBJ.items():
    for o in L:
      o.data.materials.append(mk(o['m'],o['c'][:]));o.hide_render=n not in show
      if n=='hring':o.location=(0,HY,40)
  w=bpy.data.worlds.new('w');SC.world=w;w.use_nodes=True;b=w.node_tree.nodes['Background'];b.inputs[0].default_value=(.10,.16,.28,1);b.inputs[1].default_value=.9
  l=bpy.data.lights.new('s','SUN');l.energy=4.5;l.angle=.01;lo=bpy.data.objects.new('s',l);lo.rotation_euler=Vector((-.62,-.52,-.42)).to_track_quat('-Z','Y').to_euler();SC.collection.objects.link(lo)
  SC.render.engine='CYCLES';SC.cycles.samples=10;SC.cycles.use_denoising=False;SC.render.resolution_x,SC.render.resolution_y=1000,560;SC.render.image_settings.file_format='JPEG';SC.view_settings.view_transform='AgX';SC.cycles.max_bounces=3
  cam,look,lens=eval(A[3]);c=bpy.data.cameras.new('c');c.lens=lens;c.clip_end=9000;co=bpy.data.objects.new('c',c);d=Vector(look)-Vector(cam);z=-d.normalized();x=Vector((0,1,0)).cross(z).normalized();y=z.cross(x);co.matrix_world=Matrix.Translation(cam)@Matrix((x,y,z)).transposed().to_4x4();SC.collection.objects.link(co);SC.camera=co;SC.render.filepath=A[2];bpy.ops.render.render(write_still=True)
