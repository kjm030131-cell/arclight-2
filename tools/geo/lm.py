# named things worth a label or a model: tall towers, big bridges, places, peaks
import json,re,pyarrow.parquet as pq,shapely,numpy as np,concurrent.futures as cf,sys
from idx import H
def job(a):
    l,th=a; k,n,g,rows,mb,bb=l
    cols=['geometry','names']+(['class','subtype'] if th!='div' else ['subtype','population','hierarchies','class','country'])
    T=pq.ParquetFile(H(k,n),pre_buffer=True).read_row_group(g,columns=cols); N=T['names'].to_pylist(); S=T['subtype'].to_pylist(); C=T['class'].to_pylist(); r=[]
    for i,q in enumerate(N):
        nm=(q or {}).get('primary')
        if not nm: continue
        if th=='inf' and not (re.search('대교|타워|전망대',nm) or S[i]=='tower'): continue
        if th=='div' and (T['country'][i].as_py()!='KR' or S[i] not in('region','county','locality','macrohood')): continue
        G=shapely.from_wkb(T['geometry'][i].as_py()); x,y=G.centroid.x,G.centroid.y
        if not(124.5<x<131.9 and 33<y<38.7): continue
        r.append((nm,S[i],C[i],round(x,5),round(y,5),T['population'][i].as_py() if th=='div' else [round(v,5) for v in G.bounds]))
    return r
jobs=[(l,'inf') for l in json.load(open('inf.json')) if l[5][0]<129.9 and l[5][2]>125.9 and l[5][1]<38.65 and l[5][3]>33.05]+[(l,'div') for l in json.load(open('div.json'))]
with cf.ProcessPoolExecutor(10) as e: R=list(e.map(job,jobs))
inf=sum([r for r,j in zip(R,jobs) if j[1]=='inf'],[]); div=sum([r for r,j in zip(R,jobs) if j[1]=='div'],[])
json.dump([inf,div],open('names.json','w'),ensure_ascii=False); print(len(inf),len(div))
import collections; print(collections.Counter((d[1],d[2]) for d in div)); print([d for d in div][:5]); print([d[0:3]+d[3:5] for d in inf if re.search('서울타워|롯데|광안|인천대교|이순신|부산타워|63|서해|남해',d[0])])
