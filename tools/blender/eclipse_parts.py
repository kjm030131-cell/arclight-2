# eclipse_parts.py : read by eclipse.py. Deck height 12.1; the launch track runs from z -134 to -340 on the centre line
DY=12.1
# ---------------- the forward flight deck, with a hole for the lift and a notch where the track ends
part('bow')
OUT=[(42,-108),(42,-318),(37,-346),(25,-364),(15,-364),(13,-347)]
def slab(P,m=6,t=2.2,b=.2,y=DY,mir=False):return prism(m,P,y-t,y,'y',b,mir)
slab([(13.2,-108),(42,-108),(42,-318),(37,-346),(25,-364),(15,-364),(13.2,-348)],mir=True)
slab([(-13,-108),(13,-108),(13,-120.6),(-13,-120.6)]);slab([(-13,-147.4),(13,-147.4),(13,-346.5),(-13,-346.5)],c=None) if 0 else slab([(-13,-147.4),(13,-147.4),(13,-346.5),(-13,-346.5)])
for s in(-1,1):box(2,(1.,1.6,26.8),(s*13.1,DY-.86,-134),b=.1)
# under the deck: a deep keel box with flared sides
def bowsec(z,w,y1,y2,k):return [(-w,DY-2.2,z),(w,DY-2.2,z),(w+.6,y1,z),(w*.80,y1-4,z),(k,y2,z),(-k,y2,z),(-w*.80,y1-4,z),(-w-.6,y1,z)]
loft(3,[bowsec(-347,24,6,1,9),bowsec(-318,38.5,3,-5,14),bowsec(-250,39.5,1.5,-11,18),bowsec(-148,39.8,.4,-16.7,22.3)],.4);loft(3,[bowsec(-120,39.9,.1,-18.4,23.5),bowsec(-108,40,0,-19,24)],.4)
loft(3,[[(14.3,DY-2.2,z),(39.8,DY-2.2,z),(40.4,.3,z),(32,-3.8,z),(22.8,y,z),(14.3,y,z)] for z,y in((-148,-16.7),(-120,-18.4))],.3,True) # beside the lift well
for i,(z0,z1) in enumerate([(-312,-262),(-259,-210),(-207,-160),(-157,-112)]):
  f=lambda z:(z+347)/239;P=lambda z,g:[(41.6+g,DY-3.2),(42.6+g,3.4-3*f(z)),(35+g*.8,-2.2-3.6*f(z)),(33,-1.4-3.4*f(z)),(40,3.6-3*f(z)),(39.4,DY-3.2)]
  loft(0 if i!=1 else 1,[[(x,y,z) for x,y in P(z,g)] for z,g in((z0,1.4),((z0+z1)/2,1.8),(z1,1.4))],.3,True,rings=(.35,1.,.4,(60,1e9)))
  box(7,(.3,.5,z1-z0-4),(44.35,DY-4.2,(z0+z1)/2),b=.05,mir=True)
  windows((44.5,5.2,z0+4),(0,0,z1-z0-8),12,(1,0,0),(1.1,.55),mir=True,p=.6)
loft(0,[[(39.4,DY-3.,-315),(41.8,DY-3.,-315),(42.2,3.,-315),(36,-1.2,-315),(33,-.6,-315)],[(35,DY-3,-344),(38.8,DY-3,-344),(38.8,5,-344),(31,2.4,-344),(28,3,-344)],[(17,DY-3,-363),(25.5,DY-3,-365),(25.5,8,-365),(20,6.4,-364),(17,7.4,-363)]],.3,True)
# belly armour and the machinery between
for z0,z1 in((-300,-246),(-240,-186),(-180,-149)):
  k=lambda z:-5-14*(z+318)/210;loft(1,[[(-15,k(z)-.2,z),(15,k(z)-.2,z),(13,k(z)-2.6,z),(-13,k(z)-2.6,z)] for z in(z0,(z0+z1)/2,z1)],.3,rings=(.4,1.2,.4,(40,1e9)))
plant((-34,-2.5,-300),(16,-6,0),(0,-6,180),(-.4,-1,0),4,30,.5,2.0,(1.5,4.5),mir=True)
# deck furniture: edge gallery, nets, lights sunk in the rim, tie-down rows, hatches, side lifts
for z in range(-312,-112,8):
  box(2,(2.6,.35,7.4),(43.6,DY-1.9,z+4),b=.05,mir=True);beam(2,[(44.8,DY-1.8,z),(44.8,DY-.7,z)],.14,mir=True)
beam(2,[(44.8,DY-.7,-312),(44.8,DY-.7,-112)],.12,mir=True);beam(2,[(44.8,DY-1.25,-312),(44.8,DY-1.25,-112)],.08,mir=True)
for z in range(-340,-112,12):
  x=41 if z>-318 else 41-(-318-z)*.19;box(3,(1.3,.34,2.6),(x,DY+.1,z),b=.1,mir=True);box(11,(.5,.16,1.7),(x,DY+.3,z),b=0,mir=True)
for x in(20,25,30,35):
  for z in range(-310,-116,14):cyl(3,.42,.12,(x,DY+.02,z),'y',8,mir=True)
for z in(-300,-232,-172):
  for x,w,d in((27.5,15,22),):
    for a,b_,s in((w,.5,0),):
      for q in(-1,1):box(3,(w,.10,.34),(x,DY+.02,z+q*d/2),b=0,mir=True);box(3,(.34,.10,d),(x+q*w/2,DY+.02,z),b=0,mir=True)
    box(3,(w,.10,.2),(x,DY+.02,z),b=0,mir=True)
