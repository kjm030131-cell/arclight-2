# whole-body clips from real people (CMU Motion Capture Database, mocap.cs.cmu.edu, free to use) -> small tables for our machine. Blender's Python: clips.py survey file.bvh | bake
import bpy,sys,json,base64,numpy as np
J=['Hips','LeftUpLeg','LeftLeg','LeftFoot','LeftToeBase','RightUpLeg','RightLeg','RightFoot','RightToeBase','Neck1','Head','LeftArm','LeftForeArm','LeftHand','RightArm','RightForeArm','RightHand']
def load(f,step=4):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_anim.bvh(filepath='/home/user/mocap/clips/'+f+'.bvh',axis_forward='-Z',axis_up='Y',use_fps_scale=False,update_scene_fps=True,update_scene_duration=True)
    o=bpy.context.object;s=bpy.context.scene;P={j:[] for j in J}
    for fr in range(2,s.frame_end+1,step):
        s.frame_set(fr)
        for j in J:P[j].append((o.matrix_world@o.pose.bones[j].head)[:])
    return {j:np.array(v) for j,v in P.items()} # z up, 30 a second
def sm(a,w=5):
    k=np.hanning(w+2)[1:-1];k/=k.sum();p=np.pad(a,((w//2,w//2),(0,0)),'edge');return np.stack([np.convolve(p[:,i],k,'valid') for i in range(a.shape[1])],1)
def feat(P,h0,follow=False):
    """x right, y up, z back (the machine looks at -z), lengths as shares of the leg or the arm. h0: heading of the frame that is 'ahead'"""
    n=len(P['Hips']);P={j:sm(v) for j,v in P.items()};r=P['RightUpLeg']-P['LeftUpLeg'];hd=np.unwrap(np.arctan2(r[:,1],r[:,0]))
    LG=np.median(np.linalg.norm(P['LeftLeg']-P['LeftUpLeg'],axis=1)+np.linalg.norm(P['LeftFoot']-P['LeftLeg'],axis=1));AL=np.median(np.linalg.norm(P['LeftForeArm']-P['LeftArm'],axis=1)+np.linalg.norm(P['LeftHand']-P['LeftForeArm'],axis=1))
    a=np.array(hd) if follow else np.full(n,h0 if h0 is not None else np.median(hd));c,s=np.cos(a),np.sin(a)
    def L(v):return np.stack([v[:,0]*c+v[:,1]*s,v[:,2],v[:,0]*s-v[:,1]*c],1) # right = heading of hip line; forward is +90 deg => back = -forward
    A=lambda v,i,j:np.arctan2(v[:,i],v[:,j]);O={}
    for q,S in(('L','Left'),('R','Right')):
        O['f'+q]=L(P[S+'Foot']-P[S+'UpLeg'])/LG;t=L(P[S+'ToeBase']-P[S+'Foot']);O['t'+q]=np.arctan2(t[:,1],np.hypot(t[:,0],t[:,2]));O['h'+q]=L(P[S+'Hand']-P[S+'Arm'])/AL
    p=L(P['RightUpLeg']-P['LeftUpLeg']);k=L(P['RightArm']-P['LeftArm']);u=L(P['Neck1']-P['Hips']);O['py']=-A(p,2,0);O['pr']=A(p,1,0);O['cy']=-A(k,2,0);O['cr']=A(k,1,0);O['lx']=np.arctan2(-u[:,2],u[:,1]);O['lz']=np.arctan2(-u[:,0],u[:,1])
    O['H']=P['Hips'][:,2]/LG;O['g']=np.minimum(P['LeftFoot'][:,2],P['RightFoot'][:,2])/LG;O['hd']=hd;O['x']=P['Hips'][:,0]/LG;O['z']=P['Hips'][:,1]/LG;return O
def survey(f):
    P=load(f);O=feat(P,None);n=len(O['H']);h=O['H'];g=O['g'];hd=np.degrees(O['hd']-O['hd'][0]);v=np.hypot(np.gradient(O['x']),np.gradient(O['z']))*30
    print(f,n,'frames');st=max(1,n//40)
    for i in range(0,n,st):print(i,'hip %.2f foot %.2f turn %4d v %.1f lean %3d'%(h[i],g[i],hd[i],v[i],np.degrees(O['lx'][i])))
if __name__=='__main__' and sys.argv[1]=='survey':
    for f in sys.argv[2:]:survey(f)
CH=['fLx','fLy','fLz','fRx','fRy','fRz','tL','tR','hLx','hLy','hLz','hRx','hRy','hRz','py','pr','cy','cr','lx','lz','H','hd']
def bake(f,a,b,n,follow=False,loop=0,rel=True):
    P=load(f);O=feat(P,None,follow);
    if not follow:
        h=np.median(O['hd'][a:b]);O=feat(P,h)
    c=[]
    for k in CH:
        v=O[k[:2]][:,'xyz'.index(k[2])] if k[:2] in('fL','fR','hL','hR') else O[k];v=v.copy()
        if k=='hd':v-=v[a]
        if k in('tL','tR'):v-=np.median(O[k][O['g']<.105]) if (O['g']<.105).any() else np.median(v)
        w=np.interp(np.linspace(a,b,n,endpoint=not loop),np.arange(len(v)),v)
        if loop: # the end melts into the frames before the start
            m=loop;pre=np.interp(np.linspace(a,b,n,endpoint=False)[n-m:]-(b-a),np.arange(len(v)),v);q=np.linspace(0,1,m);q=q*q*(3-2*q);w[n-m:]=w[n-m:]*(1-q)+pre*q
        c.append(w)
    A=np.array(c).T;print(f,A.shape,'foot y',A[:,1].round(2)[::max(1,n//10)],'lean',A[:,18].round(2)[::max(1,n//10)]);return dict(n=n,d=base64.b64encode(np.clip(A*4000,-32767,32767).round().astype('<i2').tobytes()).decode())
if __name__=='__main__' and sys.argv[1]=='bake':
    C=dict(load=bake('13_39',4,20,8),air=bake('13_39',38,57,14),land=bake('13_39',57,86,22),hop=bake('16_01',30,46,12),drop=bake('16_01',46,60,12),turn=bake('69_16',0,38,20,True),stop=bake('16_57',19,46,16),idle=bake('40_10',int(sys.argv[2]),int(sys.argv[3]),int((int(sys.argv[3])-int(sys.argv[2]))/2.5),loop=14),idle2=bake('40_11',int(sys.argv[4]),int(sys.argv[5]),int((int(sys.argv[5])-int(sys.argv[4]))/2.5),loop=14))
    s='// clipdata.js : jumps, landings, turning on the spot and standing about, from real people (CMU Motion Capture Database, mocap.cs.cmu.edu), turned into shares of leg and arm length in Blender by tools/mocap/clips.py\nwindow.CLIPS='+json.dumps(dict(ch=CH,**C),separators=(',',':'))+';';open('/home/user/haetae/js/clipdata.js','w').write(s);print(len(s))
