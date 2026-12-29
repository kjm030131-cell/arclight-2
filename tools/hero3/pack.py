# usage: pack.py out.js : cuts the labelled mesh into rig parts, in part-local space
import numpy as np,json,sys,subprocess,os
exec(open('seg.py').read().split('\nif __name__')[0]);exec(open('soft.py').read());JF=J;U=np.load('uv.npy').astype('f4')
N=N0;v=lambda *a:np.array(a,float)
K=12.75;HIP=v(.092,.07,.0);KNEE=v(.122,-.143,.001);ANK=v(.165,-.477,.023);SH=v(.168,.288,.004);EL=v(.226,.175,.006);WR=v(.305,.061,-.046);NK=v(0,.318,.004);O0=v(0,.07,0);off=v(0,-.3,.1);SOLE=-.5615
def basis(a,b,fwd):
  Y=a-b;l=np.linalg.norm(Y);Y/=l;Z=-fwd;X=np.cross(Y,Z);X/=np.linalg.norm(X);Z=np.cross(X,Y);return np.stack([X,Y,Z]),l
F=v(0,0,-1);S3=lambda a,b,c:v(a,b,c)
def yaw(a):c,s=np.cos(a),np.sin(a);return np.array([[c,0,-s],[0,1,0],[s,0,c]])
def roll(a):c,s=np.cos(a),np.sin(a);return np.array([[c,-s,0],[s,c,0],[0,0,1]])
turn=lambda d:v(np.sin(np.radians(d)),0,-np.cos(np.radians(d)))
I3=np.eye(3);spec={'pelvis':(I3,O0,K,off),'chest':(I3,O0,K,off),'head':(I3,NK,K,0)}
R,l1=basis(HIP,KNEE,turn(4));TH=l1*K;spec['thigh']=(R,HIP,K,0);R,l2=basis(KNEE,ANK,turn(8));SN=l2*K;spec['shin']=(R,KNEE,K,0);spec['foot']=(yaw(-np.radians(13)),ANK,K,0)
UA,FA=1.9,2.2
R,l3=basis(SH,EL,F);spec['uarm']=(R,SH,S3(K,UA/l3,K),0);R,l4=basis(EL,WR,F);spec['farm']=(R,EL,S3(K,FA/l4,K),0);spec['pad']=(I3,SH,K,0)
Jt=lambda p:((p-O0)*K+off).round(3).tolist()
meta={'nrm':1,'glow':1,'th':TH,'sn':SN,'ua':UA,'fa':FA,'hip':Jt(HIP),'sh':Jt(SH),'head':Jt(NK),'ankle':(ANK[1]-SOLE)*K};print(meta,UA/l3/K,FA/l4/K)
blob=b'';parts=[];C_={}
for q,(R,o0,s,t) in spec.items():
  for sd in ((0,) if q in('pelvis','chest','head') else (-1,1)):
    M=np.diag([1. if sd>=0 else -1.,1,1]);P_,N_,U_,f=C_[q] if q in C_ else C_.setdefault(q,clip(names.index(q),.3))
    if sd:f=f[np.sign(P_[f][:,:,0].mean(1))==sd]
    us,iv=np.unique(f,return_inverse=True);p=P_[us]@M;nn=N_[us]@M
    p=((p-o0)@R.T)*s+t;nn=nn@R.T/s;nn/=np.maximum(np.linalg.norm(nn,axis=1),1e-9)[:,None];p=p@M;nn=nn@M;f=iv.reshape(-1,3)
    h={'n':q+({0:'',-1:'L',1:'R'}[sd]),'v':len(p),'f':len(f)};parts.append(h);print(h,p.min(0).round(2),p.max(0).round(2))
    blob+=p.astype('<f4').tobytes()+nn.astype('<f4').tobytes()+U_[us].astype('<f4').tobytes()+f.astype('<u4').tobytes()
open('parts.bin','wb').write(blob);json.dump({'meta':meta,'parts':parts},open('parts.json','w'))
subprocess.check_call(['node','simp.mjs','.',sys.argv[1]])
