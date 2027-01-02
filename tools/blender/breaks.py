# breaks.py : what comes off a front when it breaks, as unit pieces (x, z = the face, -.5 to .5; y = the thickness, stretched by the placer) -> js/breakpack.js
import sys,os,math,random;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import vk;from vk import *
ST='#8d9296';DA='#24272a';WH=(1.,1.,1.);GD=(.05,.07,.08)
def sheet(n,f,k,m,c,t=.16,x0=-.5,x1=.5,z0=-.5,z1=.5,hole=None,jag=None): # a plate that follows y=f(x,z)
  import bmesh
  bm=bmesh.new();N=k;V={}
  for s in(0,1):
    for i in range(N+1):
      for j in range(N+1):
        x=x0+(x1-x0)*i/N;z=z0+(z1-z0)*j/N
        if jag and jag(x,z):q=math.sin(i*12.9+j*78.2)*43758.5;e=math.sin(i*39.3+j*11.1)*24634.6;x+=(x1-x0)/N*.85*(q-math.floor(q)-.5);z+=(z1-z0)/N*.85*(e-math.floor(e)-.5)
        V[s,i,j]=bm.verts.new((x,f(x,z)-t*s,z))
  ok=lambda i,j:0<=i<N and 0<=j<N and not(hole and hole(x0+(x1-x0)*(i+.5)/N,z0+(z1-z0)*(j+.5)/N))
  for i in range(N):
    for j in range(N):
      if not ok(i,j):continue
      a=lambda s,p,q:V[s,p,q]
      bm.faces.new((a(0,i,j),a(0,i,j+1),a(0,i+1,j+1),a(0,i+1,j)));bm.faces.new((a(1,i,j),a(1,i+1,j),a(1,i+1,j+1),a(1,i,j+1)))
      for (di,dj),(p,q,r,s) in(((-1,0),(i,j,i,j+1)),((1,0),(i+1,j+1,i+1,j)),((0,-1),(i+1,j,i,j)),((0,1),(i,j+1,i+1,j+1))):
        if not ok(i+di,j+dj):bm.faces.new((a(0,p,q),a(1,p,q),a(1,r,s),a(0,r,s)))
  bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS')
  if jag: # only the largest piece that hangs together stays
    left=set(bm.verts);best=set()
    while left:
      st=[left.pop()];g=set(st)
      while st:
        for e in st.pop().link_edges:
          for w in e.verts:
            if w in left:left.discard(w);g.add(w);st.append(w)
      if len(g)>len(best):best=g
    bmesh.ops.delete(bm,geom=[v for v in bm.verts if v not in best],context='VERTS')
  put(n,bm,c,m,ang=28)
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
      k=.78+.4*r.random();box(n,(k,k,k),8,(w*.94,.62,h*.88),(x+r.uniform(-.006,.006),.16+r.uniform(-.06,.06),y),(0,r.uniform(-.02,.02),0),b=0)
  sheet(n,lambda x,z:-.08+.10*math.sin(x*23+z*17)*math.cos(z*31),11,6,'#8a8378',.30,-.47,.47,-.47,.47,hole=lambda x,z:max(abs(x),abs(z))>.36+.10*math.sin(x*19+z*13))
  for x,z in((-.2,-.3),(.25,.1),(-.1,.35)):cyl(n,ST,3,.008,.5,(x,-.4,z),'y',5)
def shard(n,P):
  import bmesh
  bm=bmesh.new();A=[bm.verts.new((x,-.05,z)) for x,z in P];B=[bm.verts.new((x,.05,z)) for x,z in P];k=len(P);bm.faces.new(A);bm.faces.new(B)
  for i in range(k):bm.faces.new((A[i],A[(i+1)%k],B[(i+1)%k],B[i]))
  put(n,bm,GD,1,flat=True)
def unit(n): # one bay of curtain wall as it lies after the blow: thin alloy, two sides buckled, one joint sprung open, slivers in the gasket
  r=random.Random(3);AL2='#5d646a'
  def prof(P,w,d): # an alloy tube seen edge on, in short straights
    for a,e in zip(P,P[1:]):
      dx,dz=e[0]-a[0],e[2]-a[2];al=abs(dx)>abs(dz);L=math.hypot(dx,dz)*1.03;c=((a[0]+e[0])/2,(a[1]+e[1])/2,(a[2]+e[2])/2)
      box(n,AL2,3,(L,d,w*.42) if al else (w,d,L),c,(0,-math.atan2(dz,dx),0) if al else (0,math.atan2(dx,dz),0),b=0)
  prof([(-.48,0,-.5),(-.47,.1,-.2),(-.40,.9,.06),(-.46,.3,.3),(-.49,0,.5)],.030,.80);prof([(.48,0,-.5),(.49,0,0),(.47,-.2,.28),(.37,-1.0,.47)],.030,.80)
  prof([(-.48,0,-.49),(0,.1,-.485),(.48,0,-.49)],.030,.8);prof([(-.49,0,.49),(-.1,.5,.46),(.20,.1,.50)],.030,.8);prof([(-.44,.5,.12),(.0,.15,.15),(.47,0,.14)],.024,.6)
  # what the gasket still holds: a few wide, low splinters, no two alike
  for x,z,sx,sz in((-.465,-.475,1,1),(.465,.12,-1,-1)):
    shard(n,[(x,z),(x+sx*r.uniform(.16,.26),z),(x+sx*r.uniform(.02,.06),z+sz*r.uniform(.16,.24))]);u=r.uniform(.30,.40);shard(n,[(x+sx*u,z),(x+sx*(u+r.uniform(.08,.14)),z),(x+sx*(u+.02),z+sz*r.uniform(.03,.06))])
