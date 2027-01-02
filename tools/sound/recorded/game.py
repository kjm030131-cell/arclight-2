# the 44 chosen sounds again, this time as single hits for the game: several takes each, little room (the game adds its own), cut tight, levelled to what they replace
import sys
GA=sys.argv[1:];sys.argv=sys.argv[:1]
import make9 as M9, make7 as N7, make6 as M6, lib, json, os
from make9 import *
import make6
raw_mix=lib.mix
R0=[];RL=[]
def g(n,takes,f,rt=.8,wet=.06,dark=3600,p=0,k=.3,end=0,of=None):R0.append((n,takes,f,rt,wet,dark,p,k,end,of or n))
def lo(n,d,f):RL.append((n,d,f))
j2=lambda a=.04:rng.uniform(1-a,1+a)
# ---- body
def sE(i):j=j2(.03);return mix(1.1,(low(.95*j,6,500),1),(E('R19-29',4.2,.3,.62*j,k=5),1),(E('Loading_shotgun',[6.1,17.7][i%2],.15,.5,k=8),.6,.18),(mot(.32,1.1,1.5),.24,.2),(E('G43-07',1.8,.6,.8,k=5),.18,.03))
g('step',4,sE,.7,.05,4200,.6)
g('servoUp',2,lambda i:mix(1.2,(tank(.62,.7,1.1,hi=1800),.5),(gm(.66,.4,[.72,.64][i],hi=3000),1),(el(.9,6),.9,.66),(ej(3,.8,5),.2,.7)),.6,.05,2600,.6)
g('joint',3,lambda i:mix(.7,(gm(.3,.5,.8,hi=3000),.7),(jl(.75*j2(),7),1,.24),(ej(i,1,8),.12,.28)),.5,.05,2800,.6)
g('hullhit',3,lambda i:mix(1.5,(E(T2,.6,1,.8*j2(),hi=350),1.5),(E('R19-29',[.4,2,.4][i],1.2,[.45,.4,.5][i]),1),(E('R16-34',1.8,.8,.45),.3,.01),(E('CAR_CRUSHER',5,.9,.7),.35,.06),(E('GIRDERS',30.3,1.1,.7),.2,.15)),1,.06,1500)
g('hit',3,lambda i:mix(.7,(E('R19-29',[.4,2,.4][i],.7,.75*j2(),k=4),1),(E('R16-34',1.8,.5,.7,k=6),.5,.005),(low(1.1,7,500),.9)),.8,.06,2600)
def jB(d,a=1):return mix(d,(E('Napalm',.5,2,.7),.9*a),(Z('Atlas',10,20,d,((0,.7),(.25,1),(d*.6,.95),(d,.5)),e=((0,0),(.06,1),(d*.55,.9),(d,0))),1),(Z('V2_rocket',12,14,d,((0,.6),(.25,.85),(d,.5)),e=((0,0),(.06,1),(d*.55,.8),(d,0))),.8),(S('b:air_01',.3,k=.6),.3,.03))
g('dash',2,lambda i:jB([1.7,1.9][i]),1.1,.06,1600)
g('jetOn',2,lambda i:jB([1.3,1.5][i],.45),1,.05,1600)
g('jetOff',1,lambda i:mix(2.6,(Z('Titan',12.5,30,1.3,((0,1),(1.3,.3)),e=((0,1),(.6,.5),(1.3,0))),1),(E('Iron_lung_start',.2,2,.7,k=.8),.4,.4),(puff(1,.5,1.5),.4,.6),(slam(.6),.45,1.5)),1,.06,2200,.6)
# ---- guns
def mgA(i):j=j2(.05);return raw_mix(.4,(S(['c:shot_01','c:shot_03','c:shot_02'][i%3],.85*j),.7),(S('c:bang_08',1.35*j,k=7),.8),(S('c:bang_03',.95*j,hi=900,k=9),1.1),(S('t:Good Thunk',.8*j,k=9),.5),(S('m:hammer_04',.9*j),.14,.025))
g('gat',6,mgA,1,.06,2800,k=.8)
g('railG',2,lambda i:raw_mix(2.6,(S('t:SNAP',.6),.9),(S('c:cannon_03',[.8,.77][i]),1),(S('c:bang_03',.5,hi=600),1),(S('a:spring_06',.6,lo=300),.35,.01),(S('m:metal_open_01',.7),.34,1.0),(S('m:metal_close_01',.62),.5,1.35)),1.6,.1,2600,k=.8)
g('chargeUp',1,lambda i:raw_mix(1.75,(H('n:Microwave',1.75,((0,.4),(1.15,1.9),(1.75,1.95)),e=((0,0),(1.1,1),(1.6,1),(1.75,0))),.6),(H('l:pump_01',1.75,((0,.3),(1.15,1.4),(1.75,1.4)),hi=3000,e=((0,0),(1.1,.5),(1.6,.5),(1.75,0))),.35)),.5,.04,1500,k=.8)
g('lance',2,lambda i:raw_mix(2.8,(S('c:cannon_02',[.5,.48][i]),1),(S('c:bang_03',.4,hi=500),1),(S('b:thunder_01',1,d=2),.4,.05)),1.8,.1,1500,k=.8)
def bD(i):j=j2(.02);return mix(1.9,(E('Heavy_sharp',.1,1.1,.95*j,k=3),1),(low(.6,2.5),1.4),(fall(*VIB,1.7,1.2*j,.4,lo=100),1,.005),(Z('Titan',12.5,30,1.3,((0,1.6),(1.3,.7)),e=((0,1),(.5,.6),(1.3,0))),.7,.005),(ck(.6),.25,1.1),(puff(i,.7,5),.1,1.2))
g('beamH',3,bD,1.4,.08,2600,.6)
def bS(i):j=j2(.03);return mix(.62,(E('Heavy_sharp',.1,.6,1.15*j,k=7),1),(low(.85,7),1.1),(fall(*VIB,.6,1.6*j,.55,lo=150),1,.003),(Z('Titan',12.5,30,.5,((0,1.8),(.5,.8)),e=((0,1),(.2,.5),(.5,0))),.5,.003))
g('bolt',4,bS,.8,.06,3000,.6)
def hD(i):return mix(2.1,(E('G33-10',24.7,1.6,1.1*j2(.02),k=2.5),1),(E(MO,1,.9,.5,k=4),.9),(fall(*VIB,1.6,1.5*j2(.03),.45,lo=120),.85,.01),(low(.55,2.2),1.4),(E('Blacksmith',8.8,.4,.35,k=4),.25,.02))
g('bmh',2,hD,1.5,.09,2400,.6,of='beamH')
g('gun90',4,lambda i:raw_mix(1.0,(E(MO,1,.9,.62*j2(.03),k=3),1),(E(T2,.6,.8,.95*j2(.03),hi=500,k=3.5),1),(E('6_inch',.3,1.2,1.1,k=3),.5),(ck(1),.16,.36)),1.1,.06,2600)
g('shotg',2,lambda i:mix(1.25,(E('Tear_gas',0,.45,1.1*j2(.02),k=6),.9),(E(SG,.8,.6,.75*j2(.02),k=4),1),(low(.8,4),1.2),(E('Loading_shotgun',6.1,.2,.7,k=6),.7,.38),(E('Loading_shotgun',17.7,.2,.65,k=6),.7,.56)),.9,.06,3600,.6)
def pd(i):x=cal(60,i%3,.45,32*j2(.1));return x/np.sqrt((x[:int(.05*SR)]**2).mean())*.25
g('pd',6,pd,.9,.05,2800)
g('rocketG',2,lambda i:raw_mix(2.4,(E('Bazooka_shooting',[11,15.9][i],1.5,.95),1),(E(SV,.9,.5,.7,k=4),.6),(E('R19-41',.3,3,1.2,k=.8),.5,.05)),1.2,.08,2600)
g('plasmaG',3,lambda i:raw_mix(1.3,(E('lightning_exp',.2,1,1.1*j2(),k=3),1),(E('Gas_Torch',14.5,.7,1.1,k=3),.7),(E('Huge_hissing',2.9,.8,.9,k=4),.35)),1,.07,3000)
g('raiderShot',3,lambda i:mix(1.1,(fall(*VIB,.9,1.9*j2(.05),.7,lo=250,hi=3000),1),(E('lightning_exp',.2,.4,1.2*j2(),hi=3000,k=7),.7),(low(.8,4),.9)),1.3,.12,1800,.6)
g('utShot',4,lambda i:mix(.5,(E(SV,.9,.3,1.1*j2(.02),k=10),.9),(ring(.35,1.9*j2(.03),.8,300),.45)),.8,.07,4400,.6)
g('spinUp',1,lambda i:mix(1.25,(lk(0,.7),.7),(Z('garage_door',15.2,5.6,1.2,((0,.5),(.7,1.7),(1.2,1.7)),90,4800,e=((0,0),(.05,.8),(.85,1),(1.2,0))),1,.04),*[(E('cylinder_for',[1.7,4][n%2],.1,.7,k=16),.2,t) for n,t in enumerate(np.cumsum([max(.042,.13*np.exp(-q*.16)) for q in range(22)])+.06) if t<1.05]),.5,.05,3600,.6)
g('reload',1,lambda i:mix(2.1,(ck(1.1),.7),(puff(0,1.1,8),.25,.04),(mot(.42,.9,1.8),.45,.1),(E('Loading_a_clip',4.6,.15,.6,k=8),.8,.5),(slam(.9,7),.9,.85),(mot(.3,1.2,2),.4,1.0),(E('Loading_shotgun',6.1,.2,.55,k=6),1,1.3),(E('Loading_shotgun',17.7,.2,.5,k=6),1,1.48),(ck(.8),.9,1.76)),.6,.05,4000,.6)
g('swap',1,lambda i:mix(.85,(ck(1.1),.7),(mot(.34,1,1.9),.45,.06),(slam(.9,7),.9,.36),(E('Loading_shotgun',6.1,.2,.6,k=6),.8,.5)),.6,.05,4000,.6)
g('missile',2,lambda i:mix(2.6,(ck(1.1),.35),*[(mix(2,(puff(q,.8,4,120),.7),(E('Bazooka_shooting',[11,15.9,11][q],1,1.05*j2(.05),k=1.5),.9),(Z('R19-38',1.6,3.5,1.5,((0,1.5),(1.5,.7)),e=((0,1),(.3,.6),(1.5,0))),.7)),.9,.03+q*.2) for q in range(3)]),1.2,.08,3600,.6)
g('dartOut',3,lambda i:mix(1.2,(ck(1.3),.3),(puff(i,.9,5,120),.7),(E('Bazooka_shooting',[11,15.9,11][i],.8,1.15*j2(.05),k=2.5),.9,.01),(Z('R19-38',1.6,3.5,1.1,((0,1.7),(1.1,.8)),e=((0,1),(.25,.6),(1.1,0))),.6,.01)),.9,.06,3600,.6)
g('flare',2,lambda i:mix(2.4,*[(mix(1.2,(E('Flare_gun',0,.5,1.3*j2(.06),k=5),.9),(puff(q,1.1,6),.4),(E('Fire_bomb',.1,1,1.3*j2(.06),k=2),.4,.03)),.85,q*.15) for q in range(8)]),.9,.07,4000,.6)
g('flyby',2,lambda i:mix(1.5,(E('arrows',3.7,.25,.35,k=.5),.8),(pas(95,30,1.3,2.4,[2.4,2.7][i],1.2,pk=.25),1),(E('Whip_swishes',25,.5,.4,k=1),.5)),.9,.07,4600)
g('charge',1,lambda i:mix(1.9,(Z(*HUM,1.85,((0,.7),(1.7,4.5),(1.85,4.5)),lo=60,e=((0,0),(1.65,1),(1.75,1),(1.85,0))),.7),(Z(*VIB,1.85,((0,.4),(1.7,1.7),(1.85,1.7)),e=((0,0),(1.65,.8),(1.75,.8),(1.85,0))),.6)),1,.08,2400,.6)
g('bossBeam',1,lambda i:mix(3.2,(E('Heavy_sharp',.1,1.2,.6,k=1.8),1.1),(low(.45,1.5),1.7),(Z(*VIB,2.6,((0,.95),(.4,.62),(2,.58),(2.6,.3)),lo=70,e=((0,1),(1.9,.9),(2.6,0))),1.1),(Z('Titan',12.5,30,2.8,((0,1.3),(2.8,.7)),e=((0,1),(1.9,.9),(2.8,0))),1)),1.8,.1,2400,.6)
# ---- blade
g('saberOn',1,lambda i:raw_mix(1.9,(E('R18-01',12,.15,1),.4),(E('Huge_hissing',.2,1.1,.8),.9,.06),(E('Flare_whoosh',.2,1,1.1),.5,.06),(Z('hum_CHS',10,20,1.7,((0,1.5),(.35,.62),(1.7,.62)),e=((0,0),(.06,1),(.5,.45),(1.1,.35),(1.7,0))),.55,.08),(Z('sparks_and_hum',17,12,1.7,((0,1.4),(.35,.85),(1.7,.85)),e=((0,0),(.05,1),(.5,.6),(1.1,.45),(1.7,0))),.7,.08)),.6,.05,3800)
g('saberOff',1,lambda i:raw_mix(1.3,(Z('sparks_and_hum',17,12,.95,((0,.9),(.95,.3)),e=((0,1),(.55,.5),(.95,0))),.9),(E(X,6.7,.7,.8,k=3),.35,.3),(E('R18-01',12,.15,.9),.5,.82)),.6,.06,3200)
SW=[(.62,.5,.8,'w:Twirl 1',.9,.5),(.52,.45,.95,'w:Swish 2',.42,.9),(.74,.5,.75,'w:Swish 3',.35,.9)]
def sw1(i,sl=1):
    d,c,hr,w,wr,wg=SW[i];d*=sl;h='e:- Cell Phone 3';return raw_mix(d+.1,(H(h,d,((0,hr/sl),(d*c,hr*1.75/sl),(d,hr*.95/sl)),lo=90,e=((0,.25),(d*c,1),(d,.05))),.9),(S(w,wr/sl),wg,max(0,d*c-.22)))
