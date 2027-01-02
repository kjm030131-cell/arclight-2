# fronts.py : one bay and one storey of each kind of Korean building front, modelled true to size and looked at straight on.
# What comes out is a sheet of tiles that join on every side: colour, slope and depth, and what each spot is made of (glass, takes the house's colour, metal) -> js/facepack.js
# x runs along the wall, y up, z towards the street. z = 0 is the front-most point, nothing may stick out further. Depth runs to DEEP
import bpy,math,sys,os,json,base64,numpy as np,random
OUT=sys.argv[sys.argv.index('--')+1] if '--' in sys.argv else '/tmp/fronts';ONLY=[int(v) for v in sys.argv[sys.argv.index('--')+2].split(',')] if '--' in sys.argv and len(sys.argv)>sys.argv.index('--')+2 and sys.argv[sys.argv.index('--')+2]!='-' else None
os.makedirs(OUT,exist_ok=True);N=512;DEEP=.62
def lin(h):
  c=[int(h[i:i+2],16)/255 for i in(1,3,5)];return tuple(x/12.92 if x<.04045 else((x+.055)/1.055)**2.4 for x in c)
# stuff: colour, (glass, takes the colour of the house, metal), (speckle, streaks, roughness of the surface)
S=dict(
 paint=((.74,.74,.74),(0,1,0),(.05,.55,.15)), stone=((.72,.72,.72),(0,1,0),(.34,.30,.10)), conc=((.70,.70,.70),(0,1,0),(.16,.75,.45)), panel=((.76,.76,.76),(0,1,.35),(.02,.22,.03)), stucco=((.74,.74,.74),(0,1,0),(.10,.55,.9)),
 tile=((.74,.74,.74),(0,1,0),(.03,.35,.05)), dark=(lin('#24272a'),(0,0,.8),(.05,.15,.03)), black=(lin('#15171a'),(0,0,.6),(.05,.10,.03)), alu=(lin('#b9bdbe'),(0,0,1),(.04,.25,.02)), white=(lin('#d9dad7'),(0,0,.3),(.02,.25,.03)), steel=(lin('#8d9296'),(0,0,1),(.05,.3,.05)),
 glass=((.05,.065,.07),(1,0,0),(0,0,0)), spand=((.045,.055,.062),(.55,0,.2),(0,.05,0)), granite=(lin('#8d8a86'),(0,0,0),(.45,.35,.10)), blackst=(lin('#3a3b3d'),(0,0,.15),(.35,.2,.05)), sill=(lin('#b5b0a6'),(0,0,0),(.2,.6,.15)), mortar=(lin('#8b867c'),(0,0,0),(.2,.3,.5)),
 wood=(lin('#7d5636'),(0,0,0),(.12,.25,.15)), void=((.012,.013,.014),(0,0,0),(0,0,0)), pipe=(lin('#c9a63a'),(0,0,.2),(.04,.4,.05)), rust=(lin('#6a4a38'),(0,0,.2),(.2,.5,.4)), ac=(lin('#c9cac5'),(0,0,.2),(.03,.5,.05)))
P=[]
def box(k,x0,x1,y0,y1,z1,d,tone=1.,bend=None):
  "stuff, left, right, bottom, top, front face (<=0), thickness backwards"
  P.append((k,x0,x1,y0,y1,z1,z1-d,tone))
def frame(k,x0,x1,y0,y1,z,t,d):
  box(k,x0,x0+t,y0,y1,z,d);box(k,x1-t,x1,y0,y1,z,d);box(k,x0+t,x1-t,y0,y0+t,z,d);box(k,x0+t,x1-t,y1-t,y1,z,d)
def around(k,W,H,x0,x1,y0,y1,z,d): # the wall round one opening
  box(k,0,x0,0,H,z,d);box(k,x1,W,0,H,z,d);box(k,x0,x1,0,y0,z,d);box(k,x0,x1,y1,H,z,d)
def slide(k,x0,x1,y0,y1,z,n,t=.055,g='glass',rail=None): # sliding sashes, one behind the other
  frame(k,x0,x1,y0,y1,z,.05,.14);w=(x1-x0-.10)/n
  for i in range(n):
    a=x0+.05+i*w;q=z-(.035 if i%2 else .08);frame(k,a-(.02 if i else 0),a+w+(.02 if i<n-1 else 0),y0+.05,y1-.05,q,t,.035);box(g,a+t,a+w-t,y0+.05+t,y1-.05-t,q-.02,.01)
    if i%2:box('black',a+.02,a+.035,y0+(y1-y0)*.45,y0+(y1-y0)*.45+.16,q+.012,.02)
  if rail:box(k,x0+.05,x1-.05,y0+rail,y0+rail+.05,z-.03,.05)
