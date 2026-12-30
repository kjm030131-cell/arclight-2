# shelter.py : the hangar at a base, in modules that repeat. Metres are drawn at one eighth, so that the wear and grime of bk.py keep their grain
import sys;sys.path.insert(0,'/home/user/hat')
import bk;from bk import *
import time;T0=time.time();k=.125;size=int(sys.argv[1]) if len(sys.argv)>1 else 512
mat('wall',(.36,.385,.39),.62,.1,.35,.7);mat('lin',(.50,.51,.49),.7,.05,.25,.8);mat('stl',(.20,.225,.24),.5,.45,.6,.7);mat('dk',(.05,.056,.062),.6,.3,.4,.5);mat('ye',(.62,.38,.035),.5,.05,.85,.8);mat('gal',(.44,.455,.46),.38,.85,.25,.6)
mat('door',(.27,.31,.325),.52,.2,.6,.8);mat('red',(.42,.045,.025),.5,.05,.6,.7);mat('wh',(.70,.70,.66),.6,0,.4,.6);mat('gl',(.015,.03,.035),.08,0,0,.2);mat('rb',(.02,.02,.021),.9,0,.1,.4);mat('gn',(.13,.17,.12),.6,.1,.7,.8);mat('mis',(.60,.61,.60),.42,.1,.3,.4);mat('lamp',(.95,.93,.86),.4,0,0,0)
v=lambda t:tuple(x*k for x in t)
def B(p,m,s,l,r=(0,0,0),b=.05,seg=2):return box(p,m,v(s),v(l),r,b*k,seg)
def C(p,m,r,h,l,ax='y',n=16,b=.02,r2=None,rot=None):return cyl(p,m,r*k,h*k,v(l),ax,n,b*k,None if r2 is None else r2*k,rot)
def T(p,m,pts,r,n=8,kk=5):return tube(p,m,[v(q) for q in pts],r*k,n,kk)
def rod(p,m,a,b,r,n=8,sq=False):
  a,b=Vector(v(a)),Vector(v(b));d=b-a;e=d.to_track_quat('Z','Y').to_euler();c=(a+b)/2
  return box(p,m,(r*2*k,r*2*k,d.length),tuple(c),tuple(e),.02*k,1) if sq else cyl(p,m,r*k,d.length,tuple(c),'z',n,0,None,tuple(e))
def ibeam(p,m,a,b,h,w,up=(0,1,0),t=.05):
  a,b=Vector(v(a)),Vector(v(b));d=(b-a);L=d.length;z=d.normalized();y=Vector(up);y=(y-z*y.dot(z)).normalized();x=y.cross(z);M=Matrix((x,y,z)).transposed().to_euler();c=(a+b)/2
  for o,s in((y*(h/2*k),(w*k,t*k,L)),(y*(-h/2*k),(w*k,t*k,L)),(Vector((0,0,0)),(t*k,h*k,L))):box(p,m,s,tuple(c+o),tuple(M),.012*k,1)
def face(p,m,bm,D):
  # an open sheet that must look one way
  bm.normal_update();D=Vector(D)
  if sum((f.normal.dot(D)*f.calc_area() for f in bm.faces))<0:bmesh.ops.reverse_faces(bm,faces=bm.faces[:])
  me=bpy.data.meshes.new(p);bm.to_mesh(me);bm.free();o=bpy.data.objects.new(p,me);SC.collection.objects.link(o);o['mt']=m;PARTS.setdefault(p,[]).append(o);return o
def rib(p,m,x,y0,y1,z0,z1,n,d,ax='x'):
  # trapezoid sheeting: a wall skin at x, ribs running up
  bm=bmesh.new();L=[];w=(z1-z0)/n
  for i in range(n):
    q=z0+i*w
    for f,e in((0,0),(.38,0),(.5,1),(.88,1)):L.append((q+w*f,e*d))
  L.append((z1,0));lo=[];hi=[]
  for q,e in L:
    P=(x+e,y0,q) if ax=='x' else (q,y0,x+e);Q=(x+e,y1,q) if ax=='x' else (q,y1,x+e);lo.append(bm.verts.new(v(P)));hi.append(bm.verts.new(v(Q)))
  for i in range(len(L)-1):bm.faces.new((lo[i],lo[i+1],hi[i+1],hi[i]))
  D=((1 if d>0 else -1),0,0) if ax=='x' else (0,0,1 if d>0 else -1);return face(p,m,bm,D)
