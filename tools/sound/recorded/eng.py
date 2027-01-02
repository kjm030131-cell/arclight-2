"""Plays real CC0 instrument recordings (VSCO 2 Community Edition) from a written score."""
import sys,json,re,glob,os,numpy as np,soundfile as sf
sys.path.insert(0,'/home/user/snd');sys.path.insert(0,'/home/user/arclight-2/tools/sound')
from scipy.signal import resample_poly,fftconvolve,butter,sosfilt
SR=44100;R='/home/user/src/vsco/r/';I=json.load(open('/home/user/snd/mus/idx.json'));rng=np.random.default_rng(5);C={}
for f in sorted(glob.glob(R+'Keys/Upright Piano/*.wav')):
    d,r,n=re.search(r'dyn(\d)_rr(\d)_(\d+)',f).groups();I.setdefault('pn',[]).append([f,21+2*int(n),0,0,9,1])
for f in sorted(glob.glob(R+'Keys/Organ/Quiet/*Man3*.wav')):I.setdefault('og',[]).append([f,int(re.search(r'_(\d+)_rr',f).group(1))-86,0,0,9,1])
def lay(f):
    m=re.search(r'_v(\d)|dyn(\d)',f);return int(m.group(1) or m.group(2)) if m else (9 if re.search(r'_f\b|_f\.',f) else 1)
T={}
for k,l in I.items():
    L=sorted({lay(x[0]) for x in l});T[k]={v:[x for x in l if lay(x[0])==v] for v in L}
