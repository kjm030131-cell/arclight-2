# region.py : the pieces that tell one Korean region from another, true to size: tiled ridges and eaves, lattice doors, tin roof trims, glazed-in balconies,
# machine rooms, tanks, solar racks, outside stairs, ventilators, a steeple -> js/regionpack.js      usage: region.py p (look) | w (write)
# x runs along the wall or ridge, y up, the street at -z. stuff 0 and 8 take the building's own colour
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import vk;from vk import *
import random
AL='#c9cccb';DA='#24272a';ST='#8d9296';CC='#a9a59c';WH=(1.,1.,1.);WD='#6b4327';WK='#4a2d1b';LIME='#dcd8cb';GL=(.07,.09,.11);R=random.Random(4)
def half(n,c,m,r,L,loc,k=8,t=.0): # a half round tile lying along z
  poly(n,c,m,[(r*math.cos(PI*i/k),r*math.sin(PI*i/k)) for i in range(k+1)],-L/2,L/2,'z',b=0,loc=loc)
def frame(n,x0,x1,y0,y1,z,t,d,c,m):
  for x in(x0+t/2,x1-t/2):box(n,c,m,(t,y1-y0,d),(x,(y0+y1)/2,z+d/2),b=0)
  for y in(y0+t/2,y1-t/2):box(n,c,m,(x1-x0-2*t,t,d),((x0+x1)/2,y,z+d/2),b=0)
# ---- old tiled houses
def giwar(n): # one metre of ridge: bedding, four courses of flat tile, the round cover tiles with their joints
  box(n,(.62,.62,.62),8,(1,.10,.40),(0,.02,0),b=0)
  for i in range(4):
    w=.30-.012*i;c=(.92,.92,.95) if i%2 else (.72,.72,.74);box(n,c,8,(1,.050,w),(0,.095+.058*i,0),b=0);box(n,(.42,.42,.42),8,(1,.010,w-.05),(0,.126+.058*i,0),b=0)
  for k in range(3):
    x=-.335+.335*k;P=[(.115*math.cos(PI*i/6),.125*math.sin(PI*i/6)) for i in range(7)];poly(n,(1,1,1),8,[(z,y) for z,y in P],x-.158,x+.168,'x',b=0,loc=(0,.315,0));poly(n,(.8,.8,.82),8,[(z*1.16,y*1.13) for z,y in P],x-.168,x-.120,'x',b=0,loc=(0,.315,0))
def giwae(n): # 1.2 m of eave seen from below and in front. z=0 is the tile edge, the wall is at +z
  for i in range(4):
    x=-.45+.3*i;half(n,(1,1,1),8,.088,.62,(x,.035,.31),5);cyl(n,(.86,.86,.88),8,.098,.045,(x,.050,-.012),'z',9);cyl(n,(.60,.60,.62),8,.060,.012,(x,.050,-.040),'z',8)
    poly(n,(.70,.70,.72),8,[(-.15,.02),(-.10,-.045),(0,-.075),(.10,-.045),(.15,.02),(.13,.035),(0,-.030),(-.13,.035)],-.03,.02,'z',b=0,loc=(x+.15 if i<3 else x-.15-.9,0,0))
  box(n,LIME,6,(1.2,.045,.05),(0,-.035,.06),b=0);box(n,WD,6,(1.2,.075,.12),(0,-.095,.13),b=0)
  for i in range(4):
    x=-.45+.3*i;cyl(n,WD,6,.058,1.15,(x,-.165+.02,.70),'z',6,rot=(-.20,0,0));cyl(n,'#8a5a34',6,.060,.012,(x,-.255+.02,.128),'z',6,rot=(-.20,0,0))
def giwaend(n): # the tile that closes a ridge: a shouldered end plate curling up, looks along +x
  P=[(-.26,-.02),(-.24,.20),(-.16,.40),(0,.52),(.16,.40),(.24,.20),(.26,-.02)];poly(n,(.95,.95,.97),8,[(z,y) for z,y in P],.0,.09,'x',b=.015)
  for r,y,t in((.13,.20,.05),(.075,.20,.075)):cyl(n,(.72,.72,.74) if r>.1 else (1,1,1),8,r,t,(.09+t/2-.01,y,0),'x',14)
  for s in(-1,1):box(n,(.8,.8,.82),8,(.05,.05,.15),(.10,.37,s*.10),(s*.6,0,0),b=.01)
  for i in range(3):half(n,(1,1,1),8,.10,.26,(-.16+.02*i,.02+.10*i,0))