# paint: launch lane, bars, chevrons, numbers
def paint(P,m=9,c=None,mir=False,y=DY):prism(m,P,y+.02,y+.07,'y',0,mir,c)
for a,b_ in((-344,-250),(-246,-150)):paint([(15.2,a),(15.7,a),(15.7,b_),(15.2,b_)],7,1.4,True)
for z in range(-336,-300,9):paint([(20,z+4),(34,z),(34,z+2.2),(20,z+6.2)],7,1.2,True)
paint([(38.4,-316),(38.9,-316),(38.9,-114),(38.4,-114)],9,.9,True)
for k in range(9):paint([(-12+k*2.7,-116),(-10.7+k*2.7,-116),(-9.7+k*2.7,-120),(-11+k*2.7,-120)],7,1.3)
text('07',14,(-27.5,DY+.05,-268),(1,0,0),(0,0,-1),9,.8);text('07',14,(27.5,DY+.05,-268),(1,0,0),(0,0,-1),9,.8);text('ECLIPSE',5.6,(-27.5,DY+.05,-203),(1,0,0),(0,0,-1),9,.8);text('ECLIPSE',5.6,(27.5,DY+.05,-203),(1,0,0),(0,0,-1),9,.8)
# bow bumpers and sensors under the horns
for q in(0,1):cyl(2,1.2,5,(20.5,5.4,-358+q*5),'x',12,b=.2,mir=True)
box(10,(1.2,.7,.5),(20.5,9.4,-364.7),b=0,mir=True)
# ---------------- the house over the hangar mouth and the bridge
part('house')
HX,HT=25,33.5 # clear opening
# floor, side walls, roof: a bay sixty metres deep
prism(6,[(-HX-3,-109),(HX+3,-109),(HX+3,-40),(-HX-3,-40)],DY-2,DY,'y',.1)
box(3,(4,HT-DY+3,70),(HX+2.4,(HT+DY)/2,-75),b=.2,mir=True);box(3,(2*HX+8,3,70),(0,HT+1.6,-75),b=.2);box(3,(2*HX+8,HT-DY+3,3),(0,(HT+DY)/2,-39.5),b=.2)
for z in range(-104,-42,10): # frames, gantry decks, lamps
  box(0,(1.2,HT-DY,1.5),(HX-.1,(HT+DY)/2,z),b=.2,mir=True,c=.8);box(0,(2*HX,1.4,1.5),(0,HT-.5,z),b=.2,c=.8);beam(2,[(HX-.4,HT-6,z),(HX-6,HT-.8,z)],.8,mir=True);box(4,(9,.25,.9),(9,HT-.9,z+5),b=0,mir=True);box(4,(.2,.5,6),(HX+.3,DY+9.5,z+5),b=0,mir=True)
for y in(DY+7,DY+14):
  box(2,(4.2,.3,62),(HX-2,y,-73),b=.05,mir=True);beam(7,[(HX-4,y+1.1,-104),(HX-4,y+1.1,-42)],.12,mir=True);beam(2,[(HX-4,y+.6,-104),(HX-4,y+.6,-42)],.08,mir=True)
  for z in range(-104,-41,4):beam(2,[(HX-4,y,z),(HX-4,y+1.1,z)],.1,mir=True)
plant((HX+.4,DY+1,-104),(0,0,62),(0,5,0),(-1,0,0),14,2,.6,1.8,(1.5,3.4),mir=True)
box(0,(30,16,1.2),(0,DY+9,-41.6),b=.4,c=.85);box(3,(1,16,.6),(0,DY+9,-42.4),b=.1);text('07',9,(-8,DY+10,-42.35),(-1,0,0),(0,1,0),1);text('07',9,(8,DY+10,-42.35),(-1,0,0),(0,1,0),1)
for x in(-9,9):paint([(x-7,-100),(x+7,-100),(x+7,-99.4),(x-7,-99.4)],7,1.3);paint([(x-7,-60),(x+7,-60),(x+7,-59.4),(x-7,-59.4)],7,1.3);[paint([(x+q*7-.3,-100),(x+q*7+.3,-100),(x+q*7+.3,-60),(x+q*7-.3,-60)],7,1.3) for q in(-1,1)]
# the mouth: heavy portal with a striped lintel and shutter blades drawn up
prism(0,[(HX+.4,DY),(HX+9,DY),(HX+13,DY+9),(HX+11,HT+4),(HX+5,HT+10),(0,HT+10),(0,HT+1),(HX-2.5,HT+1),(HX+.4,HT-2)],-116,-106,'z',.5,True)
prism(1,[(HX+.5,DY+.2),(HX+3.4,DY+.2),(HX+3.4,HT+.4),(HX-1.4,HT+3.4),(0,HT+3.4),(0,HT+1.1),(HX-2.4,HT+1.1),(HX+.5,HT-1.9)],-117,-115.8,'z',.15,True)
box(4,(34,1.1,.5),(0,HT+6.2,-116.1),b=.05);box(3,(38,2.4,.6),(0,HT+6.2,-115.9),b=.1)
for k in range(12):prism(7 if k%2 else 3,[(-24+k*4,HT+1.4),(-22+k*4,HT+1.4),(-20.6+k*4,HT+3.1),(-22.6+k*4,HT+3.1)],-117.15,-116.9,'z',0,c=1.3)
for k in range(5):box(2,(2*HX-1,.5,1.1),(0,HT-.1-.55*k,-108+k*1.2),b=.1)
for y in(DY+3,DY+8,DY+13):box(5,(.9,.35,.3),(HX+6.5,y,-116.2),b=0,mir=True)
# house armour: raked flanks and a stepped roof
def hs(z0,z1,w0,w1,y0,y1,m,r=1.,mm=True):loft(m,[[(w0*.0,y1*1.,z),(w1,y1,z),(w0,y1-7,z),(w0+2.4,y0,z),(HX+4.6,y0,z),(HX+4.6,HT+3.2,z),(0,HT+3.2,z)] for z in(z0,(z0*2+z1)/3,(z0+z1*2)/3,z1)],.35,mm,rings=(.3,1.3,.45,(40,1e9)))
hs(-105.5,-76,37,29,24,44.5,0);hs(-74.6,-46,38,30,24,45.5,1);hs(-44.6,-12,38,29,24,44,0)
plant((-26,44.4,-103),(52,0,0),(0,0,24),(0,1,0),10,5,.4,1.6,(1.5,4.4));plant((16,44,-42),(10,0,0),(0,0,28),(0,1,0),3,7,.5,2.4,(1.5,3.6),mir=True)
windows((39.6,33,-103),(0,0,26),9,(1,.12,0),(1.2,.6),mir=True,rows=2,V=(-.4,2.6,0));windows((40.6,33,-72),(0,0,24),9,(1,.12,0),(1.2,.6),mir=True,rows=2,V=(-.4,2.6,0))
# bridge tower: three storeys, a wide head, wings
def st(z0,z1,w,y0,y1,rk,m,b=.4,rr=(.35,1.,.35,(12,1e9)),c=None):
  W=w*.93;loft(m,[[(-w,y0,z0),(w,y0,z0),(w,y0,z1),(-w,y0,z1)],[(-W,y1,z0+rk),(W,y1,z0+rk),(W,y1,z1-rk*.4),(-W,y1,z1-rk*.4)]],b,rings=rr,c=c)
