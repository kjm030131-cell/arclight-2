import math
# swiftclash.py : does any armour of the SWIFT go through any other while it moves? swift.py x poses.json [pair,pair]
# poses.json comes from the game itself (tests/swiftposes.js): for every moment of every motion the place of every piece. Armour that belongs to different limbs is laid at these
# places and every face is tried against every face. What is told: how long the seam is where the two cut each other
import json,numpy as np
from mathutils import Matrix,Vector as V
from mathutils.bvhtree import BVHTree as B
def run(N,PIV,path,only=None,least=.18):
  d=json.load(open(path));d=json.loads(d) if isinstance(d,str) else d;G={}
  for n,T in N.items():
    if n[-1]!='!' or n[:-1].endswith('2'):continue
    P=np.array([tuple(p[0]) for _,t,_ in T for p in t]);G[n[:-1]]=(P,[(3*i,3*i+1,3*i+2) for i in range(len(T))])
  worst={};hits={}
  import os;pre=tuple(os.environ.get('POSE','').split(','))
  for pose,L in d['poses'].items():
    if not pose.startswith(pre):continue
    W=[]
    for n,s,b,m,vis in L:
      if not vis or n not in G or n.startswith('gear') or b in('',):continue
      M=np.array(m).reshape(4,4).T;P=G[n][0]*(s,1,1);P=P@M[:3,:3].T+M[:3,3];W.append((n,s,b,P,P.min(0),P.max(0),[None]))
    tr=lambda w:w[6].__setitem__(0,w[6][0] or B.FromPolygons(w[3].tolist(),G[w[0]][1])) or w[6][0]
    for i,a in enumerate(W):
      for c in W[:i]:
        if a[2]==c[2] or (a[4]>c[5]).any() or (c[4]>a[5]).any():continue
        if {a[2][:-1],c[2][:-1]}=={'hand','farm'} and a[2][-1]==c[2][-1]:continue
        k=' x '.join(sorted((a[0]+'LR'[a[1]>0],c[0]+'LR'[c[1]>0])))
        if only and k not in only:continue
        o=tr(a).overlap(tr(c))
        if not o:continue
        I=[i for i,_ in o];J=[j for _,j in o];Q=a[3].reshape(-1,3,3)[I];R=c[3].reshape(-1,3,3)[J];lo=np.maximum(Q.min(1),R.min(1));hi=np.minimum(Q.max(1),R.max(1));e=(hi.max(0)-lo.min(0));l=float(np.linalg.norm(e))
        if l<least:continue
        hits.setdefault(k,{})[pose]=(round(l,2),[round(float(x),1) for x in (hi.max(0)+lo.min(0))/2])
  for k,h in sorted(hits.items(),key=lambda q:-max(v[0] for v in q[1].values())*len(q[1])):
    w=max(h,key=lambda p:h[p][0]);print('CLASH',k.ljust(28),len(h),'poses, worst',w,*h[w],'|',' '.join(f'{p}:{v[0]}' for p,v in sorted(h.items(),key=lambda q:-q[1][0])[1:5]))
  print('poses',len(d['poses']),'pairs',len(hits))

