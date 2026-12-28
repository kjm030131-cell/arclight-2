# the small halls of the old palaces: python3 halls.py out.json -> {zone:[lon, lat, lon, lat], keep, h:[east, south, turn, length, width] in metres from the middle of the zone}
import pickle,glob,sys,json,numpy as np,shapely
from concurrent.futures import ProcessPoolExecutor as E
Q=[(126.9739,37.5760,126.9797,37.5833),(126.9893,37.5777,126.9972,37.5845),(126.9741,37.5646,126.9766,37.5669),(126.9915,37.5727,126.9960,37.5765),(127.0118,37.2808,127.0140,37.2833)]
NEW=[(126.97894,37.58152,90),(126.97891,37.58143,60),(126.97483,37.57657,45),(126.97424,37.56641,35)] # museums and the stone hall stay as they are
def best(g):
    # largest all-true rectangle
    H=np.zeros(g.shape[1],int);b=(0,)
    for i,row in enumerate(g):
        H=np.where(row,H+1,0);st=[]
        for j in range(len(H)+1):
            h=H[j] if j<len(H) else 0;s=j
            while st and st[-1][1]>=h:
                s,k=st.pop();a=k*(j-s)
                if a>b[0]:b=(a,i-k+1,s,i+1,j)
            st.append((s,h))
    return b
def job(f):
    o=[]
    for r in pickle.load(open(f,'rb')):
        for zi,(a0,b0,c0,d0) in enumerate(Q):
            if not(a0<r[0]<c0 and b0<r[1]<d0):continue
            p=shapely.Polygon(r[3])
            if p.area<14 or any(np.hypot((r[0]-x)*r[2],(r[1]-y)*110950)<m for x,y,m in NEW):continue
            R=shapely.minimum_rotated_rectangle(p);q=np.array(R.exterior.coords);a=q[1]-q[0];b=q[2]-q[1]
            if np.hypot(*a)<np.hypot(*b):a,b=b,a
            w,d=np.hypot(*a),np.hypot(*b);A=np.arctan2(a[1],a[0]);C=np.array([R.centroid.x,R.centroid.y]);base=np.array([(r[0]-(a0+c0)/2)*r[2],(r[1]-(b0+d0)/2)*110950]);cs,sn=np.cos(A),np.sin(A);parts=[(0,0,w,d)] if p.area/w/d>.86 and d<26 else []
            if not parts:
                nx,ny=int(np.ceil(w)),int(np.ceil(d));X,Y=np.meshgrid(np.arange(nx)+.5-nx/2,np.arange(ny)+.5-ny/2);g=shapely.contains_xy(p,C[0]+X*cs-Y*sn,C[1]+X*sn+Y*cs)
                for _ in range(14):
                    t=best(g)
                    if not t[0] or t[0]<14 or min(t[3]-t[1],t[4]-t[2])<3:break
                    g[t[1]:t[3],t[2]:t[4]]=0;parts.append(((t[2]+t[4])/2-nx/2,(t[1]+t[3])/2-ny/2,t[4]-t[2],t[3]-t[1]))
            for u,v,W,D in parts:
                c=C+[u*cs-v*sn,u*sn+v*cs]+base;B=A
                if W<D:W,D,B=D,W,B+np.pi/2
                if D>30:continue
                o.append([zi,float(c[0]),float(-c[1]),float(B%np.pi),float(W),float(D)])
    return o
if __name__=='__main__':
    with E(4) as e:o=sum(e.map(job,sorted(glob.glob('ft/[bp][0-9]*.pkl'))),[])
    o.sort(key=lambda h:-h[4]*h[5]);S=json.load(open('/tmp/marks.json'));out=[]
    for zi,z in enumerate(Q):
        P=[];L=[];cx,cy=(z[0]+z[2])/2,(z[1]+z[3])/2;k=np.cos(np.radians(cy))*111320
        def box(x,y,B,w,d):
            c,s=np.cos(B),np.sin(B);return shapely.Polygon([(x+a*w/2*c-b*d/2*s,-y+a*w/2*s+b*d/2*c) for a,b in((-1,-1),(1,-1),(1,1),(-1,1))])
        big=[box((m[0]-cx)*k,-(m[1]-cy)*110950,m[2],m[3]+4,m[4]+4) for n,m in S.items() if n in('geunjeong','gyeonghoe','gwanghwa')]
        for h in o:
            if h[0]!=zi:continue
            b=box(*h[1:])
            if any(b.intersection(q).area>.45*b.area for q in P+big):continue
            P.append(b);L.append([round(h[1],1),round(h[2],1),round(h[3],2),round(h[4],1),round(h[5],1)])
        out.append(dict(z=z,h=L));print(z,len(L))
    json.dump(dict(keep=NEW,z=out),open(sys.argv[1],'w'),separators=(',',':'))