EA,PK,X=20.,25.,13.
sl=math.atan2(PK-EA,X)
# ---------- half a bay: x from 0 (ridge) to 13.6, z from 0 to 5. The other half is the same piece turned round
F='bay'
rib(F,'wall',13.62,1.2,EA+.5,0,5,10,.09);rib(F,'lin',13.05,3.2,EA-.2,0,5,7,-.05)
B(F,'lin',(.62,3.2,5),(13.35,1.6,2.5),b=.04);B(F,'ye',(.06,.35,5),(13.02,3.0,2.5),b=.01);B(F,'stl',(.25,1.2,5),(13.72,.6,2.5),b=.04)
ibeam(F,'stl',(12.55,0,.0),(12.55,EA-.6,.0),.85,.42,(1,0,0),.06);B(F,'stl',(1.3,.12,.9),(12.55,.06,0),b=.02)
for a in(-.45,.45):
  for c in(-.3,.3):C(F,'gal',.05,.14,(12.55+a,.16,c),n=6,b=0)
bu=(-math.cos(sl),math.sin(sl),0);nr=(math.sin(sl),math.cos(sl),0)
def onr(s,h,z):return(X-s*math.cos(sl)+h*nr[0],EA+s*math.sin(sl)+h*nr[1],z) # s metres up the slope from the eave, h above the inner line
LR=X/math.cos(sl)
# truss: two chords and a web
rod(F,'stl',onr(.4,-.35,0),onr(LR,-.35,0),.12,sq=True);rod(F,'stl',(12.5,EA-2.6,0),(0,PK-2.3,0),.11,sq=True)
N=8
for i in range(N+1):
  f=i/N;a=(12.5*(1-f)+0*f,(EA-2.6)*(1-f)+(PK-2.3)*f,0);b=onr(.5+(LR-.5)*f,-.4,0);rod(F,'stl',a,b,.055)
  if i<N:
    g=(i+1)/N;rod(F,'stl',a,onr(.5+(LR-.5)*g,-.4,0),.05);B(F,'gal',(.35,.35,.03),a,b=0,seg=1)
for s in(1.2,3.6,6.0,8.4,10.8,13.1):  # purlins
  a=onr(s,-.10,0);b=onr(s,-.10,5);ibeam(F,'gal',a,b,.26,.14,nr,.03)
# roof sheets: liner and standing seam
R=(0,0,-sl);mid=onr(LR/2,.06,2.5);B(F,'lin',(LR,.05,5),mid,R,b=0);mid=onr(LR/2-.4,.34,2.5);B(F,'wall',(LR+.9,.10,5),mid,R,b=.02)
for i in range(10):B(F,'wall',(LR+.9,.10,.05),onr(LR/2-.4,.44,.25+i*.5),R,b=.01,seg=1)
B(F,'stl',(.5,.35,5),(13.95,EA+.05,2.5),b=.04);C(F,'gal',.13,19.5,(13.95,10,2.5),n=12,b=0)
# services along the wall
B(F,'gal',(.5,.12,5),(12.75,14.2,2.5),b=.01);
for i in range(4):T(F,'rb' if i%2 else 'red',[(12.58+i*.11,14.33,0),(12.60+i*.11,14.30,2.5),(12.58+i*.11,14.33,5)],.05,6,3)
for y,m,r in((11.6,'red',.13),(12.1,'gal',.09),(16.6,'wh',.42)):
  C(F,m,r,5,(12.72 if r<.3 else 12.35,y,2.5),'z',16,0);C(F,'stl',r+.04,.12,(12.72 if r<.3 else 12.35,y,2.5),'z',16,.01)