def joints(k,W,H,nx,ny,z,d,gap=.014,stag=False,var=.06,x0=0,x1=None,y0=0,y1=None,seed=1): # separate plates with real gaps between them
  r=random.Random(seed);x1=W if x1 is None else x1;y1=H if y1 is None else y1;w=(x1-x0)/nx;h=(y1-y0)/ny;box('void',x0,x1,y0,y1,z-.03,.02)
  for j in range(ny):
    o=w/2 if stag and j%2 else 0
    for i in range(nx+(1 if o else 0)):
      a=x0+i*w-o;b=a+w;t=1+var*(r.random()-.5)*2
      if o and i==0:edge=t
      if o and i==nx:t=edge
      a=max(a,x0);b=min(b,x1);box(k,a+(gap/2 if a>x0 or nx*w<W+1 else 0),b-gap/2,y0+j*h+gap/2,y0+(j+1)*h-gap/2,z-.004*r.random()*0,.035,t)
def sheet(k,W,H,holes,z,d,t=1.): # a plain layer with openings left out
  X=sorted({0,W,*[min(max(v,0),W) for q in holes for v in q[:2]]});Y=sorted({0,H,*[min(max(v,0),H) for q in holes for v in q[2:]]})
  for a,b in zip(X,X[1:]):
    for c,e in zip(Y,Y[1:]):
      if not any(q[0]<(a+b)/2<q[1] and q[2]<(c+e)/2<q[3] for q in holes):box(k,a,b,c,e,z,d,t)
def bricks(W,H,z,hole=None,seed=3,k='stone',bw=.2,bh=.0667): # laid one by one
  r=random.Random(seed);nx=round(W/bw);ny=round(H/bh);w=W/nx;h=H/ny;sheet('mortar',W,H,hole or [],z-.011,.02)
  for j in range(ny):
    for i in range(nx+(j%2)):
      a=i*w-(w/2 if j%2 else 0);b=a+w;y0=j*h;r2=random.Random(seed*1000+j*97+(i%nx));t=.80+.38*r2.random();t=t*.72 if r2.random()<.07 else t;dz=.004*r2.random();a=max(a,0);b=min(b,W)
      if hole and any(b>q[0]+.001 and a<q[1]-.001 and y0+h>q[2]+.001 and y0<q[3]-.001 for q in hole):
        for q in hole:
          if b>q[0] and a<q[1] and y0+h>q[2] and y0<q[3]:
            if y0+h*.5>q[3] or y0+h*.5<q[2]:continue
            if a<q[0]-.03:box('stone',a+(.005 if a>0 else 0),q[0],y0+.005,y0+h-.005,z-dz,.10,t)
            if b>q[1]+.03:box('stone',q[1],b-(.005 if b<W else 0),y0+.005,y0+h-.005,z-dz,.10,t)
        continue
      box('stone',a+(.005 if a>0 else 0),b-(.005 if b<W else 0),y0+.005,y0+h-.005,z-dz,.012,t)
def louver(k,x0,x1,y0,y1,z,step,d=.10):
  n=round((y1-y0)/step);h=(y1-y0)/n;box('void',x0,x1,y0,y1,z-d-.02,.01)
  for i in range(n):P.append((k,x0,x1,y0+i*h,y0+(i+.55)*h,z,z-d,1.,'tilt'))
def acbox(x,y,z): # outdoor unit on brackets
  box('ac',x,x+.78,y,y+.56,z,.26);box('black',x+.06,x+.52,y+.05,y+.51,z+.002,.01)
  for i in range(7):box('ac',x+.06,x+.52,y+.07+.065*i,y+.085+.065*i,z+.01,.01)
  for a in(.1,.62):box('steel',x+a,x+a+.04,y-.05,y,z+.02,.36)
# ---- the tiles: name, width, height, what it is good for
M=[]
def tile(name,W,H,rect,gls=0):
  def deco(f):M.append((name,W,H,f,rect,gls));return f
  return deco
@tile('glassdark',3.0,3.9,[.02,.27,.98,.985],1) # panes in black, a panel in front of the slab, slender caps
def _(W,H):
  y=1.02
  for i in range(2):
    a=i*1.5;box('glass',a,a+1.5,y,H,-.20,.01);box('spand',a,a+1.5,0,y,-.19,.01);box('black',a-.03 if i else 0,a+.035,0,H,0,.22)
  box('black',W-.035,W,0,H,0,.22);box('black',0,W,y-.035,y+.035,-.09,.12);box('black',0,W,0,.03,-.09,.12);box('black',0,W,H-.03,H,-.09,.12);frame('black',1.55,2.95,y+.07,y+1.0,-.15,.05,.05);box('black',0,W,y+1.0,y+1.05,-.13,.07)
