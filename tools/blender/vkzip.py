"""squeeze a vk.py pack to a seventh: differences, bytes sorted by place, then deflate. usage: vkzip.py js/carpack.js [...]"""
import json,sys,base64,zlib,re
import numpy as np
S=lambda b,w:np.frombuffer(b,'u1').reshape(-1,w).T.tobytes()
for f in sys.argv[1:]:
  h,t=open(f).read().split('=',1);d=json.loads(t.rstrip().rstrip(';'))
  if 'z' in d:print(f,'already');continue
  b=b'';k={}
  for n,o in d.items():
    r={x:base64.b64decode(o[x]) for x in'pnci'};p=np.frombuffer(r['p'],'<i2').reshape(-1,3);i=np.frombuffer(r['i'],'<u2');k[n]=[len(p),len(i)]
    b+=S(np.diff(p.astype('i4'),axis=0,prepend=0).astype('<i2').tobytes(),6)+S(r['n'],4)+S(r['c'],4)+S(np.diff(i.astype('i4'),prepend=0).astype('<i2').tobytes(),2)
  c=zlib.compressobj(9,8,-15);z=c.compress(b)+c.flush();open(f,'w').write(h+'='+json.dumps({'k':k,'len':len(b),'z':base64.b64encode(z).decode()},separators=(',',':'))+';');print(f,len(b),len(z))
