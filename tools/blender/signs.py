# signs.py : what hangs on and stands before a shopping street's fronts, true to size -> js/signpack.js
# x runs along the wall, y up, the street is at -z, the wall's face is z = 0. material 8 = matt, takes the building's own colour; tint 0 (WH) = colour given by the placer
# the written faces themselves are laid on in the game (town.js board), so no word is ever baked in
import sys,os,math;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import vk;from vk import *
AL='#c9cccb';DA='#24272a';ST='#8d9296';CC='#a9a59c';GD=(.05,.07,.08);WH=(1.,1.,1.)
def bar(n,a,b,t,c,m): # a square bar from a to b
  strip(n,c,m,[a,b],t,t,(0,1,0) if abs(a[0]-b[0])+abs(a[2]-b[2])>.01 else (1,0,0))
def frame(n,x0,x1,y0,y1,z,t,d,c,m,b=0):
  for x in(x0+t/2,x1-t/2):box(n,c,m,(t,y1-y0,d),(x,(y0+y1)/2,z+d/2),b=b)
  for y in(y0+t/2,y1-t/2):box(n,c,m,(x1-x0-2*t,t,d),((x0+x1)/2,y,z+d/2),b=b)
def blade(n): # a light box on edge to the wall, 1.0 out and 3.0 high, held by two arms; faces look along x
  z0,z1,h=-.42,-1.42,3.0;box(n,'#e7e7e2',6,(.24,h-.08,z0-z1-.08),(0,h/2,(z0+z1)/2),b=0)
  for s in(-1,1):
    for y in(.03,h-.03):box(n,DA,3,(.05,.06,z0-z1),(s*.125,y,(z0+z1)/2),b=.008)
    for z in(z0-.03,z1+.03):box(n,DA,3,(.05,h,.06),(s*.125,h/2,z),b=.008)
  box(n,DA,3,(.27,h,.02),(0,h/2,z1-.005),b=0);box(n,DA,3,(.30,.03,z0-z1+.05),(0,h+.012,(z0+z1)/2),b=0)
  for y in(.45,h-.45):
    box(n,ST,3,(.07,.07,.46),(0,y,-.21),b=.008);box(n,ST,3,(.22,.26,.03),(0,y,-.015),b=0)
    for x in(-.08,.08):
      for q in(-.09,.09):cyl(n,AL,3,.016,.03,(x,y+q,-.04),'z',6)
  strip(n,ST,3,[(0,h-.42,-.02),(0,h-.05,-.30),(0,h-.02,-.44)],.025,.025,(1,0,0));strip(n,DA,2,[(.05,h-.5,-.02),(.07,h-.62,-.2),(.06,h-.5,-.43)],.014,.014,(1,0,0))
def stack(n): # the sign column of a block: a steel ladder that carries one light box a storey, 1.1 out, 3.2 a storey
  h=3.2
  for z in(-.34,-1.50):box(n,ST,3,(.09,h,.09),(0,h/2,z),b=.008)
  box(n,ST,3,(.07,.07,1.16),(0,.04,-.92),b=0);box(n,ST,3,(.07,.07,.34),(0,.04,-.17),b=0);box(n,ST,3,(.20,.22,.03),(0,.04,-.015),b=0)
  strip(n,ST,3,[(0,.10,-.02),(0,.62,-.34)],.03,.03,(1,0,0))
  box(n,'#e9e9e4',6,(.26,2.70,1.02),(0,1.68,-.92),b=0);frm=1.02
  for s in(-1,1):
    for y in(.33,3.03):box(n,DA,3,(.04,.05,1.08),(s*.14,y,-.92),b=0)
    for z in(-.40,-1.44):box(n,DA,3,(.04,2.74,.05),(s*.14,1.68,z),b=0)
def signbar(n): # the long box over a shop, 4.0 by .95, with a hood, a lamp rail and its clips
  w,h=4.0,.95;box(n,WH,0,(w,h,.16),(0,h/2,-.12),b=.012);box(n,AL,3,(w+.06,.05,.24),(0,h+.02,-.13),b=.006);box(n,DA,3,(w+.02,.04,.20),(0,-.01,-.12),b=0)
  for s in(-1,1):box(n,DA,3,(.03,h,.20),(s*(w/2+.01),h/2,-.12),b=0)
  for x in(-w*.38,-w*.13,w*.13,w*.38):strip(n,DA,3,[(x,h+.03,-.06),(x,h+.20,-.22),(x,h+.19,-.52)],.022,.022,(1,0,0));cyl(n,DA,2,.05,.20,(x,h+.17,-.56),'x',8);box(n,(1,.94,.80),7,(.16,.012,.05),(x,h+.125,-.57),b=0)