@tile('glassblade',3.0,3.9,[.01,.19,.99,.99],1) # a silver blade along every floor, butt-jointed glass
def _(W,H):
  box('glass',0,W,.72,H,-.44,.01);box('spand',0,W,.0,.72,-.43,.01);box('panel',0,W,.30,.46,0,.44);box('alu',0,W,.285,.30,-.02,.40);box('alu',0,W,.68,.74,-.36,.09);box('black',0,W,H-.05,H,-.40,.05)
  for x in(0,1.0,2.0):box('black',x-.012 if x else 0,x+.014,.74,H,-.425,.02)
  for x in(.5,2.0):box('alu',x-.02,x+.02,.14,.30,-.04,.40)
  box('alu',0,W,.0,.03,-.40,.05)
@tile('stonegrid',3.3,3.9,[.22,.20,.78,.90]) # deep granite piers and bands, window set far back
def _(W,H):
  x0,x1,y0,y1=.72,W-.72,.78,3.5;joints('stone',W,H,1,3,-.02,.03,x0=0,x1=x0,var=.07,seed=4);joints('stone',W,H,1,3,-.02,.03,x0=x1,x1=W,var=.07,seed=5);joints('stone',W,H,2,1,-.02,.03,x0=x0,x1=x1,y0=0,y1=y0,seed=6);joints('stone',W,H,2,1,-.02,.03,x0=x0,x1=x1,y0=y1,y1=H,seed=7)
  box('stone',x0-.01,x0,y0,y1,-.02,.5,.92);box('stone',x1,x1+.01,y0,y1,-.02,.5,.92);box('stone',x0,x1,y0-.01,y0,-.02,.5);box('stone',x0,x1,y1,y1+.01,-.02,.5,.8)
  frame('black',x0,x1,y0,y1,-.44,.06,.10);box('glass',x0,x1,y0,y1,-.52,.01);box('black',W/2-.03,W/2+.03,y0,y1,-.46,.08);box('black',x0,x1,y0+.72,y0+.77,-.46,.08);box('sill',x0-.05,x1+.05,y0-.06,y0,0,.5)
@tile('ribbon',3.6,3.7,[.0,.42,1.,.93],0) # composite panels below long strips of glass
def _(W,H):
  joints('panel',W,H,2,1,-.02,.04,gap=.02,var=.03,y0=0,y1=1.5,seed=8);joints('panel',W,H,2,1,-.02,.04,gap=.02,var=.03,y0=3.46,y1=H,seed=9);box('glass',0,W,1.5,3.46,-.26,.01);box('alu',0,W,1.5,1.56,0,.28);box('panel',0,W,3.44,3.46,-.02,.25,.8)
  for i in range(3):box('dark',i*1.2-.025 if i else 0,i*1.2+.028,1.56,3.46,-.19,.07)
  box('dark',W-.025,W,1.56,3.46,-.19,.07);box('dark',0,W,1.56,1.62,-.19,.07);box('dark',0,W,3.38,3.44,-.19,.07);frame('dark',1.25,2.35,2.5,3.36,-.17,.05,.07)
@tile('fins',2.4,3.9,[.0,.12,1.,.985],1) # close upright fins
def _(W,H):
  box('glass',0,W,.46,H,-.50,.01);box('panel',0,W,0,.46,-.34,.16);box('black',0,W,.45,.50,-.40,.1)
  for i in range(4):box('panel',i*.6+.25,i*.6+.33,0,H,0,.5);box('black',i*.6+.28,i*.6+.30,0,H,-.47,.03)
  box('alu',0,W,2.9,2.94,-.44,.06)
@tile('brickroom',3.6,3.1,[.14,.23,.72,.87]) # brick officetel: wide window, slim rail, louvre for the outdoor unit
def _(W,H):
  h=[(.50,2.60,.70,2.70),(2.78,3.30,.70,2.70)];bricks(W,H,-.03,h,11)
  for x0,x1,y0,y1 in h:frame('black',x0-.01,x1+.01,y0-.01,y1+.01,-.01,.03,.34)
  slide('black',.52,2.58,.72,2.68,-.26,2,.06,rail=None);louver('dark',2.81,3.27,.73,2.67,-.10,.085,.08);box('blackst',.44,2.66,.62,.70,0,.3)
  for y in(.86,1.72):box('black',.50,2.60,y,y+.035,-.04,.03)
  for i in range(17):box('black',.50+2.1*(i+.5)/17-.007,.50+2.1*(i+.5)/17+.007,.86,1.72,-.05,.014)
@tile('oldtile',3.4,3.4,[.15,.28,.85,.76]) # the glazed tile of the eighties, aluminium sashes, a drip stain under the sill
def _(W,H):
  x0,x1,y0,y1=.50,2.90,.95,2.60;r=random.Random(5);nx=34;ny=68;w=W/nx;h=H/ny;sheet('mortar',W,H,[(x0,x1,y0,y1)],-.055,.02)
  for j in range(ny):
    for i in range(nx):
      a=i*w;b=j*h
      if a+w>x0+.02 and a<x1-.02 and b+h>y0+.02 and b<y1-.02:continue
      box('tile',a+.003,a+w-.003,b+.003,b+h-.003,-.05-.001*r.random(),.008,.93+.12*r.random()-(.16 if r.random()<.02 else 0))
  box('mortar',x0,x0+.01,y0,y1,-.05,.3);box('mortar',x1-.01,x1,y0,y1,-.05,.3);slide('alu',x0+.02,x1-.02,y0,y1-.02,-.18,4,.05);box('sill',x0-.08,x1+.08,y0-.07,y0,0,.3);box('conc',0,W,3.22,3.34,-.02,.05)
