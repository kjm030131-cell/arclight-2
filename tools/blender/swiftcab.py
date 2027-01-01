# swiftcab.py : what only the SWIFT has round its pilot. Drawn ten times life size so the mills have something to hold; the game sets it down at a tenth
# -> js/mech/swift/cabpack.js    usage: swiftcab.py p | w
# eye at the origin, ahead is -z, 10 units = 1 m
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import mech;from mech import *
def bar(n,m,P,w,h,up=lambda p:V((0,1,0)),b=.05,mir=False,cut=None):
  """a beam of one section carried along a line, mitred at the corners: w across, h outwards from the pilot"""
  P=[V(p) for p in P];F=[]
  for i,p in enumerate(P):
    a=(p-P[i-1]).normalized() if i else None;c=(P[i+1]-p).normalized() if i<len(P)-1 else None;d=((a or c)+(c or a)).normalized();o=up(p);o=(o-d*o.dot(d)).normalized();s=d.cross(o).normalized();F.append([p+s*x*w/2+o*y*h/2 for x,y in((-1,-.55),(-.62,-1),(.62,-1),(1,-.55),(1,.6),(.7,1),(-.7,1),(-1,.6))])
  for A,B in zip(F,F[1:]):solid(n,m,A+B,b,mir=mir,seg=1)
from surf import *
from swiftmech import turn,boltring,gear,bearing,damper,loom,sink,valves,spring
mech.bell=None
def sweep(n,m,P,prof,up,sub=6,mir=False,soft=38,tw=1):
  """one profile [(across, outward)] carried along a smooth line: no segments to be seen"""
  P=[V(p) for p in P];Q=[]
  for i in range(len(P)-1):
    a,b,c,d=[P[max(0,min(len(P)-1,i+j))] for j in(-1,0,1,2)]
    for s in range(sub):t=s/sub;Q.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
  Q.append(P[-1])
  for g in((1,-1) if mir else(1,)):
    bm=new();R=[]
    for i,p in enumerate(Q):
      d=(Q[min(i+1,len(Q)-1)]-Q[max(i-1,0)]).normalized();o=up(p);o=(o-d*o.dot(d)).normalized();s=d.cross(o);f=tw(i/(len(Q)-1)) if callable(tw) else tw;R.append([bm.verts.new(p+s*x*f+o*y*f) for x,y in prof])
    k=len(prof)
    for A,B in zip(R,R[1:]):[bm.faces.new((A[j],A[(j+1)%k],B[(j+1)%k],B[j])) for j in range(k)]
    bm.faces.new(R[0]);bm.faces.new(R[-1]);paint(bm,m)
    if g<0:bmesh.ops.transform(bm,matrix=Matrix.Scale(-1,4,(1,0,0)),verts=bm.verts)
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces);emit(n,bm,soft)
def rnd_(w,h,r=.35,k=4): # a box with round corners, seen along the sweep
  o=[];r=min(w,h)*r
  for cx,cy,a0 in((w/2-r,h/2-r,0),(-w/2+r,h/2-r,90),(-w/2+r,-h/2+r,180),(w/2-r,-h/2+r,270)):o+=[(cx+r*math.cos(math.radians(a0+90*i/k)),cy+r*math.sin(math.radians(a0+90*i/k))) for i in range(k+1)]
  return o
