# pack city squares into greyscale pictures: small buildings (8 bytes each) then roads and bridge spans
import shapely.ops,numpy as np,pickle,shapely,collections,os,json,concurrent.futures as cf
from shapely.ops import linemerge
from PIL import Image
from city import S
OUT='/home/user/haetae/geo'; M=40075016.6856/4096*np.cos(np.radians(36.2))   # metres per square on the flat plane
def rows(a,w=1024): n=-(-len(a)//w); b=np.zeros(n*w,np.uint8); b[:len(a)]=a; return b.reshape(n,w)
u16=lambda v:(np.clip(v,0,65535).astype(np.uint16))
hl=lambda v:np.concatenate([(v>>8).astype(np.uint8),(v&255).astype(np.uint8)])
def one(a):
    c,B,R=a; X,Y=c; out=[]
    fx=np.cos(np.radians(36.2))/np.cos(np.radians(np.degrees(np.arctan(np.sinh(np.pi*(1-2*(Y+.5)/4096))))))   # true metres to plane metres
    o=np.lexsort((B[:,0]*64//1,B[:,1]*64//1)) if len(B) else []; B=B[o] if len(B) else B.reshape(0,7)
    b=[hl(u16((B[:,0]-X)*65536)),hl(u16((B[:,1]-Y)*65536)),*(np.clip(B[:,k]*fx*2,2,255).astype(np.uint8) for k in(2,3)),(np.mod(B[:,4],np.pi)/np.pi*255).astype(np.uint8),np.clip(B[:,5]*10,0,255).astype(np.uint8)]
    P=[];H=[]
    for k,w,br,g in R:
        q=shapely.get_coordinates(shapely.simplify(g,.9/M))
        if len(q)<2: continue
        for i in range(0,len(q)-1,60):
            s=q[i:i+61]; 
            if len(s)<2: continue
            H.append((k|(128 if br else 0),int(w*8),len(s))); P.append(s)
    P=np.concatenate(P) if P else np.zeros((0,2)); H=np.array(H,np.uint8).reshape(-1,3)
    b+=[H[:,0],H[:,1],H[:,2],hl(u16((P[:,0]-X+.5)/2*65536)),hl(u16((P[:,1]-Y+.5)/2*65536))]
    h=np.zeros(12,np.uint8); 
    for i,n in enumerate((len(B),len(H),len(P))): h[i*4:i*4+4]=[n>>24&255,n>>16&255,n>>8&255,n&255]
    f=f'{OUT}/c{X}_{Y}.png'; Image.fromarray(rows(np.concatenate([h,*b]))).save(f); return X,Y,len(B),len(H),len(P),os.path.getsize(f)
if __name__=='__main__':
    B=np.load('cd/b.npy'); R=pickle.load(open('cd/roads.pkl','rb')); G=shapely.from_wkb(np.array([r[3] for r in R],object)); L=collections.defaultdict(list); br=collections.defaultdict(list)
    for r,g in zip(R,G):
        if r[2]: br[(r[0],r[1])].append(g); continue
        m=g.interpolate(.5,normalized=True) if g.length*M<1500 else None
        for q in ([g] if m else [shapely.ops.substring(g,i/8,(i+1)/8,normalized=True) for i in range(8)]):
            m=q.interpolate(.5,normalized=True); L[(int(m.x),int(m.y))].append((r[0],r[1],False,q))
    n=0
    for (k,w),g in br.items():
        z=linemerge(g); 
        for q in (z.geoms if hasattr(z,'geoms') else [z]):
            m=q.interpolate(.5,normalized=True); L[(int(m.x),int(m.y))].append((k,w,True,q)); n+=1
    print('bridges',n); C=(B[:,0]).astype(int)*10000+B[:,1].astype(int); o=np.argsort(C,kind='stable'); B=B[o]; C=C[o]
    J=[(c,B[np.searchsorted(C,c[0]*10000+c[1]):np.searchsorted(C,c[0]*10000+c[1]+1)],L.get(c,[])) for c in sorted(S)]
    with cf.ProcessPoolExecutor(4) as e: T=list(e.map(one,J,chunksize=4))
    T=[t for t in T if t[2]+t[3]>20]; json.dump(T,open('cells.json','w')); print(len(T),sum(t[5] for t in T)/1e6,'MB'); print(sorted(T,key=lambda t:-t[2])[:4],max(t[3] for t in T))
