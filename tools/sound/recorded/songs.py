from eng import *
import lib as L
P='Percussion/';BD='VSCO 1 Percussion/drums/bass/';TN='VSCO 1 Percussion/drums/tenor/tenor_lower/';TH_='VSCO 1 Percussion/drums/tenor/tenor_higher/';SN='VSCO 1 Percussion/drums/snare/drum3_marching/';GO='VSCO 1 Percussion/varMetal/Gong/'
TH=[[[0,7,6],[6,12,2],[8,10,6]],[[0,8,6],[6,7,2],[8,3,8]],[[0,5,4],[4,7,4],[8,10,4],[12,14,4]],[[0,12,12]],[[0,7,6],[6,12,2],[8,15,6]],[[0,14,4],[4,12,4],[8,10,8]],[[0,8,6],[6,10,2],[8,7,8]],[[0,2,14]]]   # the game's own theme, degrees above D
CH={'Dm':(2,5,9),'Bb':(10,2,5),'C':(0,4,7),'Gm':(7,10,2),'A':(9,1,4),'F':(5,9,0),'Eb':(3,7,10),'Am':(9,0,4),'Dd':(2,5,8),'Ds':(2,7,9)}
PR=['Dm','Bb','C','Dm','Dm','C','Gm','A']
def near(pcs,prev,lo,hi):   # smallest move to a chord tone
    c=[m for m in range(lo,hi+1) if m%12 in pcs];return min(c,key=lambda m:(abs(m-prev),m))
def bassn(pc,lo=28):return next(m for m in range(lo,lo+12) if m%12==pc)
TI=[None]
def timp(s,m,t,g=1,v=3,rr=None):
    i=min(range(1,6),key=lambda i:abs(TP[i]-m));s.hit(P+f'Timpani/Timpani{i}_Hit_v{v}_rr{rng.integers(1,3)}_Sum.wav',t,g,2**((m-TP[i])/12),.25,.45)
def boom_(s,t,g=1,big=0):
    s.hit(BD+('bdrum3_fff_1.wav' if big else f'bdrum_fff_{rng.integers(1,3)}.wav'),t,g,1,0,.4);s.hit(TN+f'tenor_fff_{rng.integers(1,5)}.wav',t,g*.5,.7,-.2,.4)
def tom(s,t,g=.5,hi=0):s.hit((TH_+f'tenorH_ff_{rng.integers(1,7)}.wav') if hi else TN+f'tenor_ff_{rng.integers(1,4)}.wav',t,g,rng.uniform(.84,.88),.45 if hi else -.4,.35)
def sn(s,t,g=.3,v='f'):s.hit(SN+{'f':'snare3_f_%d','p':'snare3_p_%d','pp':'snare3_pp_%d'}[v]%rng.integers(1,3) +'.wav',t,g,1,.1,.3)
def pads(s,pr,bars_each,lv,parts=('cb','vc','va','vn'),b0=0,a=.5,rel=.9,v=.3,sw=None):
    pv={'vc':50,'vc2':57,'va':62,'va2':65,'vn':72,'vn2':69}
    for i,c in enumerate(pr):
        t=s.at(b0+i*bars_each);d=s.at(bars_each)-.05;pc=CH[c]
        if 'cb' in parts:s.note('cb',bassn(pc[0]),t,d,v,lv*1.0,.2,.35,a,rel,sw=sw)
        if 'vc' in parts:s.note('vc',bassn(pc[0],36),t,d,v,lv*.8,.35,.4,a,rel,sw=sw);pv['vc']=near((pc[2],),pv['vc'],45,57);s.note('vc',pv['vc'],t,d,v,lv*.6,.35,.4,a,rel,sw=sw)
        if 'va' in parts:
            pv['va']=near(pc,pv['va'],56,64);pv['va2']=near([q for q in pc if q!=pv['va']%12],pv['va2'],59,69)
            for q in('va','va2'):s.note('va',pv[q],t,d,v,lv*.55,.1,.45,a,rel,sw=sw)
        if 'vn' in parts:
            pv['vn']=near(pc,pv['vn'],69,79);pv['vn2']=near([q for q in pc if q!=pv['vn']%12],pv['vn2'],64,74)
            for q in('vn','vn2'):s.note('vn',pv[q],t,d,v,lv*.5,-.4,.5,a,rel,sw=sw)
def theme(s,k,b0,root=50,g=.8,v=.7,n=8,pan=-.2,rev=.5,many=1,a=.03,rel=.3,stretch=1,harm7=True):
    for b in range(n):
        for p,d,l in TH[b]:s.note(k,root+d,s.at(b0+b*stretch,p*stretch),l*stretch*s.s16*.97,v,g,pan,rev,a,rel,many)
