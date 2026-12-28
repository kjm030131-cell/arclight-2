# bundle squares into files of about 4 MB with a text header, and print the list for city.js
import os,glob,json
O='/home/user/haetae/geo/'; S=sorted(tuple(map(int,f.split('/c')[1][:-3].split('_'))) for f in glob.glob('/home/user/geo/ft/c*.gz'))
for f in glob.glob(O+'bld*.bin'): os.remove(f)
b=b'';n=0;L=[]
def w():
    global b,n
    open(O+f'bld{n}.bin','wb').write(b'ARCLIGHT2 TOWN \n'+b); n+=1; b=b''
for X,Y in S:
    d=open(f'/home/user/geo/ft/c{X}_{Y}.gz','rb').read()
    if len(b)+len(d)>4.4e6: w()
    L.append(f'{X-3485},{Y-1576},{n},{len(b)},{len(d)}'); b+=d
w(); print(n,len(S)); open('/home/user/geo/ft/list.txt','w').write(' '.join(L))
