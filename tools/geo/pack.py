# one JPEG (imagery) and one grey PNG (water mask 1024 rows, heights 512 rows, building records) per z10 square
import numpy as np,glob,os,pickle,json,shapely,sys,concurrent.futures as cf
from PIL import Image,ImageFilter
from rasterio.features import rasterize
from rasterio.transform import from_bounds
C=20037508.342789244; w10=2*C/1024
W=[r for r in pickle.load(open('wat.pkl','rb')) if r[0]!='physical']; WB=np.array([r[2] for r in W])
def mx(lon): return lon/180*C
def my(lat): return np.log(np.tan(np.pi/4+np.radians(lat)/2))/np.pi*C
def geo(X,Y): return X/C*180,np.degrees(2*np.arctan(np.exp(Y/C*np.pi))-np.pi/2)
def dem(x,y):
    o=np.zeros((512,512),np.float32)
    for i in (0,1):
        for j in (0,1):
            f=f'dem/{x*2+i}_{y*2+j}.png'
            if os.path.exists(f): q=np.asarray(Image.open(f).convert('RGB')).astype(np.float32); o[j*256:j*256+256,i*256:i*256+256]=q[...,0]*256+q[...,1]+q[...,2]/256-32768
    return o
def water(x,y,z,n):
    s=2*C/2**z; b=(x*s-C,C-(y+1)*s,(x+1)*s-C,C-y*s); lo=geo(b[0],b[1]); hi=geo(b[2],b[3]); I=np.nonzero((WB[:,0]<hi[0])&(WB[:,2]>lo[0])&(WB[:,1]<hi[1])&(WB[:,3]>lo[1]))[0]
    if not len(I): return np.zeros((n,n),np.uint8),np.zeros((n,n),bool)
    G=[(shapely.transform(shapely.from_wkb(W[i][3]),lambda c:np.stack([mx(c[:,0]),my(c[:,1])],1)),W[i][0]=='ocean') for i in I]; N=n*2; T=from_bounds(*b,N,N)
    r=rasterize([(g,1) for g,o in G],(N,N),transform=T,dtype='uint8'); oc=[g for g,o in G if o]; r2=rasterize([(g,1) for g in oc],(N,N),transform=T,dtype='uint8') if oc else r*0
    ds=lambda a:(a.reshape(n,2,n,2).mean((1,3)))
    return (ds(r)*255).astype(np.uint8),ds(r2)>.99
def hs(x,y):
    _,oc=water(x,y,10,1024); o5=oc[::2,::2]&oc[1::2,1::2]; return np.where(o5,0,np.maximum(dem(x,y),.5))
def corner(x,y):          # heights at cell corners, 513 x 513, so neighbouring squares share their edges
    b=np.zeros((514,514),np.float32); b[1:-1,1:-1]=hs(x,y)
    for i in(-1,0,1):
        for j in(-1,0,1):
            if i or j:
                n=hs(x+i,y+j); si=slice(-1,None) if i<0 else slice(0,1) if i>0 else slice(None); sj=slice(-1,None) if j<0 else slice(0,1) if j>0 else slice(None)
                b[(slice(0,1) if j<0 else slice(-1,None) if j>0 else slice(1,-1)),(slice(0,1) if i<0 else slice(-1,None) if i>0 else slice(1,-1))]=n[sj,si]
    return (b[1:,1:]+b[:-1,1:]+b[1:,:-1]+b[:-1,:-1])/4
