import numpy as np
from PIL import Image
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra,connected_components
D='h1/';P0=np.fromfile(D+'POSITION.f32','<f4').reshape(-1,3);I=np.fromfile(D+'idx.u32','<u4').reshape(-1,3);U=np.fromfile(D+'TEXCOORD_0.f32','<f4').reshape(-1,2)
T=np.asarray(Image.open(D+'img0').convert('RGB').resize((2048,2048),Image.LANCZOS)).astype('f4')
P=np.stack([P0[:,2],P0[:,1],-P0[:,0]],1)
A,B,C=P[I[:,0]],P[I[:,1]],P[I[:,2]];ce=(A+B+C)/3;nr=np.cross(B-A,C-A);ar=np.linalg.norm(nr,axis=1);n=nr/np.maximum(ar,1e-12)[:,None]
uc=U[I].mean(1);px=T[np.clip((uc[:,1]*2048).astype(int),0,2047),np.clip((uc[:,0]*2048).astype(int),0,2047)];lum=px.mean(1);drk=lum<70
x,y,z=ce.T;ax=np.abs(x);fz=-z
def view(col,u,s,dx,sd,W,R,y0=-.5,y1=.5,N=3000000):
  r=np.random.default_rng(1);kk=r.choice(len(I),N,p=ar/ar.sum());bb=r.random((N,2)).astype('f4');g=bb.sum(1)>1;bb[g]=1-bb[g];p=A[kk]+(B-A)[kk]*bb[:,:1]+(C-A)[kk]*bb[:,1:]
  c=col[kk]*np.clip(.55+.4*(n[kk][:,dx]*sd)+.25*n[kk][:,1],.25,1.2)[:,None];X=((p[:,u]*s-W[0])*R).astype(int);Y=((y1-p[:,1])*R).astype(int);ww=int((W[1]-W[0])*R);hh=int((y1-y0)*R);o=(X>=0)&(X<ww)&(Y>=0)&(Y<hh)&(n[kk][:,dx]*sd>-.1);q=np.argsort((p[:,dx]*sd)[o]);im=np.full((hh,ww,3),25,np.uint8);im[Y[o][q],X[o][q]]=np.clip(c[o][q],0,255)
  for g in np.arange(-.5,.51,.05):
    m=.75 if abs(round(g*20)%2)==0 else .87
    if W[0]<g<W[1]:im[:,int((g-W[0])*R)]=im[:,int((g-W[0])*R)]*m+ (1-m)*np.array([255,60,60])
    if y0<g<y1:im[int((y1-g)*R)]=im[int((y1-g)*R)]*m+(1-m)*np.array([255,60,60])
  return im
