"""grounds.py : six ground surfaces as slope (r,g) + shade (b), tiling, all original: asphalt, paving blocks, concrete slab, turf, ploughed soil and gravel, forest floor -> js/groundpack.js"""
import numpy as np,io,base64
from PIL import Image
from scipy import ndimage as nd
N=512;R=np.random.default_rng(23)
def fbm(o,p=1.0,sx=1,sy=1):
  f=np.fft.fft2(R.standard_normal((N,N)));k=np.fft.fftfreq(N)*N;X,Y=np.meshgrid(k*sx,k*sy);r=np.hypot(X,Y);r[0,0]=1;g=np.real(np.fft.ifft2(f/r**p*(r>o)));return (g-g.mean())/g.std()
G=lambda a,s:nd.gaussian_filter(a,s,mode='wrap')
def out(h,al,k):
  gx=(np.roll(h,-1,1)-np.roll(h,1,1))*k;gy=(np.roll(h,-1,0)-np.roll(h,1,0))*k;ao=np.clip(1+(h-G(h,5))*.30,.5,1.2);return np.stack([.5-gx*.5,.5-gy*.5,np.clip(al*ao*.5,0,1)],2)
def cells(n,j=.9,aniso=1.): # tiling worley: nearest, second, id
  P=R.random((n,n,2));yy,xx=np.mgrid[0:N,0:N]*n/N;d1=np.full((N,N),9.);d2=d1.copy();idn=np.zeros((N,N),int);cy,cx=np.floor(yy).astype(int),np.floor(xx).astype(int)
  for a in(-1,0,1):
    for b in(-1,0,1):
      qy,qx=cy+a,cx+b;p=P[qy%n,qx%n];d=np.hypot((qx+.5+(p[...,0]-.5)*j-xx),(qy+.5+(p[...,1]-.5)*j-yy)*aniso);m=d<d1;d2=np.where(m,d1,np.minimum(d2,d));idn=np.where(m,(qy%n)*n+qx%n,idn);d1=np.where(m,d,d1)
  return d1,d2,idn
y,x=np.mgrid[0:N,0:N]
# asphalt: stone chips in tar, worn patches, a few hair cracks
d1,d2,i=cells(110);chip=np.clip((d2-d1)*2.2,0,1);tn=R.normal(1,.17,110*110)[i];c1,c2,_=cells(4,1.);cr=np.clip(1-(c2-c1+fbm(6,1.2)*.012)*46,0,1)*(G(R.random((N,N)),40)>.5)
asph=out(chip*.9+fbm(3,1.2)*.25-cr*1.2,(.86+.20*chip*tn+.06*fbm(1,1.5))*(1-.20*cr),.17)
# paving blocks, 200 x 100 mm in basket rows: 16 x 32 to the tile
row=y//16;xo=(x+16*(row%2))%N;bx,by=xo%32,y%16;ed=np.minimum(np.minimum(bx,31-bx)-.8,np.minimum(by,15-by)-.8)+fbm(10,1.)*.25;b=G(np.clip(ed/1.6,0,1),.6);bid=(row*16+xo//32)%512;t=R.normal(1,.09,512)[bid]
pave=out(b*1.7+R.normal(0,.10,512)[bid]*b+fbm(20,.6)*.12,(.60+.40*b)*t*(1+.05*fbm(1,1.6))+.02*fbm(40,.2),.20)
# concrete slab: broom marks, stains, pits
pit=np.clip(fbm(30,.4)-2.4,0,1);conc=out(fbm(1,1.0,1,10)*.28-pit*1.8+fbm(4,1.3)*.3,1+.09*fbm(1,1.6)+.03*fbm(20,.4,1,8)-.25*pit,.16)
# turf: blades combed in tufts
h=np.zeros((N,N));al=np.zeros((N,N));fl=fbm(2,1.5)
for k in range(5200):
  a=R.normal(0,.55)+(R.integers(0,2)*np.pi)+np.pi/2;l=R.integers(9,24);px,py=R.random(2)*N;top=.35+R.random()*.65;s=R.normal(1,.17)
  for q in range(l):
    f=q/l;X=int(px+np.cos(a+f*.5)*q)%N;Y=int(py+np.sin(a+f*.5)*q)%N;v=top*(1-.5*f)
    if v>h[Y,X]:h[Y,X]=v;al[Y,X]=s*(.75+.5*f)
al=np.where(h>0,al,.42);h=G(h,.55);turf=out(h*2.0+fl*.3,G(al,.45)*(1+.10*fl),.16)
# soil: clods and pebbles
d1,d2,i=cells(34);e1,e2,j=cells(12);st=np.clip(1-d1*1.5,0,1)*(R.random(34*34)[i]>.45)*R.uniform(.5,1.2,34*34)[i];soil=out(st*2.6+fbm(3,1.1)*1.0+fbm(30,.7)*.25,1+.13*fbm(2,1.3)+.22*st*R.normal(0,1,34*34)[i].clip(-1,1.4),.14)
# forest floor: fallen leaves one over another, needles
H=fbm(3,1.2)*.3;A=.72+.06*fbm(2,1.2);yy,xx=np.mgrid[-11:12,-11:12]
for k in range(4200):
  a=R.random()*6.283;L=R.uniform(5,10.5);W=L*R.uniform(.38,.62);u=(xx*np.cos(a)+yy*np.sin(a))/L;v=(-xx*np.sin(a)+yy*np.cos(a))/W;m=(np.abs(v)<(1-u*u)*(1+.12*np.sin(u*9)))&(np.abs(u)<1);px,py=R.integers(0,N,2);Y=(py+yy)%N;X=(px+xx)%N;s=R.normal(1.02,.22);lift=k/4200*1.0
  H[Y,X]=np.where(m,lift+.5*v*v+.25*u,H[Y,X]);A[Y,X]=np.where(m,s*(1-.18*(np.abs(v)<.09)),A[Y,X])
leaf=out(G(H,.6)*1.6,G(A,.45),.18)
im=np.concatenate([asph,pave,conc,turf,soil,leaf],0);im=np.clip(im,0,1);I=Image.fromarray((im*255).round().astype('u1'));I.save('/tmp/grounds.png');B=io.BytesIO();I.save(B,'WEBP',quality=52,method=6)
open('/home/user/haetae/js/groundpack.js','w').write("window.GROUNDSKIN='data:image/webp;base64,"+base64.b64encode(B.getvalue()).decode()+"';\n");print(len(B.getvalue()),[round(float(im[k*N:k*N+N,:,2].mean()),3) for k in range(6)])
Image.fromarray(np.concatenate([(np.repeat(im[k*N:k*N+N,:,2:3],3,2)*255).astype('u1') for k in range(6)],1)).resize((1536,256)).save('/tmp/grounds_v.jpg')
