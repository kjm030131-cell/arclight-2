# which files of the web build differ from the live listing. python3 delta.py listing.json [n geo files with the biggest saving]
import json,sys,os,hashlib
j=json.load(open(sys.argv[1])); t=j[0]['text']; d=json.loads(t[:t.rindex('}')+1]) if t.strip().endswith('}') else json.JSONDecoder().raw_decode(t)[0]
L={f['path']:f for f in d['files']}; W='/home/user/web'; N=int(sys.argv[2]) if len(sys.argv)>2 else 0
tot=sum(f.get('size',0) for f in L.values()); print('live files',len(L),'MiB',round(tot/2**20,2))
loc={}
for r in ['geo','skin','js','.']:
    for n in os.listdir(f'{W}/{r}'):
        p=f'{W}/{r}/{n}'
        if os.path.isfile(p): loc[(n if r=='.' else f'{r}/{n}')]=p
ch=[]
for k,p in loc.items():
    s=os.path.getsize(p); f=L.get(k)
    if not f: ch.append((k,s,None)); continue
    if f['size']!=s or f.get('sha256')!=hashlib.sha256(open(p,'rb').read()).hexdigest(): ch.append((k,s,f['size']))
geo=sorted([c for c in ch if c[0].startswith('geo/') and c[2]],key=lambda c:c[1]-c[2])
oth=[c for c in ch if not(c[0].startswith('geo/') and c[2])]
print('other changed',oth); print('geo changed',len(geo),'saving',sum(c[2]-c[1] for c in geo)/2**20); g=geo[:N]; print('picked saving',sum(c[2]-c[1] for c in g)/2**20,'upload MB',sum(c[1] for c in g)/1e6)
print('missing locally',[k for k in L if k not in loc][:10]); print(json.dumps([{"as":c[0],"path":os.path.realpath(loc[c[0]])} for c in g],separators=(',',':')))
