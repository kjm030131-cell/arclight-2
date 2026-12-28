# splits the sculpt into rig parts. Body axes: x right, y up, -z front
import sys,os
exec(open('base.py').read())
_,inv=np.unique(np.round(P*20000).astype(int),axis=0,return_inverse=True);J=inv.ravel()[I]
lng=np.maximum(np.maximum(np.linalg.norm(A-B,axis=1),np.linalg.norm(B-C,axis=1)),np.linalg.norm(C-A,axis=1));bad=lng>.06
box=lambda x0,x1,y0,y1,f0=-1,f1=1:(ax>x0)&(ax<x1)&(y>y0)&(y<y1)&(fz>f0)&(fz<f1)
S={}
S['head']=box(0,.04,.42,.6,-.05,.12)&(y>.42)
S['chest']=box(0,.09,.24,.34,.04,.2)|box(0,.08,.25,.4,-.2,-.09)|box(0,.03,.19,.25)|box(0,.03,.36,.375,-.03,.02)
S['pelvis']=box(0,.03,.05,.14)|box(.09,.13,.07,.16)
S['pad']=box(.12,.25,.4,.46)|box(.15,.2,.355,.38,.0,.1)|box(.11,.13,.38,.42)
nav=(px[:,2]-px[:,0]>22)
S['pad']|=box(.125,.23,.318,.365)&nav&(np.abs(n[:,2])<9)
S['uarm']=box(.17,.235,.285,.335)
S['uarm']|=box(.115,.15,.3,.335)&~nav&(n[:,1]<.4)
S['farm']=box(.29,.37,.24,.27)|box(.27,.34,.2,.22)
S['hand']=box(.37,.6,.05,.205)
S['thigh']=box(.04,.14,-.07,.03)|box(.05,.09,.07,.1,-.02,.0)&drk
S['thigh']|=box(.10,.155,-.02,.044)
S['pelvis']|=box(.112,.145,.066,.11,-.05,.012)
S['shin']=box(.06,.16,-.33,-.17)|box(.09,.14,-.14,-.09,.03,.1)|box(.055,.09,-.13,-.09,-.06,-.02)
S['foot']=box(.08,.3,-.5,-.45)|box(.14,.17,-.41,-.38,.0,.1)
names=list(S);g=lambda q:names.index(q)
if os.path.exists('lab.npy') and 're' not in sys.argv:lab=np.load('lab.npy')
else:
  e=np.concatenate([J[:,[0,1]],J[:,[1,2]],J[:,[2,0]]]);f=np.tile(np.arange(len(I)),3);e.sort(1);k=e[:,0].astype(np.int64)*(J.max()+1)+e[:,1];o=np.argsort(k,kind='stable');k,f=k[o],f[o];m=k[1:]==k[:-1];a,b=f[:-1][m],f[1:][m]
  ok=~(bad[a]|bad[b]);a,b=a[ok],b[ok]
  d=ce[b]-ce[a];L=np.linalg.norm(d,axis=1)+1e-6;conc=np.clip(((n[a]*d).sum(1)-(n[b]*d).sum(1))/L,0,2)
  w=L+.02*conc*(conc>.12)+.01*(drk[a]!=drk[b]);G=coo_matrix((np.r_[w,w],(np.r_[a,b],np.r_[b,a])),(len(I),)*2).tocsr()
  sl=np.full(len(I),-1);[sl.__setitem__(S[q]&~bad,i) for i,q in enumerate(names)]
  r,_,src=dijkstra(G,indices=np.nonzero(sl>=0)[0],min_only=True,return_predecessors=True);lab=np.where(np.isfinite(r),sl[np.maximum(src,0)],-1);np.save('lab.npy',lab)
exec(open('rules.py').read()) if os.path.exists('rules.py') else None
lab[bad]=-1
if __name__=='__main__' and 'draw' in sys.argv:
  for i,q in enumerate(names):print(q,(lab==i).sum(),ce[lab==i].min(0).round(3),ce[lab==i].max(0).round(3))
  print('none',(lab<0).sum(),bad.sum())
  pal=np.array([[230,80,80],[80,160,230],[240,200,60],[120,220,120],[200,110,230],[250,140,40],[230,130,170],[60,210,210],[170,230,60],[255,120,120],[90,90,90]],float);c=pal[lab]*np.where(drk,.6,1)[:,None];R=1250
  Image.fromarray(np.concatenate([view(c,0,1,2,-1,(-.02,.46),R),view(c,2,-1,0,1,(-.18,.2),R),view(c,0,-1,2,1,(-.46,0.02),R)],1)).save('/tmp/seg.jpg',quality=85)
