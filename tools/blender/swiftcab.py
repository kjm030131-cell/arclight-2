# swiftcab.py : what only the SWIFT has round its pilot. Drawn ten times life size so the mills have something to hold; the game sets it down at a tenth
# -> js/swiftcabpack.js    usage: swiftcab.py p | w
# eye at the origin, ahead is -z, 10 units = 1 m
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import mech;from mech import *
def bar(n,m,P,w,h,up=lambda p:V((0,1,0)),b=.05,mir=False,cut=None):
  """a beam of one section carried along a line, mitred at the corners: w across, h outwards from the pilot"""
  P=[V(p) for p in P];F=[]
  for i,p in enumerate(P):
    a=(p-P[i-1]).normalized() if i else None;c=(P[i+1]-p).normalized() if i<len(P)-1 else None;d=((a or c)+(c or a)).normalized();o=up(p);o=(o-d*o.dot(d)).normalized();s=d.cross(o).normalized();F.append([p+s*x*w/2+o*y*h/2 for x,y in((-1,-.55),(-.62,-1),(.62,-1),(1,-.55),(1,.6),(.7,1),(-.7,1),(-1,.6))])
  for A,B in zip(F,F[1:]):solid(n,m,A+B,b,mir=mir,seg=1)
def bow(): # the canopy arch: it runs forward over the pilot when the machine folds into an aircraft
  n='bow';out=lambda p:V((p.x,p.y+1.5,0)).normalized()
  P=[(11.3,-5.6,0),(11.9,-1.6,.15),(11.5,2.6,.5),(9.6,6.9,1.0),(6.0,9.9,1.5),(2.2,11.2,1.8)]
  bar(n,'B',P,.62,.85,out,.07,True);bar(n,'B',[(2.2,11.2,1.8),(-2.2,11.2,1.8)],.62,.85,out,.07)
  Q=[(V(p)-out(V(p))*.42) for p in P];bar(n,'S',[tuple(q) for q in Q],.20,.10,out,.015,True) # a gold line on the edge the pilot sees
  for i in(0,1,2,3): # pads, clamps, and the lights let into it
    a=V(P[i]);b=V(P[i+1]);o=out((a+b)/2);c=a.lerp(b,.5);d=(b-a).normalized();l=(b-a).length
    solid(n,'A',[tuple(c+d*x*l*.30+V((0,0,1))*(z)+o*y) for x in(-1,1) for z,y in((.30,.38),(.46,.30),(.46,-.30),(.30,-.40),(.16,.38),(.16,-.40))],.03,mir=True,ins=[((0,0,1),.09,.03,'C')])
    if i<3:lamp(n,tuple(c-d*l*.22+V((0,0,.47))),tuple(c+d*l*.22+V((0,0,.47))),.07,(0,0,1),True)
    solid(n,'D',[tuple(a+d*x*.34+V((0,0,1))*z+o*y) for x in(-1,1) for z in(-.42,.50) for y in(-.52,.50)],.04,mir=True);bolts(n,[tuple(a+V((0,0,.51))+d*x*.2+o*y) for x in(-1,1) for y in(-.25,.25)],.06,(0,0,1),True)
  solid(n,'A',[(s*x,y,z) for s in(1,-1) for x,y,z in((1.5,10.6,1.3),(1.5,11.9,1.5),(1.1,10.35,2.4),(1.1,11.8,2.6),(1.5,10.7,1.9),(1.7,11.3,2.0))],.06,[((0,0,1.95),(0,.1,1),.05)],'BA');lamp(n,(-.7,10.33,1.9),(.7,10.33,1.9),.14,(0,-1,0)) # the latch at the crown
