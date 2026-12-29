import sys,os,json,subprocess
import numpy as np
from kit import *
from scipy.io import wavfile
P=np.pi*2; R=lambda n: np.random.default_rng(n)
def seq(d,items):  # place stereo hits on a line
    o=np.zeros((int(d*SR),2))
    for x,at,g in items:
        s=int(at*SR); n=min(len(x),len(o)-s)
        if n>0: o[s:s+n]+=x[:n]*g
    return o
S={}
def snd(k): 
    def f(fn): S[k]=fn; return fn
    return f
# ---------------- steps
def stepA(r,v=1):  # steel sole on concrete: heel, then toe
    d=1.3; heel=add(d,(sub(.7,68,31,16,7.5),1.5),(tvn(.35,low(lambda t:900*np.exp(-t*14)+120),r)*E(.35,.001,16),4.),(metal(.9,84*v,34,r,k=9,top=2600,tilt=1.,hit=.006),.42)); toe=add(d,(sub(.4,54,34,16,11),.7),(tvn(.25,low(700),r)*E(.25,.001,24),2.),(metal(.6,131*v,26,r,k=14,top=3000,hit=.005),.26))
    x=add(d,(heel,1),(toe,.62,.17+r.uniform(0,.03)),(grains(.7,160,r,(700,3600),(120,420),lambda t:np.exp(-t*7)),.10,.03),(bp(noise(.35,r),1500,5200)*E(.35,.05,11),.035,.24)); return room(sat(nrm(x),1.9),r,1.1,.34,1700)
def stepB(r,v=1):  # hydraulics carry the weight: rams load, the foot sets, pressure lets go
    d=1.7; t=T(.34); ram=bp(noise(.34,r),260,1500)*(.55+.45*np.sin(P*np.cumsum(46+30*t)/SR))*np.sin(np.pi*t/.34)**1.5
    x=add(d,(ram,.22),(sub(.8,58,28,12,6.5),1.6,.30),(tvn(.4,low(lambda t:620*np.exp(-t*9)+110),r)*E(.4,.002,12),4.2,.30),(metal(.7,62*v,26,r,k=11,top=1500,tilt=1.2,hit=.009),.40,.30),(tvn(.8,band(lambda t:3400-1500*t,.55),r)*E(.8,.05,5.2),.16,.42),(metal(.35,240*v,14,r,k=26,top=3000),.12,.52)); return room(sat(nrm(x),1.7),r,1.3,.30,1500)
def stepC(r,v=1):  # sheer mass: the ground answers more than the foot
    d=2.2; x=add(d,(sub(1.4,50,23,8,3.8,.006,2.2),1.9),(tvn(1.4,low(lambda t:380*np.exp(-t*5)+75),r)*E(1.4,.004,4.2),6.),(grains(1.4,120,r,(250,1800),(50,200),lambda t:np.exp(-t*3.4)),.16,.05),(metal(1.2,41*v,18,r,k=5,top=700,tilt=1.,hit=.012),.3),(bp(noise(1.2,r),90,330)*(.5+.5*slow(1.2,16,r))*E(1.2,.06,3.5),.5,.08)); return room(sat(nrm(x),1.8),r,2.,.42,900,.02,[(.19,.10)])
for k,f,gap in (('stepA',stepA,.86),('stepB',stepB,.98),('stepC',stepC,1.06)):
    S[k]=lambda f=f,gap=gap: seq(gap*4+1.6,[(f(R(11+i),1+.03*(-1)**i),i*gap,1-.08*(i%2)) for i in range(4)])