def jets(N,PIV,path,BELL,VERN):
  """every flame: does it leave its nozzle into free air? A line from the middle of each mouth and four from its rim, against the whole machine"""
  d=json.load(open(path));d=json.loads(d) if isinstance(d,str) else d;G={}
  for n,T in N.items():
    k=n.rstrip('!?')
    if n[-1]=='?' or k.endswith('2') or n.startswith('gear'):continue
    G.setdefault(k,[]).append((np.array([tuple(p[0]) for _,t,_ in T for p in t]),len(T)))
  import os;pre=tuple(os.environ.get('POSE','stand,fly,hover,slide,morph,jet').split(','));R={}
  for pose,L in d['poses'].items():
    if not pose.startswith(pre):continue
    P=[];own=[];at=[]
    for n,s,b,m,vis in L:
      M=np.array(m).reshape(4,4).T
      if b:at.append((n,s,b,M))
      if not vis or n not in G:continue
      for q,k in G[n]:P.append((q*(s,1,1))@M[:3,:3].T+M[:3,3]);own+=[n+'LR'[s>0]]*k
    P=np.concatenate(P);t=B.FromPolygons(P.tolist(),[(3*i,3*i+1,3*i+2) for i in range(len(own))])
    for main,LS in((1,BELL),(0,VERN)):
      for i,(n,x,y,z,a,b_,c,r,mir) in enumerate(LS):
        if n.endswith('2') or n.startswith('bit'):continue
        for n2,s,b,M in at:
          if n2!=n:continue
          for e in((1,-1) if mir else (1,)):
            p=V(M[:3,:3]@np.array([x*s*e,y,z])+M[:3,3]);w=V(M[:3,:3]@np.array([a*s*e,b_,c])).normalized();u=w.orthogonal().normalized();v=w.cross(u);F=r*(9 if main else 6);near=t.find_nearest(p,r*1.6)[0];bad=[]
            for o in(V((0,0,0)),u*.6,-u*.6,v*.6,-v*.6):
              h=t.ray_cast(p+o*r+w*(.10+r*.25),w,F)
              if h[0] is not None:bad.append((h[3],own[h[2]]))
            k=('MAIN ' if main else 'small ')+n+'LR'[s*e>0]+f' #{i}'
            if near is None:R.setdefault(k,{}).setdefault('NO NOZZLE',[]).append(pose)
            if len(bad)>=2:q=min(bad);R.setdefault(k,{}).setdefault('into '+q[1],[]).append(f'{pose}:{q[0]:.1f}/{F:.1f}')
  for k,h in sorted(R.items()):
    for q,l in h.items():print('JET',k.ljust(24),q.ljust(20),len(l),' '.join(l[:6]))
  print('jets done',len(BELL),'bells',len(VERN),'small')

