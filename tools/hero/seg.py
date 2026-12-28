import numpy as np
from PIL import Image
from scipy.sparse import coo_matrix,csr_matrix
from scipy.sparse.csgraph import dijkstra
D='h1/';P0=np.fromfile(D+'POSITION.f32','<f4').reshape(-1,3);I=np.fromfile(D+'idx.u32','<u4').reshape(-1,3);U=np.fromfile(D+'TEXCOORD_0.f32','<f4').reshape(-1,2)
T=np.asarray(Image.open(D+'img0').convert('RGB')).astype(float)
P=np.stack([P0[:,2],P0[:,1],-P0[:,0]],1)   # body axes: x right, y up, -z front
_,inv=np.unique(np.round(P*20000).astype(int),axis=0,return_inverse=True);J=inv.ravel()[I]
A,B,C=P[I[:,0]],P[I[:,1]],P[I[:,2]];ce=(A+B+C)/3;nr=np.cross(B-A,C-A);ar=np.linalg.norm(nr,axis=1);n=nr/np.maximum(ar,1e-12)[:,None]
uc=U[I].mean(1);px=T[np.clip((uc[:,1]*2048).astype(int),0,2047),np.clip((uc[:,0]*2048).astype(int),0,2047)];lum=px.mean(1);drk=lum<105
# dual graph
e=np.concatenate([J[:,[0,1]],J[:,[1,2]],J[:,[2,0]]]);f=np.tile(np.arange(len(I)),3);e.sort(1);k=e[:,0].astype(np.int64)*(J.max()+1)+e[:,1];o=np.argsort(k,kind='stable');k,f=k[o],f[o];m=k[1:]==k[:-1];a,b=f[:-1][m],f[1:][m]
d=ce[b]-ce[a];L=np.linalg.norm(d,axis=1)+1e-6;conc=np.clip(((n[a]*d).sum(1)-(n[b]*d).sum(1))/L,0,2) # >0 where the surface folds inward
w=L*(1+0)+.02*conc**1.0*(conc>.12)+.03*(drk[a]!=drk[b]);G=coo_matrix((np.r_[w,w],(np.r_[a,b],np.r_[b,a])),(len(I),)*2).tocsr()
x,y,z=ce.T;ax=np.abs(x);fz=-z
S={}
box=lambda x0,x1,y0,y1,f0=-1,f1=1:(ax>x0)&(ax<x1)&(y>y0)&(y<y1)&(fz>f0)&(fz<f1)
S['head']=box(0,.06,.41,.6,-.03,.12)&(y>.41)|box(0,.03,.385,.41,.06,.1)
S['chest']=box(0,.095,.2,.4,-.16,-.075)|box(0,.1,.24,.34,.06,.2)|box(0,.03,.17,.25)|box(0,.03,.36,.38,-.02,.05)|box(.08,.1,.3,.34)
S['pelvis']=box(0,.03,.03,.12)|box(.07,.11,.115,.165)&~drk
S['pad']=box(.13,.2,.36,.4)&~drk
S['uarm']=box(.19,.225,.27,.3)&~drk|box(.13,.15,.29,.31)&drk
S['farm']=box(.3,.35,.23,.3)|box(.36,.39,.23,.26)
S['hand']=box(.43,.6,.1,.3)
S['drop']=box(.15,.2,.41,.5)&drk
S['thigh']=box(.05,.13,-.08,.02)|box(.07,.09,.05,.08)&drk
S['shin']=box(.08,.15,-.35,-.22)|box(.1,.14,-.2,-.14,.04)&drk|box(.05,.18,-.155,-.145)&drk
S['shin']|=box(.092,.108,-.42,-.375)&~drk
S['foot']=box(.08,.3,-.5,-.46)|box(.12,.2,-.455,-.43,.0,.04)&~drk
names=list(S);far=np.full(len(I),9.);lab=np.zeros(len(I),int)
for i,q in enumerate(names):
  r=dijkstra(G,indices=np.nonzero(S[q])[0],min_only=True);t=r<far;far[t]=r[t];lab[t]=i
fixed=lambda q:names.index(q)
# rules that geometry alone cannot settle
lab[(lab==fixed('chest'))&(y<.148)&(ax<.06)&drk]=fixed('pelvis')
lab[(lab==fixed('pelvis'))&(y>.17)]=fixed('chest')
np.save('lab.npy',lab);np.save('ce.npy',ce)
for i,q in enumerate(names):print(q,(lab==i).sum(),ce[lab==i].min(0).round(3),ce[lab==i].max(0).round(3))
pal=np.array([[230,80,80],[80,160,230],[240,200,60],[120,220,120],[200,110,230],[250,140,40],[90,90,90],[255,0,255],[60,210,210],[170,230,60],[230,130,170]])
r=np.random.default_rng(1);kk=r.choice(len(I),2500000,p=ar/ar.sum());bb=r.random((len(kk),2));g=bb.sum(1)>1;bb[g]=1-bb[g];p=A[kk]+(B-A)[kk]*bb[:,:1]+(C-A)[kk]*bb[:,1:];R=900
def v(u,s,dx,sd,W):
  c=pal[lab[kk]]*np.clip(.5+.4*(n[kk][:,dx]*sd)+.25*n[kk][:,1],.2,1.1)[:,None]*np.where(drk[kk],.6,1)[:,None];X=((p[:,u]*s+W/2)*R).astype(int);Y=((.51-p[:,1])*R).astype(int);o=(X>=0)&(X<int(W*R));q=np.argsort((p[:,dx]*sd)[o]);im=np.zeros((int(1.02*R),int(W*R),3),np.uint8)+25;im[Y[o][q],X[o][q]]=np.clip(c[o][q],0,255);return im
Image.fromarray(np.concatenate([v(0,1,2,-1,1.02),v(2,-1,0,1,.36),v(0,-1,2,1,1.02)],1)).save('/tmp/seg.jpg',quality=85)