def flat(img,m):          # calm the water in the picture: compresses well and the game draws its own waves
    im=Image.fromarray(img); k=(m>250).astype(np.float32); n=img.shape[0]; q=16
    a=img.astype(np.float32)*k[...,None]; s=a.reshape(n//q,q,n//q,q,3).mean((1,3)); c=k.reshape(n//q,q,n//q,q).mean((1,3))
    for _ in range(6): 
        p=np.pad(s,((1,1),(1,1),(0,0)),'edge'); s=(p[:-2,1:-1]+p[2:,1:-1]+p[1:-1,:-2]+p[1:-1,2:]+4*p[1:-1,1:-1])/8; p=np.pad(c,1,'edge'); c=(p[:-2,1:-1]+p[2:,1:-1]+p[1:-1,:-2]+p[1:-1,2:]+4*p[1:-1,1:-1])/8
    f=np.clip(s/np.maximum(c,1e-3)[...,None],0,255).astype(np.uint8); f=np.asarray(Image.fromarray(f).resize((n,n),Image.BICUBIC)); return np.where(m[...,None]>250,f,img)
def job(t):
    x,y=t; img=np.load(f'img/{x}_{y}.npy').transpose(1,2,0); m,oc=water(x,y,10,1024); none=img.sum(2)==0
    h=corner(x,y); o5=oc[::2,::2]&oc[1::2,1::2]; land=1-(o5.mean())
    if land<.0008: return None
    if none.any(): img=np.where(none[...,None],np.array([14,30,40],np.uint8),img)
    img=flat(img,m); Image.fromarray(img).save(f'out/{x}_{y}.jpg',quality=80,subsampling=2,progressive=False)
    v=np.round(h*4).astype(np.uint16); B=BB[(BT[:,0]==x)&(BT[:,1]==y)]; B=B[np.argsort(-B[:,5]*B[:,6])]
    u=(mx(B[:,0])+C)/w10-x; vv=(C-my(B[:,1]))/w10-y; r=np.zeros((len(B),10),np.uint8); q=lambda a:np.clip(np.round(a),0,65535).astype(np.uint16)
    for i,a in enumerate([u*65536,vv*65536,B[:,2]*10,B[:,3]*10]): a=q(a); r[:,i*2]=a>>8; r[:,i*2+1]=a&255
    r[:,8]=np.round((B[:,4]%np.pi)/np.pi*255).astype(np.uint8); r[:,9]=np.clip(np.sqrt(B[:,5]*110),1,255).astype(np.uint8)
    # records stored by field, so that neighbouring bytes look alike
    n=len(B); f=r.T.reshape(-1); f=np.concatenate([np.array([n>>16,n>>8&255,n&255],np.uint8),f]); f=np.pad(f,(0,-len(f)%1026)).reshape(-1,1026)
    G=np.concatenate([np.pad(m,((0,0),(0,2)),'edge'),np.concatenate([(v>>8).astype(np.uint8),(v&255).astype(np.uint8)],1),f]); Image.fromarray(G).save(f'out/{x}_{y}.png',compress_level=9)
    s=lambda e:os.path.getsize(f'out/{x}_{y}.{e}'); lat=geo(0,C-(y+.5)*w10)[1]
    return x,y,n,int(h.max()),s('jpg'),s('png')
a=np.concatenate([np.load(f) for f in sorted(glob.glob('bld/*.npy'),key=lambda f:int(f[4:-4]))])
# guess missing heights: slabs that stand among other slabs in a built-up square are flats, the rest are low
def guess(a):
    rng=np.random.default_rng(3); X=a[:,0]*88400; Y=a[:,1]*110950; s=np.sort(a[:,2:4],1); slab=(s[:,0]>8)&(s[:,0]<21)&(s[:,1]>28)&(s[:,1]<130); un=a[:,5]<=0
    def cnt(sel,c): k=np.floor(X/c).astype(np.int64)*1000003+np.floor(Y/c).astype(np.int64); u,i=np.unique(k,return_inverse=True); return np.bincount(i,weights=sel.astype(float))[i],i
    ns,ci=cnt(slab,260); tall,_=cnt(a[:,5]>=14,1200); allb,_=cnt(np.ones(len(a)),1200)
    apt=un&slab&(ns>=4)&((tall>=25)|(allb>=170)); lev=rng.choice([15,15,15,12,18,20,24,28],ci.max()+1)[ci]; big=a[:,6]>2600
    h=np.where(apt,lev*2.85+rng.integers(-1,2,len(a))*2.85,np.where(big,9+rng.random(len(a))*5,np.where(allb>=170,9+rng.random(len(a))*8,6+rng.random(len(a))*4)))
    a[:,5]=np.where(un,h,a[:,5]); print('guessed',un.sum(),'flats',apt.sum()); return a
if __name__=='__main__' or True:
    BB=guess(a.copy()); BT=np.stack([((BB[:,0]+180)/360*1024).astype(int),((1-np.log(np.tan(np.radians(BB[:,1]))+1/np.cos(np.radians(BB[:,1])))/np.pi)/2*1024).astype(int)],1)
if __name__=='__main__':
    os.makedirs('out',exist_ok=True); T=[(x,y) for x in range(870,881) for y in range(392,413)]
    if len(sys.argv)>1: T=[tuple(map(int,q.split(','))) for q in sys.argv[1:]]
    T=[t for t in T if t not in((878,409),(878,410),(879,408),(879,409),(879,410),(880,408),(880,409),(880,410),(880,411),(879,411),(878,411),(880,412),(879,412))]
    with cf.ProcessPoolExecutor(4) as e: R=[r for r in e.map(job,T) if r]
    if len(T)>20: json.dump(R,open('tiles.json','w'))
    print(len(R),'jpg',sum(r[4] for r in R)/1e6,'png',sum(r[5] for r in R)/1e6); print(R[:6])
