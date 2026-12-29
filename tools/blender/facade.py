# facade.py : what stands proud of a Korean building's wall, true to size: windows, grilles, balconies, flats' bays, shop fronts, entrances, roof huts -> js/frontpack.js
# x runs along the wall, y up, the street is at -z, the wall's face is z = 0. material 8 = matt, takes the building's own colour
import sys;sys.path.insert(0,'/home/user/hat')
import vk;from vk import *
AL='#c9cccb';DA='#24272a';ST='#8d9296';CC='#a9a59c';GD=(.05,.07,.08);WH=(1.,1.,1.)
def frame(n,x0,x1,y0,y1,z,t,d,c,m):
  "four bars round an opening, front at z, d deep"
  for x in(x0+t/2,x1-t/2):box(n,c,m,(t,y1-y0,d),(x,(y0+y1)/2,z+d/2),b=0)
  for y in(y0+t/2,y1-t/2):box(n,c,m,(x1-x0-2*t,t,d),((x0+x1)/2,y,z+d/2),b=0)
def window(n,w,h,k): # tint 0 = frame colour given by m
  frame(n,-w/2-.05,w/2+.05,-.05,h+.05,-.10,.075,.12,WH,0)
  s=w/k
  for i in range(k): # sliding sashes sit one behind the other
    z=-.075 if i%2 else -.045;frame(n,-w/2+i*s+(.0 if i else .02),-w/2+(i+1)*s-(.0 if i<k-1 else .02),.02,h-.02,z,.05,.03,WH,0)
    if i%2:box(n,DA,3,(.02,.16,.03),(-w/2+i*s+.03,h*.48,z-.015),b=0)
  poly(n,CC,6,[(-.17,-.10),(-.17,-.13),(.0,-.16),(.0,-.045)],-w/2-.14,w/2+.14,'x',b=0) # sloping sill with a drip
  box(n,CC,6,(w+.24,.06,.13),(0,h+.085,-.065),b=0)
def grille(n):
  w,h=1.6,1.3;frame(n,-w/2-.06,w/2+.06,-.06,h+.06,-.24,.035,.035,WH,0)
  for i in range(9):box(n,WH,0,(.018,h,.018),(-w/2+(i+.5)*w/9,h/2,-.222),b=0)
  for y in(h*.33,h*.66):box(n,WH,0,(w,.022,.022),(0,y,-.21),b=0)
  for x in(-w/2-.04,w/2+.04):
    for y in(.02,h-.02):box(n,WH,0,(.03,.03,.22),(x,y,-.11),b=0)
def balcony(n): # a steel rail on a slab
  w=3.0;box(n,WH,8,(w,.15,1.15),(0,-.075,-.575),b=0);box(n,'#8a867e',6,(w-.12,.02,1.03),(0,.005,-.56),b=0);box(n,WH,8,(w+.03,.07,.05),(0,-.17,-1.14),b=0)
  for x in(-w/2+.03,0,w/2-.03):box(n,ST,3,(.04,1.12,.04),(x,.56,-1.10),b=0)
  for y,t in((1.12,.055),(.12,.03),(.98,.025)):
    box(n,ST,3,(w,t,.045),(0,y,-1.10),b=0)
    for x in(-w/2+.02,w/2-.02):box(n,ST,3,(.035,t,1.08),(x,y,-.55),b=0)
  for i in range(20):box(n,ST,3,(.014,.86,.014),(-w/2+(i+.5)*w/20,.55,-1.10),b=0)
  for x in(-w/2+.02,w/2-.02):
    for i in range(6):box(n,ST,3,(.014,.86,.014),(x,.55,-.10-.17*i),b=0)
  box(n,'#7a4a30',6,(.9,.18,.20),(-.8,1.02,-1.24),b=0)
  for i in range(5):cyl(n,('#2f5a28','#3f6d2c')[i%2],6,.13,.26,(-1.12+.16*i,1.2,-1.24),'y',5,r2=.04,rot=(-PI/2,0,i))
