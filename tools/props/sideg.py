import numpy as np;from PIL import Image,ImageDraw
D='/home/user/tripo/as/';FX=np.array([[0,0,1],[0,1,0],[-1,0,0]],float);FZ=np.diag([-1.,1,-1]);ims=[]
ONLY=__import__('sys').argv[1:]
ZM=dict(shield=(FX,280),light=(FX,280),tower=(FX,280),booster=(FZ,310),eclipse=(FX,310))
for nm,(M,s0) in ({k:ZM[k] for k in ONLY}).items():
  f=lambda k,w,t='<f4':np.fromfile(D+nm+'/'+k,t).reshape(-1,w)
  P=f('POSITION.f32',3)@M.T;I=f('idx.u32',3,'<u4');U=f('TEXCOORD_0.f32',2);T=np.asarray(Image.open(D+nm+'/img0').convert('RGB').resize((1024,1024)))
  A=P[I];n=np.cross(A[:,1]-A[:,0],A[:,2]-A[:,0]);ar=np.linalg.norm(n,axis=1);r=np.random.default_rng(1);k=r.choice(len(I),500000,p=ar/ar.sum());b=r.random((len(k),2));g=b.sum(1)>1;b[g]=1-b[g]
  p=A[k,0]+(A[k,1]-A[k,0])*b[:,:1]+(A[k,2]-A[k,0])*b[:,1:];u=U[I[k,0]];c=T[(u[:,1]*1023).astype(int).clip(0,1023),(u[:,0]*1023).astype(int).clip(0,1023)]*(.7+.5*np.abs(n[k,0]/ar[k]))[:,None]
  row=[]
  for a,dp,W in((2,0,660),(0,2,340)):   # side seen from +x (muzzle left at -z), and front
    im=np.full((330,W,3),20,np.uint8);s=s0;X=(p[:,a]*s+W/2).astype(int);Y=(165-p[:,1]*s).astype(int);o=(X>=0)&(X<W)&(Y>=0)&(Y<330);sg=1 if dp==0 else -1;q=np.argsort(p[o,dp]*sg);im[Y[o][q],X[o][q]]=np.clip(c[o][q]*1.2,0,255)
    for t in np.arange(-.5,.51,.1):
      i=int(t*s+W/2)
      if 0<=i<W:im[:,i]=im[:,i]*.6+[90,20,20]
      j=int(165-t*s)
      if 0<=j<330:im[j]=im[j]*.6+[90,20,20]
    row.append(im)
  im=Image.fromarray(np.concatenate(row,1));ImageDraw.Draw(im).text((4,4),nm+str(P.min(0).round(2))+str(P.max(0).round(2)),fill='white');ims.append(im)
W=Image.new('RGB',(2000,330*6));[W.paste(i,(n%2*1000,n//2*330)) for n,i in enumerate(ims)];W.save('/tmp/side.jpg',quality=88)
