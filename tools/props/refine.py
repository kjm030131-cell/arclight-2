# weapon pictures: worn bright edges and dark seams read from the relief, a firmer grain, less plastic shine. python refine.py <in dir> <out dir>
import sys,os,shutil,numpy as np
from PIL import Image,ImageFilter
from scipy.ndimage import gaussian_filter as gf
A,B=sys.argv[1:3]; os.makedirs(B,exist_ok=True)
for f in('POSITION.f32','NORMAL.f32','TEXCOORD_0.f32','idx.u32'):
    if not os.path.exists(f'{B}/{f}'): os.symlink(f'{A}/{f}',f'{B}/{f}')
Z=2048; g=lambda i,z=Z:np.asarray(Image.open(f'{A}/img{i}').convert('RGB').resize((z,z),Image.LANCZOS)).astype('f4')/255
c=g(0); r=g(1); n=g(2)*2-1
cv=lambda s:np.gradient(gf(n[...,0],s),axis=1)-np.gradient(gf(n[...,1],s),axis=0)   # divergence of the relief: + ridge, - groove
k=cv(1.2)*3+cv(3)*6; hi=np.clip(k*2.2-.10,0,1); lo=np.clip(-k*2.4-.10,0,1)
rng=np.random.default_rng(3); no=gf(rng.normal(size=(Z,Z)).astype('f4'),7,mode='wrap'); no/=no.std(); fine=gf(rng.normal(size=(Z,Z)).astype('f4'),.8,mode='wrap'); fine/=fine.std()
wear=np.clip(hi*(.75+.55*no),0,1)[...,None]; dirt=np.clip(lo*(.9+.3*no),0,1)[...,None]
met=np.array([.60,.605,.60],'f4'); c1=c*(1+.016*no[...,None]+.006*fine[...,None]); c1=c1+(c1-gf(c1,(2.2,2.2,0)))*.55; c1=c1*(1-.62*dirt); c1=c1*(1-.62*wear)+met*.62*wear
ro=r[...,1:2]+.05*no[...,None]+.04*fine[...,None]+.22*dirt; ro=ro*(1-.55*wear)+.32*.55*wear; ro=np.clip(ro,.24,1); me=np.clip(np.maximum(r[...,2:3],.8*wear),0,1)
sv=lambda a,i,z=Z:Image.fromarray((np.clip(a,0,1)*255+.5).astype('u1')).resize((z,z),Image.LANCZOS).save(f'{B}/img{i}',format='PNG')
sv(c1,0); sv(np.concatenate([r[...,:1],ro,me],2),1); m=n*np.array([1.22,1.22,1],'f4'); m/=np.linalg.norm(m,axis=2,keepdims=True); sv(m*.5+.5,2); print(os.path.basename(A),round(float(wear.mean()),4),round(float(dirt.mean()),4))
