# which rig part each face belongs to: seeds, then the cheapest way along the surface, where creases and colour changes cost more
import sys,os
exec(open('look.py').read().split('\nif __name__')[0])
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra
_,inv=np.unique(np.round(P*20000).astype(int),axis=0,return_inverse=True);J=inv.ravel()[I]
lng=np.maximum(np.maximum(np.linalg.norm(A-B,axis=1),np.linalg.norm(B-C,axis=1)),np.linalg.norm(C-A,axis=1));bad=lng>.06
box=lambda x0,x1,y0,y1,f0=-1,f1=1:(ax>x0)&(ax<x1)&(y>y0)&(y<y1)&(fz>f0)&(fz<f1)
nav=(px[:,2]-px[:,0]>22);bd=src==0;ft=src==1;S={}
S['head']=src==2
S['chest']=bd&(box(0,.09,.2,.32,-.03)|box(.0,.16,.2,.6,-1,-.075)|box(.05,.11,.2,.3,.02)|box(0,.03,.175,.2))
S['pelvis']=bd&(box(0,.022,.0,.11)|box(.035,.09,.03,.11,.055)|box(.035,.09,.03,.11,-1,-.045)|(box(.115,.16,.05,.13)&nav)|box(.125,.16,.02,.05))
S['pad']=bd&(box(.12,.3,.31,.40)|box(.16,.27,.27,.31,.03)|box(.24,.29,.28,.36))
S['uarm']=bd&box(.16,.225,.195,.235)
S['farm']=bd&(box(.22,.31,.075,.13)|box(.25,.28,.13,.17))
S['hand']=bd&box(.27,.4,-.1,.045)
S['thigh']=bd&box(.03,.16,-.115,-.02)&~nav
S['shin']=bd&(box(.05,.22,-.38,-.2)|box(.08,.16,-.18,-.10,.045))|ft&(y>-.435)
S['foot']=ft&(y<-.515)
names=list(S);g=lambda q:names.index(q)
if os.path.exists('lab.npy') and 're' not in sys.argv:lab=np.load('lab.npy')
else:
  e=np.concatenate([J[:,[0,1]],J[:,[1,2]],J[:,[2,0]]]);f=np.tile(np.arange(len(I)),3);e.sort(1);k=e[:,0].astype(np.int64)*(J.max()+1)+e[:,1];o=np.argsort(k,kind='stable');k,f=k[o],f[o];m=k[1:]==k[:-1];a,b=f[:-1][m],f[1:][m]
  ok=~(bad[a]|bad[b]);a,b=a[ok],b[ok]
  d=ce[b]-ce[a];L=np.linalg.norm(d,axis=1)+1e-6;conc=np.clip(((n[a]*d).sum(1)-(n[b]*d).sum(1))/L,0,2)
  w=L+.02*conc*(conc>.12)+.01*(drk[a]!=drk[b]);G=coo_matrix((np.r_[w,w],(np.r_[a,b],np.r_[b,a])),(len(I),)*2).tocsr()
  sl=np.full(len(I),-1);[sl.__setitem__(S[q]&~bad,i) for i,q in enumerate(names)]
  r,_,sr=dijkstra(G,indices=np.nonzero(sl>=0)[0],min_only=True,return_predecessors=True);lab=np.where(np.isfinite(r),sl[np.maximum(sr,0)],-1);np.save('lab.npy',lab)
exec(open('rules.py').read()) if os.path.exists('rules.py') else None
lab[bad]=-1
if __name__=='__main__' and 'draw' in sys.argv:
  for i,q in enumerate(names):print(q,(lab==i).sum(),ce[lab==i].min(0).round(3),ce[lab==i].max(0).round(3))
  print('none',(lab<0).sum(),bad.sum())
  pal=np.array([[230,80,80],[80,160,230],[240,200,60],[120,220,120],[200,110,230],[250,140,40],[230,130,170],[60,210,210],[170,230,60],[255,120,120],[90,90,90]],float);c=pal[lab]*np.where(drk,.55,1)[:,None];R=1250
  Image.fromarray(np.concatenate([view(c,0,1,2,-1,(-.02,.36),R),view(c,2,-1,0,1,(-.17,.17),R),view(c,0,-1,2,1,(-.36,0.02),R),view(c,2,-1,0,-1,(-.17,.17),R,mask=(x>0)|(src==2))],1)).save('/tmp/seg.jpg',quality=85)
