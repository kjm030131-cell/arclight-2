import city,json,pickle,numpy as np,concurrent.futures as cf
from cset import cells
city.S=cells(); city.XS=np.array(sorted(city.S)); print(len(city.S),flush=True)
def go(l):
    for t in range(4):
        try: return city.rjob(l)
        except Exception as e: err=e
    print('FAIL',err,flush=True); return []
if __name__=='__main__':
    R=[l for l in json.load(open('trn.json')) if city.hit(l[5])]; print(len(R),flush=True)
    with cf.ProcessPoolExecutor(5) as e: r=sum(e.map(go,R),[])
    pickle.dump(r,open('ft/roads.pkl','wb')); print('roads',len(r))
