# cloud-free true colour mosaic, web mercator, one 1024 px JPEG per z10 tile (about 31 m per pixel)
import json,os,math,sys,concurrent.futures as cf,numpy as np
os.environ.update(GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR',AWS_NO_SIGN_REQUEST='YES',CURL_CA_BUNDLE=os.path.expanduser('~/.ccr/ca-bundle.crt'),GDAL_HTTP_MAX_RETRY='6',GDAL_HTTP_RETRY_DELAY='1',GDAL_CACHEMAX='256',CPL_VSIL_CURL_ALLOWED_EXTENSIONS='.tif',GDAL_HTTP_MULTIPLEX='YES')
import rasterio; from rasterio.vrt import WarpedVRT; from rasterio.enums import Resampling; from rasterio.transform import from_bounds
sc=json.load(open('s2.json')); by={}
for q,p,c,n,bb in sc:
    if bb: by.setdefault(q,[]).append((c+n*.6+(0 if '/2026/10/' in p else 1.2 if '/2025/10/' in p else 2 if '/2026/9/' in p else 5),p,bb))
for q in by: by[q].sort(key=lambda t:t[0])
C=20037508.342789244; os.makedirs('img',exist_ok=True)
def deg(X,Y): return X/C*180, math.degrees(2*math.atan(math.exp(Y/C*math.pi))-math.pi/2)
def rd(p,b,n):
    with rasterio.open('/vsicurl/https://sentinel-cogs.s3.us-west-2.amazonaws.com/'+p+'TCI.tif') as s:
        with WarpedVRT(s,crs='EPSG:3857',transform=from_bounds(*b,n,n),width=n,height=n,resampling=Resampling.average) as v: return v.read()
def tile11(a): return tile(a,2048,2048,'det')
def tile(a,n=1024,Z=1024,d0='img'):
    x,y=a; o=f'{d0}/{x}_{y}.npy'
    if os.path.exists(o): return
    w=2*C/Z; b=(x*w-C,C-(y+1)*w,(x+1)*w-C,C-y*w); lo=deg(b[0],b[1]); hi=deg(b[2],b[3]); out=np.zeros((3,n,n),np.uint8); done=np.zeros((n,n),bool); used=[]
    c=[(s,p) for q,l in by.items() for s,p,bb in l[:6] if bb[0]<hi[0] and bb[2]>lo[0] and bb[1]<hi[1] and bb[3]>lo[1]]; c.sort()
    for s,p in c:
        if done.mean()>.9995: break
        for t in range(3):
            try: d=rd(p,b,n); break
            except Exception as e: d=None
        if d is None: continue
        m=(d.sum(0)>0)&~done
        if m.sum()<200: continue
        out[:,m]=d[:,m]; done|=m; used.append(p.split('/')[-2])
    np.save(o,out); print(x,y,round(done.mean(),3),used,flush=True)
if __name__=='__main__':
    T=[tuple(map(int,a.split(','))) for a in sys.argv[1:]] or [(x,y) for x in range(870,881) for y in range(392,413)]
    with cf.ProcessPoolExecutor(12) as e: list(e.map(tile,T))
