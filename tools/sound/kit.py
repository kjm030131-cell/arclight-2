# kit.py : building blocks for heavy, physical sounds. Everything is made from shaped noise, struck metal and air; no recordings
import numpy as np
from scipy.signal import fftconvolve, butter, sosfilt, lfilter
SR=44100
class Rng:
    def __init__(s,n): s.r=np.random.default_rng(n)
def T(d): return np.arange(int(d*SR))/SR
def noise(d,r): return r.standard_normal(int(d*SR))
def hp(x,f,o=2): return sosfilt(butter(o,f/(SR/2),'high',output='sos'),x)
def lp(x,f,o=2): return sosfilt(butter(o,min(.99,f/(SR/2)),'low',output='sos'),x)
def bp(x,a,b,o=2): return sosfilt(butter(o,[a/(SR/2),min(.99,b/(SR/2))],'band',output='sos'),x)
def tvn(d,G,r,N=1024):
    """noise whose spectrum G(t,f) moves with time"""
    H=N//4; n=int(d*SR); x=np.concatenate([np.zeros(N),r.standard_normal(n+2*N)]); w=np.hanning(N); fr=np.arange(0,len(x)-N,H); f=np.fft.rfftfreq(N,1/SR)
    X=np.fft.rfft(x[fr[:,None]+np.arange(N)]*w,axis=1); t=np.maximum(0,(fr+N/2-N)/SR)[:,None]; Y=np.fft.irfft(X*G(t,f[None,:]),n=N,axis=1)*w; o=np.zeros(len(x))
    for i,s in enumerate(fr): o[s:s+N]+=Y[i]
    return o[N:N+n]/1.5
def band(c,w):   # soft band round c (Hz), w octaves
    return lambda t,f: np.exp(-(np.log2(np.maximum(f,8)/ (c(t) if callable(c) else c))/ (w(t) if callable(w) else w))**2)
def low(c,s=2): return lambda t,f: 1/(1+(f/(c(t) if callable(c) else c))**(2*s))**.5
def E(d,a,k): t=T(d); return np.minimum(1,t/max(a,1e-4))*np.exp(-t*k)
def env(t,pts): return np.interp(t,[p[0] for p in pts],[p[1] for p in pts])
def slow(d,hz,r,lo=0,hi=1):   # wandering value
    n=max(4,int(d*hz)+4); p=r.uniform(lo,hi,n); x=np.linspace(0,n-1,int(d*SR)); i=x.astype(int).clip(0,n-2); u=x-i; u=u*u*(3-2*u); return p[i]*(1-u)+p[i+1]*u
def sub(d,f0,f1,kf,k,a=.003,drive=1.5):  # the push you feel: a falling low tone, softly driven
    t=T(d); f=f1+(f0-f1)*np.exp(-t*kf); return np.tanh(np.sin(2*np.pi*np.cumsum(f)/SR)*drive)*E(d,a,k)
def metal(d,f0,n,r,k=6,top=6000,tilt=.8,hit=.004,rough=.02):
    """a struck plate: many uneven modes, high ones die first, hit with a short burst instead of a click"""
    t=T(d); o=np.zeros(len(t)); f=f0
    for i in range(n):
        f=f0*(1+i*r.uniform(.62,.98)+.06*i**1.6)
        if f>top: break
        kk=k*(f/f0)**.55*r.uniform(.7,1.4); g=(f0/f)**tilt*r.uniform(.35,1); o+=g*np.exp(-t*kk)*(np.sin(2*np.pi*f*t+r.uniform(0,6.3))+.6*np.sin(2*np.pi*f*(1+r.uniform(.001,.006))*t+r.uniform(0,6.3)))
    h=lp(noise(hit*3,r)*np.exp(-T(hit*3)/hit),7000); y=fftconvolve(o,h)[:len(t)]; return y/(np.abs(y).max()+1e-9)
def grains(d,rate,r,f=(900,5000),k=(80,300),g=lambda t:1):
    """grit, chips and sparks"""
    o=np.zeros(int(d*SR)); m=int(d*rate)
    for _ in range(m):
        t0=r.uniform(0,d); a=g(t0)*r.uniform(.1,1)**2
        if a<.004: continue
        n=int(.03*SR); s=int(t0*SR); 
        if s+n>=len(o): continue
        tt=np.arange(n)/SR; fc=np.exp(r.uniform(np.log(f[0]),np.log(f[1]))); o[s:s+n]+=a*np.exp(-tt*r.uniform(*k))*(np.sin(2*np.pi*fc*tt+r.uniform(0,6))*.6+r.standard_normal(n)*.4)
    return o
def add(d,*L):
    o=np.zeros(int(d*SR))
    for l in L:
        x,g,at=(l+(0,))[:3]; s=int(at*SR); n=min(len(x),len(o)-s)
        if n>0: o[s:s+n]+=x[:n]*g
    return o
def nrm(x,p=1.): return x*p/(np.abs(x).max()+1e-9)
def sat(x,k): return np.tanh(x*k)/np.tanh(k)
def room(x,r,rt=1.2,wet=.25,dark=2600,pre=.012,slap=()):
    """outdoors or hangar: a stereo tail that darkens as it dies"""
    d=rt*1.3; o=[]
    for ch in range(2):
        ir=tvn(d,low(lambda t:dark*np.exp(-t*2.2/rt)+160,1.5),r)*np.exp(-T(d)*6.9/rt); ir=np.concatenate([np.zeros(int((pre+ch*.0021)*SR)),ir]); ir/=np.sqrt((ir**2).sum())+1e-9
        y=fftconvolve(x,ir); z=np.zeros(len(y)); z[:len(x)]=x; z+=y*wet
        for (at,g) in slap:
            s=int((at+ch*.007)*SR); q=lp(x,1800)*g; e=min(len(z),s+len(q)); z[s:e]+=q[:e-s]
        o.append(z)
    m=min(map(len,o)); return np.stack([q[:m] for q in o],1)
def glue(x,k=1.6):   # bus compressor and soft ceiling
    m=np.abs(x).max(axis=1) if x.ndim>1 else np.abs(x); e=lfilter([.0025],[1,-.9975],m); g=1/(1+np.maximum(0,e/(m.max()+1e-9)-.18)*k); y=x*(g[:,None] if x.ndim>1 else g); y=y/(np.abs(y).max()+1e-9); return np.tanh(y*1.5)/np.tanh(1.5)*.93
def tail(x,s=.08):
    n=int(s*SR); w=np.ones(len(x)); w[-n:]=np.linspace(1,0,n)**2; return x*(w[:,None] if x.ndim>1 else w)
def loopit(x,f=.4):  # seamless loop by cross fade
    n=int(f*SR); u=np.linspace(0,1,n)[:,None] if x.ndim>1 else np.linspace(0,1,n); y=x[n:].copy(); y[-n:]=y[-n:]*np.sqrt(1-u)+x[:n]*np.sqrt(u); return y