st(-58,2,17,43.5,50,3,1);st(-55,-4,13.5,50,57.5,2.4,0);st(-52,-8,10.5,57.5,62.5,1.4,3)
windows((-15.7,46.6,-56.4),(31.4,0,0),16,(0,.35,-1),(1.3,.6),p=.8);windows((-12.4,53.2,-53.8),(24.8,0,0),14,(0,.3,-1),(1.2,.6),p=.85,rows=2,V=(0,1.7,.55));windows((13.6,52.4,-50),(0,0,42),18,(1,.13,0),(1.2,.6),mir=True,rows=2,V=(-.2,2,0))
for y in(58.6,60.2,61.6):box(2,(21.6,.35,44.6),(0,y,-30),b=.05)
HP=[(-19,-54),(-15,-60.5),(15,-60.5),(19,-54),(18,-14),(11,-9),(-11,-9),(-18,-14)];prism(0,HP,62.5,65,'y',.4);prism(3,[(x*.955,(z+34)*.955-34) for x,z in HP],65,68.4,'y',.1)
prism(0,[(x*1.03,(z+34)*1.03-34) for x,z in HP],68.4,71.2,'y',.5);prism(1,[(x*.7,(z+34)*.7-32) for x,z in HP],71.2,72.6,'y',.3)
for a,b_,n in(((-14.4,-59.4),(14.4,-59.4),12),((14.7,-59.2),(18.3,-53.4),3),((-18.3,-53.4),(-14.7,-59.2),3),((18.3,-52.6),(17.4,-15),13),((-17.4,-15),(-18.3,-52.6),13)):
  d=Vector((b_[0]-a[0],0,b_[1]-a[1]));u=d.normalized();W_=Vector((u.z,0,-u.x));L=d.length/n
  for i in range(n):p=Vector((a[0],66.7,a[1]))+u*L*(i+.5);box(4,(L*.86,2.2,.25),p+W_*.12,Matrix((u,Vector((0,1,0)),u.cross(Vector((0,1,0))))).transposed().to_euler('XYZ'),0,c=.75)
prism(0,[(17,62.8),(29,64),(29,65),(17,66)],-47,-38,'z',.2,True);box(3,(3.4,2.4,7),(30,65.6,-42.5),b=.3,mir=True);box(10,(.6,.5,1),(31.8,65.4,-42.5),b=0,mir=True)
# masts, dish, phased arrays, domes (behind the gunner's seat)
st(-7,14,8,50,60,3,0);st(-5,12,6,60,70,2.4,1);cyl(2,1.1,16,(0,78,3),'y',12,r2=.7);cyl(2,.35,24,(0,95,3),'y',8,r2=.1);box(2,(13,.7,.9),(0,82,3),b=.1);box(2,(8,.6,.8),(0,86,3),b=.1)
for x in(-6,6):cyl(2,.16,7,(x,85,3),'y',6);box(10,(.5,.5,.5),(x,88.8,3),b=0)
box(10,(.7,.9,.7),(0,107,3),b=0);box(0,(11,3.4,.9),(0,74.6,-.9),(.2,0,0),b=.2);box(3,(10,2.6,.3),(0,74.6,-1.5),(.2,0,0),b=.05)
for s in(-1,1):lathe(0,[(0,-.7),(1.6,-.5),(3.1,.2),(4.2,1.3),(4.4,1.3),(3.2,-.1),(0,-1.2)],(s*9.5,66,10),'y',24);cyl(2,.7,8,(s*9.5,60,10),'y',10);cyl(7,.14,2.6,(s*9.5,67.4,10),'y',6);lathe(0,[(0,3.4),(1.9,2.8),(3.1,1.4),(3.4,0),(3.2,-.4)],(s*21,46,-27),'y',22);cyl(3,3.5,2.4,(s*21,45,-27),'y',22,b=.2)
for s in(-1,1):
  for z in(-66,-90):lathe(3,[(3.4,0),(3.4,2.2),(3,2.4),(3,.8),(0,.8)],(s*17,44.4,z),'y',20)
