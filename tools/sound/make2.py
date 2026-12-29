# make2.py : the second set. Light, close and dry; three characters that share nothing: D mechanical, E electric and sharp, F air
from make import *
S2={}; r_=lambda n: np.random.default_rng(n)
def dry(x,r,w=.16):   # a hand's breadth from the microphone: three early bounces, no tail
    x=hp(x,75,2); o=[]
    for ch in range(2):
        y=x.copy()
        for at,g in ((.0041,.5),(.0093,.34),(.0167,.22)):
            s=int((at+ch*.0013+r.uniform(0,.0008))*SR); y[s:]+=lp(x,5200)[:len(x)-s]*g*w*2
        o.append(y)
    return np.stack(o,1)
def ck(r,f=2200,w=.9,k=420,g=1.,d=.05): return tvn(d,band(f,w),r)*E(d,.0003,k)*g          # one contact
def latch(r,f=520,g=1.,gap=.045,top=5200): return add(.4,(ck(r,2600,.9,380),2.2*g),(metal(.22,f,14,r,k=34,top=top,hit=.0015),.55*g),(ck(r,1700,.8,300),1.7*g,gap),(metal(.25,f*.78,12,r,k=38,top=top*.8,hit=.002),.6*g,gap))
def knock(r,f=190,g=1.,k=34): return add(.5,(tvn(.2,band(f,.8),r)*E(.2,.0006,k),3.4*g),(ck(r,1500,.9,260),1.5*g),(metal(.2,f*1.9,10,r,k=42,top=3000,hit=.003),.35*g))
def psst(r,d=.3,f=4200,a=.01,k=11,g=1.): return tvn(d,band(lambda t:f*np.exp(-t*1.4)+500,.75),r)*E(d,a,k)*g
def intake(r,d,f0,f1,p=2.): return tvn(d,band(lambda t:f0+(f1-f0)*(t/d)**1.5,.6),r)*(T(d)/d)**p
def arc(r,d,rate,g=lambda t:1,f=(2500,11000)): return grains(d,rate,r,f,(260,1300),g)*1.0+bp(noise(d,r),3200,12000)*slow(d,130,r)**5*np.array([g(t) for t in T(d)[::441]]).repeat(441)[:int(d*SR)]*.8 if d*SR%441==0 else grains(d,rate,r,f,(260,1300),g)
def D(k):
    def f(fn): S2[k]=fn; return fn
    return f
