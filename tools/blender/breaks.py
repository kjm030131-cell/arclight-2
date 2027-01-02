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
# behind the facing: what it was cast on, rough where it tore from the floors, with the steel net showing where the cover came off
  nz=lambda x,z:math.sin(x*31+z*11)*math.sin(z*27-x*9)*.5+math.sin(x*67+z*43)*.28+math.sin(z*83-x*59)*.22
  gone=lambda x,z:nz(x*.8+.3,z*.8)>.47 # the cover fell off here
  e2=lambda x,z:max(abs(x),abs(z))>.44+.045*math.sin(x*17+z*13+1)*math.cos(z*23-x*7)+.02*math.sin(x*53+z*61)
  tooth=lambda x,z:max(abs(x),abs(z))>.34 and not any(abs(x-a)<.10 and abs(z-b-.01)<.11 for a,b in W)
  sheet(n,lambda x,z:fold(x,z)-.13-.030*nz(x,z)-.012*math.sin(x*141+z*97),27,9,'#8b857b',.07,-.48,.48,-.48,.48,hole=lambda x,z:e2(x,z) or win(x,z),jag=tooth)
  sheet(n,lambda x,z:fold(x,z)-.20-.035*nz(x,z)-.016*math.sin(x*151+z*89),25,9,'#7d776d',.06,-.47,.47,-.47,.47,hole=lambda x,z:e2(x*1.06,z*1.06) or win(x,z) or gone(x,z),jag=lambda x,z:tooth(x,z) or nz(x*.8+.3,z*.8)>.30)
  back=lambda x,z:fold(x,z)-.215
  for i in range(-5,6): # the net
    for ax in(0,1):
      u=i*.083+r.uniform(-.006,.006);run=[]
      for j in range(-20,21):
        v=j*.0235;x,z=(u,v) if ax else (v,u);bad=e2(x*1.02,z*1.02) or win(x,z)
        if bad or j==20:
          if len(run)>2:
            # the cut ends are bent out of the plane
            x0,z0=run[-1];q=r.uniform(.03,.09);d=(0,q) if ax else (q,0);k=r.uniform(-.22,.10)
            P3=[(a,back(a,b)+(.0 if gone(a,b) else .03),b) for a,b in run[::2]]+[(x0,back(x0,z0),z0),(x0+d[0],back(x0,z0)+k,z0+d[1])]
            strip(n,'#5a2c18',3,P3,.0038,.010,(0,1,0))
          run=[]
        else:run.append((x,z))
  for zf in(-.333,0.,.333): # stubs of the floors it was tied to
    run=[]
    for j in range(25):
      x=-.44+.88*j/24;bad=e2(x*1.04,zf) or nz(x*2.1+zf*3,zf*2)>.42 or (zf!=0. and False)
      if bad or j==24:
        if len(run)>1:
          import bmesh
          bm=bmesh.new();V=[]
          for x1 in run:
            h=.24+.13*nz(x1*1.7+zf,zf)+r.uniform(-.05,.05);y=fold(x1,zf)-.18;V.append([bm.verts.new(c) for c in((x1,y,zf-.016),(x1+r.uniform(-.01,.01),y-h,zf-.013+r.uniform(-.006,.006)),(x1+r.uniform(-.01,.01),y-h*r.uniform(.8,1.05),zf+.013+r.uniform(-.006,.006)),(x1,y,zf+.016))])
          for A,B in zip(V,V[1:]):
            for q in range(3):bm.faces.new((A[q],A[q+1],B[q+1],B[q]))
          for A in(V[0],V[-1]):bm.faces.new(A)
          put(n,bm,'#918b81',9,ang=24)
          for x1 in run[1:-1]:
            y=fold(x1,zf)-.34;strip(n,'#5a2c18',3,[(x1,y,zf),(x1+r.uniform(-.015,.015),y-.12,zf+r.uniform(-.01,.01)),(x1+r.uniform(-.04,.04),y-r.uniform(.18,.34),zf+r.uniform(-.05,.05))],.004,.004,(0,0,1))
        run=[]
      else:run.append(x)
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
# a floor torn through where the side of a building went: it hangs from its own steel. z 0 = the edge that holds, 1 = the torn edge; y 0 = top of the floor, -1 = underside. Made for about 3.2 x .26 x 2.6 m
def deck(n,sd,fin,tile):
  import bmesh
  r=random.Random(sd);X,Y,Z=3.2,.26,2.6;nz=lambda a,b:math.sin(a*5.1+sd)*.5+math.sin(a*13.7+b*3+sd*2)*.3+math.sin(a*29+sd*5)*.2
  edge=lambda x:.86+.11*nz(x,0)-(.30 if abs(x-(.17 if sd%2 else -.21))<.13 else 0) # a bite out of the lip
  sag=lambda x,z:-.55*max(0,z-.45)**1.6*(1+.5*math.sin(x*4+sd))-.06*math.sin(z*9+x*5+sd)
  side=lambda z:.47+.045*math.sin(z*17+sd)+.02*math.sin(z*41+sd)
  def layer(y0,y1,back,col,m,rough,z0=0.,k=16,l=12):
    bm=bmesh.new();V=[]
    for s in(0,1):
      for i in range(k+1):
        u=-1+2*i/k
        for j in range(l+1):
          t=j/l;zz=z0+(max(z0+.05,edge(u*.5)-back-.05*abs(nz(u*.5+.3,1))*(back>0))-z0)*t;x=u*side(zz)*(1-.05*back)
          q=rough*(r.random()-.5) if 0<i<k or j==l else 0
          if j==l and s:zz-=.05+.05*r.random()
          V.append(bm.verts.new((x+(q*.03 if j==l else 0),(y0 if s==0 else y1)+sag(x,zz)+q*.10,zz+(q*.05 if j==l else 0))))
    a=lambda s,i,j:V[s*(k+1)*(l+1)+i*(l+1)+j]
    for i in range(k):
      for j in range(l):bm.faces.new((a(0,i,j),a(0,i,j+1),a(0,i+1,j+1),a(0,i+1,j)));bm.faces.new((a(1,i,j),a(1,i+1,j),a(1,i+1,j+1),a(1,i,j+1)))
      bm.faces.new((a(0,i,l),a(1,i,l),a(1,i+1,l),a(0,i+1,l)));bm.faces.new((a(0,i+1,0),a(1,i+1,0),a(1,i,0),a(0,i,0)))
    for j in range(l):bm.faces.new((a(0,0,j+1),a(0,0,j),a(1,0,j),a(1,0,j+1)));bm.faces.new((a(0,k,j),a(0,k,j+1),a(1,k,j+1),a(1,k,j)))
    return put(n,bm,col,m,ang=30)
  layer(-.16,-1.,0,'#8b857b',9,1.) # the concrete
  layer(-.02,-.17,.10,'#6f6a61',9,.7,.05) # screed
  layer(.07,-.03,.24+.03*sd,fin,6,.25,.07,k=14,l=8) # what people walked on
  for i in range(7): # tiles left lying at its lip
    x=r.uniform(-.38,.38);z=edge(x)-r.uniform(.16,.34);box(n,tile,6,(.14,.07,.17),(x,.10+sag(x,z),z),(r.uniform(-.3,.3)*.1,r.uniform(-.6,.6),0),b=0)
  def rod(P,t=.026,c='#5a2c18',w=None):strip(n,c,3,[(a*X,b*Y,q*Z) for a,b,q in P],w or t,t,(0,1,0) if abs(P[0][0]-P[-1][0])>.04 and abs(P[0][2]-P[-1][2])<.06 else (1,0,0)).data.transform(Matrix.Diagonal((1/X,1/Y,1/Z,1)))
  for y in(-.34,-.82): # two nets of steel, bent the way the floor went
    for i in range(11):
      x=-.44+.88*i/10+r.uniform(-.012,.012);e=edge(x);L=r.uniform(.07,.30);d=r.uniform(-1.3,.25);w=r.uniform(-.05,.05);z0=e-.10
      rod([(x,y+sag(x,z0),z0),(x+w*.2,y+sag(x,z0)+d*.10,z0+.10+L*.35),(x+w*.7,y+sag(x,z0)+d*.45,z0+.10+L*.70),(x+w*1.4,y+sag(x,z0)+d,z0+.10+L)])
      rod([(x,y-.02,.06),(x,y+.05,-.05),(x,y+.30,-.13)]) # the ones that hold it
  for z in(.16,.34,.52,.70):
    for s in(-1,1):
      if r.random()<.75:x=s*(side(z)-.03);rod([(x,-.5+sag(x,z),z),(x+s*.05,-.55+sag(x,z),z+.01),(x+s*r.uniform(.08,.13),-.5-r.uniform(0,.9)+sag(x,z),z+r.uniform(-.02,.05))])
  # underneath: what is left of the ceiling
  for x in(-.30,.02,.33):
    if r.random()<.9:
      z1=edge(x)-.05;box(n,'#b9bcbd',3,(.014,.10,z1-.15),(x,-1.45+sag(x,.6)*.6,.15+(z1-.15)/2),(r.uniform(-.25,.15),r.uniform(-.06,.06),0),b=0)
      for z in(.25,z1-.15):cyl(n,ST,3,.002,.5,(x,-1.2,z),'y',4)
  x=.14 if sd%2 else -.1;P=[(x,-1.35,.05),(x+.01,-1.4,.5),(x+.015,-1.7,edge(x)),(x+.03,-3.2,edge(x)+.16)];rod(P,.06,'#30343a');rod([(a+.03,b+.05,c*.97)for a,b,c in P],.022,'#8d2f22')
