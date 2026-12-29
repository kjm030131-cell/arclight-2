# cab.py : machined parts for the cabin. One unit is ten centimetres; the game draws them at a tenth
import sys;sys.path.insert(0,'/home/user/hat')
from bk import *
import time;T0=time.time()
mat('pt',(.20,.225,.24),.5,.15,.55,.6);mat('lt',(.50,.52,.50),.46,.1,.5,.55);mat('dk',(.040,.047,.053),.52,.35,.45,.4);mat('st',(.46,.47,.48),.26,1,.2,.5);mat('gm',(.12,.13,.14),.34,.95,.5,.5)
mat('or',(.62,.17,.03),.45,.05,.6,.5);mat('ye',(.66,.42,.05),.5,.05,.7,.6);mat('rb',(.012,.012,.013),.9,0,0,.3);mat('ink',(.74,.75,.72),.6,0,.2,.1);mat('rd',(.48,.03,.02),.42,.05,.5,.5);mat('al',(.62,.64,.65),.32,.9,.25,.5)
def circ(r,n=32,x=0,y=0):return [(x+math.cos(a)*r,y+math.sin(a)*r) for a in np.arange(n)/n*2*PI]
def hexs(p,x,y,z,r=.032,m='st'):cyl(p,m,r,.022,(x,y,z+.006),'z',16,.005);cyl(p,'rb',r*.52,.004,(x,y,z+.0165),'z',6,0)
def knurl(p,m,r,h,loc,axis='y',n=28):
  cyl(p,m,r*.96,h,loc,axis,n*2,.012)
  for i in range(n):
    a=i/n*2*PI;c,s=math.cos(a)*r*.96,math.sin(a)*r*.96;l={'y':(loc[0]+c,loc[1],loc[2]+s),'x':(loc[0],loc[1]+c,loc[2]+s),'z':(loc[0]+c,loc[1]+s,loc[2])}[axis];d={'y':(.022,h*.8,.022),'x':(h*.8,.022,.022),'z':(.022,.022,h*.8)}[axis];box(p,m,d,l,(0,-a,0) if axis=='y' else (0,0,a) if axis=='z' else (a,0,0),.006,1)
# ==== starting unit: four controls in the order they are used. Face lies in xy, +z towards the pilot
S='stand';W,H=1.30,.56
prism(S,'pt',crect(W,H,.16),-.42,0,b=.03,seg=3);prism(S,'dk',crect(W+.05,H+.05,.18),-.30,-.12,b=.02);ring(S,'lt',crect(W+.03,H+.03,.17),crect(W-.07,H-.07,.13),-.06,.045,.014,3)
prism(S,'dk',crect(W-.08,H-.08,.12),-.01,.012,b=.004)
for x in(-1,1):
  for y in(-1,1):hexs(S,x*(W-.115),y*(H-.035),.045,.030)
for i in range(9):box(S,'gm',(.07,.05,.30),(-1.04+i*.26,-H-.03,-.22),b=.01)
XS=[-.96,-.32,.32,.96]
for i,(x,t) in enumerate(zip(XS,('동력로','유압','화면','무장'))):
  text(S,'ink',str(i+1),.10,(x-.20,.395,.014),d=.003);text(S,'ink',t,.095,(x+.05,.395,.014),d=.003)
  if i<3:box(S,'gm',(.014,.80,.014),(x+.32,-.02,.014),b=.003)