def roll(s,end,i=2,g=.5):s.swell(P+f'Timpani/Rolls/Timpani{i}_Roll_v3_rr1_Sum.wav',end,g)
# ---------------- A : orchestra
def A_calm():
    s=Song(84,16);p8=['Dm','Dm','Bb','A','Dm','Bb','C','Dm','F','Am','Gm','A','Dm','Bb','C','Dm'];pads(s,p8,1,.5,a=.7,rel=1.5,v=.3)
    for b in range(16):
        pc=CH[p8[b]];r=bassn(pc[0],38);arp=[r,near((pc[2],),r+7,45,62),near((pc[1],),r+15,50,68),near((pc[0],),r+12,50,66),near((pc[2],),r+19,57,74),near((pc[0],),r+12,50,66),near((pc[1],),r+15,50,68),near((pc[2],),r+7,45,62)]
        if b>=2:
            for i,m in enumerate(arp):s.note('hp' if b%8<4 or 1 else 'pn',m,s.at(b,i*2),1.6,.5,.33,-.35,.5,0,.8)
        if b%4==0:s.note('pn',r-12,s.at(b),5,.4,.45,0,.5,0,1.2);timp(s,38,s.at(b),.18,1)
    theme(s,'hn',4,50,.75,.45,8,.1,.6,1,.06,.5);theme(s,'vc',12,50,.55,.5,3,.3,.5,1,.08,.5);s.note('hn',57,s.at(15),2.4,.4,.6,.1,.6,.1,1)
    s.done('calmA',2.8,1,4600,.12)