# the end of a column that was pulled apart: the corners spalled off, a cage of steel splayed out. y up; 0 = where it still is whole, 1 = the tips. About 1.1 x 1.6 x 1.1 m
def stump(n):
  import bmesh
  r=random.Random(9);bm=bmesh.new();K=16;R=[]
  for j,(y,s) in enumerate([(-.02,.43),(.10,.42),(.20,.38),(.30,.30),(.40,.20),(.47,.09)]):
    L=[]
    for i in range(K):
      a=i/K*2*PI+.2;q=1/max(abs(math.cos(a)),abs(math.sin(a)));w=s*min(q,1.28)*(1+(r.random()-.5)*.28*min(1,j));L.append(bm.verts.new((math.cos(a)*w,y+(r.random()-.5)*.08*min(1,j),math.sin(a)*w)))
    R.append(L)
  for A,B in zip(R,R[1:]):
    for i in range(K):bm.faces.new((A[i],B[i],B[(i+1)%K],A[(i+1)%K]))
  bm.faces.new(R[-1]);put(n,bm,'#8b857b',9,ang=24)
  P=[(a,b) for a in(-.34,-.12,.12,.34) for b in(-.34,.34)]+[(a,b) for a in(-.34,.34) for b in(-.12,.12)]
  for x,z in P:
    o=r.uniform(.05,.30);h=r.uniform(.66,1.);u=r.uniform(-.16,.16);l=math.hypot(x,z);strip(n,'#5a2c18',3,[(x,.0,z),(x*1.05,.34,z*1.05),(x*(1+o)+u*.3,.34+(h-.34)*.55,z*(1+o)-u*.3),(x*(1+o*2.6)+u,h,z*(1+o*2.6)-u)],.030,.030,(x/l,0,z/l))
  for y in(.16,.33,.47): # the hoops, sprung open
    q=.37+y*.05;strip(n,'#5a2c18',3,[(-q,y,-q),(q,y+.02,-q),(q,y,q),(-q,y-.03,q),(-q-.05,y+.05,-q+.28)],.018,.018)
