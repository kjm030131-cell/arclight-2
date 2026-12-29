import numpy as np,json
from PIL import Image
V=[];Nn=[];Uu=[];Ff=[];S=[];o=0
SRC={'body':'/home/user/h4/B/','feet':'/home/user/h4/A/','head':'/home/user/h4/H10/'}
for i,n in enumerate(SRC):
  v,f=json.load(open(f'src/{n}_d.json'));b=np.fromfile(f'src/{n}_d.bin','<f4');V.append(b[:v*3].reshape(-1,3));Nn.append(b[v*3:v*6].reshape(-1,3));Uu.append(b[v*6:v*8].reshape(-1,2));Ff.append(b[v*8:].view('<u4').reshape(-1,3).astype(int)+o);S.append(np.full(f,i));o+=v
P=np.concatenate(V);N0=np.concatenate(Nn);U=np.concatenate(Uu);I=np.concatenate(Ff);src=np.concatenate(S)
T=[np.asarray(Image.open(d+'img0').convert('RGB').resize((2048,2048),Image.LANCZOS)).astype('f4') for d in SRC.values()]
A,B,C=P[I[:,0]],P[I[:,1]],P[I[:,2]];ce=(A+B+C)/3;nr=np.cross(B-A,C-A);ar=np.linalg.norm(nr,axis=1);n=nr/np.maximum(ar,1e-12)[:,None]
uc=U[I].mean(1);px=np.zeros((len(I),3),'f4')
for i,t in enumerate(T):m=src==i;px[m]=t[np.clip((uc[m,1]*2048).astype(int),0,2047),np.clip((uc[m,0]*2048).astype(int),0,2047)]
lum=px.mean(1);drk=lum<70;x,y,z=ce.T;ax=np.abs(x);fz=-z
def view(col,u,s,dx,sd,W,R,y0=-.58,y1=.5,NN=2500000,mask=None):
  r=np.random.default_rng(1);w=ar if mask is None else ar*mask;kk=r.choice(len(I),NN,p=w/w.sum());bb=r.random((NN,2)).astype('f4');g=bb.sum(1)>1;bb[g]=1-bb[g];p=A[kk]+(B-A)[kk]*bb[:,:1]+(C-A)[kk]*bb[:,1:]
  c=col[kk]*np.clip(.55+.4*(n[kk][:,dx]*sd)+.25*n[kk][:,1],.25,1.2)[:,None];X=((p[:,u]*s-W[0])*R).astype(int);Y=((y1-p[:,1])*R).astype(int);ww=int((W[1]-W[0])*R);hh=int((y1-y0)*R);o=(X>=0)&(X<ww)&(Y>=0)&(Y<hh)&(n[kk][:,dx]*sd>-.1);q=np.argsort((p[:,dx]*sd)[o]);im=np.full((hh,ww,3),25,np.uint8);im[Y[o][q],X[o][q]]=np.clip(c[o][q],0,255)
  for g in np.arange(-.6,.51,.05):
    m=.7 if abs(round(g*20)%2)==0 else .86
    if W[0]<g<W[1]:im[:,int((g-W[0])*R)]=im[:,int((g-W[0])*R)]*m+(1-m)*np.array([255,60,60])
    if y0<g<y1:im[int((y1-g)*R)]=im[int((y1-g)*R)]*m+(1-m)*np.array([255,60,60])
  return im
if __name__=='__main__':
  R=1400;Image.fromarray(np.concatenate([view(px,0,1,2,-1,(-.02,.36),R),view(px,2,-1,0,1,(-.17,.17),R),view(px,0,-1,2,1,(-.36,0.02),R)],1)).save('/tmp/look.jpg',quality=88)