def led(n): # a screen of 12 x 7 on a front: modules, rim, service walk, struts to the wall
  w,h=12.,7.;box(n,'#101214',2,(w,h,.22),(0,h/2,-.62),b=0);frame(n,-w/2-.14,w/2+.14,-.14,h+.14,-.80,.16,.34,DA,3,b=.012)
  box(n,'#16191c',3,(w+.2,h+.2,.03),(0,h/2,-.47),b=0)
  for i in range(5):
    x=-w/2+.5+i*(w-1)/4
    for y in(.3,h/2,h-.3):bar(n,(x,y,-.48),(x,y,0),.09,ST,3);box(n,ST,3,(.24,.24,.03),(x,y,-.015),b=0)
    for y in(.3,h/2):bar(n,(x,y,-.03),(x,y+h/2-.3,-.46),.05,ST,3)
  box(n,ST,3,(w+.6,.05,.85),(0,-.42,-.45),b=0)
  for i in range(13):box(n,ST,3,(.035,.95,.035),(-w/2-.2+i*(w+.4)/12,.05,-.88),b=0)
  for y in(.52,.05):box(n,ST,3,(w+.5,.035,.035),(0,y,-.88),b=0)
  for i in range(7):box(n,DA,3,(.55,.30,.14),(-w/2+1+i*(w-2)/6,h+.34,-.55),b=.01)
def roofboard(n): # a hoarding on a roof, 12 x 5, on a lattice; stands on z = 0, faces -z
  w,h,y0=12.,5.,2.4;box(n,'#e4e3dd',6,(w,h,.10),(0,y0+h/2,-.05),b=0);frame(n,-w/2-.1,w/2+.1,y0-.1,y0+h+.1,-.14,.12,.18,DA,3)
  for i in range(6):
    x=-w/2+.4+i*(w-.8)/5;bar(n,(x,0,.25),(x,y0+h-.2,.25),.13,ST,3);bar(n,(x,0,3.0),(x,y0+h*.72,.30),.11,ST,3);bar(n,(x,y0*.5,.25),(x,y0*.46,2.0),.07,ST,3);bar(n,(x,y0*.46,2.0),(x,y0+1.2,.25),.06,ST,3);bar(n,(x,y0+1.2,.25),(x,y0+1.0,1.5),.06,ST,3)
    for z in(.25,3.0):box(n,CC,6,(.45,.22,.45),(x,.10,z),b=0)
    if i<5:
      e=x+(w-.8)/5;bar(n,(x,.3,.25),(e,y0-.1,.25),.05,ST,3);bar(n,(x,y0-.1,.25),(e,.3,.25),.05,ST,3)
  for y in(.25,y0-.15,y0+h*.5,y0+h-.3):box(n,ST,3,(w-.5,.08,.08),(0,y,.25),b=0)
  box(n,ST,3,(w+.3,.05,.7),(0,y0-.35,-.45),b=0)
  for i in range(9):x=-w/2+.6+i*(w-1.2)/8;strip(n,DA,3,[(x,y0-.33,-.75),(x,y0-.15,-1.25)],.03,.03,(1,0,0));box(n,DA,2,(.34,.10,.22),(x,y0-.10,-1.32),(.5,0,0),b=.01);box(n,(1,.95,.84),7,(.28,.012,.15),(x,y0-.045,-1.30),(.5,0,0),b=0)
