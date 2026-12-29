import sys;sys.path.insert(0,'/home/user/hat')
from bk import *
import time;T0=time.time()
mat('pt',(.30,.33,.34),.5,.15,.6,.7);mat('lt',(.55,.56,.53),.48,.1,.55,.6);mat('dk',(.055,.065,.072),.5,.4,.5,.4);mat('st',(.46,.47,.48),.28,1,.2,.6);mat('gm',(.14,.15,.16),.36,.95,.5,.5)
mat('or',(.62,.17,.03),.45,.05,.7,.6);mat('ye',(.66,.42,.05),.5,.05,.8,.7);mat('rb',(.012,.012,.013),.9,0,0,.3);mat('ink',(.70,.71,.68),.6,0,.3,.2);mat('gl',(.01,.03,.035),.06,.0,0,.1);mat('rd',(.45,.03,.02),.45,.05,.6,.5)
W,CY,HY=1.42,-.375,2.325;PO=crect(W,HY,.46,CY,.3);off=lambda d:crect(W+d,HY+d,.46+d*.41,CY,.3+d*.41)
# ---- the frame: two collars with a slot between them for the door to run in
F='frame'
ring(F,'dk',off(.62),off(.02),-2.70,-2.62,.012);ring(F,'pt',off(.42),off(0),-2.78,-2.70,.014);ring(F,'rb',off(.10),off(-.022),-2.815,-2.775,.012,3);ring(F,'pt',off(.40),off(.0),-2.93,-2.81,.014)
ring(F,'st',off(.10),off(-.006),-2.90,-2.885,.004)
ring(F,'pt',off(.44),off(.0),-3.34,-3.24,.014);ring(F,'dk',off(.40),off(.035),-3.42,-3.33,.01);ring(F,'pt',off(.44),off(.0),-3.62,-3.41,.014);ring(F,'rb',off(.1),off(-.03),-3.66,-3.61,.014,3);ring(F,'lt',off(.75),off(.03),-3.80,-3.65,.02)
# screws round the first collar
def along(poly,step,inset=0):
  L=[]
  for (x0,y0),(x1,y1) in zip(poly,poly[1:]+poly[:1]):
    l=math.hypot(x1-x0,y1-y0);n=max(1,round(l/step))
    for i in range(n):t=(i+.5)/n;L.append((x0+(x1-x0)*t,y0+(y1-y0)*t,math.atan2(y1-y0,x1-x0)))
  return L
for x,y,a in along(off(.06),.235):screw(F,'st',x,y,-2.618,.017)
# wedge blocks where the bolts go home, guide shoes, and ribs between the outer collars
BY=[1.05,.05,-.95,-1.95]
for s in(-1,1):
  for y in BY:
    box(F,'gm',(.10,.36,.12),(s*(W+.02),y,-2.985),b=.02);cyl(F,'st',.078,.05,(s*(W-.035),y,-2.985),'x',28,.01);cyl(F,'dk',.056,.054,(s*(W-.037),y,-2.985),'x',24,.004)
    for q in(-.14,.14):cyl(F,'st',.015,.02,(s*(W-.035),y+q,-2.985),'x',8,.003)
  # track with rollers' rack
  box(F,'dk',(.05,4.2,.11),(s*(W+.03),CY,-3.17),b=.008)
  for i in range(52):box(F,'st',(.03,.036,.075),(s*(W-.002),CY-2.0+i*.078,-3.17),b=.006,seg=1)
  for i in range(9):prism(F,'pt',[(-.09,0),(.09,0),(.055,.05),(-.055,.05)],-.018,.018,(s*(W+.036),-2.2+i*.48,-3.515),(0,0,s*PI/2),.006)
  # service lines clipped to the frame
  X=s*(W+.115)
  for k,(m,r,dx) in enumerate((('rb',.030,0),('or',.013,.055),('gm',.016,-.052))):tube(F,m,[(X+s*dx,2.0,-2.60),(X+s*(dx+.01*(k-1)),1.1,-2.585+.004*k),(X+s*dx,.2,-2.60),(X+s*(dx-.012*(k-1)),-.8,-2.585),(X+s*dx,-2.1,-2.60)],r,12,9)
  for y in(1.55,.72,-.1,-.95,-1.75):box(F,'gm',(.19,.05,.05),(X,y,-2.592),b=.012);screw(F,'st',X-.115*s,y,-2.612,.014)
  text(F,'ink','해치 레일',.062,(s*(W+.27),.55,-2.617),(0,0,-s*PI/2))