off=lambda L,x,y:[(a+x,b+y) for a,b in L]
def bow(): # the canopy arch: it runs forward over the pilot when the machine folds into an aircraft
  n='bow';out=lambda p:V((p.x,p.y+1.5,0)).normalized()
  H=[(11.3,-5.6,0),(11.95,-2.0,.15),(11.55,2.2,.45),(9.9,6.2,.95),(6.9,9.35,1.45),(3.4,11.0,1.75),(0,11.5,1.85)];F=H+[(-x,y,z) for x,y,z in H[-2::-1]]
  sweep(n,'D',F,rnd_(.62,.50),out,5) # the load-bearing hoop
  sweep(n,'A',F,off(rnd_(.86,.20,.45),0,.34),out,5) # the shell outside it
  sweep(n,'K',F,off(rnd_(.50,.26,.5),0,-.34),out,5) # the pad on the side of the head
  for x in(-.36,.36):sweep(n,'I',F,off(rnd_(.07,.34,.4,2),x,-.02),out,5) # flanges
  sweep(n,'T',F,off(rnd_(.055,.055,.5,2),.0,-.475),out,5) # the seam down the middle of the pad
  for x,c in((-.20,'H'),(-.12,'Y'),(.20,'H')):sweep(n,c,F,off(rnd_(.06,.06,.5,2),x,.47),out,5)
  C=[];m=6
  for i in range(len(F)-1):
    for t in(.25,.75):C.append(V(F[i]).lerp(V(F[i+1]),t))
  for i,p in enumerate(C): # cable clips and the screws of the flange
    o=out(p);d=V((-o.y,o.x,0));q=Matrix((d,o,V((0,0,1)))).transposed().to_euler()
    if i%3==1:box(n,'I',(.10,.07,.62),tuple(p+o*.50),tuple(q),.01)
    for z in(-.39,.39):turn(n,'TTK',[(.05,0),(.05,.03),(.03,.032),(.025,.015)],p+V((0,0,z))-o*.02,(0,0,1 if z>0 else -1),10)
  for s in(1,-1): # the trolley it runs on, with its rollers and its latch
    b=V((s*11.3,-5.6,0));solid(n,'I',[(b.x+x,b.y+y,b.z+z) for x in(-.34,.34) for y,z in((.7,-.45),(.7,.45),(-.5,-1.1),(-.5,1.1),(-.9,-1.1),(-.9,1.1))],.08)
    for z in(-.75,.75):bearing(n,(b.x-s*.36,b.y-.55,z),(-s,0,0),.30,.12,10)
    damper(n,(b.x-s*.30,b.y+.1,-.9),(b.x-s*.42,b.y+2.2,-.15),.11,turns=8);boltring(n,(b.x-s*.35,b.y+.2,0),(-s,0,0),.20,6,.04)
  # the latch at the crown: hook, its motor, a mirror each side
  solid(n,'D',[(s*x,y,z) for s in(1,-1) for x,y,z in((1.25,10.95,1.45),(1.15,11.9,1.55),(.95,10.75,2.35),(.85,11.75,2.45))],.10);solid(n,'B',[(s*x,y,z) for s in(1,-1) for x,y,z in((.70,11.75,1.60),(.55,11.98,1.70),(.55,11.90,2.35),(.70,11.65,2.45))],.05)
  lath(n,'IITTKK',[(.20,0),(.26,.03),(.26,.16),(.18,.18),(.15,.08),(0,.06)],(0,11.25,2.38),'z',24);boltring(n,(0,11.25,2.45),(0,0,1),.34,6,.035);solid(n,'T',[(x,y,z) for x in(-.12,.12) for y,z in((11.75,2.3),(11.55,2.9),(11.35,2.95),(11.30,2.75),(11.48,2.3))],.03)
  for s in(1,-1):rod(n,(s*1.1,11.1,1.9),(s*2.7,10.75,2.3),.06);solid(n,'D',[(s*x,y,z) for x,y in((2.5,10.35),(4.1,10.0),(4.3,10.55),(2.7,11.0)) for z in(2.25,2.42)],.05);solid(n,'G',[(s*x,y,2.43) for x,y in((2.62,10.45),(4.0,10.12),(4.16,10.5),(2.78,10.88))]+[(s*3.3,10.5,2.45)],.0)