def glassbal(n): # the newer kind: glass on a slim slab
  w=3.0;box(n,WH,8,(w,.18,1.05),(0,-.09,-.525),b=0);box(n,DA,2,(w-.1,.02,.95),(0,.005,-.5),b=0);box(n,DA,3,(w,.05,.06),(0,1.10,-1.01),b=0)
  for i in range(3):box(n,GD,1,(.95,.92,.02),(-1.0+i*1.0,.55,-1.01),b=0)
  for x in(-w/2+.02,w/2-.02):box(n,GD,1,(.02,.92,.92),(x,.55,-.5),b=0);box(n,DA,3,(.05,.05,1.0),(x,1.10,-.5),b=0);box(n,DA,3,(.05,1.1,.05),(x,.55,-1.0),b=0)
def flat(n): # one flat's bay, 4.1 x 2.85: four sliding sashes, the guard rail
  w,h=4.1,2.85;a,b_=.10,2.62
  frame(n,-w/2+.14,w/2-.14,a,b_,-.12,.075,.12,WH,0);s=(w-.42)/4
  for i in range(4):z=-.095 if i in(1,2) else -.065;frame(n,-w/2+.21+i*s,-w/2+.21+(i+1)*s,a+.07,b_-.07,z,.05,.03,WH,0)
  for y,t in((1.02,.045),(.20,.03)):box(n,ST,3,(w-.30,t,.035),(0,y,-.21),b=0)
  for i in range(16):box(n,ST,3,(.013,.80,.013),(-(w-.32)/2+(i+.5)*(w-.32)/16,.61,-.21),b=0)
def fascia(n,w,H,col=8): # the box a sign sits on, with its lamps
  y0,y1=H*.74,H*.975;box(n,'#33363a',6,(w-.10,y1-y0,.24),(0,(y0+y1)/2,-.12),b=.0);box(n,AL,3,(w-.06,.05,.29),(0,y1,-.145),b=0);box(n,AL,3,(w-.06,.05,.29),(0,y0,-.145),b=0)
  for x in(-w*.32,0,w*.32):strip(n,DA,3,[(x,y1,-.24),(x,y1+.14,-.40),(x,y1+.12,-.62)],.025,.025,(1,0,0));box(n,DA,2,(.26,.07,.11),(x,y1+.09,-.66),(.5,0,0),b=0);box(n,(1,.93,.78),7,(.22,.012,.08),(x,y1+.05,-.655),(.5,0,0),b=0)
def piers(n,w,H,c):
  for s in(-1,1):
    box(n,c,6,(.16,H*.74,.16),(s*(w/2-.08),H*.37,-.08),b=0);box(n,DA,6,(.18,.16,.19),(s*(w/2-.09),.08,-.095),b=0)
  box(n,'#77736b',6,(w,.10,.36),(0,.05,-.18),b=0)
def door(n,x,w,h,z=-.10,c=AL,two=True,m=3):
  frame(n,x-w/2,x+w/2,.10,h,z,.07,.10,c,m)
  for i in range(2 if two else 1):
    q=(w-.14)/(2 if two else 1);l=x-w/2+.07+i*q;frame(n,l,l+q,.12,h-.07,z+.02,.075,.05,c,m);box(n,c,m,(q-.15,.18,.04),(l+q/2,.28,z+.05),b=0)
    hx=(l+q-.10 if i==0 else l+.10) if two else l+.10;cyl(n,'#d8dadb',3,.016,.7,(hx,1.15,z-.05),'y',6);[box(n,'#d8dadb',3,(.02,.02,.07),(hx,yy,z-.02),b=0) for yy in(.86,1.44)]
