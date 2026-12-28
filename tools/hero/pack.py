# usage: pack.py out.js  : cuts the labelled mesh into rig parts, in part-local space
import numpy as np,json,sys,subprocess
exec(open('seg.py').read().split("np.save('lab.npy'")[0])
N0=np.fromfile(D+'NORMAL.f32','<f4').reshape(-1,3);N=np.stack([N0[:,2],N0[:,1],-N0[:,0]],1);v=lambda *a:np.array(a,float)
K=14.4;HIP=v(.076,.07,-.02);KNEE=v(.122,-.15,.008);ANK=v(.148,-.43,-.004);SH=v(.142,.305,.006);EL=v(.262,.268,-.004);WR=v(.402,.244,-.07);AK=K*1.1
def basis(a,b,fwd):
  Y=a-b;l=np.linalg.norm(Y);Y/=l;Z=-fwd;X=np.cross(Y,Z);X/=np.linalg.norm(X);Z=np.cross(X,Y);return np.stack([X,Y,Z]),l
F=v(0,0,-1);out={}
def yaw(a):c,s=np.cos(a),np.sin(a);return np.array([[c,0,-s],[0,1,0],[s,0,c]])
def roll(a):c,s=np.cos(a),np.sin(a);return np.array([[c,-s,0],[s,c,0],[0,0,1]])
W_=.46 # the sculpt stands with its toes turned out by this much; the legs are turned back to face front
LF=v(np.sin(W_),0,-np.cos(W_));KT=12.6;KX=13.4;S3=lambda x,y,z:v(x,y,z)
off=v(0,-.3,.15)
spec={'pelvis':(np.eye(3),v(0,.07,0),S3(12.2,KT,12.2),off),'chest':(np.eye(3),v(0,.07,0),S3(KX,KT,12.6),off),'head':(np.eye(3),v(0,.39,-.025),K,0)}
R,l1=basis(HIP,KNEE,LF);TH,SN,UA,FA=3.22,3.68,1.95,2.12
spec['thigh']=(R,HIP,S3(12.9,TH/l1,12.9),0);R,l2=basis(KNEE,ANK,LF);spec['shin']=(R,KNEE,S3(13.2,SN/l2,13.2),0);spec['foot']=(yaw(-W_),ANK,S3(13.4,14.4,14.0),0)
R,l3=basis(SH,EL,F);spec['uarm']=(R,SH,S3(13.6,UA/l3,13.6),0);R,l4=basis(EL,WR,F);spec['farm']=(R,EL,S3(13.4,FA/l4,13.4),0);spec['pad']=(roll(-.3),SH,14.0,0)
J=lambda p:((p-v(0,.07,0))*S3(KX,KT,12.6)+off).round(3).tolist()
meta={'th':TH,'sn':SN,'ua':UA,'fa':FA,'hip':J(HIP),'sh':J(SH),'head':J(v(0,.39,-.025)),'ankle':(ANK[1]+.4978)*14.4};print(meta)
blob=b'';parts=[]
P=P.copy();bp=(lab==names.index('chest'));bv=np.unique(I[bp]);z0=.062;m_=P[bv,2]>z0;P[bv[m_],2]=z0+(P[bv[m_],2]-z0)*.74 # a shallower pack
for q,(R,o0,s,t) in spec.items():
  for sd in ((0,) if q in('pelvis','chest','head') else (-1,1)):
    M=np.diag([1. if sd>=0 else -1.,1,1]);sel=lab==names.index(q)
    if sd:sel=sel&(np.sign(x)==sd)
    f=I[sel];us,iv=np.unique(f,return_inverse=True);p=P[us]@M;nn=N[us]@M
    p=((p-o0)@R.T)*s+t;nn=nn@R.T/s;nn/=np.maximum(np.linalg.norm(nn,axis=1),1e-9)[:,None];p=p@M;nn=nn@M;f=iv.reshape(-1,3)
    h={'n':q+({0:'',-1:'L',1:'R'}[sd]),'v':len(p),'f':len(f)};parts.append(h);print(h,p.min(0).round(2),p.max(0).round(2))
    blob+=p.astype('<f4').tobytes()+nn.astype('<f4').tobytes()+U[us].astype('<f4').tobytes()+f.astype('<u4').tobytes()
open('parts.bin','wb').write(blob);json.dump({'meta':meta,'parts':parts},open('parts.json','w'))
subprocess.check_call(['node','simp.mjs',sys.argv[1]])