def lattice(n,x0,x1,y0,y1,z,nx,ny,c=WD):
  box(n,(.93,.89,.78),6,(x1-x0,y1-y0,.01),((x0+x1)/2,(y0+y1)/2,z+.03),b=0);frame(n,x0,x1,y0,y1,z-.02,.055,.05,c,6)
  for i in range(1,nx):box(n,c,6,(.016,y1-y0-.1,.022),(x0+(x1-x0)*i/nx,(y0+y1)/2,z),b=0)
  for y in ny:box(n,c,6,(x1-x0-.1,.016,.022),((x0+x1)/2,y0+(y1-y0)*y,z-.002),b=0)
BAND=[.08,.12,.16,.44,.48,.52,.56,.84,.88,.92]
def hdoor(n): # one bay, 2.4 wide: four leaves of ribbed lattice over boards, on the raised floor
  for s in(-1,1):box(n,WK,6,(.20,2.55,.20),(s*1.2,1.275,-.06),b=.012)
  box(n,WK,6,(2.6,.22,.20),(0,2.46,-.06),b=.012);box(n,WK,6,(2.4,.16,.18),(0,.48,-.06),b=.012)
  for i in range(4):
    x0=-1.08+.54*i;lattice(n,x0+.01,x0+.53,.98,2.33,-.07,6,BAND);box(n,WD,6,(.50,.38,.045),(x0+.27,.78,-.07),b=0);box(n,'#7d5232',6,(.34,.24,.03),(x0+.27,.78,-.098),b=.008)
    cyl(n,'#2a2a2c',3,.028,.016,(x0+(.47 if i%2==0 else .07),1.45,-.10),'z',8)
  box(n,'#8a6442',6,(2.55,.07,.95),(0,.44,-.56),b=.01)
  for k in range(7):box(n,'#5d3d24',6,(.012,.006,.93),(-1.05+.35*k,.478,-.56),b=0)
  for s in(-1,1):box(n,WK,6,(.13,.40,.13),(s*1.12,.20,-.92),b=.01);box(n,'#98938a',6,(.34,.12,.34),(s*1.12,.05,-.92),b=.03)
  box(n,'#9a958b',6,(1.3,.20,.42),(0,.10,-1.22),b=.03)
def hwin(n): # plaster bay with a small lattice window, stone and brick foot
  for s in(-1,1):box(n,WK,6,(.20,2.55,.20),(s*1.2,1.275,-.06),b=.012)
  box(n,WK,6,(2.6,.22,.20),(0,2.46,-.06),b=.012);box(n,WK,6,(2.4,.12,.14),(0,1.10,-.05),b=.01)
  for s in(-1,1):box(n,WK,6,(.10,1.15,.12),(s*.52,1.74,-.045),b=.008)
  for s in(-1,1):lattice(n,min(0,s*.47),max(0,s*.47),1.18,2.20,-.07,5,BAND)
  for r in range(4):
    for i in range(6):
      w=.36;x=-1.08+.18+.36*i+(.09 if r%2 else -.0);g=.50+.16*R.random()
      if x+w/2<1.12:box(n,(g*.72,g*.69,g*.63),6,(w-.03,.22,.07),(x,.15+.245*r,-.035),b=.02)
def stonewall(n): # 2.4 m of field stone wall with its own little tiled cap
  for r in range(5):
    x=-1.2
    while x<1.18:
      w=min(R.uniform(.22,.46),1.2-x);g=.34+.24*R.random();box(n,(g*.9,g*.85,g*.74),6,(w-.02,.235,.36+.05*R.random()),(x+w/2,.14+.235*r,0),(0,R.uniform(-.05,.05),0),b=.045);x+=w
  box(n,'#a8987c',6,(2.4,1.2,.30),(0,.62,0),b=0);poly(n,(.8,.8,.82),8,[(-.36,1.24),(0,1.46),(.36,1.24),(.34,1.19),(-.34,1.19)],-1.2,1.2,'x',b=0);cyl(n,(1,1,1),8,.075,2.4,(0,1.46,0),'x',8)
  for i in range(8):
    for s in(-1,1):cyl(n,(.95,.95,.97),8,.05,.42,(-1.05+.3*i,1.355,s*.19),'z',7,rot=(s*.55,0,0))
def basalt(n): # the same of black field stone, laid dry, holes and all
  for r in range(4):
    x=-1.2
    while x<1.15:
      w=min(R.uniform(.26,.50),1.2-x);h=.29+.05*R.random();g=.030+.030*R.random();box(n,(g,g*.96,g*.92),6,(w-.035,h,.34+.10*R.random()),(x+w/2,.15+.28*r,R.uniform(-.03,.03)),(R.uniform(-.06,.06),R.uniform(-.1,.1),R.uniform(-.09,.09)),b=.07);x+=w
