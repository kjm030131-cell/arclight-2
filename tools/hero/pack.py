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
spec={'pelvis':(np.eye(3),v(0,.07,0),K,v(0,-.3,.2)),'chest':(np.eye(3),v(0,.07,0),K,v(0,-.3,.2)),'head':(np.eye(3),v(0,.39,-.025),K,v(0,0,0))}
R,l1=basis(HIP,KNEE,F);spec['thigh']=(R,HIP,K,0);R,l2=basis(KNEE,ANK,F);spec['shin']=(R,KNEE,K,0);spec['foot']=(yaw(.2),ANK,K,0)
R,l3=basis(SH,EL,F);spec['uarm']=(R,SH,AK,0);R,l4=basis(EL,WR,F);spec['farm']=(R,EL,AK,0);spec['pad']=(roll(-.3),SH,AK,0)
off=v(0,-.3,.2);J=lambda p:((p-v(0,.07,0))*K+off).round(3).tolist()
meta={'th':l1*K,'sn':l2*K,'ua':l3*AK,'fa':l4*AK,'hip':J(HIP),'sh':J(SH),'head':J(v(0,.39,-.025)),'ankle':(ANK[1]+.4978)*K};print(meta)
blob=b'';parts=[]
for q,(R,o0,s,t) in spec.items():
  for sd in ((0,) if q in('pelvis','chest','head') else (-1,1)):
    M=np.diag([1. if sd>=0 else -1.,1,1]);sel=lab==names.index(q)
    if sd:sel=sel&(np.sign(x)==sd)
    f=I[sel];us,iv=np.unique(f,return_inverse=True);p=P[us]@M;nn=N[us]@M
    p=((p-o0)@R.T)*s+t;nn=nn@R.T;p=p@M;nn=nn@M;f=iv.reshape(-1,3)
    h={'n':q+({0:'',-1:'L',1:'R'}[sd]),'v':len(p),'f':len(f)};parts.append(h);print(h,p.min(0).round(2),p.max(0).round(2))
    blob+=p.astype('<f4').tobytes()+nn.astype('<f4').tobytes()+U[us].astype('<f4').tobytes()+f.astype('<u4').tobytes()
open('parts.bin','wb').write(blob);json.dump({'meta':meta,'parts':parts},open('parts.json','w'))
subprocess.check_call(['node','simp.mjs',sys.argv[1]])
