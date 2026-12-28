import json,pyarrow.parquet as pq,shapely,numpy as np,concurrent.futures as cf
from idx import H
from PIL import Image
from rasterio.features import rasterize
from rasterio.transform import from_bounds
C=20037508.342789244
def job(l):
    k,n,g,rows,mb,bb=l; f=pq.ParquetFile(H(k,n),pre_buffer=True); T=f.read_row_group(g,columns=['country','subtype','names','division_id','class']); c=T['country'].to_pylist(); s=T['subtype'].to_pylist(); I=[i for i in range(len(c)) if c[i] in('KR','KP') and s[i] in('county','region','country')]
    if not I: return []
    G=f.read_row_group(g,columns=['geometry','region'])
    return [(c[i],s[i],T['class'][i].as_py(),(T['names'][i].as_py() or {}).get('primary'),G['region'][i].as_py(),G['geometry'][i].as_py()) for i in I]
with cf.ThreadPoolExecutor(8) as e: R=sum(e.map(job,json.load(open('dar.json'))),[])
import collections; print(collections.Counter((r[0],r[1],r[2]) for r in R))
reg={r[4]:r[3] for r in R if r[1]=='region' and r[0]=='KR'}; print(reg)
L=[r for r in R if r[0]=='KR' and r[1]=='county' and r[2]!='maritime']; print(len(L))
w=2*C/1024; b=(866*w-C,C-413*w,888*w-C,C-392*w); P=lambda c:np.stack([c[:,0]/180*C,np.log(np.tan(np.pi/4+np.radians(c[:,1])/2))/np.pi*C],1)
ids=[]; sh=[]
for r in sorted(L,key=lambda r:-shapely.area(shapely.from_wkb(r[5]))):
    nm=(reg.get(r[4],''),r[3]); 
    if nm not in ids: ids.append(nm)
    sh.append((shapely.transform(shapely.from_wkb(r[5]),P),ids.index(nm)+1))
for r in R:
    if r[0]=='KP' and r[1]=='country' and r[2]!='maritime': sh.insert(0,(shapely.transform(shapely.from_wkb(r[5]),P),255))
print(len(ids),ids[:5],ids[-5:]); a=rasterize(sh,(2688,2816),transform=from_bounds(*b,2816,2688),dtype='uint8'); Image.fromarray(a).save('gu.png'); json.dump(ids,open('gu.json','w'),ensure_ascii=False)
import shutil; shutil.copy('gu.png','/home/user/haetae/geo/gu.png')
