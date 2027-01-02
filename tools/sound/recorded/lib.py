"""All source sound here is a CC0 recording; only cutting, speed, filtering, layering and the echo are done in code."""
import sys,glob,os,numpy as np,soundfile as sf,subprocess
sys.path.insert(0,'/home/user/arclight-2/tools/sound')
import kit as K
from scipy.signal import resample_poly
SR=44100;R='/home/user/lavenderdotpet/cc0-public-domain-sounds/';used={}
P={'a':'100-CC0-SFX/','m':'100-CC0-wood-metal-SFX/','b':'100-cc0-sfx-2/sfx100v2_','c':'25-CC0-bang-sfx/','l':'30-cc0-sfx-loops/','f':'75-cc0-breaking-falling-hit-sfx/bfh1_','e':'Micro Pack - NazdyNate - Electromagnetic Sounds/NazdyNate ','w':'Micro Pack - Organic Wooshes/','n':'bb - Fans and Drones (Jul 2021)/','s':'bb - Smol Mechanisms (May 2021)/','t':'bb - Toolbox Rummaging (Sept 2021)/','i':'metal_interactions/','k':'Micro Pack - Kitchen Knives/'}
C={}
def raw(q):
    if q not in C:
        g=glob.glob(R+glob.escape(P[q[0]]+q[2:])+'.*');assert g,q
        x,sr=sf.read(g[0],always_2d=True);x=x.mean(1);used[os.path.relpath(g[0],R)]=1
        if sr!=SR:x=resample_poly(x,SR,sr)
        C[q]=x/(abs(x).max()+1e-9)
    return C[q].copy()
def rate(x,r):   # tape speed, constant or a curve over output time
    if np.isscalar(r):
        n=int(len(x)/r);p=np.arange(n)*r
        if r>1:x=K.lp(x,20000/r,6)
    else:p=np.cumsum(r)%(len(x)-2)
    i=p.astype(int);i=np.minimum(i,len(x)-2);u=p-i;return x[i]*(1-u)+x[i+1]*u
def F(x,lo=0,hi=0):
    if lo:x=K.hp(x,lo)
    if hi:x=K.lp(x,hi)
    return x
