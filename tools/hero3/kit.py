# kit.py out.glb head|none A|B(shoulders)  : builds a draft machine from sculpts
import numpy as np,json,struct,sys
H='/home/user/h4/'
def load(D):
  g=lambda n,k,t='<f4':np.fromfile(D+n,t).reshape(-1,k)
  return dict(p=g('POSITION.f32',3).astype('f8'),n=g('NORMAL.f32',3).astype('f8'),u=g('TEXCOORD_0.f32',2),f=g('idx.u32',3,'<u4').astype(np.int64))
def sub(m,fm):
  f=m['f'][fm];us,iv=np.unique(f,return_inverse=True);return dict(p=m['p'][us],n=m['n'][us],u=m['u'][us],f=iv.reshape(-1,3))
def ctr(m):return m['p'][m['f']].mean(1)
def join(ms):
  o=0;F=[]
  for m in ms:F.append(m['f']+o);o+=len(m['p'])
  return dict(p=np.concatenate([m['p'] for m in ms]),n=np.concatenate([m['n'] for m in ms]),u=np.concatenate([m['u'] for m in ms]),f=np.concatenate(F))
def aff(m,s=(1,1,1),t=(0,0,0),about=(0,0,0),yaw=0):
  s=np.array(s,float);a=np.array(about,float);c,q=np.cos(yaw),np.sin(yaw);R=np.array([[c,0,q],[0,1,0],[-q,0,c]])
  p=((m['p']-a)*s)@R.T+a+np.array(t);n=(m['n']/s)@R.T;n/=np.maximum(np.linalg.norm(n,axis=1),1e-9)[:,None];return dict(p=p,n=n,u=m['u'],f=m['f'])
def glb(out,groups):  # groups: [(mesh,[color,orm,normal paths])]
  bl=b'';bv=[];ac=[];pr=[];im=[];tx=[];mt=[]
  def put(b,t=None):
    nonlocal bl;bl+=b'\0'*(-len(bl)%4);bv.append({'buffer':0,'byteOffset':len(bl),'byteLength':len(b),**({'target':t} if t else {})});bl+=b;return len(bv)-1
  chunks=[]
  for m,T in groups:
    a=[]
    for k,t,c in(('p','VEC3',5126),('n','VEC3',5126),('u','VEC2',5126)):
      x=m[k].astype('<f4');ac.append({'bufferView':put(x.tobytes(),34962),'componentType':c,'count':len(x),'type':t,**({'min':x.min(0).tolist(),'max':x.max(0).tolist()} if k=='p' else {})});a.append(len(ac)-1)
    x=m['f'].astype('<u4').ravel();ac.append({'bufferView':put(x.tobytes(),34963),'componentType':5125,'count':len(x),'type':'SCALAR'})
    ti=[]
    for q in T:
      if not q:ti.append(None);continue
      b=open(q,'rb').read();im.append({'bufferView':put(b),'mimeType':'image/png' if b[:4]==b'\x89PNG' else 'image/webp' if b[:4]==b'RIFF' else 'image/jpeg'});tx.append({'source':len(im)-1});ti.append(len(tx)-1)
    M={'pbrMetallicRoughness':{'baseColorTexture':{'index':ti[0]}}}
    if ti[1] is not None:M['pbrMetallicRoughness']['metallicRoughnessTexture']={'index':ti[1]}
    else:M['pbrMetallicRoughness'].update(metallicFactor=.2,roughnessFactor=.45)
    if 'cy.png' in T[0]:M['emissiveTexture']={'index':ti[0]};M['emissiveFactor']=[1,1,1]
    if ti[2] is not None:M['normalTexture']={'index':ti[2]}
    mt.append(M);pr.append({'attributes':{'POSITION':a[0],'NORMAL':a[1],'TEXCOORD_0':a[2]},'indices':len(ac)-1,'material':len(mt)-1})
  J=json.dumps({'asset':{'version':'2.0'},'scene':0,'scenes':[{'nodes':[0]}],'nodes':[{'mesh':0}],'meshes':[{'primitives':pr}],'accessors':ac,'bufferViews':bv,'buffers':[{'byteLength':len(bl)}],'images':im,'textures':tx,'materials':mt}).encode();J+=b' '*(-len(J)%4);bl+=b'\0'*(-len(bl)%4)
  open(out,'wb').write(struct.pack('<III',0x46546C67,2,28+len(J)+len(bl))+struct.pack('<II',len(J),0x4E4F534A)+J+struct.pack('<II',len(bl),0x004E4942)+bl)