@tile('whitegrid',4.0,3.0,[.07,.10,.66,.93]) # white frame, glass beside a dark panel and a louvre
def _(W,H):
  around('panel',W,H,.16,W-.16,.16,H-.10,0,.52);frame('dark',.16,2.68,.16,H-.10,-.40,.06,.10);box('glass',.2,2.66,.2,H-.12,-.48,.01);box('dark',1.40,1.46,.16,H-.10,-.42,.08);box('dark',.2,2.66,1.05,1.10,-.42,.08);joints('dark',W,H,1,1,-.40,.03,x0=2.68,x1=3.84,y0=.16,y1=1.42);louver('dark',2.72,3.80,1.46,H-.14,-.36,.09,.08)
@tile('fairface',3.6,3.6,[.12,.30,.88,.68]) # fair-faced concrete with the marks of its forms
def _(W,H):
  x0,x1,y0,y1=.45,3.15,1.08,2.45
  X=[0,.004,x0,1.796,1.804,x1,3.596,W];Y=[0,.004,y0,1.796,1.804,y1,3.596,H]
  for a,b in zip(X,X[1:]):
    for c,d in zip(Y,Y[1:]):
      if b-a<.01 or d-c<.01 or(x0<=a<x1 and y0<=c<y1):continue
      box('conc',a,b,c,d,-.02,.05,1+.05*math.sin((a>1.8)*3+(c>1.8)*5))
  sheet('void',W,H,[(x0,x1,y0,y1)],-.028,.01)
  for x in(.25,1.55,2.05,3.35):
    for y in(.3,.85,2.9,3.35):box('black',x-.018,x+.018,y-.018,y+.018,-.018,.01)
  box('conc',x0-.01,x0,y0,y1,-.02,.5);box('conc',x1,x1+.01,y0,y1,-.02,.5);box('conc',x0,x1,y0-.01,y0,-.02,.5);box('conc',x0,x1,y1,y1+.01,-.02,.5,.7);frame('black',x0,x1,y0,y1,-.34,.05,.1);box('glass',x0,x1,y0,y1,-.42,.01);[box('black',x-.02,x+.02,y0,y1,-.35,.08) for x in(1.35,2.25)]
@tile('flatfront',4.1,2.85,[.06,.10,.94,.88]) # a flat's balcony closed with sashes, the rail before it
def _(W,H):
  box('paint',0,W,2.60,H,-.02,.5);box('paint',0,W,0,.16,-.02,.5);box('paint',0,.16,.16,2.60,-.06,.5);box('paint',W-.16,W,.16,2.60,-.06,.5);box('paint',0,W,.0,.03,0,.1,.8);slide('white',.18,W-.18,.18,2.58,-.28,4,.05)
  for y,t in((1.18,.05),(.32,.035)):box('steel',.16,W-.16,y,y+t,-.10,.04)
  for i in range(32):x=.16+(W-.32)*(i+.5)/32;box('steel',x-.008,x+.008,.32,1.18,-.11,.016)
@tile('flatback',3.4,2.85,[.40,.36,.86,.80]) # the north side: kitchen window, bathroom vent, gas pipe
def _(W,H):
  x0,x1,y0,y1=1.35,2.9,1.02,2.28;around('paint',W,H,x0,x1,y0,y1,-.08,.4);box('void',0,W,0,.012,-.07,.01);slide('white',x0+.01,x1-.01,y0+.01,y1-.01,-.24,2,.05);box('sill',x0-.06,x1+.06,y0-.06,y0,-.02,.3);x2,y2=.42,1.55;around('paint',0,0,0,0,0,0,0,0) if 0 else None
  box('black',x2,x2+.46,y2,y2+.46,-.075,.02);frame('white',x2-.03,x2+.49,y2-.03,y2+.49,-.05,.05,.05);box('glass',x2+.02,x2+.44,y2+.02,y2+.44,-.07,.01);box('pipe',1.06,1.10,0,H,-.01,.045);[box('steel',1.04,1.12,y,y+.03,0,.08) for y in(.5,2.0)];box('steel',.50,.66,.95,1.11,-.0,.10);box('black',.53,.63,.98,1.08,.0,.02)