for i in range(3):  # lamp housings over the top edge
  box(F,'dk',(.62,.07,.09),((i-1)*.74,CY+HY+.075,-2.60),b=.016)
text(F,'ink','좌석 탑승 전 해치 잠금 확인',.058,(0,CY+HY+.185,-2.617))
# ---- the pressure door: one tall leaf that is pushed out of its seal and then runs up the rails
D='door';HD=HY-.02;P0=crect(W-.045,HD,.46,0,.3)
prism(D,'pt',P0,-.10,0,b=.02,seg=3);prism(D,'dk',crect(W-.09,HD-.05,.44,0,.29),-.17,-.09,b=.02)
ring(D,'lt',crect(W-.05,HD-.006,.458,0,.30),crect(W-.20,HD-.155,.40,0,.25),-.002,.050,.014,3)
for x,y,a in along(crect(W-.125,HD-.08,.43,0,.28),.215):screw(D,'st',x,y,.052,.015)
# stiffeners pressed into the skin
def pan(x0,x1,y0,y1,c=.07,m='pt',d=.045):tray(D,m,crect((x1-x0)/2,(y1-y0)/2,c),d,-.004,.035,.72,((x0+x1)/2,(y0+y1)/2,0),b=.008)
YS=[(1.42,2.12,.30),(.62,1.34,0),(-.32,.52,0),(-1.24,-.42,0),(-2.10,-1.34,0)]
for s in(-1,1):
  for j,(a,b,k) in enumerate(YS):
    x0,x1=.36,1.17-k*.65
    pan(min(s*x0,s*x1),max(s*x0,s*x1),a,b,.09 if j else .12)
    # a brace across every pan
    cx=s*(x0+x1)/2;L=math.hypot(x1-x0-.14,b-a-.14);th=math.atan2((b-a-.14)*(1 if j%2 else -1),(x1-x0-.14));box(D,'pt',(L,.062,.036),(cx,(a+b)/2,.022),(0,0,s*th),.010);box(D,'lt',(L-.08,.020,.044),(cx,(a+b)/2,.022),(0,0,s*th),.006)
    for q in(-1,1):screw(D,'st',cx+q*.5*(L-.16)*math.cos(s*th),(a+b)/2+q*.5*(L-.16)*math.sin(s*th),.040,.013)
  # link rods run beside the spine, crossed by a strap at every bolt
  for y in BY:
    yy=y-CY;box(D,'gm',(.30,.15,.085),(s*1.20,yy,.075),b=.016);cyl(D,'st',.075,.06,(s*1.06,yy,.095),'z',28,.01);cyl(D,'gm',.036,.075,(s*1.06,yy,.095),'z',6,.004)
    box(D,'st',(.62,.036,.026),(s*.72,yy,.088),b=.008);cyl(D,'gm',.05,.05,(s*.40,yy,.088),'z',24,.008);cyl(D,'st',.022,.06,(s*.40,yy,.088),'z',6,.003)
# the spine: gearbox, screw shaft and vision port
box(D,'dk',(.50,4.2,.050),(0,-.03,.012),b=.014);box(D,'lt',(.46,.72,.13),(0,-.20,.07),b=.035,seg=3);box(D,'gm',(.34,.50,.05),(0,-.20,.145),b=.02)
for q in(-1,1):
  for r in(-1,1):screw(D,'st',q*.19,-.20+r*.30,.137,.02);screw(D,'st',q*.135,-.20+r*.215,.172,.013)
for y0,y1 in((.22,1.98),(-2.0,-.60)):
  cyl(D,'st',.036,y1-y0,(0,(y0+y1)/2,.092),'y',24,.004)
  for i in range(int((y1-y0)/.040)):cyl(D,'gm',.046,.015,(0,y0+.02+i*.040,.092),'y',20,.004)
for y in(.25,1.20,1.97,-.64,-1.32,-1.98):box(D,'lt',(.17,.10,.13),(0,y,.075),b=.02,seg=3);[screw(D,'st',q*.115,y,.035,.015) for q in(-1,1)];box(D,'gm',(.30,.075,.03),(0,y,.03),b=.01)
# vision port: a thick prism behind a guard
prism(D,'lt',crect(.33,.135,.06),0,.115,(0,.74,.02),b=.02,seg=3);prism(D,'rb',crect(.265,.085,.04),0,.012,(0,.74,.132),b=.006);prism(D,'gl',crect(.245,.066,.03),0,.010,(0,.74,.141),b=.004)
for s in(-1,1):
  for r in(-1,1):screw(D,'st',s*.297,.74+r*.098,.137,.013)