for n,f in dict(panel=panel,brickface=brickface,unit=unit,mull=mull,curtain=curtain,wallface=wallface,deck1=lambda n:deck(n,1,'#57606b','#4b545f'),deck2=lambda n:deck(n,2,'#8a6a48','#7d5f40'),stump=stump).items():f(n)
vk.WALL=0
A=sys.argv[1:]
if 'p' in A:preview(['panel','brickface','unit','mull'],'/tmp/b1.jpg',step=1.5,cam=(1.5,2.6,-3.2),look=(0,0,0),lens=32,paint=((.6,.58,.52),(.42,.36,.27),(.1,.1,.1),(.1,.1,.1)))
if 'q' in A:preview(['curtain','wallface'],'/tmp/b2.jpg',step=11,cam=(9,9,-22),look=(0,5.4,0),lens=34,stand=(8.5,2.1,10),paint=((.6,.58,.52),(.6,.58,.52)))
if 'b' in A:
  for k in('curtain','wallface'):
    for o in OBJ[k]:o.data.transform(Matrix.Translation((0,3.2,0))@Matrix.Rotation(2.5,4,'X')@Matrix.Diagonal((9.5,3,9.2,1)))
  preview(['wallface','curtain'],'/tmp/b4.jpg',step=11,cam=(7,11,-17),look=(0,2.5,0),lens=34,paint=((.6,.58,.52),(.6,.58,.52)))
if 'd' in A:
  for k,q in(('deck1',(3.2,.26,2.6)),('deck2',(3.2,.26,2.6)),('stump',(1.1,1.6,1.1))):
    for o in OBJ[k]:o.data.transform((Matrix.Translation((0,2.9,0))@Matrix.Rotation(.95,4,'X') if k!='stump' else Matrix())@Matrix.Diagonal((*q,1)))
  preview(['deck1','deck2','stump'],'/tmp/b3.jpg',step=4,cam=(3.5,3.2,9.5),look=(0,1.5,0),lens=34,paint=((.6,.58,.52),)*3)
if 'w' in A:save(list(OBJ),os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../js/breakpack.js'),'BREAKPACK',ground=False)
