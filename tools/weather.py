"""weather.py : six tiling sheets of wear and stains as colour ratio (value/128), all original -> js/weatherpack.js
0 roadway 1 paving and concrete 2 bare soil (24 m a tile), 3 grey roof 4 green roof coat (16 m a tile), 5 wall grime (12 m a tile)"""
import numpy as np,io,base64,os,sys
from PIL import Image,ImageDraw,ImageFilter
from scipy import ndimage as nd
N=1024;R=np.random.default_rng(41);G=lambda a,s:nd.gaussian_filter(a,s,mode='wrap')
K=np.fft.fftfreq(N)*N;KX,KY=np.meshgrid(K,K)
def fbm(o,p=1.,sx=1,sy=1):
  r=np.hypot(KX*sx,KY*sy);r[0,0]=1;g=np.real(np.fft.ifft2(np.fft.fft2(R.standard_normal((N,N)))/r**p*(r>o)));return (g-g.mean())/g.std()
S=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
one=lambda *c:np.ones((N,N,3))*np.array(c or (1,1,1.))
def mul(im,m,c):return im*(1-m[...,None]*(1-np.array(c)))
def lay(im,m,c):return im*(1-m[...,None])+m[...,None]*np.array(c)
def draw(fn,blur=0): # drawn on a 3x3 sheet folded back so that it tiles
  I=Image.new('L',(N,N),0);d=ImageDraw.Draw(I)
  fn(d);a=np.asarray(I,float)/255;return G(a,blur) if blur else a
def off(d,k,pts,**q):
  for a in(-N,0,N):
    for b in(-N,0,N):getattr(d,k)([(x+a,y+b) for x,y in pts],**q)