# by hand: lever in a slot, with its arrow
prism(D,'ye',crect(.105,.30,.05),0,.02,(.62,-.02,.012),b=.006);prism(D,'rb',crect(.045,.235,.04),0,.012,(.62,-.02,.030),b=.003);cyl(D,'gm',.045,.09,(.62,-.20,.07),'z',24,.01);box(D,'rd',(.052,.36,.040),(.62,-.04,.105),b=.016,seg=3);cyl(D,'rd',.040,.20,(.62,.155,.125),'x',20,.014)
text(D,'ink','수동 개방',.062,(.62,.40,.0),(0,0,0),.003)
text(D,'ink','기밀문',.105,(-.72,.40,.0),(0,0,0),.003);text(D,'ink','07-A',.070,(-.72,-1.66,.0),(0,0,0),.003);text(D,'ink','동작 중 접근 금지',.056,(.76,-1.66,.0),(0,0,0),.003)
for s in(-1,1):  # hazard strip at the foot
  for i in range(9):prism(D,'ye' if i%2 else 'rb',[(0,0),(.07,0),(.12,.07),(.05,.07)],0,.004,(-.33+i*.07+(0),-2.16,.016),b=0)
# rollers on the edges
for s in(-1,1):
  for y in(1.55,-1.5):box(D,'gm',(.07,.22,.10),(s*(W-.07),y,-.13),b=.012);cyl(D,'st',.062,.04,(s*(W-.01),y,-.15),'x',24,.01)
# ---- one bolt with its crosshead, drawn eight times
B='bolt';cyl(B,'st',.050,.42,(.02,0,0),'x',28,.012);cyl(B,'gm',.062,.05,(-.17,0,0),'x',28,.01);box(B,'or',(.08,.13,.10),(-.13,0,.03),b=.016,seg=3);cyl(B,'st',.02,.13,(-.13,0,.035),'z',12,.004)
for i in range(3):cyl(B,'dk',.0515,.006,(.0+i*.03,0,0),'x',28,.001)
# ---- outer armour, two slabs: the upper one lifts, the lower one folds down into a step
def slab(p,w,h,c,sg):
  """origin on the hinge; sg=-1 hangs below it, +1 stands above it"""
  Y=lambda y:sg*y;PL=lambda d:[(x,Y(y)) for x,y in((-w+d,.05+d),(w-d,.05+d),(w-d,h-c-d*.4),(w-c-d*.4,h-d),(-w+c+d*.4,h-d),(-w+d,h-c-d*.4))]
  prism(p,'lt',PL(0),-.26,-.15,b=.03,seg=3);prism(p,'dk',PL(.03),-.155,-.115,b=.008);prism(p,'gm',PL(.02),-.12,-.09,b=.008);prism(p,'pt',PL(.05),-.095,0,b=.02,seg=3)
  nx=4;ny=3 if h>2.3 else 2;gx=(2*w-.28)/nx;gy=(h-.34)/ny
  for i in range(nx+1):box(p,'pt',(.075,h-.24-(.30 if i in(0,nx) else 0),.13),(-w+.14+i*gx,Y(.05+(h-.10-(.30 if i in(0,nx) else 0))/2),.055),b=.016)
  for j in range(ny+1):
    k=.30 if j==ny else 0;box(p,'pt',(2*w-.28-2*k,.075,.115),(0,Y(.20+j*gy*.97),.048),b=.016);box(p,'st',(2*w-.40-2*k,.02,.012),(0,Y(.20+j*gy*.97),.108),b=.004)
  for i in range(nx):
    for j in range(ny):
      x=-w+.14+(i+.5)*gx;y=Y(.20+(j+.5)*gy*.97);corner=j==ny-1 and i in(0,nx-1);hx,hy=gx/2-.075,gy*.97/2-.075
      if corner:hx-=.05;x+=(.05 if i==0 else -.05)
      kk=(i*2+j*3)%4
      if kk==0:  # lightening hole with a flanged edge
        r=min(hx,hy)*.62;ring(p,'pt',[(x+math.cos(a)*r,y+math.sin(a)*r) for a in np.arange(28)/28*2*PI],[(x+math.cos(a)*r*.82,y+math.sin(a)*r*.82) for a in np.arange(28)/28*2*PI],-.01,.035,.01,3);cyl(p,'rb',r*.83,.01,(x,y,.004),'z',28,0)
      elif kk==1:
        tray(p,'pt',crect(hx*.92,hy*.88,.05),.03,-.004,.03,.7,(x,y,0),b=.008);[box(p,'gm',(hx*1.35,.022,.02),(x,y+(q-2)*hy*.27,.022),(.6,0,0),.004,1) for q in range(5)]
      elif kk==2:
        box(p,'lt',(hx*1.5,hy*1.2,.06),(x,y,.03),b=.02,seg=3);[screw(p,'st',x+q*hx*.62,y+r*hy*.46,.062,.014) for q in(-1,1) for r in(-1,1)];cyl(p,'gm',.05,.05,(x+hx*.3,y,.075),'z',24,.01);cyl(p,'rb',.03,.06,(x+hx*.3,y,.075),'z',20,.004)
      else:tray(p,'lt',crect(hx*.92,hy*.88,.08),.028,-.004,.028,.7,(x,y,0),b=.008)
  tube(p,'rb',[(-w+.3,Y(.33),.10),(-w*.4,Y(.40),.13),(.1,Y(.33),.125),(w*.5,Y(.41),.13),(w-.3,Y(.33),.10)],.022,12,10);tube(p,'or',[(-w+.3,Y(.30),.10),(-w*.4,Y(.35),.12),(.1,Y(.28),.12),(w*.5,Y(.35),.12),(w-.3,Y(.30),.10)],.011,10,10)
  # hinge knuckles
  cyl(p,'st',.050,2*w-.1,(0,0,-.03),'x',24,.006)
  for i in range(5):cyl(p,'gm' if i%2 else 'pt',.085,.24,((i-2)*w*.44,0,-.03),'x',28,.014);box(p,'pt',(.20,.16,.09),((i-2)*w*.44,Y(.08),-.03),b=.016)
  for s in(-1,1):box(p,'gm',(.10,.20,.16),(s*(w-.22),Y(.62 if sg<0 else .60),.10),b=.02);cyl(p,'st',.042,.16,(s*(w-.22),Y(.62 if sg<0 else .60),.14),'x',20,.006)