def rep(fn,n,gap,seed,extra=.5,jit=0.): return seq(gap*n+extra,[(fn(r_(seed+i)),i*gap+r_(i).uniform(0,jit+1e-9),1-.07*(i%2)) for i in range(n)])
# steps
S2['stepD']=lambda: rep(lambda r: dry(add(.7,(knock(r,150,1.25,30),1),(knock(r,240,.7),1,.105),(latch(r,430,.34),1,.21)),r),4,.72,1)
S2['stepE']=lambda: rep(lambda r: dry(add(.7,(metal(.5,880,26,r,k=17,top=11000,tilt=.45,hit=.0012),.8),(ck(r,5200,.8,300),2.2),(grains(.3,420,r,(2600,9000),(300,900),lambda t:np.exp(-t*13)),.5,.01),(metal(.3,1310,16,r,k=30,top=11000,tilt=.4,hit=.001),.4,.12)),r,.08),4,.66,11)
S2['stepF']=lambda: rep(lambda r: dry(add(.95,(intake(r,.2,900,2600),1.1),(tvn(.25,low(520),r)*E(.25,.006,20),2.6,.2),(psst(r,.5,3600,.03,8),1.5,.29)),r),4,.86,21)
# landing
S2['landD']=lambda: (lambda r: dry(sat(add(1.6,(knock(r,120,2.2,17),1),(knock(r,170,1.4,24),1,.05),(latch(r,300,.9),1,.24),(latch(r,390,.6),1,.44),(grains(.8,130,r,(500,3000),(90,300),lambda t:np.exp(-t*5)),.5,.06)),1.4),r))(r_(31))
S2['landE']=lambda: (lambda r: dry(add(1.6,(metal(1.1,560,40,r,k=9,top=12000,tilt=.45,hit=.0014),1.),(ck(r,4200,1.,160),3.),(grains(1.,520,r,(2400,10000),(240,800),lambda t:np.exp(-t*5.5)),.9,.02),(metal(.5,1540,14,r,k=20,top=12000,tilt=.4),.4,.17)),r,.1))(r_(32))
S2['landF']=lambda: (lambda r: dry(add(2.,(intake(r,.3,600,2400),1.),(tvn(.5,low(430),r)*E(.5,.008,10),3.2,.3),(psst(r,1.5,3000,.06,2.9),1.6,.36),(psst(r,.4,5200,.01,9),.8,1.15)),r))(r_(33))
# beam rifle
S2['beamD']=lambda: rep(lambda r: dry(sat(add(.7,(ck(r,3000,.8,420),1.2),(tvn(.2,band(lambda t:1500*np.exp(-t*14)+420,.8),r)*E(.2,.0005,30),4.2,.03),(ck(r,2400,1.2,150),2.6,.03),(latch(r,620,.5),1,.17)),1.5),r),3,.5,41)
S2['beamE']=lambda: rep(lambda r: dry(sat(add(.7,(ck(r,7000,.9,230),3.),(tvn(.24,band(lambda t:8200*np.exp(-t*16)+2300,.42),r)*E(.24,.0008,17)*(.3+.7*slow(.24,170,r)),4.),(arc(r,.42,700,lambda t:np.exp(-t*10),(4000,12000)),.9,.02),(metal(.4,2350,10,r,k=15,top=12000,tilt=.4,hit=.0008),.25)),1.3),r,.06),3,.46,51)
S2['beamF']=lambda: rep(lambda r: dry(add(.9,(tvn(.7,band(lambda t:2600*np.exp(-t*4.2)+650,.7),r)*E(.7,.012,6.5),3.),(tvn(.16,low(900),r)*E(.16,.003,26),2.),(psst(r,.4,6500,.09,9),.5,.1)),r),3,.62,61)
# machine cannon
S2['mgD']=lambda: rep(lambda r: dry(sat(add(.3,(knock(r,260,1.4,60),1),(ck(r,1900,1.,210),2.4),(ck(r,3300,.6,500),.9,.052)),1.7),r,.1),12,.098,71,.4,.003)
S2['mgE']=lambda: rep(lambda r: dry(sat(add(.4,(ck(r,4600,1.1,120,1.,.09),4.),(tvn(.07,band(1100,.7),r)*E(.07,.0004,80),1.4),(metal(.3,3100+r.uniform(0,900),8,r,k=20,top=13000,tilt=.3,hit=.0006),.22,.07)),1.6),r,.05),18,.061,91,.6,.003)
S2['mgF']=lambda: rep(lambda r: dry(add(.35,(tvn(.14,band(lambda t:1700*np.exp(-t*12)+450,.8),r)*E(.14,.004,30),3.2),(ck(r,2800,.5,520),.8,.062)),r),10,.125,111,.4)
# rail gun
S2['railD']=lambda: (lambda r: dry(sat(add(1.9,(latch(r,410,.8),1),(knock(r,150,2.6,20),1,.42),(ck(r,2100,1.3,70,1.,.2),5.,.42),(latch(r,350,1.),1,.92),(latch(r,470,.9),1,1.24)),1.6),r))(r_(131))
S2['railE']=lambda: (lambda r: dry(sat(add(1.9,(arc(r,.42,260,lambda t:(t/.42)**2),.9),(ck(r,6000,1.3,45,1.,.3),6.,.42),(tvn(.5,band(lambda t:9500*np.exp(-t*9)+1800,.5),r)*E(.5,.0005,9),2.6,.42),(arc(r,1.2,420,lambda t:np.exp(-t*3.6)),1.,.45),(metal(1.,1850,18,r,k=6,top=13000,tilt=.4),.3,.42)),1.3),r,.07))(r_(132))
S2['railF']=lambda: (lambda r: dry(add(2.4,(intake(r,.5,500,3200,2.6),1.3),(tvn(.4,low(700),r)*E(.4,.003,13),3.4,.5),(tvn(1.8,band(lambda t:3800*np.exp(-t*1.7)+500,.9),r)*E(1.8,.02,2.5),2.4,.5)),r))(r_(133))
# charge shot
def ratchet(r,d,n,f=2300):
    L=[]; t=0; g=.17
    while t<d-.03 and len(L)<90: L.append((ck(r,f*(1+.5*t/d),.7,480),.7+1.1*t/d,t)); t+=max(.022,g*(1-t/d)**.8)
    return add(d,*L)
