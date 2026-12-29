"""skins.py : four wall surfaces as slope + shade, tiling: roughcast, brick (8 x 16 courses), flecked granite, board-marked concrete -> js/skinpack.js"""
import numpy as np,io,base64
from PIL import Image
from scipy import ndimage as nd
N=512;R=np.random.default_rng(7)
def fbm(o,p=1.0,sx=1,sy=1): # tiling noise by shaped spectrum
  f=np.fft.fft2(R.standard_normal((N,N)));k=np.fft.fftfreq(N)*N;X,Y=np.meshgrid(k*sx,k*sy);r=np.hypot(X,Y);r[0,0]=1;g=np.real(np.fft.ifft2(f/r**p*(r>o)));return (g-g.mean())/g.std()
def mix(a,b,t):return a*(1-t)+b*t
def out(h,al,k): # h in m-ish units
  gx=(np.roll(h,-1,1)-np.roll(h,1,1))*k;gy=(np.roll(h,-1,0)-np.roll(h,1,0))*k;ao=np.clip(1+(h-nd.gaussian_filter(h,5,mode='wrap'))*.22,.55,1.15);return np.stack([.5-gx*.5,.5-gy*.5,np.clip(al*ao*.5,0,1)],2)
g=nd.gaussian_filter(R.standard_normal((N,N)),1.6,mode='wrap');g/=g.std()
plaster=out(np.maximum(g,-.4)*.8+fbm(2,1.4)*.35,1+.06*fbm(1,1.5)+.03*g,.16)
y,x=np.mgrid[0:N,0:N];row=y//32;xo=(x+32*(row%2))%N;bx,by=xo%64,y%32
ed=np.minimum(np.minimum(bx,63-bx)-1.2,np.minimum(by,31-by)*1.0-1.2)+fbm(8,1.1)*.55;b=nd.gaussian_filter(np.clip(ed/2.2,0,1),.7,mode='wrap');bid=(row*8+xo//64)%128;tone=R.normal(1,.13,128)[bid];tilt=R.normal(0,.012,128)[bid]*(by-16)
brick=out(b*2.2+tilt+fbm(6,.9)*.22*b,mix(1.12,tone*(1+.07*fbm(5,.8)),b),.22)
f1=nd.gaussian_filter(R.standard_normal((N,N)),1.1,mode='wrap');f1/=f1.std();granite=out(f1*.10,1+.15*np.clip(f1-.9,0,1.4)-.26*np.clip(-f1-1.1,0,1.3)+.03*fbm(1,1.6),.10)
bd=(x//64);bt=R.normal(0,.35,8)[bd];gr=fbm(1,1.1,sx=1,sy=9);hole=np.zeros((N,N))
for cx in(128,384):
  for cy in(128,384):hole+=np.exp(-np.clip(np.hypot(x-cx,y-cy)-5,0,9)**2/3)
pit=np.clip(fbm(26,.5)-2.3,0,1);lip=np.exp(-((x%64)-32.)**2*0)*((x%64)<1.5)
conc=out(bt+gr*.22-hole*2.5-pit*2.2+lip*1.2,1+.05*gr+.07*fbm(1,1.6)-.32*hole-.18*pit+R.normal(0,.03,8)[bd],.16)
im=np.concatenate([plaster,brick,granite,conc],0);I=Image.fromarray((np.clip(im,0,1)*255).round().astype('u1'));I.save('/tmp/skins.png');B=io.BytesIO();I.save(B,'WEBP',quality=74,method=6);open('/home/user/haetae/js/skinpack.js','w').write("window.WALLSKIN='data:image/webp;base64,"+base64.b64encode(B.getvalue()).decode()+"';");print(len(B.getvalue()))
