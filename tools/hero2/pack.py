# usage: pack.py out.js [lod shares] : cuts the labelled mesh into rig parts, in part-local space
import numpy as np,json,sys,subprocess
exec(open('seg.py').read().split("if __name__")[0]);exec(open('soft.py').read());JF=J
N0=np.fromfile(D+'NORMAL.f32','<f4').reshape(-1,3);N=np.stack([N0[:,2],N0[:,1],-N0[:,0]],1);v=lambda *a:np.array(a,float)
K=13.1;O0=v(0,.115,0);off=v(0,-.3,.1);HIP=v(.075,.115,-.004);KNEE=v(.107,-.112,.02);ANK=v(.145,-.414,.03);SH=v(.122,.322,.01);EL=v(.25,.285,-.008);WR=v(.384,.206,-.1);NK=v(0,.385,0)
def basis(a,b,fwd):
  Y=a-b;l=np.linalg.norm(Y);Y/=l;Z=-fwd;X=np.cross(Y,Z);X/=np.linalg.norm(X);Z=np.cross(X,Y);return np.stack([X,Y,Z]),l
F=v(0,0,-1);out={};S3=lambda a,b,c:v(a,b,c)
def yaw(a):c,s=np.cos(a),np.sin(a);return np.array([[c,0,-s],[0,1,0],[s,0,c]])
def roll(a):c,s=np.cos(a),np.sin(a);return np.array([[c,-s,0],[s,c,0],[0,0,1]])
turn=lambda d:v(np.sin(np.radians(d)),0,-np.cos(np.radians(d)))   # which way each piece of the leg faces in the sculpt
I3=np.eye(3);spec={'pelvis':(I3,O0,K,off),'chest':(I3,O0,K,off),'head':(I3,NK,K,0)}
TH,SN,UA,FA=3.12,3.88,1.85,2.3
R,l1=basis(HIP,KNEE,turn(3));spec['thigh']=(R,HIP,S3(K,TH/l1,K),0);R,l2=basis(KNEE,ANK,turn(13));spec['shin']=(R,KNEE,S3(K,SN/l2,K),0);spec['foot']=(yaw(-np.radians(22)),ANK,K,0)
R,l3=basis(SH,EL,F);spec['uarm']=(R,SH,S3(K,UA/l3,K),0);R,l4=basis(EL,WR,F);spec['farm']=(R,EL,S3(K,FA/l4,K),0);spec['pad']=(roll(-.12),SH,K,0)
J=lambda p:((p-O0)*K+off).round(3).tolist()
meta={'nrm':1,'th':TH,'sn':SN,'ua':UA,'fa':FA,'hip':J(HIP),'sh':J(SH),'head':J(NK),'ankle':(ANK[1]+.49)*K};print(meta,TH/l1,SN/l2,UA/l3,FA/l4)
blob=b'';parts=[]
C_={};TK={}   # share at which each part ends: under .5 the neighbours overlap a little
for q,(R,o0,s,t) in spec.items():
  for sd in ((0,) if q in('pelvis','chest','head') else (-1,1)):
    M=np.diag([1. if sd>=0 else -1.,1,1]);P_,N_,U_,f=C_[q] if q in C_ else C_.setdefault(q,clip(names.index(q),TK.get(q,.3)))
    if sd:f=f[np.sign(P_[f][:,:,0].mean(1))==sd]
    us,iv=np.unique(f,return_inverse=True);p=P_[us]@M;nn=N_[us]@M
    p=((p-o0)@R.T)*s+t;nn=nn@R.T/s;nn/=np.maximum(np.linalg.norm(nn,axis=1),1e-9)[:,None];p=p@M;nn=nn@M;f=iv.reshape(-1,3)
    h={'n':q+({0:'',-1:'L',1:'R'}[sd]),'v':len(p),'f':len(f)};parts.append(h);print(h,p.min(0).round(2),p.max(0).round(2))
    blob+=p.astype('<f4').tobytes()+nn.astype('<f4').tobytes()+U_[us].astype('<f4').tobytes()+f.astype('<u4').tobytes()
open('parts.bin','wb').write(blob);json.dump({'meta':meta,'parts':parts},open('parts.json','w'))
subprocess.check_call(['node','simp.mjs','.',sys.argv[1]])
