# real outlines of the landmarks: python3 marks.py out.js  reads ft/*.pkl (Overture rows)
import pickle,glob,sys,json,numpy as np,shapely
from concurrent.futures import ProcessPoolExecutor as E
# name lon lat minimum-area
Q=[l.split() for l in '''lotte 127.10266 37.51254 3000
b63 126.94025 37.51985 1500
ddp 127.00944 37.56702 9000
gwanghwa 126.97682 37.57593 300
geunjeong 126.97699 37.57854 500
gyeonghoe 126.97597 37.57975 600
sungnye 126.97536 37.55999 200
hallnew 126.97842 37.56669 1500
hallold 126.97788 37.56637 800
assembly 126.91416 37.53189 6000
trade 127.05987 37.51295 1500
jamsil 127.07279 37.51586 20000
jamsilbb 127.07185 37.51218 12000
sangam 126.89723 37.56826 20000
parc1 126.92724 37.52666 1500
parc2 126.92787 37.52705 1500
ifc3 126.92585 37.52504 1200
ifc1 126.92481 37.52518 1000
ifc2 126.92608 37.52596 1000
gocheok 126.86709 37.49818 12000
lct1 129.16972 35.15990 1000
lct2 129.16888 35.16078 1000
lct3 129.16795 35.16129 1000
gyeore 127.22309 36.78353 4000
cinema 129.12750 35.17116 4000
neatt 126.63400 37.38950 1200
bifc 129.06566 35.14733 2500
munhak 126.69332 37.43685 15000
munhakmain 126.69075 37.43506 20000
suwonwc 127.03680 37.28645 20000
asiad 129.05833 35.19009 30000
paldal 127.01676 37.27760 200
jangan 127.01409 37.28896 200
st_seoul 126.97056 37.55435 8000
st_seoulold 126.97161 37.55599 1500
st_yongsan 126.96481 37.52962 9000
st_suwon 127.00018 37.26564 9000
st_asan 127.10447 36.79429 9000
st_daejeon 127.43463 36.33216 6000
st_dongdaegu 128.62887 35.87948 6000
st_busan 129.04243 35.11574 9000
st_gm 126.88478 37.41640 9000
st_cheongnyang 127.04814 37.58059 9000
st_songjeong 126.79029 35.13733 5000
st_seoul2 126.97075 37.55310 8000
st_seoul3 126.97041 37.55573 8000
st_dgx 128.62910 35.87791 12000
icn1 126.45016 37.45001 60000
icn2 126.43384 37.46816 60000
icn1c 126.45254 37.44741 9000
gimpo 126.80314 37.55858 15000'''.split('\n')]
F=sorted(glob.glob('ft/[bp][0-9]*.pkl'))
def job(f):
    o=[]
    for r in pickle.load(open(f,'rb')):
        for i,(n,lo,la,mn) in enumerate(Q):
            dx=(r[0]-float(lo))*r[2];dy=(r[1]-float(la))*110950
            if dx*dx+dy*dy<500**2 and r[4]>float(mn)*.6:
                p=shapely.Polygon(r[3]);R=shapely.minimum_rotated_rectangle(p);c=R.centroid;d=np.hypot(dx+c.x,dy+c.y)
                if d<60:o.append((i,d,r[0],r[1],r[2],r[3],r[5],r[4]))
    return o
if __name__=='__main__':
    o=[]
    with E(4) as e:
        for x in e.map(job,F):o+=x
    out={}
    for i,(n,lo,la,mn) in enumerate(Q):
        L=sorted([t for t in o if t[0]==i],key=lambda t:(round(t[1]/6),-t[7]))
        if not L:print(n,'none');continue
        t=L[0];p=shapely.Polygon(t[5]).simplify(1.2);R=shapely.minimum_rotated_rectangle(p);q=np.array(R.exterior.coords);a=q[1]-q[0];b=q[2]-q[1]
        if np.hypot(*a)<np.hypot(*b):a,b=b,a
        A=np.arctan2(a[1],a[0])%np.pi;C=np.array([R.centroid.x,R.centroid.y]);X=np.array(p.exterior.coords)[:-1]-C;u=X[:,0]*np.cos(A)+X[:,1]*np.sin(A);v=X[:,0]*np.sin(A)-X[:,1]*np.cos(A) # v: to the right of u, seen from above
        if len(u)>90:
            k=np.linspace(0,len(u),90,endpoint=False).astype(int);u=u[k];v=v[k]
        out[n]=[round(t[2]+C[0]/t[4],6),round(t[3]+C[1]/110950,6),round(float(A),4),round(float(np.hypot(*a)),1),round(float(np.hypot(*b)),1),t[6] or 0,[round(float(z),1) for w in zip(u,v) for z in w]]
        print(n,len(u),out[n][:6],'off %.0f'%t[1])
    json.dump(out,open(sys.argv[1],'w'),separators=(',',':'))