# ---------------- landing
S['landA']=lambda: (lambda r: room(sat(nrm(add(2.6,(sub(1.6,82,26,9,3.6),1.8),(tvn(1.2,low(lambda t:1700*np.exp(-t*8)+120),r)*E(1.2,.002,5),4.5),(metal(1.7,57,40,r,k=5,top=2600,tilt=.95,hit=.008),.55),(metal(.8,143,24,r,k=12,top=3600),.25,.13),(grains(1.6,220,r,(400,3500),(70,300),lambda t:np.exp(-t*3)),.12,.06),(tvn(1.2,band(2800,.6),r)*E(1.2,.12,3.6),.12,.3))),2.),r,1.8,.36,1600,.015,[(.21,.12)]))(R(3))
S['landB']=lambda: (lambda r: room(sat(nrm(add(3.2,(sub(2.2,62,21,6,2.6,.008,2.4),2.),(tvn(2.4,low(lambda t:700*np.exp(-t*4)+70),r)*E(2.4,.006,2.6),6.),(grains(2.4,240,r,(200,2200),(40,220),lambda t:np.exp(-t*2)),.2,.08),(metal(1.4,38,20,r,k=4,top=900,hit=.014),.35),(metal(.9,190,16,r,k=9,top=1800),.12,.42))),1.8),r,2.6,.45,900,.02,[(.24,.14),(.41,.07)]))(R(4))
# ---------------- guns
def crack(r,g=1): return hp(noise(.02,r),1500)*np.exp(-T(.02)*320)*g
def beamA(r):  # compressed discharge: the air tears, no sweep tone
    d=1.5; tear=tvn(.55,lambda t,f: band(lambda t:5200*np.exp(-t*7)+420,.9)(t,f)+.5*band(lambda t:1700*np.exp(-t*5)+180,.5)(t,f),r)*E(.55,.001,8.5); am=.6+.4*np.sign(np.sin(P*np.cumsum(118+slow(.55,40,r,-30,30))/SR)); return room(sat(nrm(add(d,(crack(r),1.7),(tear*lp(am,1500,1),2.6),(sub(.6,150,44,24,8.5),1.5),(tvn(.9,low(lambda t:1500*np.exp(-t*6)+160),r)*E(.9,.004,5),2.2,.01),(metal(.6,310,22,r,k=13,top=5200,tilt=.7),.16,.012),(grains(.7,120,r,(2500,9000),(200,700),lambda t:np.exp(-t*6)),.10,.05))),2.3),r,1.5,.34,2600,.016,[(.23,.12)])
def beamB(r):  # a cannon first, energy second
    d=2.; return room(sat(nrm(add(d,(crack(r),1.5),(sub(1.,118,33,14,5.2,.002,2.2),2.),(tvn(1.2,low(lambda t:2600*np.exp(-t*9)+150),r)*E(1.2,.001,5.5),4.),(tvn(.9,band(lambda t:2400*np.exp(-t*2.2)+500,.35),r)*E(.9,.02,5),.7,.03),(metal(.9,96,24,r,k=8,top=1900,hit=.007),.35),(metal(.3,420,12,r,k=30,top=4000),.18,.21))),2.2),r,2.1,.42,1500,.018,[(.26,.16),(.47,.07)])
def beamC(r):  # coil and arc: a capacitor bank lets go through a steel barrel
    d=1.6; t=T(.7); arc=np.zeros(len(t)); s=0.
    for h,g in ((1,1),(2,.8),(3,.55),(5,.4),(7,.28),(11,.16)): s=s+g*np.sin(P*h*np.cumsum(98+22*np.exp(-t*9)+slow(.7,70,r,-6,6))/SR+r.uniform(0,6))
    arc=s*(.35+.65*slow(.7,90,r)**2)*E(.7,.003,6.5); return room(sat(nrm(add(d,(crack(r),1.4),(arc,.55,.006),(tvn(.5,band(lambda t:3600*np.exp(-t*4)+700,.7),r)*E(.5,.001,10),2.),(sub(.7,128,40,22,7.5),1.6),(metal(1.2,173,30,r,k=6.5,top=5200,tilt=.75),.42),(tvn(.8,low(700),r)*E(.8,.003,6),2.2))),2.1),r,1.3,.32,2400)
for k,f in (('beamA',beamA),('beamB',beamB),('beamC',beamC)): S[k]=lambda f=f: seq(3.4,[(f(R(21+i)),i*.62,1) for i in range(3)])
def shell(r,low_=1.,bright=1.,d=1.1):
    return room(sat(nrm(add(d,(crack(r),1.8*bright),(sub(.5,170*low_,48*low_,30,11),1.5),(tvn(.6,low(lambda t:3800*bright*np.exp(-t*20)+190),r)*E(.6,.0008,11),4.2),(metal(.35,205*low_,18,r,k=22,top=4200),.24,.004),(metal(.12,700,10,r,k=60,top=6000),.16,.045))),2.5),r,1.4,.30,2000,.014,[(.20,.10)])
