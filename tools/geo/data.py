import json,math,numpy as np
from PIL import Image
import pack
T=json.load(open('tiles.json')); det=json.load(open('det.json')); gu=json.load(open('gu.json')); br={}
for r in json.load(open('br.json')): br.setdefault(r[0],r[2])
rw=[[n,[[*[round(v,6) for v in a[:4]]] for a in L]] for n,L in json.load(open('rwy.json'))]
def h(lon,lat):
    u=(pack.mx(lon)+pack.C)/pack.w10; v=(pack.C-pack.my(lat))/pack.w10; return pack.dem(int(u),int(v)),int(u%1*512),int(v%1*512),int(u),int(v)
def peak(n,lon,lat,alt):
    d,i,j,a,b=h(lon,lat); r=26; i0,j0=max(0,i-r),max(0,j-r); q=d[j0:j+r+1,i0:i+r+1]; k=np.unravel_index(q.argmax(),q.shape); I,J=i0+k[1]+.5,j0+k[0]+.5
    X=(a+I/512)*pack.w10-pack.C; Y=pack.C-(b+J/512)*pack.w10; g=pack.geo(X,Y); print(n,alt,round(float(q.max())),'moved',round(math.hypot((g[0]-lon)*88,(g[1]-lat)*111),2),'km'); return [n,round(float(g[0]),5),round(float(g[1]),5),alt]
P=[('한라산',126.5333,33.3617,1947),('지리산 천왕봉',127.7306,35.3370,1915),('설악산 대청봉',128.4656,38.1191,1708),('북한산 백운대',126.9780,37.6587,836),('덕유산',127.7464,35.8600,1614),('태백산',128.9152,37.0959,1567),('소백산',128.4844,36.9573,1439),('오대산',128.5430,37.7946,1563),('계룡산',127.2056,36.3425,846),('속리산',127.8706,36.5432,1058),('치악산',128.0556,37.3650,1288),('월악산',128.1055,36.8886,1095),('가야산',128.1211,35.8225,1432),('팔공산',128.6944,36.0161,1192),('무등산',126.9889,35.1342,1187),('내장산',126.8894,35.4774,763),('월출산',126.7042,34.7665,809),('관악산',126.9640,37.4450,629),('금정산',129.0498,35.2815,801),('성인봉',130.8680,37.4978,987),('주왕산',129.1660,36.3930,720)]
peaks=[peak(*p) for p in P]
L=[('여의도',126.9245,37.5219),('경복궁',126.9770,37.5796),('N서울타워',126.98821,37.55124),('롯데월드타워',127.10249,37.51257),('강남역',127.0276,37.4979),('송도',126.6430,37.3830),('광안대교',129.1284,35.1457),('해운대',129.1604,35.1587),('부산타워',129.03223,35.10129),('인천대교',126.5668,37.4137),('서해대교',126.8301,36.9496),('영종대교',126.5831,37.5451),('천사대교',126.1945,34.8605),('거가대교',128.7559,35.0149),('목포대교',126.3568,34.7887),('첨성대',129.2190,35.8347),('불국사',129.3321,35.7901),('성산일출봉',126.9425,33.4581),('소양강댐',127.8140,37.9457),('남이섬',127.5255,37.7914),('독립기념관',127.2231,36.7836),('순천만',127.5090,34.8850),('독도',131.8655,37.2410),('울릉도',130.9040,37.4845),('백령도',124.7100,37.9600),('마라도',126.2669,33.1183),('정동진',129.0330,37.6910),('호미곶',129.5690,36.0770)]
div=json.load(open('names.json'))[1]; ct=[]
for r in div:
    if r[1]=='county' and r[0].endswith('시') or (r[1]=='region' and r[0][-3:] in('특별시','광역시','치시')): ct.append([r[0].replace('특별자치시','시').replace('특별시','').replace('광역시',''),round(r[3],4),round(r[4],4)])
ct=[c for c in ct if '통합' not in c[0]]+[['광주',126.8514,35.1601]]; seen=set(); ct=[c for c in ct if not(c[0] in seen or seen.add(c[0]))]; print(len(ct),ct[:6])
town=[[r[0],round(r[3],4),round(r[4],4)] for r in div if r[2]=='town' or r[1]=='macrohood']; print(len(town))
B=[dict(n='광안대교',w=24,h=32,t=117,span=500,at=.5,k='sus'),dict(n='인천대교',w=33,h=76,t=238,span=800,at=.42,k='stay'),dict(n='서해대교',w=31,h=64,t=182,span=470,at=.5,k='stay'),dict(n='영종대교',w=35,h=43,t=107,span=300,at=.5,k='sus'),dict(n='부산항대교',w=26,h=62,t=190,span=540,at=.5,k='stay'),dict(n='거가대교',w=21,h=40,t=156,span=475,at=.5,k='stay'),dict(n='천사대교',w=18,h=40,t=164,span=650,at=.28,k='sus'),dict(n='목포대교',w=21,h=55,t=167,span=500,at=.55,k='stay'),dict(n='남해대교',w=14,h=30,t=80,span=404,at=.5,k='sus',c=0x9c3a34),dict(n='돌산대교',w=12,h=24,t=80,span=280,at=.5,k='stay')]
for b in B: b['p']=br[b['n']][::2] if len(br[b['n']])>12 and br[b['n']][-1]==br[b['n']][::2][-1] else br[b['n']]
o=dict(tiles=[(r[0]-866)+(r[1]-392)*32 for r in T],sharp=[f'{x}_{y}' for x,y in det],runways=rw,bridges=B,peaks=peaks,marks=[list(l) for l in L],cities=ct,towns=town,gu=gu)
open('/home/user/haetae/js/koreadata.js','w').write('// koreadata.js : places, runways, bridges and the list of map squares. Buildings, bridges and districts from Overture Maps / OpenStreetMap contributors\nwindow.KOREA = '+json.dumps(o,ensure_ascii=False,separators=(',',':')).replace('"tiles"','\n"tiles"').replace(',"runways"',',\n"runways"').replace(',"bridges"',',\n"bridges"').replace(',"peaks"',',\n"peaks"').replace(',"towns"',',\n"towns"').replace(',"gu"',',\n"gu"')+';\n')