# seats for the four controls
ring(S,'al',circ(.205,40,XS[0],-.06),circ(.135,40,XS[0],-.06),0,.075,.014,3);cyl(S,'rb',.14,.02,(XS[0],-.06,.012),'z',36,0)
for a in range(6):hexs(S,XS[0]+math.cos(a*PI/3)*.17,-.06+math.sin(a*PI/3)*.17,.070,.016)
prism(S,'gm',crect(.185,.34,.05),0,.05,(XS[1],-.06,0),b=.012);prism(S,'rb',crect(.06,.29,.04),0,.012,(XS[1],-.06,.044),b=.003)
for k in range(7):box(S,'ink',(.05,.008,.006),(XS[1]+.125,-.30+k*.08,.052),b=0)
prism(S,'gm',crect(.215,.34,.05),0,.05,(XS[2],-.06,0),b=.012);prism(S,'rb',crect(.15,.285,.03),0,.012,(XS[2],-.06,.044),b=.003)
for q in(-1,1):box(S,'al',(.022,.55,.030),(XS[2]+q*.125,-.06,.060),b=.006)
cyl(S,'gm',.235,.05,(XS[3],-.06,.03),'z',44,.014);ring(S,'al',circ(.225,44,XS[3],-.06),circ(.18,44,XS[3],-.06),.05,.07,.006,2)
for k,a in enumerate((90,0)):box(S,'ink',(.05,.012,.006),(XS[3]+math.cos(math.radians(a))*.262,-.06+math.sin(math.radians(a))*.262,.014),(0,0,math.radians(a)),0)
# arm under it
box(S,'gm',(.62,.40,.24),(0,0,-.54),b=.03,seg=3);cyl(S,'st',.12,.84,(0,-.16,-.66),'x',32,.014);cyl(S,'dk',.17,.26,(0,-.16,-.66),'x',32,.016)
for s in(-1,1):box(S,'pt',(.12,.34,.40),(s*.36,-.10,-.62),b=.02,seg=3);hexs(S,s*.36,.02,-.42,.03);tube(S,'or' if s>0 else 'rb',[(s*.55,-.2,-.42),(s*.62,-.52,-.55),(s*.50,-.82,-.75),(s*.36,-1.10,-.90)],.035,12,9)
# 1: T handle on a shaft, pulled out and turned
P='tee';cyl(P,'st',.062,.50,(0,0,-.14),'z',28,.006);cyl(P,'gm',.105,.07,(0,0,.12),'z',32,.012)
for i in range(4):cyl(P,'dk',.066,.012,(0,0,-.02-i*.05),'z',28,.002)
prism(P,'or',[(-.30,-.075),(-.24,-.10),(-.08,-.085),(.08,-.085),(.24,-.10),(.30,-.075),(.30,.045),(.24,.085),(-.24,.085),(-.30,.045)],.13,.265,b=.035,seg=4)
for s in(-1,1):
  for i in range(4):box(P,'rb',(.018,.13,.012),(s*(.13+i*.036),-.004,.264),b=.004)
prism(P,'dk',crect(.075,.055,.02),.262,.272,b=.004);text(P,'ink','당김',.055,(0,0,.273),d=.002)
# 2: hydraulic lever, pivot at the origin, stands along +z
P='lev';cyl(P,'gm',.085,.11,(0,0,0),'x',28,.012);prism(P,'al',[(-.040,0),(.040,0),(.030,.36),(-.030,.36)],-.026,.026,(0,0,0),(PI/2,0,0),.010);cyl(P,'st',.032,.13,(0,0,0),'x',20,.005)
knurl(P,'rd',.070,.30,(0,0,.42),'x',18);[cyl(P,'gm',.076,.03,(s*.165,0,.42),'x',28,.008) for s in(-1,1)]
# 3: slide, runs up and down on its rods
P='sld';prism(P,'lt',crect(.165,.075,.03),.03,.115,b=.018,seg=3);prism(P,'dk',crect(.12,.045,.018),.113,.123,b=.004)
for i in range(5):box(P,'gm',(.20,.010,.016),(0,-.032+i*.016,.124),b=.004,seg=1)
for s in(-1,1):cyl(P,'gm',.030,.16,(s*.125,0,.06),'y',18,.006)
# 4: rotary with a bar grip
P='rot';cyl(P,'dk',.170,.06,(0,0,.075),'z',44,.014)
for i in range(30):
  a=i/30*2*PI;box(P,'gm',(.014,.018,.048),(math.cos(a)*.168,math.sin(a)*.168,.075),(0,0,a),.004,1)