def jars(n): # soy jars on a low stone platform
  box(n,'#8d887e',6,(2.5,.22,1.5),(0,.11,0),b=.03)
  for x,z,s in((-.9,.35,1),(-.25,.40,1.1),(.5,.38,.95),(-.7,-.30,.72),(-.1,-.28,.62),(.42,-.32,.70),(.95,-.1,.8)):
    bm=bmesh.new();P=[(.20,0),(.30,.18),(.345,.38),(.30,.58),(.22,.68),(.26,.71),(.27,.74),(.12,.81),(.04,.83)];K=14;V=[[bm.verts.new((r*s*math.cos(2*PI*i/K),y*s,r*s*math.sin(2*PI*i/K))) for i in range(K)] for r,y in P]
    for A,B in zip(V,V[1:]):[bm.faces.new((A[i],A[(i+1)%K],B[(i+1)%K],B[i])) for i in range(K)]
    bm.faces.new(V[-1]);put(n,bm,(.085,.040,.020),1 if s>2 else 6,(x,.22,z))
# ---- pressed tin and cement tile roofs
def tinridge(n):
  poly(n,(.92,.92,.92),8,[(-.24,-.10),(-.03,.045),(.03,.045),(.24,-.10),(.24,-.125),(0,.015),(-.24,-.125)],-.5,.5,'x',b=0);cyl(n,(1,1,1),8,.045,1,(0,.045,0),'x',8)
  for x in(-.25,.25):
    for s in(-1,1):cyl(n,ST,3,.014,.02,(x,-.035,s*.15),'y',5)
def tineave(n): # 1.2 m: the pressed lip and a gutter under it
  for i in range(6):poly(n,(1,1,1),8,[(-.1,0),(-.055,.05),(-.02,.05),(.025,0),(.1,0),(.1,-.012),(.02,-.012),(-.024,.036),(-.05,.036),(-.1,-.012)],-.05,.40,'z',b=0,loc=(-.5+.2*i,.01,0))
  P=[(-.14,-.05),(-.14,-.13),(-.10,-.19),(-.03,-.19),(.01,-.13),(.01,-.05),(0,-.05),(0,-.125),(-.035,-.18),(-.095,-.18),(-.128,-.125),(-.128,-.05)];poly(n,(.86,.86,.86),0,P,-.6,.6,'x',b=0);box(n,CC,6,(1.2,.14,.03),(0,-.10,.05),b=0)
  box(n,ST,3,(.03,.02,.17),(0,-.045,-.06),b=0)
def tileridge(n):
  for k in range(3):x=-.335+.335*k;P=[(.15*math.cos(PI*i/8),.14*math.sin(PI*i/8)) for i in range(9)];poly(n,(1,1,1),8,P,x-.16,x+.168,'x',b=0,loc=(0,-.03,0));poly(n,(.85,.85,.85),8,[(a*1.14,b*1.14) for a,b in P],x-.168,x-.11,'x',b=0,loc=(0,-.03,0))
def tileeave(n):
  for i in range(5):half(n,(1,1,1),8,.075,.36,(-.48+.24*i,.02,.15),7)
  box(n,(.8,.8,.8),8,(1.2,.03,.36),(0,.0,.16),b=0);box(n,'#cfcabd',6,(1.2,.20,.06),(0,-.12,.08),b=0);P=[(-.13,-.02),(-.13,-.10),(-.08,-.15),(-.02,-.10),(-.02,-.02),(-.03,-.02),(-.03,-.095),(-.08,-.138),(-.12,-.095),(-.12,-.02)];poly(n,AL,3,P,-.6,.6,'x',b=0)
# ---- on the wall
def sash(n): # a balcony glazed in by its owner: brick-high sill, aluminium sashes, a little roof, washing behind
  w=3.2;box(n,WH,8,(w,.16,1.10),(0,-.08,-.55),b=0);box(n,WH,8,(w,.92,.10),(0,.46,-1.05),b=0)
  for s in(-1,1):box(n,WH,8,(.10,.92,1.0),(s*(w/2-.05),.46,-.55),b=0);box(n,GL,1,(.02,1.30,.92),(s*(w/2-.05),1.60,-.55),b=0);frame_s(n,s*(w/2-.05),.94,2.28,-1.06,-.08)
  box(n,AL,3,(w+.04,.05,.18),(0,.945,-1.06),b=0);k=4;q=w/k
  for i in range(k):
    z=-1.075 if i%2 else -1.045;x0=-w/2+i*q;frame(n,x0,x0+q,.97,2.28,z,.045,.03,WH,0);box(n,GL,1,(q-.08,1.22,.008),(x0+q/2,1.625,z+.018),b=0)
  box(n,AL,3,(w+.06,.07,1.14),(0,2.315,-.55),b=0);box(n,(.55,.56,.54),6,(w+.26,.035,1.30),(0,2.375,-.60),(.06,0,0),b=0)
  for i,c in enumerate(('#b9c4cf','#8e3b36','#e3ded2','#3f5876')):box(n,c,6,(.34,.52+.1*(i%2),.03),(-1.05+.62*i,1.72,-.80),b=0)