S2['chgD']=lambda: (lambda r: seq(3.4,[(dry(ratchet(r,1.5,60),r),0,.8),(dry(sat(add(1.,(knock(r,140,2.4,22),1),(ck(r,1800,1.2,90,1.,.15),4.),(latch(r,380,.9),1,.4)),1.6),r),1.62,1.)]))(r_(141))
S2['chgE']=lambda: (lambda r: seq(3.4,[(dry(arc(r,1.5,900,lambda t:(t/1.5)**2.4)+intake(r,1.5,3500,9000,3.)*.7,r,.05),0,.8),(dry(sat(add(1.3,(ck(r,6200,1.3,60,1.,.25),5.),(tvn(.4,band(lambda t:9000*np.exp(-t*11)+2200,.45),r)*E(.4,.0006,11),3.),(arc(r,.9,520,lambda t:np.exp(-t*5)),.9)),1.3),r,.06),1.56,1.)]))(r_(142))
S2['chgF']=lambda: (lambda r: seq(3.8,[(dry(intake(r,1.6,350,3400,1.9),r),0,.75),(dry(add(1.8,(tvn(.35,low(800),r)*E(.35,.004,13),3.),(tvn(1.5,band(lambda t:3000*np.exp(-t*2.6)+500,.85),r)*E(1.5,.012,3.3),2.8)),r),1.66,1.)]))(r_(143))
# missile
S2['mslD']=lambda: (lambda r: dry(add(1.6,(latch(r,340,1.3),1),(tvn(1.2,band(lambda t:1300*np.exp(-t*.9)+300,.9),r)*E(1.2,.003,3.6)*(.35+.65*slow(1.2,95,r)),2.6,.1)),r))(r_(151))
S2['mslE']=lambda: (lambda r: dry(add(1.6,(ck(r,6500,1.,220),2.6),(bp(noise(1.5,r),4200,13000)*E(1.5,.01,2.7)*(.4+.6*slow(1.5,60,r)),.5,.02),(arc(r,1.5,360,lambda t:np.exp(-t*2.2)),.7,.02)),r,.05))(r_(152))
S2['mslF']=lambda: (lambda r: dry(add(2.2,(psst(r,.2,2600,.004,22),2.),(tvn(2.,band(lambda t:700+2300*np.exp(-((t-.55)/.4)**2),.75),r)*np.exp(-((T(2.)-.6)/.42)**2),2.8,.06)),r))(r_(153))
# start up, eight seconds down to six
S2['bootD']=lambda: (lambda r: seq(6.2,[(dry(latch(r,300+70*i,.9+.1*(i%3)),r),a,1.) for i,a in enumerate((.1,.42,.62,1.3,1.44,1.58,1.72,2.6,3.5,3.62,4.9))]+[(dry(tvn(4.2,band(lambda t:340+560*np.minimum(1,t/2.6),.45),r)*env(T(4.2),[(0,0),(1.,.5),(2.6,1),(3.6,.8),(4.2,0)])*(.6+.4*np.sign(np.sin(P*np.cumsum(9+34*np.minimum(1,T(4.2)/2.6))/SR))),r),1.8,.35),(dry(knock(r,140,2.,20),r),4.9,.9)]))(r_(161))
S2['bootE']=lambda: (lambda r: seq(6.2,[(dry(add(.3,(ck(r,6000,.8,320),2.2),(arc(r,.2,500,lambda t:np.exp(-t*14)),1.)),r,.05),a,g) for a,g in ((.1,.8),(.19,.5),(.7,1.),(.76,.6),(.98,.7),(2.2,.7),(2.9,.6),(4.7,1.2))]+[(dry(tvn(4.8,band(lambda t:2400+4200*np.minimum(1,t/3.4)**1.4,.16),r)*env(T(4.8),[(0,0),(1.,.3),(3.4,1.),(4.2,.7),(4.8,0)]),r,.05),1.1,.4),(dry(arc(r,3.,120,lambda t:.5),r,.05),1.2,.4)]))(r_(162))
S2['bootF']=lambda: (lambda r: seq(6.6,[(dry(psst(r,.6,f,.02,k),r),a,g) for a,f,k,g in ((.1,3800,9,.9),(.8,3000,8,.8),(1.15,4300,12,.6),(3.9,5200,6,.9),(5.2,2600,6,1.))]+[(dry(tvn(5.,band(lambda t:420+1100*np.minimum(1,t/3.)**1.3,.8),r)*env(T(5.),[(0,0),(1.6,.5),(3.2,1.),(4.4,.6),(5.,0)]),r),1.3,.8)]))(r_(163))
# beam sabre
def blade(kind,d,r,sp=None):
    t=T(d); sp=np.zeros(len(t)) if sp is None else sp; q=lambda x: np.interp(x,t[::441],sp[::441])
    if kind=='D':   # a tight flutter of contacts, no hum
        tr=(np.sin(P*np.cumsum(74*(1+.6*sp)+slow(d,20,r,-3,3))/SR)>.72)*1.; return tvn(d,band(lambda x:1100+900*q(x),.55),r)*lp(tr,1400)*(.9+1.3*sp)
    if kind=='E': return bp(noise(d,r),4800,13000)*(.16+.7*slow(d,70,r)**4)*(1+2.4*sp)+grains(d,240,r,(3500,12000),(400,1400),lambda x:.6)*.9
    return tvn(d,lambda x,f: band(lambda x:900+1500*q(x),.7)(x,f)+.25*band(4200,.6)(x,f),r)*(.7+.3*slow(d,8,r))*(.7+1.8*sp)