B(F,'dk',(.9,.5,1.0),(12.35,16.0,3.8),b=.03)
# crane rail
ibeam(F,'ye',(11.7,17.3,0),(11.7,17.3,5),.6,.4,(0,1,0),.06);B(F,'gal',(.12,.14,5),(11.7,17.67,2.5),b=.02);B(F,'stl',(1.1,.5,.4),(12.2,16.9,0),b=.03)
# a lamp under the truss
lp=onr(6.4,-2.55,2.5);B(F,'dk',(1.5,.28,.7),lp,b=.05);B(F,'lamp',(1.3,.05,.52),(lp[0],lp[1]-.16,lp[2]),b=.01);rod(F,'gal',(lp[0],lp[1]+.1,2.5),(lp[0],lp[1]+2.0,2.5),.025)
# wall window strip high up on the outside, louvre
B(F,'dk',(.10,1.3,3.6),(13.78,17.6,2.5),b=.03)
for i in range(6):B(F,'wall',(.12,.05,3.5),(13.84,17.1+i*.2,2.5),(0,0,.5),b=0,seg=1)
# ---------- gear that stands along the wall, 5 m of it
F='stores'
B(F,'stl',(1.5,.12,4.6),(12.0,.95,2.5),b=.03)
for z in(.4,2.5,4.6):
  for x in(11.35,12.6):B(F,'stl',(.1,.95,.1),(x,.47,z),b=.01)
for i in range(3):
  B(F,'red',(.8,1.3,1.05),(12.4,.72+0,.85+i*1.25),b=.03)
  for j in range(5):B(F,'gal',(.03,.03,.7),(11.98,.28+j*.24,.85+i*1.25),b=.005,seg=1)
B(F,'dk',(.5,.35,.6),(11.9,1.2,1.0),b=.03);C(F,'gal',.12,.5,(11.9,1.26,2.0),'z',12);B(F,'gn',(.9,.5,1.1),(12.1,1.27,3.6),b=.04);C(F,'ye',.16,.4,(11.7,1.2,4.4),n=14)
B(F,'gal',(.06,2.0,4.6),(12.72,2.3,2.5),b=.01)
for i in range(11):B(F,'st' if 0 else 'dk',(.05,.4+.5*((i*7)%5)/5,.09),(12.66,2.4,.5+i*.42),b=.01,seg=1)
# ---------- a rack of missiles
F='rack'
for z in(-1.9,1.9):
  for x in(-1.1,1.1):B(F,'ye',(.14,3.4,.14),(x,1.7,z),b=.02)
  for y in(.5,1.5,2.5,3.4):B(F,'ye',(2.3,.12,.12),(0,y,z),b=.02)
for y in(.5,3.4):
  for x in(-1.1,1.1):B(F,'ye',(.12,.12,3.8),(x,y,0),b=.02)
for j in range(3):
  for i in range(3):
    x,y=(i-1)*.72,.86+j*1.0;C(F,'mis',.26,3.6,(x,y,0),'z',18,.02);C(F,'gn',.265,.5,(x,y,-1.0),'z',18,.01);C(F,'dk',.26,.7,(x,y,-2.12),'z',18,.02,.05);C(F,'rb',.2,.2,(x,y,1.85),'z',14,.02)
    for a in range(4):t=a*PI/2+PI/4;B(F,'dk',(.42,.03,.5),(x+math.cos(t)*.3,y+math.sin(t)*.3,1.5),(0,0,t),b=.005,seg=1)
for x in(-.9,.9):
  for z in(-1.5,1.5):C(F,'rb',.22,.16,(x,.22,z),'x',14,.03)
# ---------- the back wall
F='back'
rib(F,'wall',20.6,1.2,EA+.6,-14,14,56,.09,'z');rib(F,'lin',20.05,3.2,17.8,-13,13,36,-.05,'z')
for z,D,m in((20.08,-1,'lin'),(20.55,1,'wall')):
  bm=bmesh.new();bm.faces.new([bm.verts.new(v(q)) for q in((-13.6,EA-2.4,z),(13.6,EA-2.4,z),(13.6,EA+.4,z),(0,PK+.55,z),(-13.6,EA+.4,z))]);face(F,m,bm,(0,0,D))
