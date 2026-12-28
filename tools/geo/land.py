# what the ground is used for: polygons with a class number, drawn later into one picture per square
import json,pickle,numpy as np,pyarrow.parquet as pq,shapely,concurrent.futures as cf,collections,sys
from idx import H
from cset import cells
N=4096; S=np.array(sorted(cells())); lon=S[:,0]/N*360-180; lat=lambda Y:np.degrees(np.arctan(np.sinh(np.pi*(1-2*Y/N)))); A1=lat(S[:,1]); A0=lat(S[:,1]+1); DL=360/N
need=lambda b:((lon<b[2])&(lon+DL>b[0])&(A0<b[3])&(A1>b[1])).any()
GR=dict(park=1,grass=1,garden=1,golf_course=1,fairway=1,green=1,village_green=1,recreation_ground=1,meadow=1,grassland=1,scrub=2,shrub=2,forest=2,wood=2,nature_reserve=0,pitch=3,track=3,playground=5,school=5,schoolyard=5,university=1,college=5,kindergarten=5,parking=4,residential=6,commercial=7,retail=7,industrial=8,military=0,farmland=9,farmyard=9,orchard=9,vineyard=9,allotments=9,greenhouse_horticulture=9,plant_nursery=9,pedestrian=10,plaza=10,cemetery=1,grave_yard=1,construction=11,brownfield=11,landfill=11,quarry=11,beach=12,sand=12,railway=11,hospital=7,wetland=1,heath=1,stadium=7,theme_park=7,sports_centre=7,bridge=0)
def job(a):
    k,l=a
    for t in range(4):
        try: T=pq.ParquetFile(H(l[0],l[1]),pre_buffer=True).read_row_group(l[2],columns=['geometry','class','subtype','bbox']); break
        except Exception as e:
            if t==3: print('fail',e); return [],{}
    r=[]; c=collections.Counter(); cl=T['class'].to_pylist(); st=T['subtype'].to_pylist(); bb=T['bbox'].to_pylist(); g=T['geometry']
    for i in range(len(cl)):
        q=GR.get(cl[i],GR.get(st[i],0))
        if not q: continue
        b=bb[i]
        if not need((b['xmin'],b['ymin'],b['xmax'],b['ymax'])): continue
        w=g[i].as_py(); z=shapely.from_wkb(w)
        if z.geom_type not in('Polygon','MultiPolygon'): continue
        c[(cl[i])]+=1; r.append((q,w))
    return r,c
if __name__=='__main__':
    J=[('lu',l) for l in json.load(open('i_lu.json'))]+[('ld',l) for l in json.load(open('i_ld.json'))]+[('nf',l) for l in json.load(open('i_nf.json'))]; J=[j for j in J if need(j[1][5])]; print(len(J),flush=True); R=[];C=collections.Counter()
    with cf.ProcessPoolExecutor(5) as e:
        for r,c in e.map(job,J): R+=r; C.update(c)
    pickle.dump(R,open('ft/land.pkl','wb')); print(len(R),C.most_common(50))