def shopa(n): # old shop: stall riser, double door, cloth awning, crates outside
  w,H=4.4,4.0;piers(n,w,H,'#b9b2a4');fascia(n,w,H);T=H*.70;door(n,.95,1.75,2.35);box(n,AL,3,(1.75,.06,.10),(.95,2.38,-.05),b=0);frame(n,.075,1.825,2.38,T,-.10,.06,.10,AL,3)
  frame(n,-2.04,.06,.62,T,-.10,.07,.10,AL,3);box(n,AL,3,(.05,T-.7,.08),(-1.0,(T+.62)/2,-.06),b=0);box(n,'#6f4632',6,(2.1,.52,.12),(-.99,.36,-.06),b=0)
  for i in range(8):box(n,'#5a3726',6,(.012,.46,.012),(-1.95+.28*i,.36,-.124),b=0)
  y=H*.735 # awning
  poly(n,WH,8,[(-.10,y),(-1.25,y-.52),(-1.25,y-.72),(-1.235,y-.72),(-1.235,y-.535),(-.10,y-.03)],-w/2+.08,w/2-.08,'x',b=0)
  for i in range(5):poly(n,'#eceae2',6,[(-.09,y+.012),(-1.262,y-.515),(-1.262,y-.72),(-1.255,y-.72),(-1.255,y-.52),(-.09,y+.003)],-w/2+.35+.84*i,-w/2+.35+.84*i+.40,'x',b=0)
  for s in(-1,1):strip(n,ST,3,[(s*2.0,2.0,-.05),(s*2.0,y-.52,-1.2)],.025,.025,(1,0,0))
  for i,(x,c,f) in enumerate(((-1.75,'#2c6aa0','#c8571d'),(-1.2,'#b0382c','#d9b128'),(-.65,'#2c6aa0','#79a02c'))):
    box(n,c,6,(.50,.26,.36),(x,.36,-.62),(-.25,0,0),b=0);box(n,f,6,(.44,.10,.30),(x,.48,-.62),(-.25,0,0),b=.03);box(n,'#4c4f52',3,(.48,.24,.34),(x,.12,-.55),b=0)
def shopb(n): # cafe: tall folding glass in black steel, timber, planter, bench
  w,H=4.4,4.0;piers(n,w,H,'#3a3c3f');fascia(n,w,H);T=H*.70
  for i in range(4):
    l=-2.04+i*.72;frame(n,l,l+.72,.10,T,-.11,.05,.10,DA,3);box(n,DA,3,(.62,.035,.05),(l+.36,.95,-.07),b=0)
  door(n,1.44,1.14,2.35,c=DA,two=False);frame(n,.87,2.02,2.35,T,-.10,.05,.10,DA,3)
  for i in range(14):box(n,('#8a5c36','#7a4f2d','#94673f')[i%3],6,(.10,.40,.05),(-2.0+.115*i+(0),T+.08,-.15),b=0) if 0 else None
  box(n,'#8a5c36',6,(w-.2,.16,.55),(0,T+.06,-.28),b=0);[box(n,(1,.86,.62),7,(.10,.02,.10),(x,T-.025,-.36),b=0) for x in(-1.6,-.55,.5,1.55)]
  box(n,'#54402f',6,(1.5,.40,.36),(-1.2,.28,-.55),b=0);[cyl(n,('#2c5427','#42702f','#35602a')[i%3],6,.17,.42,(-1.8+.24*i,.66,-.55+.05*(i%2)),'y',6,r2=.05,rot=(-PI/2,0,i)) for i in range(6)]
  poly(n,DA,6,[(-.95,.0),(-.60,.92),(-.58,.92),(-.90,.0)],.10,.62,'x',b=0);poly(n,DA,6,[(-.25,.0),(-.60,.92),(-.58,.92),(-.21,.0)],.10,.62,'x',b=0)
  poly(n,'#e9e2cf',6,[(-.88,.22),(-.645,.84),(-.655,.845),(-.895,.225)],.15,.57,'x',b=0)
def shopc(n): # shutter half down over a plain front, meter boxes, a drinks machine
  w,H=4.4,4.0;piers(n,w,H,'#8f8f8b');fascia(n,w,H);T=H*.70;box(n,AL,3,(w-.34,.34,.30),(0,T-.12,-.15),b=0)
  z=-.12;k=9
  for i in range(k):y=T-.30-i*.115;box(n,'#b4b9ba',3,(2.35,.10,.035),(-.86,y-.05,z-.012*(i%2)),b=0)
  box(n,'#83888a',3,(2.35,.07,.06),(-.86,T-.30-k*.115,z),b=0)
  for x in(-2.04,.34,2.04):box(n,ST,3,(.07,T-.3,.12),(x,(T-.3)/2+.1,-.07),b=0)
  frame(n,-2.0,.30,.10,T-.3,-.06,.06,.06,AL,3);door(n,1.19,1.62,2.3)
  box(n,'#c5332b',6,(.92,1.83,.70),(-1.50,.915,-.62),b=0);box(n,(.75,.82,.9),7,(.74,.78,.012),(-1.50,1.36,-.976),b=0);box(n,DA,2,(.74,.24,.02),(-1.50,.38,-.975),b=0)
  for j in range(2):[cyl(n,('#c0392b','#2e7d4f','#d6a51c','#2d5f9e','#e8e8e8')[(i+j)%5],6,.045,.20,(-1.78+.14*i,1.20+.34*j,-.995),'y',6) for i in range(5)]
