import json,pyarrow.parquet as pq,shapely,numpy as np,concurrent.futures as cf
from idx import H
K={'광안대교','인천대교','서해대교','부산항대교','거가대교','천사대교','영종대교','올림픽대교','목포대교','남해대교','돌산대교'}
def job(l):
    k,n,g,rows,mb,bb=l; T=pq.ParquetFile(H(k,n),pre_buffer=True).read_row_group(g,columns=['geometry','names','class']); N=T['names'].to_pylist(); C=T['class'].to_pylist(); r=[]
    for i,q in enumerate(N):
        nm=(q or {}).get('primary')
        if nm in K and C[i]=='bridge':
            G=shapely.from_wkb(T['geometry'][i].as_py())
            if 'Polygon' not in G.geom_type: r.append((nm,G.geom_type,shapely.get_coordinates(G).round(5).tolist())); continue
            c=np.array(shapely.segmentize(G,.0002).exterior.coords if G.geom_type=='Polygon' else shapely.get_coordinates(G)); m=c.mean(0); d=(c-m)*[.81,1]; u=np.linalg.svd(d,full_matrices=False)[2][0]; s=d@u; e=np.linspace(s.min(),s.max(),26); p=[]
            for a,b in zip(e[:-1],e[1:]):
                q2=c[(s>=a)&(s<=b)]
                if len(q2): p.append(((q2.min(0)+q2.max(0))/2).round(5).tolist())
            r.append((nm,'Polygon',p))
    return r
L=[l for l in json.load(open('inf.json')) if l[5][0]<129.9 and l[5][2]>125.9 and l[5][1]<38.65 and l[5][3]>33.05]
with cf.ThreadPoolExecutor(8) as e: R=sum(e.map(job,L),[])
json.dump(R,open('br.json','w'),ensure_ascii=False)
for r in R: print(r[0],r[1],len(r[2]),r[2][0],r[2][-1])
