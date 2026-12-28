import json,pyarrow.parquet as pq,shapely,pickle,collections,concurrent.futures as cf
from idx import H
L=json.load(open('wat.json'))
def job(l):
    k,n,g,rows,mb,bb=l; T=pq.ParquetFile(H(k,n),pre_buffer=True).read_row_group(g,columns=['geometry','subtype','class','names']); G=T['geometry'].to_pylist(); S=T['subtype'].to_pylist(); C=T['class'].to_pylist(); r=[]
    for i,w in enumerate(G):
        if w[1:5] not in(b'\x03\0\0\0',b'\x06\0\0\0') : continue
        q=shapely.from_wkb(w); b=q.bounds
        if b[2]<125.8 or b[0]>129.8 or b[3]<33 or b[1]>38.9: continue
        if S[i]!='ocean' and (b[2]-b[0])*(b[3]-b[1])<2e-6: continue
        r.append((S[i],C[i],b,w))
    return r
with cf.ThreadPoolExecutor(8) as e: R=sum(e.map(job,L),[])
pickle.dump(R,open('wat.pkl','wb')); print(len(R),collections.Counter((r[0],r[1]) for r in R).most_common(20))
