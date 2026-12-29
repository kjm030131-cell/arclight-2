# writes the three sculpts the machine is made of, posed together, in body axes (x right, y up, -z front)
import sys;sys.path.insert(0,'/home/user/h4');import kit,numpy as np
A,B,b,feet,ca=kit.body('B',False);dy=np.interp(-.32,kit._g,kit._c)+.32
fs=kit.join([kit.aff(f,(1.08,1.04,1.12),(b0[0]-a0[0],dy,b0[2]-a0[2]),(a0[0],-.32,a0[2])) for f,s,a0,b0 in feet])
h=kit.seat('H10',kit.load(kit.H+'H10/'))
import json;M={}
for n,m in(('body',b),('feet',fs),('head',h)):
  g=lambda a:np.stack([a[:,2],a[:,1],-a[:,0]],1)
  # drop loose crumbs left by the cuts
  from scipy.sparse import coo_matrix;from scipy.sparse.csgraph import connected_components as CC
  _,iv=np.unique(np.round(m['p']*40000).astype(np.int64),axis=0,return_inverse=True);iv=iv.ravel();F=iv[m['f']];N=iv.max()+1;_,l=CC(coo_matrix((np.ones(len(F)*2),(np.r_[F[:,0],F[:,1]],np.r_[F[:,1],F[:,2]])),(N,N)),False);c=np.bincount(l[F[:,0]]);k=c[l[F[:,0]]]>4000;print(n,len(F),'parts',(c>4000).sum(),'crumbs',(~k).sum())
  m=kit.sub(m,k);p,nn,u,f=g(m['p']),g(m['n']),m['u'],m['f'];M[n]=[len(p),len(f)];print(p.min(0).round(3),p.max(0).round(3))
  with open(f'src/{n}.bin','wb') as o:
    for a,t in((p,'<f4'),(nn,'<f4'),(u,'<f4'),(f,'<u4')):o.write(a.astype(t).tobytes())
json.dump(M,open('src/m.json','w'))
