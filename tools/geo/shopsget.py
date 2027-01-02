import pyarrow.fs as F, pyarrow.parquet as P, pyarrow as A, pyarrow.compute as C, json
from concurrent.futures import ThreadPoolExecutor
(p,o),=json.load(open('/tmp/ov/hit.json'))
def g(r):
    s=F.S3FileSystem(anonymous=True,region='us-west-2')
    t=P.ParquetFile(s.open_input_file(p),pre_buffer=True).read_row_group(r,columns=['bbox','confidence','basic_category','taxonomy','addresses','names.primary','operating_status'])
    x=C.struct_field(t['bbox'],'xmin');y=C.struct_field(t['bbox'],'ymin')
    m=C.and_(C.and_(C.greater(x,125.8),C.less(x,131)),C.and_(C.greater(y,33),C.less(y,38.7)));return t.filter(m)
with ThreadPoolExecutor(8) as ex: T=A.concat_tables(ex.map(g,[q[0] for q in o]))
P.write_table(T,'/tmp/ov/kr.parquet');print(T.num_rows)
