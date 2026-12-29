import numpy as np,glob
from scipy.io import wavfile
from scipy.signal import spectrogram
from PIL import Image,ImageDraw
rows=[]
ks=['step','land','beam','mg','rail','chg','msl','boot','sabOn','sabSw','sabHit','boom','jet','servo','hit','ui']; im=Image.new('RGB',(4*330+20,len(ks)*118)); D=ImageDraw.Draw(im)
for r,k in enumerate(ks):
    for c,v in enumerate('0ABC'):
        try: sr,x=wavfile.read(f'out/{k}{v}.wav')
        except FileNotFoundError: continue
        m=x.mean(axis=1)/32768; P=np.abs(np.fft.rfft(m))**2; f=np.fft.rfftfreq(len(m),1/sr); tot=P.sum(); lo=P[f<120].sum()/tot; cen=(P*f).sum()/tot; F,t,Sx=spectrogram(m,sr,nperseg=1024,noverlap=700); act=Sx.sum(0)>Sx.sum(0).max()*1e-3; S2=Sx[2:,act]+1e-14; flat=np.median(np.exp(np.log(S2).mean(0))/S2.mean(0)); pk=np.sort(Sx[:,act],axis=0)[-3:].sum(0)/Sx[:,act].sum(0)
        rows.append(f'{k+v:9s} {len(m)/sr:4.1f}s peak {np.abs(x).max()/32768:.2f} low {lo:.2f} centre {cen:5.0f} noisy {flat:.4f} dc {m.mean():+.3f}')
        fi=np.geomspace(30,14000,100); G=np.log10(Sx+1e-12); idx=np.searchsorted(F,fi).clip(0,len(F)-1); A=G[idx][::-1]; A=np.clip((A-A.max()+6)/6,0,1); I=Image.fromarray((A*255).astype(np.uint8)).resize((320,100)); im.paste(Image.merge('RGB',(I,I.point(lambda v:int(v*.75)),I.point(lambda v:255-v if v>200 else v//2))),(c*330+4,r*118+14)); D.text((c*330+6,r*118),k+v,fill=(255,255,255))
im.save('/tmp/spec.png'); print('\n'.join(rows))
