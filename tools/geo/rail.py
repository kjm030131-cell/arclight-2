# railways of the south: centre lines with class, bridge and tunnel stretches; stations by name
import json,pickle,numpy as np,pyarrow.parquet as pq,shapely,concurrent.futures as cf,time
from idx import H
BB=(125.9,33.0,129.8,38.65)
def rail(l):
    for t in range(5):
        try:
            k,n,g=l[:3]; T=pq.ParquetFile(H(k,n),pre_buffer=True).read_row_group(g,columns=['geometry','subtype','class','rail_flags','names','level_rules']); st=T['subtype'].to_pylist(); r=[]
            I=[i for i,s in enumerate(st) if s=='rail']
            for i in I:
                G=shapely.from_wkb(T['geometry'][i].as_py()); b=G.bounds
                if b[2]<BB[0] or b[0]>BB[2] or b[3]<BB[1] or b[1]>BB[3]: continue
                r.append((shapely.get_coordinates(G).round(6),T['class'][i].as_py(),T['rail_flags'][i].as_py(),(T['names'][i].as_py() or {}).get('primary'),T['level_rules'][i].as_py()))
            return r
        except Exception as e: err=e; time.sleep(2)
    print('FAIL',l[0][-40:],l[2],err,flush=True); return []
def sta(l):
    for t in range(5):
        try:
            k,n,g=l[:3]; T=pq.ParquetFile(H(k,n),pre_buffer=True).read_row_group(g,columns=['geometry','subtype','class','names']); C=T['class'].to_pylist(); S=T['subtype'].to_pylist(); r=[]
            for i in range(len(C)):
                if not (S[i] in('transit','transportation') and C[i] and ('rail' in C[i] or 'station' in C[i] or 'platform' in C[i] or 'subway' in C[i])): continue
                G=shapely.from_wkb(T['geometry'][i].as_py()); c=G.centroid
                if not(BB[0]<c.x<BB[2] and BB[1]<c.y<BB[3]): continue
                r.append(((T['names'][i].as_py() or {}).get('primary'),C[i],round(c.x,6),round(c.y,6),G.geom_type,shapely.get_coordinates(G).round(6)))
            return r
        except Exception as e: err=e; time.sleep(2)
    print('FAIL',err,flush=True); return []
if __name__=='__main__':
    A=json.load(open('trn.json')); B=json.load(open('inf.json'))
    with cf.ProcessPoolExecutor(3) as e: R=sum(e.map(rail,A),[]); S=sum(e.map(sta,B),[])
    pickle.dump((R,S),open('rail.pkl','wb')); import collections; print(len(R),collections.Counter(r[1] for r in R)); print(len(S),collections.Counter(s[1] for s in S)); print([s[:4] for s in S if s[0]][:20])
