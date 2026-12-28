# tracks for the game: open stretches only, with a smooth grade solved over the whole network, and platforms / stations. -> geo/rail.js
import pickle,re,sys,gzip,base64,json,math,os,numpy as np,scipy.sparse as sp,scipy.sparse.linalg as sl,collections
from PIL import Image
OUT=sys.argv[1]; GEO='/home/user/haetae/geo/'; TX,TY=866,392; C0=40075016.68557849
R,S=pickle.load(open('rail.pkl','rb')); kana=re.compile('[\u3040-\u30ff]')
def merc(c): c=np.asarray(c,float); x=(c[:,0]+180)/360*1024-TX; r=np.radians(c[:,1]); y=(1-np.log(np.tan(r)+1/np.cos(r))/np.pi)/2*1024-TY; return np.c_[x,y]
SZ=40075016.6856/1024*math.cos(math.radians(36.2)) # same scale as korea.js
tiles={}
def tile(i,j):
    k=(i,j)
    if k not in tiles:
        f=f'{GEO}{i+TX}_{j+TY}.png'; tiles[k]=None
        if os.path.exists(f):
            a=np.asarray(Image.open(f).convert('RGB'))[:,:,0].astype(float); tiles[k]=a[1024:1537,:513]*64+a[1024:1537,513:1026]/4
    return tiles[k]
def ground(P): # P in tile units
    o=np.full(len(P),np.nan); I=np.floor(P).astype(int)
    for k in {tuple(q) for q in I}:
        t=tile(*k)
        if t is None: continue
        s=np.where((I==k).all(1))[0]; u=(P[s]-I[s])*512; i=np.minimum(u.astype(int),511); f=u-i; a,b=i[:,1],i[:,0]
        o[s]=(t[a,b]*(1-f[:,0])+t[a,b+1]*f[:,0])*(1-f[:,1])+(t[a+1,b]*(1-f[:,0])+t[a+1,b+1]*f[:,0])*f[:,1]
    return o
def kr(c,n):
    x,y=c.mean(0)
    if n and kana.search(n): return False
    if x>128.95 and y<34.80: return False
    return y<38.02+max(0,(x-126.9))*.30 and not(x<126.75 and y>37.86)
pieces=[];len_=0
for c,cl,fl,n,lv in R:
    if cl not in('standard_gauge','subway','light_rail','monorail','tram') or not kr(c,n) or (n and ('바이크' in n or n.startswith('구 '))): continue
    F=fl or []; bad={'is_abandoned','is_disused','is_under_construction'}
    if any(bad&set(f['values']) for f in F if not f['between']): continue
    P=merc(c)*SZ; d=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))]; L=d[-1]
    if L<8: continue
    iv=lambda names:[(f['between'] or [0,1]) for f in F if set(names)&set(f['values'])]
    T=iv(['is_tunnel']); B=iv(['is_bridge']); X=iv(bad); 
    for l in lv or []:
        if l['value']<0: T.append(l['between'] or [0,1])
        elif l['value']>0: B.append((l['between'] or [0,1]))
    cut=sorted({0,1}|{x for a in T+B+X for x in a}); 
    for a,b in zip(cut[:-1],cut[1:]):
        if (b-a)*L<3: continue
        mid=(a+b)/2; inn=lambda Z:any(p<=mid<=q for p,q in Z)
        if inn(X): continue
        mode=2 if inn(T) else 1 if inn(B) else 0
        lvl=max([l['value'] for l in lv or [] if (l['between'] or [0,1])[0]<=mid<=(l['between'] or [0,1])[1]] or [1 if mode==1 else 0])
        s=np.unique(np.r_[a*L,d[(d>a*L+.5)&(d<b*L-.5)],b*L]); q=[s[0]]
        for u,v in zip(s[:-1],s[1:]): m=max(1,math.ceil((v-u)/40)); q+=list(u+(v-u)*np.arange(1,m+1)/m)
        q=np.array(q); pieces.append([np.c_[np.interp(q,d,P[:,0]),np.interp(q,d,P[:,1])],{'standard_gauge':0,'subway':1,'tram':2,'light_rail':2,'monorail':3}[cl],mode,lvl,n]); len_+=(b-a)*L
print('pieces',len(pieces),'km',len_/1000,'open km',sum(np.hypot(*np.diff(p[0],axis=0).T).sum() for p in pieces if p[2]<2)/1000)
# grade
key={};N=0;idx=[]
A=np.concatenate([p[0] for p in pieces]); g=ground(A/SZ); mode=np.concatenate([[p[2]]*len(p[0]) for p in pieces]); lvl=np.concatenate([[p[3]]*len(p[0]) for p in pieces])
ids=np.zeros(len(A),int); K={}
for i,(x,y) in enumerate(np.round(A,1)): ids[i]=K.setdefault((x,y),len(K))
N=len(K); e0=[];e1=[];o=0
for p in pieces: n=len(p[0]); e0+=list(range(o,o+n-1)); e1+=list(range(o+1,o+n)); o+=n
e0=np.array(e0);e1=np.array(e1); L=np.maximum(np.hypot(*(A[e0]-A[e1]).T),2); ok=~np.isnan(g); gg=np.where(ok,g,0)
want=gg+np.where(mode==1,np.clip(lvl,1,3)*8.0,np.where(mode==2,-9,.6)); w=np.where(mode==0,.02,np.where(mode==1,.0025,.0006))*ok+1e-7
W=np.bincount(ids,w,N); T=np.bincount(ids,w*want,N); k=30/L; i,j=ids[e0],ids[e1]; Lp=sp.coo_matrix((np.r_[k,k,-k,-k],(np.r_[i,j,i,j],np.r_[i,j,j,i])),(N,N)).tocsr()
Q=14*(Lp@Lp)+.25*Lp; low=np.zeros(len(A)); 
for it in range(7):
    ww=w*(1+low); W=np.bincount(ids,ww,N); T=np.bincount(ids,ww*(gg*0+want),N); h=sl.spsolve((sp.diags(W)+Q).tocsc(),T)[ids]; low=np.where((mode==0)&(h<gg+.2),low*2+12,low)