KN=np.array([-.8,-.352,-.33,-.21,-.19,-.135,-.115,-.02,0,.8]);SL=np.array([1,1,1.24,1.24,1.05,1.05,1.28,1.28,1.,1.])
_g=np.linspace(-.8,.8,16001);_s=np.interp(_g,KN,SL);_c=np.concatenate([[0],np.cumsum((_s[1:]+_s[:-1])/2*(_g[1]-_g[0]))]);_c-=np.interp(0,_g,_c)
def legs(m,mask=None):
  y=m['p'][:,1];k=np.ones(len(y),bool) if mask is None else mask;s=np.where(k,np.interp(y,_g,_s),1);m['p'][:,1]=np.where(k,np.interp(y,_g,_c),y);m['n'][:,1]/=s;m['n']/=np.maximum(np.linalg.norm(m['n'],axis=1),1e-9)[:,None];return m
def AR(c,lim=.305):x,y,z=c[:,0],c[:,1],abs(c[:,2]);return (z>.118+np.maximum(0,.22-y)*.42)&(y>-.12)&~((z<.16)&((x<-.045)|(y>lim)))
T=lambda k:[H+k+'/img0',H+k+'/img1',H+k+'/img2']
def body(sh='B',keephead=False):
  A,B=load(H+'A/'),load(H+'B/');cb,ca=ctr(B),ctr(A)
  hd=(cb[:,1]>.338)&(abs(cb[:,2])<.075)&(cb[:,0]>-.07)
  ft=cb[:,1]<-.322
  arm=AR(cb,9)
  keep=~ft
  if not keephead:keep&=~hd
  if sh=='A':keep&=~arm
  b=sub(B,keep);z=abs(b['p'][:,2]);b=legs(b,~((z>.235)&(b['p'][:,1]>-.12)))
  # feet of A set under B's ankles
  fa=(ca[:,1]<-.316)&~((ca[:,1]>-.333)&((abs(abs(ca[:,2])-.132)>.039)));feet=[]
  for s in(-1,1):
    f=sub(A,fa&(ca[:,2]*s>0));top=ca[(abs(ca[:,1]+.32)<.004)&(ca[:,2]*s>0)];bt=cb[(abs(cb[:,1]+.32)<.004)&(cb[:,2]*s>0)]
    a0=(top.min(0)+top.max(0))/2;b0=(bt.min(0)+bt.max(0))/2;print('ankle',s,a0.round(3),b0.round(3),np.ptp(top,0).round(3),np.ptp(bt,0).round(3))
    feet.append((f,s,a0,b0))
  return A,B,b,feet,ca

def hero_head():
  import os
  d=json.load(open('/home/user/hero2/parts.json'));o=0;b=open('/home/user/hero2/parts.bin','rb').read()
  for h in d['parts']:
    if h['n']=='head':break
    o+=h['v']*32+h['f']*12
  g=lambda t,n,k:np.frombuffer(b,t,n*k,o).reshape(-1,k)
  v=h['v'];p=g('<f4',v,3).astype('f8');o+=v*12;n=g('<f4',v,3).astype('f8');o+=v*12;u=g('<f4',v,2);o+=v*8;f=g('<u4',h['f'],3).astype(np.int64)
  r=open('/tmp/arclight.roll','rb').read();open(H+'hh0.webp','wb').write(r[:1795310]);open(H+'hh2.webp','wb').write(r[1795310:])
  R=lambda a:np.stack([-a[:,2],a[:,1],a[:,0]],1)
  q=R(p).copy();a=abs(q[:,2]);y=q[:,1];x=q[:,0]  # press the thin rods beside the visor into the shell behind them
  D=lambda y,a:np.stack([np.ones_like(y),y,a,y*y,a*a,y*a],1);k=(y>.66)&(y<1.25)&(a>.24)&(x>.02)&(R(n)[:,0]>.15);c=np.zeros(6);w=np.ones(k.sum(),bool);X=D(y[k],a[k])
  for _i in range(14):
    c=np.linalg.lstsq(X[w],x[k][w],rcond=None)[0];r=x[k]-X@c;w=(r<.05)&(r>-.12)
  h=D(y,a)@c;m=(y>.70)&(a>.40)&(x>h+.012)&(x>.05);print('pressed',m.sum(),c.round(2),w.mean());q[m,0]=np.maximum(h[m]+.004,.12);am=(a>.62)&m;q[am,2]=np.sign(q[am,2])*.6
  return dict(p=q/13.1,n=R(n),u=u,f=f),[H+'hh0.webp',None,H+'hh2.webp']