prism(P,'rd',[(-.052,-.145),(.052,-.145),(.046,.115),(0,.160),(-.046,.115)],.095,.225,b=.022,seg=3);box(P,'ink',(.016,.09,.006),(0,.075,.226),b=0)
# ==== bezel round a switch panel (opening w x h), with captive fasteners, handles and a finned back
def bezel(n,w,h):
  a,b=w/2,h/2;ring(n,'pt',crect(a+.13,b+.13,.10),crect(a+.005,b+.005,.03),-.06,.075,.018,3);ring(n,'al',crect(a+.035,b+.035,.045),crect(a+.004,b+.004,.028),.055,.092,.008,2);prism(n,'dk',crect(a+.09,b+.09,.08),-.34,-.05,b=.03)
  for x in(-1,1):
    for y in(-1,1):cyl(n,'gm',.052,.05,(x*(a+.075),y*(b+.075),.075),'z',24,.010);hexs(n,x*(a+.075),y*(b+.075),.098,.030)
    # grab rail on the short side
    X=x*(a+.20);tube(n,'gm',[(x*(a+.10),-b*.60,.02),(X,-b*.60,.10),(X+x*.015,-b*.25,.17),(X+x*.015,b*.25,.17),(X,b*.60,.10),(x*(a+.10),b*.60,.02)],.030,12,8)
    for y in(-1,1):box(n,'pt',(.10,.12,.09),(x*(a+.12),y*b*.60,.02),b=.018,seg=3)
  k=int(w/.15)
  for i in range(k):box(n,'gm',(.040,h*.8,.16),((i-(k-1)/2)*.15,0,-.38),b=.010,seg=1)
  for i in range(3):box(n,'dk',(.16,.020,.012),((i-1)*.22,-b-.088,.075),b=.003)
  tube(n,'rb',[(a*.5,b*.2,-.36),(a*.6,b*.9,-.55),(a*.3,b*1.5,-.62)],.045,12,8);tube(n,'or',[(a*.3,b*.2,-.36),(a*.36,b*.9,-.52),(a*.1,b*1.5,-.58)],.026,10,8);cyl(n,'gm',.085,.10,(a*.5,b*.2,-.40),'z',24,.012);cyl(n,'gm',.06,.10,(a*.3,b*.2,-.40),'z',24,.012)
bezel('bezL',2.14,1.28);bezel('bezS',1.70,1.28)
# ==== the bar over the head: a cast beam, a duct with two swivel outlets, lamps and wiring
O='over'
prism(O,'pt',[(-1.75,-.12),(1.75,-.12),(1.95,.02),(1.75,.16),(.6,.20),(-.6,.20),(-1.75,.16),(-1.95,.02)],-.24,.20,b=.035,seg=3);prism(O,'lt',[(-1.30,-.06),(1.30,-.06),(1.20,.10),(-1.20,.10)],.19,.235,b=.012)
for i in range(6):hexs(O,-1.14+i*.456,.02,.232,.026)
text(O,'ink','머리 위 주의',.085,(0,.02,.236),d=.003)
for s in(-1,1):
  cyl(O,'dk',.235,.24,(s*.98,-.20,.02),'y',40,.03);cyl(O,'al',.215,.07,(s*.98,-.335,.02),'y',40,.012);cyl(O,'rb',.17,.05,(s*.98,-.352,.02),'y',36,.0)
  for i in range(7):
    w=2*math.sqrt(max(.0,.168**2-((i-3)*.046)**2))
    if w>.05:box(O,'gm',(w,.05,.012),(s*.98,-.362,.02+(i-3)*.046),(.5,0,0),.003,1)
  # reading lamp on a short neck
  tube(O,'gm',[(s*.42,-.10,.05),(s*.42,-.24,.08),(s*.40,-.32,.14)],.034,12,8);cyl(O,'pt',.085,.15,(s*.40,-.38,.17),None,28,.018,rot=(PI/2+.45,0,0))
  # grab handle at the end of the beam
  tube(O,'or',[(s*1.62,-.10,.10),(s*1.62,-.38,.13),(s*1.72,-.50,.14),(s*1.90,-.50,.14),(s*2.0,-.38,.13),(s*2.0,-.05,.10)],.050,14,8)
  for q in(1.62,2.0):cyl(O,'gm',.075,.10,(s*q,-.12,.10),'y',24,.014)
  box(O,'gm',(.34,.30,.40),(s*1.72,.03,-.02),b=.03,seg=3)