def crack(d,x,y,a,n,w,turn=.35,fork=.06):
  P=[(x,y)]
  for i in range(n):
    a+=R.normal(0,turn);x+=np.cos(a)*9;y+=np.sin(a)*9;P.append((x,y))
    if R.random()<fork and n>12:crack(d,x,y,a+R.choice([-1,1])*R.uniform(.6,1.2),n//3,max(1,w-1),turn,0)
  off(d,'line',P,fill=255,width=w,joint='curve')
def rects(n,lo,hi):
  o=[]
  for _ in range(n):x,y=R.random(2)*N;w,h=R.uniform(lo,hi,2);o.append((x,y,w,h))
  return o
def patch(im,r,c,edge=.75,jig=1.5):
  x,y,w,h=r;m=draw(lambda d:off(d,'rectangle',[(x,y),(x+w,y+h)],fill=255));m=S(.35,.65,G(m,jig)+.10*fbm(20,.8)*(G(m,3)>.02)*(G(m,3)<.98));e=np.clip(G(m,2.5)*(1-G(m,2.5))*4,0,1);return mul(lay(im,m*.85,im.mean((0,1))*np.array(c)*(1+0*m[...,None])),e,(edge,)*3)
def pond(k,p=1.7,f=2): # low places where water stands: body and its dried rim
  h=fbm(f,p);b=S(k,k+.35,h);rim=np.exp(-((h-k)/.05)**2)+.5*np.exp(-((h-k-.16)/.035)**2);return b,np.clip(rim,0,1),h
def spots(n,lo,hi,blur=1.):return draw(lambda d:[off(d,'ellipse',[(x-r,y-r),(x+r,y+r)],fill=int(R.integers(90,255))) for x,y,r in((*(R.random(2)*N),R.uniform(lo,hi)) for _ in range(n))],blur)
gr=lambda k:(1+k*fbm(60,.25))[...,None]
def road():
  im=one()*(1+.07*fbm(1,1.6)+.045*fbm(12,.9))[...,None]*gr(.06)
  for r,c in zip(rects(7,60,250),(.80,.87,1.12,.78,1.09,.9,.84)):im=patch(im,r,(c,c,c*1.01))
  for q in range(1):
    y=R.uniform(0,N);im=patch(im,((0,y,N,R.uniform(22,34)) if q else (R.uniform(0,N),0,30,N)),(.82,.82,.84),.68)
  im=mul(im,draw(lambda d:[crack(d,*(R.random(2)*N),R.random()*6.3,int(R.integers(20,70)),5) for _ in range(6)],1.),(.62,.62,.64)) # sealed cracks
  im=mul(im,draw(lambda d:[crack(d,*(R.random(2)*N),R.random()*6.3,int(R.integers(14,46)),1) for _ in range(26)],.6)*1.0,(.5,.5,.5))
  im=mul(im,np.clip(spots(60,4,17,5)*1.3,0,1)*S(-.5,.6,fbm(8,1.)),(.66,.65,.66));b,rm,_=pond(1.1);im=mul(im,b,(.88,.88,.88));im=lay(im,rm*.12,(1.25,1.22,1.15))
  for _ in range(3):
    x,y=R.random(2)*N;o=draw(lambda d:off(d,'ellipse',[(x-15,y-15),(x+15,y+15)],fill=255),.7);i=draw(lambda d:off(d,'ellipse',[(x-12.5,y-12.5),(x+12.5,y+12.5)],fill=255),.7);yy,xx=np.mgrid[0:N,0:N];w=.5+.5*np.sign(np.sin(xx*1.05)*np.sin(yy*1.05));im=lay(im,o,(1.18,1.17,1.14));im=lay(im,np.clip(o-i,0,1),(.45,.45,.45));im=im*(1-i[...,None])+i[...,None]*(.52+.24*w)[...,None]
  return im
def paving():
  im=one()*(1+.06*fbm(1,1.5)+.03*fbm(10,.8))[...,None]*gr(.04);b,rm,h=pond(.7);im=mul(im,b,(.84,.835,.82));im=mul(im,rm*.7,(.86,.84,.80))
  for r,c in zip(rects(6,50,190),(1.09,.93,1.07,.9,1.05,.94)):
    r=tuple(round(v/25.6)*25.6 for v in r);im=patch(im,r,(c,c,c*.985),.90,.6)
  im=mul(im,spots(900,.8,2.3,.6),(.55,.54,.53));im=mul(im,np.clip(spots(46,5,22,6)*1.4,0,1)*S(-.4,.8,fbm(9,1.)),(.74,.72,.69))
  im=mul(im,S(.9,2.4,fbm(5,1.2)),(.80,.80,.74));im=mul(im,draw(lambda d:[crack(d,*(R.random(2)*N),R.random()*6.3,int(R.integers(8,30)),1) for _ in range(16)],.6),(.55,.54,.52));return im
def soil():
  h=fbm(2,1.4);im=one()*(1+.13*h+.08*fbm(14,.8))[...,None]*gr(.09);im=mul(im,S(.6,1.6,fbm(2,1.6)),(.72,.69,.66));t=S(.5,1.5,fbm(5,1.1)+.4*fbm(40,.5));im=mul(im,t*.8,(.70,.86,.52))
  ru=np.zeros((N,N))
  for _ in range(4):
    x,y=R.random(2)*N;a=R.random()*6.3;P=[]
    for i in range(110):a+=R.normal(0,.035);x+=np.cos(a)*10;y+=np.sin(a)*10;P.append((x,y,a))
    for s in(-38,38):ru=np.maximum(ru,draw(lambda d:off(d,'line',[(x+np.cos(a+1.57)*s,y+np.sin(a+1.57)*s) for x,y,a in P],fill=255,width=13,joint='curve'),2.5))
  im=mul(im,ru*(.6+.4*S(-1,1,fbm(20,.6))),(.76,.74,.71));p=spots(1500,1.,3.4,.5);im=lay(im,p*.6,(1.42,1.38,1.30));im=mul(im,np.clip(np.roll(p,(2,2),(0,1))-p,0,1)*.7,(.5,.5,.5));return im
def streaks(n,l0,l1,w0,w1,starts=None):
  a=np.zeros((N,N));r=np.arange(N)
  for _ in range(n):
    x=R.integers(0,N);y=R.integers(0,N) if starts is None else int(starts[R.integers(0,len(starts))]);L=int(R.uniform(l0,l1));w=R.uniform(w0,w1);q=int(w*3)+2;xs=np.arange(-q,q+1);f=np.exp(-(np.arange(L)/L)*2.6)*np.clip(np.arange(L)/6,0,1);wob=np.cumsum(R.normal(0,.12,L));s=np.exp(-((xs[None]-wob[:,None])/w)**2)*f[:,None]*R.uniform(.3,1);a[np.ix_((y+np.arange(L))%N,(x+xs)%N)]=np.maximum(a[np.ix_((y+np.arange(L))%N,(x+xs)%N)],s)
  return a
def roof(green):
  im=one()*(1+.05*fbm(1,1.6)+.035*fbm(10,.8))[...,None]*gr(.04);y,x=np.mgrid[0:N,0:N];
  if green:
    v=R.normal(1,.035,16)[(y//64)];im*=G(v,3)[...,None];wn=S(.95,1.7,fbm(3,1.25)+.35*fbm(40,.4));im=lay(im,wn*.8,(1.85,1.42,1.62));e=np.clip(G(wn,2)*(1-G(wn,2))*4,0,1);im=mul(im,e*.5,(.75,.8,.75))
    for r in rects(5,60,210):im=patch(im,r,(R.uniform(.88,1.12),)*3,.9,1.)
  else:
    v=R.normal(1,.05,16)[(y//64)];im*=v[...,None];wv=y+2.5*fbm(3,1.5);se=np.exp(-((wv%64-3)/2.)**2);im=mul(im,se,(.62,.62,.62));im=lay(im,np.exp(-((wv%64-7)/1.6)**2)*.35,(1.2,1.2,1.18))
    for r,c in zip(rects(6,50,220),(1.22,.85,1.16,.8,1.1,.9)):im=patch(im,r,(c,c,c*.99),.72,1.)
  b,rm,h=pond(.75);im=mul(im,b,(.80,.80,.76) if not green else (.80,.82,.78));im=lay(im,rm*.28,(1.32,1.28,1.18));im=mul(im,S(1.35,2.2,h)*S(-.6,.9,fbm(24,.6)),(.52,.56,.42)) # moss where it stays wet
  im=mul(im,draw(lambda d:[crack(d,*(R.random(2)*N),R.random()*6.3,int(R.integers(20,60)),2) for _ in range(12)],.7),(.55,.55,.54));im=mul(im,spots(260,.8,3,.7),(.6,.6,.58));return im
def grime():
  im=one()*(1+.05*fbm(1,1.6)+.02*fbm(16,.7))[...,None]*gr(.03);st=np.arange(0,N,256)
  im=mul(im,np.clip(streaks(330,120,420,2,9,st),0,1),(.66,.65,.61));im=mul(im,np.clip(streaks(150,60,300,1,3),0,1),(.62,.60,.56));im=mul(im,np.clip(streaks(18,90,260,2,5),0,1),(.88,.66,.48));im=lay(im,np.clip(streaks(60,80,260,3,8,st),0,1)*.3,(1.22,1.21,1.17))
  for r,c in zip(rects(7,30,140),(1.07,.94,1.09,.95,1.05,.93,1.06)):im=patch(im,r,(c,c,c),.93,1.2)
  im=mul(im,draw(lambda d:[crack(d,*(R.random(2)*N),R.normal(1.57,.6),int(R.integers(8,34)),1) for _ in range(16)],.6),(.55,.54,.52));return im
L=[road(),paving(),soil(),roof(0),roof(1),grime()]
L=[np.clip(l/l.mean()*.5,0,1) for l in L];im=np.concatenate(L,0);I=Image.fromarray((im*255).round().astype('u1'));B=io.BytesIO();I.save(B,'WEBP',quality=66,method=6)
P=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','js','weatherpack.js');open(P,'w').write("window.WEATHERSKIN='data:image/webp;base64,"+base64.b64encode(B.getvalue()).decode()+"';\n");print(len(B.getvalue()))
if len(sys.argv)>1:v=np.concatenate([np.concatenate(L[:3],1),np.concatenate(L[3:],1)],0);Image.fromarray((v*255).astype('u1')).resize((1800,1200)).save(sys.argv[1],quality=90)