def A_space():
    s=Song(66,12);p=['Dm','Bb','Gm','Dm','Gm','A'];pads(s,p,2,.5,('cb','vc','va'),a=2,rel=2.5,v=.2)
    for i,(m,n) in enumerate(((81,74),(82,77),(79,74),(81,77),(82,79),(81,76))):
        for q in(m,n):s.note('vnT',q,s.at(i*2),s.at(2)-.1,.2,.28,-.5 if q==m else .4,.7,2.2,2.5)
    for b in range(12):
        pc=CH[p[b//2]]
        for q,o in((0,0),(6,2),(11,1)):
            if (b+q)%5<3:s.note('pn',near((pc[o],),74+5*(o==2),69,86),s.at(b,q),3.5,.4,.3,.4*(-1)**b,.75,0,1.5)
    for b in range(2,10):
        for pp,d,l in TH[b-2]:s.note('vs',62+d,s.at(b,pp),l*s.s16,.2,.52,-.1,.65,.12,.6)
    s.swell(P+'susCymb1-cresc-Long_v1.wav',s.at(6),.25);s.hit(GO+'gong_hit_p.wav',s.at(0),.5,.7,0,.6);s.hit(GO+'gong_hit_p_2.wav',s.at(6),.45,.7,0,.6)
    s.done('spaceA',3.8,1.25,4200,.11)
AC=[1,0,.55,.75,0,.85,.55,0,1,0,.55,.75,0,.85,.65,.55]
def ost(s,b,root,v=.9,g=.55,ks=('vcS','cbS'),pat=AC,up=True):
    for i,a in enumerate(pat):
        if a:
            m=root+(12 if i==13 and up else 7 if i==15 and up else 0)
            if 'vcS' in ks:s.note('vcS',m+(12 if m<36 else 0),s.at(b,i),.28,v*a,g,.35,.22)
            if 'cbS' in ks:s.note('cbS',m if m>=28 else m+12,s.at(b,i),.3,v*a,g*.9,.15,.22)
def A_fight():
    s=Song(138,32)
    for b in range(32):
        c=PR[b%8];pc=CH[c];r=bassn(pc[0],28);full=b>=8;big=b>=16
        ost(s,b,r)
        tri=[near((q,),x,55,70) for q,x in zip((pc[0],pc[1],pc[2],pc[0]),(57,60,64,67))]
        if full:
            for i in range(0,16,2):s.note('vaS',tri[[0,2,1,3,2,1,3,2][i//2]],s.at(b,i),.22,.8 if i%4 else 1,.42,.05,.3)
        if big:
            hi=[near((q,),x,69,86) for q,x in zip((pc[0],pc[1],pc[2],pc[0]),(74,77,81,86))]
            for i in range(16):s.note('vnS',hi[[0,1,2,1,3,2,1,2][i%8]],s.at(b,i),.13,.95 if i%4==0 else .55,.33,-.45,.35)
        boom_(s,s.at(b),.95 if b%4==0 else .7,b%8==0);tom(s,s.at(b,10),.6);tom(s,s.at(b,6),.35,1)
        if full:sn(s,s.at(b,4),.4);sn(s,s.at(b,12),.45);[sn(s,s.at(b,q),.16,'p') for q in(7,10,14,15)]
        for q in(3,11,14):tom(s,s.at(b,q),.28,q==11)
        if b%4==3:
            for q in range(8,16):tom(s,s.at(b,q),.25+.04*q,q%2);sn(s,s.at(b,q),.03*q,'p')
        timp(s,38 if pc[0] in(2,10,5) else 45,s.at(b),.5)
        if b%8 in(0,3,6) or big:
            for k,m,pn,mn in(('tbS',r+12,-.35,2),('tbS',r+19,-.5,1),('tuS',r+12 if r<34 else r,.3,1),('hnS',near((pc[1],),57,53,64),.4,2)):
                for q in(0,)+((6,) if big and b%2 else ()):s.note(k,m,s.at(b,q),.4,.95,.5,pn,.4,0,.12,mn)
    theme(s,'hn',8,50,.95,.95,8,.15,.5,3,.02,.25);theme(s,'hn',16,50,.8,.95,8,.2,.5,2);theme(s,'tp',16,62,.55,.9,8,-.25,.5,2)
    theme(s,'hn',24,50,.95,.99,8,.15,.5,3);theme(s,'tb',24,50,.7,.95,8,-.35,.45,2);theme(s,'vn',24,74,.6,.9,8,-.45,.5,2,.03)
    pads(s,PR*3,1,.34,('vc','va'),8,.05,.25,.8)
    for b in(8,16,24,32):s.swell(P+'susCymb1-cresc-Median_v1.wav',s.at(b),.45);roll(s,s.at(b),2,.35)
    for b in(16,24):s.hit(P+'cymbal-crash1_ff_rr1.wav',s.at(b),.5,1,.3,.4)
    t=s.at(32);boom_(s,t,1.1,1);[s.note(k,m,t,.5,.99,.7,0,.5,0,.2,2) for k,m in(('tbS',50),('tuS',38),('hnS',57),('vcS',38),('cbS',38),('vnS',74))];timp(s,38,t,.8);s.hit(GO+'gong_hit_f.wav',t,.4,.9)
    s.done('fightA',1.9,.8,7000,.17,5)
def A_boss():
    s=Song(146,32);p=['Dm','Eb','Dd','Bb','Dm','Eb','Gm','A']*2+['Dm','Dm','Bb','Bb','C','C','Dm','A']+PR
    for b in range(32):
        pc=CH[p[b]];r=bassn(pc[0],28);big=b>=16
        ost(s,b,r,1,.6,pat=[1,.6,0,.9,.6,0,.9,0,1,.6,0,.9,.6,0,.8,.9],up=False)
        boom_(s,s.at(b),1,b%4==0);boom_(s,s.at(b,6),.6);boom_(s,s.at(b,11),.7)
        for q in(3,9,13,14):tom(s,s.at(b,q),.38,q%2)
        if b%2:[tom(s,s.at(b,q),.4,q%2) for q in(12,13,14,15)]
        timp(s,38,s.at(b),.6);timp(s,39 if b%4==1 else 45,s.at(b,11),.4)
        if b>=8:
            for i in range(0,16,1 if big else 2):s.note('vnS',near((pc[[0,1,2,1][i//2%4]],),74+(i%4),69,84),s.at(b,i),.12,.95 if i%4==0 else .6,.32,-.45,.35);sn(s,s.at(b,i),.28 if i in(4,12) else .07,'f' if i in(4,12) else 'p')
            for i in range(0,16,3):s.note('vaS',near((pc[0],pc[1]),62+i%2*3,56,70),s.at(b,i),.2,.95,.45,.1,.3)
        # low brass: one long held chord that grows, then a short stab
        d=s.s16*10
        for k,m,pn,mn in(('tb',r+12,-.35,2),('tu',r if r>=29 else r+12,.3,1),('tb',near((pc[2],),55,50,62),-.5,1)):
            if b%2==0 or big:s.note(k,m,s.at(b),d,.9,.55,pn,.45,.02,.2,mn,sw=(.45,1))
        for q in(11,14):s.note('tbS',r+12,s.at(b,q),.25,.99,.5,-.3,.4,0,.1,2);s.note('tuS',r+12,s.at(b,q),.25,.9,.45,.3,.4)
    # the theme at half speed, heavy
    for b in range(4):
        for pp,dg,l in TH[b]:
            for k,o,g,mn in(('hn',50,.95,3),('tp',62,.6,2)):s.note(k,o+dg,s.at(16+b*2,pp*2),l*2*s.s16,.99,g,.15 if k=='hn' else -.2,.5,.02,.3,mn)
    theme(s,'hn',24,50,1,.99,8,.15,.5,3);theme(s,'tp',24,62,.65,.95,8,-.25,.5,2);theme(s,'tb',24,38,.7,.95,8,-.4,.4,2)
    for m,q in((74,-.5),(75,.5)):s.note('vnT',m,s.at(4),s.at(4),.9,.4,q,.5,.05,.3,1,(.15,1))
    for b in(8,16,24,32):s.swell(P+'susCymb1-cresc-Short_v1.wav',s.at(b),.5);roll(s,s.at(b),1,.4);s.hit(GO+('gong_hit_ff.wav' if b!=32 else 'gong_hit_fff.wav'),s.at(b),.55,.85,.2,.5)
    s.hit(GO+'gong_hit_ff.wav',0,.6,.8);t=s.at(32);boom_(s,t,1.2,1);[s.note(k,m,t,.6,.99,.8,0,.5,0,.25,2) for k,m in(('tbS',38),('tbS',50),('tuS',38),('hnS',50),('vcS',38),('cbS',38),('vnS',74))]
    s.done('bossA',2.1,.85,6800,.18,5)
# ---------------- B : steel, engines and low strings
m2=lambda x:(lambda y:y/(np.sqrt(np.sort((y[:len(y)//2205*2205]**2).mean(1).reshape(-1,2205).mean(1))[::-1][:3].mean())+1e-6)*.13)(np.repeat(x[:,None],2,1).astype(np.float32))
K0=None
def kit():
    global K0
    if K0 is None:
        E,Z=L.E,L.Z;K0=dict(k=m2(E('Tikka/W_29P',.6,.5,.75,hi=420,k=7)),K=m2(E('Tikka/W_29P',.6,1.2,.55,hi=320,k=2.5)),st=m2(E('R19-29',4.2,.3,.8,k=5)),ST=m2(E('R19-29',.4,1.1,.55,k=3)),an=m2(E('R19-29',2,.9,.7,k=4)),ck=m2(E('Moving_large_metal',.2,.3,1.2,k=10)),hi=m2(E('dioxide_fire_extinguisher_CS',5.1,.3,1.3,lo=1500,k=14)),HI=m2(E('dioxide_fire_extinguisher_CS',1.9,1.2,.8,k=3,a=.05)),gi=m2(E('GIRDERS',34.6,2.2,.55,a=.2)),gj=m2(E('GIRDERS',30.3,1.4,.6,a=.1)),pl=m2(E('R16-34',1.8,.8,.5,k=4)),bl=m2(E('Large_explosion_with',.1,2.5,.6,hi=1600)),
            eng=Z('generator_starting',40,40,62,1),hum=Z('hum_CHS',10,20,62,1),tb=Z('whine_from_turb',3,18,62,.5),win=Z('R27-28',5,50,62,.7),ar=Z('sparks_and_hum',17,12,62,.6))
    return K0
def bed(s,x,g,pts,lo=0,hi=0,rev=.2):
    n=min(s.n,len(x));t=np.arange(n)/SR;y=L.F(x[:n],lo,hi);y=y/(np.sqrt((y**2).mean())+1e-9)*.1*np.interp(t,*zip(*pts))*g;s.put(np.stack([y,np.roll(y,700)],1).astype(np.float32),0,1,0,rev)
def B_calm():
    k=kit();s=Song(84,16);D=s.at(16);bed(s,k['hum'],.35,((0,0),(4,1),(D,1),(D+3,0)),0,400);bed(s,k['win'],.25,((0,0),(5,.7),(D*.5,1),(D,.5),(D+3,0)),200,2600)
    for b in range(0,16,4):
        r=[38,38,34,33][b//4];s.note('cb',r if r>=28 else r+12,s.at(b),s.at(4)-.2,.2,.7,.1,.45,1.6,2);s.note('vc',r+7 if r+7>=36 else r+19,s.at(b),s.at(4)-.2,.2,.4,.4,.5,2.5,2);s.note('pn',r-12 if r-12>=21 else r,s.at(b),6,.9,.5,0,.6,0,2)
    for b in range(16):
        s.hit(k['k'],s.at(b),.45,1,0,.3);s.hit(k['k'],s.at(b,3),.25,1,0,.3)
        if b>=4:s.hit(k['ck'],s.at(b,8),.22,.8,.4,.55);s.hit(k['hi'],s.at(b,12),.07,1,-.4,.5)
        if b%4==2:s.hit(k['gi' if b%8==2 else 'gj'],s.at(b,6),.3,1,-.5+b/16,.8)
    for b,q,m,d in((4,0,57,8),(4,10,58,4),(5,0,57,10),(6,4,53,10),(8,0,62,10),(8,12,60,3),(9,0,58,12),(10,4,57,10),(12,0,57,8),(12,10,58,4),(13,0,60,6),(13,8,61,14)):s.note('vc',m,s.at(b,q),d*s.s16,.4,.62,.2,.6,.12,.7)
    for b in(3,7,11,15):s.note('pn',74 if b%8==3 else 75,s.at(b,8),3,.4,.25,-.4,.8,0,1.5)
    s.done('calmB',2.8,1,3800,.12)
def B_space():
    k=kit();s=Song(66,12);D=s.at(12);bed(s,k['ar'],.3,((0,0),(6,1),(D*.6,.5),(D,1),(D+3,0)),0,900,.5);bed(s,k['tb'],.14,((0,0),(8,1),(D,.7),(D+3,0)),300,3000,.5)
    for i,(a,b_) in enumerate(((38,45),(34,46),(36,43),(38,44))):
        s.note('cb',a,s.at(i*3),s.at(3)-.1,.2,.75,0,.5,2,2.5);s.note('vc',b_,s.at(i*3),s.at(3)-.1,.2,.45,.4,.6,2.5,2.5)
        for m,p_ in((74,-.6),(75,.6)) if i%2 else ((69,-.6),(74,.6)):s.note('vnT',m,s.at(i*3),s.at(3)-.1,.2,.26,p_,.8,3,3)
        s.hit(GO+f'gong_scrape_{i%3+1}.wav',s.at(i*3,20),.28,.7,.5*(-1)**i,.8);s.hit(P+f'susCymb1-bow-{i+1}.wav',s.at(i*3,34),.22,.6,-.5*(-1)**i,.9);s.hit(k['K'],s.at(i*3),.45,.8,0,.8);s.note('pn',26,s.at(i*3),7,.9,.4,0,.7,0,3)
    for b,q,m in((1,8,74),(2,4,69),(4,8,77),(5,4,70),(7,8,76),(8,4,72),(10,8,74),(11,0,68)):s.note('pn',m,s.at(b,q),3.5,.4,.32,.3*(-1)**b,.9,0,2)
    s.done('spaceB',4.4,1.4,3600,.11)
def B_fight():
    k=kit();s=Song(138,32);D=s.at(32);bed(s,k['eng'],.3,((0,.4),(D*.5,1),(D,1),(D+1,0)),0,700)
    ro=[38,38,39,38,38,38,36,37]
    for b in range(32):
        r=ro[b%8];full=b>=8;big=b>=16 and not 20<=b<24;acc=[1,0,0,.8,0,0,.8,0,.9,0,.7,0,1,0,.7,.7]
        for i,a in enumerate(acc):
            if a and not(20<=b<22):s.note('cbS',r if i!=12 else r+1,s.at(b,i),.22,a,.6,.1,.16);s.note('vcS',r,s.at(b,i),.2,a,.55,.3,.16)
        for q in((0,6,10) if b%2==0 else (0,3,10)):s.hit(k['k'],s.at(b,q),1,1,0,.14);s.hit(BD+'bdrum_muted_fff_1.wav',s.at(b,q),.55,1,0,.16)
        if full:s.hit(k['st'],s.at(b,4),.75,1,.1,.3);s.hit(SN+'snare3_rimshot_ff_1.wav',s.at(b,4),.3,.8,.1,.3);s.hit(k['st'],s.at(b,12),.8,.94,.1,.3);s.hit(SN+'snare3_rimshot_ff_1.wav',s.at(b,12),.32,.8,.1,.3)
        for i in range(0,16,1 if big else 2):s.hit(k['hi' if i%4==2 else 'ck'],s.at(b,i),(.14 if i%4==2 else .1)*(1 if i%2==0 else .6),1.3 if i%4!=2 else 1,.5*(-1)**i,.12)
        if b%4==0:s.hit(k['ST'],s.at(b),.8,1,-.2,.4)
        if b%8==7:[s.hit(k['an'],s.at(b,q),.3+.03*q,.8+.03*(q-8),-.3+q*.04,.3) for q in range(8,16,2)]
        if full and b%2==0:
            for m,pn in((r,-.35),(r+6,-.55),(r+12,.3)):s.note('tbS',m if m>=34 else m+12,s.at(b,6),.3,.99,.55,pn,.3,0,.08,2)
        if big:
            for m,pn in((r,-.3),(r+7,.3)):s.note('tb',m if m>=34 else m+12,s.at(b),s.at(1)*.55,.95,.5,pn,.3,.01,.1,2,(.5,1))
            s.note('vnT',74 if b%4<2 else 75,s.at(b),s.at(1),.9,.22,-.5,.5,.1,.1)
    for b0 in(8,24):
        for b,q,m,d in((0,0,50,6),(0,6,51,10),(2,0,53,6),(2,6,51,4),(2,10,50,6),(4,0,50,6),(4,6,56,10),(6,0,55,8),(6,8,54,8)):s.note('hn',m,s.at(b0+b,q),d*s.s16,.99,.85,.2,.45,.02,.2,3)
    for b in(20,21,22,23):s.note('cb',38,s.at(b),s.at(1),.9,.6,0,.4,.02,.1);s.hit(k['gj'],s.at(20,8),.15,1,.3,.7)
    for b in(8,16,24,32):s.swell(P+'susCymb1-cresc-Short_v1.wav',s.at(b),.35);s.hit(k['bl'],s.at(b),.6,1,0,.4);s.hit(k['HI'],s.at(b,2),.14,1,-.5,.4)
    s.hit(k['K'],D,1.1,.9,0,.6);s.hit(k['ST'],D,.9,.8,0,.6);s.note('cbS',38,D,.6,.99,.9,0,.4);s.note('tbS',38,D,.5,.99,.8,0,.5,0,.2,2)
    s.done('fightB',1.4,.7,6200,.17,4)
def B_boss():
    k=kit();s=Song(146,32);D=s.at(32);bed(s,k['eng'],.35,((0,.5),(D*.5,1),(D,1),(D+1,0)),0,500);bed(s,k['ar'],.18,((0,1),(D*.25,.5),(D,1),(D+1,0)),200,4000)
    for b in range(32):   # counted in half time: one huge blow, then the gap
        r=[26,26,27,26,26,26,32,31][b//2%8]+12;big=b>=16
        if b%2==0:
            s.hit(k['K'],s.at(b),1.2,.85,0,.45);s.hit(k['ST'],s.at(b),.8,.75,-.2,.5);s.hit(BD+'bdrum3_fff_1.wav',s.at(b),.8,.85,0,.4)
            for k_,m,pn,mn in(('tu',r,.3,1),('tb',r,-.35,2),('tb',r+1,-.55,1),('hn',r+13,.5,2)):s.note(k_,m,s.at(b),s.s16*(20 if not big else 26),.99,.6,pn,.5,.01,.35,mn,(1,.55))
        else:
            s.hit(k['st'],s.at(b),1,.7,.1,.55);s.hit(k['pl'],s.at(b),.55,.8,0,.5);s.hit(SN+'snare3_rimshot_ff_1.wav',s.at(b),.4,.6,.1,.6);s.hit(k['k'],s.at(b,6),.8,1,0,.2);s.hit(k['k'],s.at(b,10),.9,1,0,.2)
        if b>=4:
            for i,a in enumerate([1,0,.6,.6,.9,0,.6,0]*2):
                if a:s.note('cbS',r if r<50 else r-12,s.at(b,i),.2,a,.5,.1,.15);s.note('vcS',r+(1 if i==12 else 0),s.at(b,i),.18,a,.5,.35,.15)
        if b>=8:
            for i in range(0,16,2):s.hit(k['ck'],s.at(b,i),.13 if i%4 else .2,1.1,.5*(-1)**(i//2),.15)
        if big:
            for i in range(16):s.note('vaS',[62,63,62,68][i%4],s.at(b,i),.12,.9 if i%4==0 else .55,.3,.15,.25);s.note('vnS',[74,75,74,80][i%4],s.at(b,i),.12,.9 if i%4==0 else .5,.25,-.45,.3)
        if b%8==7:[s.hit(k['an'],s.at(b,q),.35+.03*q,.7,.3*(-1)**q,.35) for q in(8,10,12,13,14,15)]
    for b0 in(8,16,24):
        for b,q,m,d in((0,0,50,14),(1,0,51,14),(2,0,56,14),(3,0,55,8),(3,8,51,8),(4,0,50,14),(5,0,51,14),(6,0,57,14),(7,0,56,14)):
            s.note('hn',m,s.at(b0+b,q),d*s.s16,.99,.8,.2,.5,.03,.3,3)
            if b0==24:s.note('tp',m+12,s.at(b0+b,q),d*s.s16,.95,.5,-.25,.5,.03,.3,2)
    for b in(8,16,24,32):s.swell(P+'susCymb1-cresc-Median_v1.wav',s.at(b),.4);s.hit(k['bl'],s.at(b),.8,.9,0,.5);s.hit(GO+'gong_hit_ff.wav',s.at(b),.4,.65,.2,.6);s.hit(k['gi'],s.at(b-2),.3,1,-.5,.7)
    s.hit(k['K'],D,1.2,.7,0,.7);s.hit(k['ST'],D,1,.6,0,.7);s.note('tb',38,D,1.5,.99,.8,-.3,.6,.01,.8,2,(1,.3));s.note('tu',38,D,1.5,.99,.8,.3,.6,.01,.8,1,(1,.3))
    s.done('bossB',2,.85,5800,.18,5)
def C_space():   # an empty hall: organ far away, harp, one cello
    s=Song(66,14);p=['Dm','F','C','Gm','Bb','C','Dm']
    for i,c in enumerate(p):
        pc=CH[c];t=s.at(i*2);d=s.at(2)-.1;r=bassn(pc[0],38)
        for m,g in((r-12 if r-12>=36 else r,.5),(near((pc[2],),57,52,63),.34),(near((pc[1],),65,60,71),.3),(near((pc[0],),74,68,79),.22)):s.note('og',m,t,d,.1,g,(m-60)/40,.8,1.6,2.2)
        s.note('cb',bassn(pc[0]),t,d,.2,.5,0,.5,1.5,2)
        for j,q in enumerate((0,3,6,8,11,14,19,24)):s.note('hp',near((pc[(0,2,1,0,2,1,0,2)[j]],),(50,57,65,74,69,77,74,81)[j],45,88),s.at(i*2,q),3,.4,.34,-.3+j*.08,.7,0,1.5)
    for b in range(4,12):
        for pp,d,l in TH[b-4]:s.note('vc',50+d+(0 if b<8 else 12 if d<4 else 0),s.at(b,pp),l*s.s16,.5,.62,.2,.6,.1,.6)
    s.done('spaceC',4,1.3,4200,.11)
def D_space():   # leaving the atmosphere: strings and horns that open slowly
    s=Song(72,16);p=['Dm','Dm','Bb','C','Dm','C','Gm','A','Dm','Bb','C','Dm','Bb','C','Ds','Dm']
    pads(s,p[:4],1,1.1,('cb','vc'),0,1,1.4,.2);pads(s,p[4:8],1,1.1,('cb','vc','va'),4,.8,1.4,.3);pads(s,p[8:],1,.62,('cb','vc','va','vn'),8,.5,1.4,.9)
    for b in range(16):
        pc=CH[p[b]]
        for i in range(0,16,2 if b>=8 else 4):s.note('vnS' if b>=4 else 'hp',near((pc[(i//2)%3],),74+(i//2%4)*2,69,86),s.at(b,i),.3,.5 if b<8 else .6,.45 if b<8 else .2,-.4,.6)
        if b%2==0:timp(s,38,s.at(b),.3 if b<8 else .5,1 if b<8 else 3)
    theme(s,'hn',4,50,1.3,.5,4,.15,.6,2,.06,.5)
    for i,(m,d) in enumerate(((57,8),(62,8),(65,12),(64,4),(67,10),(65,6),(69,16))):pass
    t=0
    for m,d in((69,12),(74,4),(74,10),(72,6),(67,8),(72,8),(69,16),(70,12),(74,4),(76,12),(74,4),(74,16),(74,14)):
        b=8+t/16
        if t<128-1:s.note('hn',m-12,s.at(8,t),d*s.s16,.9,.85,.15,.55,.04,.5,3);s.note('vn',m,s.at(8,t),d*s.s16,.9,.5,-.4,.6,.06,.5,2)
        t+=d
    s.swell(P+'susCymb1-cresc-Long_v1.wav',s.at(8),.45);roll(s,s.at(8),2,.35);s.hit(GO+'gong_hit_mf.wav',s.at(8),.4,.8,0,.6);boom_(s,s.at(8),.6,1);boom_(s,s.at(12),.5,1)
    s.done('spaceD',3.2,1.1,5200,.13,3)
def F_space():   # alone in orbit: flute and harp over very quiet strings
    s=Song(63,14);p=['Dm']*3+PR+['Bb','C','Dm'];pads(s,p,1,.42,('cb','vc','va'),a=1.3,rel=2.2,v=.2)
    for b in range(14):
        pc=CH[p[b]]
        for j,q in enumerate((0,3,6,10) if b%2==0 else (0,4,9)):s.note('hp',near((pc[(0,2,1,0)[j]],),(50,62,69,74)[j],45,84),s.at(b,q),3.2,.4,.34,-.35+j*.12,.7,0,1.6)
    for b in range(3,11):
        for pp,d,l in TH[b-3]:s.note('fl',74+(d if d<11 else d-12),s.at(b,pp),l*s.s16*1.02,.45,.5,.15,.7,.08,.5)
    for b in (11,12):s.note('hn',57 if b==11 else 62,s.at(b),s.at(1),.3,.45,.3,.8,.4,1.5)
    s.hit(GO+'gong_hit_p.wav',s.at(0),.4,.6,0,.7);s.swell(P+'susCymb1-cresc-Long_v1.wav',s.at(10),.2);timp(s,38,s.at(10),.22,1)
    s.done('spaceF',4,1.3,4600,.11)
def G_space():   # enemy on the scope: a slow pulse that never lets go
    s=Song(92,20);p=['Dm','Dm','Bb','Bb','Gm','Gm','A','A']+PR+['Dm']*4;pads(s,p,1,.5,('cb','vc'),a=1.4,rel=1.8,v=.3);pads(s,p[8:],1,.42,('va','vn'),8,a=1.6,rel=1.8,v=.35)
    for b in range(20):
        pc=CH[p[b]];r=bassn(pc[0],26)
        for q,a in((0,1),(3,.6),(6,.8),(10,.55)):s.note('cbP',r,s.at(b,q),.8,.6*a+.2,.9*a,0,.35,0,.5)
        if b>=4:
            for i in range(0,16,2):s.note('vaS',near((pc[(0,1,0,2)[i//2%4]],),62,57,70),s.at(b,i),.2,.5 if i%8==0 else .32,.34,.25,.4)
        if b>=10:
            for i in (0,6,12):s.note('vcS',near((pc[0],),50,45,57),s.at(b,i),.25,.7,.42,.35,.3)
        if b%2==0:boom_(s,s.at(b),.28 if b<8 else .5);timp(s,38 if pc[0] in(2,10) else 33+12 if 0 else 38,s.at(b,0),.25,3)
        if b>=8 and b%2:tom(s,s.at(b,10),.16);tom(s,s.at(b,13),.22)
    for b0,o in((8,0),):
        for b in range(8):
            for pp,d,l in TH[b]:s.note('hn',50+d,s.at(b0+b,pp),l*s.s16*.97,.6,.7,-.2,.55,.04,.5,2)
    for b in(8,16):s.swell(P+'susCymb1-cresc-Long_v1.wav',s.at(b),.3)
    roll(s,s.at(16),2,.3);s.hit(GO+'gong_hit_mf.wav',s.at(16),.35,.75,0,.6)
    s.done('spaceG',3,1,4800,.13)
def M_space():   # after the battle: low brass hymn, one slow drum
    s=Song(58,12);p=['Dm','Dm']+PR+['Bb','Dm'];pads(s,p,1,.5,('cb','vc'),a=1.2,rel=2,v=.3);pads(s,p[6:],1,.45,('va','vn'),6,a=1.4,rel=2,v=.35)
    for b in range(12):
        pc=CH[p[b]]
        for o,(k,lo,hi,c) in enumerate((('tb',48,58,50),('hn',55,66,58))):
            if b>=(2 if o else 0):s.note(k,near((pc[o+1],),c,lo,hi),s.at(b),s.at(1)*.98,.3,.42,(-.3,.3)[o],.6,.35,1.2)
        if b%2==0:timp(s,38,s.at(b),.3,3);boom_(s,s.at(b),.22)
    theme(s,'hn',2,50,.8,.5,8,-.15,.6,2,.06,.6);theme(s,'vn',6,62,.4,.45,4,-.4,.6,2,.1,.6) if 0 else None
    s.hit(GO+'gong_hit_p.wav',s.at(0),.45,.6,0,.7);s.swell(P+'susCymb1-cresc-Long_v1.wav',s.at(6),.3)
    s.done('spaceM',3.8,1.2,4200,.12)
def N_space():   # looking down at the earth: piano alone, strings only at the end
    s=Song(69,14);p=['Dm']*2+PR+['Bb','C','Dm','Dm'];pads(s,p[8:],1,.4,('cb','vc','va','vn'),8,a=1.5,rel=2.4,v=.25)
    for b in range(14):
        pc=CH[p[b]];r=bassn(pc[0],38);s.note('pn',r,s.at(b),4,.35,.5,-.15,.55,0,1.5)
        for q,m in((3,near((pc[2],),57,50,62)),(6,near((pc[1],),65,60,70)),(9,near((pc[0],),62,58,69)),(12,near((pc[2],),69,62,74))):s.note('pn',m,s.at(b,q),3,.3,.34,.1,.6,0,1.5)
    for b in range(2,10):
        for pp,d,l in TH[b-2]:s.note('pn',74+(d if d<13 else d-12),s.at(b,pp),l*s.s16*1.5,.5,.55,.2,.6,0,1.2)
    s.note('vc',50,s.at(12),s.at(2),.3,.5,.3,.6,.8,2)
    s.done('spaceN',3.4,1.3,4800,.11)
TP={}
if __name__=='__main__':
    TP.update(json.load(open('/home/user/snd/mus/tp.json'),object_hook=lambda d:{int(a):b for a,b in d.items()}));globals()[sys.argv[1]]()