@tile('flatnew',4.3,3.0,[.02,.06,.98,.95],1) # newer flats: whole-storey glass, a dark panel, a pane for a rail
def _(W,H):
  box('panel',0,W,2.82,H,0,.35);box('panel',0,W,0,.10,0,.35);box('glass',.06,3.20,.10,2.82,-.30,.01);joints('dark',W,H,1,2,-.16,.03,x0=3.24,x1=W-.05,y0=.10,y1=2.82)
  for x in(.0,1.05,2.10,3.16):box('dark',x,x+.07,.10,2.82,-.22,.08)
  box('dark',W-.05,W,.1,2.82,-.1,.2);box('dark',0,3.2,.10,.16,-.22,.08);box('dark',0,3.2,2.75,2.82,-.22,.08);box('alu',.0,3.2,1.16,1.20,-.06,.05);[box('alu',x,x+.03,.10,1.18,-.07,.03) for x in(.02,1.07,2.12,3.15)]
@tile('villabrick',3.3,2.8,[.20,.34,.80,.80]) # a walk-up in brick: barred window, gas pipe, band at the slab
def _(W,H):
  h=[(.70,2.60,.95,2.20)];bricks(W,H,-.12,h,21);x0,x1,y0,y1=h[0];slide('white',x0+.02,x1-.02,y0+.02,y1-.02,-.30,2,.055);box('sill',x0-.1,x1+.1,y0-.07,y0,-.04,.3);box('sill',x0-.06,x1+.06,y1,y1+.09,-.09,.1);box('conc',0,W,2.62,2.80,-.08,.1)
  for y in(y0+.02,y0+.62,y1-.05):box('steel',x0-.03,x1+.03,y,y+.025,-.03,.025)
  for i in range(14):x=x0+(x1-x0)*(i+.5)/14;box('steel',x-.008,x+.008,y0,y1,-.02,.016)
  box('pipe',2.92,2.955,0,H,-.07,.04);[box('steel',2.90,2.975,y,y+.03,-.06,.07) for y in(.4,1.9)]
@tile('villaplain',3.3,2.9,[.17,.30,.83,.78]) # rendered insulation scored into fields, white sashes
def _(W,H):
  x0,x1,y0,y1=.62,2.68,.92,2.24
  X=[0,.008,x0,1.642,1.658,x1,3.292,W];Y=[0,.008,y0,1.442,1.458,y1,2.892,H]
  for a,b in zip(X,X[1:]):
    for c,d in zip(Y,Y[1:]):
      if b-a<.02 or d-c<.02 or(x0<=a<x1 and y0<=c<y1):continue
      box('stucco',a,b,c,d,-.05,.05)
  sheet('stucco',W,H,[(x0,x1,y0,y1)],-.066,.01,.7);box('stucco',x0-.01,x0,y0,y1,-.05,.3);box('stucco',x1,x1+.01,y0,y1,-.05,.3);frame('stucco',x0-.12,x1+.12,y0-.10,y1+.12,-.015,.115,.08);slide('white',x0,x1,y0,y1,-.20,2,.06)
@tile('stoneshop',4.4,3.7,[.06,.22,.94,.80]) # the small commercial block: pale stone, one wide window to a shop
def _(W,H):
  x0,x1,y0,y1=.28,4.12,.80,2.95;joints('stone',W,H,1,5,-.03,.03,x0=0,x1=x0,seed=31);joints('stone',W,H,1,5,-.03,.03,x0=x1,x1=W,seed=32);joints('stone',W,H,4,1,-.03,.03,x0=x0,x1=x1,y0=0,y1=y0,seed=33);joints('stone',W,H,4,1,-.03,.03,x0=x0,x1=x1,y0=y1,y1=H,seed=34);frame('dark',x0,x1,y0,y1,-.18,.06,.12);box('glass',x0,x1,y0,y1,-.27,.01)
  for x in(1.24,2.20,3.16):box('dark',x-.03,x+.03,y0,y1,-.19,.09)
  box('dark',x0,x1,2.28,2.34,-.19,.09);box('sill',x0-.04,x1+.04,y0-.05,y0,0,.3)
@tile('mesh',3.0,3.6,[0,0,0,0]) # expanded metal over a car park
def _(W,H):
  box('void',0,W,0,H,-.5,.01);box('conc',0,W,0,.5,-.40,.1,.7);box('conc',0,W,H-.25,H,-.40,.1,.7)
  for i in range(3):box('panel',i*1.0+.01,i*1.0+.05,0,H,0,.12);box('panel',i*1.0+.95,i*1.0+.99,0,H,0,.12)
  for j in range(18):
    for i in range(3):box('panel',i*1.0+.05,i*1.0+.95,j*.2+.05,j*.2+.155,-.02-.05*(j%2),.03)
  box('panel',0,W,0,.05,0,.12);box('panel',0,W,1.8,1.85,0,.12)
@tile('louvre',3.0,3.6,[0,0,0,0]) # plant floor
def _(W,H):
  louver('dark',0,W,0,H,-.03,.225,.14)
  for x in(0,1.5):box('black',x-.03 if x else 0,x+.04,0,H,0,.2)
  box('black',0,W,0,.06,0,.2)
