# close-layer packs: gzip of plain arrays per square. Buildings (true outline, use, height), roads, and a ground-use picture
import numpy as np,pickle,shapely,shapely.ops,collections,os,json,gzip,glob,concurrent.futures as cf
from shapely.ops import linemerge
from PIL import Image,ImageDraw
from cset import cells
from foot import tx,ty
M=40075016.6856/4096*np.cos(np.radians(36.2)); LUN=2048
hi=lambda v:np.concatenate([(v>>8).astype(np.uint8),(v&255).astype(np.uint8)])
u16=lambda v:np.clip(np.round(v),0,65535).astype(np.uint16)
def rng(i): return np.random.default_rng(i)
def one(a):
    (X,Y),B,R,L,P=a; lat=np.degrees(np.arctan(np.sinh(np.pi*(1-2*(Y+.5)/4096)))); fx=np.cos(np.radians(36.2))/np.cos(np.radians(lat))
    out=[]
    # --- buildings, filed by 16 x 16 blocks
    def pack(B,part):
        B=[b for b in B]; k=[min(15,int((ty(b[1])-Y)*16))*16+min(15,int((tx(b[0])-X)*16)) for b in B]; o=sorted(range(len(B)),key=lambda i:(k[i],-B[i][4])); cnt=np.bincount([k[i] for i in o],minlength=256).astype(np.uint16) if o else np.zeros(256,np.uint16)
        cx=[];cz=[];nv=[];ty_=[];hh=[];mh=[];q=[];ob=[]
        for i in o:
            s0,s1,kx,c,area,h,uk,t,m=B[i]; c=np.round(c*fx*4).astype(int); c=np.clip(c,-32000,32000); keep=np.any(c!=np.roll(c,1,0),1); c=c[keep]
            if len(c)<3: c=np.array([[-8,-8],[8,-8],[8,8],[-8,8]])
            cx.append((tx(s0)-X)*65536); cz.append((ty(s1)-Y)*65536); nv.append(min(255,len(c))); ty_.append(t|(uk<<4)); hh.append(h*10); mh.append(m*10)
            c=c[:255]; q.append(np.stack([c[:,0],-c[:,1]],1)); e=np.roll(c,-1,0)-c; l=np.hypot(*e.T); g=e[np.argmax(l)]; an=np.arctan2(g[1],g[0]); u=c@[np.cos(an),np.sin(an)]; v=c@[-np.sin(an),np.cos(an)]; w,d=np.ptp(u)/4,np.ptp(v)/4; f=np.sqrt(np.clip(area*fx*fx/(w*d+1e-6),.3,1)); ob.append((min(255,w*f*2),min(255,d*f*2),np.mod(an,np.pi)/np.pi*255))
        n=len(o); V=np.concatenate(q) if q else np.zeros((0,2),int); D=V.copy()
        if n:
            st=np.concatenate([[0],np.cumsum([len(v) for v in q])[:-1]]); D[1:]-=V[:-1]; D[st]=V[st]
        esc=np.any(np.abs(D)>127,1); E=np.where(esc[:,None],-128,D).astype(np.int8); X2=D[esc].astype(np.int16).view(np.uint16).reshape(-1); ob=np.array(ob).reshape(-1,3)
        r=[hi(cnt),hi(u16(np.array(cx)))if n else b'',hi(u16(np.array(cz)))if n else b'',np.array(nv,np.uint8),np.array(ty_,np.uint8),hi(u16(np.array(hh)))if n else b'']
        r+=[hi(u16(np.array(mh)))if n else b''] if part else [np.round(ob[:,j]).astype(np.uint8) for j in range(3)]
        r+=[E[:,0],E[:,1],hi(X2)]; return [n,len(V),len(X2)],r
    h1,b1=pack(B,False); h2,b2=pack(P,True)
    # --- roads
    PT=[];H=[]
    for k,w,br,g in R:
        q=shapely.get_coordinates(shapely.simplify(g,.9/M))
        for i in range(0,len(q)-1,60):
            s=q[i:i+61]
            if len(s)<2: continue
            H.append((k|(128 if br else 0),int(w*8),len(s))); PT.append(s)
    PT=np.concatenate(PT) if PT else np.zeros((0,2)); H=np.array(H,np.uint8).reshape(-1,3); r=[H[:,0],H[:,1],H[:,2],hi(u16((PT[:,0]-X+.5)/2*65536)),hi(u16((PT[:,1]-Y+.5)/2*65536))]
    # --- ground use
    im=Image.new('L',(LUN,LUN),0); d=ImageDraw.Draw(im); z=[(c,shapely.from_wkb(w)) for c,w in L]; order={6:0,7:0,8:0,9:1,11:1,5:2,1:3,2:4,12:4,10:5,4:6,3:7}; z.sort(key=lambda t:(order.get(t[0],0),-t[1].area))
    for c,g in z:
        for p in (g.geoms if hasattr(g,'geoms') else [g]):
            q=lambda ring:[((tx(x)-X)*LUN,(ty(y)-Y)*LUN) for x,y in np.asarray(ring.coords)[:,:2]]
            e=q(p.exterior)
            if len(e)<3: continue
            if p.interiors:
                x0=max(0,int(min(v[0] for v in e))-1);y0=max(0,int(min(v[1] for v in e))-1);x1=min(LUN,int(max(v[0] for v in e))+2);y1=min(LUN,int(max(v[1] for v in e))+2)
                if x1<=x0 or y1<=y0: continue
                sh=lambda r:[(a-x0,b-y0) for a,b in r]; k=Image.new('L',(x1-x0,y1-y0),0); kd=ImageDraw.Draw(k); kd.polygon(sh(e),fill=255); [kd.polygon(sh(q(i)),fill=0) for i in p.interiors if len(i.coords)>3]; im.paste(c,(x0,y0),k)
            else: d.polygon(e,fill=c)
    lu=np.asarray(im)
    head=np.array([*h1,*h2,len(H),len(PT)],np.uint32).view(np.uint8); raw=b''.join(bytes(np.ascontiguousarray(v)) if not isinstance(v,bytes) else v for v in [head,*b1,*b2,*r,lu]); z=gzip.compress(raw,9,mtime=0); open(f'ft/c{X}_{Y}.gz','wb').write(z); return X,Y,h1[0],h2[0],len(H),len(z)
