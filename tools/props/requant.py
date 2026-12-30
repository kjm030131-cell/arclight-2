# python3 requant.py <pack.jpg> <pack src object source: js file> <pack> <q col,orm,nrm> : squeeze the pictures of an existing pack again
import sys,re,json,io; from PIL import Image
J,S,N,Q=sys.argv[1:5];Q=[int(q) for q in Q.split(',')];s=open(S).read();m=re.search(r'\["%s"\] = (\{.*\});'%N,s);d=json.loads(m.group(1));b=open(J,'rb').read();o=0;out=[]
for k,v in d['pics'].items():
  for i,p in enumerate(v):
    r=b[d['base']+p[0]:d['base']+p[0]+p[1]];w=io.BytesIO();Image.open(io.BytesIO(r)).convert('RGB').save(w,'WEBP',quality=Q[i],method=6,use_sharp_yuv=True);r=min(r,w.getvalue(),key=len);p[0]=o;p[1]=len(r);o+=len(r);out.append(r)
n=b[:d['base']]+b''.join(out);print(N,len(b),len(n));open(J,'wb').write(n);open(S,'w').write(s[:m.start(1)]+json.dumps(d,separators=(',',':'))+s[m.end(1):])