def mull(n): # a length of alloy torn out of a front: bent where the bracket held it, a stub of the crossing bar, strips of gasket; lies along z
  P=[(0,0,-.5),(.02,.03,-.22),(.16,.10,-.02),(.10,.02,.20),(-.10,-.10,.5)]
  for a,e in zip(P,P[1:]):
    dx,dy,dz=(e[i]-a[i] for i in range(3));L=math.hypot(dx,dz)*1.02;c=tuple((a[i]+e[i])/2 for i in range(3));box(n,'#767d82',3,(.34,.62,L),c,(0,math.atan2(dx,dz),0),b=0);box(n,'#26292c',2,(.40,.12,L),(c[0],c[1]+.30,c[2]),(0,math.atan2(dx,dz),0),b=0)
  box(n,'#767d82',3,(1.1,.5,.03),(.55,.06,-.03),(0,.3,0),b=0);box(n,ST,3,(.5,.9,.05),(.0,-.5,-.24),(.2,0,0),b=0)
  strip(n,'#1c1e20',2,[(.1,.3,-.4),(.6,.5,-.33),(.5,.2,-.22),(.9,-.2,-.2)],.05,.05,(0,1,0))
def bar(n,a,b,t,c,m):
  strip(n,c,m,[a,b],t,t,(0,1,0) if abs(a[0]-b[0])+abs(a[2]-b[2])>.01 else (1,0,0))
# two whole stretches of a front, four bays by three storeys: they come down in one piece, folded where the slabs held them
def fold(x,z):return .95*abs(z+.14+.14*x)**1.1-.34+.75*max(0,x*.8+z-.46)-.60*max(0,-x+z*.7-.40)-.35*max(0,x-z*.5-.38)+.045*math.sin(x*11+z*7)
def rib(n,c,P,w,d): # a bar that follows the fold
  for (x0,z0),(x1,z1) in zip(P,P[1:]):
    a=(x0,fold(x0,z0),z0);e=(x1,fold(x1,z1),z1);bar(n,a,e,w,c,3)
def curtain(n):
  r=random.Random(11);X=[-.5+i/4 for i in range(5)];Z=[-.5+i/6 for i in range(7)]
  for i,x in enumerate(X):
    k=r.uniform(-.03,.03);P=[(x+k*math.sin(z*5),z) for z in [(-.5-(.06 if i%2 else -.03))+j*1.03/12 for j in range(13)]];rib(n,DA,P,.014,.02)
  for j,z in enumerate(Z):
    a,e=(0,16) if r.random()<.7 else (3,16);rib(n,DA,[(-.5+i/16,z+.004*math.sin(i)) for i in range(a,e+1)],.011 if j%2 else .018,.02)
  for i in range(4):
    for j in range(6):
      q=r.random();x0,x1,z0,z1=X[i]+.008,X[i+1]-.008,Z[j]+.008,Z[j+1]-.008;sp=j%2==0
      if q<(.10 if sp else .34):continue
      if q<.70 and not sp: # what the gasket still holds: shards along two sides of the bay
        for cx,sx,cz,sz in r.sample(((x0,1,z0,1),(x1,-1,z0,1),(x0,1,z1,-1),(x1,-1,z1,-1)),r.choice((1,2,2,3))):
          lx,lz=(x1-x0)*r.uniform(.35,.95),(z1-z0)*r.uniform(.35,.95);P=[(cx,cz),(cx+sx*lx,cz),(cx+sx*lx*r.uniform(.5,.75),cz+sz*lz*r.uniform(.15,.3)),(cx+sx*lx*r.uniform(.25,.4),cz+sz*lz*r.uniform(.3,.6)),(cx+sx*lx*r.uniform(.05,.2),cz+sz*lz*r.uniform(.6,.8)),(cx,cz+sz*lz)]
          plate(n,P,.02)
        continue
      sheet(n,lambda x,z:fold(x,z)+.02,4,3 if sp else 1,'#3a4045' if sp else GD,.03,x0,x1,z0,z1)
  for z in(-.5,-.167,.167):
    rib(n,ST,[(-.46+i*.92/8,z+.01) for i in range(9)],.022,.03)
    for x in(-.37,-.12,.13,.38):bar(n,(x,fold(x,z),z),(x+r.uniform(-.02,.02),fold(x,z)-.42,z+r.uniform(-.03,.03)),.014,ST,3)