# ---------------- the inner hull and its armour
part('hull')
def full(z,g=0):P=prof(z,g);return [(x,y,z) for x,y in P]+[(-x,y,z) for x,y in P[-2:0:-1]]
loft(3,[full(z,-1.) for z in(-37,-20,20,60,100,140,170,206)],.3);loft(3,[[(x,min(y,9.4),z) for x,y,z in full(z,-1.)] for z in(-108,-60,-37)],.2) # the bay floor lies over the forward part
SEG=[(-105,-62),(-59.5,-14),(-11.5,38),(40.5,92),(94.5,140),(142.5,176),(178.5,204)]
for i,(a,b_) in enumerate(SEG):
  if i>1:plate(0,1,a,b_,3.,2.,0,4,p=.45,d=.5) if 0 else None
  nz=max(2,round((b_-a)/12))
  if i>=2:plate(1,2,a,b_,3.2,2.4,1 if i==4 else 0,nz,p=.4)
  plate(2,4,a,b_,3.,2.4,0 if i not in(4,) else 1,nz,p=.32);plate(5,7,a+(2 if i%2 else 0),b_,3.,2.4,1 if i%3 else 0,nz,p=.32)
part('spine')
# spine: raised armoured deckhouse with vents, then machinery along both trenches
for a,b_ in((-9,34),(37,78),(81,122),(125,166)):
  loft(0,[[(-13,28,z),(13,28,z),(10.5,36.5-(z>120)*2.5,z),(-10.5,36.5-(z>120)*2.5,z)] for z in(a,(a+b_)/2,b_)],.4,rings=(.6,1.2,.5,(30,1e9)))
  for k in range(4):box(3,(12,.5,1.1),(0,36.7-(b_>120)*2.4,a+8+k*2.4),b=.05)
plant((14,28.5,-8),(9,0,0),(0,-1,168),(0,1,0),3,34,.5,2.8,(1.2,3.6),mir=True)
for i in range(4):pipe(2 if i!=2 else 7,[(12.6+i*1.3,31.5-i*.8,-8),(12.6+i*1.3,31.8-i*.8,60),(12.4+i*1.2,31-i*.8,120),(11.5+i*1.1,27.5-i*.8,170)],.42-.06*i,10,True)
part('flank')
# the flank trench between upper and lower armour (between points 4 and 5)
for a,b_ in SEG:
  P0,P1=prof(a,1.2),prof(b_,1.2);plant((*P0[4],a),(P1[4][0]-P0[4][0],P1[4][1]-P0[4][1],b_-a),(P0[5][0]-P0[4][0],P0[5][1]-P0[4][1],0),(1,-.1,0),int((b_-a)/3.2),3,.4,1.9,(1.2,3.2),mir=True,pipes=3)
  windows((P0[4][0]+2.2,P0[4][1]+3.2,a+2),(P1[4][0]-P0[4][0],P1[4][1]-P0[4][1],b_-a-4),int((b_-a)/2.4),(1,.05,0),(1.1,.5),mir=True,p=.66,rows=2,V=(0,1.5,0))
for a in(-59,41,143):text('ECLIPSE',7,(-(prof(a+22,3)[3][0]+prof(a+22,3)[2][0])/2-.35,(prof(a+22,3)[3][1]+prof(a+22,3)[2][1])/2+.25,a+22),(0,0,-1) if 0 else (0,0,1),(.55,.83,0),1) if a==41 else None
part('keel')
# keel: armoured fin with a sensor blade and docking collars
loft(1,[[(-5,-32,z),(5,-32,z),(3,y,z),(-3,y,z)] for z,y in((-30,-40),(0,-52),(70,-54),(120,-42))],.5,rings=(.4,1.4,.5,(40,1e9)));box(7,(6.4,.5,60),(0,-46,34),b=.1);prism(0,[(20,-52),(60,-52),(48,-70),(36,-70)],-.9,.9,'x',.3);box(10,(.6,.8,.8),(0,-70.4,42),b=0)
for z in(-70,-46):lathe(2,[(5.2,0),(5.2,-3),(4.4,-3.4),(3.8,-2.6),(3.8,-1)],(0,-27.5,z),'y',24);box(5,(.5,.2,.5),(4.6,-31,z),b=0,mir=True)
plant((-22,-27,-100),(44,0,0),(0,-6,62),(0,-1,0),10,14,.5,2.2,(1.6,4.2))
# shoulder sponsons with boat bays and guns
def sp(z,w,h,o=0):return [(47+o,-3,z),(47+o,9.5,z),(47+w*.55,11,z),(47+w,5,z),(47+w,-6*h,z),(47+w*.6,-13*h,z),(47+o,-14*h,z)]
loft(0,[sp(-26,6,.5),sp(-8,25,1),sp(24,27,1)],.5,True,rings=(.4,1.8,.5,(60,1e9)));loft(1,[sp(27,27,1),sp(54,27,.95)],.5,True,rings=(.4,1.8,.5,(60,1e9)));loft(0,[sp(96,24,.85),sp(120,24,.9),sp(150,9,.5)],.5,True,rings=(.4,1.8,.5,(60,1e9)))
loft(3,[[(x-1.2 if x>50 else x,y*.94,z) for x,y,_ in sp(z,w,h)] for z,w,h in((20,26,1),(56,26,.95))],.2,True)
for z in(34,47):
  box(3,(.7,9,11),(74,-1.2,z),b=.1,mir=True);[box(2,(.5,.5,10.6),(74.3,-5+k*1.6,z),b=.05,mir=True) for k in range(6)];box(5,(.4,.4,2.4),(74.5,4.6,z),b=0,mir=True);box(7,(.4,.35,11.4),(74.4,3.9,z),b=0,mir=True)