IG={'D':lambda r: add(.5,(latch(r,560,1.2,.07),1),(knock(r,300,1.,40),1,.14)),'E':lambda r: add(.6,(ck(r,7200,1.,200),2.4),(ck(r,5200,1.,260),1.6,.07),(arc(r,.45,900,lambda t:np.exp(-t*7)),1.2,.1)),'F':lambda r: add(.9,(intake(r,.18,1200,3600),1.2),(tvn(.7,band(lambda t:2700*np.exp(-t*4)+800,.8),r)*E(.7,.008,6),3.,.18))}
def on2(k,n):
    r=r_(n); d=2.8; h=nrm(blade(k,d,r))*env(T(d),[(0,0),(.14,0),(.26,1),(2.4,1),(2.8,0)]); return dry(add(d,(nrm(IG[k](r)),1.),(h,.34)),r,.08)
def sw2(k,n):
    r=r_(n); d=3.4; t=T(d); sp=np.zeros(len(t)); L=[]; w0={'D':.055,'E':.075,'F':.17}[k]
    for at,g in ((.5,1.),(1.35,.9),(2.2,1.15)):
        sp=np.maximum(sp,np.exp(-((t-at)/w0)**2)*g); c={'D':(500,1900,.5),'E':(2600,8800,.5),'F':(300,1300,.85)}[k]; q=T(.8); L.append((tvn(.8,band(lambda x:c[0]+c[1]*np.exp(-((x-.38)/w0)**2),c[2]),r)*np.exp(-((q-.4)/(w0*1.1))**2)*g,3.2,at-.4))
        if k=='D': L.append((ck(r,2400,.7,300),1.,at+.09))
        if k=='E': L.append((arc(r,.4,800,lambda x:np.exp(-x*9)),.9,at))
    h=nrm(blade(k,d,r,sp))*env(t,[(0,0),(.1,1),(3.,1),(3.4,0)]); return dry(add(d,(h,.20),*[(nrm(x),g*.3,a) for x,g,a in L]),r,.08)
