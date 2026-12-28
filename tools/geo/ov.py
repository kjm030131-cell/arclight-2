# Overture buildings: which row groups cover South Korea
import pyarrow, pyarrow.parquet as pq, pyarrow.fs as fs, json, os, concurrent.futures as cf, sys
f=fs.S3FileSystem(anonymous=True,region='us-west-2',proxy_options=os.environ.get('HTTPS_PROXY') or None, tls_ca_file_path=os.path.expanduser('~/.ccr/ca-bundle.crt')) if True else None