S['mgA']=lambda: seq(3.,[(shell(R(31+i%4)),i*.112,r) for i,r in enumerate([1,.93,.97,.9,.96,.92,.98,.94,1])])
S['mgB']=lambda: seq(3.6,[(shell(R(41+i%4),.72,.75,1.5),i*.215,1) for i in range(6)])
S['mgC']=lambda: seq(3.,[(shell(R(51+i%5),1.05,.85,.8),i*.047+R(i).uniform(0,.004),.8) for i in range(26)]+[(room(tvn(1.6,band(lambda t:520+0*t,.5),R(9))*env(T(1.6),[(0,0),(.1,.5),(1.25,.5),(1.6,0)]),R(9),.5,.1),0,.35)])
def railA(r): return room(sat(nrm(add(3.,(crack(r),2.4),(sub(1.4,140,28,11,3.8,.001,2.4),2.),(tvn(2.4,low(lambda t:5200*np.exp(-t*7)+130),r)*E(2.4,.0008,3.2),4.5),(metal(1.6,122,40,r,k=5,top=6000,tilt=.7),.45,.004),(grains(1.2,200,r,(3000,10000),(200,800),lambda t:np.exp(-t*4)),.12,.03),(metal(.5,88,14,r,k=16,top=1400,hit=.01),.35,.62),(tvn(.9,band(2600,.5),r)*E(.9,.06,4),.16,.7))),2.4),r,3.2,.5,1500,.02,[(.31,.2),(.58,.1)])
def railB(r): return room(sat(nrm(add(3.4,(sub(2.,96,22,6,2.6,.002,2.6),2.4),(crack(r),1.6),(tvn(3.,low(lambda t:1900*np.exp(-t*5)+75),r)*E(3.,.001,2.4),6.),(metal(1.,64,20,r,k=8,top=1200,hit=.01),.5),(metal(.6,150,16,r,k=14,top=2200,hit=.008),.35,.8),(metal(.4,210,14,r,k=20,top=2600),.3,1.02))),2.2),r,3.8,.55,900,.02,[(.34,.24),(.66,.13)])
S['railA']=lambda: railA(R(61)); S['railB']=lambda: railB(R(62))
def charge(r,kind):
    d=1.7; t=T(d); u=t/d; s=0
    for h in range(1,9): s=s+np.sin(P*h*np.cumsum((36 if kind else 47)*(1+.5*u*u)+slow(d,18,r,-.8,.8))/SR+r.uniform(0,6))/h**.8*(.4+.6*slow(d,9+h*3,r))
    air=tvn(d,band(lambda t:260+1900*(t/d)**2,.7),r); x=add(d,(np.tanh(s*.9)*u**1.6,.55),(air*u**2,1.6),(grains(d,130,r,(2000,9000),(200,700),lambda t:(t/d)**2),.20)); shot=beamB(r) if kind else beamA(r); return x,shot
def chg(kind,n):
    r=R(n); x,shot=charge(r,kind); big=railB(r) if kind else railA(r); return seq(5.2,[(room(sat(nrm(x),1.4),r,.7,.2),0,.55),(shot,1.72,.7),(big,1.72,.95)])
S['chgA']=lambda: chg(0,71); S['chgB']=lambda: chg(1,72)
def msl(r,deep): d=2.6; return room(sat(nrm(add(d,(metal(.3,180,16,r,k=26,top=3500),.3),(sub(.5,110,40,16,9),1.1,.05),(tvn(2.3,lambda t,f: low(lambda t:(2400 if deep else 4600)*np.exp(-t*1.5)+260,1.2)(t,f)*(1+.8*band(lambda t:(320 if deep else 640)*np.exp(-t*.7)+90,.4)(t,f)),r)*env(T(2.3),[(0,0),(.03,1),(.35,.8),(2.3,0)])*(.6+.4*slow(2.3,38,r)),3.4,.06),(grains(1.4,160,r,(1200,6000),(120,500),lambda t:np.exp(-t*2)),.1,.06))),2.),r,1.9,.36,1700)
S['mslA']=lambda: msl(R(81),0); S['mslB']=lambda: msl(R(82),1)
# ---------------- start up
def spool(d,f0,f1,r,sh,air=1.):
    t=T(d); u=np.clip(t/d,0,1); f=f0+(f1-f0)*(1-np.exp(-u*sh))/(1-np.exp(-sh)); s=np.zeros(len(t))
    for h,g in ((1,1),(1.997,.5),(3.01,.35),(4.98,.22),(7.03,.14),(11.02,.08)): s+=g*np.sin(P*h*np.cumsum(f*(1+slow(d,24,r,-.006,.006)))/SR+r.uniform(0,6))*(.45+.55*slow(d,14,r))
    fi=lambda t: np.interp(t,T(d)[::2205],f[::2205]); return np.tanh(s*.5)*.35+tvn(d,lambda t,q: band(lambda t:fi(t)*4.2,.5)(t,q)+.7*band(lambda t:fi(t)*9,.7)(t,q),r)*.9*air