B(F,'lin',(26.6,3.2,.6),(0,1.6,20.35),b=.04);B(F,'ye',(26,.35,.06),(0,3.0,20.02),b=.01);B(F,'stl',(27.6,1.2,.25),(0,.6,20.72),b=.04)
for x in(-8.7,-4.35,4.35,8.7):ibeam(F,'stl',(x,0,19.7),(x,EA+(1-abs(x)/13)*3.5,19.7),.6,.4,(0,0,1),.05)
# blast deflector
for i in range(9):B(F,'stl',(.92,5.6,.10),((i-4)*1.0,3.1,18.6),(-.42,0,0),b=.03)
for y in(1.0,3.0,5.0):B(F,'gal',(9.2,.18,.18),(0,y,18.75+(y-3.1)*-.42+.18),b=.02)
for x in(-4,0,4):rod(F,'stl',(x,4.6,18.0),(x,.1,19.5),.12)
# control room on a balcony, right hand side
B(F,'wh',(8,3.4,2.6),(8.6,9.7,18.75),b=.06);B(F,'gl',(7.2,1.5,.08),(8.6,10.1,17.42),b=.02);B(F,'stl',(8.6,.25,4.4),(8.6,7.9,17.9),b=.04)
for i in range(6):B(F,'wh',(.12,1.6,.14),(5.15+i*1.38,10.1,17.40),b=.01)
for i in range(9):B(F,'ye',(.06,1.1,.06),(4.4+i*1.05,8.55,15.75),b=.01,seg=1)
for y in(8.6,9.1):B(F,'ye',(8.5,.06,.06),(8.6,y,15.75),b=.01,seg=1)
for x in(5,12.2):rod(F,'stl',(x,7.8,15.9),(x,4.6,19.6),.11)
for i in range(16):B(F,'gal',(1.1,.05,.3),(3.7-i*.36,7.7-i*.5,17.2),(0,0,0),b=.01,seg=1)
for z in(16.65,17.75):rod(F,'ye',(4.1,8.9,z),(-1.9,.9,z),.04);rod(F,'stl',(4.1,7.85,z),(-1.9,-.1,z),.08,sq=True)
# switch cabinets and tanks on the other side
for i in range(4):B(F,'gn' if i%2 else 'lin',(1.5,3.0,1.0),(-11.6+i*1.65,1.5,19.4),b=.05);B(F,'dk',(1.1,.5,.04),(-11.6+i*1.65,2.3,18.88),b=.01)
for i in range(3):C(F,'red' if i==1 else 'wh',.55,3.0,(-6.0+i*0,1.6,17.2-i*1.3) if 0 else (-12.1+i*1.3,9.2,19.3),n=18,b=.15)
B(F,'stl',(4.6,.2,1.6),(-10.8,7.6,19.2),b=.03)
text(F,'wh','정비 3구역',k*1.5,v((-6.2,13.4,19.94)),(0,PI,0),.03*k)
C(F,'dk',1.6,.3,(0,16.2,19.95),'z',28,.05);C(F,'gal',1.25,.34,(0,16.2,19.9),'z',28,.03)
for i in range(6):B(F,'dk',(.35,1.15,.06),(math.sin(i*PI/3)*.62,16.2+math.cos(i*PI/3)*.62,19.70),(0,0,-i*PI/3),b=.02)
# ---------- the front: header, pockets for the leaves, posts. Leaves run at z = -20.5 and -21.0
F='front'
for s in(-1,1):
  B(F,'stl',(.7,22.8,.9),(s*11.4,11.4,-19.9),b=.05);B(F,'ye',(.74,2.4,.94),(s*11.4,1.2,-19.9),b=.03);B(F,'dk',(.76,.4,.96),(s*11.4,.8,-19.9),b=.02);B(F,'dk',(.76,.4,.96),(s*11.4,1.8,-19.9),b=.02)
  rib(F,'wall',-20.05,1.2,EA,min(s*11.7,s*17.6),max(s*11.7,s*17.6),12,-.07,'z');B(F,'stl',(5.9,1.2,.3),(s*14.65,.6,-20.0),b=.04);B(F,'stl',(.5,23.6,2.0),(s*17.6,11.8,-20.8),b=.06)
  B(F,'red',(.5,.7,.3),(s*12.3,3.0,-20.35),b=.04);C(F,'ye',.22,.35,(s*11.4,23.3,-20.4),n=14,b=.04)
