# campus data for the game: outlines (metres east/north of 126.9315,36.7695), storeys, look, roads, pitches -> js/campusdata.js
import pickle,json,math
from shapely.geometry import Polygon,LineString,Point
from shapely.ops import split
C,F,out=pickle.load(open('/tmp/camp.pkl','rb'));R=pickle.load(open('/tmp/roads.pkl','rb'))
# name in the open map: (sign, storeys, storey height, look)
N={'인문과학대학':('인문과학관',5,3.7,'beige'),'도서관':('향설도서관',5,4.0,'stone'),'대학본부':('대학본관',3,4.2,'white'),'공과대학':('공학관',5,3.8,'brick'),'향설생활관1':('향설생활관 1',8,3.0,'dorm'),'유니토피아관':('유니토피아관',12,3.7,'glass'),'산학협력관':('산학협력관',5,3.7,'panel'),'지역혁신관':('지역혁신관',3,3.7,'beige'),'학예관':('학예관',5,3.9,'stone'),'멀티미디어관':('멀티미디어관',5,3.8,'panel'),'앙뜨레프레너관':('앙뜨레프레너관',5,3.7,'white'),'향설생활관3':('향설생활관 3',6,3.0,'dormb'),'글로벌빌리지':('글로벌빌리지',5,3.1,'dormw'),'향설생활관2':('향설생활관 2',8,3.0,'dormb'),'학성사1':('학성사 1',5,3.0,'brick'),'학성사2':('학성사 2',3,3.1,'brick'),'학성사3':('학성사 3',5,3.0,'brick'),'미디어랩스':('SCH미디어랩스',7,3.9,'glass'),'의료과학대':('의료과학관',5,3.8,'white'),'교육과학관':('교육과학관',4,3.7,'brick'),'국제교류처':('국제교류처',4,3.6,'beige'),'아이디자인관':("아이디자인관",5,3.5,'panel'),'학생회관':('학생회관',4,3.9,'brick'),'자연과학대학':('자연과학관',5,3.7,'beige'),'체육관':('체육관',3,5.0,'hall'),'학군단':('학군단',3,3.6,'brick'),'교직원식당':('교직원식당',2,4.0,'white'),'비닐하우스':('',1,4.2,'glass')}
r1=lambda P:[round(v,1) for p in P for v in p];B=[]
def add(n,P,f,fh,k):
    P=[tuple(p) for p in P]
    B.append([n,round(f*fh+.9,1),k,r1(P)])
for n,cx,cy,ar,m,h,c,P,H in out:
    if n=='야외 공연장':continue
    s,f,fh,k=N.get(n,('',3 if ar>500 else 1,3.4,'beige'))
    if s=='학생회관':
        g=Polygon(P);mr=list(g.minimum_rotated_rectangle.exterior.coords);a,b,c2=mr[0],mr[1],mr[2]
        if math.dist(a,b)<math.dist(b,c2):a,b,c2=mr[1],mr[2],mr[3]
        u=((b[0]-a[0]),(b[1]-a[1]));v=((c2[0]-b[0]),(c2[1]-b[1]));mid=(a[0]+u[0]*.52,a[1]+u[1]*.52);ln=LineString([(mid[0]-v[0],mid[1]-v[1]),(mid[0]+2*v[0],mid[1]+2*v[1])])
        for q in sorted(split(g,ln).geoms,key=lambda q:q.centroid.x):add('학생회관' if q.centroid.x<cx else '',q.exterior.coords[:-1],f,fh,'white' if q.centroid.x<g.centroid.x else 'brick')
        continue
    if n in('인문과학대학','유니토피아관'):
        w=17 if n[0]=='인' else 15;I=[tuple(p) for p in Polygon(P).buffer(-w,join_style=2).exterior.coords[:-1]];O=P if Polygon(P).exterior.is_ccw else P[::-1];I=I if not Polygon(I).exterior.is_ccw else I[::-1]
        j=min(range(4),key=lambda j:math.dist(O[0],I[j]));e=.25;d=(I[j][0]-O[0][0],I[j][1]-O[0][1]);l=math.hypot(*d);t=(-d[1]/l*e,d[0]/l*e)
        P=[(O[0][0]+t[0],O[0][1]+t[1])]+list(O[1:])+[(O[0][0]-t[0],O[0][1]-t[1]),(I[j][0]-t[0],I[j][1]-t[1])]+[I[(j+i)%4] for i in range(1,4)]+[(I[j][0]+t[0],I[j][1]+t[1])]
    add(s,P,f,fh,k)
    if n=='교육과학관':
        x,y=Polygon(P).centroid.coords[0];a=math.atan2(P[1][1]-P[0][1],P[1][0]-P[0][0]);q=[(x+3.2*(math.cos(a)*i-math.sin(a)*j),y+3.2*(math.sin(a)*i+math.cos(a)*j)) for i,j in((-1,-1),(1,-1),(1,1),(-1,1))];add('@clock',q,f+2.6,fh,'white')
poly=Polygon(C).buffer(4);rd=[]
for c,_,L in R:
    if c not in('service','residential','unclassified','living_street','tertiary') or len(L)<2:continue
    g=LineString(L).intersection(poly)
    for q in getattr(g,'geoms',[g]):
        if q.geom_type=='LineString' and q.length>14:rd.append([7.4 if q.length>90 else 6,r1(q.simplify(.5).coords)])
def box(P):
    m=list(Polygon(P).minimum_rotated_rectangle.exterior.coords);a,b,c=m[0],m[1],m[2]
    if math.dist(a,b)<math.dist(b,c):a,b,c=m[1],m[2],m[3]
    return [round((a[0]+c[0])/2,1),round((a[1]+c[1])/2,1),round(math.dist(a,b),1),round(math.dist(b,c),1),round(math.atan2(b[1]-a[1],b[0]-a[0]),4)]
am=[o for o in out if o[0]=='야외 공연장'][0]
D={'o':[126.9315,36.7695],'c':r1(C),'b':B,'r':rd,'track':box(F['대운동장']),'sand':box(F['소운동장']),'plaza':r1(F['피닉스광장']),'terrace':r1(F['테라스']),'tennis':box(F['테니스장']),'stage':box(am[7])}
s='// campusdata.js : a university in Asan, outlines and paths from the open map (Overture Maps, OpenStreetMap contributors, ODbL)\nwindow.CAMPUS = '+json.dumps(D,ensure_ascii=False,separators=(',',':'))+';\n'
open('/home/user/haetae/js/campusdata.js','w').write(s);print(len(s),len(B),len(rd),D['track'],D['sand'],D['stage'],D['tennis'])