def S(q,r=1,lo=0,hi=0,d=0,skip=0,k=0,a=.001):   # one hit, starting on its attack
    x=raw(q);x=x[int(skip*SR):];e=abs(x);x=x[max(0,np.argmax(e>.06*e.max())-40):];x=F(rate(x,r),lo,hi)
    if d:x=x[:int(d*SR)]
    t=np.arange(len(x))/SR;x=x*np.minimum(1,t/a)*np.exp(-t*k);n=min(len(x)//3,900);x[-n:]*=np.linspace(1,0,n)
    return x/(abs(x).max()+1e-9)
def H(q,d,r=1,lo=0,hi=0,e=((0,1),(9,1)),at=0):   # a held sound: looped with a cross fade, speed may follow a curve
    x=raw(q);x=x[int(at*SR):];n=min(int(.3*SR),len(x)//4);x=K.loopit(x,n/SR);t=np.arange(int(d*SR))/SR
    rr=np.interp(t,*zip(*r)) if not np.isscalar(r) else np.full(len(t),float(r));y=F(rate(np.tile(x,2) if len(x)<SR else x,rr),lo,hi)
    y/=np.sqrt((y**2).mean())*4+1e-9;return y*np.interp(t,*zip(*e))
def mix(d,*l):
    o=np.zeros(int(d*SR))
    for x,g,*at in l:
        s=int((at[0] if at else 0)*SR);n=min(len(x),len(o)-s)
        if n>0:
            y=x[:n]*g
            if n<len(x):m=min(n,6000);y[-m:]*=np.linspace(1,0,m)
            o[s:s+n]+=y
    return o
def out(n,x,rt=1.2,wet=.25,dark=2600,slap=(),k=.8,lim=0):
    y=K.glue(K.room(x,np.random.default_rng(3),rt,wet,dark,slap=slap),k);end=int((lim or len(x)/SR+rt*.8)*SR);y=K.tail(y[:end],.25);write(n,y)
def write(n,y,T=.16):   # equal loudness for a fair comparison, peaks rounded by at most ~7 dB
    y=np.stack([y,y],1) if y.ndim<2 else y;h=K.hp(y.mean(1),90);f=h[:len(h)//2205*2205].reshape(-1,2205);r=np.sort(np.sqrt((f**2).mean(1)))[::-1];l=np.sqrt((r[:max(3,len(r)*2//5)]**2).mean())
    p=abs(y).max();g=min(T/l,1.8/p);y=y*g;a=abs(y);y=np.where(a<.6,y,np.sign(y)*(.6+.36*np.tanh((a-.6)/.36)))
    os.makedirs('out',exist_ok=True);sf.write(f'out/{n}.wav',y,SR,subtype='PCM_16')
rng=np.random.default_rng(11);J=lambda a=.05:rng.uniform(1-a,1+a)

U='/home/user/src/usc/';G='/home/user/src/fire/x/Prepared SFX Library/'
def big(q):
    if q not in C:
        g=sorted(glob.glob(U+'*'+glob.escape(q)+'*')) if not '/' in q else [G+q+'.wav'];assert g,q
        x,sr=sf.read(g[0],always_2d=True);x=x.mean(1);used[('Free Firearm Sound Library: '+q) if '/' in q else os.path.basename(g[0])]=1
        x=K.hp(x,22)
        if sr!=SR:x=resample_poly(x,441,sr//100)
        C[q]=x
    return C[q]
def clean(x,q):   # lower steady tape hiss, learned from the quietest part of the same recording
    if '/' in q:return x
    f=big(q);N=1024;H=256;w=np.hanning(N);fr=np.arange(0,len(f)-N,N);S=abs(np.fft.rfft(f[fr[:,None]+np.arange(N)]*w,axis=1));e=S.sum(1);n=np.median(S[np.argsort(e)[:max(4,len(e)//20)]],0)
    p=np.concatenate([np.zeros(N),x,np.zeros(N*2)]);o=np.zeros(len(p));g0=1
    for s in range(0,len(p)-N,H):
        X=np.fft.rfft(p[s:s+N]*w);g=np.clip(1-1.8*n/(abs(X)+1e-9),.12,1);g=np.maximum(g,g0*.8) if s else g;g0=g;o[s:s+N]+=np.fft.irfft(X*g,N)*w
    return o[N:N+len(x)]/1.5
def E(q,t,d,r=1,lo=0,hi=0,k=0,a=.002,dn=1,rev=0,on=1):   # a hit cut out of a long recording, d is seconds of the source
    f=big(q);s=max(0,int((t-.06)*SR));x=f[s:s+int(d*SR)]
    if dn:x=clean(x,q)
    e=abs(x);i0=np.argmax(e>.12*e.max()) if on else 0;x=x[max(0,i0-60):]
    if rev:x=x[::-1]
    x=F(rate(x,r),lo,hi);T=np.arange(len(x))/SR;x=x*np.minimum(1,T/a)*np.exp(-T*k);n=max(1,int(len(x)*.3));x[-n:]*=np.linspace(1,0,n)**1.5;return x/(abs(x).max()+1e-9)
def Z(q,t,l,d,r=1,lo=0,hi=0,e=((0,1),(99,1))):   # a steady stretch [t,t+l], looped, speed and level may move
    C['~']=None;f=big(q)[int(t*SR):int((t+l)*SR)];k=f'{q}~{t}~{l}';C[k]=f;P0=raw(k) if 0 else f;n=min(int(.5*SR),len(f)//4);x=K.loopit(f,n/SR);T=np.arange(int(d*SR))/SR;rr=np.interp(T,*zip(*r)) if not np.isscalar(r) else np.full(len(T),float(r))
    y=F(rate(np.tile(x,1+int(rr.sum()/len(x))+1),rr),lo,hi);y/=np.sqrt((y**2).mean())*4+1e-9;return y*np.interp(T,*zip(*e))
def gun(q,t,r,d=1.2,k=0,**o):return E(q,t,d,r,k=k,**o)