windows((72.2,7.0,-6),(1.4,0,28),14,(1,.7,0),(1.2,.5),mir=True);windows((71,7.0,99),(0,0,20),10,(1,.7,0),(1.2,.5),mir=True)
box(7,(.4,.6,28),(73.4,-3,8),b=.05,mir=True)
def turret(x,y,z,s=1.,yaw=0,mir=True):
  k=len(OBJ[N]);cyl(2,6.2*s,1.6*s,(0,.6*s,0),'y',28,b=.15);cyl(3,5.2*s,1.4*s,(0,1.8*s,0),'y',28);loft(0,[[(-4.6*s,2.2*s,a*s),(4.6*s,2.2*s,a*s),(3.4*s,h*s,a*s),(-3.4*s,h*s,a*s)] for a,h in((-6,3.4),(-2.4,6.2),(4.2,6.0),(5.6,4.6))],.25,rings=(.5,.6,.3,(8,1e9)));box(1,(9.8*s,1.2*s,6*s),(0,3*s,.8*s),b=.2)
  for q in(-1.7,1.7):cyl(2,.62*s,17*s,(q*s,4.4*s,-13.5*s),'z',12);cyl(3,.95*s,4*s,(q*s,4.4*s,-7.4*s),'z',12,b=.1);cyl(3,.9*s,2.6*s,(q*s,4.4*s,-21.6*s),'z',12,b=.1)
  box(3,(1.6*s,1*s,2*s),(2.2*s,6.4*s,0),b=.1);box(10,(.4,.4,.2),(-2*s,6.3*s,-3*s),b=0)
  M=Matrix.Translation((x,y,z))@Matrix.Rotation(yaw,4,'Y')
  for o in OBJ[N][k:]:
    o.data.transform(M)
    if mir:o.modifiers.new('m','MIRROR').use_axis[0]=True;o.modifiers.move(len(o.modifiers)-1,0)
turret(60,10.4,6,.85);turret(60,10.4,112,.85,PI*.94);turret(0,36.4,56,1.05,0,False);turret(0,34.2,146,.95,PI,False)
# ---------------- stern: heat fins, engine block and four bells
part('aft')
ex=[(0,20),(15,20),(27,13),(31,0),(28,-13),(16,-22),(0,-22)];F_=lambda z,k:[(x*k,y*k,z) for x,y in ex]+[(-x*k,y*k,z) for x,y in ex[-2:0:-1]]
loft(1,[F_(204,1.0),F_(214,1.06),F_(224,.9)],.5,rings=(.5,1.5,.6,(30,1e9)));loft(2,[F_(224,.78),F_(229,.72)],.3)
for x in(-15.5,15.5):
  for y in(-10.5,9.5):
    lathe(3,[(6.5,-10),(9.4,-9),(9.8,-6),(7.4,-4),(6.2,0)],(x,y,231),'z',36);lathe(2,[(6.0,0),(7.6,4),(10.2,11),(12.2,19),(12.9,25),(12.4,25.3),(11.5,19),(9.4,11),(6.8,4.4),(5.1,1)],(x,y,230),'z',44,c=.8);lathe(8,[(5.2,1.2),(0,1.2)],(x,y,230.2),'z',36)
    for z,r in((6,8.7),(10,10.2),(14,11.4),(18,12.3),(22,12.9)):lathe(7 if z==22 else 3,[(r-.4,-.5),(r+.45,-.5),(r+.45,.5),(r-.4,.5)],(x,y,230+z),'z',44)
    for a in range(24):t=a/24*2*PI;c_,s_=math.cos(t),math.sin(t);pipe(2,[(x+c_*6.7,y+s_*6.7,231),(x+c_*8.6,y+s_*8.6,235.5),(x+c_*11.2,y+s_*11.2,243),(x+c_*12.8,y+s_*12.8,251)],.22,5,c=1.3)
    for a in range(4):t=a/4*2*PI+.4;c_,s_=math.cos(t),math.sin(t);beam(2,[(x+c_*12,y+s_*12,221),(x+c_*9.4,y+s_*9.4,235)],1.2,1.2)
for z,s in((227,1),):lathe(2,[(2.4,0),(3.2,4),(4.2,9),(3.8,9),(2.6,4)],(0,0,z),'z',24);[lathe(2,[(1.4,0),(2.,4),(2.6,7),(2.2,7),(1.4,3)],(q*26,p,222),'z',18) for q in(-1,1) for p in(-1,)]
plant((-13,20.8,206),(26,0,0),(0,1,7),(0,1,0),6,2,.5,2.,(1.5,3.4))
for sx,sy in((1,1),(1,-1)): # four radiator fins: a frame with ribbed panels
  d=Vector((.80*sx,.60*sy,0));o0=Vector((29,sy*13,0));nrm=Vector((-d.y,d.x,0))
  for k,(a,b_,L) in enumerate(((150,172,52),(175,199,60))):
    q=lambda u,z,h:tuple(o0+d*u+Vector((0,0,z+u*.28))+nrm*h)
    loft(1,[[q(0,a,-.9),q(0,b_,-.9),q(0,b_,.9),q(0,a,.9)],[q(12,a,-.8),q(12,b_,-.8),q(12,b_,.8),q(12,a,.8)]],.2,True)
    for e in(a+.6,b_-.6,(a+b_)/2):beam(0,[q(10,e,0),q(L,e,0)],1.1,1.5,mir=True,up=tuple(nrm))
    for u in range(12,L+1,8):beam(2,[q(u,a+.6,0),q(u,b_-.6,0)],.7,1.0,mir=True,up=tuple(nrm))
    loft(3,[[q(12,a+1,-.22),q(12,b_-1,-.22),q(12,b_-1,.22),q(12,a+1,.22)],[q(L-.4,a+1,-.22),q(L-.4,b_-1,-.22),q(L-.4,b_-1,.22),q(L-.4,a+1,.22)]],0,True)
    for u in range(14,L-1,2):beam(2,[q(u,a+1.4,0),q(u,b_-1.4,0)],.5,.75,mir=True,up=tuple(nrm),c=.7)
    box(10 if k else 5,(.7,.7,1.6),q(L+.6,(a+b_)/2,0),b=0,mir=True)