g('swing',3,sw1,.8,.07,3400,k=.8,of='brand')
g('brand',3,sw1,.8,.07,3400,k=.8)
g('talon',2,lambda i:sw1([0,2][i],1.35),.8,.07,3000,k=.8)
g('cut',2,lambda i:mix(1.6,(E(SV,.9,.3,.9*j2(.03),k=9),.7),(low(.8,4),1),(Z('arcing_and_sparking',11.3,3,1.2,((0,1.4),(1.2,.7)),e=((0,1),(.8,.6),(1.2,0))),.8),(Z(*HUM,1.2,((0,3),(.3,1.5),(1.2,1.1)),lo=90,e=((0,1),(.8,.6),(1.2,0))),.8),(E('Metal_foley',6.8,.6,.7,k=3),.4,.08)),.9,.07,3800,.6)
g('clash',2,lambda i:mix(2,(E('lightning_exp',.2,.4,1.4*j2(),k=6),1),(E('Blacksmith',8.8,.5,.7*j2(),k=3),.5),(low(.8,4),1),(Z(*VIB,1.6,((0,1.6),(.35,1.15),(.8,1.35),(1.3,1),(1.6,.6)),lo=150,e=((0,1),(1.1,.7),(1.6,0))),.9,.005),(Z('arcing_and_sparking',11.3,3,1.6,1.1,e=((0,1),(1.1,.6),(1.6,0))),.6,.005)),1,.07,4000,.6)
# ---- world
bo=lambda s,i:((E('Heavy_sharp',.1,1.2,.9*j2(.05),k=2*s),1),(low(.55,1.8*s),1.5),(E('G33-10',5.7,4,1,k=.8*s),.9,.01),(E('Violent_explosion',.6,3.5,.8*j2(.05),k=.9*s),.7,.03))
g('boom',3,lambda i:mix(2.2,(E('lightning_exp',.2,.35,1.3,k=8),.4),*bo(2,i),(E('Metal_foley',3.8,.7,.7,k=3),.2,.25)),1.3,.09,3000,.6)
g('bigboom',2,lambda i:mix(4.4,(E('lightning_exp',.2,.35,1.3,k=8),.5),*bo(1,i),(E('Metal_foley',3.8,.7,.7,k=3),.25,.28),(E('METLMvmt_Mtetal',11.4,1.2,.8,k=2),.25,1.28)),1.8,.1,3000,.6)
g('collapse',2,lambda i:mix(7.5,(E('GIRDERS',41.1,3.1,.5*[1,1.08][i]),.7),(low(.45,1.4,240),1.6,.9),(E('G33-31',10.8,4.5,.8*[1,.94][i],k=.6),.9,.9),(E('G43-04',2.2,10,.7,k=.3,dn=0),1,1.1),(low(.42,1.3,240),1.5,[2.5,2.1][i]),(E('R01-01',7.4,5,.5,k=.5,hi=2500,dn=0),.5,1.3)),2,.1,1400,.6)
g('glass',2,lambda i:mix(1.8,(E('R28-11',4.5,1.3,1*j2(.06),k=1.5),1),(E('R28-11',1,1.2,1.2*j2(.06),k=2),.4,.18),(low(1,7),.3)),.7,.06,6000,.6)
g('thunder',1,lambda i:raw_mix(7.5,(S('b:thunder_01',.6),1),(E('R11-54',30.3,8,.7,hi=700),.6,.1)),2.4,.14,900)
# ---- start up, in the four steps the pilot goes through (1.5 s, 1.7 s, 4 s apart)
g('boot1',1,lambda i:raw_mix(8,(S('t:Flashlight Clicky 1',.8),.5),(S('a:switch_02',.8),.5,.4),(S('i:metal_button_press2',.7),.6,.8),(H('n:Small Fan',6.9,((0,.25),(4.5,2.6),(6.9,2.8)),e=((0,0),(1,.3),(4.5,.9),(6,.8),(6.9,0))),.55,.9),(H('l:machine_05',6,((0,.12),(4.2,.85),(6,.9)),e=((0,0),(4,.35),(5.3,.3),(6,0))),.22,1.5)),.8,.06,3000)
g('boot2',1,lambda i:raw_mix(2.6,(S('m:metal_slam_01',.6),.55),(H('l:pump_01',2.2,((0,.4),(2,.8)),e=((0,0),(.2,.5),(1.9,.4),(2.2,0))),.3,.1)),.8,.08,3000)
g('boot3',1,lambda i:raw_mix(1.6,(S('b:air_01',.9,lo=800,k=2,d=1.2),.3),(S('a:switch_02',.8),.4)),.8,.08,3000)
g('boot4',1,lambda i:raw_mix(2,(S('m:metal_close_01',.6),.5),(S('a:bell_01',.5),.08,.45)),.8,.1,3000)
# ---- signals
sg=dict(rt=.22,wet=.03,dark=5000,k=.2)
g('rwr1',1,lambda i:mix(.3,(prf(70,.16),.7),(bp(.62,.09),.5,.16)),**sg)
g('rwr2',1,lambda i:mix(.46,(prf(170,.11),.8),(prf(170,.11),.8,.28)),**sg)
g('rwr3',1,lambda i:mix(.08,(bp(1,.06),1)),**sg)
g('rwr4',1,lambda i:mix(.4,*[(bp([1.5,1.12][q%2],.09),1,q*.095) for q in range(4)]),**sg)
# seeking: the sight's latch ticking over, with only a breath of tone an octave under the finished lock
g('acq',3,lambda i:mix(.12,(E('Slide_breech',7.5,.1,[.8,.74,.86][i],hi=2600,k=16),1),(F(bp(.6,.045),0,1100),.28,.004)),rt=.22,wet=.03,dark=2600,k=.2)
g('fixed',1,lambda i:mix(.55,(bp(1.2,.5),.75),(E('Slide_breech',7.5,.1,1,k=10),.5)),**sg)
g('lost',1,lambda i:mix(.32,(bp(.8,.08),.5),(bp(.55,.16),.5,.12)),**sg)
g('lock',1,lambda i:mix(.16,(bp(.8,.08),.75),(E('Slide_breech',7.5,.1,1,k=14),.5)),**sg)
swp=lambda d,a,b:Z('EKG_monitor',10,10,d,((0,a),(d,b)),hi=3200,e=((0,0),(.02,1),(d-.03,1),(d,0)))
g('warnTone',1,lambda i:mix(.24,(mix(.24,(prf(140,.22,.8),.8),(bp(.45,.22,2400),.8)),1)),rt=.35,wet=.04,dark=3400,k=.2)
g('overheat',1,lambda i:mix(1.2,(swp(.55,.42,.95),1),(swp(.55,.42,.95),1,.6)),rt=.35,wet=.04,dark=3400,k=.2)
g('scan',1,lambda i:raw_mix(1.9,(Z('hum_CHS',10,20,1.8,((0,2.6),(1.5,1.1)),e=((0,0),(.03,.8),(1.1,.25),(1.8,0))),.6),(S('a:switch_01'),.5),(S('l:alarm_02',.3,d=.1,a=.004),.35,.03)),.6,.08,3600)
# ---- things that never stop: a little longer than the loop, the game cross-fades the ends
lo('L_thr',7,lambda d:Z('G10-06',20,18,d,1));lo('L_whine',5,lambda d:Z('whine_from_turb',3,18,d,1));lo('L_air',8,lambda d:mix(d,(Z('R21-38',8,20,d,1),.5),(Z('R27-28',5,50,d,1),.9)))
lo('L_rain',7,lambda d:mix(d,(Z('Rain_on_a_flat',5,18,d,1.1),.9),(H('l:rain',d,1,lo=300),.5)))
lo('L_drive',4,lambda d:Z('garage_door',15.2,5.6,d,.7,90,3000));lo('L_edge',5,lambda d:raw_mix(d,(Z('hum_CHS',10,20,d,.62),.55),(Z('sparks_and_hum',17,12,d,.85),.7)))
def tn(d):x=Z('EKG_monitor',10,10,d,1.2);return x
lo('L_tone',2,tn)
def loud(x):
    h=K.hp(x,90);n=SR//20;f=h[:max(1,len(h)//n)*n];f=np.pad(f,(0,max(0,n-len(f)))).reshape(-1,n);r=np.sort(np.sqrt((f**2).mean(1)))[::-1];return np.sqrt((r[:max(1,min(4,len(r)))]**2).mean())
