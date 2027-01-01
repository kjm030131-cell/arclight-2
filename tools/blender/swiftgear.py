# swiftgear.py : the SWIFT's undercarriage. One leg, built up of its own pieces and used four times: trunnion and barrel, sliding rod with its fork, two scissor links, a twin wheel, a bay door.
# The leg hangs down -y from its trunnion; the game folds it, lets the rod run out and lets the wheels turn
from surf import *
from swiftmech import *
def gear_():
  n='gear';turn(n,'IITTIIDTTDIITTII',[(.06,-.34),(.13,-.33),(.13,-.24),(.10,-.23),(.10,-.16),(.17,-.15),(.17,-.06),(.145,-.05),(.145,.05),(.17,.06),(.17,.15),(.10,.16),(.10,.23),(.13,.24),(.13,.33),(.06,.34)],(0,0,0),(1,0,0),22)
  turn(n,'IIDDIITTIIDDIITTIK',[(.11,0),(.17,.05),(.17,.20),(.14,.23),(.14,.36),(.175,.38),(.175,.46),(.15,.48),(.15,.60),(.18,.62),(.18,.68),(.145,.71),(.145,.92),(.19,.95),(.19,1.10),(.175,1.15),(.115,1.17),(.105,1.10)],(0,0,0),(0,-1,0),24)
  boltring(n,(0,-1.13,0),(0,-1,0),.150,8,.020)
  for s in(1,-1): # side stays, lugs for the brace, lines down to the brakes
    rod(n,(s*.29,-.02,0),(s*.16,-.64,0),.045);solid(n,'I',[(s*x,y,z) for x in(.02,.07) for y,z in((-.34,-.12),(-.54,-.12),(-.40,-.28),(-.50,-.28))],.015);solid(n,'I',[(s*x,y,z) for x in(.10,.14) for y,z in((-.96,.10),(-1.13,.10),(-1.07,.27),(-.99,.27))],.01)
    tube(n,'HY'[s<0],[(s*.12,-.08,.14),(s*.11,-.3,.19),(s*.12,-.66,.20),(s*.13,-.94,.21)],.018,6,4)
  for y in(-.28,-.56,-.84):box(n,'I',(.33,.05,.06),(0,y,.19),None,.01)
  damper(n,(0,-.14,.18),(0,-.66,.16),.06,turns=5);motor(n,(.0,-.10,-.19),(0,-.32,-.17),.07);valves(n,(0,-.78,-.17),(.14,.24,.08),(0,0,-1),3)
  n='gear.rod' # starts at the lower lip of the barrel when it is run out
  turn(n,'TTTIIOIID',[(.100,.80),(.100,0),(.100,-.43),(.15,-.44),(.15,-.58),(.13,-.60),(.13,-.67),(.15,-.69),(.15,-.80),(.06,-.88)],(0,0,0),(0,1,0),22) # the ground end
  turn(n,'IITTII',[(.05,-.36),(.085,-.35),(.085,-.12),(.085,.12),(.085,.35),(.05,.36)],(0,-.95,0),(1,0,0),16);solid(n,'I',[(x,y,z) for x,y in((-.085,-.72),(.085,-.72),(.07,-1.01),(-.07,-1.01)) for z in(-.13,.13)],.03)
  solid(n,'I',[(s*x,y,z) for s in(1,-1) for x in(.03,.10) for y,z in((-.52,.08),(-.71,.08),(-.65,.28),(-.57,.28))],.012);[tube(n,'H',[(s*.12,-.47,.15),(s*.15,-.67,.16),(s*.12,-.88,.10)],.018,6,3) for s in(1,-1)];turn(n,'IITGG',[(.05,0),(.085,.03),(.085,.10),(.07,.11),(0,.125)],(0,-.42,-.13),(0,-.25,-1),16)
  for n,z in(('gear.la',-1),('gear.lb',1)): # scissor links: from their own pin, along -y or +y
    e=z;turn(n,'ITTI',[(.02,-.13),(.045,-.12),(.045,.12),(.02,.13)],(0,0,0),(1,0,0),12);solid(n,'I',[(s*x,e*y,w) for s in(1,-1) for x,y in((.11,.02),(.06,.40)) for w in(-.022,.022)],.01,hole=[[(s*x,e*y,w) for s in(1,-1) for x,y in((.065,.10),(.03,.30)) for w in(-1,1)]]);turn(n,'ITTI',[(.01,-.07),(.032,-.065),(.032,.065),(.01,.07)],(0,e*.40,0),(1,0,0),12)
  n='gear.wheel' # two tyres with a tread, milled rims, discs between
  for s in(1,-1):
    c=(s*.20,0,0);turn(n,'KKKKKKKKKKK',[(.19,-.085),(.25,-.095),(.285,-.07),(.305,-.045),(.305,-.030),(.296,-.026),(.296,-.014),(.305,-.010),(.305,.010),(.296,.014),(.296,.026),(.305,.030),(.305,.045),(.285,.07),(.25,.095),(.19,.085)],c,(s,0,0),36)
    turn(n,'TTIIITTK',[(.19,.085),(.20,.07),(.175,.05),(.16,.01),(.10,.015),(.085,.05),(.05,.06),(0,.06)],c,(s,0,0),30);turn(n,'IID',[(.19,-.085),(.17,-.06),(.06,-.06),(.05,-.1)],c,(s,0,0),24);boltring(n,(c[0]+s*.02,0,0),(s,0,0),.13,10,.014)
    for i in range(10):a=2*PI*i/10;solid(n,'I',[(c[0]+s*x,math.cos(a+d)*r,math.sin(a+d)*r) for x in(.012,.045) for d,r in((-.10,.10),(.10,.10),(-.05,.18),(.05,.18))],.004)
    turn(n,'TTTT',[(.06,-.012),(.15,-.012),(.15,.012),(.06,.012)],(s*.085,0,0),(1,0,0),26)
  n='gear.door' # hinged along one long edge (x 0), shut it lies flat; white outside, ribbed inside
  solid(n,'A',[(x,y,z) for x,y0 in((.0,0),(.25,-.03)) for y in(y0,y0-.035) for z in(-1.05,1.05)]+[(.10,-.055,-1.1),(.10,-.055,1.1)],.012)
  for z in(-.8,-.4,0,.4,.8):box(n,'D',(.20,.05,.05),(.12,.02,z),None,.01)
  for z in(-.7,.7):turn(n,'III',[(.03,-.08),(.045,-.07),(.045,.07),(.03,.08)],(0,.02,z),(0,0,1),10)
def gear_all():gear_()
gear_.__name__='gear'
ALL=(gear_,)
