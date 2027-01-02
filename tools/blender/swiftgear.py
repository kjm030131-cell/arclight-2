# swiftgear.py : the SWIFT's undercarriage, three legs like an aircraft's. The nose leg is slim, steers, and runs on two small wheels side by side; a main leg is stout and runs on one
# fat wheel held in a fork. Each leg is built up of its own pieces: trunnion and barrel, sliding rod, two scissor links, wheel, bay door.
# It hangs down -y from its trunnion; the game folds it, lets the rod run out and lets the wheels turn. Lengths are the same for both, js/mech/swift/wheel.js counts on them
from surf import *
from swiftmech import *
def tyre(n,at,s,R,w,rim):
  """a tyre of radius R, half width w: round shoulders, three grooves round the tread, a raised ring on the wall; the rim in it, dished, with ten milled spokes and a hub nut"""
  c=at;T=[(rim-.012,-w*.80)]+[(rim+(R-rim)*a,-w*b) for a,b in((.18,.90),(.24,.985),(.34,.985),(.40,.95),(.60,1.0),(.82,.90),(.95,.68),(1,.50))]
  g=.30*w*.16
  for z in(-.34,0,.34):T+=[(R,w*z-.05*w),(R-.030*R,w*z-.04*w),(R-.030*R,w*z+.04*w),(R,w*z+.05*w)]
  T+=[(r,-z) for r,z in reversed(T[:9])];turn(n,'K'*len(T),T,c,(s,0,0),40)
  turn(n,'TIAAIITTIT',[(rim-.005,w*.82),(rim+.012,w*.80),(rim-.010,w*.70),(rim*.86,w*.42),(rim*.42,w*.50),(rim*.40,w*.74),(rim*.32,w*.78),(rim*.30,w*.95),(rim*.16,w*1.0),(rim*.14,w*.92),(0,w*.92)],c,(s,0,0),32);boltring(n,(c[0]+s*w*.50,c[1],c[2]),(s,0,0),rim*.52,8,rim*.055)
  for i in range(10):a=2*PI*i/10;solid(n,'D',[(c[0]+s*x,c[1]+math.cos(a+d)*r,c[2]+math.sin(a+d)*r) for x,r0,r1 in((w*.44,.62,.84),(w*.50,.64,.82)) for d,r in((-.16,r0*rim),(.16,r0*rim),(-.11,r1*rim),(.11,r1*rim))],0)
  turn(n,'IID',[(rim-.005,-w*.82),(rim*.9,-w*.6),(rim*.4,-w*.6),(rim*.36,-w*.9)],c,(s,0,0),28)