def seed(n,i):
    r=np.random.default_rng(sum(map(ord,n))*7+i);globals()['rng']=r
    for m in(M9,N7,M6,lib):m.rng=r
if __name__=='__main__':
    a,b=map(int,GA[0].split('/')) if '/' in GA[0] else (0,0);os.makedirs('game',exist_ok=True);L={}
    for q,(n,t,f,rt,wet,dark,p,k,end,of) in enumerate(R0):
        if b and q%b!=a or not b and n not in GA:continue
        try:
            now=np.fromfile(f'/tmp/now/{of}.f32',np.float32).astype(float);goal=loud(now)*.85
            for i in range(t):
                seed(n,i);x=f(i);x=punch(x,p) if p else x
                y=K.glue(K.room(x,np.random.default_rng(3),rt,wet,dark),k).mean(1)
                e=abs(y);s=max(0,np.argmax(e>.03*e.max())-30);y=y[s:]
                m=np.maximum.accumulate(abs(y[::-1]))[::-1];z=np.argmax(m<.004*m.max()) or len(y);y=K.tail(y[:z],min(.15,len(y)/SR*.3));y[:20]*=np.linspace(0,1,20)
                l=loud(y)
                if n[:4]=='boot':   # the four steps keep the balance they had in the chosen start-up
                    B=loud(x);globals()['BOOT']=json.load(open('game/boot.json')) if os.path.exists('game/boot.json') else B;goal=loud(np.fromfile('/tmp/now/boot1.f32',np.float32).astype(float))*.85*B/BOOT
                    if n=='boot1':json.dump(B,open('game/boot.json','w'))
                h=min(1.9/abs(y).max(),goal/l);y=y*h;c=abs(y);y=np.where(c<.6,y,np.sign(y)*(.6+.36*np.tanh((c-.6)/.36)))
                gain=min(1.5,goal/loud(y));sf.write(f'game/{n}.{i}.wav',y,SR);L[f'{n}.{i}']=[round(len(y)/SR,2),round(float(gain),2),round(loud(y)*gain/goal,2)]
        except Exception as ex:print('ERR',n,type(ex).__name__,ex)
    for q,(n,d,f) in enumerate(RL):
        if b and q%b!=a or not b and n not in GA:continue
        try:
            seed(n,0);y=f(d+1);y=y[:int((d+.6)*SR)];y=y/np.sqrt((y**2).mean())*.2;c=abs(y);y=np.where(c<.6,y,np.sign(y)*(.6+.36*np.tanh((c-.6)/.36)));sf.write(f'game/{n}.0.wav',y,SR);L[f'{n}.0']=[d,1,1]
        except Exception as ex:print('ERR',n,type(ex).__name__,ex)
    json.dump(L,open(f'game/L{GA[0].replace("/","_")}.json','w'));open(f'game/used{GA[0].replace("/","_")}.txt','w').write('\n'.join(sorted(used)))
    print(L)
