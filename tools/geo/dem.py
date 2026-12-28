# real elevation, terrarium z11 tiles (~61 m), 12 threads
import urllib.request, os, concurrent.futures as cf, math
Z=11; os.makedirs('dem',exist_ok=True)
tx=lambda lon:int((lon+180)/360*2**Z); ty=lambda lat:int((1-math.asinh(math.tan(math.radians(lat)))/math.pi)/2*2**Z)
X0,X1,Y0,Y1=tx(125.9),tx(129.65),ty(38.75),ty(33.05); print(X0,X1,Y0,Y1,(X1-X0+1)*(Y1-Y0+1))
def g(a):
    x,y=a; p=f'dem/{x}_{y}.png'
    if not os.path.exists(p):
        for t in range(6):
            try: d=urllib.request.urlopen(f'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{Z}/{x}/{y}.png',timeout=60).read(); open(p,'wb').write(d); break
            except Exception: __import__('time').sleep(1+t)
with cf.ThreadPoolExecutor(24) as e: list(e.map(g,[(x,y) for x in range(X0,X1+1) for y in range(Y0,Y1+1)]))