for z,D,m in((-20.1,-1,'wall'),(-19.75,1,'lin')):
  bm=bmesh.new();bm.faces.new([bm.verts.new(v(q)) for q in((-13.8,EA+.3,z),(13.8,EA+.3,z),(0,PK+.6,z))]);face(F,m,bm,(0,0,D))
B(F,'door',(36,1.9,2.1),(0,23.4,-20.9),b=.08,seg=3);B(F,'stl',(36.2,.3,2.3),(0,24.4,-20.9),b=.04)
for i in range(18):B(F,'stl',(.12,1.5,.08),((i-8.5)*2,23.4,-21.98),b=.02)
for z in(-20.5,-21.0,-21.5):B(F,'gal',(35,.08,.10),(0,.05,z),b=.01,seg=1)
for i in range(3):B(F,'dk',(2.2,.35,.5),((i-1)*7,22.2,-22.0),b=.04);B(F,'lamp',(2.0,.05,.4),((i-1)*7,22.0,-22.0),b=.01)
text(F,'wh','격납고',k*1.35,v((0,23.4,-22.02)),(0,PI,0),.03*k)
# ---------- one leaf of the great door, 5.7 wide
F='leaf'
B(F,'door',(5.7,21.6,.22),(0,11.2,0),b=.04);
for x in(-2.7,2.7,0):B(F,'stl',(.24,21.6,.34),(x,11.2,0),b=.03)
for i in range(8):B(F,'stl',(5.5,.22,.32),(0,.6+i*3.02,0),b=.03)
for i in range(7):
  for s in(-1,1):
    c=(s*1.35,2.1+i*3.02,0)
    for q in(-1,1):B(F,'door',(2.2,2.5,.05),(c[0],c[1],q*.12),b=.06)
    if i in(1,4):rod(F,'stl',(c[0]-1,c[1]-1.2,.16),(c[0]+1,c[1]+1.2,.16),.05)
for i in range(5):B(F,'ye' if i%2==0 else 'dk',(1.12,.8,.36),(-2.24+i*1.12,.8,0),b=.01)
B(F,'rb',(.10,21.6,.4),(2.88,11.2,0),b=.03);B(F,'dk',(1.0,2.1,.1),(-1.3,1.7,-.16),b=.04)
for x in(-2.0,2.0):C(F,'gal',.22,.2,(x,.22,0),'z',18,.02);C(F,'gal',.16,.2,(x,22.1,0),'z',18,.02)
B(F,'gl',(1.5,.7,.3),(1.35,14.2,0),b=.05)
# ---------- service tower: platforms at 5, 9.5 and 14 m, open toward -x where the machine stands
F='tower'
for x in(.2,2.6):
  for z in(-3.0,3.0):B(F,'ye',(.26,15.6,.26),(x,7.9,z),b=.02)
for i,y in enumerate((5.,9.5,14.)):
  B(F,'stl',(2.9,.22,6.5),(1.35,y,0),b=.03);B(F,'gal',(2.7,.05,6.3),(1.35,y+.13,0),b=0,seg=1);B(F,'ye',(.10,.24,6.5),(-.12,y,0),b=.02)
  for r in(.55,1.1):
    B(F,'ye',(.06,.06,6.4),(2.75,y+r,0),b=.01,seg=1)
    for z in(-3.2,3.2):B(F,'ye',(2.8,.06,.06),(1.35,y+r,z),b=.01,seg=1)
    for z in(-2.35,2.35):B(F,'ye',(.06,.06,1.7),(-.1,y+r,z),b=.01,seg=1)
  for z in(-3.2,-1.5,0,1.5,3.2):B(F,'ye',(.07,1.1,.07),(2.75,y+.55,z),b=.01,seg=1)
  for z in(-3.2,-1.5,1.5,3.2):B(F,'ye',(.07,1.1,.07),(-.1,y+.55,z),b=.01,seg=1)
  B(F,'gn' if i%2 else 'red',(.8,.9,1.2),(2.1,y+.6,-2.2),b=.04);C(F,'dk',.35,.3,(2.45,y+1.5 if 0 else y+.7,1.6),'x',18,.04)