def frame_s(n,x,y0,y1,z0,z1):
  for z in(z0,(z0+z1)/2,z1):box(n,WH,0,(.05,y1-y0,.045),(x,(y0+y1)/2,z),b=0)
  for y in(y0,y1):box(n,WH,0,(.05,.045,z1-z0),(x,y,(z0+z1)/2),b=0)
def solidbal(n): # plastered parapet with pots on it
  w=3.0;box(n,WH,8,(w,.16,1.15),(0,-.08,-.575),b=0);box(n,WH,8,(w,.95,.11),(0,.475,-1.09),b=.01);box(n,CC,6,(w+.06,.06,.19),(0,.98,-1.09),b=.01)
  for s in(-1,1):box(n,WH,8,(.11,.95,1.05),(s*(w/2-.055),.475,-.55),b=.01);box(n,CC,6,(.19,.06,1.05),(s*(w/2-.055),.98,-.55),b=.01)
  for i in range(4):x=-.95+.5*i+.1*(i%2);cyl(n,('#8f4a2e','#c9c5bb')[i%2],6,.10,.18,(x,1.10,-1.09),'y',9,r2=.13,rot=(-PI/2,0,0));[cyl(n,('#2f5a28','#456f2e','#3a6530')[k],6,.15-.03*k,.20,(x+.05*(k-1),1.27+.10*k,-1.09+.03*k),'y',6,r2=.03,rot=(-PI/2+.3*(k-1),0,k)) for k in range(3)]
def steps(n): # one storey of steel stair on the outside of a house, rises 2.9 towards +x
  for z in(-.12,-1.02):strip(n,(.16,.18,.17),3,[(-1.9,0,z),(1.5,2.9,z),(2.4,2.9,z)],.05,.20)
  for i in range(14):t=(i+.5)/14;box(n,(.24,.26,.25),3,(.27,.03,.88),(-1.9+3.4*t,2.9*t+.06,-.57),b=0)
  box(n,(.24,.26,.25),3,(.95,.04,.95),(1.95,2.9,-.57),b=0)
  for h in(.55,1.0):strip(n,ST,3,[(-1.9,h,-1.02),(1.5,2.9+h,-1.02),(2.4,2.9+h,-1.02)],.035,.035)
  for i in range(7):t=i/6;cyl(n,ST,3,.016,1.0,(-1.9+3.4*t,2.9*t+.5,-1.02),'y',5)
  for x in(1.55,2.38):cyl(n,ST,3,.04,2.9,(x,1.45,-1.0),'y',7)
def rollup(n): # loading bay of a works: shutter, guard posts, lamp, canopy
  w=5.2;frame(n,-w/2,w/2,0,4.6,-.16,.16,.18,ST,3)
  for i in range(22):box(n,(.62,.66,.68) if i%2 else (.55,.59,.61),3,(w-.32,.195,.05),(0,.12+.2*i,-.05-.012*(i%2)),b=0)
  box(n,ST,3,(w+.1,.55,.52),(0,4.75,-.26),b=.03);box(n,(.9,.9,.9),8,(w+1.2,.10,1.9),(0,5.25,-.95),(-.10,0,0),b=0)
  for s in(-1,1):strip(n,ST,3,[(s*2.4,6.0,-.02),(s*2.4,5.2,-1.75)],.05,.05,(1,0,0));cyl(n,'#d3a512',6,.11,1.05,(s*2.95,.52,-.75),'y',10);cyl(n,'#1c1c1c',6,.113,.18,(s*2.95,.72,-.75),'y',10)
  box(n,(1,.95,.82),7,(.5,.06,.22),(0,5.02,-.55),b=0)
def duct(n): # fan and trunk up a works wall, 6 m
  box(n,(.60,.62,.62),3,(.70,5.2,.60),(0,3.2,-.36),b=.02);box(n,(.50,.53,.54),3,(1.1,1.0,.95),(0,.55,-.50),b=.03);cyl(n,DA,2,.36,.06,(0,.55,-1.0),'z',14)
  for i in range(5):box(n,ST,3,(.78,.05,.66),(0,1.3+1.0*i,-.36),b=0)
  cyl(n,(.60,.62,.62),3,.30,1.1,(0,6.3,-.36),'y',12);cyl(n,(.50,.52,.52),3,.44,.25,(0,6.95,-.36),'y',12,r2=.10,rot=(-PI/2,0,0))
