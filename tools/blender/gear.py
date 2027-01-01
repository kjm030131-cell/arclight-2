# gear.py : the machinery the linear seat rides on and the fittings of the side pods. One unit is ten centimetres
# -> js/gearpack.js     usage: gear.py p (look) | w (write).  stuff 3 bare metal, 6 coated, 2 rubber and leather, 1 glass, 4 white light, 5 red light, 7 lit mark
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import vk;from vk import *
SH=(.30,.325,.335);DK=(.030,.036,.041);ST=(.52,.54,.55);GM=(.13,.14,.15);RB=(.014,.015,.016);OR=(.55,.15,.03);YE=(.60,.36,.03);IV=(.62,.62,.56);CY=(.12,.62,.78);AM=(.9,.36,.05);LE=(.026,.030,.033);RD=(.42,.025,.015)
def tube(n,c,m,P,r,k=10,sm=4):
  Q=[]
  for i in range(len(P)-1):
    p0,p1,p2,p3=[Vector(P[max(0,min(len(P)-1,i+d))]) for d in(-1,0,1,2)]
    for s in range(sm):t=s/sm;Q.append(.5*((2*p1)+(-p0+p2)*t+(2*p0-5*p1+4*p2-p3)*t*t+(-p0+3*p1-3*p2+p3)*t**3))
  Q.append(Vector(P[-1]));bm=bmesh.new();Rg=[];u0=None
  for i,p in enumerate(Q):
    d=(Q[min(i+1,len(Q)-1)]-Q[max(i-1,0)]).normalized();s=(u0-d*u0.dot(d)).normalized() if u0 else d.orthogonal().normalized();u0=s;u=s.cross(d);rr=r(i) if callable(r) else r;Rg.append([bm.verts.new(p+(s*math.cos(2*PI*j/k)+u*math.sin(2*PI*j/k))*rr) for j in range(k)])
  for A,B in zip(Rg,Rg[1:]):[bm.faces.new((A[j],A[(j+1)%k],B[(j+1)%k],B[j])) for j in range(k)]
  bm.faces.new(Rg[0]);bm.faces.new(Rg[-1]);put(n,bm,c,m)
def bolt(n,x,y,z,r=.05,ax='z',s=1):
  e={'z':(0,0,1),'y':(0,1,0),'x':(1,0,0)}[ax];p=lambda d:tuple(Vector((x,y,z))+Vector(e)*d*s)
  cyl(n,ST,3,r*1.35,.02,p(.01),ax,14);cyl(n,ST,3,r,.05,p(.04),ax,12,.010);cyl(n,RB,2,r*.5,.008,p(.066),ax,6)
def lath(n,c,m,P,loc=(0,0,0),ax='y',k=24,ang=35):
  bm=bmesh.new();R=[[bm.verts.new((math.cos(2*PI*j/k)*r,math.sin(2*PI*j/k)*r,h)) for j in range(k)] for r,h in P]
  for A,B in zip(R,R[1:]):[bm.faces.new((A[j],A[(j+1)%k],B[(j+1)%k],B[j])) for j in range(k)]
  bm.faces.new(R[0]);bm.faces.new(R[-1]);return put(n,bm,c,m,loc,{'z':(0,0,0),'x':(0,PI/2,0),'y':(-PI/2,0,0)}[ax],ang=ang)