def sill(): # one wall of the boat the pilot sits in: a drawn shell, a padded coaming, a rail, breakers, oxygen and coolant lines
  n='sill';L=[(7.75,0,-14.0),(9.7,0,-10.4),(10.75,0,-6),(11.1,0,-1),(11.05,0,4),(10.2,0,9)];at=lambda dx,y:[(x+dx,y,z) for x,_,z in L];up=lambda p:V((0,1,0))
  sweep(n,'D',at(.55,-6.9),[(-.30,1.35),(.25,1.30),(.42,.9),(.50,-.9),(.30,-1.6),(-.70,-1.75),(-.62,-1.45),(-.22,-1.1),(-.14,.1),(-.34,.7)],up,7) # the wall, folded in at the foot
  sweep(n,'K',at(.42,-5.35),rnd_(.98,.50,.49,6),up,7);[sweep(n,'H',at(.42+x,-5.08),off(rnd_(.045,.04,.5,2),0,0),up,7) for x in(-.22,.22)] # the pad an elbow rests on, two lines of stitching
  sweep(n,'A',at(.18,-5.80),rnd_(.34,.22,.4),up,7);sweep(n,'B',at(.10,-6.02),rnd_(.20,.07,.45),up,7)
  for i,(z,x) in enumerate(((-12.1,8.85),(-8.2,10.28),(-3.5,10.96),(1.5,11.1),(6.4,10.7))): # rail posts turned from bar
    turn(n,'IITTII',[(.20,-.05),(.22,0),(.10,.06),(.09,.50),(.16,.54),(.16,.72)],(x-.15,-5.08,z),(-.25,1,0),16)
  sweep(n,'T',[(x-.33,-4.45,z) for x,_,z in L[:]],rnd_(.20,.20,.5,5),up,7)
  # panels let into the wall, each with a frame, screws and something in it
  def wall(t): # a point on the wall, the way along it and the way inward
    i=min(len(L)-2,int(t*(len(L)-1)));f=t*(len(L)-1)-i;a=V(L[i]);b=V(L[i+1]);d=(b-a).normalized();return a.lerp(b,f)+V((.18,0,0)),d,V((-abs(d.z),0,d.x*(1 if d.z>0 else -1))).normalized()
  for t,w,h,kind in((.17,2.3,1.0,'vent'),(.36,2.2,1.0,'brk'),(.55,2.6,1.0,'valve'),(.74,2.2,1.0,'vent'),(.90,1.7,1.0,'box')):
    p,d,i_=wall(t);p.y=-7.05;M=Matrix((d,V((0,1,0)),i_)).transposed();q=tuple(M.to_euler());W=lambda x,y,z:tuple(p+M@V((x,y,z)))
    box(n,'I',(w,h,.14),W(0,0,.05),q,.05);box(n,'K',(w-.16,h-.16,.08),W(0,0,.11),q,.02);[turn(n,'TTK',[(.055,0),(.055,.03),(.035,.032),(.03,.012)],W(x*(w/2-.10),y*(h/2-.10),.13),i_,10) for x in(1,-1) for y in(1,-1)]
    if kind=='vent':[box(n,'D',(w-.34,.05,.16),W(0,-.30+.12*e,.17),tuple((M@Matrix.Rotation(.6,3,'X')).to_euler()),.01) for e in range(6)]
    if kind=='brk':
      for e in range(7):
        x=-.84+e*.28;turn(n,'IITT',[(.085,0),(.085,.05),(.055,.06),(.05,.10)],W(x,.12,.14),i_,12);turn(n,'TTT',[(.03,0),(.035,.20),(.05,.26),(0,.29)],W(x,.12,.20),tuple(i_+V((0,.5 if e%3 else -.6,0))),10);box(n,'A' if e%3 else 'R',(.20,.10,.02),W(x,-.20,.155),q,.008)
      tube(n,'T',[W(-1.02,-.02,.14),W(-1.02,-.02,.40),W(-.9,-.02,.44),W(.9,-.02,.44),W(1.02,-.02,.40),W(1.02,-.02,.14)],.035,8,3) # the guard bar
    if kind=='valve':
      for e in(-.75,0,.75):
        turn(n,'IITTOOK',[(.26,0),(.28,.04),(.28,.12),(.22,.14),(.22,.20),(.16,.22),(0,.22)],W(e,.02,.13),i_,26);c=W(e,.02,.42);turn(n,'DID',[(.17,-.03),(.20,0),(.17,.03)],c,i_,22);turn(n,'TT',[(.03,-.24),(.03,.02)],c,i_,8);[box(n,'I',(.34,.05,.04),c,tuple((M@Matrix.Rotation(a,3,'Z')).to_euler()),.01) for a in(.3,1.35,2.4)]
    if kind=='box':box(n,'D',(w-.5,h-.4,.34),W(0,0,.24),q,.06);[turn(n,'TOOD',[(.08,0),(.11,.02),(.11,.16),(.08,.22)],W(-.35+.35*e,-.30,.28),tuple(i_*.4+V((0,-1,0))),12) for e in range(3)]
  # lines along the foot, in clamps
  for y,x,r,c in((-8.15,-.38,.15,'H'),(-8.42,-.50,.10,'T'),(-8.60,-.62,.07,'Y'),(-8.60,-.44,.07,'E')):sweep(n,c,at(x+.5,y),rnd_(2*r,2*r,.5,3),up,6)
  for t in(.10,.28,.46,.64,.82):p,d,i_=wall(t);p.y=-8.35;M=Matrix((d,V((0,1,0)),i_)).transposed();box(n,'I',(.18,.72,.34),tuple(p+i_*.02),tuple(M.to_euler()),.04);[turn(n,'TTK',[(.05,0),(.05,.03),(.03,.03),(.02,.01)],p+i_*.20+V((0,e,0)),i_,8) for e in(-.26,.26)]