@tile('blankpanel',3.0,3.6,[0,0,0,0]) 
def _(W,H):joints('panel',W,H,2,3,-.01,.04,gap=.022,var=.035,seed=41)
@tile('blankflat',4.0,2.85,[0,0,0,0]) # the blind end of a slab
def _(W,H):
  box('paint',0,W,.012,H,-.02,.03);box('void',0,W,0,.014,-.035,.01);box('paint',0,1.995,.012,H,-.016,.01);[box('paint',x-.02,x+.02,y-.02,y+.02,-.014,.01,.8) for x in(.5,1.5,2.5,3.5) for y in(.7,2.1)]
@tile('blankstone',3.0,3.0,[0,0,0,0]) 
def _(W,H):joints('stone',W,H,3,5,-.01,.03,gap=.008,stag=True,var=.10,seed=51)
@tile('shopglass',4.4,4.4,[.04,.03,.96,.72],0) # street floor: full glass in black, double door, a dark band for the board
def _(W,H):
  T=3.15;box('blackst',0,.22,0,T,-.03,.4);box('blackst',W-.22,W,0,T,-.03,.4);box('blackst',0,W,0,.10,0,.4);box('dark',0,W,T,H,-.02,.1);box('black',0,W,T,T+.10,0,.3);box('alu',0,W,H-.08,H,0,.1);box('glass',.22,W-.22,.1,T,-.36,.01)
  for x in(.22,1.42,2.62,W-.26):box('black',x-.02,x+.04,.1,T,-.26,.1)
  box('black',.22,W-.22,2.42,2.48,-.26,.1);box('black',.22,2.62,.1,.16,-.26,.1)
  for a in(2.68,3.43):frame('black',a,a+.72,.10,2.42,-.28,.07,.06);box('alu',a+(.60 if a<3 else .08),a+(.625 if a<3 else .105),.9,1.5,-.22,.03)
@tile('shopwood',4.4,4.4,[.05,.17,.95,.70],0) # an older shop: low wall, timber, painted posts
def _(W,H):
  T=3.05;joints('stone',W,H,1,4,-.02,.03,x0=0,x1=.3,y1=T,seed=61);joints('stone',W,H,1,4,-.02,.03,x0=W-.3,x1=W,y1=T,seed=62);box('wood',.3,2.7,0,.72,-.08,.2)
  for i in range(8):box('wood',.34+.3*i,.60+.3*i,.10,.64,-.05,.05,.9+.2*((i*7)%3)/2)
  box('glass',.3,W-.3,0,T,-.30,.01);frame('wood',.3,2.7,.72,T,-.16,.07,.14);box('wood',1.47,1.53,.72,T,-.17,.12);box('wood',.3,W-.3,2.42,2.48,-.16,.12);frame('wood',2.76,4.04,.02,2.42,-.18,.10,.1);box('wood',2.86,3.94,.12,.5,-.20,.06);box('alu',2.90,2.925,.95,1.5,-.15,.03)
  box('dark',0,W,T,H,-.02,.1);box('sill',0,W,T,T+.07,0,.3);box('alu',0,W,H-.07,H,0,.1);box('granite',0,W,0,.06,0,.3)
@tile('lobby',3.6,5.2,[.09,.02,.91,.84],0) # the way in to an office tower: tall glass between stone piers
def _(W,H):
  joints('stone',W,H,1,5,0,.03,x0=0,x1=.34,seed=71);joints('stone',W,H,1,5,0,.03,x0=W-.34,x1=W,seed=72);box('stone',.33,.34,0,4.4,0,.6);box('stone',W-.34,W-.33,0,4.4,0,.6);joints('stone',W,H,2,1,0,.03,x0=.34,x1=W-.34,y0=4.4,y1=H,seed=73);box('glass',.34,W-.34,0,4.4,-.56,.01)
  for x in(.34,1.28,2.26,W-.38):box('dark',x,x+.05,0,4.4,-.46,.1)
  for y in(.0,2.5,4.33):box('dark',.34,W-.34,y,y+.07,-.46,.1)
  box('alu',.34,W-.34,2.57,2.72,-.20,.36)
@tile('office2',4.4,3.9,[.03,.10,.97,.72],0) # first floors of a commercial block: glass behind a band for boards
def _(W,H):
  T=2.95;box('glass',0,W,.36,T,-.22,.01);box('dark',0,W,0,.36,-.06,.3);box('panel',0,W,T,H,-.03,.3)
  for x in(0,1.1,2.2,3.3):box('dark',x-.03 if x else 0,x+.035,.36,T,-.13,.09)
  box('dark',W-.03,W,.36,T,-.13,.09);box('dark',0,W,.36,.43,-.13,.09);box('dark',0,W,2.20,2.26,-.13,.09);box('dark',0,W,T-.06,T,-.13,.09);box('alu',0,W,T,T+.05,0,.25);box('alu',0,W,H-.05,H,0,.1);[box('black',x-.006,x+.006,T+.05,H-.05,-.025,.02) for x in(1.46,2.93)]