# ---- on the roof
def louv(n,x0,x1,y0,y1,z,c=(.30,.32,.33),k=.13,s=-1):
  m=int((y1-y0)/k)
  for i in range(m):box(n,c,3,(x1-x0,.02,.12),((x0+x1)/2,y0+(i+.5)*k,z+s*.03),(s*.6,0,0),b=0)
  box(n,(.03,.03,.035),6,(x1-x0,y1-y0,.02),((x0+x1)/2,(y0+y1)/2,z-s*.03),b=0)
def machine(n): # lift machine room of a block of flats: 7 x 4.6, ladder, louvres, rail, the raised lid over the shaft
  box(n,WH,8,(7,3.1,4.6),(0,1.55,0),b=.02);box(n,(.86,.86,.86),8,(7.35,.22,4.95),(0,3.16,0),b=.02);box(n,WH,8,(3.1,1.35,3.4),(1.5,3.9,0),b=.02);box(n,(.86,.86,.86),8,(3.4,.18,3.7),(1.5,4.62,0),b=.02)
  louv(n,1.0,3.0,1.2,2.5,-2.33);louv(n,-3.0,-1.6,1.5,2.5,2.33,s=1);box(n,'#5c666b',3,(1.0,2.05,.05),(-1.4,1.05,-2.33),b=0);frame(n,-1.95,-.85,0,2.15,-2.38,.06,.08,ST,3);box(n,WH,8,(1.5,.09,.7),(-1.4,2.32,-2.62),b=0)
  for s in(-1,1):box(n,ST,3,(.04,3.9,.04),(-2.9+s*.2,1.95+.1,-2.48),b=0)
  for i in range(12):box(n,ST,3,(.40,.025,.025),(-2.9,.25+.32*i,-2.48),b=0)
  for a,b in(((-3.5,-2.3),(-.2,-2.3)),((-3.5,2.3),(-.2,2.3)),((-3.5,-2.3),(-3.5,2.3))):
    for y in(3.75,4.2):strip(n,ST,3,[(a[0],y,a[1]),(b[0],y,b[1])],.035,.035)
    for k in range(4):cyl(n,ST,3,.018,.95,(a[0]+(b[0]-a[0])*k/3,3.74,a[1]+(b[1]-a[1])*k/3),'y',5)
  for i in range(2):cyl(n,'#8a8f90',3,.20,.55,(2.5,4.95,-.8+1.6*i),'y',10);cyl(n,'#9aa0a1',3,.30,.16,(2.5,5.28,-.8+1.6*i),'y',10,r2=.08,rot=(-PI/2,0,0))
  cyl(n,ST,3,.03,3.2,(.3,6.3,1.3),'y',6);[box(n,ST,3,(1.1-.13*i,.02,.02),(.3,6.9+.16*i,1.3),b=0) for i in range(5)];cyl(n,(.85,.86,.86),3,.45,.10,(-2.4,3.95,1.2),'y',14,r2=.12,rot=(.35,0,0));cyl(n,ST,3,.035,.6,(-2.4,3.55,1.3),'y',6)
def plant(n): # cooling plant of an office tower behind its screen: 9 x 5.5 x 3.4
  for s in(-1,1):louv(n,-4.4,4.4,.5,3.2,s*2.75,(.36,.38,.40),.2,s)
  for s in(-1,1):
    for i in range(14):box(n,(.36,.38,.40),3,(.12,.02,5.4),(s*4.47,.6+.2*i,0),(0,0,s*.6),b=0)
    for z in(-2.75,2.75):box(n,ST,3,(.14,3.4,.14),(s*4.45,1.7,z),b=0)
  for x in(-1.5,1.5):
    for z in(-2.8,2.8):box(n,ST,3,(.10,3.4,.10),(x,1.7,z),b=0)
  for y in(.35,3.35):
    for z in(-2.78,2.78):box(n,ST,3,(9.0,.12,.12),(0,y,z),b=0)
    for x in(-4.45,4.45):box(n,ST,3,(.12,.12,5.5),(x,y,0),b=0)
  for i in range(3):
    x=-2.8+2.8*i;box(n,(.60,.62,.62),3,(2.4,2.2,3.6),(x,1.35,0),b=.03)
    for z in(-.85,.85):cyl(n,(.52,.54,.55),3,.72,.42,(x,2.62,z),'y',18);cyl(n,DA,2,.64,.06,(x,2.80,z),'y',18);[box(n,ST,3,(1.28,.03,.16),(x,2.84,z),(0,PI/3*k,0),b=0) for k in range(3)]
  cyl(n,(.72,.73,.73),3,.16,8.6,(0,.35,2.2),'x',10);cyl(n,(.72,.73,.73),3,.16,8.6,(0,.35,-2.2),'x',10)
