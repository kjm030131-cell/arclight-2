# close-up city squares (z12): every small building plus the road network, bridges merged into whole spans
import json,os,sys,math,numpy as np,pyarrow.parquet as pq,shapely,concurrent.futures as cf,pickle
from shapely.ops import linemerge,substring
from PIL import Image
from idx import H
N=4096; C=20037508.342789244
def tx(lon): return (lon+180)/360*N
def ty(lat): return (1-np.arcsinh(np.tan(np.radians(lat)))/np.pi)/2*N
def cells():
    import sys; sys.path.append('/home/user/geo'); import json
    old={tuple(map(int,f.split('/c')[1][:-3].split('_'))) for f in __import__('glob').glob('/home/user/geo/ft/c*.gz')}
    old|={tuple(map(int,f.split('/c')[1][:-3].split('_'))) for f in __import__('glob').glob('/home/user/geo2/done/c*.gz')}
    b=np.concatenate([np.load(f) for f in __import__('glob').glob('/home/user/geo/bld/*.npy')]); X=tx(b[:,0]).astype(int); Y=ty(b[:,1]).astype(int); b=b[:,1]<37.62; c=__import__('collections').Counter(zip(X[b].tolist(),Y[b].tolist()))
    r=[(n,k) for k,n in c.items() if k not in old and k[0]>=3485 and k[1]>=1576]; r.sort(reverse=True); return {k for n,k in r[:75]}
S=cells(); XS=np.array(sorted(S))
def hit(bb):
    x0,x1,y0,y1=int(tx(bb[0])),int(tx(bb[2])),int(ty(bb[3])),int(ty(bb[1])); return ((XS[:,0]>=x0)&(XS[:,0]<=x1)&(XS[:,1]>=y0)&(XS[:,1]<=y1)).any()
G2=lambda c:np.stack([tx(c[:,0]),ty(c[:,1])],1)
def bjob(l):
    k,n,g=l[:3]; T=pq.ParquetFile(H(k,n),pre_buffer=True).read_row_group(g,columns=['geometry','height','num_floors']); G=shapely.from_wkb(np.array(T['geometry'].to_pylist(),dtype=object)); b=shapely.bounds(G); x=(b[:,0]+b[:,2])/2; y=(b[:,1]+b[:,3])/2
    X=tx(x).astype(int); Y=ty(y).astype(int); m=np.array([(a,c) in S for a,c in zip(X.tolist(),Y.tolist())]) if len(X) else np.zeros(0,bool)
    if not m.any(): return []
    h=np.array([v or 0 for v in T['height'].to_pylist()],float)[m]; f=np.array([v or 0 for v in T['num_floors'].to_pylist()],float)[m]; G=G[m]; x=x[m]; y=y[m]
    P=shapely.transform(G,lambda c:c*[111320*np.cos(np.radians(36.)),110950]); area=shapely.area(P); hh=np.where(h>0,h,f*3.2); keep=~((hh>=14)|(area>=420))&(area>=32)
    if not keep.any(): return []
    E=shapely.oriented_envelope(P[keep]); i=np.nonzero(keep)[0]; ok=shapely.get_type_id(E)==3; i=i[ok]; c=shapely.get_coordinates(E[ok]).reshape(-1,5,2); e1=c[:,1]-c[:,0]; e2=c[:,2]-c[:,1]; w=np.hypot(*e1.T); d=np.hypot(*e2.T); an=np.arctan2(e1[:,1],e1[:,0]); s=np.sqrt(np.clip(area[i]/(w*d+1e-6),.3,1))
    return [np.stack([tx(x[i]),ty(y[i]),w*s,d*s,an,hh[i],area[i]],1)]
W=dict(motorway=11.5,trunk=11.5,primary=11,secondary=10.5,tertiary=8.5,residential=5.5,unclassified=6,living_street=5,motorway_link=6,trunk_link=6,primary_link=6)
CL={k:i for i,k in enumerate(['motorway','trunk','primary','secondary','tertiary','residential','unclassified','living_street','link'])}
def rjob(l):
    k,n,g=l[:3]; T=pq.ParquetFile(H(k,n),pre_buffer=True).read_row_group(g,columns=['geometry','subtype','class','subclass','road_flags','bbox']); st=T['subtype'].to_pylist(); cl=T['class'].to_pylist(); sc=T['subclass'].to_pylist(); fl=T['road_flags'].to_pylist(); bb=T['bbox'].to_pylist(); ge=T['geometry']; r=[]
    for i in range(len(st)):
        if st[i]!='road' or cl[i] not in W: continue
        b=bb[i]
        if not hit((b['xmin'],b['ymin'],b['xmax'],b['ymax'])): continue
        L=shapely.transform(shapely.from_wkb(ge[i].as_py()),G2); w=W[cl[i]]*(.6 if sc[i]=='link' else 1); c=8 if sc[i]=='link' else CL[cl[i]]; tn=[];br=[]
        for q in fl[i] or []:
            v=q.get('values') or []; s=q.get('between') or [0,1]
            if 'is_tunnel' in v: tn.append(s)
            if 'is_bridge' in v: br.append(s)
        cuts=sorted({0,1,*[t for s in tn+br for t in s]})
        for a,e in zip(cuts,cuts[1:]):
            m=(a+e)/2
            if any(s[0]<=m<=s[1] for s in tn): continue
            q=L if len(cuts)==2 else substring(L,a,e,normalized=True)
            if q.geom_type=='LineString' and q.length>0: r.append((c,w,any(s[0]<=m<=s[1] for s in br),shapely.to_wkb(q)))
    return r
if __name__=='__main__':
    print(len(S),'cells'); B=[l for l in json.load(open('b.json')) if hit(l[5])]; R=[l for l in json.load(open('trn.json')) if hit(l[5])]; print(len(B),len(R),flush=True)
    def tr(f,l):
        for t in range(4):
            try: return f(l)
            except Exception as e: err=e
        print('FAIL',err,flush=True); return []
    import functools
    with cf.ProcessPoolExecutor(4) as e:
        q=[e.submit(rjob,l) for l in R]; p=[e.submit(bjob,l) for l in B]; r=sum([a.result() for a in q],[]); print('roads',len(r),flush=True); pickle.dump(r,open('cd/roads.pkl','wb')); b=np.concatenate(sum([a.result() for a in p],[])); np.save('cd/b.npy',b); print('small',len(b),flush=True)