if __name__=='__main__':
    import pack; from scipy.spatial import cKDTree   # the far layer already guessed missing heights: agree with it
    S=cells(); BB=pack.BB; KX=88400.;KY=110950.; T=cKDTree(BB[:,:2]*[KX,KY]); F=collections.defaultdict(list); A=[]
    for f in sorted(glob.glob('ft/b*.pkl')): A+=[b for b in pickle.load(open(f,'rb')) if (int(tx(b[0])),int(ty(b[1]))) in S]
    print(len(A),flush=True); D,I=T.query(np.array([[b[0]*KX,b[1]*KY] for b in A]),workers=4); r=rng(5); U=r.random(len(A)); n=0
    for b,d,i,u in zip(A,D,I,U):
        s0,s1,kx,c,a,h,fl,t,mh=b; h=h or fl*(2.85 if t==1 else 3.4 if t in(4,5,9) else 3.1); uk=not h
        big=d<14 and abs(BB[i,6]-a)<a*.35
        if uk:
            if big: h=BB[i,5]; n+=1
            elif t==1: h=(12+int(u*5)*3)*2.85 if a>260 else 12.5
            elif t==3: h=3.4+u*3.2
            elif t==6: h=6+u*5
            elif t==7: h=3.2
            elif t==8: h=13+int(u*3)*3.4
            elif t==12: h=3.4
            else: h=3.1+u if a<45 else (3.6 if u<.3 else 6.8 if u<.62 else 9.7 if u<.9 else 12.6) if a<110 else 6.6+int(u*3.4)*3 if a<420 else 8+u*7
        if t==0:   # no use on record: read it off the shape
            w=np.ptp(c,0); p=2*(np.hypot(*(c-np.roll(c,1,0)).T)).sum()/2; th=4*a/max(p,1)
            t=1 if big and h>=30 and th<30 and a>250 else 5 if h>=38 else 6 if a>1400 and h<16 else 4 if a>330 and h>=9 else 2 if h>=8.5 else 3 if a<130 else 4 if h>8 else 6 if a>600 else 3
        F[(int(tx(s0)),int(ty(s1)))].append((s0,s1,kx,c,a,h,(1 if big else 0)|(2 if uk else 0),t,mh))
    print('heights from far layer',n,flush=True); P=collections.defaultdict(list)
    for f in glob.glob('ft/p*.pkl'):
        for s0,s1,kx,c,a,h,fl,t,mh in pickle.load(open(f,'rb')):
            k=(int(tx(s0)),int(ty(s1)))
            if k in S: P[k].append((s0,s1,kx,c,a,h or fl*3.6 or 9,0,5,mh))
    RO=pickle.load(open('ft/roads.pkl','rb')); G=shapely.from_wkb(np.array([q[3] for q in RO],object)); L=collections.defaultdict(list); br=collections.defaultdict(list)
    for q,g in zip(RO,G):
        if q[2]: br[(q[0],q[1])].append(g); continue
        for z in ([g] if g.length*M<1500 else [shapely.ops.substring(g,i/8,(i+1)/8,normalized=True) for i in range(8)]): m=z.interpolate(.5,normalized=True); L[(int(m.x),int(m.y))].append((q[0],q[1],False,z))
    for (k,w),g in br.items():
        z=linemerge(g)
        for q in (z.geoms if hasattr(z,'geoms') else [z]): m=q.interpolate(.5,normalized=True); L[(int(m.x),int(m.y))].append((k,w,True,q))
    U=collections.defaultdict(list)
    for c,w in pickle.load(open('ft/land.pkl','rb')):
        b=shapely.from_wkb(w).bounds
        for x in range(int(tx(b[0])),int(tx(b[2]))+1):
            for y in range(int(ty(b[3])),int(ty(b[1]))+1):
                if (x,y) in S: U[(x,y)].append((c,w))
    J=[(c,F.get(c,[]),L.get(c,[]),U.get(c,[]),P.get(c,[])) for c in sorted(S)]
    with cf.ProcessPoolExecutor(5) as e: R=list(e.map(one,J,chunksize=2))
    json.dump(R,open('ft/cells.json','w')); print(len(R),sum(t[2] for t in R),sum(t[5] for t in R)/1e6,'MB',max(t[5] for t in R))