# ---- one mesh with everything it needs to know in its corners
def build(W,H,f):
  P.clear();f(W,H);V=[];F=[];C=[];A=[];B=[]
  for p in P:
    k,x0,x1,y0,y1,z1,z0,t=p[:8]
    if x1-x0<1e-5 or y1-y0<1e-5:continue
    z1=min(z1,0);b=len(V);c,a,g=S[k];zt=z0 if len(p)>8 else z1 # a louvre leans back at the top
    V+=[(x0,y0,z0),(x1,y0,z0),(x1,y1,z0-.01 if len(p)>8 else z0),(x0,y1,z0-.01 if len(p)>8 else z0),(x0,y0,z1),(x1,y0,z1),(x1,y1,zt),(x0,y1,zt)];F+=[tuple(b+i for i in q) for q in((4,5,6,7),(1,0,3,2),(0,4,7,3),(5,1,2,6),(7,6,2,3),(0,1,5,4))];C+=[(min(c[0]*t,1),min(c[1]*t,1),min(c[2]*t,1),1)]*8;A+=[(*a,1)]*8;B+=[(*g,1)]*8
  me=bpy.data.meshes.new('m');me.from_pydata(V,[],F)
  for n,L in(('Col',C),('Mk',A),('Su',B)):me.color_attributes.new(n,'FLOAT_COLOR','POINT').data.foreach_set('color',np.array(L,np.float32).ravel())
  return me
bpy.ops.wm.read_factory_settings(use_empty=True);SC=bpy.context.scene;SC.render.engine='CYCLES';SC.cycles.device='CPU';SC.cycles.samples=40;SC.cycles.use_denoising=False;SC.cycles.pixel_filter_type='BOX';SC.cycles.filter_width=1.0;SC.render.resolution_x=SC.render.resolution_y=N;SC.view_settings.view_transform='Raw';SC.render.image_settings.file_format='PNG';SC.render.image_settings.color_depth='16';SC.render.image_settings.color_mode='RGB';SC.cycles.max_bounces=1;SC.world=bpy.data.worlds.new('w')
mt=bpy.data.materials.new('f');mt.use_nodes=True;nt=mt.node_tree;nt.nodes.clear()
def nd(t,**k):
  n=nt.nodes.new(t)
  for a,v in k.items():setattr(n,a,v)
  return n
def ln(a,b):nt.links.new(a,b)
def math_(op,a,b=None,c=None,cl=False):
  n=nd('ShaderNodeMath',operation=op,use_clamp=cl)
  for i,v in enumerate((a,b,c)):
    if v is None:continue
    if isinstance(v,(int,float)):n.inputs[i].default_value=v
    else:ln(v,n.inputs[i])
  return n.outputs[0]
geo=nd('ShaderNodeNewGeometry');sp=nd('ShaderNodeSeparateXYZ');ln(geo.outputs['Position'],sp.inputs[0]);at={n:nd('ShaderNodeVertexColor',layer_name=n) for n in('Col','Mk','Su')};su=nd('ShaderNodeSeparateColor');ln(at['Su'].outputs[0],su.inputs[0]);mk=nd('ShaderNodeSeparateColor');ln(at['Mk'].outputs[0],mk.inputs[0]);TW=nd('ShaderNodeValue');TH=nd('ShaderNodeValue')
def noise(kx,ky,det=3,ro=.55,seed=0): # goes round: the left edge meets the right one
  u=math_('MULTIPLY',math_('DIVIDE',sp.outputs[0],TW.outputs[0]),6.283185);v=math_('MULTIPLY',math_('DIVIDE',sp.outputs[1],TH.outputs[0]),6.283185);c=nd('ShaderNodeCombineXYZ')
  rx=math_('DIVIDE',math_('MULTIPLY',TW.outputs[0],kx),6.283185);ry=math_('DIVIDE',math_('MULTIPLY',TH.outputs[0],ky),6.283185)
  ln(math_('ADD',math_('MULTIPLY',math_('COSINE',u),rx),seed*7.3),c.inputs[0]);ln(math_('MULTIPLY',math_('SINE',u),rx),c.inputs[1]);ln(math_('MULTIPLY',math_('COSINE',v),ry),c.inputs[2]);n=nd('ShaderNodeTexNoise',noise_dimensions='4D');ln(c.outputs[0],n.inputs['Vector']);ln(math_('MULTIPLY',math_('SINE',v),ry),n.inputs['W']);n.inputs['Scale'].default_value=1;n.inputs['Detail'].default_value=det;n.inputs['Roughness'].default_value=ro;return n.outputs[0]