def quad(): # the change-over lever stands in its own gate between the knees: a milled casting, a gate plate with two slots, gears you can see
  n='quad';G=lambda w,y0,y1:[(w*.80,y1,2.2),(w,y1-.30,3),(w*.94,y0,2.5),(-w*.94,y0,2.5),(-w,y1-.30,3),(-w*.80,y1,2.2)]
  slot=[[(s*.42+q*.10,y,z) for q in(1,-1) for y in(-.1,2) for z in(-.98,.84)] for s in(1,-1)]
  skin(n,'D',[(-1.75,G(.86,-.85,.30)),(-1.2,G(1.10,-.95,.54)),(.6,G(1.14,-.95,.62)),(1.35,G(1.02,-.95,.50)),(1.7,G(.80,-.85,.22))],ax='z',ku=5,kv=4,hole=slot);skin(n,'C',[(-1.30,G(1.12,-.55,.20)),(0,G(1.20,-.60,.26)),(1.2,G(1.10,-.55,.20))],[((0,.02,0),(0,1,0))],ax='z',ku=4,kv=4,grow=.01)
  solid(n,'I',[(s*x,y,z) for s in(1,-1) for x,z in((.80,-1.12),(.86,-.95),(.86,.85),(.78,1.02)) for y in(.56,.665)],.02,hole=slot,core=0);[tube(n,'T',[(s*.42+q*.13,.67,-1.02),(s*.42+q*.13,.67,.88)],.018,6,1) for s in(1,-1) for q in(1,-1)]
  for s in(1,-1):
    for i in range(13):box(n,'A' if i%3==0 else 'T',(.13 if i%3==0 else .07,.012,.018),(s*.70,.668,-.92+i*.145),None,.0)
    gear(n,(s*1.17,-.18,-.05),(s,0,0),.46,.07,32,'O',.55);gear(n,(s*1.17,-.18,.58),(s,0,0),.20,.07,14,'T',.3);bearing(n,(s*1.20,-.18,-.05),(s,0,0),.22,.09,10);boltring(n,(s*1.20,-.18,-.05),(s,0,0),.32,6,.03);damper(n,(s*.90,-.75,-1.45),(s*1.02,-.10,-.75),.09,turns=7)
    loom(n,[(s*.55,-.55,1.55),(s*.72,-.85,1.95),(s*.66,-1.35,2.35),(s*.42,-1.9,2.5)],4,.045,(s,0,0),'HYHE',clamps=2)
  box(n,'K',(.16,.02,1.5),(0,.672,-.05),None,.01);bolts(n,[(s*x,.67,z) for s in(1,-1) for x,z in((.10,-1.02),(.10,.90))],.045,(0,1,0));boltring(n,(0,-.25,1.66),(0,0,1),.34,8,.04);turn(n,'IITTKG',[(.20,0),(.24,.03),(.24,.10),(.17,.12),(.14,.05),(0,.06)],(0,-.25,1.60),(0,.1,1),22)
  n='lever' # turns about the x axis at its foot
  for s in(1,-1):
    solid(n,'I',[(s*.42+q*.065,y,z) for q in(1,-1) for y,z in((-.15,-.20),(-.15,.20),(1.2,-.15),(1.2,.11),(2.25,-.09),(2.25,.09))],.025,hole=[[(s*.42+x,y,z) for x in(-.3,.3) for y,z in((a,-.055),(a,.055),(a+.34,-.045),(a+.34,.045))] for a in(.55,1.05,1.55)],core=0);turn(n,'TTK',[(.14,-.09),(.14,.09),(.08,.10)],(s*.42,0,0),(s,0,0),20);turn(n,'IITI',[(.12,-.10),(.19,-.07),(.19,.07),(.12,.10)],(s*.42,2.42,0),(1,0,0),22)
  rod(n,(0,.25,-.05),(0,2.0,-.02),.06);tube(n,'T',[(-.42,1.02,-.02),(.42,1.02,-.02)],.05,10,1)
  P=[(.17,-1.20),(.225,-1.17),(.235,-1.02),(.20,-.98),(.20,-.94)];M='IIDT' # the grip: waisted for two fingers each side, ribbed rubber between turned collars
  for i in range(41):x=-.92+i*.046;w=.215+.030*math.cos(x*5.2)+.012*abs(math.cos(x*2));P.append((w-(.014 if i%2 else 0),x));M+='K'
  P+=[(.20,.94),(.20,.98),(.235,1.02),(.225,1.17),(.17,1.20)];M+='TDIII';lath(n,M,P,(0,2.42,0),'x',30)
  turn(n,'IRRR',[(.15,0),(.13,.02),(.12,.09),(0,.11)],(1.20,2.42,0),(1,0,0),20);solid(n,'D',[(s*x,y,z) for s in(1,-1) for x,y,z in((.30,2.62,-.14),(.30,2.30,-.30),(.22,2.66,-.20),(.22,2.36,-.38))],.04);solid(n,'R',[(s*x,y,z) for s in(1,-1) for x,y,z in((.18,2.60,-.22),(.18,2.42,-.34),(.14,2.62,-.27),(.14,2.44,-.39))],.02)
