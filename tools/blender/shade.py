# shade.py : which triangles of a packed machine are too small to matter in its shadow. Every list of a pack is laid out again: the large bodies first, screws, clips and slats last, and the number of
# corners that cast is written behind the list ([material, points, corners, uv, CASTING]). The picture itself is not changed by this. python shade.py js/mech/swift/pack.js SWIFTPACK
import json,zlib,base64,sys,numpy as np
def order(p,i,least):
  """p points (integers), i corners. Bodies that hang together by place; those smaller than `least` in every direction go to the end"""
  from scipy.sparse import coo_matrix;from scipy.sparse.csgraph import connected_components as cc
  _,w=np.unique(p,axis=0,return_inverse=True);w=w.ravel();t=w[i].reshape(-1,3);n=w.max()+1;r=np.r_[t[:,0],t[:,1]];c=np.r_[t[:,1],t[:,2]];k,l=cc(coo_matrix((np.ones(len(r)),(r,c)),shape=(n,n)),directed=False)
  L=l[t[:,0]];lo=np.full((k,3),1e9);hi=-lo;q=p[i].reshape(-1,3,3);np.minimum.at(lo,L,q.min(1));np.maximum.at(hi,L,q.max(1));small=((hi-lo).max(1)<least)[L];o=np.argsort(small,kind='stable');return i.reshape(-1,3)[o].ravel(),int((~small).sum()*3)
def read(b,at,N,w,t):a=np.frombuffer(b[at:at+N*w],'u1').reshape(w,N).T.copy().tobytes();return np.frombuffer(a,t),at+N*w
def main(path,var,least):
  s=open(path).read();K=json.loads(s[len(f'window.{var}='):].rstrip().rstrip(';'));b=zlib.decompress(base64.b64decode(K['z']),-15);assert len(b)==K['len'];at=0;out=b'';A=B=0;size={};q=0
  for n,T in K['k'].items(): # a small piece, a finger, casts as it is
    lo=[];hi=[]
    for e in T:N,I,f=(e[1:]+[0])[:3];p,_=read(b,q,N,6,'<i2');p=np.cumsum(p.reshape(-1,3).astype('i8'),0).astype('<i2');lo.append(p.min(0));hi.append(p.max(0));q+=N*(14 if f else 10)+I*2
    size[n]=int((np.max(hi,0).astype(int)-np.min(lo,0)).max())
  for n,T in K['k'].items():
    for e in T:
      N,I,f=(e[1:]+[0])[:3];a0=at;p,at=read(b,at,N,6,'<i2');p=np.cumsum(p.reshape(-1,3).astype('i8'),0).astype('<i2').astype('i4');at+=N*4+(N*4 if f else 0);out+=b[a0:at]
      d,at=read(b,at,I,2,'<u2');i=np.cumsum(d.astype('i8')).astype('<u2').astype('i4');j,big=order(p,i,least*1000) if n[-1]=='!' and size[n]>1500 else (i,I)
      out+=np.frombuffer(np.diff(j,prepend=0).astype('<i2').tobytes(),'u1').reshape(-1,2).T.tobytes();e[3:]=[f,big];A+=I//3*(n[-1]=='!');B+=big//3*(n[-1]=='!')
  assert at==len(b)==len(out);c=zlib.compressobj(9,8,-15);z=c.compress(out)+c.flush();K['z']=base64.b64encode(z).decode();print('tris',A,'casting',B)
  open(path,'w').write(f'window.{var}='+json.dumps(K,separators=(',',':'))+';')
if __name__=='__main__':main(sys.argv[1],sys.argv[2],float(sys.argv[3]) if len(sys.argv)>3 else .45)