def solar(n): # rack of six panels, tilted to the south (+z high)
  a=.42
  for x in(-1.5,0,1.5):strip(n,ST,3,[(x,0,-.9),(x,.35,-.9)],.05,.05,(0,0,1));strip(n,ST,3,[(x,0,.9),(x,1.15,.9)],.05,.05,(0,0,1));strip(n,ST,3,[(x,.35,-.95),(x,1.17,.95)],.05,.06,(1,0,0))
  for i in range(3):
    for j in range(2):
      z=-.52+1.03*j;y=.80+.44*(z);box(n,(.010,.016,.045),1,(1.0,.03,.99*1.03),(-1.05+1.05*i,y,z),(-a,0,0),b=0);box(n,AL,3,(1.03,.022,1.02*1.03),(-1.05+1.05*i,y-.014,z),(-a,0,0),b=0)
      for k in range(1,4):box(n,(.16,.19,.25),3,(.006,.004,.98),(-1.05+1.05*i-.5+.25*k,y+.017,z),(-a,0,0),b=0)
def tanks(n): # two blown tanks, yellow and blue, on a steel stand with pipes
  for i,c in enumerate(('#c79a17','#1f4f92')):
    x=-.85+1.7*i;cyl(n,c,6,.68,1.15,(x,1.38,0),'y',18);cyl(n,c,6,.68,.28,(x,2.095,0),'y',18,r2=.26,rot=(-PI/2,0,0));cyl(n,c,6,.27,.12,(x,2.28,0),'y',12)
    for y in(1.05,1.38,1.71):cyl(n,c,6,.705,.05,(x,y,0),'y',18)
  for x in(-1.5,-.05,.05,1.5):
    for z in(-.55,.55):box(n,ST,3,(.06,.78,.06),(x,.39,z),b=0)
  for z in(-.55,.55):box(n,ST,3,(3.1,.07,.06),(0,.77,z),b=0)
  for x in(-1.5,-.8,0,.8,1.5):box(n,ST,3,(.06,.06,1.2),(x,.77,0),b=0)
  strip(n,'#b9bbb6',6,[(-.85,.9,-.72),(-.85,.25,-.72),(1.9,.25,-.72),(1.9,-.05,-.72)],.06,.06,(0,0,1))
def okt(n): # a room somebody built on the roof: sandwich panel, aluminium window, tin lid, washing line
  box(n,(.80,.79,.74),6,(3.6,2.4,2.8),(0,1.2,0),b=0)
  for i in range(8):box(n,(.66,.65,.61),6,(.012,2.4,.01),(-1.6+.45*i,1.2,-1.403),b=0)
  box(n,(1,1,1),8,(4.1,.07,3.4),(0,2.50,-.1),(-.07,0,0),b=0);[box(n,(.9,.9,.9),8,(.05,.05,3.4),(-1.9+.475*i,2.555,-.1),(-.07,0,0),b=0) for i in range(9)]
  frame(n,-.2,1.4,.95,1.95,-1.47,.06,.08,AL,3);box(n,GL,1,(1.5,.9,.02),(.6,1.45,-1.41),b=0);box(n,AL,3,(.05,.95,.06),(.6,1.45,-1.44),b=0);box(n,'#6a7a70',3,(.85,1.95,.05),(-1.05,.99,-1.42),b=0);cyl(n,'#d8dadb',3,.03,.05,(-.75,1.0,-1.46),'z',8)
  for z in(-2.9,-1.9):[cyl(n,ST,3,.025,1.9,(x,.95,z),'y',6) for x in(2.4,)]
  strip(n,ST,3,[(2.4,1.85,-2.9),(-1.7,1.85,-2.9)],.015,.015);cyl(n,ST,3,.025,1.9,(-1.7,.95,-2.9),'y',6)
  for i,c in enumerate(('#d9d4c8','#4d6b8f','#a34a41','#e6e2d8','#5f7d58')):box(n,c,6,(.52,.85-.1*(i%3),.02),(-1.2+.72*i,1.42+.05*(i%3),-2.9),b=0)
def pergola(n): # roof garden: timber frame, bench, planters
  for x in(-1.7,1.7):
    for z in(-1.2,1.2):box(n,WD,6,(.14,2.3,.14),(x,1.15,z),b=.01)
  for z in(-1.2,1.2):box(n,WD,6,(4.1,.18,.10),(0,2.36,z),b=.01)
  for i in range(11):box(n,'#7d5232',6,(.07,.14,3.1),(-1.9+.38*i,2.50,0),b=0)
  box(n,'#8a6442',6,(2.6,.08,.50),(0,.45,.9),b=.01);[box(n,WK,6,(.10,.42,.45),(s*1.1,.21,.9),b=0) for s in(-1,1)]
  box(n,'#8a5c36',6,(4.4,.06,3.4),(0,.03,0),b=0)
  for x,z,l in((-2.9,0,3.2),(2.9,0,3.2)):
    box(n,'#6b6e6c',6,(.6,.5,l),(x,.25,z),b=.02)
    for i in range(9):q=.16+.08*R.random();cyl(n,R.choice(('#2f5a28','#456f2e','#587f36','#35602a')),6,q*1.5,q*3,(x+R.uniform(-.1,.1),.6+q,z-l/2+.3+i*(l-.6)/8),'y',7,r2=.05,rot=(-PI/2+R.uniform(-.2,.2),0,i))
