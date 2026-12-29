# smooths the borders between rig parts, so that every cut is a clean curve instead of a row of torn triangles. Gives lab (one part per face) and VF (how much of each part lies at each point)
from scipy.sparse import diags
import os
NL=len(names)
if os.path.exists('soft.npz') and os.path.getmtime('soft.npz')>max(os.path.getmtime(f) for f in('lab.npy','rules.py','soft.py')):q_=np.load('soft.npz');lab=q_['lab'];VF=q_['VF']
else:
  e=np.concatenate([J[:,[0,1]],J[:,[1,2]],J[:,[2,0]]]);f=np.tile(np.arange(len(I)),3);e.sort(1);k=e[:,0].astype(np.int64)*(J.max()+1)+e[:,1];o=np.argsort(k,kind='stable');k,f=k[o],f[o];m=k[1:]==k[:-1];a,b=f[:-1][m],f[1:][m]
  d=ce[b]-ce[a];L=np.linalg.norm(d,axis=1)+1e-6;conc=np.clip(((n[a]*d).sum(1)-(n[b]*d).sum(1))/L,0,2);w=np.exp(-1.2*conc);l0=np.where(lab<0,NL,lab)
  band=np.zeros(len(I),bool);band[a[l0[a]!=l0[b]]]=True;band[b[l0[a]!=l0[b]]]=True
  G2=coo_matrix((np.r_[w,w],(np.r_[a,b],np.r_[b,a])),(len(I),)*2).tocsr()
  for _ in range(45):band|=(G2@band.astype('f4'))>0
  s=np.nonzero(band)[0];Q=np.eye(NL+1,dtype='f4')[l0];g2=G2[s][:,s].astype('f4');dg=np.maximum(np.asarray(g2.sum(1)).ravel(),1e-6);step=diags((1/dg).astype('f4'))@g2;X_=Q[s]
  edge=np.asarray(G2[s].sum(1)).ravel()-dg>1e-3;X0=X_[edge].copy()
  for _ in range(260):X_=.35*X_+.65*(step@X_);X_[edge]=X0
  Q[s]=X_;lab=Q.argmax(1);lab[lab==NL]=-1
  vw=np.maximum(np.bincount(J.ravel(),np.repeat(ar,3)),1e-20);VF=np.stack([np.bincount(J.ravel(),np.repeat(ar*Q[:,i],3))/vw for i in range(NL+1)],1).astype('f4');np.savez('soft.npz',lab=lab,VF=VF);print('band',len(s))
def clip(q,t,extra=None):
  """faces of part q, cut along the line where its share falls to t. returns corner sources (face corners a,b and mix) as new P,N,U,F"""
  g_=VF[JF][:,:,q]-t;ins=(g_>0).sum(1);full=I[ins==3];out=[];Pp=[P];Np=[N];Up=[U];base=len(P)
  for cnt in(1,2):
    fi=np.nonzero(ins==cnt)[0];h=g_[fi]>0;lone=np.argmax(h if cnt==1 else ~h,axis=1);r=np.arange(len(fi));c0,c1,c2=[(lone+i)%3 for i in range(3)];F=I[fi];i0,i1,i2=F[r,c0],F[r,c1],F[r,c2];v0,v1,v2=g_[fi][r,c0],g_[fi][r,c1],g_[fi][r,c2]
    t1=(v0/(v0-v1))[:,None];t2=(v0/(v0-v2))[:,None];mix=lambda A,j,t_:A[i0]+(A[j]-A[i0])*t_
    for A,B in((P,Pp),(N,Np),(U,Up)):B.append(mix(A,i1,t1));B.append(mix(A,i2,t2))
    m1=base+r;m2=base+len(r)+r;base+=2*len(r)
    out.append(np.stack([i0,m1,m2],1) if cnt==1 else np.concatenate([np.stack([m1,i1,i2],1),np.stack([m1,i2,m2],1)]))
  return np.concatenate(Pp),np.concatenate(Np),np.concatenate(Up),np.concatenate([full]+out)