DEEP={'chest':(.40,lambda p:p.z<-.15 and .1<abs(p.x)<1.75 and 1.9<p.y<(3.95 if abs(p.x)<.9 else 2.95)),'pelvis.sks':(.30,lambda p:True),'chest.hatch':(.35,lambda p:True),'chest.step':(.35,lambda p:True),'foot':(.25,lambda p:p.z<-.2 and p.y<.1),'foot.toe':(.25,lambda p:True)}
def tuck(N,PIV,deep=.075,tell=False):
  """heads of bolts and corners of ribs that just come through the armour of their own part are pressed back under it. What comes through further is meant to, or is told"""
  base={}
  for n in N:base.setdefault(n.rstrip('!?').split('.')[0],[]).append(n)
  for part,K in base.items():
    for alt in(0,1):
      if part in('gear','gear2','bit'):continue
      A=[n for n in K if n[-1]=='!' and n[:-1].endswith('2')==bool(alt)];Fr=[n for n in K if n[-1] not in '!?' and n.endswith('2')==bool(alt)]
      if not A or not Fr:continue
      P=[];[P.extend(tuple(q[0]+V(PIV.get(n[:-1].rstrip('2') if alt else n[:-1],(0,0,0)))) for q in t) for n in A for _,t,_ in N[n]];t=B.FromPolygons(P,[(3*i,3*i+1,3*i+2) for i in range(len(P)//3)])
      for n in Fr:
        o=V(PIV.get(n.rstrip('2') if alt else n,(0,0,0)));T=N[n]
        if not T:continue
        f=B.FromPolygons([tuple(q[0]+o) for _,x,_ in T for q in x],[(3*i,3*i+1,3*i+2) for i in range(len(T))]);hit={i for i,_ in f.overlap(t)};mv={};far={}
        for i in hit:
          for q in T[i][1]:
            k=tuple(round(c,4) for c in q[0])
            if k in mv:continue
            c,w,_,d=t.find_nearest(q[0]+o,.4)
            if c is None:continue
            h=(q[0]+o-c).dot(w)
            if h<=.0005:continue
            if d<=deep and h>d*.5:mv[k]=c-w*.018-o
            else:far.setdefault(T[i][0],[]).append((round(d,2),tuple(round(x,1) for x in q[0]+o)))
        d2=DEEP.get(n.rstrip('2') if alt else n)
        if d2: # bones that stand well out of the front of a plate: every corner, not only where they cross it
          for _,x,_ in T:
            for q in x:
              k=tuple(round(c,4) for c in q[0]);p=q[0]+o
              if not d2[1](p):continue
              c,w,_,d=t.find_nearest(p,d2[0])
              if c is None:continue
              h=(p-c).dot(w)
              if h>.0005 and h>d*.72 and w.x*c.x+w.z*c.z>.15*math.hypot(c.x,c.z):mv[k]=c-w*.03-o
        if mv:N[n]=[(m,[(mv.get(tuple(round(c,4) for c in q[0]),q[0]),*q[1:]) for q in x],g) for m,x,g in T]
        if tell:print('TUCK',n,'pressed in',len(mv),'| through:',{m:(len(l),max(l)) for m,l in far.items()})
def place(N,PIV,path,ids,host,cands,poses,step=1,top=8):
  """where can a store hang? Every place in cands [(x,y,z,pitch,yaw)] on the part `host` is tried in every pose: how deep and how often it cuts into the rest of the machine"""
  from mathutils import Euler
  d=json.load(open(path));d=json.loads(d) if isinstance(d,str) else d;G={}
  for n,T in N.items():
    k=n.rstrip('!?')
    if n[-1]=='?' or k.endswith('2') or n[:3]=='ram':continue
    G.setdefault(k,[]).extend(tuple(p[0]) for _,t,_ in T for p in t)
  G={k:np.array(v) for k,v in G.items()};S={i:(np.concatenate([G[i]]),) for i in ids};L=[(p,q) for p,q in d['poses'].items() if p.startswith(tuple(poses))][::step];W=[]
  for pose,Q in L:
    H=None;P=[]
    for n,s,b,m,vis in Q:
      if b==host:H=np.array(m).reshape(4,4).T if H is None and n==host.rstrip('LR') or n==host.rstrip('LR') else H
    if H is None:continue
    Hi=np.linalg.inv(H)
    for n,s,b,m,vis in Q:
      if not vis or n not in G or n[:4]=='gear':continue
      M=Hi@np.array(m).reshape(4,4).T;p=(G[n]*(s,1,1))@M[:3,:3].T+M[:3,3];P.append((n+'LR'[s>0],p,p.min(0),p.max(0),[None]))
    W.append((pose,P))
  for i in ids:
    R=[]
    for c in cands:
      x,y,z,a,w=c;M=np.array(Euler((a,w,0)).to_matrix());s=S[i][0]@M.T+np.array((x,y,z));lo,hi=s.min(0),s.max(0);t=B.FromPolygons(s.tolist(),[(3*j,3*j+1,3*j+2) for j in range(len(s)//3)]);tot=0;by={}
      for pose,P in W:
        for n,p,a0,a1,tr in P:
          if (a0>hi).any() or (a1<lo).any():continue
          if tr[0] is None:tr[0]=B.FromPolygons(p.tolist(),[(3*j,3*j+1,3*j+2) for j in range(len(p)//3)])
          o=t.overlap(tr[0])
          if not o:continue
          A=s.reshape(-1,3,3)[[q for q,_ in o]];C=p.reshape(-1,3,3)[[q for _,q in o]];e=np.minimum(A.max(1),C.max(1)).max(0)-np.maximum(A.min(1),C.min(1)).min(0);l=float(np.linalg.norm(e))
          if l>.15:tot+=l;b=by.setdefault(n,[0,0,'']);b[0]+=1;b[2]=pose if l>b[1] else b[2];b[1]=max(b[1],round(l,2))
      R.append((tot,c,by))
    R.sort(key=lambda q:q[0]);print('PLACE',i,host,'poses',len(W))
    for tot,c,by in R[:top]:print('  %7.1f'%tot,c,by,flush=True)
