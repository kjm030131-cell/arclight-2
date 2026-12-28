# fetches exported models: python3 get.py <folder> <expiry> name=task=signature ...
import base64,subprocess,sys
D,E=sys.argv[1:3];ps=[]
for a in sys.argv[3:]:
    n,t,s=a.split('=',2);u=f'https://tripo-data.rg1.data.tripo3d.com/creation/algo/mdl/2251799816413313/{t}/tripo_pbr_model_{t}_meshopt.glb'
    p=base64.b64encode(('{"Statement":[{"Resource":"'+u+'","Condition":{"DateLessThan":{"AWS:EpochTime":'+E+'}}}]}').encode()).decode().replace('+','-').replace('/','~').replace('=','_')
    ps.append((n,subprocess.Popen(['curl','-sSf','-o',f'{D}/{n}.glb',f'{u}?Key-Pair-Id=K1676C64NMVM2J&Policy={p}&Signature={s}'])))
for n,p in ps:print(n,p.wait())
