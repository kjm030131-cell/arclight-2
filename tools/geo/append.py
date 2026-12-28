# add squares to the end of the existing bundles, so every offset already in use stays right
import glob,os,re
O='/home/user/haetae/geo/'; J='/home/user/haetae/js/city.js'; s=open(J).read(); m=re.search(r"const LIST = '([^']*)'",s); L=m[1].split(' '); have={tuple(e.split(',')[:2]) for e in L}
F=sorted(glob.glob('/home/user/geo2/ft/c*.gz')); N=[5,6,7,8,9]
for f in F:
    X,Y=map(int,f.split('/c')[1][:-3].split('_')); k=(str(X-3485),str(Y-1576))
    if k in have: continue
    n=min(N,key=lambda n:os.path.getsize(O+f'bld{n}.bin')); d=open(f,'rb').read(); o=os.path.getsize(O+f'bld{n}.bin')-16
    open(O+f'bld{n}.bin','ab').write(d); L.append(f'{k[0]},{k[1]},{n},{o},{len(d)}')
open(J,'w').write(s.replace(m[1],' '.join(L))); print(len(L))