def shopd(n): # new block: flush full glass, slim dark metal, a deep soffit with lights
  w,H=4.4,4.0;T=H*.70;box(n,DA,6,(w,.08,.30),(0,.04,-.15),b=0);box(n,DA,6,(w,H*.235,.20),(0,H*.86,-.10),b=0);box(n,DA,3,(w,.07,.85),(0,T+.10,-.42),b=0);box(n,(1,.94,.82),7,(w-.6,.015,.05),(0,T+.062,-.62),b=0)
  for x in(-w/2,-.70):box(n,DA,3,(.06,T,.13),(x,T/2,-.065),b=0)
  door(n,.66,2.5,2.45,c=DA);box(n,DA,3,(2.5,.05,.09),(.66,T-.02,-.05),b=0);box(n,DA,3,(1.4,.05,.09),(-1.44,.95,-.05),b=0);box(n,(.8,.85,.9),7,(.44,.44,.05),(1.98,2.1,-.62),b=0);box(n,DA,3,(.03,.03,.6),(1.98,2.36,-.32),b=0)
def lobby(n): # way in to a block of flats
  w=5.4;box(n,'#5d5952',6,(w,3.5,.5),(0,1.75,-.25),b=0);box(n,'#26282b',6,(3.5,2.75,.02),(0,1.5,-.51),b=0)
  for s in(-1,1):box(n,'#8a7f70',6,(.55,3.1,1.9),(s*2.35,1.55,-1.0),b=.02);box(n,(1,.9,.7),7,(.08,.9,.05),(s*2.35,1.9,-1.98),b=0)
  box(n,WH,8,(w+.5,.34,2.9),(0,3.27,-1.45),b=.02);box(n,DA,3,(w+.54,.12,2.94),(0,3.12,-1.45),b=0);box(n,'#d9d6cc',6,(w-.2,.02,2.6),(0,3.05,-1.4),b=0)
  for x in(-1.3,0,1.3):box(n,(1,.94,.82),7,(.5,.02,.5),(x,3.035,-1.7),b=0)
  frame(n,-1.75,1.75,.12,2.85,-.64,.08,.12,DA,3)
  for x in(-1.27,-.42,.42,1.27):box(n,(.10,.13,.14),1,(.80,2.35,.02),(x,1.32,-.57),b=0);frame(n,x-.42,x+.42,.14,2.5,-.61,.045,.05,DA,3)
  box(n,(.55,.75,.6),7,(1.3,.20,.02),(0,2.67,-.62),b=0);box(n,'#c9cccd',3,(.20,.42,.10),(2.35,1.35,-1.99),b=0)
  box(n,'#9b978e',6,(w-.8,.12,2.6),(0,.06,-1.6),b=0);poly(n,'#8f8b82',6,[(-2.9,0),(-2.9,.12),(-4.2,0)],-2.2,-.6,'x',b=0);box(n,'#9b978e',6,(2.6,.06,.4),(1.0,.03,-3.05),b=0)
  for z in(-2.95,-4.0):cyl(n,ST,3,.022,.9,(-2.25,.45,z),'y',6)
  strip(n,ST,3,[(-2.25,.92,-2.9),(-2.25,.88,-4.05)],.045,.045)
