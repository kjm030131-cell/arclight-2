# cycles.json -> js/gaitdata.js : foot path, foot pitch and body height for the hero's own bone lengths, with a planted foot that does not slip
import json,numpy as np
TH,SN,ANK=2.743,4.303,1.0;N=32
c=json.load(open('/home/user/mocap/cycles.json'));out={}
def per(a,k=2):  # periodic low pass, k harmonics kept
    F=np.fft.rfft(a);F[k+1:]=0;return np.fft.irfft(F,N)
for n,K0,H0,amp,duty in(('walk',9,3,.90,.62),):
    d={k:np.array(v) for k,v in c[n].items()};th=per(d['th'],5)-H0;kn=np.maximum(per(d['th']-d['sn'],6)-K0,3);th=(th-th.mean())*amp+th.mean();sn=np.radians(th-kn);th=np.radians(th);p=np.arange(N)/N
    z=TH*np.sin(th)+SN*np.sin(sn);drop=TH*np.cos(th)+SN*np.cos(sn)
    toe=per(d['toe'],6);toe=np.where(p<.12,18*(1-p/.12)**1.5,np.where(p<.36,0,np.where(p<duty,-34*((p-.36)/(duty-.36))**1.7,np.where(p<.84,-34*(1-(p-duty)/(.84-duty))**1.0,18*((p-.84)/.16)))))   # landing on the heel, flat, peeling off the ball, toes up again: timing from the recording, angles kept small for a stiff boot
    t=np.radians(toe);roll=np.where(toe>0,np.cos(t)+.9*np.sin(t)-1,np.cos(t)+1.3*np.sin(-t)-1)  # how far the ankle rises over heel or ball
    st=p<=duty;A=np.polyfit(p[st],z[st],1);z0=A[1];z1=A[0]*duty+A[1];L=(z0-z1)/2;m=(z0+z1)/2;print('step half',L,'offset',m,'slip before',np.abs(z[st]-np.polyval(A,p[st])).max())
    zs=np.where(st,1-2*p/duty,0);sw=~st;s=(p-duty)/(1-duty);zz=(z-m)/L;w=np.clip(np.minimum(s,1-s)*4,0,1);e=s*s*(3-2*s);zs=np.where(sw,(1-w)*(-1+2*e)+w*np.clip(zz,-1.1,1.12),zs)
    dr=np.sqrt(np.maximum((TH+SN)**2*.9975-(zs*L)**2,0));need=np.minimum(drop,dr)+roll      # body height this leg asks for while it carries
    h=np.where(st,need,-9);both=np.maximum(h,np.roll(h,N//2));bh=per(np.where(both>0,both,0),4);hh=(bh+np.roll(bh,N//2))/2
    hh=np.minimum(hh,np.where(st,dr+roll,99));hh=np.minimum(hh,np.roll(hh,N//2));hh=per(hh,4)
    y=np.where(st,roll,np.maximum(hh-drop,roll+.12*np.sin(np.pi*np.clip(s,0,1))))
    # join the swing to the planted part without a step
    for i in range(N):
        if sw[i]:
            q=s[i];a=np.interp(duty,p,roll);b=roll[0];k=min(1,q*5,(1-q)*5);y[i]=k*y[i]+(1-k)*(a*(1-q)+b*q)
    kz=[np.degrees(np.arccos(np.clip(((hh[i]-y[i])**2+(zs[i]*L)**2-TH**2-SN**2)/(2*TH*SN),-1,1))) for i in range(N)]
    print('knee',np.round(kz)[::2]);print('body',hh.round(2)[::2]);print('foot y',y.round(2)[::2]);print('foot z',zs.round(2)[::2]);print('toe',toe.round()[::2])
    r=lambda a,k=3:[round(float(x),k) for x in a];C=lambda k,g=1,h=2:r(np.radians(per(d[k]-d[k].mean(),h))*g,4)
    out[n]=dict(L=round(float(L),3),duty=duty,z=r(zs),y=r(y),toe=r(np.radians(toe),4),h=r(hh-(TH+SN)),pyaw=C('pyaw'),prol=C('prol',.6),syaw=C('syaw',1.4),srol=C('srol',.6),ua=C('ua'),fa=C('fa',.5))
open('/home/user/haetae/js/gaitdata.js','w').write('// gaitdata.js : one walking cycle, from real walking in the CMU Motion Capture Database (mocap.cs.cmu.edu), averaged in Blender and fitted to our bone lengths by tools/mocap. 32 steps, a right heel lands at 0\nwindow.GAIT = '+json.dumps(out['walk'],separators=(',',':'))+';\n')