# ---------------- the ring (centre at 0,0,0; hung at 0,-3,74.8 and turning)
part('ring')
RR=158;NM=24
def rq(r,a,z):return (math.cos(a)*r,math.sin(a)*r,z)
for i in range(NM):
  a=i/NM*2*PI;hw=PI/NM;hab=i%4!=2;e=hw*.965 if hab else hw
  if hab:
    S=[(-9,-7),(-6.4,-10.5),(6.4,-10.5),(9,-7),(9,7),(6.4,10.5),(-6.4,10.5),(-9,7)];lofted=[[rq(RR+r/math.cos(0),a+t*e,z*s_) for r,z in [(q[0]*s_,q[1]) for q in S]] for t,s_ in((-1,.9),(-.86,1),(-.3,1),(.3,1),(.86,1),(1,.9))]
    loft(0 if i%4!=0 else 1,lofted,.35,rings=(.3,1.4,.45,(60,1e9)))
    for s in(-1,1):
      for k in range(10):
        if R.random()<.8:t=a+(k-4.5)/4.5*e*.78;p=rq(RR-9.25,t,s*3.2);box(4 if R.random()<.85 else 5,(.3,2.2,1.0),p,(0,0,t),0,c=R.uniform(.5,1.))
      for k in range(8):
        if R.random()<.7:t=a+(k-3.5)/3.5*e*.7;p=rq(RR+2,t,s*10.65);box(4,(.7,2,.25),p,(0,0,t),0,c=R.uniform(.5,1.))
    box(7,(.5,30,1.2),rq(RR+9.4,a,0),(0,0,a),.1);box(3,(1.6,8,5),rq(RR+9.6,a,0),(0,0,a),.3)
  else:
    for r,z in((-6.5,-7),(6.5,-7),(-6.5,7),(6.5,7)):pipe(2,[rq(RR+r,a-e*1.02+k*e*.51,z) for k in range(5)],.85,8)
    for k in range(6):
      t0,t1=a-e+k*e/3,a-e+(k+1)*e/3
      for z in(-7,7):beam(2,[rq(RR-6.5,t0,z),rq(RR+6.5,t1,z)],.6);beam(2,[rq(RR-6.5,t1,z),rq(RR+6.5,t0,z)],.6)
      for r in(-6.5,6.5):beam(2,[rq(RR+r,t0,-7),rq(RR+r,t1,7)],.6)
      for r,z0,z1 in((-6.5,-7,7),(6.5,-7,7)):beam(2,[rq(RR+r,t0,z0),rq(RR+r,t0,z1)],.7)
    pipe(0,[rq(RR,a-e*1.02+k*e*.51,0) for k in range(5)],3.4,14);box(10,(.6,.9,.9),rq(RR+8,a,0),(0,0,a),0)
  t=a+hw;lathe_=[(math.cos(t)*0,0)];box(2,(20.6,2.2,22.6),rq(RR,t,0),(0,0,t),.5);box(3,(21.4,.8,23.4),rq(RR,t,0),(0,0,t),.2)
k=96
for r0,r1,z,m in((150.6,151.4,0,2),(56,59,8,1),(56,59,-8,1),(54.5,57,0,3)): # inner rail and the hub collar round the hull
  h=.5 if m==2 else 5 if m==3 else 2.6;bm=bmesh.new();L=[[bm.verts.new(rq(r,i/k*2*PI,z+q)) for i in range(k)] for r,q in((r0,-h),(r1,-h),(r1,h),(r0,h))]
  for q in range(4):
    for i in range(k):bm.faces.new((L[q][i],L[q][(i+1)%k],L[(q+1)%4][(i+1)%k],L[(q+1)%4][i]))
  put(bm,m,b=.2)
for i in range(36):t=i/36*2*PI;box(2 if i%3 else 0,(4.4,3.2,20),rq(58,t,0),(0,0,t),.3);box(11 if i%2 else 3,(.4,1.2,.6),rq(60.4,t,0),(0,0,t),0)
for i in range(3): # spokes: a lift tube inside three booms
  a=i/3*2*PI+.5;D_=lambda r,s,z:(math.cos(a)*r-math.sin(a)*s,math.sin(a)*r+math.cos(a)*s,z)
  pipe(0,[D_(59,0,0),D_(150,0,0)],2.6,16)
  for s,z in((-5,-4.5),(5,-4.5),(0,6)):beam(2,[D_(59,s*1.3,z*1.3),D_(150,s,z)],1.1,1.1,up=(0,0,1))
  for q in range(10):
    r0,r1=60+q*9,69+q*9
    for (s0,z0),(s1,z1) in(((-5,-4.5),(5,-4.5)),((5,-4.5),(0,6)),((0,6),(-5,-4.5))):f=1.3-.3*q/10;beam(2,[D_(r0,s0*f,z0*f),D_(r0,s1*f,z1*f)],.6,up=(.1,.2,1));beam(2,[D_(r0,s0*f,z0*f),D_(r1,s1*f,z1*f)],.45,up=(.1,.2,1))
  for r in(84,121):box(1,(12,13,13),D_(r,0,0),(0,0,a),.8);box(4,(8,.4,1),D_(r,6.6,3),(0,0,a),0,c=.7);box(4,(8,.4,1),D_(r,-6.6,3),(0,0,a),0,c=.7);box(7,(.6,13.4,13.4),D_(r+4,0,0),(0,0,a),.2)
