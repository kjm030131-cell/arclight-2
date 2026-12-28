import mos3,json,os,sys,concurrent.futures as cf
k=int(sys.argv[1])
os.makedirs('img',exist_ok=True)
A=[('z10',(r[0],r[1])) for r in json.load(open('tiles.json'))]+[('z11',tuple(t)) for t in json.load(open('det.json'))]
def f(a): (mos3.tile if a[0]=='z10' else mos3.tile11)(a[1])
if __name__=='__main__':
    with cf.ProcessPoolExecutor(16) as e: list(e.map(f,A))