def ld(f):
    if f not in C:
        x,sr=sf.read(f,always_2d=True);x=x if x.shape[1]>1 else np.repeat(x,2,1)
        if sr!=SR:
            g=np.gcd(sr,SR);x=resample_poly(x,SR//g,sr//g,axis=0)
        e=np.abs(x).max(1);p=e.max();on=max(0,int(np.argmax(e>.05*p))-int(.004*SR));x=x[on:].astype(np.float32);n=min(len(x),2*SR);h=int(.05*SR);q=(x[:n//h*h]**2).mean(1).reshape(-1,h).mean(1);C[f]=x/(np.sqrt(np.sort(q)[::-1][:max(2,len(q)//4)].mean())+1e-6)*.1
    return C[f]
def hz(x,lo=0,hi=0):
    if lo:x=sosfilt(butter(2,lo,'high',fs=SR,output='sos'),x,axis=0)
    if hi:x=sosfilt(butter(2,hi,'low',fs=SR,output='sos'),x,axis=0)
    return x
class Song:
    def __init__(s,bpm,bars,beats=4,tail=4):s.s16=60/bpm/4;s.b16=beats*4;s.n=int((bars*s.b16*s.s16+tail)*SR);s.dry=np.zeros((s.n,2),np.float32);s.wet=np.zeros((s.n,2),np.float32);s.rr={}
    def at(s,bar,p=0):return (bar*s.b16+p)*s.s16
    def put(s,y,t,g,pan,rev):
        i=int(t*SR);i=max(0,i);n=min(len(y),s.n-i)
        if n<=0:return
        l,r=np.cos((pan+1)*np.pi/4)*1.41,np.sin((pan+1)*np.pi/4)*1.41;z=y[:n]*np.array([l,r],np.float32)*g;s.dry[i:i+n]+=z*(1-rev*.45);s.wet[i:i+n]+=z*rev
    def note(s,k,m,t,d,v=.7,g=1,pan=0,rev=.35,a=0,rel=.25,many=1,sw=None):
        L=T[k];ks=list(L);ly=L[ks[min(len(ks)-1,int(v*len(ks)))]];D=sorted({abs(x[1]-m) for x in ly})
        for j in range(many):
            c=[x for x in ly if abs(x[1]-m)==D[min(len(D)-1,j if many>1 and len(D)>j and D[j]<5 else 0)]];i=s.rr[k]=s.rr.get(k,-1)+1;f,mm,ct,*_=c[i%len(c)];x=ld(f)
            r=2**((m-mm-np.clip(ct,-30,30)/100*1+(rng.uniform(-.05,.05) if many>1 else 0))/12);n=int(min((d+rel)*SR,len(x)/r-2));p=np.arange(n)*r;q=p.astype(int);u=(p-q)[:,None].astype(np.float32);y=x[q]*(1-u)+x[q+1]*u
            e=np.ones(n,np.float32);A=int(max(a,.002)*SR);A=min(A,n);e[:A]=np.linspace(0,1,A)**1.3;B=min(int(rel*SR),n);e[-B:]*=np.linspace(1,0,B)**1.6
            if sw:e*=np.interp(np.arange(n)/SR,[0,d*sw[2] if len(sw)>2 else d,d+rel],[sw[0],sw[1],sw[1]])
            s.put(y*e[:,None],t+rng.uniform(-.006,.008)+j*.011,g*(.45+.75*v)*rng.uniform(.93,1.07)/many**.5,pan+(j-(many-1)/2)*.25*(many>1),rev)
    def hit(s,f,t,g=1,r=1,pan=0,rev=.35,lo=0,hi=0,d=0,rel=.1):
        x=ld(R+f) if isinstance(f,str) else f
        if r!=1:n=int(len(x)/r)-2;p=np.arange(n)*r;q=p.astype(int);u=(p-q)[:,None];x=x[q]*(1-u)+x[q+1]*u
        if d:x=x[:int((d+rel)*SR)].copy();B=min(int(rel*SR),len(x));x[-B:]*=np.linspace(1,0,B)[:,None]
        s.put(hz(x,lo,hi),t+rng.uniform(-.003,.005),g*rng.uniform(.95,1.05),pan,rev)
    def swell(s,f,end,g=1,r=1,pan=0,rev=.4):   # a crescendo that lands on a beat
        x=ld(R+f);e=np.abs(x).max(1);pk=np.argmax(np.convolve(e,np.ones(4000)/4000,'same'))/SR/r;s.hit(f,end-pk,g,r,pan,rev)
    def done(s,name,rt=2.4,wet=.9,dark=5200,T=.15,air=2):
        n=int(rt*1.3*SR);t=np.arange(n)/SR;ir=rng.normal(size=(n,2));lo=hz(ir,0,900)*np.exp(-t*6.9/rt)[:,None];hi=hz(ir,900,dark)*np.exp(-t*6.9/(rt*.6))[:,None];ir=(lo*1.6+hi);ir[:int(.02*SR)]=0;k=int(.05*SR);ir[:k]*=np.linspace(0,1,k)[:,None];ir/=np.sqrt((ir**2).sum(0).mean())
        w=np.stack([fftconvolve(hz(s.wet[:,c],110),ir[:,c])[:s.n] for c in(0,1)],1);y=hz(s.dry+w*wet,28);y=y+hz(y,2200)*(10**(air/20)-1)
        e=np.abs(y).max(1);h=441;m=np.maximum.reduceat(e,np.arange(0,len(e),h));ev=np.copy(m)
        for i in range(1,len(ev)):ev[i]=max(m[i],ev[i-1]*.985)
        ref=np.percentile(ev,70);gr=np.minimum(1,(ref/np.maximum(ev,1e-6))**.22);y*=np.interp(np.arange(len(y)),np.arange(len(gr))*h,np.convolve(np.pad(gr,2,'edge'),np.ones(5)/5,'valid'))[:,None]
        b=(y[:len(y)//4410*4410]**2).mean(1).reshape(-1,4410).mean(1);l=np.sqrt(np.sort(b)[::-1][:len(b)//2].mean());y=y*T/l;a=np.abs(y);y=np.where(a<.6,y,np.sign(y)*(.6+.36*np.tanh((a-.6)/.36)));f=int(2.5*SR);y[-f:]*=(np.linspace(1,0,f)**1.5)[:,None]
        os.makedirs('/home/user/snd/mus/out',exist_ok=True);sf.write(f'/home/user/snd/mus/out/{name}.wav',y,SR);print(name,round(len(y)/SR),'s over .6:',round(100*(a>.6).mean(),2),'%',flush=True)