h=np.where(mode==0,np.maximum(h,gg+.35),h); gr=np.abs(h[e0]-h[e1])/L; print('grade p50/95/99.9',np.percentile(gr,[50,95,99.9]),'above ground p5..95',{m:np.percentile((h-gg)[(mode==m)&ok],[5,50,95]).round(1).tolist() for m in (0,1,2)})
# cut in pieces of about 1.2 km and thin
out=[];o=0;tot=0
for P,cl,md,lv,n in pieces:
    H=h[o:o+len(P)];G=g[o:o+len(P)];o+=len(P)
    if md==2 or np.isnan(G).any(): continue
    s=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))]; m=max(1,round(s[-1]/1200)); cu=np.searchsorted(s,np.arange(m+1)/m*s[-1]).clip(0,len(P)-1); cu[-1]=len(P)-1; cu[0]=0
    for a,b in zip(cu[:-1],cu[1:]):
        if b<=a: continue
        Q=np.c_[P[a:b+1],H[a:b+1]*4]; keep=[0]; st=[(0,len(Q)-1)]; ks={0,len(Q)-1}
        while st:
            u,v=st.pop()
            if v-u<2: continue
            t=np.linspace(0,1,v-u+1)[1:-1]; dd=np.hypot(*(Q[v,:2]-Q[u,:2])); ss=s[a+u+1:a+v]-s[a+u]; t=ss/(s[a+v]-s[a+u]); e=np.abs(Q[u]+(Q[v]-Q[u])*t[:,None]-Q[u+1:v]); e=np.maximum(np.hypot(e[:,0],e[:,1])/.30,e[:,2]/1.2); z=e.argmax()
            if e[z]>1 or dd>240: z=z if e[z]>1 else (v-u)//2-1; ks.add(u+1+z); st+=[(u,u+1+z),(u+1+z,v)]
        ks=sorted(ks); out.append((P[a:b+1][ks],H[a:b+1][ks],cl,md)); tot+=len(ks)
print('out',len(out),'points',tot)
# platforms and names
def clean(n): n=re.sub(r'\(.*?\)','',n or '').strip(); return n
st={}
for n,c,x,y,t,co in S:
    if c in('railway_station','subway_station') and n and re.search('[가-힣]',n) and kr(np.array([[x,y]]),n): n=clean(n); n=n[:-1] if n.endswith('역') and len(n)>2 else n; st.setdefault((n),[]).append((x,y,c))
allp=np.concatenate([p[0] for p in out]); from scipy.spatial import cKDTree; tr=cKDTree(allp); allh=np.concatenate([p[1] for p in out])
Sx=[]
for n,l in st.items():
    P=merc([a[:2] for a in l])*SZ
    used=[]
    for p,a in zip(P,l):
        if any(np.hypot(*(p-u))<700 for u in used): continue
        d,i=tr.query(p)
        if d<130: used.append(p); Sx.append((n,p,d,allh[i],a[2]))
print('stations above ground',len(Sx),[s[0] for s in Sx][:40])
pl=[]
for n,c,x,y,t,co in S:
    if c!='platform' or 'olygon' not in t or not kr(np.array([[x,y]]),n): continue
    q=merc(co)*SZ; d,i=tr.query(q.mean(0)); 
    if d>14 or len(q)>120: continue
    e=np.hypot(*np.ptp(q,axis=0)); 
    if e<30: continue
    pl.append((q,allh[i]))
print('platforms',len(pl))
B=bytearray();f=lambda a,t:B.extend(np.ascontiguousarray(a,dtype=t).tobytes())
f([len(out),len(pl)],'<u4'); f([len(p[0]) for p in out],'<u2'); f([p[2]|p[3]<<4 for p in out],'u1'); 
if len(B)%2: B.append(0)
f([len(p[0]) for p in pl],'<u2')
if len(B)%4: B+=b'\0\0'
f([p[0][0] for p in out],'<f4'); f([p[0][0] for p in pl],'<f4'); f([p[1] for p in pl],'<f4')
f(np.concatenate([np.round((p[0]-p[0][0])*4) for p in out]).clip(-32767,32767),'<i2'); f(np.concatenate([np.round(p[1]*10) for p in out]).clip(0,65535),'<u2'); f(np.concatenate([np.round((p[0]-p[0][0])*4) for p in pl]),'<i2')
js='window.RAILD={b:"'+base64.b64encode(gzip.compress(bytes(B),9)).decode()+'",s:'+json.dumps([[n,round(p[0]),round(p[1]),round(float(h),1),1 if c=='subway_station' else 0] for n,p,d,h,c in Sx],ensure_ascii=False,separators=(',',':'))+'};'
open(OUT,'w').write(js); print(len(js))
