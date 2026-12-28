import numpy as np,json,sys
from PIL import Image,ImageDraw
m=sys.argv[1];a=np.fromfile(f'/tmp/snd_{m}.raw','<i2').reshape(-1,2)/32768;marks=json.load(open(f'/tmp/snd_{m}.json'));x=a.mean(1);n=2048;W=1700;hop=max(256,len(x)//W);fr=np.arange(0,len(x)-n,hop);S=np.abs(np.fft.rfft(np.stack([x[i:i+n]*np.hanning(n) for i in fr]),axis=1))/n*4;db=20*np.log10(S+1e-7)
f=np.geomspace(25,18000,420);idx=(f/44100*n).astype(int);im=np.clip((db[:,idx].T[::-1]+95)/80,0,1);rgb=np.stack([im**.8,im**1.8,im**.5*.55+im**4*.4],2);I=Image.fromarray((rgb*255).clip(0,255).astype('uint8'));C=Image.new('RGB',(I.width,540),(10,12,16));C.paste(I,(0,0));d=ImageDraw.Draw(C)
for q in (50,100,200,500,1000,2000,5000,10000):
    y=420-int(np.log(q/25)/np.log(18000/25)*420);d.line((0,y,I.width,y),fill=(60,70,80));d.text((2,y-11),str(q),fill=(150,170,180))
e=np.array([np.sqrt((a[i:i+hop]**2).mean()) for i in fr]);p=np.array([np.abs(a[i:i+hop]).max() for i in fr])
for k in range(len(fr)): d.line((k,535-p[k]*105,k,535),fill=(60,110,130)); d.line((k,535-e[k]*105,k,535),fill=(140,220,230))
ends=[q[0] for q in marks[1:]]+[len(x)/44100]
for (t,nm),b in zip(marks,ends):
    X=int(t*44100/hop);d.line((X,0,X,540),fill=(255,170,60));q=a[int(t*44100):int(b*44100)];r=20*np.log10(np.sqrt((q**2).mean())+1e-9);d.text((X+3,3),f'{nm} {r:.0f}dB',fill=(255,220,150))
    Q=np.abs(np.fft.rfft(q.mean(1)))**2;ff=np.fft.rfftfreq(len(q),1/44100);T=Q.sum();print(f'{nm:12s} rms {r:6.1f} peak {np.abs(q).max():.2f} low<120 {Q[ff<120].sum()/T:.2f} mid {Q[(ff>=120)&(ff<2000)].sum()/T:.2f} high {Q[ff>=2000].sum()/T:.2f} L-R corr {np.corrcoef(q.T)[0,1]:.2f}')
C.save(f'/tmp/snd_{m}.png')
A=lambda f:20*np.log10(12194**2*f**4/((f**2+20.6**2)*np.sqrt((f**2+107.7**2)*(f**2+737.9**2))*(f**2+12194**2))+1e-12)+2
print('loudness as heard (A-weighted):',' '.join(f"{nm} {10*np.log10((np.abs(np.fft.rfft(a[int(t*44100):int(b*44100)].mean(1)))**2*10**(A(np.fft.rfftfreq(int(b*44100)-int(t*44100),1/44100)+1)/10)).sum()*2/(int(b*44100)-int(t*44100))**2+1e-12):.0f}" for (t,nm),b in zip(marks,ends)))
