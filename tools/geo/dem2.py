import urllib.request,os,concurrent.futures as cf
T=[(x,y) for x in range(1732,1740) for y in range(784,824)]+[(x,y) for x in(1768,1769,1774,1775) for y in(792,793,794,795)]
def g(t):
    o=f'dem/{t[0]}_{t[1]}.png'
    if os.path.exists(o): return
    for k in range(5):
        try: d=urllib.request.urlopen(f'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/11/{t[0]}/{t[1]}.png',timeout=20).read(); open(o,'wb').write(d); return
        except Exception as e: pass
    print('fail',t)
with cf.ThreadPoolExecutor(24) as e: list(e.map(g,T))
import numpy as np; from PIL import Image
r={}
for x,y in T:
    q=np.asarray(Image.open(f'dem/{x}_{y}.png').convert('RGB')).astype(float); h=q[...,0]*256+q[...,1]+q[...,2]/256-32768
    n=(h>3).sum(); k=(x//2,y//2); a=r.get(k,(0,0)); r[k]=(int(a[0]+n),max(a[1],round(h.max())))
print({k:v for k,v in sorted(r.items()) if v[0]>8})
