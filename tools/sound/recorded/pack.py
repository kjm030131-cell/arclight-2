# the game's sound pack: every clip as its own small mp3, one after another in one file, with a table in front
import glob,json,os,subprocess,struct,sys
from concurrent.futures import ThreadPoolExecutor
OUT=sys.argv[1];L={}
for f in glob.glob('game/L*.json'):
    if 'boot' not in f:L.update(json.load(open(f)))
for f in glob.glob('game/Lboot*.json'):L.update(json.load(open(f)))
os.makedirs('game/mp3',exist_ok=True);N=sorted(k for k in L if not k.startswith('brand.'))
def enc(k):
    o=f'game/mp3/{k}.mp3';subprocess.run(['ffmpeg','-v','error','-y','-i',f'game/{k}.wav','-ac','1','-c:a','libmp3lame','-q:a','3',o],check=True);return open(o,'rb').read()
import numpy as np,soundfile as sf
# game.py matched what is heard above 90 Hz; here the weight below is given half its due too, so a step or a gun is not left thin beside the sounds that stayed
def top(x):n=8820;x=np.pad(x,(0,max(0,n-len(x))));c=np.cumsum(np.r_[0,x*x]);return np.sqrt((c[n:]-c[:-n]).max()/n)
up={}
for k in N:
    n=k.split('.')[0];of={'bmh':'beamH','swing':'brand'}.get(n,n)
    if k[:2]=='L_' or n[:4]=='boot':continue
    f=top(np.fromfile(f'/tmp/now/{of}.f32',np.float32).astype(float))*.9/top(sf.read(f'game/{k}.wav')[0])/L[k][1];m=float(np.clip(f**.65,1,2.2));up[k]=round(m,2);L[k][1]=round(L[k][1]*m,2)
print(up)
B=list(ThreadPoolExecutor(4).map(enc,N));T={};p=0
for k,b in zip(N,B):n,i=k.rsplit('.',1);T.setdefault(n,[]).append([p,len(b),L[k][1],L[k][0]]);p+=len(b)
h=json.dumps(T,separators=(',',':')).encode();h+=b' '*(-len(h)%4);open(OUT+'/snd.bin','wb').write(struct.pack('<4sI',b'ARCS',len(h))+h+b''.join(B))
for n,q in(('calm','calmA'),('fight','fightA'),('boss','bossB'),('space','spaceG')):subprocess.run(['ffmpeg','-v','error','-y','-i',f'mus/out/{q}.wav','-c:a','libmp3lame','-b:a','160k',f'{OUT}/mus-{n}.mp3'],check=True)
print(len(T),'names',len(N),'clips',os.path.getsize(OUT+'/snd.bin'))