def clunk(r,f=90,b=1.): return add(.8,(sub(.4,90,42,20,12),1.1),(metal(.7,f,24,r,k=13,top=2600*b,hit=.006),.6),(tvn(.2,low(900*b),r)*E(.2,.001,28),2.4))
def bootA():
    r=R(91); d=8.; x=add(d,(clunk(r,120),.6),(clunk(r,88),.8,.34),(tvn(1.6,band(420,.6),r)*env(T(1.6),[(0,0),(.4,1),(1.6,.2)])*(.6+.4*np.sin(P*23*T(1.6))),.7,.5),(spool(5.4,38,410,r,1.7)*env(T(5.4),[(0,0),(.8,.5),(4.2,1),(5.4,.55)]),.62,1.3),(clunk(r,64,.7),1.1,2.5),(tvn(1.1,band(3000,.6),r)*E(1.1,.05,3.6),.25,2.62),(clunk(r,76),1.,4.1),(sub(2.2,40,52,1,1.1,.3,2.),1.1,4.3),(tvn(3.4,low(260),r)*env(T(3.4),[(0,0),(.7,1),(3.4,0)]),3.2,4.4),(tvn(1.4,band(4200,.5),r)*E(1.4,.1,2.6),.22,5.6)); return room(sat(nrm(x),1.7),r,1.1,.22,2200)
def bootB():
    r=R(92); d=8.; L=[]; at=.2; 
    for i in range(7): L.append((sub(.7,66+i*3,30,10,6,.01,2.4),1.+i*.05,at)); L.append((tvn(.5,low(300+i*60),r)*E(.5,.02,8),2.4,at)); at+=.62*.80**i
    L+= [(tvn(1.,band(lambda t:300+1500*t*t,.8),r)*T(1.)**2,1.8,at-.9),(clunk(r,58,.8),1.4,at),(sub(2.4,84,31,3,1.6,.004,2.6),2.,at),(tvn(4.,low(lambda t:1500*np.exp(-t*2)+190),r)*E(4.,.01,1.),4.,at),(spool(4.4,64,118,r,2.,.5)*env(T(4.4),[(0,0),(.5,.9),(4.,.5),(4.4,0)]),.6,at+.1),(metal(2.,43,20,r,k=2.5,top=900,hit=.012),.4,at)]; return room(sat(nrm(add(d,*L)),1.8),r,2.,.32,1300)
def bootC():
    r=R(93); d=8.; t=T(d); L=[(clunk(r,210,1.2)*.5,.5,.1+i*.19) for i in range(4)]; h=np.zeros(len(t))
    for f,g,a in ((55,1,1.),(110.3,.5,1.4),(164.6,.35,1.9),(220.7,.22,2.6),(329.9,.12,3.2)): h+=g*np.sin(P*f*t+2*slow(d,2,r))*np.clip((t-a)/1.6,0,1)*(.7+.3*slow(d,5,r))
    L+=[(h*np.clip((d-t)/1.2,0,1),.5),(spool(6.2,24,240,r,2.6,1.4)*env(T(6.2),[(0,0),(1.5,.8),(5,.55),(6.2,0)]),.45,.9),(tvn(5.5,band(900,1.),r)*env(T(5.5),[(0,0),(1.5,1),(5.5,0)]),.22,1.4),(clunk(r,72,.6),.8,3.3),(tvn(.9,band(2400,.5),r)*E(.9,.08,4),.16,3.4),(clunk(r,160,1.),.35,5.),(clunk(r,150,1.),.3,5.16)]; return room(sat(nrm(add(d,*L)),1.3),r,.8,.18,2600)