def rail(n): # the track, along z; the pilot is on the -x side. y up
  L=21.;I=[(-.20,-.34),(.20,-.34),(.20,-.25),(.075,-.19),(.075,.10),(.17,.16),(.17,.27),(.12,.31),(-.12,.31),(-.17,.27),(-.17,.16),(-.075,.10),(-.075,-.19),(-.20,-.25)]
  poly(n,GM,6,I,-L/2,L/2,'z',.012);box(n,ST,3,(.19,.035,L-.3),(0,.322,0),b=.010) # ground running face
  box(n,DK,6,(.10,.10,L-.5),(-.115,.0,0),b=.01)
  for i in range(int((L-1)/.21)):box(n,ST,3,(.10,.085,.095),(-.185,.0,-L/2+.6+i*.21),b=.018)
  box(n,CY,7,(.018,.026,L-1.),(-.186,-.145,0),b=0) # a line of light under the rack
  for i in range(21):
    z=-L/2+.5+i;box(n,IV,7,(.05 if i%5 else .11,.004,.016),(-.06 if i%5 else -.03,.3415,z),b=0)
  for z in(-8.6,-2.9,2.9,8.6):
    s=1 if z>0 else -1;box(n,SH,6,(.56,.34,.70),(.10,-.40,z),b=.05,seg=3)
    for dx in(-.10,.30):
      for dz in(-.24,.24):bolt(n,dx,-.23,z+dz,.045,'y')
    # leg down and in to the cradle: two forged webs and a tube
    a=Vector((.15,-.55,z));e=Vector((-2.4,-6.6,z*.72))
    for q in(-.17,.17):strip(n,SH,6,[tuple(a+Vector((0,0,q))),tuple(a.lerp(e,.5)+Vector((.25,0,q*.8))),tuple(e+Vector((0,0,q*.6)))],.055,.46,(0,0,1)) if False else tube(n,SH,6,[tuple(a+Vector((0,0,q))),tuple(a.lerp(e,.5)+Vector((.35,0,q))),tuple(e+Vector((0,0,q*.5)))],.085,12)
    for f in(.12,.30,.48,.66,.84):p=a.lerp(e,f);p.x+=.35*(1-abs(f-.5)*2)**.8;box(n,GM,6,(.24,.10,.50),tuple(p),(0,0,.4),b=.03)
    tube(n,OR,2,[tuple(a+Vector((.10,.05,.02))),tuple(a.lerp(e,.3)+Vector((.42,0,.03))),tuple(a.lerp(e,.7)+Vector((.38,0,-.02))),tuple(e)],.032,8)
  # cable chain lying beside the track
  for i in range(46):
    z=-4.6+i*.2;box(n,DK,6,(.26,.17,.165),(.36,-.10,z),b=.025);box(n,GM,6,(.27,.05,.05),(.36,-.01,z+.1),b=.01)
  for s in(-1,1): # end stop: block, two rubber cones, striped plate
    z=s*(L/2-.1);box(n,SH,6,(.62,.78,.20),(0,-.02,z),b=.05,seg=3);box(n,YE,6,(.50,.16,.012),(0,.22,z-s*.105),b=.002)
    for i in range(4):box(n,RB,6,(.055,.16,.014),(-.18+i*.12,.22,z-s*.107),(0,0,.5),b=.001)
    lath(n,RB,2,[(.13,0),(.13,.06),(.09,.11),(.12,.17),(.08,.23),(.10,.29),(.05,.34)],(0,-.05,z-s*.1),'z',18) if s<0 else None
    if s>0:
      o=lath(n,RB,2,[(.13,0),(.13,-.06),(.09,-.11),(.12,-.17),(.08,-.23),(.10,-.29),(.05,-.34)],(0,-.05,z-.1),'z',18)
    for dx in(-.22,.22):bolt(n,dx,-.30,z-s*.10,.04,'z',-s)
def carr(n): # the shoe that runs on it, with its motor; a ball seat towards the pilot
  for s in(-1,1):
    box(n,SH,6,(.15,.62,1.55),(s*.30,.02,0),b=.045,seg=3);box(n,DK,6,(.03,.34,1.10),(s*.385,.02,0),b=.02)
    for z in(-.62,.62):bolt(n,s*.375,.20,z,.045,'x',s);bolt(n,s*.375,-.17,z,.045,'x',s)
  box(n,SH,6,(.78,.16,1.55),(0,.43,0),b=.05,seg=3);box(n,GM,6,(.52,.08,1.15),(0,.53,0),b=.03,seg=2)
  for z in(-.50,-.17,.17,.50):cyl(n,ST,3,.055,.05,(0,.585,z),'y',20,.008);cyl(n,RB,2,.025,.012,(0,.613,z),'y',6)
  for i in range(7):box(n,GM,6,(.16,.42,.05),(.50,.06,-.45+i*.15),b=.012) # cooling fins of the coil
  box(n,OR,6,(.79,.05,.10),(0,.515,.70),b=.008);box(n,OR,6,(.79,.05,.10),(0,.515,-.70),b=.008)
  lath(n,GM,6,[(.27,-.34),(.27,-.42),(.20,-.46),(.20,-.60),(.14,-.60),(.14,-.52)],(0,.05,0),'x',28)
  for a in range(6):bolt(n,-.42,.05+math.cos(a*PI/3)*.235,math.sin(a*PI/3)*.235,.022,'x',-1)
  cyl(n,CY,7,.035,.02,(-.392,.26,.45),'x',14);cyl(n,AM,7,.035,.02,(-.392,.26,.56),'x',14)
  tube(n,RB,2,[(.42,-.16,.3),(.58,-.28,.34),(.55,-.20,.60),(.36,-.05,.9)],lambda i:.055 if i%2 else .068,10,7)
