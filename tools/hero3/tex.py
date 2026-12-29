# draws the three sets of pictures onto the one sheet
exec(open('look.py').read().split('\nif __name__')[0])
from scipy.ndimage import map_coordinates,distance_transform_edt
import time;t0=time.time();W=4096;V2=np.load('uv.npy').astype('f8');q=V2[I]*W-.5;o=U[I].astype('f8')
IM=[[np.asarray(Image.open(d+f'img{k}').convert('RGB')) for k in range(3)] for d in SRC.values()];print([a.shape for a in IM[0]],[a.shape for a in IM[2]])
e1=q[:,1]-q[:,0];e2=q[:,2]-q[:,0];D=e1[:,0]*e2[:,1]-e1[:,1]*e2[:,0];f1=o[:,1]-o[:,0];f2=o[:,2]-o[:,0]
# turn of each face between the sheets
De=np.where(abs(D)<1e-9,1e-9,D);jx=np.stack([(f1[:,0]*e2[:,1]-f2[:,0]*e1[:,1])/De,(f1[:,1]*e2[:,1]-f2[:,1]*e1[:,1])/De],1);th=np.arctan2(jx[:,1],jx[:,0]);print('mirrored',((D*(f1[:,0]*f2[:,1]-f1[:,1]*f2[:,0]))<0).mean())
out=[np.zeros((W*W,3),'f4') for _ in range(3)];done=np.zeros(W*W,bool);best=np.full(W*W,-9.,'f4')
lo=np.floor(q.min(1)-.6).astype(int);hi=np.ceil(q.max(1)+.6).astype(int);wh=(hi-lo+1);N=wh.prod(1);od=np.argsort(N);cs=np.cumsum(N[od]);cut=np.searchsorted(cs,np.arange(6e6,cs[-1]+6e6,6e6));print('cand',cs[-1]);s0=0
for c in cut:
  F=od[s0:c+1];s0=c+1
  if not len(F):continue
  n_=N[F];k=np.repeat(F,n_);st=np.repeat(np.cumsum(n_)-n_,n_);r=np.arange(len(k))-st;X=lo[k,0]+r%wh[k,0];Y=lo[k,1]+r//wh[k,0]
  dx=X-q[k,0,0];dy=Y-q[k,0,1];b=(dx*e2[k,1]-dy*e2[k,0])/De[k];c_=(e1[k,0]*dy-e1[k,1]*dx)/De[k];a=1-b-c_;L=np.sqrt(abs(De[k]));m_=np.minimum(np.minimum(a,b),c_);tol=.75/np.maximum(L,.6);g=(m_>-tol)&(X>=0)&(Y>=0)&(X<W)&(Y<W)
  k,X,Y,b,c_,m_=k[g],X[g],Y[g],b[g],c_[g],np.minimum(m_[g],0);ix=Y*W+X;so=np.argsort(m_,kind='stable');k,ix,b,c_,m_=[z[so] for z in(k,ix,b,c_,m_)];g=m_>=best[ix];k,ix,b,c_,m_=[z[g] for z in(k,ix,b,c_,m_)];best[ix]=m_
  uv=o[k,0]+f1[k]*b[:,None]+f2[k]*c_[:,None]
  for s in range(3):
    h=src[k]==s
    if not h.any():continue
    for j in range(3):
      A_=IM[s][j];S=A_.shape[0];co=[uv[h,1]*S-.5,uv[h,0]*S-.5];v=np.stack([map_coordinates(A_[...,z],co,output='f4',order=1,mode='nearest') for z in range(3)],1)
      if j==2:
        t=th[k[h]];nx=v[:,0]-127.5;ny=127.5-v[:,1]  # picture y runs down, relief y runs up
        co_,si_=np.cos(t),np.sin(t);x_=nx*co_+ny*si_;y_=-nx*si_+ny*co_;v[:,0]=x_+127.5;v[:,1]=127.5+y_
      out[j][ix[h]]=v
  done[ix]=True
np.save('done.npy',done.reshape(W,W))
print('filled',done.mean(),round(time.time()-t0));M=done.reshape(W,W);d,idx=distance_transform_edt(~M,return_indices=True)
for j,nm in enumerate(('c','o','n')):
  a=out[j].reshape(W,W,3)[idx[0],idx[1]];Image.fromarray(a.clip(0,255).astype('u1')).save(f'at_{nm}.png',compress_level=1)
print(round(time.time()-t0))