def leg(n0,main):
  n=n0;q=1.22 if main else 1.;r=.145*q # the barrel: a white casting, broad at the trunnion, a steel gland at its lip
  turn(n,'IITTIIDTTDIITTII',[(.06,-.36),(.13,-.35),(.13,-.26),(.10,-.25),(.10,-.18),(.17,-.17),(.17,-.07),(.145,-.06),(.145,.06),(.17,.07),(.17,.17),(.10,.18),(.10,.25),(.13,.26),(.13,.35),(.06,.36)],(0,0,0),(1,0,0),26)
  solid(n,'A',[(s*x,y,z) for s in(1,-1) for x,y,z in((.235,.05,-.09),(.235,.05,.09),(.235,-.13,-.11),(.235,-.13,.11),(r+.012,-.44,-r*.62),(r+.012,-.44,r*.62),(r*.62,-.44,-r-.012),(r*.62,-.44,r+.012),(.13,.07,-.12),(.13,.07,.12))],.022,hole=[[(x,y,z) for x in(-.11,.11) for y in(-.19,-.05) for z in(-1,1)]])
  turn(n,'AAAIITTIIDDIITTIK',[(r,.40),(r+.012,.42),(r+.012,.74),(r+.030,.75),(r+.030,.80),(r,.81),(r,.90),(r+.030,.91),(r+.030,.94),(r+.006,.95),(r+.006,1.00),(r+.045,1.01),(r+.045,1.11),(r+.028,1.15),(.115*q,1.17),(.105*q,1.10)],(0,0,0),(0,-1,0),30)
  boltring(n,(0,-1.13,0),(0,-1,0),r+.012,10,.016)
  # the drag brace: two links with an elbow and its lock, from the bay roof to the barrel
  for s in(1,-1):
    x=.085*q;solid(n,'A',[(s*(x+a),y,z) for a in(-.022,.022) for y,z in((-.02,.66),(.05,.70),(-.33,.44),(-.27,.50))],.008);solid(n,'A',[(s*(x-.030+a),y,z) for a in(-.020,.020) for y,z in((-.33,.44),(-.27,.50),(-.66,r+.02),(-.58,r+.02))],.008)
  for p,w in(((0,.02,.68),.16),((0,-.30,.47),.15),((0,-.61,r+.045),.13)):turn(n,'TIIT',[(.022,-w*q),(.045,-w*q+.012),(.045,w*q-.012),(.022,w*q)],p,(1,0,0),16)
  damper(n,(0,-.30,.40),(0,-.02,.20),.045,turns=5)
  solid(n,'I',[(x,y,z) for x in(-.10,.10) for y,z in((-.52,r-.03),(-.70,r-.03),(-.56,r+.07),(-.66,r+.07))],.012)
  for s in(1,-1):
    solid(n,'I',[(s*x,y,z) for x in(.10,.14) for y,z in((-.96,.10*q),(-1.13,.10*q),(-1.07,.29),(-.99,.29))],.01)
    tube(n,'HY'[s<0],[(s*.10,-.06,-.14),(s*.12,-.34,-r-.03),(s*.10,-.70,-r-.035),(s*.09,-.98,-r-.06)],.016,6,4)
  for y in(-.50,-.86):solid(n,'D',[(x,y+e,z) for x in(-.13,.13) for e in(-.018,.018) for z in(-r-.055,-r+.03)],.006)
  n=n0+'.rod';R=.100*q # starts at the lower lip of the barrel when it is run out
  if main: # a crown, and a fork down both sides of the wheel
    turn(n,'TTTIID',[(R,.80),(R,0),(R,-.37),(R+.045,-.38),(R+.045,-.46),(.06,-.47)],(0,0,0),(0,1,0),26)
    solid(n,'I',[(x,y,z) for x,y in((-.25,-.40),(.25,-.40),(.25,-.475),(-.25,-.475),(.14,-.36),(-.14,-.36)) for z in(-.10,.10)],.018)
    for s in(1,-1):solid(n,'I',[(s*x,y,z) for x in(.205,.262) for y,z in((-.40,-.11),(-.40,.11),(-.86,-.075),(-.86,.075),(-1.00,-.05),(-1.00,.05))],.014);turn(n,'IITTD',[(.085,.262),(.085,.285),(.055,.295),(.055,.315),(.03,.32)],(0,-.95,0),(s,0,0),18)
    turn(n,'TT',[(.045,-.26),(.045,.26)],(0,-.95,0),(1,0,0),14)
    turn(n,'DIIDIID',[(.20,-.198),(.235,-.19),(.235,-.165),(.20,-.160)],(0,-.95,0),(1,0,0),26) # the brake disc's caliper ring
  else:
    turn(n,'TTTIIOIID',[(R,.80),(R,0),(R,-.43),(.15,-.44),(.15,-.58),(.13,-.60),(.13,-.67),(.15,-.69),(.15,-.80),(.06,-.88)],(0,0,0),(0,1,0),24)
    turn(n,'IITTII',[(.05,-.36),(.085,-.35),(.085,-.12),(.085,.12),(.085,.35),(.05,.36)],(0,-.95,0),(1,0,0),16);solid(n,'I',[(x,y,z) for x,y in((-.085,-.72),(.085,-.72),(.07,-1.01),(-.07,-1.01)) for z in(-.13,.13)],.03)
    for s in(1,-1):turn(n,'IITTGG',[(.03,-.05),(.075,-.02),(.085,.03),(.085,.07),(.072,.075),(0,.085)],(s*.17,-.50,-.10),(0,-.20,-1),20);rod(n,(s*.10,-.50,-.02),(s*.17,-.50,-.08),.022) # taxi lights
  solid(n,'I',[(s*x,y,z) for s in(1,-1) for x in(.03,.10) for y,z in((-.52 if not main else -.40,.08),(-.71 if not main else -.47,.08),(-.65 if not main else -.64,.28),(-.57,.28))],.012)
  for m,e in(('.la',-1),('.lb',1)): # scissor links: from their own pin, along -y or +y
    n=n0+m;turn(n,'ITTI',[(.02,-.13),(.045,-.12),(.045,.12),(.02,.13)],(0,0,0),(1,0,0),14);solid(n,'A',[(s*x,e*y,w) for s in(1,-1) for x,y in((.11,.02),(.06,.40)) for w in(-.022,.022)],.008,hole=[[(s*x,e*y,w) for s in(1,-1) for x,y in((.065,.10),(.03,.30)) for w in(-1,1)]]);turn(n,'ITTI',[(.01,-.07),(.032,-.065),(.032,.065),(.01,.07)],(0,e*.40,0),(1,0,0),12)
  n=n0+'.wheel'
  if main:[tyre(n,(s*.0,0,0),s,.42,.160,.235) for s in(1,)];tyre_back(n,.235,.160)
  else:[tyre(n,(s*.20,0,0),s,.305,.095,.175) for s in(1,-1)]
  n=n0+'.door' # hinged along one long edge (x 0), shut it lies flat; white outside, ribbed inside
  solid(n,'A',[(x,y,z) for x,y0 in((.0,0),(.25,-.03)) for y in(y0,y0-.035) for z in(-1.05,1.05)]+[(.10,-.055,-1.1),(.10,-.055,1.1)],.012)
  for z in(-.8,-.4,0,.4,.8):box(n,'D',(.20,.05,.05),(.12,.02,z),None,.01)
  for z in(-.7,.7):turn(n,'III',[(.03,-.08),(.045,-.07),(.045,.07),(.03,.08)],(0,.02,z),(0,0,1),10)