S['bootA']=bootA; S['bootB']=bootB; S['bootC']=bootC
# ---------------- beam sabre
def hum(d,kind,r,sp=None):
    t=T(d); sp=np.zeros(len(t)) if sp is None else sp; o=np.zeros(len(t))
    if kind=='A':   # plasma torch: a pressed gas roar with a slow heavy throb
        fc=lambda q: 420+1900*np.interp(q,t[::441],sp[::441]); o=tvn(d,lambda q,f: low(lambda q:180+260*np.interp(q,t[::441],sp[::441]),1.6)(q,f)*1.6+.55*band(fc,.55)(q,f)+.10*band(3600,.8)(q,f),r)*(.72+.28*slow(d,26,r)); o+=.16*np.tanh(2*sum(np.sin(P*h*np.cumsum(52*(1+.35*sp)+slow(d,9,r,-.7,.7))/SR+h)/h for h in (1,2,3)))*(.7+.3*slow(d,7,r))
    if kind=='B':   # arc: mains-like buzz that never holds still
        f=np.cumsum(100*(1+.30*sp)+slow(d,30,r,-1.5,1.5))/SR; b=np.zeros(len(t))
        for h in range(1,15): b+=np.sin(P*h*f+r.uniform(0,6))/h**.9*(.25+.75*slow(d,12+3*h,r)**1.5)
        o=np.tanh(b*.8)*.34*(1+.6*sp)+tvn(d,band(2300,.8),r)*(.3+.7*slow(d,45,r)**3)*(.32+.8*sp)+tvn(d,low(150),r)*.9+grains(d,55,r,(2500,9000),(250,900),lambda t:.8)*.10
    if kind=='C':   # deep resonance: low bodies beating against each other, air round them
        for f0,g in ((36.7,1),(55.4,.8),(73.9,.5),(111.3,.28),(148.8,.16)): o+=g*np.sin(P*np.cumsum(f0*(1+.28*sp))/SR+1.5*slow(d,3,r))*(.55+.45*slow(d,4,r))
        o=np.tanh(o*.9)*.5+tvn(d,lambda q,f: band(lambda q:300+1300*np.interp(q,t[::441],sp[::441]),.6)(q,f)*(.25+1.2*np.interp(q,t[::441],sp[::441])),r)*.8
    return o
def ign(kind,r):
    if kind=='A': return add(1.4,(tvn(.4,band(3800,.6),r)*env(T(.4),[(0,0),(.05,.6),(.32,.5),(.4,0)]),.5),(sub(.7,120,40,14,7),1.5,.3),(tvn(1.,low(lambda t:3200*np.exp(-t*6)+260),r)*E(1.,.004,5),3.4,.3))
    if kind=='B': return add(1.4,*[(tvn(.06,band(3000,.9),r)*E(.06,.0005,70),1.6,a) for a in (.0,.09,.15,.24,.28)],(sub(.6,110,46,18,8),1.4,.3),(tvn(.8,band(lambda t:4200*np.exp(-t*4)+500,.9),r)*E(.8,.002,7),2.4,.3))
    return add(1.6,(tvn(.7,band(lambda t:140+900*t*t,.7),r)*T(.7)*1.6,1.5),(sub(1.1,78,36,6,3.6,.01,2),1.8,.45),(tvn(1.,low(500),r)*E(1.,.02,4.4),3.,.45))
def sab_on(kind,n):
    r=R(n); d=4.2; h=hum(d,kind,r)*env(T(d),[(0,0),(.3,0),(.48,1.),(3.7,1.),(4.2,0)]); h=h/(np.abs(h).max()+1e-9); return room(sat(nrm(add(d,(nrm(ign(kind,r)),1.),(h,.42))),1.6),r,.9,.2,2200)
def swing(kind,n):
    r=R(n); out=[]; d=5.; t=T(d); sp=np.zeros(len(t)); L=[]
    for at,w,g in ((.6,.17,1.),(1.75,.13,.9),(2.9,.22,1.15)):
        q=np.exp(-((t-at)/w)**2)*g; sp=np.maximum(sp,q); c=lambda q,at=at,w=w:(420 if kind=='C' else 620)+(1500 if kind!='C' else 800)*np.exp(-((q-(at-.1))/w)**2); L.append((tvn(.9,band(lambda q,at=at,w=w,g=g:(260 if kind=='C' else 380)+(700 if kind=='C' else 1500)*np.exp(-((q-.42)/w)**2),.75),r)*np.exp(-((T(.9)-.45)/(w*1.05))**2),1.7*g,at-.45)); L.append((sub(.5,64,34,8,8,.05,1.6),.9*g,at-.05)); L.append((tvn(.5,low(210),r)*np.exp(-((T(.5)-.25)/.11)**2),2.6*g,at-.22))
    h=hum(d,kind,r,sp)*(.45+1.*sp); h=h/(np.abs(h).max()+1e-9)*env(t,[(0,0),(.15,1),(4.4,1),(5.,0)]); return room(sat(nrm(add(d,(h,.62),*L)),1.5),r,.9,.22,2400)
