# candidate Sentinel-2 scenes: cloud cover per MGRS square, spring-autumn 2025-2026
import urllib.request,re,json,concurrent.futures as cf
R='https://sentinel-cogs.s3.us-west-2.amazonaws.com/'
def ls(p): return urllib.request.urlopen(R+'?list-type=2&delimiter=/&prefix='+p,timeout=60).read().decode()
sq=['52/S/'+a+b for a in 'BCDE' for b in 'CDEFGH']+['51/S/'+a+b for a in 'XY' for b in 'STUVWABCD']+['51/S/YA']
sq=['52/S/'+a+b for a in 'FG' for b in 'FGH']
jobs=[(q,y,m) for q in sq for y,m in((2026,5),(2026,6),(2026,9),(2026,10),(2025,5),(2025,6),(2025,9),(2025,10))]
def a(t):
    q,y,m=t; return [(q,p) for p in re.findall(r'<Prefix>(sentinel[^<]*_L2A/)</Prefix>',ls(f'sentinel-s2-l2a-cogs/{q}/{y}/{m}/'))]
with cf.ThreadPoolExecutor(32) as e: sc=sum(e.map(a,jobs),[])
print(len(sc),sorted({q for q,_ in sc}))
def b(t):
    q,p=t
    try: j=json.loads(urllib.request.urlopen(R+p+p.split('/')[-2]+'.json',timeout=60).read()); return q,p,j['properties'].get('eo:cloud_cover',99),j['properties'].get('s2:nodata_pixel_percentage',0),j['bbox']
    except Exception as e: return q,p,99,99,None
with cf.ThreadPoolExecutor(32) as e: r=list(e.map(b,sc))
json.dump([q for q in json.load(open('s2.json')) if q[0] not in sq]+r,open('s2.json','w')); 
for q in sorted({x[0] for x in r}): l=sorted([x for x in r if x[0]==q],key=lambda x:x[2]+x[3]*.6)[:2]; print(q,[(round(x[2],1),round(x[3],1),x[1].split('/')[-2]) for x in l],[round(v,2) for v in l[0][4]] if l[0][4] else '')