fine=noise(42,42,2,.7,1);mid=noise(5,5,4,.6,2);strk=noise(11,.9,3,.6,3);spk=noise(95,95,1,.5,4)
ao=nd('ShaderNodeAmbientOcclusion',samples=6);ao.inputs['Distance'].default_value=.55;ao2=nd('ShaderNodeAmbientOcclusion',samples=6);ao2.inputs['Distance'].default_value=.05
def mr(v,a,b,c,d):
  n=nd('ShaderNodeMapRange');ln(v,n.inputs[0])
  for i,q in enumerate((a,b,c,d)):n.inputs[i+1].default_value=q
  return n.outputs[0]
spv=math_('ADD',1,math_('MULTIPLY',math_('ADD',math_('SUBTRACT',spk,.5),math_('MULTIPLY',math_('SUBTRACT',fine,.5),.8)),math_('MULTIPLY',su.outputs[0],3.2)))
stv=math_('SUBTRACT',1,math_('MULTIPLY',math_('ADD',math_('MULTIPLY',mr(strk,.46,.72,0,1),.34),math_('MULTIPLY',mr(mid,.42,.75,0,1),.20)),su.outputs[1]))
aov=math_('POWER',ao.outputs['AO'],.85);cav=mr(ao2.outputs['AO'],.25,.85,.62,1.)
mul=math_('MULTIPLY',math_('MULTIPLY',spv,stv),math_('MULTIPLY',aov,cav));vm=nd('ShaderNodeVectorMath',operation='SCALE');ln(at['Col'].outputs[0],vm.inputs[0]);ln(mul,vm.inputs['Scale'])
# dirt is brown, not grey
dv=nd('ShaderNodeMix',data_type='RGBA',blend_type='MULTIPLY');ln(math_('MULTIPLY',math_('SUBTRACT',1,stv),1.4,cl=True),dv.inputs[0]);ln(vm.outputs[0],dv.inputs[6]);dv.inputs[7].default_value=(1,.90,.76,1)
gm=nd('ShaderNodeGamma');gm.inputs[1].default_value=1/2.2;ln(dv.outputs[2],gm.inputs[0])
bv=nd('ShaderNodeBevel',samples=6);bv.inputs['Radius'].default_value=.011;bp=nd('ShaderNodeBump');bp.inputs['Distance'].default_value=.02;ln(math_('ADD',math_('MULTIPLY',spk,.35),math_('ADD',math_('MULTIPLY',fine,.5),math_('MULTIPLY',mid,.25))),bp.inputs['Height']);ln(su.outputs[2],bp.inputs['Strength']);ln(bv.outputs[0],bp.inputs['Normal']);sn=nd('ShaderNodeSeparateXYZ');ln(bp.outputs[0],sn.inputs[0])
hc=nd('ShaderNodeCombineXYZ');ln(math_('ADD',math_('MULTIPLY',sn.outputs[0],.5),.5),hc.inputs[0]);ln(math_('ADD',math_('MULTIPLY',sn.outputs[1],.5),.5),hc.inputs[1]);ln(math_('ADD',1,math_('DIVIDE',sp.outputs[2],DEEP),cl=True),hc.inputs[2])
em=nd('ShaderNodeEmission');ou=nd('ShaderNodeOutputMaterial');ln(em.outputs[0],ou.inputs[0]);SRC=dict(c=gm.outputs[0],h=hc.outputs[0],m=at['Mk'].outputs[0])
cam=bpy.data.cameras.new('c');cam.type='ORTHO';cam.sensor_fit='HORIZONTAL';co=bpy.data.objects.new('c',cam);SC.collection.objects.link(co);SC.camera=co
def shot(p,path,smp):
  ln(SRC[p],em.inputs[0]);SC.cycles.samples=smp;SC.render.filepath=path;bpy.ops.render.render(write_still=True)
info=[]
for i,(name,W,H,f,rect,gls) in enumerate(M):
  info.append([name,W,H,rect,gls])
  if ONLY is not None and i not in ONLY:continue
  me=build(W,H,f);me.materials.append(mt);O=[]
  for a in(-1,0,1):
    for b in(-1,0,1):o=bpy.data.objects.new('t',me);o.location=(a*W,b*H,0);SC.collection.objects.link(o);O.append(o)
  TW.outputs[0].default_value=W;TH.outputs[0].default_value=H;co.location=(W/2,H/2,5);cam.ortho_scale=W;SC.render.pixel_aspect_x=1;SC.render.pixel_aspect_y=1
  # square picture of an oblong tile: stretch the pixels
  if H>W:SC.render.pixel_aspect_y=H/W
  else:SC.render.pixel_aspect_x=W/H
  cam.sensor_fit='HORIZONTAL';cam.ortho_scale=W;
  for p,s in(('c',40),('h',24),('m',8)):shot(p,f'{OUT}/{i:02d}{p}.png',s)
  for o in O:bpy.data.objects.remove(o)
  print('tile',i,name,len(me.polygons),flush=True)
json.dump(info,open(OUT+'/info.json','w'))
