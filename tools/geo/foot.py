# true building outlines for the close layer: every building in the chosen squares, simplified ring + use + height
import json,sys,numpy as np,pyarrow.parquet as pq,shapely,concurrent.futures as cf,os,pickle
from idx import H
N=4096
tx=lambda lon:(np.asarray(lon)+180)/360*N
ty=lambda lat:(1-np.arcsinh(np.tan(np.radians(lat)))/np.pi)/2*N
BX=[(126.33,36.68,127.80,38.02)]
from city import S as S0
def inside(x,y): return (x>BX[0][0])&(x<BX[0][2])&(y>BX[0][1])&(y<BX[0][3])
CLS=dict(apartments=1,residential=2,house=3,detached=3,semidetached_house=3,terrace=3,bungalow=3,farm=3,commercial=4,retail=4,supermarket=4,kiosk=4,office=5,industrial=6,warehouse=6,factory=6,hangar=6,manufacture=6,greenhouse=7,school=8,kindergarten=8,university=9,college=9,hospital=9,public=9,government=9,civic=9,church=10,temple=10,religious=10,shrine=10,cathedral=10,train_station=11,transportation=11,hotel=5,dormitory=1,roof=12,carport=12,parking=13,garage=3,garages=3,shed=3,stadium=14,sports_centre=14,sports_hall=14)
SUB=dict(residential=2,commercial=4,industrial=6,education=8,civic=9,medical=9,religious=10,transportation=11,agricultural=7,outbuilding=12,entertainment=14,service=6)
def job(a):
    i,l,part=a; o=f'ft/{"p" if part else "b"}{i}.pkl'
    if os.path.exists(o): return 0
    for t in range(4):
        try: T=pq.ParquetFile(H(l[0],l[1]),pre_buffer=True).read_row_group(l[2],columns=['geometry','height','num_floors','subtype','class','bbox','is_underground','min_height','min_floor'][:9] if not part else ['geometry','height','num_floors','bbox','is_underground','min_height','min_floor']); break
        except Exception as e:
            if t==3: print('fail',i,e,flush=True); return 0
    b=T['bbox'].combine_chunks(); x=(np.array(b.field('xmin'))+np.array(b.field('xmax')))/2; y=(np.array(b.field('ymin'))+np.array(b.field('ymax')))/2
    X=np.floor(tx(x)).astype(int); Y=np.floor(ty(y)).astype(int); m=inside(x,y)|np.isin(X*10000+Y,np.array([a*10000+c for a,c in S0])); m&=~np.array([bool(v) for v in T['is_underground'].to_pylist()])
    idx=np.nonzero(m)[0]
    if not len(idx): pickle.dump([],open(o,'wb')); return 0
    T=T.take(idx); G=shapely.from_wkb(np.array(T['geometry'].to_pylist(),dtype=object)); h=T['height'].to_pylist(); f=T['num_floors'].to_pylist(); mh=T['min_height'].to_pylist(); mf=T['min_floor'].to_pylist(); st=T['subtype'].to_pylist() if not part else [None]*len(idx); cl=T['class'].to_pylist() if not part else [None]*len(idx)
    ky=110950.; r=[]; lat=y[idx]; kx=111320*np.cos(np.radians(lat))
    for q,g in enumerate(G):
        gs=g.geoms if g.geom_type=='MultiPolygon' else [g]
        for p in gs:
            if p.geom_type!='Polygon': continue
            c=np.asarray(p.exterior.coords)[:,:2]; s=c.mean(0); z=shapely.Polygon((c-s)*[kx[q],ky]); 
            if z.area<9: continue
            z=z.simplify(.45); 
            if z.geom_type!='Polygon' or z.is_empty: continue
            c=np.asarray(z.exterior.coords)[:-1]
            if len(c)<3 or len(c)>250: continue
            if not z.exterior.is_ccw: c=c[::-1]
            r.append((s[0],s[1],kx[q],c.astype(np.float32),z.area,h[q] or 0,f[q] or 0,CLS.get(cl[q],SUB.get(st[q],0)),mh[q] or ((mf[q] or 0)*3.2)))
    pickle.dump(r,open(o,'wb')); return len(r)
if __name__=='__main__':
    part=sys.argv[1]=='p'; L=json.load(open('i_bp.json' if part else 'b.json')); K=np.array(sorted(S0)); lon=K[:,0]/N*360-180; lat=lambda Y:np.degrees(np.arctan(np.sinh(np.pi*(1-2*Y/N)))); la1=lat(K[:,1]); la0=lat(K[:,1]+1); dl=360/N
    def need(b): return (b[0]<BX[0][2] and b[2]>BX[0][0] and b[1]<BX[0][3] and b[3]>BX[0][1]) or ((lon<b[2])&(lon+dl>b[0])&(la0<b[3])&(la1>b[1])).any()
    J=[(i,l,part) for i,l in enumerate(L) if need(l[5])]; print(len(J),sum(l[1][3] for l in J),flush=True)
    with cf.ProcessPoolExecutor(6) as e: print(sum(e.map(job,J)))