def entry(n): # the way into an office block, 7.2 wide and 4.6 high: portal, drum door, wing doors, deep canopy hung on rods, steps
  w,h=7.2,4.6
  for s in(-1,1):box(n,'#3a3d40',6,(.55,h,.55),(s*(w/2-.27),h/2,-.27),b=.015);box(n,'#26282a',6,(.60,.35,.60),(s*(w/2-.27),.17,-.29),b=0)
  box(n,'#3a3d40',6,(w-1.1,.75,.50),(0,h-.37,-.25),b=.015);box(n,GD,1,(w-1.1,h-.75,.03),(0,(h-.75)/2,-.04),b=0)
  for x in(-2.2,-1.25,1.25,2.2):box(n,'#b9bdbf',3,(.07,h-.75,.14),(x,(h-.75)/2,-.10),b=0)
  box(n,'#b9bdbf',3,(w-1.1,.08,.14),(0,2.5,-.10),b=0)
  cyl(n,'#b9bdbf',3,1.16,.22,(0,2.52,-.55),'y',28);cyl(n,DA,3,1.20,.05,(0,2.66,-.55),'y',28);cyl(n,'#55595c',3,1.18,.03,(0,.03,-.55),'y',28)
  for i in range(18):
    a=i/18*2*PI
    if abs(math.cos(a))<.42:continue
    box(n,GD,1,(.03,2.36,.42),(math.cos(a)*1.10,1.22,-.55+math.sin(a)*1.10),(0,-a,0),b=0)
  for a in(.6,.6+PI/2,.6+PI,.6+PI*1.5):box(n,'#b9bdbf',3,(1.02,.07,.05),(math.cos(a)*.52,2.34,-.55-math.sin(a)*.52),(0,a,0),b=0);box(n,'#b9bdbf',3,(1.02,.10,.05),(math.cos(a)*.52,.12,-.55-math.sin(a)*.52),(0,a,0),b=0);box(n,GD,1,(.98,2.1,.015),(math.cos(a)*.52,1.22,-.55-math.sin(a)*.52),(0,a,0),b=0)
  for s in(-1,1):
    for q in(-.24,.24):frame(n,s*1.72+q-.23,s*1.72+q+.23,.05,2.44,-.17,.05,.05,'#b9bdbf',3);cyl(n,'#e0e2e2',3,.016,.9,(s*1.72+q-s*.0+(.16 if q<0 else -.16),1.2,-.22),'y',6)
  box(n,'#2a2d30',3,(w+1.4,.16,3.3),(0,3.72,-1.72),b=.02);box(n,'#d5d7d6',3,(w+1.5,.10,.05),(0,3.72,-3.38),b=0);box(n,'#8b6a48',6,(w+1.1,.02,3.0),(0,3.63,-1.72),b=0)
  for i in range(4):
    for j in(-1.0,-2.3):cyl(n,(1,.93,.78),7,.09,.02,(-2.7+i*1.8,3.615,j),'y',10)
  for s in(-1,1):strip(n,AL,3,[(s*2.9,h+1.4,-.03),(s*2.9,3.82,-2.9)],.035,.035,(1,0,0));box(n,ST,3,(.2,.3,.05),(s*2.9,h+1.4,-.02),b=0)
  for i in range(2):box(n,'#9c9a94',6,(w+.6-.5*i,.14,2.6-.6*i),(0,.0+.07*i,-1.3+.3*i),b=0)
  for s in(-1,1):box(n,'#54585a',6,(1.1,.55,1.1),(s*(w/2+.9),.27,-1.6),b=.03);[cyl(n,('#35612c','#467a34','#2c5226')[i%3],6,.34,.55,(s*(w/2+.9)+.2*math.cos(i*2.1),.75+.12*(i%3),-1.6+.2*math.sin(i*2.1)),'y',7,r2=.1,rot=(-PI/2+.15*math.cos(i),.0,i)) for i in range(5)]
def awning(n): # a cloth awning on folding arms, 3.8 wide
  w=3.8;P=[(-.02,.0),(-.02,-.05),(-1.35,-.62),(-1.37,-.80),(-1.33,-.80),(-1.31,-.60)]
  poly(n,WH,0,[(z,y) for z,y in P],-w/2,w/2,'x',b=0)
  for i in range(10):
    if i%2==0:box(n,(.92,.91,.87),6,(w/10,.012,1.50),(-w/2+(i+.5)*w/10,-.322,-.69),(-.405,0,0),b=0)
  for s in(-1,1):bar(n,(s*(w/2-.25),-.55,-.02),(s*(w/2-.25),-.60,-1.28),.035,AL,3)
  cyl(n,AL,3,.07,w,(0,.02,-.09),'x',10)
def rail(n): # parapet rail with its feet, 3 m, for roofs
  w=3.0
  for y in(1.05,.55):cyl(n,ST,3,.025,w,(0,y,0),'x',6)
  for x in(-1.4,0,1.4):cyl(n,ST,3,.025,1.05,(x,.52,0),'y',6);box(n,CC,6,(.22,.10,.22),(x,.05,0),b=0)
def fan(n): # big roof unit: louvred case, two fans under guards, pipes
  box(n,'#b9bcb8',6,(4.2,1.9,2.2),(0,1.2,0),b=.02);box(n,ST,3,(4.3,.12,2.3),(0,.2,0),b=0)
  for x in(-1.9,1.9):
    for z in(-.9,.9):box(n,CC,6,(.3,.2,.3),(x,.1,z),b=0)
  for s in(-1,1):
    cyl(n,DA,2,.82,.30,(s*1.02,2.25,0),'y',22);cyl(n,'#8f9492',3,.86,.10,(s*1.02,2.36,0),'y',22,cap=False)
    for i in range(6):box(n,ST,3,(1.66,.02,.02),(s*1.02,2.42,0),(0,i*PI/6,0),b=0)
    for z in(-1.105,1.105):
      for i in range(7):box(n,'#7e8381',3,(1.8,.05,.03),(s*1.02,.55+.2*i,z),(.5,0,0),b=0)
  for i,y in enumerate((.45,.62)):cyl(n,('#c9cbc8','#a33a2c')[i],3,.07,1.5,(2.6,y,.3+.25*i),'x',8)