def mast(n): # phone company's aerials: 6 m
  cyl(n,ST,3,.09,6,(0,3,0),'y',9);[strip(n,ST,3,[(1.3*math.cos(a),0,1.3*math.sin(a)),(0,3.2,0)],.05,.05) for a in(0,2.1,4.2)]
  for k in range(3):
    a=2.1*k;c,s=math.cos(a),math.sin(a);box(n,(.86,.87,.87),6,(.28,1.7,.13),(.48*c,4.9,.48*s),(0,-a+PI/2,0),b=.03);strip(n,ST,3,[(0,5.4,0),(.44*c,5.4,.44*s)],.04,.04);strip(n,ST,3,[(0,4.4,0),(.44*c,4.4,.44*s)],.04,.04)
  for y,a in((3.5,.4),(3.9,2.9)):cyl(n,(.85,.86,.86),6,.36,.16,(.30*math.cos(a),y,.30*math.sin(a)),'x',16,rot=(0,PI/2-a,0))
  box(n,(.72,.74,.73),6,(.9,1.3,.5),(-1.1,.65,-.9),b=.03);box(n,(.72,.74,.73),6,(.6,1.0,.5),(-.25,.5,-1.0),b=.03)
def crane(n): # the cradle crane that cleans a glass tower
  for x in(-1.0,1.0):box(n,ST,3,(.12,.14,7),(x,.10,0),b=0)
  box(n,'#b9a53c',6,(2.5,.7,1.9),(0,.60,0),b=.05);cyl(n,ST,3,.38,.7,(0,1.25,0),'y',14);box(n,'#c9b443',6,(1.1,1.1,1.6),(0,2.0,.3),b=.06);strip(n,'#c9b443',6,[(0,2.2,.9),(0,2.9,-3.4),(0,2.8,-5.2)],.30,.34,(0,1,0));box(n,ST,3,(2.2,.10,.12),(0,2.66,-5.1),b=0)
  for x in(-1,1):cyl(n,DA,2,.012,1.6,(x,1.9,-5.1),'y',4)
def billframe(n): # steel frame of a hoarding, 8 x 4, board faces -z
  box(n,(.80,.82,.83),0,(8,3.6,.12),(0,3.5,-.4),b=0);frame(n,-4.08,4.08,1.62,5.38,-.52,.12,.16,ST,3)
  for x in(-3.3,-1.1,1.1,3.3):strip(n,ST,3,[(x,0,-.25),(x,5.3,-.25)],.10,.10,(0,0,1));strip(n,ST,3,[(x,0,2.0),(x,4.6,-.2)],.08,.08,(1,0,0));strip(n,ST,3,[(x,.1,-.25),(x,.1,2.0)],.07,.07,(0,1,0))
  for y in(1.9,3.5,5.1):box(n,ST,3,(8,.08,.08),(0,y,-.20),b=0)
  for x in(-3,-1,1,3):strip(n,DA,3,[(x,5.4,-.5),(x,5.75,-1.3)],.04,.04,(1,0,0));box(n,(1,.96,.86),7,(.4,.06,.14),(x,5.72,-1.34),b=0)
def vent(n): # turbine ventilator
  cyl(n,(.62,.64,.64),3,.30,.55,(0,.27,0),'y',12);P=[(.28,.55),(.40,.72),(.42,.90),(.32,1.08),(.10,1.16)];K=16
  for i in range(K):
    a=2*PI*i/K;b=a+.30;bm=bmesh.new();A=[bm.verts.new((r*math.cos(a),y,r*math.sin(a))) for r,y in P];B=[bm.verts.new((r*.86*math.cos(b),y,r*.86*math.sin(b))) for r,y in P];[bm.faces.new((A[j],A[j+1],B[j+1],B[j])) for j in range(4)];put(n,bm,(.72,.74,.75),3)
  cyl(n,(.70,.72,.72),3,.13,.05,(0,1.17,0),'y',10)
def monitor(n): # raised light along a works ridge, 4 m
  for s in(-1,1):box(n,(.35,.44,.50),1,(3.9,.62,.04),(0,.45,s*.82),b=0);[box(n,ST,3,(.07,.75,.07),(-1.95+.975*i,.45,s*.84),b=0) for i in range(5)]
  poly(n,(1,1,1),8,[(-1.15,.74),(0,1.08),(1.15,.74),(1.15,.68),(0,1.02),(-1.15,.68)],-2,2,'x',b=0)
