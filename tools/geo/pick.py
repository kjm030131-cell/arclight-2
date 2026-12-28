# look at a thumbnail of every candidate scene, because the listed cloud figure is sometimes wrong
import mos,json,numpy as np,rasterio,concurrent.futures as cf
from rasterio.enums import Resampling
s=json.load(open('s2.json')); by={}
for q,p,c,n,bb in s:
    if bb and c<25 and n<70: by.setdefault(q,[]).append((c+n*.5+(0 if '/10/' in p else 6 if '/9/' in p else 9),p,bb,n))
J=[(q,)+t[1:] for q,l in by.items() for t in sorted(l)[:13]]
def f(j):
    q,p,bb,n=j
    for t in range(3):
        try:
            with rasterio.open('/vsicurl/https://sentinel-cogs.s3.us-west-2.amazonaws.com/'+p+'TCI.tif') as r: a=r.read(out_shape=(3,172,172),resampling=Resampling.nearest).astype(float); break
        except Exception: a=None
    if a is None: return None
    v=a.sum(0)>0; w=(a.min(0)>135)&v; hz=(a[2]>95)&(a[0]>80)&v; land=v&~w&((a[1]>a[2]*1.02)|(a[0]>a[2])); dark=v&(a.max(0)<14)
    if v.sum()<50: return None
    m=[float(np.median(a[k][land])) if land.sum()>250 else 0 for k in range(3)]
    return q,p,bb,round(1-v.mean(),3),round(w.sum()/v.sum(),4),round(hz.sum()/v.sum(),4),m,round(land.sum()/v.sum(),3)
with cf.ThreadPoolExecutor(40) as e: R=[r for r in e.map(f,J) if r]
json.dump(R,open('cand.json','w')); print(len(J),len(R)); L=[r[6] for r in R if r[7]>.5 and r[4]<.02 and '/10/' in r[1]]; print('ref',np.median(L,0))