def head(k,A,B):
  """a head, with its neck foot at the origin"""
  if k=='now':return hero_head()
  if k=='A':
    c=ctr(A);m=sub(A,(c[:,1]>.302)&(abs(c[:,2])<.058)&(c[:,0]>-.055));return m,T('A')
  return load(H+k+'/'),T(k)
def info(m):q=m['p'];return q.min(0).round(3),q.max(0).round(3)
SET={'now':(1.0,(0,.335,0)),'A':(1.12,(0,.335,0)),'H1':(.1,(0,.33,0)),'H2':(.1,(0,.33,0))}
def seat(k,m):
  """scale so the head is as tall as asked and stand it in the collar"""
  hgt,x0,y0=PL[k];lo,hi=m['p'].min(0),m['p'].max(0);s=hgt/(hi[1]-lo[1]);c=(lo+hi)/2
  if k[0]=='H' and k not in('H1','H2'):q=m['p'][m['p'][:,1]<lo[1]+.12*(hi[1]-lo[1])];c=(q.min(0)+q.max(0))/2
  q=aff(m,(s,s,s));return aff(q,t=(x0-c[0]*s,y0-lo[1]*s,-c[2]*s))
import os
XC=float(os.environ.get("XC",".45"))
NOW=float(os.environ.get('NOW','.152'))
PL={**{f'H{i}':(float(os.environ.get('HH','.180')),-.004,.300) for i in range(7,15)},'H3':(float(os.environ.get('H3','.140')),-.004,.308),'H4':(.130,.0,.314),'H5':(.120,-.002,.314),'H6':(.132,-.004,.308),'now':(NOW,.006,.312),'A':(.118,.004,.316),'H1':(.146,.0,.300),'H2':(.146,.0,.298)}
def make(out,hd,sh):
  A,B,b,feet,ca=body(sh,hd=='keep');dy=np.interp(-.32,_g,_c)+.32
  fs=[aff(f,(1.08,1.04,1.12),(b0[0]-a0[0],dy,b0[2]-a0[2]),(a0[0],-.32,a0[2])) for f,s,a0,b0 in feet]
  if sh=='A':fs.append(sub(A,AR(ca)))
  G=[(b,T('B')),(join(fs),T('A'))]
  if hd not in('keep','none'):
    m,t=head(hd,A,B);print(hd,info(m))
    if hd=='now':
      q=np.array([[1.215,.35,0],[1.215,.27,0],[1.2,.35,.3],[1.2,.275,.29],[.62,.42,.56],[.62,.345,.55]])/13.1;q[:,0]+=.0012;q[:,2]+=.0012*(q[:,2]>0);w=q*[1,1,-1];P=np.concatenate([q,w]);F=[]
      for o in(0,6):
        for a in(0,2):F+=[[o+a,o+a+1,o+a+2],[o+a+1,o+a+3,o+a+2],[o+a,o+a+2,o+a+1],[o+a+1,o+a+2,o+a+3]]
      n0=len(m['p']);z=dict(p=np.concatenate([m['p'],P]),n=np.concatenate([m['n'],np.tile([1.,0,0],(12,1))]),u=np.concatenate([m['u'],np.zeros((12,2),'f4')]),f=m['f']);z=seat(hd,z);gl=dict(p=z['p'][n0:],n=z['n'][n0:],u=z['u'][n0:],f=np.array(F));G.append((gl,[H+'cy.png',None,None]))
    m=seat(hd,m);print(info(m));G.append((m,t))
  glb(out,G);print(out)
if __name__=='__main__':make(*sys.argv[1:4])
