# real walking and running (CMU Motion Capture Database, mocap.cs.cmu.edu, free to use) -> one clean cycle fitted to the hero's bones. Run with Blender's Python: bake.py out.js
import bpy,sys,json,math,numpy as np
from mathutils import Vector
TH,SN,HIP=2.743,4.303,1.173;ANK=1.077;N=32
def load(f):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_anim.bvh(filepath=f,axis_forward='-Z',axis_up='Y',use_fps_scale=False,update_scene_fps=True,update_scene_duration=True)
    o=bpy.context.object;s=bpy.context.scene;J=['Hips','LeftUpLeg','LeftLeg','LeftFoot','LeftToeBase','RightUpLeg','RightLeg','RightFoot','RightToeBase','Spine1','Neck1','LeftArm','LeftForeArm','LeftHand','RightArm','RightForeArm','RightHand'];P={j:[] for j in J}
    for fr in range(2,s.frame_end+1):
        s.frame_set(fr)
        for j in J:P[j].append((o.matrix_world@o.pose.bones[j].head)[:])
    return {j:np.array(v) for j,v in P.items()}   # blender: z up
def smooth(a,w=5):
    k=np.hanning(w+2)[1:-1];k/=k.sum();p=np.pad(a,((w//2,w//2),(0,0)),'edge');return np.stack([np.convolve(p[:,i],k,'valid') for i in range(a.shape[1])],1)
def cycle(f):
    P={j:smooth(v) for j,v in load(f).items()};H=P['Hips'];d=H[-1]-H[0];d[2]=0;d/=np.linalg.norm(d);R=np.array([d[1],-d[0],0]);U=np.array([0,0,1.])   # d forward, R right, U up
    L=lambda v:np.stack([v@R,v@U,v@d],-1)       # right, up, forward
    Q={j:L(v) for j,v in P.items()};out=[]
    for s,o in(('Left','Right'),('Right','Left')):
        z=Q[s+'Foot'][:,2]-Q['Hips'][:,2];pk=[i for i in range(12,len(z)-12) if z[i]==z[i-12:i+13].max() and z[i]>.5*z.max()]
        for a,b in zip(pk,pk[1:]):
            if not 60<b-a<200 and not('run' in f): pass
            t=np.linspace(a,b,N,endpoint=False);g=lambda v:np.stack([np.interp(t,np.arange(len(v)),v[:,i]) for i in range(3)],1);m=1 if s=='Right' else -1   # mirrored so that every cycle is a right leg landing at 0
            M=lambda v:g(v)*np.array([m,1,1]);V=lambda a1,b1:M(Q[b1])-M(Q[a1]);u=lambda v:v/np.linalg.norm(v,axis=1,keepdims=True)
            out.append(dict(T=(b-a)/120,th=u(V(s+'UpLeg',s+'Leg')),sn=u(V(s+'Leg',s+'Foot')),ft=u(V(s+'Foot',s+'ToeBase')),pv=u(V(o+'UpLeg',s+'UpLeg')),sh=u(V(o+'Arm',s+'Arm')),sp=u(V('Hips','Neck1')),ua=u(V(s+'Arm',s+'ForeArm')),fa=u(V(s+'ForeArm',s+'Hand')),hip=M(Q['Hips'])-np.linspace(0,1,N,endpoint=False)[:,None]*0))
    return out
def mean(fs):
    C=[c for f in fs for c in cycle(f)];T=np.median([c['T'] for c in C]);C=[c for c in C if abs(c['T']-T)<.12*T];r={k:np.mean([c[k] for c in C],0) for k in C[0] if k not in('T','hip')}
    for k in r:r[k]/=np.linalg.norm(r[k],axis=1,keepdims=True)
    print(fs,len(C),'cycles, period',round(T,2));return r
def fit(r):
    # sagittal angles in degrees, forward positive
    A=lambda v:np.degrees(np.arctan2(v[:,2],-v[:,1]));th=A(r['th']);sn=A(r['sn']);f=np.degrees(np.arctan2(r['ft'][:,1],r['ft'][:,2]));flat=np.median(np.sort(f)[N//4:N//2+N//8]);toe=f-flat
    return th,sn,toe
res={}
for n,fs in(('walk',['07_01.bvh','07_12.bvh','08_01.bvh','35_01.bvh']),('run',['09_01.bvh','16_35.bvh'])):
    r=mean(fs);th,sn,toe=fit(r);print(n,'hip',th.round()[::2],'\n knee',(th-sn).round()[::2],'\n toe',toe.round()[::2])
    y=lambda v,a,b:np.degrees(np.arctan2(v[:,a],v[:,b]))
    res[n]=dict(th=th,sn=sn,toe=toe,pyaw=y(r['pv'],2,0),prol=y(r['pv'],1,0),syaw=y(r['sh'],2,0),srol=y(r['sh'],1,0),lean=y(r['sp'],2,1),ua=np.degrees(np.arctan2(r['ua'][:,2],-r['ua'][:,1])),fa=np.degrees(np.arctan2(r['fa'][:,2],-r['fa'][:,1])))
    for k in('pyaw','prol','syaw','srol','lean','ua','fa'):print(' ',k,res[n][k].round(1)[::4])
json.dump({n:{k:[round(float(x),2) for x in v] for k,v in d.items()} for n,d in res.items()},open('cycles.json','w'))