for k,(m,r,y) in enumerate((('rb',.050,.26),('rb',.040,.24),('or',.024,.30),('gm',.030,.21))):tube(O,m,[(-1.9,y,-.12+k*.07),(-1.0,y+.02,-.10+k*.07),(0,y+(.03 if k%2 else -.01),-.12+k*.07),(1.0,y+.02,-.10+k*.07),(1.9,y,-.12+k*.07)],r,12,10)
for x in(-1.45,-.72,0,.72,1.45):box(O,'gm',(.09,.16,.40),(x,.24,-.02),b=.018);hexs(O,x,.26,.178,.022)
# ==== breaker bank: three round breakers that jump out when a system trips
B='bank';prism(B,'pt',crect(.78,.34,.10),-.20,0,b=.025,seg=3);ring(B,'al',crect(.80,.36,.11),crect(.73,.29,.08),-.03,.03,.010,2);prism(B,'dk',crect(.72,.28,.07),-.01,.010,b=.004)
for x,t in zip((-.46,0,.46),('자세','추진','조준')):ring(B,'gm',circ(.150,36,x,-.05),circ(.108,36,x,-.05),0,.055,.010,2);cyl(B,'rb',.11,.01,(x,-.05,.010),'z',30,0);text(B,'ink',t,.095,(x,.185,.011),d=.003)
for x in(-1,1):
  for y in(-1,1):hexs(B,x*.725,y*.285,.028,.022)
B='pop';cyl(B,'lt',.098,.16,(0,0,.02),'z',36,.018);cyl(B,'ye',.100,.05,(0,0,-.025),'z',36,.004);cyl(B,'dk',.070,.012,(0,0,.100),'z',30,.004)
for i in range(16):
  a=i/16*2*PI;box(B,'gm',(.010,.014,.07),(math.cos(a)*.098,math.sin(a)*.098,.055),(0,0,a),.003,1)
# ==== machinery laid along the pods: damper, valve block, lines. 3 units long, lies in xy, +z up from the pod
R='rail';box(R,'dk',(3.0,.36,.05),(0,0,.025),b=.012);box(R,'pt',(.62,.34,.22),(-1.05,0,.13),b=.03,seg=3);box(R,'gm',(.40,.22,.08),(-1.05,0,.26),b=.02)
for i in range(4):cyl(R,'st',.040,.05,(-1.20+i*.10,0,.31),'z',20,.008)
cyl(R,'pt',.095,.88,(-.12,.02,.15),'x',32,.014);cyl(R,'st',.048,.62,(.56,.02,.15),'x',28,.004);cyl(R,'gm',.110,.09,(.30,.02,.15),'x',32,.014);cyl(R,'gm',.110,.09,(-.52,.02,.15),'x',32,.014);cyl(R,'or',.098,.07,(-.10,.02,.15),'x',32,.004)
box(R,'pt',(.46,.32,.24),(1.10,0,.14),b=.03,seg=3);cyl(R,'gm',.075,.36,(1.10,.02,.15),'x',28,.01)
for s in(-1,1):tube(R,'rb' if s<0 else 'gm',[(-.80,s*.12,.20),(-.50,s*.145,.06),(.10,s*.15,.07),(.60,s*.145,.06),(.92,s*.11,.20)],.030,12,9)
for x in(-.36,.12,.72):box(R,'gm',(.09,.38,.10),(x,0,.07),b=.014);[hexs(R,x,y,.118,.020) for y in(-.155,.155)]
for x in(-1.42,1.42):[hexs(R,x,y,.046,.024) for y in(-.12,.12)]
text(R,'ink','고압',.075,(1.10,0,.262),d=.002)
J,names=join(20);print('joined',len(J.data.polygons),round(time.time()-T0,1));unwrap(J);dump(J,names,'/home/user/hat/cab',20);bpy.ops.wm.save_as_mainfile(filepath='/home/user/hat/cab.blend');print('saved',round(time.time()-T0,1),flush=True)
if len(sys.argv)>1:bake(J,int(sys.argv[1]),'/home/user/hat/cab',int(sys.argv[2]));print('baked',round(time.time()-T0,1))