def spire(n): # steeple of a small town church: 11 m, the cross lights up red at night
  box(n,WH,8,(2.6,4.2,2.6),(0,2.1,0),b=.03);box(n,(.9,.9,.9),8,(2.9,.24,2.9),(0,4.28,0),b=.02)
  for s in(-1,1):
    for z in(0,1):
      q=(s*1.31,2.6,0) if z else (0,2.6,s*1.31);box(n,(.05,.06,.07),1,(.03,1.5,.8) if z else (.8,1.5,.03),q,b=0);o=(s*1.33,3.42,0) if z else (0,3.42,s*1.33);box(n,WH,8,(.08,.12,1.0) if z else (1.0,.12,.08),o,b=0)
  bm=bmesh.new();A=[bm.verts.new((x*1.25,4.4,z*1.25)) for x,z in((-1,-1),(1,-1),(1,1),(-1,1))];t=bm.verts.new((0,9.0,0));[bm.faces.new((A[i],A[(i+1)%4],t)) for i in range(4)];bm.faces.new(A);put(n,bm,(.14,.20,.20),6,flat=True)
  box(n,(1.,.05,.03),5,(.16,2.0,.16),(0,9.7,0),b=0);box(n,(1.,.05,.03),5,(1.15,.16,.16),(0,10.05,0),b=0)
def green(n): # one 2 m bay of a vinyl greenhouse, 6 m wide, runs along x
  P=[(3*math.cos(PI*i/14),1.1+1.7*math.sin(PI*i/14)) for i in range(15)];P=[(3,0)]+P+[(-3,0)];bm=bmesh.new();A=[bm.verts.new((-1,y,z)) for z,y in P];B=[bm.verts.new((1,y,z)) for z,y in P];[bm.faces.new((A[i],A[i+1],B[i+1],B[i])) for i in range(16)];put(n,bm,(.78,.82,.82),1)
  for x in(-1,0):strip(n,ST,3,[(x,y*1.004,z*1.004) for z,y in P],.03,.03,(1,0,0))
ROOF=dict(giwar=giwar,giwae=giwae,giwaend=giwaend,tinridge=tinridge,tineave=tineave,tileridge=tileridge,tileeave=tileeave,jars=jars,stonewall=stonewall,basalt=basalt,machine=machine,plant=plant,solar=solar,tanks=tanks,okt=okt,pergola=pergola,mast=mast,crane=crane,billframe=billframe,vent=vent,monitor=monitor,spire=spire,green=green)
SIDE=dict(hdoor=hdoor,hwin=hwin,sash=sash,solidbal=solidbal,steps=steps,rollup=rollup,duct=duct)
_bake=vk.bake
def bake(n,**k): # paper and shutters are lit through or face the sky: their own corners may not turn them black
  D=_bake(n,**k);p=np.abs(D['C']-np.array((.93,.89,.78))).max(1)<.01;D['A'][p]=np.maximum(D['A'][p],.86)
  if n=='rollup':D['A']=.45+.55*D['A']
  return D
vk.bake=bake
A=sys.argv[1:] or['w'];out={}
for G_,w in((ROOF,0),(SIDE,1)):
  for n,f in G_.items():f(n)
if 'p' in A:
  k=int(A[1]);J=[(['giwar','giwae','giwaend','tinridge','tineave','tileridge','tileeave'],1.7,(3,2.6,-7.5),(0,.1,0),42),(['hdoor','hwin','stonewall','basalt','jars'],3.1,(3,3.0,-12),(0,1,0),34),(['sash','solidbal','steps','rollup','duct'],5.4,(4,4.5,-20),(0,2.4,0),32),(['machine','plant','solar','tanks','okt'],8.6,(8,11,-27),(0,1.4,0),30),(['pergola','mast','crane','billframe','vent','monitor','spire','green'],8,(8,13,-38),(0,2.6,0),28)][k]
  vk.WALL=1 if k==2 else 0;preview(J[0],f'/tmp/r{k}.jpg',step=J[1],cam=J[2],look=J[3],lens=J[4],paint=((.20,.21,.23),(.20,.21,.23),(.20,.21,.23),(.10,.26,.5),(.10,.26,.5),(.42,.14,.07),(.42,.14,.07)) if k==0 else ((.5,.47,.4),(.16,.17,.19),(.5,.47,.4),(.5,.47,.4),(.5,.47,.4)))
if 'w' in A:
  for G_,w in((ROOF,0),(SIDE,1)):
    vk.WALL=w
    for n in G_:out[n]=pack(n,bake(n))
  f=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../js/regionpack.js');open(f,'w').write('window.REGIONPACK='+json.dumps(out,separators=(',',':'))+';')