def cutb(kind,n):
    r=R(n); d=2.4; deep=kind=='C'; x=add(d,(crack(r),1.4),(sub(.9,96 if not deep else 74,30,12,5,.001,2.4),1.9),(tvn(1.4,lambda t,f: low(lambda t:(5200 if not deep else 2400)*np.exp(-t*3.4)+240,1.3)(t,f),r)*E(1.4,.001,4)*(.45+.55*slow(1.4,60,r)),3.4),(metal(1.6,97 if not deep else 61,36,r,k=5.5,top=4200 if not deep else 1700,tilt=.85,hit=.006),.62),(grains(1.7,420,r,(1800,9000) if not deep else (900,4500),(100,500),lambda t:np.exp(-t*2.6)),.22,.02),(metal(.5,230,14,r,k=18,top=3600),.25,.34)); return room(sat(nrm(x),2.2),r,1.5,.34,2200)
for i,k in enumerate('ABC'): S['sabOn'+k]=lambda k=k,i=i: sab_on(k,101+i); S['sabSw'+k]=lambda k=k,i=i: swing(k,111+i); S['sabHit'+k]=lambda k=k,i=i: cutb(k,121+i)
# ---------------- the rest
def boomA(r): return room(sat(nrm(add(4.2,(crack(r),1.5),(sub(2.2,78,24,5,2.3,.002,2.6),2.2),(tvn(3.6,low(lambda t:3600*np.exp(-t*4.5)+95),r)*E(3.6,.002,1.9)*(.6+.4*slow(3.6,14,r)),6.),(grains(3.,300,r,(300,4200),(40,260),lambda t:np.exp(-t*1.5)),.24,.12),(metal(2.,71,26,r,k=4,top=2600),.3,.05))),2.3),r,3.4,.45,1200,.02,[(.28,.16)])
def boomB(r): return room(sat(nrm(add(4.6,(sub(3.,52,19,3,1.5,.01,3.),2.6),(tvn(4.2,low(lambda t:1100*np.exp(-t*3)+60),r)*E(4.2,.012,1.4)*(.55+.45*slow(4.2,9,r)),7.),(grains(3.4,160,r,(160,1800),(30,160),lambda t:np.exp(-t*1.1)),.3,.3))),2.),r,4.2,.55,700,.03,[(.4,.2),(.8,.1)])
S['boomA']=lambda: boomA(R(131)); S['boomB']=lambda: boomB(R(132))
def jet(r,deep):
    d=5.; t=T(d); p=env(t,[(0,0),(.05,1.25),(.35,1.),(3.7,1.),(4.4,.0),(5,0)]); fl=.6+.4*slow(d,34,r); x=tvn(d,lambda q,f: low((190 if deep else 330),1.1)(q,f)*1.5+(.20 if deep else .42)*band(1100 if deep else 1900,.9)(q,f),r)*fl*p; return room(sat(nrm(add(d,(x,1.),(sub(.7,96,34,12,6),.6),(tvn(.4,low(2600),r)*E(.4,.001,13),.55),(tvn(.7,band(3200,.6),r)*E(.7,.05,5),.05,4.1))),1.8),r,1.2,.25,1800)
S['jetA']=lambda: jet(R(141),0); S['jetB']=lambda: jet(R(142),1)
def servo(r,kind):
    out=[]
    for i in range(3):
        d=.62; t=T(d); q=np.sin(np.pi*t/d)**.7; f=np.cumsum((58 if kind else 84)*(1+.5*np.sin(np.pi*t/d)))/SR; teeth=bp(noise(d,r),350 if kind else 700,1700 if kind else 3400)*(.35+.65*(np.sin(P*f)>.2)); x=add(1.2,(lp(teeth,3000)*q,.8),(tvn(d,low(240),r)*q,1.6),(metal(.5,150 if kind else 260,20,r,k=17,top=2600,hit=.005),.5,d-.06),(sub(.3,80,44,18,14),.6,d-.06),(tvn(.4,band(3000,.5),r)*E(.4,.03,9),.10 if kind else .05,d)); out.append((room(sat(nrm(x),1.5),r,.5,.2,2400),i*1.15,1-.1*i))
    return seq(4.2,out)
