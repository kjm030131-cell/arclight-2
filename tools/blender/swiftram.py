# swiftram.py : the cylinders across the SWIFT's joints. Each is cut to the joint it works: how near and how far its two pins come is worked out first, the barrel is as long as the
# short end allows, and the rod long enough to stay in it at the long end. Nothing is stretched: the rod slides. What does not fit before the pin sticks out behind it, as on a digger
import mech;from mech import *
from swiftplate import BIG
def turned(p,a,ax):
  x,y,z=p;c,s=math.cos(a),math.sin(a);return V((x,y*c-z*s,y*s+z*c)) if ax=='x' else V((x*c-y*s,x*s+y*c,z))
# finished size, right side: letter, part with the barrel, pin, part with the rod, pin, joint seen from the first part, from, to, axis, thickness, which way the lugs reach for the bone
def table(TH,SN,UA,HIP,SH,HEAD):
  return [('A','thigh',(.25,-2.28,.56),'shin',(.25,-.22,.48),(0,-TH,0),-1.95,0,'x',1.0),('A','thigh',(-.25,-2.28,.56),'shin',(-.25,-.22,.48),(0,-TH,0),-1.95,0,'x',1.0),
   ('B','shin',(.22,-3.45,.48),'foot',(.20,-.05,.52),(0,-SN,0),-.9,.8,'x',.85),('B','shin',(-.22,-3.45,.48),'foot',(-.20,-.05,.52),(0,-SN,0),-.9,.8,'x',.85),
   ('C','uarm',(0,-1.38,-.42),'farm',(0,-.05,-.46),(0,-UA,0),0,2.2,'x',.80),('D','pelvis',(.45,-.50,-.46),'thigh',(-.18,-.90,-.66),(HIP,-.3,0),-.9,1.3,'x',.90),
   ('E','chest',(1.02,3.62,.66),'pad',(.10,-.30,.52),tuple(SH),-.45,1.1,'z',.62),('F','chest',(.26,3.66,.40),'head',(.16,-.14,.30),tuple(HEAD),-.5,.5,'x',.42)]
def span(A,B,o,lo,hi,ax):
  L=[(turned(B,lo+(hi-lo)*t/48,ax)+V(o)-V(A)).length for t in range(49)];return min(L),max(L)
def one(c,lo,hi,k):
  s='ram'+c;r='ramr'+c;R=.105*k;f=lo-.20*k;rl=hi-f+.16*k;b=max(.16*k,rl-f+.04)
  lath(s,'IDDIIDDDDIISSI',[(0,-b),(R*.8,-b+.01),(R*1.0,-b+.05),(R,-.16*k),(R*1.28,-.13*k),(R*1.28,.13*k),(R,.16*k),(R,f*.52),(R*1.12,f*.53),(R*1.12,f*.60),(R,f*.61),(R,f-.14*k),(R*1.22,f-.13*k),(R*1.22,f),(R*.62,f)],ax='z',k=20)
  for q in(1,-1):cyl(s,'T',R*.62,.10*k,(q*R*1.5,0,0),'x',14,.01) # the trunnion it swings in
  tube(s,'H',[(0,R*1.05,-b*.6),(0,R*1.55,-b*.2),(0,R*1.5,f*.4),(0,R*1.05,f-.18*k)],.022*k+.008,8,4);cyl(s,'O',.040*k,.05,(0,R*1.1,f-.18*k),'y',10,.006)
  lath(r,'ITTTTI',[(0,-.02),(R*.56,.10*k),(R*.56,.16*k),(R*.56,rl*.5),(R*.56,rl-.03),(R*.5,rl),(0,rl)],ax='z',k=18);lath(r,'IIIII',[(R*.35,-R*.55),(R*.95,-R*.5),(R*1.0,0),(R*.95,R*.5),(R*.35,R*.55)],ax='x',k=18);cyl(r,'T',R*.42,R*2.5,(0,0,0),'x',14,.01)
def lug(n,p,k):
  """two cheeks from the bone out to the pin"""
  # these are built after the parts got their finished size, so the pin is where the cylinder ends
  o=V(mech.PIVOT.get(n,(0,0,0)));R=.13*k;p=V(p);c=V((p.x*(.75 if n not in('chest','pelvis') else .9),p.y,p.z*.25))
  for s in(1,-1):
    x=s*.185*k;P=[]
    for i in range(7):a=-PI/2+PI*i/6;d=V((0,0,math.copysign(1,p.z)));u=V((0,1,0));P+=[p+V((x+q,0,0))+d*(math.cos(a)*R)+u*(math.sin(a)*R) for q in(-.03,.03)]
    for e in(1,-1):P+=[c+V((x*.9+q,e*R*1.7,0)) for q in(-.04,.04)]
    bm=hull(P);paint(bm,'D');mill(bm,.012,1)
    for v in bm.verts:v.co=v.co-o
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces);emit(n,bm,None,1)
  return
def build(dim,want=None):
  out=[];seen=set()
  for c,a,p,b,q,o,lo,hi,ax,k in table(*dim):
    l,h=span(p,q,o,lo,hi,ax)
    if c not in seen:seen.add(c);one(c,l,h,k);print('ram',c,a,b,round(l,2),round(h,2))
    if not want or a in want:lug(a,p,k)
    if not want or b in want:lug(b,q,k)
    out.append([a,list(p),b,list(q),c,round(l,3),round(h,3)])
  return out