def sill(): # one wall of the boat the pilot sits in: armour, rail, switches, oxygen and coolant lines
  n='sill';S=[(-13.5,8.1),(-9,10.3),(-3,11.2),(4,11.2),(9,10.2)] # (z,x)
  for (z0,x0),(z1,x1),m in zip(S,S[1:],'BABA'):
    g=.06;solid(n,m,[(x+dx,y,z) for z,x in((z0+g,x0),(z1-g,x1)) for dx,y in((.0,-5.2),(.9,-5.0),(-.35,-5.75),(-.25,-7.4),(.9,-7.6),(.55,-8.6),(1.5,-8.5))],.08,ins=[((-1,0,.1),.34,.10,'C' if m=='A' else None)])
    bar(n,'S',[(x0+.10,-5.12,z0+g),(x1+.10,-5.12,z1-g)],.16,.12,b=.02)
    d=(V((x1,0,z1))-V((x0,0,z0))).normalized();i=V((-d.z,0,d.x))*(1 if -d.z<0 else -1)
    A=V((x0,-6.55,z0)).lerp(V((x1,-6.55,z1)),.2);B=V((x0,-6.55,z0)).lerp(V((x1,-6.55,z1)),.8);lamp(n,tuple(A+i*.30),tuple(B+i*.30),.11,tuple(i)) if m=='B' else None
    bolts(n,[tuple(V((x0,-5.95,z0)).lerp(V((x1,-5.95,z1)),t)+i*.36) for t in(.08,.92)],.10,tuple(i))
  bar(n,'I',[(7.55,-5.3,-13.0),(9.75,-4.75,-9),(10.55,-4.6,-3),(10.55,-4.6,4),(9.7,-4.75,8.6)],.26,.26,b=.03) # the hand rail
  for z,x in((-11,8.65),(-6,10.15),(.5,10.55),(6.3,10.15)):solid(n,'D',[(x+a,y,z+c) for a,y in((-.15,-4.75),(.15,-4.75),(.55,-5.4),(-.05,-5.4)) for c in(-.16,.16)],.03)
  box(n,'D',(.5,1.25,3.3),(10.72,-6.55,-1.1),b=.07);box(n,'I',(.14,1.02,3.05),(10.46,-6.55,-1.1),b=.03) # breaker panel with guarded switches
  for i in range(6):
    z=-2.3+i*.48;cyl(n,'T',.10,.10,(10.36,-6.30,z),'x',14);lath(n,'TTT',[(.045,0),(.05,.34),(.075,.40),(0,.44)],(10.34,-6.30,z),'x',10,rot=(0,-PI/2-.35*(1 if i%3 else -1),0));box(n,'L' if i in(0,1,4) else 'K',(.03,.09,.20),(10.385,-6.02,z),b=.008)
    solid(n,'R' if i in(2,5) else 'D',[(x,y,z+c) for c in(-.15,.15) for x,y in((10.40,-6.75),(10.12,-6.72),(10.10,-6.98),(10.40,-7.0))],.02)
  hose(n,[(10.35,-7.9,-12),(10.55,-7.75,-8),(10.6,-8.0,-3),(10.6,-7.8,3),(10.2,-7.95,8)],.17);tube(n,'S',[(10.15,-8.25,-11.5),(10.35,-8.1,-8),(10.4,-8.35,-3),(10.4,-8.15,3),(10.0,-8.3,8)],.085)
