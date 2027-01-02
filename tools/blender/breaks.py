# breaks.py : what comes off a front when it breaks, as unit pieces (x, z = the face, -.5 to .5; y = the thickness, stretched by the placer) -> js/breakpack.js
import sys,os,math,random;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import vk;from vk import *
ST='#8d9296';DA='#24272a';WH=(1.,1.,1.);GD=(.05,.07,.08)
def sheet(n,f,k,m,c,t=.16,x0=-.5,x1=.5,z0=-.5,z1=.5,hole=None): # a plate that follows y=f(x,z)
  import bmesh
  bm=bmesh.new();N=k;V={}
  for s in(0,1):
    for i in range(N+1):
      for j in range(N+1):
        x=x0+(x1-x0)*i/N;z=z0+(z1-z0)*j/N;V[s,i,j]=bm.verts.new((x,f(x,z)-t*s,z))
  ok=lambda i,j:0<=i<N and 0<=j<N and not(hole and hole(x0+(x1-x0)*(i+.5)/N,z0+(z1-z0)*(j+.5)/N))
  for i in range(N):
    for j in range(N):
      if not ok(i,j):continue
      a=lambda s,p,q:V[s,p,q]
      bm.faces.new((a(0,i,j),a(0,i,j+1),a(0,i+1,j+1),a(0,i+1,j)));bm.faces.new((a(1,i,j),a(1,i+1,j),a(1,i+1,j+1),a(1,i,j+1)))
      for (di,dj),(p,q,r,s) in(((-1,0),(i,j,i,j+1)),((1,0),(i+1,j+1,i+1,j)),((0,-1),(i+1,j,i,j)),((0,1),(i,j+1,i+1,j+1))):
        if not ok(i+di,j+dj):bm.faces.new((a(0,p,q),a(1,p,q),a(1,r,s),a(0,r,s)))
  bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS');put(n,bm,c,m,ang=28)
def panel(n): # a facing sheet torn off its rails: one corner folded up, its edges turned back, two rails still on it
  f=lambda x,z:.18+.9*max(0,x+z-.45)**1.5-.5*max(0,-x+z*.4-.38)+.06*math.sin(x*7+z*3)
  sheet(n,f,9,8,WH,.10)
  for z in(-.49,.49):box(n,WH,8,(.94,.42,.02),(-.02,-.05,z),b=0)
  box(n,WH,8,(.02,.42,.94),(-.49,-.05,0),b=0)
  for x in(-.26,.24):
    box(n,ST,3,(.045,.30,1.10),(x,-.18,.04),(0,.02*x,0),b=0);box(n,ST,3,(.09,.06,1.10),(x,-.34,.04),b=0)
    for z in(-.3,.25):box(n,DA,3,(.07,.26,.07),(x,-.42,z),(0,.5,0),b=0)
def brickface(n): # a piece of brickwork, toothed where it tore, mortar and ties behind
  r=random.Random(5);w,h=.25,.10
  for j in range(10):
    y=-.5+(j+.5)*h
    for i in range(-1,5):
      x=-.5+(i+.5)*w+(w/2 if j%2 else 0)
      e=max(abs(x)/.5,abs(y)/.5)
      if abs(x)>.52 or e>.80 and r.random()<.42 or e>.62 and r.random()<.10:continue
      k=.78+.4*r.random();box(n,(.33*k,.14*k,.09*k),6,(w*.94,.62,h*.88),(x+r.uniform(-.006,.006),.16+r.uniform(-.06,.06),y),(0,r.uniform(-.02,.02),0),b=0)
  sheet(n,lambda x,z:-.08+.10*math.sin(x*23+z*17)*math.cos(z*31),11,6,'#8a8378',.30,-.47,.47,-.47,.47,hole=lambda x,z:max(abs(x),abs(z))>.36+.10*math.sin(x*19+z*13))
  for x,z in((-.2,-.3),(.25,.1),(-.1,.35)):cyl(n,ST,3,.008,.5,(x,-.4,z),'y',5)
def shard(n,P):
  import bmesh
  bm=bmesh.new();A=[bm.verts.new((x,-.05,z)) for x,z in P];B=[bm.verts.new((x,.05,z)) for x,z in P];k=len(P);bm.faces.new(A);bm.faces.new(B)
  for i in range(k):bm.faces.new((A[i],A[(i+1)%k],B[(i+1)%k],B[i]))
  put(n,bm,GD,1,flat=True)
def unit(n): # one bay of curtain wall: frame bent out of square, transom, what glass the gasket still holds
  for s in(-1,1):box(n,DA,3,(.055,1,1.0),(s*.47,0,0),(0,.012*s,0),b=0);box(n,DA,3,(.94,1,.055),(0,0,s*.47),(0,.02*s,0),b=0)
  box(n,DA,3,(.90,.7,.04),(.0,0,.14),(0,-.03,0),b=0);box(n,ST,3,(.10,.9,.06),(-.3,-.3,-.47),b=0);box(n,ST,3,(.10,.9,.06),(.3,-.3,-.47),b=0)
  for P in(((-.44,-.44),(-.05,-.44),(-.20,-.25),(-.34,-.20),(-.44,.02)),((.44,.44),(.10,.44),(.22,.30),(.30,.33),(.44,.18)),((.44,-.44),(.25,-.44),(.33,-.30),(.44,-.24)),((-.44,.44),(-.44,.24),(-.33,.30),(-.18,.44))):shard(n,P)
for n,f in dict(panel=panel,brickface=brickface,unit=unit).items():f(n)
vk.WALL=0
A=sys.argv[1:]
if 'p' in A:preview(['panel','brickface','unit'],'/tmp/b1.jpg',step=1.5,cam=(1.5,2.6,-3.2),look=(0,0,0),lens=32,paint=((.6,.58,.52),(.5,.5,.5),(.1,.1,.1)))
if 'w' in A:save(list(OBJ),os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../js/breakpack.js'),'BREAKPACK')