# ---------------- the catapult, each piece about its own origin. Track: y 0 is the deck, z 0 the lift, z -206 the end of the stroke
part('track')
L0,L1=13,-212;ML=(L0+L1)/2;LL=L0-L1
box(3,(12.4,.16,LL-28),(0,.02,(L1-14)/2+.0),b=0) if 0 else box(3,(12.6,.14,-14-L1),(0,.03,(L1-14)/2),b=0)
for s in(-1,1):
  Z=(L1-13)/2;LN=-13-L1
  prism(2,[(4.3,0),(6.2,0),(6.0,.62),(5.75,.80),(4.65,.80),(4.4,.62)],L1,-13,'z',.06,c=.8,mir=s>0) if s>0 else None
  if s>0:
    box(3,(.5,.5,LN),(3.7,.3,Z),b=.05,mir=True);box(2,(.22,.34,LN),(2.0,.2,Z),b=.03,mir=True,c=.9);box(7,(.3,.1,LN),(7.0,.08,Z),b=0,mir=True);box(2,(1.4,.5,LN),(8.3,.2,Z),b=.1,mir=True)
box(2,(1.7,.18,-13-L1),(0,.12,(L1-13)/2),b=0,c=.5);box(11,(.24,.08,-20-L1),(0,.23,(L1-20)/2),b=0,c=.8)
for i in range(33):
  z=-16-i*6.1
  if z<L1+3:break
  box(2,(13.4,.24,1.4),(0,.1,z),b=.05);box(3,(1.5,.85,1.9),(6.9,.42,z),b=.12,mir=True);cyl(2,.22,.3,(8.9,.5,z),'y',8,mir=True);[box(7,(.5,.12,.5),(q,.24,z),b=0,mir=True) for q in(3.0,)]
  if i%3==1:box(3,(2.2,.7,3.4),(10.6,.34,z+3),b=.15,mir=True);box(5 if i%2 else 11,(.3,.2,1.4),(9.55,.55,z+3),b=0,mir=True);pipe(2,[(9.4,.3,z+3),(8,.35,z+3)],.16,6,True)
for i in range(4):pipe(2 if i!=1 else 7,[(12.2+i*.44,.18,-14),(12.2+i*.44,.18,-110),(12.2+i*.44,.18,L1)],.15,6,True)
for i in range(22):
  z=-12-i*9;prism(3,[(16.2,0),(18.4,0),(18.1,.55),(17.2,.95),(16.5,.8)],z-1.5,z+1.5,'z',.08,True)
# far end: water-brake housings, buffers and raked catch arms
for q in(0,):
  loft(1,[[(7.6,0,z),(13.2,0,z),(12.4,h,z),(8.6,h,z)] for z,h in((L1-9,2.0),(L1-3,5.2),(L1+6,5.2),(L1+9,3.2))],.3,True,rings=(.4,.6,.3,(6,1e9)));cyl(2,.9,9,(8.4,2.2,L1),'z',16,b=.1,mir=True);cyl(7,.62,5,(8.4,2.2,L1+6),'z',14,mir=True);cyl(3,1.15,.7,(8.4,2.2,L1+8.6),'z',16,b=.1,mir=True)
  for k in range(4):prism(7 if k%2 else 3,[(8.8,1.+k*1.0),(12.8,1.4+k*1.0),(12.7,2.1+k*1.0),(8.8,1.7+k*1.0)],L1+9.0-.01,L1+9.2-.7*k*.4,'z',0,True,1.3)
  box(10,(.8,.5,.4),(10.6,5.6,L1+6),b=0,mir=True)
# signal masts by the start line and the shooter's low cabin
for z in(-40,):
  beam(2,[(20.5,0,z),(20.5,17.4,z)],.9,mir=True);beam(2,[(20.5,.2,z+4.4),(20.5,8.5,z)],.5,mir=True);beam(2,[(22.6,.2,z),(20.6,6,z)],.4,mir=True);box(3,(3.,8.2,1.4),(20.5,14.2,z),b=.3,mir=True);box(2,(1.7,.5,.5),(20.5,.25,z),b=.05,mir=True)
  for i in range(3):lathe(3,[(1.12,0),(1.12,1.1),(.98,1.1),(.92,0)],(20.5,16.2-i*2.2,z+.6),'z',20,True)
  loft(0,[[(22.5,-.0,z_),(29.5,-.0,z_),(28.4,2.4,z_),(23.6,2.4,z_)] for z_ in(-62,-52)],.3,True,rings=(.4,.4,.2,(8,1e9)));box(4,(4.4,.8,.2),(26,1.5,-51.85),b=0,mir=True,c=.7);box(5,(.5,.4,.5),(26,2.7,-57),b=0,mir=True)
# the shield, hinged at y 0, standing up with its face to -z
part('shield')
for i in range(-2,3):
  x=i*5.7;box(2,(5.4,17.6,.8),(x,9,.1),b=.2);box(3,(4.7,15.6,.3),(x,9,-.42),b=.08);[box(2,(4.5,.35,.3),(x,2.2+k*1.35,-.62),(.5,0,0),b=.04,c=1.2) for k in range(11)]
  box(1,(1.3,16.4,1.2),(x-1.6,8.6,1.0),b=.15);box(1,(1.3,16.4,1.2),(x+1.6,8.6,1.0),b=.15);[box(2,(4.8,.6,.7),(x,2+k*3.6,.9),b=.08) for k in range(5)];cyl(3,.8,5.6,(x,.4,.3),'x',14,b=.1)
  cyl(2,.55,8,(x,6.4,2.2),'y',12,rot=(-PI/2+.22,0,0));cyl(7,.34,5,(x,11.2,1.35),'y',10,rot=(-PI/2+.22,0,0))
