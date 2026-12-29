import sys;sys.argv=['x','no'];exec(open('clips.py').read().split("if __name__=='__main__' and sys.argv[1]=='survey'")[0]);import numpy as np
for f in('02_07','02_08','02_09'):
    P=load(f);O=feat(P,None);n=len(O['H']);h=O['hR'];l=O['hL'];v=np.linalg.norm(np.gradient(h,axis=0),axis=1)*30;vl=np.linalg.norm(np.gradient(l,axis=0),axis=1)*30
    pk=[i for i in range(8,n-8) if v[i]==v[i-8:i+9].max() and v[i]>4];print(f,n,'left max',vl.max().round(1))
    for i in pk:print(i,'v %.1f'%v[i],'from',h[i-6].round(2),'to',h[min(n-1,i+6)].round(2),'cy %d>%d'%(np.degrees(O['cy'][i-8]),np.degrees(O['cy'][min(n-1,i+8)])),'lean %d>%d'%(np.degrees(O['lx'][i-8]),np.degrees(O['lx'][min(n-1,i+8)])),'hip %.2f'%O['H'][i])
