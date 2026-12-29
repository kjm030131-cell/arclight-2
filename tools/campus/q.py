import pyarrow.parquet as pq,pyarrow.fs as fs,os,sys,pickle,concurrent.futures as cf
th,ty,cols=sys.argv[1],sys.argv[2],sys.argv[3].split(',')
f=fs.S3FileSystem(anonymous=True,region='us-west-2',proxy_options=os.environ.get('HTTPS_PROXY'),tls_ca_file_path=os.path.expanduser('~/.ccr/ca-bundle.crt'))
P=f'overturemaps-us-west-2/release/2026-12-16.0/theme={th}/type={ty}/'
files=[i.path for i in f.get_file_info(fs.FileSelector(P)) if i.path.endswith('.parquet')]
X0,X1,Y0,Y1=126.922,126.943,36.761,36.778
def job(p):
    pf=pq.ParquetFile(p,filesystem=f);md=pf.metadata;o=[];names={md.schema.column(i).path:i for i in range(md.num_columns)}
    for g in range(md.num_row_groups):
        r=md.row_group(g);s={k:r.column(names['bbox.'+k]).statistics for k in('xmin','xmax','ymin','ymax')}
        if s['xmin'].min>X1 or s['xmax'].max<X0 or s['ymin'].min>Y1 or s['ymax'].max<Y0:continue
        t=pf.read_row_group(g,columns=cols+['bbox','geometry']).to_pylist()
        o+=[x for x in t if x['bbox']['xmin']<X1 and x['bbox']['xmax']>X0 and x['bbox']['ymin']<Y1 and x['bbox']['ymax']>Y0]
    return o
out=[]
with cf.ThreadPoolExecutor(24) as e:
    for o in e.map(job,files):out+=o
pickle.dump(out,open(f'/tmp/ovr/{ty}.pkl','wb'));print(ty,len(files),len(out))