def porch(n): # stair door of a villa
  w=1.9;frame(n,-w/2,w/2,0,2.5,-.14,.09,.14,'#4b3a2c',3);box(n,(.10,.12,.12),1,(.72,2.2,.02),(-.40,1.2,-.05),b=0);box(n,(.10,.12,.12),1,(.72,2.2,.02),(.40,1.2,-.05),b=0)
  for x in(-.42,.42):frame(n,x-.40,x+.40,.05,2.4,-.10,.07,.05,AL,3)
  cyl(n,'#d8dadb',3,.018,.6,(.10,1.15,-.15),'y',6);box(n,WH,8,(2.5,.14,1.15),(0,2.75,-.57),b=0);box(n,DA,3,(2.54,.05,1.19),(0,2.85,-.58),b=0);box(n,(1,.92,.75),7,(.26,.04,.26),(0,2.665,-.55),b=0)
  box(n,'#9b978e',6,(2.3,.16,.8),(0,.08,-.40),b=0);box(n,'#9b978e',6,(2.3,.08,.35),(0,.04,-.97),b=0)
  box(n,'#c3c6c5',3,(1.05,.80,.16),(1.70,1.45,-.08),b=0)
  for i in range(3):[box(n,DA,2,(.26,.03,.01),(1.36+.34*i,1.18+.26*j,-.165),b=0) for j in range(3)]
def hut(n): # stair hut on a roof, door on -z
  box(n,WH,8,(3.4,2.5,4.2),(0,1.25,0),b=0);box(n,WH,8,(3.7,.16,4.5),(0,2.55,0),b=0);box(n,'#4f6f56',6,(3.5,.03,4.3),(0,2.645,0),b=0)
  box(n,'#5c666b',3,(.95,2.05,.05),(-.7,1.06,-2.12),b=0);frame(n,-1.22,-.18,.02,2.12,-2.16,.05,.08,ST,3);cyl(n,'#d8dadb',3,.02,.14,(-.36,1.05,-2.18),'x',6);box(n,WH,8,(1.5,.08,.6),(-.7,2.24,-2.4),b=0)
  frame(n,.35,1.35,1.0,1.8,-2.15,.05,.08,AL,3);box(n,(.10,.13,.14),1,(.9,.7,.02),(.85,1.4,-2.12),b=0)
  for s in(-1,1):box(n,'#6a6f70',3,(.02,.5,.9),(s*1.71,1.7,.6),b=0);[box(n,'#8a8f90',3,(.05,.02,.86),(s*1.72,1.50+.10*i,.6),b=0) for i in range(5)]
  cyl(n,'#a9adad',3,.07,2.9,(1.55,1.45,2.2),'y',7);cyl(n,ST,3,.025,2.4,(1.2,3.8,1.4),'y',6)
  for i in range(5):box(n,ST,3,(.9-.12*i,.015,.015),(1.2,4.4+.13*i,1.4),b=0)
def drain(n): # one storey of downpipe and gas line
  cyl(n,'#b9bbb6',6,.055,2.9,(0,1.45,-.11),'y',7,cap=False);box(n,ST,3,(.17,.04,.13),(0,1.4,-.075),b=0);box(n,'#b9bbb6',6,(.14,.10,.14),(0,2.85,-.11),b=0)
  cyl(n,'#c39a22',6,.022,2.9,(.28,1.45,-.09),'y',5,cap=False);box(n,ST,3,(.05,.03,.09),(.28,.9,-.05),b=0)
A=sys.argv[1:] or['w']
for n,f in dict(win=lambda n:window(n,1.6,1.4,2),wide=lambda n:window(n,2.9,1.7,4),grille=grille,balc=balcony,glassb=glassbal,flat=flat,shopa=shopa,shopb=shopb,shopc=shopc,shopd=shopd,lobby=lobby,porch=porch,hut=hut,drain=drain).items():f(n)
vk.WALL=1
if 'p' in A:preview(['shopa','shopb','shopc','shopd'],'/tmp/f1.jpg',step=5.2,cam=(3,3.2,-17),look=(0,2,0),lens=30);preview(['win','wide','grille','balc','glassb','flat','drain'],'/tmp/f2.jpg',step=4.3,cam=(5,4,-20),look=(0,1.2,0),lens=28);preview(['lobby','porch','hut'],'/tmp/f3.jpg',step=7,cam=(6,5,-16),look=(0,1.6,0),lens=30)
if 'w' in A:save(list(OBJ),'/home/user/haetae/js/frontpack.js','FRONTPACK')
