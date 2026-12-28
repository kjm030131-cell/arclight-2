# real building footprints: centre, oriented box, height. One npy per row group
import json,os,sys,numpy as np,pyarrow.parquet as pq,shapely,concurrent.futures as cf
from idx import H
os.makedirs('bld',exist_ok=True)
MDL=np.array([(124,37.6),(126.1,37.7),(126.55,37.77),(126.68,37.83),(126.68,37.95),(126.9,38.1),(127.1,38.3),(127.8,38.33),(128.1,38.33),(128.3,38.45),(128.37,38.62),(131,38.64)])
def job(a):
    i,(k,n,g,rows,mb,bb)=a; o=f'bld/{i}.npy'
    if os.path.exists(o): return 0
    for t in range(4):
        try: T=pq.ParquetFile(H(k,n),pre_buffer=True).read_row_group(g,columns=['geometry','height','num_floors']); break
        except Exception as e:
            if t==3: print('fail',i,e); return 0
    G=shapely.from_wkb(np.array(T['geometry'].to_pylist(),dtype=object)); b=shapely.bounds(G); x=(b[:,0]+b[:,2])/2; y=(b[:,1]+b[:,3])/2
    m=(x>125.9)&(x<129.65)&(y>33.05)&(y<np.interp(x,MDL[:,0],MDL[:,1]))&~((x>129.14)&(y<34.75)); 
    h=np.array([v if v else 0 for v in T['height'].to_pylist()],float); f=np.array([v if v else 0 for v in T['num_floors'].to_pylist()],float); m&=np.isfinite(x)
    G=G[m]; x=x[m]; y=y[m]; h=h[m]; f=f[m]
    if not len(G): np.save(o,np.zeros((0,7),np.float32)); return 0
    kx=111320*np.cos(np.radians(y)); P=shapely.transform(G,lambda c:c*[111320*np.cos(np.radians(36.)),110950]); area=shapely.area(P); hh=np.where(h>0,h,f*3.2)
    keep=(hh>=14)|(area>=420); P=P[keep]; r=shapely.get_coordinates(shapely.oriented_envelope(P)) if keep.any() else np.zeros((0,2)); idx=np.nonzero(keep)[0]
    E=shapely.oriented_envelope(P); ok=shapely.get_type_id(E)==3; idx=idx[ok]; c=shapely.get_coordinates(E[ok]).reshape(-1,5,2); e1=c[:,1]-c[:,0]; e2=c[:,2]-c[:,1]; w=np.hypot(*e1.T); d=np.hypot(*e2.T); an=np.arctan2(e1[:,1],e1[:,0]); fill=area[idx]/(w*d+1e-6)
    s=np.sqrt(np.clip(fill,.3,1)); out=np.stack([x[idx],y[idx],w*s,d*s,an,hh[idx],area[idx]],1); np.save(o,out.astype(np.float64)); return len(out)
if __name__=='__main__':
    L=json.load(open('b.json')); L=[l for l in L if l[5][0]<129.7 and l[5][2]>125.9 and l[5][1]<38.65 and l[5][3]>33.05]; print(len(L))
    with cf.ProcessPoolExecutor(8) as e: r=list(e.map(job,enumerate(L)))
    print('kept',sum(r))