def quad(): # the change-over lever stands in its own slotted block between the knees
  n='quad';solid(n,'B',[(s*x,y,z) for s in(1,-1) for x,y,z in((1.25,.0,-1.6),(1.25,.0,1.5),(1.0,.55,-1.35),(1.0,.62,1.15),(1.15,-.9,-1.5),(1.1,-.9,1.4))],.07,ins=[((1,0,0),.16,.06,'C'),((-1,0,0),.16,.06,'C')]);solid(n,'A',[(s*x,y,z) for s in(1,-1) for x,y,z in((.86,.56,-1.15),(.86,.62,.98),(.78,.70,-1.05),(.78,.76,.88))],.03,hole=[[(s*a+q*.10,y,z) for q in(1,-1) for y in(-1,2) for z in(-.95,.80)] for s,a in((1,.42),(-1,.42))],core=0)
  for s in(1,-1):
    for i in range(7):box(n,'S' if i in(0,6) else 'K',(.16,.03,.035),(s*.68,.66+.012*i,-.90+i*.27),b=.006)
  box(n,'K',(.9,.3,1.9),(0,.28,-.08),b=.02);lamp(n,(0,.68,-.92),(0,.755,.75),.06,(0,1,-.04));bolts(n,[(s*.80,.63,z) for s in(1,-1) for z in(-1.05,.88)],.06,(0,1,0));hose(n,[(.8,-.6,1.3),(1.0,-.9,1.9),(.7,-1.5,2.4)],.12);hose(n,[(-.8,-.6,1.3),(-1.0,-.9,1.9),(-.7,-1.5,2.4)],.12)
  n='lever' # turns about the x axis at its foot
  for s in(1,-1):solid(n,'I',[(s*.42+q*.07,y,z) for q in(1,-1) for y,z in((-.1,-.16),(-.1,.16),(2.3,-.10),(2.3,.10))],.02);box(n,'T',(.16,.10,.30),(s*.42,1.05,0),b=.02)
  lath(n,'DDTTSSDDDDSSTT',[(.20,-1.15),(.27,-1.10),(.27,-.98),(.22,-.96),(.22,-.84),(.25,-.82),(.25,-.74),(.23,-.70),(.255,-.35),(.23,0),(.255,.35),(.23,.70),(.25,.74),(.25,.82),(.22,.84)],(0,2.42,0),'x',26);lath(n,'DDD',[(.22,.84),(.27,.98),(.27,1.10),(.20,1.15)],(0,2.42,0),'x',26)
  for i in range(9):lath(n,'D',[(.262,-.02),(.262,.02)],(-.56+i*.14,2.42,0),'x',26) # rings for the glove
  cyl(n,'R',.12,.10,(1.19,2.42,0),'x',18);box(n,'A',(.55,.30,.14),(0,2.42,-.28),b=.04);lamp(n,(-.16,2.42,-.36),(.16,2.42,-.36),.07,(0,0,-1))
def gauge(): # the frame of the flight-shape repeater: a five-sided glass on a short arm
  n='gauge';F=[(1.75,.95),(1.35,1.30),(1.90,-.60),(1.20,-1.25)]
  solid(n,'B',[(s*x,y,z) for s in(1,-1) for x,y in F for z in(-.34,-.04)],.06,ins=[((0,0,-1),.25,.05,'C')]);R=[(1.35,1.30),(1.75,.95),(1.90,-.60),(1.20,-1.25),(-1.20,-1.25),(-1.90,-.60),(-1.75,.95),(-1.35,1.30)]
  for a,b in zip(R,R[1:]+R[:1]):solid(n,'S',[(x*k,y*k2,z) for x,y in(a,b) for k,k2 in((1,1),(.93,.91)) for z in(-.05,.05)],.012)
  solid(n,'A',[(s*x,y,z) for s in(1,-1) for x,y,z in((1.25,1.28,-.30),(1.25,1.28,.16),(1.05,1.46,-.28),(1.05,1.46,.20))],.03,ins=[((0,1,0),.08,.03,'K')]);bolts(n,[(s*1.66,y,.05) for s in(1,-1) for y in(.72,-.38)],.05,(0,0,1))
  for s in(1,-1):rod(n,(s*.55,-2.2,-.5),(s*.55,-.55,-.35),.08)
  solid(n,'D',[(s*x,y,z) for s in(1,-1) for x,y,z in((.35,-.3,-.45),(.35,-2.3,-.75),(.35,-.3,-.25),(.35,-2.3,-.45))],.04)
if __name__=='__main__':
  for f in(bow,sill,quad,gauge):f()
  print({n:len(L) for n,L in N.items()},sum(len(L) for L in N.values()))
  if sys.argv[1]=='w':save(bake(40),os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../js/swiftcabpack.js'),'SWIFTCAB',{})
  else:
    import swift as W;W.HU.clear();W.HU.update(bow=(0,0,-12,0,0,0),sill=(0,0,0,0,0,0),quad=(0,-5.2,-4.6,0,0,0),lever=(0,-4.9,-4.7,-.5,0,0),gauge=(0,-4.2,-8,-.5,0,0))
    W.look('human','/tmp/w/k',[((0,0,3.5),(0,-3,-10)),((-9,0,6),(8,-4,-4))],(1100,650),24,None,16)
