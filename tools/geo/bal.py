# colour balance: neighbouring scenes must agree where they overlap
from rasterio.warp import reproject
import mos,json,numpy as np,rasterio,concurrent.futures as cf
from rasterio.vrt import WarpedVRT
from rasterio.enums import Resampling
from rasterio.transform import from_bounds
by=json.load(open('best.json')); S=[(q,i,t) for q,l in by.items() for i,t in enumerate(l[:3])]; W,H=560,480; TR=from_bounds(124.3,33.0,132.0,39.0,W,H)
def f(a):
    q,i,t=a
    for k in range(3):
        try:
            with rasterio.open('/vsicurl/https://sentinel-cogs.s3.us-west-2.amazonaws.com/'+t[1]+'TCI.tif') as s:
                a=s.read(out_shape=(3,343,343),resampling=Resampling.nearest); tf=s.transform*s.transform.scale(s.width/343,s.height/343)
                d=np.zeros((3,H,W),np.float32); reproject(a,d,src_transform=tf,src_crs=s.crs,dst_transform=TR,dst_crs='EPSG:4326',resampling=Resampling.average,src_nodata=0,dst_nodata=0,num_threads=1); break
        except Exception as e: d=None
    b=d.min(0)<=2; return np.where(b|(d.min(0)>120),np.nan,np.log(np.maximum(d,1)))
with cf.ThreadPoolExecutor(24) as e: D=list(e.map(f,S))
D=np.array(D); n=len(S); print(D.shape); G=np.zeros((n,3)); A=[];B=[];w=[]
F=[np.isfinite(D[i,0]) for i in range(n)]; land=[F[i]&((D[i,1]>D[i,2]+.02)|(D[i,0]>D[i,2])) for i in range(n)]
for i in range(n):
    for j in range(i+1,n):
        m=land[i]&land[j]; c=m.sum()
        if c>25: A.append((i,j)); B.append([np.median(D[j,k][m]-D[i,k][m]) for k in range(3)]); w.append(min(c,400)**.5)
print('pairs',len(A)); M=np.zeros((len(A)+n,n)); R=np.zeros((len(A)+n,3))
for r,((i,j),b,ww) in enumerate(zip(A,B,w)): M[r,i]=ww; M[r,j]=-ww; R[r]=np.array(b)*ww
pri=np.array([4. if S[i][1]==0 else 2. for i in range(n)]); M[len(A):]=np.diag(pri*1.0)
G=np.linalg.lstsq(M,R,rcond=None)[0]; G-=np.median(G,0); g=np.clip(np.exp(G),.55,1.8); print(np.percentile(g,[5,50,95],axis=0).round(2))
for (q,i,t),v in zip(S,g): t[3]=v.round(3).tolist()
json.dump({q:l[:3] for q,l in by.items()},open('best.json','w'))
