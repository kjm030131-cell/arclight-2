import pyarrow.parquet as P,re,math,collections,struct,sys,zlib
sys.path.insert(0,'/tmp/ov');from trades import R
RX=[(re.compile(r,re.I),c) for _,r,c in R];KM=math.cos(math.radians(36.2));S=40075016.6856/1024*KM
ll=lambda a,b:(((a+180)/360*1024-866)*S,((1-math.asinh(math.tan(math.radians(b)))/math.pi)/2*1024-392)*S)
cats=set().union(*[c for _,_,c in R]);cn=collections.Counter();B=collections.defaultdict(set);drop=0
for r in P.read_table('/tmp/ov/kr.parquet').to_pylist():
  a=r['addresses'] or [{}]
  if a[0].get('country') not in('KR',None) or r['operating_status'] in('permanently_closed','closed') or (r['confidence'] or 0)<.25: continue
  n=r['names']['primary'] if r['names'] else '';bc=r['basic_category'];k=None
  if bc is None or bc in cats or bc in('bakery','salon'):
    k=next((i for i,(x,c) in enumerate(RX) if x.search(n or '')),None)
    if k is None: k=next((i for i,(x,c) in enumerate(RX) if bc in c),None)
  if k is None: drop+=1;continue
  m=re.search(r'(지하|B|b)? ?(\d+) ?(?:층|F\b)',a[0].get('freeform') or '');f=0
  if m: f=255 if m[1] else min(60,int(m[2]))
  X,Z=ll((r['bbox']['xmin']+r['bbox']['xmax'])/2,(r['bbox']['ymin']+r['bbox']['ymax'])/2);b=(int(X//256),int(Z//256))
  if min(b)<0: drop+=1;continue
  B[b].add((int(X%256),int(Z%256),k,f));cn[R[k][0]]+=1
ks=sorted(B);o=struct.pack('<4sI',b'SHOP',len(ks))+b''.join(struct.pack('<HHH',*k,len(B[k])) for k in ks)
pl=[[],[],[],[]]
for k in ks:
  for p in sorted(B[k]): [pl[i].append(p[i]) for i in range(4)]
o+=b''.join(map(bytes,pl));N=len(pl[0]);z=zlib.compress(o,9);import gzip;g=gzip.compress(o,9,mtime=0);open(sys.argv[1],'wb').write(g)
print(N,'drop',drop,'buckets',len(ks),'max',max(map(len,B.values())),'raw',len(o),'gz',len(g));print(cn.most_common())
