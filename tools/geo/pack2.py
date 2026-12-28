import pack,json,numpy as np,os,sys,concurrent.futures as cf
from PIL import Image
from rasterio.features import rasterize
from rasterio.transform import from_bounds
C=pack.C; w10=pack.w10; OUT='/home/user/haetae/geo'; RW=json.load(open('rwy.json')); K=np.cos(np.radians(36.2))
X0,X1,Y0,Y1=866,888,392,413
D0=pack.dem
def dem(x,y):                       # level the ground along civil runways
    h=D0(x,y); s=w10/512; xs=(x*w10-C)+(np.arange(512)+.5)*s; ys=C-y*w10-(np.arange(512)+.5)*s; X,Y=np.meshgrid(xs,ys)
    for n,L in RW:
        for a in L:
            p=np.array([pack.mx(a[0]),pack.my(a[1])]); q=np.array([pack.mx(a[2]),pack.my(a[3])]); d=q-p; l=np.hypot(*d); t=((X-p[0])*d[0]+(Y-p[1])*d[1])/l/l; e=np.hypot(X-p[0]-np.clip(t,0,1)*d[0],Y-p[1]-np.clip(t,0,1)*d[1])
            if e.min()>400: continue
            E=json.load(open('rwh.json')).get(f'{a}'); z=E[0]+(E[1]-E[0])*np.clip(t,0,1); k=np.clip((420-e)/220,0,1); h=h*(1-k)+z*k
    return h
def at(lon,lat):
    u=(pack.mx(lon)+C)/w10; v=(C-pack.my(lat))/w10; h=D0(int(u),int(v)); i=int(u%1*512); j=int(v%1*512); return float(np.median(h[max(0,j-2):j+3,max(0,i-2):i+3]))
def det(t):
    x,y=t; i=np.load(f'det/{x}_{y}.npy').transpose(1,2,0); m,_=pack.water(x,y,11,2048); i=pack.flat(i,m); o=f'{OUT}/d{x}_{y}.jpg'; Image.fromarray(i).save(o,quality=76,subsampling=2); return os.path.getsize(o)
def one(t): pack.dem=dem; return pack.job(t)
if __name__=='__main__':
    json.dump({f'{a}':[max(1,at(a[0],a[1])),max(1,at(a[2],a[3]))] for n,L in RW for a in L},open('rwh.json','w')); print(json.load(open('rwh.json')))
    os.makedirs(OUT,exist_ok=True); 
    if not os.path.islink('out'): import shutil; shutil.rmtree('out'); os.symlink(OUT,'out')
    bad={(878,409),(878,410),(879,408),(879,409),(879,410),(880,408),(880,409),(880,410),(880,411),(879,411),(878,411),(880,412),(879,412)}
    T=[(x,y) for x in range(X0,X1) for y in range(Y0,Y1) if os.path.exists(f'img/{x}_{y}.npy') and (x,y) not in bad]
    with cf.ProcessPoolExecutor(4) as e:
        q=e.map(det,json.load(open('det.json'))); R=[r for r in e.map(one,T,chunksize=4) if r]; q=list(q)
    json.dump(R,open('tiles.json','w')); print(len(R),'jpg',sum(r[4] for r in R)/1e6,'png',sum(r[5] for r in R)/1e6,'det',len(q),sum(q)/1e6)