# the same pieces as seen from across the street: same outline, a dozen blocks or fewer
def entryfar(n):
  w,h=7.2,4.6
  for s in(-1,1):box(n,'#3a3d40',6,(.55,h,.55),(s*(w/2-.27),h/2,-.27),b=0);box(n,'#4c5a46',6,(1.0,.85,1.0),(s*(w/2+.9),.42,-1.6),b=0)
  box(n,'#3a3d40',6,(w-1.1,.75,.50),(0,h-.37,-.25),b=0);box(n,GD,1,(w-1.1,h-.75,.03),(0,(h-.75)/2,-.04),b=0)
  box(n,'#b9bdbf',3,(w-1.1,.10,.14),(0,2.5,-.10),b=0);cyl(n,'#4b5358',2,1.12,2.5,(0,1.25,-.55),'y',8)
  for x in(-2.2,2.2):box(n,'#b9bdbf',3,(.07,h-.75,.14),(x,(h-.75)/2,-.10),b=0)
  box(n,'#2a2d30',3,(w+1.4,.16,3.3),(0,3.72,-1.72),b=0);box(n,'#d5d7d6',3,(w+1.5,.10,.05),(0,3.72,-3.38),b=0);box(n,'#9c9a94',6,(w+.4,.14,2.4),(0,.03,-1.2),b=0)
def signbarfar(n):
  w,h=4.0,.95;box(n,WH,0,(w,h,.16),(0,h/2,-.12),b=0);box(n,AL,3,(w+.06,.05,.24),(0,h+.02,-.13),b=0)
def stackfar(n):
  h=3.2
  for z in(-.34,-1.50):box(n,ST,3,(.09,h,.09),(0,h/2,z),b=0)
  box(n,'#e9e9e4',6,(.26,2.70,1.02),(0,1.68,-.92),b=0);box(n,ST,3,(.07,.07,1.4),(0,.04,-.75),b=0)
def ledfar(n):
  w,h=12.,7.;box(n,DA,3,(w+.3,h+.3,.24),(0,h/2,-.60),b=0);box(n,ST,3,(w+.6,.05,.85),(0,-.42,-.45),b=0);box(n,ST,3,(w+.5,.04,.04),(0,.52,-.88),b=0)
  for x in(-5,5):box(n,ST,3,(.14,.14,.5),(x,h*.5,-.25),b=0)
def roofboardfar(n):
  w,h,y0=12.,5.,2.4;box(n,'#e4e3dd',6,(w,h,.10),(0,y0+h/2,-.05),b=0)
  for i in range(4):x=-w/2+.4+i*(w-.8)/3;bar(n,(x,0,.25),(x,y0+h-.2,.25),.13,ST,3);bar(n,(x,0,3.0),(x,y0+h*.72,.30),.11,ST,3)
  box(n,ST,3,(w+.3,.05,.7),(0,y0-.35,-.45),b=0)
def flat(n): # the plain folded tray most boards are today, 4.0 by .95: no lamps, a drip edge, a cable and two brackets showing at the ends
  w,h=4.0,.95;box(n,WH,0,(w,h,.14),(0,h/2,-.137),b=.01);box(n,DA,3,(w+.015,.018,.17),(0,h+.006,-.125),b=0);box(n,DA,3,(w*.97,.05,.07),(0,h*.5,-.035),b=0)
  for s in(-1,1):box(n,ST,3,(.05,.34,.07),(s*w*.36,h*.5,-.035),b=0);strip(n,DA,2,[(s*w*.47,.06,-.06),(s*w*.48,-.05,-.03),(s*w*.485,-.16,-.01)],.012,.012,(1,0,0))
def flatfar(n):box(n,WH,0,(4.0,.95,.14),(0,.475,-.137),b=0)
OBJS=dict(flat=flat,flatfar=flatfar,entryfar=entryfar,signbarfar=signbarfar,stackfar=stackfar,ledfar=ledfar,roofboardfar=roofboardfar,blade=blade,stack=stack,signbar=signbar,led=led,roofboard=roofboard,entry=entry,awning=awning,rail=rail,fan=fan)
for n,f in OBJS.items():f(n)
vk.WALL=1
A=sys.argv[1:]
if 'p' in A:preview(['blade','stack','signbar','awning','rail','fan'],'/tmp/s1.jpg',step=4.6,cam=(6,4,-20),look=(0,1.4,0),lens=30);preview(['entry','led','roofboard'],'/tmp/s2.jpg',step=15,cam=(14,7,-38),look=(0,3.2,0),lens=30)
if 'w' in A:save(list(OBJ),os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../js/signpack.js'),'SIGNPACK')
