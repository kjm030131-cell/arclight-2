# cycles.json 'run' -> the running half of js/gaitdata.js. Heavier than a person: each foot is down for 44 of 100, so there is a short moment with both feet off
import json,re,numpy as np
TH,SN=2.743,4.303;N=32;LG=TH+SN;p=np.arange(N)/N;duty=.44
def per(a,k=2):
    F=np.fft.rfft(a);F[k+1:]=0;return np.fft.irfft(F,N)
d={k:np.array(v) for k,v in json.load(open('cycles.json'))['run'].items()}
th=per(d['th'],5)*.92;kn=np.maximum(per(d['th']-d['sn'],6)*.86-6,10);t=np.radians(th);s=np.radians(th-kn);z=TH*np.sin(t)+SN*np.sin(s);drop=TH*np.cos(t)+SN*np.cos(s)
st=p<=duty;A=np.polyfit(p[st],z[st],1);L=(A[1]-(A[0]*duty+A[1]))/2;m=(A[1]+A[0]*duty+A[1])/2;L=max(L,2.7);q=np.clip((p-duty)/(1-duty),0,1)
zz=(z-m)/L;w=np.clip(np.minimum(q,1-q)*4,0,1);e=q*q*(3-2*q);zs=np.where(st,1-2*p/duty,(1-w)*(-1+2*e)+w*np.clip(zz,-1.3,1.2))
toe=np.where(p<.08,6*(1-p/.08),np.where(p<.2,0,np.where(p<duty,-36*((p-.2)/(duty-.2))**1.6,np.where(p<.78,-36-10*np.sin((p-duty)/(.78-duty)*np.pi)+36*((p-duty)/(.78-duty))**2,6*((p-.78)/.22)))))
r=np.radians(toe);roll=np.where(toe>0,np.cos(r)+.9*np.sin(r)-1,np.cos(r)+1.3*np.sin(-r)-1)
# body height: sinks on the leg that carries it, thrown up at toe-off, falls to the next foot: twice a cycle. never longer than the leg can reach
ph=(p*2)%1;hh=LG-.62-.24*np.cos((ph-.36)*2*np.pi);reach=np.where(st,np.sqrt(np.maximum((LG*.992)**2-(zs*L)**2,0))+roll,99);hh=np.minimum(hh,np.minimum(reach,np.roll(reach,N//2)));hh=per(hh,4)
y=np.where(st,roll,np.maximum(hh-drop,roll*0+.10+.9*np.sin(np.pi*q)))
for i in range(N):
    if not st[i]:
        a=np.interp(duty,p,roll);b=roll[0];k=min(1,q[i]*4,(1-q[i])*4);y[i]=k*y[i]+(1-k)*(a*(1-q[i])+b*q[i])
kz=[np.degrees(np.arccos(np.clip(((hh[i]-y[i])**2+(zs[i]*L)**2-TH**2-SN**2)/(2*TH*SN),-1,1))) for i in range(N)]
print('L',L,'knee',np.round(kz)[::2]);print('h',(hh-LG).round(2)[::2]);print('y',y.round(2)[::2]);print('z',zs.round(2)[::2])
R=lambda a,k=3:[round(float(x),k) for x in a];C=lambda k,g=1,h=2:R(np.radians(per(d[k]-d[k].mean(),h))*g,4)
o=dict(L=round(float(L),3),duty=duty,z=R(zs),y=R(y),toe=R(np.radians(toe),4),h=R(hh-LG),pyaw=C('pyaw'),prol=C('prol',.6),syaw=C('syaw'),srol=C('srol',.6),ua=C('ua'),fa=C('fa',.6))
f='/home/user/haetae/js/gaitdata.js';s=open(f).read();s=s[:s.index('window.GAIT.run')] if 'window.GAIT.run' in s else s;open(f,'w').write(s.rstrip()+'\nwindow.GAIT.run = '+json.dumps(o,separators=(',',':'))+';\n')