def gauge(): # the frame of the flight-shape repeater: a five-sided glass in a milled bezel, on a short arm
  n='gauge';R=[(1.35,1.30),(1.75,.95),(1.90,-.60),(1.20,-1.25),(-1.20,-1.25),(-1.90,-.60),(-1.75,.95),(-1.35,1.30)];sh=lambda k,z,w=1.3:(z,[(x*k,y*k,w*3) for x,y in R])
  skin(n,'D',[sh(.66,-.62),sh(.90,-.50),sh(1.02,-.30),sh(1.03,-.09)],ax='z',ku=3,kv=4)
  hole=[(x*.925,y*.905,z) for x,y in R for z in(-1,1)];[solid(n,'I',[(x*k,y*k,z) for x,y in(a,b) for k,z in((1.06,-.10),(1.07,-.02),(1.02,.055),(.97,-.10),(.97,.04))],.02) for a,b in zip(R,R[1:]+R[:1])];[solid(n,'K',[(x*k,y*k2,z) for x,y in(a,b) for k,k2 in((.99,.99),(.925,.905)) for z in(-.02,.085)],.01) for a,b in zip(R,R[1:]+R[:1])]
  for a,b in zip(R,R[1:]+R[:1]):p=V((*a,0)).lerp(V((*b,0)),.5);turn(n,'TTK',[(.05,0),(.05,.025),(.032,.027),(.02,.01)],(p.x*1.005,p.y*1.005,.055),(0,0,1),10)
  for i in range(5):turn(n,'DITK',[(.11,0),(.115,.02),(.105,.10),(.07,.11)],(-.70+i*.35,-1.17,.06),(0,-.1,1),16)
  sink(n,(0,.25,-.66),(1.7,1.0,.22),12,'x');turn(n,'TOOD',[(.10,0),(.13,.03),(.13,.20),(.09,.28)],(.62,-.62,-.52),(0,-.7,-1),12)
  for s in(1,-1):rod(n,(s*.50,-2.3,-.62),(s*.50,-.45,-.52),.08);turn(n,'ITTI',[(.10,-.10),(.16,-.08),(.16,.08),(.10,.10)],(s*.50,-.45,-.52),(1,0,0),16)
  solid(n,'I',[(s*x,y,z) for s in(1,-1) for x,y,z in((.26,-.3,-.62),(.20,-2.3,-.86),(.26,-.3,-.46),(.20,-2.3,-.60))],.05);hose(n,[(.62,-.72,-.78),(.72,-1.2,-1.0),(.5,-1.8,-.95),(.3,-2.3,-.8)],.06)
if __name__=='__main__':
  PIVOT.clear()
  for f in(bow,sill,quad,gauge):f()
  print({n:len(L) for n,L in N.items()},sum(len(L) for L in N.values()))
  if sys.argv[1]=='w':save(bake(40),os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../js/mech/swift/cabpack.js'),'SWIFTCAB',{})
  else:
    import swift as W;W.HU.clear();W.HU.update(bow=(0,0,-12,0,0,0),sill=(0,0,0,0,0,0),quad=(0,-5.2,-4.6,0,0,0),lever=(0,-4.9,-4.7,-.5,0,0),gauge=(0,-4.2,-8,-.5,0,0))
    W.look('human','/tmp/w/k',[((0,0,3.5),(0,-3,-10)),((-9,0,6),(8,-4,-4))],(1100,650),24,None,16)
