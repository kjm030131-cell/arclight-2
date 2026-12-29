import pickle,struct,json,sys
sys.path.insert(0,'/home/user/t')
LO,LA=126.9315,36.7695
def poly(b):
    # WKB polygon/multipolygon -> outer rings
    def rd(o):
        e='<' if b[o]==1 else '>';t=struct.unpack_from(e+'I',b,o+1)[0]&0xff;o+=5
        if t==3:
            n=struct.unpack_from(e+'I',b,o)[0];o+=4;R=[]
            for _ in range(n):
                m=struct.unpack_from(e+'I',b,o)[0];o+=4;p=struct.unpack_from(e+f'{2*m}d',b,o);o+=16*m;R.append([((p[2*i]-LO)*89167,(p[2*i+1]-LA)*110950) for i in range(m-1)])
            return [R],o
        if t==6:
            n=struct.unpack_from(e+'I',b,o)[0];o+=4;A=[]
            for _ in range(n):
                q,o=rd(o);A+=q
            return A,o
        return [],o
    return rd(0)[0]
def ins(x,y,P):
    r=False
    for i in range(len(P)):
        a,b=P[i],P[i-1]
        if (a[1]>y)!=(b[1]>y) and x<(b[0]-a[0])*(y-a[1])/(b[1]-a[1])+a[0]:r=not r
    return r
B=pickle.load(open('building.pkl','rb'));L=pickle.load(open('land_use.pkl','rb'))
nm=lambda x:(x['names'] or {}).get('primary')
C=[poly(x['geometry'])[0][0] for x in L if nm(x)=='순천향대학교'][0]
F={nm(x) or x['class']:poly(x['geometry'])[0][0] for x in L if x['class'] in('pitch','park','track') or nm(x) in('테라스','피닉스광장')}
out=[]
for x in B:
    g=poly(x['geometry'])
    if not g:continue
    R=g[0];P=R[0];cx=sum(p[0] for p in P)/len(P);cy=sum(p[1] for p in P)/len(P)
    if not ins(cx,cy,C):continue
    ar=abs(sum(P[i-1][0]*P[i][1]-P[i][0]*P[i-1][1] for i in range(len(P))))/2
    out.append([nm(x),round(cx),round(cy),round(ar),len(P),len(R)-1,x['class'],P,R[1:]])
out.sort(key=lambda o:-o[3])
if __name__=='__main__':
    print(len(C),len(out),{k:len(v) for k,v in F.items()})
    for o in out:print(o[:7])
    pickle.dump((C,F,out),open('/tmp/camp.pkl','wb'))
    # svg map
    s=1.5;W=lambda p:f'{(p[0]+600)*s:.1f},{(500-p[1])*s:.1f}'
    h='<svg xmlns="http://www.w3.org/2000/svg" width="1800" height="1300" style="background:#fff;font:15px sans-serif"><polygon points="'+' '.join(map(W,C))+'" fill="#dfe8d6"/>'
    for k,v in F.items():h+='<polygon points="'+' '.join(map(W,v))+'" fill="#8c8"/>'
    for o in out:h+='<polygon points="'+' '.join(map(W,o[7]))+'" fill="#456"/>'+f'<text x="{(o[1]+600)*s-30}" y="{(500-o[2])*s}" fill="#c00">{o[0] or ""}</text>'
    open('/tmp/camp.html','w').write('<meta charset=utf8><body style="margin:0">'+h+'</svg>')