box(7,(28.2,.7,.4),(0,17.5,-.35),b=.05,c=1.2);[box(3,(1.5,.72,.42),(-12.6+k*2.8,17.5,-.36),(0,0,.0),b=0) for k in range(10)];[box(10,(.8,.5,.4),(s*13.4,18.1,0),b=0) for s in(-1,1)]
# the carriage: shoes, side skids, a pusher frame with rams
part('sled')
loft(1,[[(-6.4,.55,z),(6.4,.55,z),(5.8,h,z),(-5.8,h,z)] for z,h in((-4.6,.7),(-3.4,.92),(3.4,.96),(4.4,.9))],.12,rings=(.5,.4,.12,(3,1e9)));loft(2,[[(-1.2,.4,z),(1.2,.4,z),(.9,h,z),(-.9,h,z)] for z,h in((-5.6,.7),(-4.2,1.5),(5,1.6))],.12)
loft(2,[[(4.2,.5,z),(6.3,.5,z),(6.0,h,z),(4.6,h,z)] for z,h in((-5.4,.9),(-4,1.55),(4.8,1.55),(5.4,1.1))],.12,True,rings=(.5,.3,.12,(2,1e9)))
box(3,(2.7,.2,5.8),(2.3,1.0,.1),b=.05,mir=True);[box(2,(2.4,.10,.3),(2.3,1.12,-2.2+k*.75),b=0,mir=True) for k in range(7)]
for q in(-1,1):box(7,(.42,1.2,3.8),(2.3+q*1.5,1.75,.3),b=.12,mir=True);box(3,(.5,.5,1.),(2.3+q*1.55,2.3,-1.),b=.08,mir=True);cyl(2,.2,1.4,(2.3+q*1.9,1.5,1.4),'x',8,mir=True)
box(2,(3.1,1.5,.7),(2.3,1.9,3.2),(.25,0,0),b=.15,mir=True);cyl(3,.42,3.4,(1.2,2.2,4.4),'y',12,mir=True,rot=(-PI/2+.7,0,0));cyl(7,.26,3,(1.2,3.3,5.4),'y',10,mir=True,rot=(-PI/2+.7,0,0));beam(1,[(-2.6,3.9,6.0),(2.6,3.9,6.0)],1.,1.1);box(3,(5.6,.5,.4),(0,3.9,5.5),b=.05)
box(11,(.6,.18,.15),(5.3,1.0,-5.4),b=0,mir=True);box(5,(.3,.2,.8),(6.35,1.1,0),b=0,mir=True);pipe(2,[(3.9,1.5,2.6),(3.9,1.9,3.8),(1.6,1.8,4.6)],.14,6,True)
# the lift plate, top at y 0
part('lift')
box(3,(24,1.4,24),(0,-.76,0),b=.2);box(6,(23.2,.1,23.2),(0,-.03,0),b=.03);[box(2,(22.6,.05,.22),(0,.02,-9.9+k*3.3),b=0,c=.8) for k in range(7)]
for s in(-1,1):
  for k in range(12):prism(7 if k%2 else 3,[(-12+k*2,s*10.5),(-10+k*2,s*10.5),(-9.2+k*2 if k<11 else -10+k*2,s*11.7),(-11.2+k*2 if k else -12,s*11.7)],.02,.07,'y',0,c=1.3)
  prism(2,[(s*4.3,0),(s*6.2,0),(s*6.0,.62),(s*4.4,.62)],-12,12,'z',.06,c=1.2);box(5,(.16,.12,22),(s*11.7,.06,0),b=0);box(2,(.8,1.8,23.4),(s*11.5,-1.8,0),b=.1);box(3,(2,2.4,5),(s*8,-2.4,0),b=.2)
[beam(2,[(-11,-1.5,z),(11,-1.5,z)],1.2,1.6) for z in(-8,0,8)]
part('well')
loft(1,[[(-14,-19.6,z),(14,-19.6,z),(14,-16.4,z),(-14,-16.4,z)] for z in(-13.8,0,13.8)],.3,rings=(.9,1.,.4,(60,1e9)));box(7,(.4,.3,26),(0,-19.8,0),b=0)
# the shaft: 64 m of lined well, y 0 at the deck
part('shaft')
for sx,sz in((0,-1),(0,1),(1,0),(-1,0)):
  w=(27.6,64,1) if sz else (1,64,27.6);box(3,w,(sx*13.6,-32.4,sz*13.6),b=0)
for i in range(16):
  y=-2.4-i*4.
  for s in(-1,1):box(2,(26.4,.7,.7),(0,y,s*12.9),b=.08);box(2,(.7,.7,26.4),(s*12.9,y,0),b=.08)
  if i%2:
    for s in(-1,1):box(4,(7,.4,.2),(0,y-1.9,s*12.98),b=0);box(4,(.2,.4,7),(s*12.98,y-1.9,0),b=0);box(1,(5.6,2.6,.5),(s*8.4,y-2,-12.95),b=.15);box(0,(5.6,2.6,.5),(s*8.4,y-2,12.95),b=.15);box(1,(.5,2.6,5.6),(-12.95,y-2,s*8.4),b=.15);box(0,(.5,2.6,5.6),(12.95,y-2,s*8.4),b=.15)
for x in(-1,1):
  for z in(-1,1):beam(7,[(x*12.6,0,z*12.6),(x*12.6,-64,z*12.6)],.6,c=.9);beam(2,[(x*11.9,0,z*12.9),(x*11.9,-64,z*12.9)],.35);box(3,(.9,64,.9),(x*13,-32,z*13),b=0)
for x in(-5,-4.2,3.6,4.6,5.2):pipe(2 if x!=3.6 else 7,[(x,0,12.7),(x,-32,12.7),(x,-64,12.7)],.22,6)
