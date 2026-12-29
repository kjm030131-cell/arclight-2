import pickle,struct
exec(open('/tmp/camp.py').read().split("B=pickle")[0])
C,F,out=pickle.load(open('/tmp/camp.pkl','rb'))
def line(b):
    e='<' if b[0]==1 else '>';t=struct.unpack_from(e+'I',b,1)[0]&0xff
    if t==1:p=struct.unpack_from(e+'2d',b,5);return [((p[0]-LO)*89167,(p[1]-LA)*110950)]
    if t!=2:return []
    m=struct.unpack_from(e+'I',b,5)[0];p=struct.unpack_from(e+f'{2*m}d',b,9);return [((p[2*i]-LO)*89167,(p[2*i+1]-LA)*110950) for i in range(m)]
S=pickle.load(open('/tmp/ovr/segment.pkl','rb'));I=pickle.load(open('/tmp/ovr/infrastructure.pkl','rb'))
s=1.5;W=lambda p:f'{(p[0]+600)*s:.1f},{(500-p[1])*s:.1f}'
h='<svg xmlns="http://www.w3.org/2000/svg" width="1800" height="1300" style="background:#fff;font:13px sans-serif"><polygon points="'+' '.join(map(W,C))+'" fill="#dfe8d6"/>'
for k,v in F.items():h+='<polygon points="'+' '.join(map(W,v))+'" fill="#8c8"/>'
for o in out:h+='<polygon points="'+' '.join(map(W,o[7]))+'" fill="#456"/>'
R=[]
for x in S:
    L=line(x['geometry']);R.append((x['class'],nm(x) if 'nm' in globals() else None,L));w={'secondary':7,'tertiary':6,'residential':4,'service':3}.get(x['class'],1.5);h+=f'<polyline points="{" ".join(map(W,L))}" fill="none" stroke="{"#c33" if w>5 else "#e80" if w>2 else "#08c"}" stroke-width="{w}"/>'
for x in I:
    p=line(x['geometry']);n=(x['names'] or {}).get('primary')
    if p:
        q=W(p[0]).split(',');h+=f'<circle cx="{q[0]}" cy="{q[1]}" r="4" fill="#90c"/><text x="{q[0]}" y="{q[1]}">{x["class"]} {n or ""}</text>'
open('/tmp/camp.html','w').write('<meta charset=utf8><body style="margin:0">'+h+'</svg>');pickle.dump(R,open('/tmp/roads.pkl','wb'))