slab('upper',1.72,2.62,.42,-1);slab('lower',1.72,2.20,.30,1)
for i in range(9):prism('lower','ye' if i%2 else 'rb',[(0,0),(.16,0),(.26,.10),(.10,.10)],0,.006,(-.80+i*.16,1.985,.104),b=0)
for i in range(4):box('lower','st',(2.5,.045,.03),(0,.55+i*.42,.125),b=.008)   # treads for the boots
text('upper','ink','외부 장갑 상판',.085,(0,-.095,.004),(0,0,0),.002)
# ---- rams: barrel (from its pin at the origin, along +y) and rod (back from its pin)
def ram(n,r,lb,lr):
  b,q=n+'B',n+'R';cyl(b,'pt',r,lb-.16,(0,lb/2+.06,0),'y',32,.012);cyl(b,'gm',r*1.18,.10,(0,lb-.03,0),'y',32,.014);cyl(b,'gm',r*1.14,.10,(0,.13,0),'y',32,.014);cyl(b,'st',r*.72,r*2.3,(0,0,0),'x',28,.01);cyl(b,'gm',r*.40,r*2.6,(0,0,0),'x',20,.006);box(b,'or',(r*.9,.12,r*.5),(0,lb*.62,r*.86),b=.008)
  tube(b,'rb',[(r*.9,.16,.0),(r*1.45,.30,.02),(r*1.45,lb*.6,.02),(r*1.05,lb-.10,.0)],r*.17,10,8);cyl(q,'st',r*.52,lr,(0,-lr/2,0),'y',28,.004);cyl(q,'gm',r*.70,r*2.0,(0,0,0),'x',28,.01);cyl(q,'gm',r*.66,.06,(0,-r*1.1,0),'y',24,.008)
ram('big',.088,1.25,1.9)
print('built',round(time.time()-T0,1));J,names=join();print('joined',len(J.data.polygons),round(time.time()-T0,1));unwrap(J);print('uv',round(time.time()-T0,1));dump(J,names,'/home/user/hat/hatch');bpy.ops.wm.save_as_mainfile(filepath='/home/user/hat/hatch.blend')
if len(sys.argv)>1:bake(J,int(sys.argv[1]),'/home/user/hat/hatch',int(sys.argv[2]));print('baked',round(time.time()-T0,1))