def barrel(n): # starts at a ball at the origin, runs up y. 3.4 long
  lath(n,ST,3,[(.02,-.17),(.10,-.145),(.16,-.07),(.175,0),(.16,.07),(.11,.135),(.11,.2)],k=28)
  lath(n,SH,6,[(.12,.17),(.20,.24),(.20,.50),(.165,.55),(.165,2.72),(.21,2.78),(.21,3.10),(.17,3.16),(.13,3.16),(.13,3.0)],k=32)
  lath(n,OR,6,[(.168,.66),(.172,.67),(.172,.80),(.168,.81)],k=32);lath(n,DK,6,[(.168,1.9),(.18,1.92),(.18,2.36),(.168,2.38)],k=32)
  for i in range(8):a=i*PI/4;bolt(n,math.cos(a)*.165,3.14,math.sin(a)*.165,.018,'y')
  tube(n,ST,3,[(.20,.40,0),(.27,.46,0),(.27,.7,0),(.27,2.5,0),(.27,2.84,0),(.19,2.92,0)],.030,10)
  for y in(1.0,1.7,2.55):box(n,GM,6,(.16,.07,.12),(.21,y,0),b=.015)
  tube(n,RB,2,[(-.18,.38,.03),(-.33,.36,.05),(-.42,.10,.10),(-.30,-.20,.16)],lambda i:.040 if i%2 else .050,10,8)
def rod(n): # starts at a ball at the origin, runs down y. 5.2 long
  lath(n,GM,6,[(.02,.15),(.09,.13),(.15,.06),(.16,0),(.15,-.06),(.11,-.13),(.11,-.3),(.13,-.34),(.13,-.52),(.085,-.56)],k=28)
  cyl(n,(.72,.73,.74),3,.080,4.7,(0,-2.9,0),'y',28)
  for i in range(5):lath(n,RB,2,[(.085,-.56-i*.10),(.135,-.61-i*.10),(.085,-.66-i*.10)],k=24,ang=80)
def roll(n): # quilted bolster, one tenth of a metre of it, along x
  bm=bmesh.new();N=14;M=12;R=[]
  for i in range(N+1):
    x=-.5+i/N;f=abs(math.sin(PI*(i/N)*1.))**.42;R.append([bm.verts.new((x,math.cos(a)*(.150+.040*f),max(-.04,math.sin(a)*(.085+.060*f)))) for a in [j/M*PI*1.0 for j in range(M+1)]])
  for A,B in zip(R,R[1:]):[bm.faces.new((A[j],A[j+1],B[j+1],B[j])) for j in range(M)]
  put(n,bm,LE,2,ang=70)
  for s in(-1,1):
    tube(n,(.16,.09,.035),6,[(-.5,s*.150,.045),(0,s*.187,.050),(.5,s*.150,.045)],.008,5,3)
def fins(n): # power supply with cooling fins. 2.2 x 1.0
  box(n,SH,6,(2.2,1.0,.16),(0,0,.06),b=.05,seg=3)
  for i in range(17):box(n,GM,6,(.035,.74,.26),(-.72+i*.066,0,.24),b=.010)
  box(n,DK,6,(.56,.70,.20),(.72,0,.20),b=.04,seg=2);box(n,IV,6,(.36,.10,.006),(.72,.20,.302),b=.001)
  for i in range(3):cyl(n,(CY,CY,AM)[i],7,.032,.02,(.58+i*.14,.02,.303),'z',14);cyl(n,ST,3,.045,.015,(.58+i*.14,.02,.298),'z',16)
  box(n,YE,6,(.44,.09,.006),(.72,-.19,.302),b=.001)
  for x in(-1.0,1.0):
    for y in(-.40,.40):bolt(n,x,y,.14,.040)
def conn(n): # four round connectors with their looms, leaving over the far side (+y)
  box(n,GM,6,(2.0,.62,.20),(0,-.1,.08),b=.05,seg=3)
  for i,(x,c) in enumerate(zip((-.72,-.24,.24,.72),(RB,OR,RB,(.05,.10,.16)))):
    lath(n,ST,3,[(.19,.17),(.19,.22),(.155,.23),(.155,.40),(.18,.41),(.18,.58),(.13,.62),(.10,.62)],(x,-.1,0),'z',22)
    for a in range(12):q=a*PI/6;box(n,ST,3,(.03,.03,.15),(x+math.cos(q)*.178,-.1+math.sin(q)*.178,.495),(0,0,q),b=.006)
    tube(n,c,2,[(x,-.1,.60),(x,-.06,.80),(x+.02,.18,.90),(x*.9,.52,.70),(x*.75,.80,.30),(x*.7,.95,-.25)],.085 if i%2 else .070,12,5)
    box(n,IV,6,(.22,.07,.005),(x,-.345,.182),b=.001)
  box(n,GM,6,(1.35,.12,.34),(0,.78,.30),b=.04,seg=2)
