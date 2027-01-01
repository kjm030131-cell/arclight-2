# gasatlas.py : looks through the volumes gas.py stored and lays the frames out on one sheet. python3 gasatlas.py <kind> <sim dir> <out.png> <cols> <rows> <px> [first last]
# red: heat given off, green: light from above, blue: light from the left, alpha: how much it hides. The game mixes them with its own sun.
# Every frame fills its cell; how big each really is goes into <out>.json as half widths, in half widths of the last one
import sys,os,gzip,json,numpy as np
from PIL import Image
kind,src,out=sys.argv[1:4];C,Rw,px=map(int,sys.argv[4:7]);N=C*Rw
nz=os.path.isdir(src+'/noise') and len(os.listdir(src+'/noise'))>0;D=src+('/noise/' if nz else '/data/');pre='density_noise_' if nz else 'density_';fs=sorted(f for f in os.listdir(D) if f.startswith(pre));a,b=(int(sys.argv[7]),int(sys.argv[8])) if len(sys.argv)>8 else (1,len(fs))
def uni(k,f):
    p=D+f.replace('density',k)
    if not os.path.exists(p):return None
    b=gzip.open(p).read();d=np.frombuffer(b,'<i4',6,4);return np.frombuffer(b,'<f4',d[0]*d[1]*d[2],292).reshape(d[2],d[1],d[0]).transpose(2,1,0)
K=dict(blast=(5.,2.2),burst=(5.5,2.4),dust=(3.2,1.),plume=(3.6,1.5))[kind];gnd=kind in('dust','plume')
# frames come thick at the start, where everything happens, and thin out after
u=np.linspace(0,1,N)**(1.35 if not gnd else 1.);fr=(a+u*(b-a)).round().astype(int);ims=[]
for i in fr:
    f=fs[i-1];d=np.maximum(uni('density',f),0);fl=uni('flame',f);fl=np.maximum(fl,0) if fl is not None else d*0;S=max(d.shape);k=K[0]*16/S
    e=d*k;tr=np.exp(-np.cumsum(e[:,::-1],1))[:,::-1];lg=np.cumsum(e[:,:,::-1],2)[:,:,::-1];ll=np.cumsum(e,0);top=.72*np.exp(-lg*1.1)+.28*np.exp(-lg*.25);lef=.72*np.exp(-ll*1.1)+.28*np.exp(-ll*.25);dt=tr*(1-np.exp(-e))
    al=1-np.exp(-e.sum(1));w=np.maximum(dt.sum(1),1e-5);ht=(fl*tr).sum(1)*6.4/S*K[1];ims.append(np.stack([ht,(top*dt).sum(1)/w,(lef*dt).sum(1)/w,al],-1))
sh=ims[0].shape;cx=sh[0]/2;zz=np.where(np.max([im[...,3].max(0) for im in ims],0)>.03)[0];cz=(zz[0]+zz[-1]+1)/2;box=[];hmax=0
for im in ims:
    o=(im[...,3]>.03)|(im[...,0]>.05);xs=np.where(o.any(1))[0];zs=np.where(o.any(0))[0];h=max(cx-xs[0],xs[-1]+1-cx)+2
    h=max(h,(zs[-1]+2-max(0,zs[0]))/2) if gnd else max(h,cz-zs[0],zs[-1]+1-cz)+2
    hmax=max(hmax,h);box.append(hmax)
box=np.array(box,float)
if gnd:z0=max(0,min(np.where(ims[3][...,3].any(0))[0]))
print(kind,nz,sh,'half',box[0],box[-1]);sheet=np.zeros((Rw*px,C*px,4),np.uint8)
def samp(im,X,Y):
    X=np.clip(X,0,sh[0]-1.001);Y0=np.clip(Y,0,sh[1]-1.001);x0=X.astype(int);y0=Y0.astype(int);fx=(X-x0)[None,:,None];fy=(Y0-y0)[:,None,None];P=im.transpose(1,0,2)
    return (P[y0][:,x0]*(1-fx)+P[y0][:,x0+1]*fx)*(1-fy)+(P[y0+1][:,x0]*(1-fx)+P[y0+1][:,x0+1]*fx)*fy
g=(np.arange(px)+.5)/px
for n,im in enumerate(ims):
    h=box[n];ss=2 if 2*h/px>1.2 else 1;gg=(np.arange(px*ss)+.5)/(px*ss);X=cx-h+gg*2*h;Y=(z0+2*h if gnd else cz+h)-gg*2*h;q=samp(im,X,Y);q[(Y<0)|(Y>=sh[1])]=0
    if ss>1:q=q.reshape(px,ss,px,ss,4).mean((1,3))
    q[...,0]=1-np.exp(-q[...,0]*1.4);ed=np.clip(np.minimum(np.arange(px),px-1-np.arange(px))/(px*.05),0,1);m=ed[None,:]*ed[:,None]
    if gnd:m=ed[None,:]*np.clip(np.arange(px)/(px*.05),0,1)[:,None]
    q[...,3]*=m;q[...,0]*=m;r,c=divmod(n,C);sheet[r*px:(r+1)*px,c*px:(c+1)*px]=(np.clip(q,0,1)*255).round()
Image.fromarray(sheet,'RGBA').save(out);json.dump([round(float(x/box[-1]),3) for x in box],open(out.replace('.png','.json'),'w'))
v=sheet.astype(float)/255;bg=np.array([.45,.6,.8]);rgb=(v[...,1:2]*np.array([.62,.58,.53])+v[...,2:3]*np.array([.3,.27,.24])+.05);rgb=rgb*(1-.75*(not gnd))+np.array([1.1,.32,.05])*v[...,0:1]*1.6+np.array([1,.9,.6])*np.maximum(v[...,0:1]-.55,0)*2.5;Image.fromarray((np.clip(rgb*v[...,3:4]+bg*(1-v[...,3:4]),0,1)**.8*255).astype(np.uint8)).save(out.replace('.png','_look.jpg'))
