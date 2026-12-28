# sharp imagery (about 7.7 m per pixel) for the busiest z11 squares
import numpy as np,glob,os,collections,concurrent.futures as cf,json
import mos3 as mos
a=np.concatenate([np.load(f) for f in glob.glob('bld/*.npy')]); tx=((a[:,0]+180)/360*2048).astype(int); ty=((1-np.log(np.tan(np.radians(a[:,1]))+1/np.cos(np.radians(a[:,1])))/np.pi)/2*2048).astype(int)
c=collections.Counter(zip(tx.tolist(),ty.tolist())); T=[t for t,n in c.most_common(46)]
def z(lon,lat): import math; return int((lon+180)/360*2048),int((1-math.asinh(math.tan(math.radians(lat)))/math.pi)/2*2048)
for p in [(126.49,33.51),(126.53,33.37),(126.56,33.25),(126.94,33.46),(128.46,38.12),(128.59,38.2),(129.22,35.84),(126.45,37.46),(127.73,37.88),(128.9,37.76),(127.73,35.33),(127.74,34.75),(126.62,37.41),(126.83,36.95),(127.85,34.85),(129.36,36.03),(130.83,37.5),(130.92,37.5),(131.867,37.24),(131.84,37.24)]:
    if z(*p) not in T: T.append(z(*p))
if __name__=='__main__':
    os.makedirs('det',exist_ok=True); T=sorted(set(T));json.dump(T,open('det.json','w')); print(len(T))
    with cf.ProcessPoolExecutor(8) as e: list(e.map(mos.tile11,T))