S['servoA']=lambda: servo(R(151),0); S['servoB']=lambda: servo(R(152),1)
def hitm(r,deep): return room(sat(nrm(add(2.2,(crack(r),1.1),(sub(.8,104 if not deep else 70,32,14,6),1.7),(metal(1.9,68 if not deep else 44,40,r,k=4.2,top=3600 if not deep else 1300,tilt=.8,hit=.006),.85),(tvn(.5,low(1600),r)*E(.5,.001,12),2.4),(grains(1.1,240,r,(1500,8000),(150,600),lambda t:np.exp(-t*4)),.12,.03),(metal(.7,330,16,r,k=11,top=3000),.12,.3))),2.1),r,.9,.3,1900)
S['hitA']=lambda: seq(3.4,[(hitm(R(161),0),0,.9),(hitm(R(163),0),1.1,1)]); S['hitB']=lambda: seq(3.6,[(hitm(R(162),1),0,.9),(hitm(R(164),1),1.2,1)])
def ui(kind):   # press, confirm, warning-free ready
    r=R(171+kind); key=lambda f,g=1.: add(.25,(metal(.16,f,10,r,k=48,top=5200,hit=.0018),.6*g),(tvn(.05,low(2600),r)*E(.05,.0006,90),1.4*g),(sub(.09,130,80,40,45),.5*g)); L=[]
    if kind==0: L=[(key(620),.8,.1),(key(560),.8,.6),(key(620),.8,1.1),(key(480),.9,1.25)]; soft=[(1.9,(196,294)),(2.7,(261,392,523))]
    else: L=[(key(300),1,.1),(key(280),1,.6),(key(300),1,1.1),(key(230),1.1,1.3)]; soft=[(1.9,(147,220)),(2.7,(165,247,330))]
    for at,fs in soft:
        t=T(.9); s=sum(np.sin(P*f*t)*(1 if i==0 else .6)+.18*np.sin(P*f*2.01*t) for i,f in enumerate(fs)); L.append((lp(s,1500)*np.minimum(1,t/.018)*np.exp(-t*6.5),.16,at)); L.append((key(420 if kind==0 else 240),.5,at))
    return room(nrm(add(3.8,*L)),r,.35,.16,2600)
S['uiA']=lambda: ui(0); S['uiB']=lambda: ui(1)
def level(x):  # equal loudness between candidates, never over the ceiling
    m=x.mean(axis=1); w=hp(m,60); b=int(.05*SR); e=np.sqrt(np.convolve(w**2,np.ones(b)/b,'same')); L=np.sort(e)[-max(1,int(.3*SR)):].mean(); y=x*(.20/(L+1e-9)); pk=np.abs(y).max(); return np.tanh(y*1.05)*.95 if pk>.95 else y
def write(k,x):
    if x.ndim==1: x=np.stack([x,x],1)
    if k[-1]!='0': m=lp(x[:,0],130); h=hp(np.tanh(m/(np.abs(m).max()+1e-9)*5),110); h=lp(h,900); x=x+(h*np.abs(m).max()*.42)[:,None]  # overtones of the lows, so small speakers carry the weight too
    x=tail(level(glue(x))); e=np.abs(x).max(axis=1); n=min(len(x),np.nonzero(e>.0025)[0][-1]+int(.12*SR)); x=tail(x[:n],.25); wavfile.write(f'out/{k}.wav',SR,(x*32767).astype(np.int16)); subprocess.run(['ffmpeg','-loglevel','error','-y','-i',f'out/{k}.wav','-c:a','libmp3lame','-b:a','112k',f'out/{k}.mp3'],check=True)
if __name__=='__main__':
    from multiprocessing import Pool
    ks=sys.argv[1:] or list(S)
    def one(k): write(k,S[k]()); return k
    globals()['one']=one
    import multiprocessing as mp
    with mp.get_context('fork').Pool(4) as p: print(len(p.map(one,ks,chunksize=1)),'made')