S2['sabHitD']=lambda: (lambda r: dry(sat(add(1.2,(knock(r,210,2.2,26),1),(ck(r,2600,1.2,110,1.,.14),3.2),(metal(.35,410,18,r,k=24,top=5200),.7,.012),(knock(r,330,.8),1,.17),(grains(.5,90,r,(900,4200),(200,500),lambda t:np.exp(-t*6)),.8,.2)),1.6),r))(r_(171))
S2['sabHitE']=lambda: (lambda r: dry(sat(add(1.7,(ck(r,6000,1.2,100,1.,.15),4.),(bp(noise(1.3,r),3800,12500)*E(1.3,.002,3.4)*slow(1.3,80,r)**2,1.1),(arc(r,1.5,900,lambda t:np.exp(-t*3)),1.2),(metal(.8,2100,14,r,k=9,top=13000,tilt=.35),.3)),1.2),r,.05))(r_(172))
S2['sabHitF']=lambda: (lambda r: dry(add(1.8,(tvn(.2,low(1100),r)*E(.2,.002,22),2.6),(tvn(1.6,band(lambda t:3400*np.exp(-t*1.5)+900,.8),r)*E(1.6,.03,3.)*(.65+.35*slow(1.6,18,r)),2.6,.02)),r))(r_(173))
for i,k in enumerate('DEF'): S2['sabOn'+k]=lambda k=k,i=i: on2(k,181+i); S2['sabSw'+k]=lambda k=k,i=i: sw2(k,191+i)
# explosion
S2['boomD']=lambda: (lambda r: dry(sat(add(2.2,(knock(r,110,3.,11),1),(tvn(.5,band(lambda t:1500*np.exp(-t*9)+220,1.),r)*E(.5,.0008,11),6.),*[(knock(r,r.uniform(220,620),r.uniform(.3,.9),44),1,.25+r.uniform(0,1.5)**1.2) for _ in range(16)]),1.8),r))(r_(201))
S2['boomE']=lambda: (lambda r: dry(sat(add(2.6,(ck(r,4000,1.6,30,1.,.3),7.),(grains(2.2,900,r,(2500,12000),(120,700),lambda t:np.exp(-t*2.4)),1.6,.02),*[(metal(.6,r.uniform(1200,3800),9,r,k=12,top=13000,tilt=.3,hit=.0008),.35*r.uniform(.3,1),.05+r.uniform(0,1.3)) for _ in range(18)]),1.4),r,.08))(r_(202))
S2['boomF']=lambda: (lambda r: dry(add(3.2,(tvn(.6,low(420),r)*E(.6,.012,7),4.),(tvn(3.,band(lambda t:1500*np.exp(-t*1.1)+300,1.),r)*E(3.,.05,1.7)*(.6+.4*slow(3.,6,r)),3.6,.03)),r))(r_(203))
# thruster
def jet2(k,n):
    r=r_(n); d=3.4; p=env(T(d),[(0,0),(.04 if k!='F' else .3,1.15),(.5,1.),(2.6,1.),(2.75 if k!='F' else 3.2,0),(3.4,0)])
    x={'D':lambda: tvn(d,band(620,.8),r)*(.25+.75*(slow(d,62,r)**2)),'E':lambda: bp(noise(d,r),3600,12000)*(.8+.2*slow(d,40,r))*.7+tvn(d,band(2400,.22),r)*.5,'F':lambda: tvn(d,band(lambda t:760+260*np.sin(t*1.7),1.1),r)*(.8+.2*slow(d,5,r))}[k](); L=[(nrm(x*p),1.)]
    if k=='D': L+=[(knock(r,210,.5,30),1),(latch(r,420,.25),1,2.66)]
    if k=='E': L+=[(nrm(ck(r,6500,1.1,150)),.7),(ck(r,5000,.8,300),.5,2.62)]
    return dry(add(d,*L),r,.06)
