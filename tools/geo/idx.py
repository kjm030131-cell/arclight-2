# read footers only: bbox statistics per row group, over HTTP ranges
import pyarrow.parquet as pq, urllib.request, io, re, concurrent.futures as cf, json, sys
R='https://overturemaps-us-west-2.s3.amazonaws.com/'; BB=(125.0,33.0,130.0,38.7)
class H(io.RawIOBase):
    def __init__(s,k,n): s.k=k; s.n=n; s.p=0; s.c={}
    def readable(s): return True
    def seekable(s): return True
    def tell(s): return s.p
    def seek(s,o,w=0): s.p=o if w==0 else s.p+o if w==1 else s.n+o; return s.p
    def read(s,n=-1):
        if n<0: n=s.n-s.p
        if n==0: return b''
        for t in range(4):
            try: d=urllib.request.urlopen(urllib.request.Request(R+s.k,headers={'Range':f'bytes={s.p}-{s.p+n-1}'}),timeout=60).read(); break
            except Exception as e:
                if t==3: raise
        s.p+=len(d); return d
    def readinto(s,b): d=s.read(len(b)); b[:len(d)]=d; return len(d)
if __name__=='__main__':
    th,ty,out=sys.argv[1:4]
    ks=[]; tok=''
    while True:
        x=urllib.request.urlopen(R+f'?list-type=2&prefix=release/2026-12-16.0/theme={th}/type={ty}/'+tok).read().decode(); ks+=re.findall(r'<Key>([^<]*)</Key>.*?<Size>(\d+)',x)
        m=re.search(r'<NextContinuationToken>([^<]*)',x)
        if not m: break
        tok='&continuation-token='+urllib.parse.quote(m[1])
    def job(a):
        k,n=a; m=pq.ParquetFile(H(k,int(n))).metadata; r=[]
        for i in range(m.num_row_groups):
            g=m.row_group(i); st={g.column(c).path_in_schema:g.column(c).statistics for c in range(g.num_columns) if g.column(c).path_in_schema.startswith('bbox.')}
            x0,x1,y0,y1=st['bbox.xmin'].min,st['bbox.xmax'].max,st['bbox.ymin'].min,st['bbox.ymax'].max
            if x1>=BB[0] and x0<=BB[2] and y1>=BB[1] and y0<=BB[3]: r.append((k,int(n),i,g.num_rows,g.total_byte_size,(x0,y0,x1,y1)))
        return r
    with cf.ThreadPoolExecutor(32) as e: r=sum(e.map(job,ks),[])
    json.dump(r,open(out,'w')); print(th,ty,len(ks),'files; hits',len(r),'rows',sum(q[3] for q in r),'MB',sum(q[4] for q in r)/1e6); print(r[:2])
