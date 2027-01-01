import numpy as np,re
def parse(f):
    T=open(f).read().split();i=0;J=[];st=[];ch=0
    while T[i]!='MOTION':
        t=T[i]
        if t in('ROOT','JOINT'):J.append(dict(n=T[i+1],p=st[-1] if st else -1,o=None,c=[],k=ch));st.append(len(J)-1);i+=2
        elif t=='End':J.append(dict(n='End_'+J[st[-1]]['n'],p=st[-1],o=None,c=[],k=ch));st.append(len(J)-1);i+=2
        elif t=='OFFSET':J[st[-1]]['o']=np.array([float(x) for x in T[i+1:i+4]]);i+=4
        elif t=='CHANNELS':
            n=int(T[i+1]);J[st[-1]]['c']=T[i+2:i+2+n];J[st[-1]]['k']=ch;ch+=n;i+=2+n
        elif t=='}':st.pop();i+=1
        else:i+=1
    n=int(T[i+2]);dt=float(T[i+5]);D=np.array(T[i+6:i+6+n*ch],float).reshape(n,ch);return J,D,dt
def R(ax,a):
    a=np.radians(a);c,s=np.cos(a),np.sin(a);o=np.ones_like(a);z=o*0
    M={'X':[[o,z,z],[z,c,-s],[z,s,c]],'Y':[[c,z,s],[z,o,z],[-s,z,c]],'Z':[[c,-s,z],[s,c,z],[z,z,o]]}[ax];return np.moveaxis(np.array(M),-1,0)
def fk(f,step=4):
    J,D,dt=parse(f);D=D[1::step];n=len(D);P={};Q=[]
    X=[]
    for j in J:
        m=np.tile(np.eye(3),(n,1,1));t=np.tile(j['o'],(n,1))
        for a,c in enumerate(j['c']):
            v=D[:,j['k']+a]
            if 'pos' in c:
                if j['p']<0:t[:,'XYZ'.index(c[0])]=v
            else:m=m@R(c[0],v)
        if j['p']<0:p=t;q=m
        else:
            pp,pq=X[j['p']];p=pp+np.einsum('nij,nj->ni',pq,t);q=pq@m
        X.append((p,q));P[j['n']]=p;
    return P,{j['n']:x[1] for j,x in zip(J,X)},dt*step