# joints
def servo2(k,n):
    r=r_(n); L=[]
    for i in range(3):
        d=.42; t=T(d); q=np.sin(np.pi*t/d)**.5
        if k=='D': x=add(.7,*[(ck(r,1700+90*j,.5,520),.8,j*.026) for j in range(15)],(latch(r,480,.7),1,.42))
        elif k=='E': x=add(.7,(tvn(d,band(lambda s:3200+2300*np.sin(np.pi*s/d),.13),r)*q,1.6),(bp(noise(d,r),6000,12000)*q*(np.sin(P*np.cumsum(95+60*q)/SR)>0),.14),(ck(r,6000,.6,420),1.2,.42))
        else: x=add(.8,(psst(r,.42,3000,.05,5),1.8),(tvn(.12,low(700),r)*E(.12,.003,34),1.8,.36),(psst(r,.2,5200,.006,20),1.1,.42))
        L.append((dry(x,r,.08),i*.95,1.))
    return seq(3.2,L)
for i,k in enumerate('DEF'): S2['jet'+k]=lambda k=k,i=i: jet2(k,211+i); S2['servo'+k]=lambda k=k,i=i: servo2(k,221+i)
# struck
S2['hitD']=lambda: rep(lambda r: dry(sat(add(.8,(knock(r,170,2.4,24),1),(metal(.4,300,20,r,k=17,top=2600,hit=.003),1.),(latch(r,520,.3),1,.2)),1.6),r),2,.95,231)
S2['hitE']=lambda: rep(lambda r: dry(add(1.3,(ck(r,5600,1.,170),2.6),(metal(1.1,1650,16,r,k=5.5,top=13000,tilt=.35,hit=.0008),.8),(grains(.7,320,r,(3500,11000),(260,900),lambda t:np.exp(-t*7)),.8,.01)),r,.07),2,1.1,241)
S2['hitF']=lambda: rep(lambda r: dry(add(1.3,(tvn(.25,low(620),r)*E(.25,.003,18),3.6),(psst(r,1.1,4600,.05,3.4),1.2,.08)),r),2,1.2,251)
# buttons: three presses, a confirm, a ready
def ui2(k,n):
    r=r_(n); one={'D':lambda g: latch(r,900,g,.028,6500),'E':lambda g: add(.3,(ck(r,8000,.5,900),1.6*g),(metal(.25,3300,5,r,k=26,top=13000,tilt=.5,hit=.0004),.5*g)),'F':lambda g: add(.3,(tvn(.09,band(1500,.6),r)*E(.09,.006,46),2.*g))}[k]
    return seq(2.8,[(dry(one(g),r,.05),a,1.) for a,g in ((.1,.8),(.45,.8),(.8,.8),(1.35,1.),(1.43,1.1),(2.1,.8),(2.18,.9),(2.26,1.15))])
for i,k in enumerate('DEF'): S2['ui'+k]=lambda k=k,i=i: ui2(k,261+i)
def write2(k,x):
    if k[-1]=='E': x=np.stack([.35*x[:,c]+.65*lp(x[:,c],6200,2) for c in (0,1)],1)   # crisp, not piercing
    m=x.mean(axis=1); w=hp(m,150); b=int(.03*SR); e=np.sqrt(np.convolve(w**2,np.ones(b)/b,'same')); L=np.sort(e)[-max(1,int(.12*SR)):].mean(); y=x*(.17/(L+1e-9)); pk=np.abs(y).max(); y=np.tanh(y*1.02)*.93 if pk>.9 else y
    e=np.abs(y).max(axis=1); n=min(len(y),np.nonzero(e>.002)[0][-1]+int(.08*SR)); y=tail(y[:n],.05); assert np.isfinite(y).all(); wavfile.write(f'out/{k}.wav',SR,(y*32767).astype(np.int16)); subprocess.run(['ffmpeg','-loglevel','error','-y','-i',f'out/{k}.wav','-c:a','libmp3lame','-b:a','112k',f'out/{k}.mp3'],check=True)
if __name__=='__main__':
    import multiprocessing as mp
    ks=sys.argv[1:] or list(S2)
    def one2(k): write2(k,S2[k]()); return k
    with mp.get_context('fork').Pool(4) as p: print(len(p.map(one2,ks,chunksize=1)),'made')