def gauge(n): # two pressure dials in one housing, tipped to the pilot (-y side)
  box(n,SH,6,(1.9,.90,.16),(0,0,.06),b=.05,seg=3);R=Euler((.62,0,0)).to_matrix()
  def at(x,y,z):return tuple(R@Vector((x,y,z))+Vector((0,.02,.48)))
  for s in(-1,1):
    x=s*.46
    def L(c,m,P,k=36):
      o=lath(n,c,m,P,(0,0,0),'z',k);o.data.transform(Matrix.Translation(at(x,0,0))@Euler((.62,0,0)).to_matrix().to_4x4())
    L(GM,6,[(.24,-.42),(.37,-.22),(.38,.04),(.40,.05),(.40,.13),(.345,.14),(.335,.08),(.335,.06)]);L((.008,.010,.012),1,[(.334,.055),(.334,.06)])
    for i in range(25):
      a=-.75*PI+i/24*1.5*PI;big=i%4==0;p=Vector((math.sin(a)*(.285 if big else .30),math.cos(a)*(.285 if big else .30),.064));o=box(n,(.9,.2,.1) if i>19 else IV,7,(.012 if big else .007,.07 if big else .04,.004),(0,0,0),b=0);o.data.transform(Matrix.Translation(at(x+p.x,p.y,p.z))@Euler((.62,0,0)).to_matrix().to_4x4()@Matrix.Rotation(-a,4,'Z'))
    a=s*.55-.3;o=box(n,(1.,.55,.15),7,(.016,.27,.006),(0,.10,0),b=0);o.data.transform(Matrix.Translation(at(x,0,.072))@R.to_4x4()@Matrix.Rotation(-a,4,'Z'));o=cyl(n,GM,6,.04,.03,(0,0,0),'z',16);o.data.transform(Matrix.Translation(at(x,0,.075))@R.to_4x4())
  tube(n,ST,3,[(-.46,.30,.28),(-.46,.46,.16),(-.2,.52,.10),(.46,.46,.16),(.46,.30,.28)],.030,10)
  for x in(-.86,.86):
    for y in(-.36,.36):bolt(n,x,y,.14,.036)
def eject(n): # the yellow and black loop, on its guarded base
  box(n,DK,6,(1.15,.72,.18),(0,0,.07),b=.05,seg=3);box(n,YE,6,(1.02,.10,.008),(0,-.28,.162),b=.001)
  for i in range(7):box(n,RB,6,(.07,.10,.010),(-.42+i*.14,-.28,.163),(0,0,0),b=.001)
  for s in(-1,1):lath(n,GM,6,[(.13,.15),(.13,.28),(.09,.32),(.075,.32)],(s*.34,.05,0),'z',20)
  P=[(-.34,.05,.30),(-.36,.03,.62),(-.24,-.02,.90),(0,-.04,.98),(.24,-.02,.90),(.36,.03,.62),(.34,.05,.30)]
  tube(n,YE,2,P,.070,14,7)
  Q=[]
  for i in range(6):
    for s in range(8):
      t=s/8;p0,p1,p2,p3=[Vector(P[max(0,min(6,i+d))]) for d in(-1,0,1,2)];Q.append(.5*((2*p1)+(-p0+p2)*t+(2*p0-5*p1+4*p2-p3)*t*t+(-p0+3*p1-3*p2+p3)*t**3))
  for i in range(3,len(Q)-3,6):tube(n,RB,2,[tuple(Q[i]),tuple(Q[i+1]),tuple(Q[i+2])],.0735,14,2)
  box(n,RD,6,(.62,.05,.20),(0,.30,.26),b=.015);cyl(n,ST,3,.030,1.0,(0,.18,.24),'x',12)
S=dict(rail=rail,carr=carr,barrel=barrel,rod=rod,roll=roll,fins=fins,conn=conn,gauge=gauge,eject=eject)
if __name__=='__main__':
  A=sys.argv[1:] or['w']
  for n,f in S.items():f(n)
  if 'p' in A:
    G=(.5,.5,.5)
    def clear():
      for o in list(SC.objects):
        if o.type in('MESH','LIGHT','CAMERA') and o.name not in [x.name for L in OBJ.values() for x in L]:bpy.data.objects.remove(o)
    import numpy
    def turn(a): # show the pods' parts standing up
      for n in('roll','fins','conn','gauge','eject'):
        for o in OBJ[n]:o.data.transform(Euler((a,0,0)).to_matrix().to_4x4())
    if 'a' in A:preview(['barrel','carr','rail','rod'],'/tmp/g0.jpg',step=1.9,cam=(-4.5,3.2,-6),look=(.2,-.3,0),lens=38)
    else:turn(-PI/2);preview(['roll','fins','conn','gauge','eject'],'/tmp/g1.jpg',step=2.3,cam=(0,4.2,6.2),look=(0,.2,0),lens=36)
  if 'w' in A:vk.save(list(S),os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../js/gearpack.js'),'GEARPACK',ground=False,dist=.8)