def wallface(n):
  r=random.Random(7);W=[(-.5+(i+.5)/4,-.5+(j+.5)/3) for i in range(4) for j in range(3)]
  edge=lambda x,z:max(abs(x),abs(z))>.455+.05*math.sin(x*21+z*9)*math.cos(z*17-x*5)
  win=lambda x,z:any(abs(x-a)<.075 and abs(z-b-.01)<.085 for a,b in W)
  sheet(n,fold,36,8,WH,.13,hole=lambda x,z:edge(x,z) or win(x,z),jag=lambda x,z:max(abs(x),abs(z))>.36 and not any(abs(x-a)<.10 and abs(z-b-.01)<.11 for a,b in W))
  sheet(n,lambda x,z:fold(x,z)-.13,18,6,'#6f6a62',.10,-.47,.47,-.47,.47,hole=lambda x,z:edge(x*1.06,z*1.06) or win(x,z),jag=lambda x,z:False)
  for a,b in W:
    if r.random()<.25 or edge(a-.1,b) or edge(a+.1,b) or edge(a,b+.11):continue
    y=fold(a,b)-.03
    for s in(-1,1):box(n,'#d8dad8',3,(.008,.07,.168),(a+s*.072,y,b+.01),(0,r.uniform(-.06,.06),0),b=0);box(n,'#d8dad8',3,(.15,.07,.008),(a,y,b+.01+s*.082),b=0)
    box(n,'#d8dad8',3,(.008,.05,.165),(a+r.uniform(-.01,.01),y,b+.01),b=0)
    if r.random()<.6:shard2(n,a,y,b,r)
  for i in range(16):
    t=r.uniform(-.44,.44);s=r.choice((-1,1))
    a,b=((t,s*.40) if i%2 else (s*.40,t))
    if any(edge(a+u,b+v) or win(a+u,b+v) for u in(-.03,0,.03) for v in(-.03,0,.03)):continue
    d=(r.uniform(-.02,.02)+(s*.07 if i%2==0 else 0),r.uniform(-.25,.15),r.uniform(-.02,.02)+(s*.07 if i%2 else 0));y=fold(a,b)-.08;bar(n,(a,y,b),(a+d[0],y+d[1],b+d[2]),.005,'#7a3a22',3)
def plate(n,P,o): # a flat splinter that follows the fold
  import bmesh
  bm=bmesh.new();A=[bm.verts.new((x,fold(x,z)+o,z)) for x,z in P];B=[bm.verts.new((x,fold(x,z)+o-.02,z)) for x,z in P];k=len(P);bm.faces.new(A);bm.faces.new(B)
  for i in range(k):bm.faces.new((A[i],A[(i+1)%k],B[(i+1)%k],B[i]))
  put(n,bm,GD,1,flat=True)
def shard2(n,a,y,b,r):
  import bmesh
  bm=bmesh.new();s=r.choice((-1,1));P=[(a+s*.07,b-.07),(a+s*.07,b+.06),(a+s*.03,b-.01),(a-s*.03,b-.045),(a-s*.05,b-.07)];A=[bm.verts.new((x,y-.01,z)) for x,z in P];B=[bm.verts.new((x,y+.01,z)) for x,z in P];k=len(P);bm.faces.new(A);bm.faces.new(B)
  for i in range(k):bm.faces.new((A[i],A[(i+1)%k],B[(i+1)%k],B[i]))
  put(n,bm,GD,1,flat=True)
for n,f in dict(panel=panel,brickface=brickface,unit=unit,mull=mull,curtain=curtain,wallface=wallface).items():f(n)
vk.WALL=0
A=sys.argv[1:]
if 'p' in A:preview(['panel','brickface','unit','mull'],'/tmp/b1.jpg',step=1.5,cam=(1.5,2.6,-3.2),look=(0,0,0),lens=32,paint=((.6,.58,.52),(.42,.36,.27),(.1,.1,.1),(.1,.1,.1)))
if 'q' in A:preview(['curtain','wallface'],'/tmp/b2.jpg',step=11,cam=(9,9,-22),look=(0,5.4,0),lens=34,stand=(8.5,2.1,10),paint=((.6,.58,.52),(.6,.58,.52)))
if 'w' in A:save(list(OBJ),os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../js/breakpack.js'),'BREAKPACK')