for i in range(3):
  y0=(.3,5.1,9.6)[i];y1=(5.,9.5,14.)[i];s=1 if i%2 else -1
  for z in(-3.0,3.0):rod(F,'stl',(.2,y0,z),(2.6,y1-.2,z),.05)
  rod(F,'stl',(2.6,y0,-s*3),(2.6,y1-.2,s*3),.05)
  n=11
  for j in range(n):B(F,'gal',(.8,.04,.26),(1.9,y0+(y1-y0)*(j+.5)/n,s*(-2.2+4.4*(j+.5)/n)),b=0,seg=1)
  for q in(1.5,2.3):rod(F,'stl',(q,y0,-s*2.3),(q,y1,s*2.3),.06,sq=True)
B(F,'stl',(3.2,.5,7),(1.35,.3,0),b=.05)
for z in(-2.8,2.8):
  for x in(.3,2.4):C(F,'gal',.26,.2,(x,.24,z),'x',16,.03)
T(F,'rb',[(2.3,14.4,2.0),(1.2,13.4,2.6),(1.6,11.2,2.9),(1.3,9.9,2.5)],.09);T(F,'red',[(2.2,14.4,1.4),(.6,12.8,1.9),(1.0,10.8,2.4),(1.5,9.9,2.1)],.06)
# ---------- the arm that holds the machine: a telescoping beam with a padded shoe toward -x
F='arm'
B(F,'ye',(3.0,.8,.8),(1.5,0,0),b=.06,seg=3);B(F,'dk',(2.4,.5,.84),(1.5,0,0),b=.03);B(F,'gal',(2.4,.52,.52),(-.7,0,0),b=.03);B(F,'stl',(.5,1.5,1.5),(-2.0,0,0),b=.10,seg=3)
for z in(-.62,.62):B(F,'rb',(.35,1.3,.42),(-2.35,0,z),(0,z*.5,0),b=.08,seg=3)
for y in(-.52,.52):C(F,'gal',.09,2.6,(.2,y,0),'x',12,.01);C(F,'dk',.15,1.3,(1.4,y,0),'x',14,.02)
T(F,'rb',[(2.6,.5,.3),(1.2,1.0,.5),(-.4,.9,.5),(-1.8,.5,.4)],.06)
# ---------- bridge crane, 23.4 m across
F='crane'
for z in(-1.3,1.3):B(F,'ye',(23.2,1.3,.5),(0,18.6,z),b=.05);[B(F,'stl',(.06,1.1,.06),(-11+i*2,18.6,z*1.21),b=0,seg=1) for i in range(12)]
for s in(-1,1):B(F,'ye',(.9,.8,4.6),(s*11.7,18.2,0),b=.06);[C(F,'gal',.32,.2,(s*11.7,17.9,z),'x',18,.03) for z in(-1.8,1.8)];B(F,'dk',(.7,.7,.9),(s*11.0,18.6,2.0),b=.05)
F='hook'
B(F,'dk',(2.6,.9,2.4),(0,19.6,0),b=.08,seg=3);C(F,'gal',.55,1.5,(0,19.7,0),'x',22,.04);[C(F,'gal',.045,5.2,(x,16.6,z),n=6,b=0) for x in(-.35,.35) for z in(-.2,.2)];B(F,'ye',(1.3,1.1,.8),(0,13.8,0),b=.12,seg=3);C(F,'dk',.4,.9,(0,13.9,0),'z',18,.03)
T(F,'gal',[(0,13.3,0),(0,12.7,0),(.5,12.2,0),(.1,11.7,0),(-.5,12.0,0)],.14,10,6)
print('built',time.time()-T0,flush=True)
J,n=join(gap=6);print('joined',len(J.data.polygons),time.time()-T0,flush=True);unwrap(J,.0008,60);print('uv',time.time()-T0,flush=True)
dump(J,n,'/home/user/hat/shelter',6);print('dumped',time.time()-T0,flush=True)
if size>16:bake(J,size,'/home/user/hat/shelter',int(sys.argv[2]) if len(sys.argv)>2 else 8);print('baked',time.time()-T0,flush=True)
