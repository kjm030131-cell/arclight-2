import json,pyarrow.parquet as pq,shapely,numpy as np,concurrent.futures as cf
from idx import H
L=json.load(open('inf.json')); L=[l for l in L if l[5][0]<129.7 and l[5][2]>125.9 and l[5][1]<38.65 and l[5][3]>33.05]
def job(l):
    k,n,g,rows,mb,bb=l; T=pq.ParquetFile(H(k,n),pre_buffer=True).read_row_group(g,columns=['geometry','class','names','subtype']); c=T['class'].to_pylist(); i=[q for q,v in enumerate(c) if v in('runway',)]; r=[]
    for q in i:
        G=shapely.from_wkb(T['geometry'][q].as_py()); x,y=G.centroid.x,G.centroid.y
        if 125.9<x<129.65 and 33.05<y<38.3: r.append((G.geom_type,round(x,4),round(y,4),(T['names'][q].as_py() or {}).get('primary'),[[round(a,5),round(b,5)] for a,b in shapely.get_coordinates(G)]))
    return r
with cf.ThreadPoolExecutor(8) as e: R=sum(e.map(job,L),[])
json.dump(R,open('rw.json','w')); print(len(R)); [print(r[:4],len(r[4])) for r in sorted(R,key=lambda r:r[2])]