def bay(n): # the well the main leg lies in: a dark floor a hand's breadth under the skin, a frame round it
  solid(n,'K',[(x,y,z) for x in(-.27,.27) for y in(.0,.03) for z in(-1.02,1.02)],0)
  for s in(1,-1):solid(n,'D',[(s*x,y,z) for x in(.25,.31) for y in(-.045,.05) for z in(-1.07,1.07)],.012);solid(n,'D',[(x,y,s*z) for x in(-.31,.31) for y in(-.045,.05) for z in(1.01,1.07)],.012)
  for z in(-.66,-.22,.22,.66):solid(n,'I',[(x,y,z+e) for x in(-.26,.26) for y in(-.02,.02) for e in(-.022,.022)],.006)
  tube(n,'H',[(-.20,-.01,-.98),(-.19,-.03,0),(-.20,-.01,.98)],.018,6,4);tube(n,'Y',[(.20,-.01,-.98),(.19,-.03,0),(.20,-.01,.98)],.014,6,4)
def tyre_back(n,rim,w):
  turn(n,'TIAAIIT',[(rim-.005,w*.82),(rim+.012,w*.80),(rim-.010,w*.70),(rim*.80,w*.50),(rim*.42,w*.56),(rim*.40,w*.80),(0,w*.84)],(0,0,0),(-1,0,0),32);boltring(n,(-w*.56,0,0),(-1,0,0),rim*.62,10,rim*.05)
def gear_():leg('gear',False);leg('gearm',True);bay('gearm.bay')
gear_.__name__='gear'
ALL=(gear_,)
