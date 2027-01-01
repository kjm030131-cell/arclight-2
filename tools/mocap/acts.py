# acts.py : falls, getting up, kneeling, staggering. Real people (CMU Motion Capture Database, mocap.cs.cmu.edu, free to use) and poses keyed by hand,
# laid on a Blender armature with our machine's own limb lengths, feet and hands solved against the ground, then written as js/actdata.js.
# Blender's Python: acts.py <bvh dir> <out.js> [preview dir]
import bpy,sys,os,json,base64,math,numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from bvh import fk
from mathutils import Matrix,Quaternion,Vector
SRC,OUT=(sys.argv[1:3]+['',''])[:2];PRE=sys.argv[3] if len(sys.argv)>3 else None
HIP=np.array([1.173,-.3,.1]);SH=np.array([2.142,2.48,.151]);TH,SN,UA,FA=2.743,4.303,1.9,2.2;ANK=1.077;LEG=TH+SN;ARM=UA+FA;HEAD=np.array([0,2.862,.151])
# what touches the ground: [part, point, radius], in the part's own space
TOUCH=[('chest',(x,y,z),.25) for x in(-1.5,1.5) for y in(.2,2.6) for z in(-1.35,2.0)]+[('pelvis',(x,-.8,z),.3) for x in(-1.1,1.1) for z in(-.9,.9)]+[('head',(0,.9,-.3),.5),('head',(0,.6,.4),.5)]+[(f'shin{s}',(0,0,-.25),.62) for s in'LR']+[(f'farm{s}',(0,0,.1),.5) for s in'LR']+[(f'hand{s}',(0,0,-.3),.45) for s in'LR']+[(f'foot{s}',(0,-ANK,z),0.) for s in'LR' for z in(-1.45,.95)]+[(f'pad{s}',(0,.1,0),.95) for s in'LR']
PARTS=['pelvis','chest','head','thighL','shinL','footL','thighR','shinR','footR','uarmL','farmL','handL','uarmR','farmR','handR']
nrm=lambda v:v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9)
def frame(up,fwd): # columns x,y,z of a part whose y runs along 'up' and whose front (-z) faces 'fwd'
    y=nrm(up);z=-fwd;x=nrm(np.cross(y,z));z=np.cross(x,y);return np.stack([x,y,z],-1)
def sm(a,w):
    if w<2:return a
    k=np.hanning(w+2)[1:-1];k/=k.sum();p=np.pad(a,((w//2,w-1-w//2),)+((0,0),)*(a.ndim-1),'edge');return np.apply_along_axis(lambda c:np.convolve(c,k,'valid'),0,p)
def orth(R):
    u,_,v=np.linalg.svd(R);return u@v
def limb(A,H,l1,l2,pole): # two bones, both ends given
    d=H-A;L=np.linalg.norm(d,axis=-1,keepdims=True);M=(l1+l2)*.996;H=np.where(L>M,A+d*M/np.maximum(L,1e-6),H);L=np.clip(L,abs(l1-l2)+.06,M);n=nrm(H-A);k=(l1*l1+L*L-l2*l2)/(2*L);h=np.sqrt(np.maximum(0,l1*l1-k*k));p=nrm(pole-n*(pole*n).sum(-1,keepdims=True));return H,A+n*k+p*h
def take(f,a,b,rev=False,w=7):
    """one stretch of a recording, as joint places and turns of the machine, front towards -z, floor at 0"""
    P,Q,dt=fk(os.path.join(SRC,f+'.bvh'),4);S=slice(a,b);P={k:sm(v,w)[S] for k,v in P.items()};Q={k:orth(sm(v,w))[S] for k,v in Q.items()}
    if rev:P={k:v[::-1] for k,v in P.items()};Q={k:v[::-1] for k,v in Q.items()}
    return P,Q,dt
def lay(P,Q,face,keep=1.):
    """face: index of the frame whose hips tell which way is ahead"""
    r=P['RightUpLeg'][face]-P['LeftUpLeg'][face];h=math.atan2(r[2],r[0]) # the machine's right is +x
    c,s=math.cos(h),math.sin(h);H=np.array([[c,0,s],[0,1,0],[-s,0,c]]);Y=np.diag([-1.,1,-1]) # turned so that right is +x; a recorded body faces +z with its left at +x
    V=lambda v:v@H.T;T=lambda q:H@q@Y # part turn: recorded turn, seen from a part that faces -z
    lg=np.median(np.linalg.norm(P['LeftLeg']-P['LeftUpLeg'],axis=1)+np.linalg.norm(P['LeftFoot']-P['LeftLeg'],axis=1));ag=np.median(np.linalg.norm(P['LeftForeArm']-P['LeftArm'],axis=1)+np.linalg.norm(P['LeftHand']-P['LeftForeArm'],axis=1))
    hips=V((P['LeftUpLeg']+P['RightUpLeg'])/2);O={};O['pelvis']=T(Q['Hips']);up=V(P['Neck1']-P['Hips']);ac=V(P['RightArm']-P['LeftArm']);x=nrm(ac);y=nrm(up-x*(up*x).sum(-1,keepdims=True));O['chest']=np.stack([x,y,np.cross(x,y)],-1);O['head']=T(Q['Head'])
    sc=LEG/lg;n=len(hips);hip=hips*sc;gr=min(P['LeftToeBase'][:,1].min(),P['RightToeBase'][:,1].min())*sc;hip[:,1]-=gr;hip[:,1]+=.35;off=hip[:, [0,2]]-hip[0,[0,2]];hip[:,0]=off[:,0];hip[:,2]=off[:,1]
    feet={};hands={};pole={};epole={}
    for q,S in(('L','Left'),('R','Right')):
        feet[q]=V(P[S+'Foot'])*sc-V(P[S+'UpLeg'])*sc;k=V(P[S+'Leg']-(P[S+'UpLeg']+P[S+'Foot'])/2);fw=T(Q[S+'Leg'])@np.array([0,0,-1.]);kn=np.linalg.norm(k,axis=-1,keepdims=True)/lg;pole[q]=nrm(nrm(k)*np.clip(kn*8-.5,0,1)+fw*np.clip(1.5-kn*8,0.05,1));O['foot'+q]=T(Q[S+'Foot'])
        sa=ARM/ag;hands[q]=V(P[S+'Hand']-P[S+'Arm'])*sa;e=V(P[S+'ForeArm']-(P[S+'Arm']+P[S+'Hand'])/2);en=np.linalg.norm(e,axis=-1,keepdims=True)/ag;bk=-(O['chest']@np.array([0,0,-1.]))+np.array([0,-.5,0]);epole[q]=nrm(nrm(e)*np.clip(en*8-.4,0,1)+nrm(bk)*np.clip(1.4-en*8,.05,1))
    fh={q:(V(P[S+'Foot'])[:,1]*sc-gr) for q,S in(('L','Left'),('R','Right'))};hh={q:(V(P[S+'Hand'])[:,1]*sc-gr) for q,S in(('L','Left'),('R','Right'))}
    return dict(n=n,hip=hip,O=O,feet=feet,hands=hands,pole=pole,epole=epole,fh=fh,hh=hh)
SD={'L':-1,'R':1}
def solve(d,rounds=3):
    """places every part; whatever is lowest rests on the floor, and feet and hands that were down in the recording are down here too"""
    n=d['n'];O=d['O'];hip=d['hip'].copy();R={}
    for it in range(rounds):
        R={'pelvis':O['pelvis'],'chest':O['chest'],'head':O['head']};pos={'pelvis':np.zeros((n,3)),'chest':np.zeros((n,3)),'head':O['chest']@HEAD}
        for q in'LR':
            s=SD[q];A=O['pelvis']@(HIP*[s,1,1]);F=A+d['feet'][q]
            want=np.maximum(d['fh'][q],ANK*.9)-hip[:,1];low=np.clip((3.2-d['fh'][q])/1.6,0,1);F[:,1]=F[:,1]*(1-low)+want*low
            F,K=limb(A,F,TH,SN,d['pole'][q]);fw=nrm(d['pole'][q]);R['thigh'+q]=frame(A-K,fw);R['shin'+q]=frame(K-F,fw);R['foot'+q]=O['foot'+q];pos['thigh'+q]=A;pos['shin'+q]=K;pos['foot'+q]=F
            B=O['chest']@(SH*[s,1,1]);W=B+d['hands'][q];want=np.maximum(d['hh'][q],.45)-hip[:,1];low=np.clip((1.9-d['hh'][q])/1.,0,1);W[:,1]=W[:,1]*(1-low)+want*low
            W,E=limb(B,W,UA,FA,d['epole'][q]);fr=-nrm(d['epole'][q]);R['uarm'+q]=frame(B-E,fr);R['farm'+q]=frame(E-W,fr);dr=nrm(W-E);R['hand'+q]=d['hq'][q] if 'hq' in d else np.stack([(lambda z,x:[x,np.cross(z,x),z])(-a,nrm(np.cross(f,-a))) for a,f in zip(dr,fr)]).transpose(0,2,1);pos['uarm'+q]=B;pos['farm'+q]=E;pos['hand'+q]=W;R['pad'+q]=O['chest'];pos['pad'+q]=B
        lo=np.min([ (pos[p]+R[p]@np.array(v))[:,1]-r for p,v,r in TOUCH],0);h=-lo
        if it<rounds-1:hip[:,1]=h
    fl=d.get('air');hip[:,1]=sm(np.maximum(h,hip[:,1]*0+h)[:,None],3)[:,0];return dict(n=n,R=R,pos=pos,hip=hip)
def warp(r,u):
    """time: u is the place in the clip for each new frame"""
    n=r['n'];i=np.clip(np.floor(u).astype(int),0,n-2);f=(u-i)[:,None]
    R={}
    for p in PARTS:
        q=[Matrix(m.tolist()).to_quaternion() for m in r['R'][p]]
        for k in range(1,n):
            if q[k].dot(q[k-1])<0:q[k].negate()
        R[p]=[q[a].slerp(q[a+1],float(b)) for a,b in zip(i,f[:,0])]
    return dict(n=len(u),q=R,hip=r['hip'][i]*(1-f)+r['hip'][i+1]*f)
def rot(x=0,y=0,z=0):
    cx,sx,cy,sy,cz,sz=math.cos(x),math.sin(x),math.cos(y),math.sin(y),math.cos(z),math.sin(z)
    return np.array([[cy,0,sy],[0,1,0],[-sy,0,cy]])@np.array([[1,0,0],[0,cx,-sx],[0,sx,cx]])@np.array([[cz,-sz,0],[sz,cz,0],[0,0,1]])
REST=dict(hip=(0,8.1,0),pel=(0,0,0),chest=(-.03,0,0),head=(0,0,0),fL=(-1.5,0,-.25),fR=(1.5,0,.25),yL=.06,yR=-.06,tL=0,tR=0,hL=(-.55,-3.3,-.9),hR=(.55,-3.2,-1.2),kL=(-.1,0,-1),kR=(.1,0,-1))
def keyed(keys,fps=30):
    """keys: [(seconds, {what changes})...]; eased by Blender's own curves. hip is the height of the hip centre over the floor, feet are ankles over the floor, x/z on it"""
    K=sorted(REST);st={};cur=dict(REST);rows=[]
    for t,c in keys:
        cur={**cur,**c};rows.append((t,np.concatenate([np.atleast_1d(np.array(cur[k],float)) for k in K])))
    n=int(round(rows[-1][0]*fps))+1;ac=bpy.data.actions.new('k');ob=bpy.data.objects.new('k',None);bpy.context.scene.collection.objects.link(ob);W=len(rows[0][1]);ob['v']=[0.]*W;V=np.zeros((n,W))
    for t,v in rows:
        ob['v']=[float(x) for x in v];ob.keyframe_insert('["v"]',frame=t*fps)
    a=ob.animation_data.action;fc=a.fcurves if hasattr(a,'fcurves') else a.layers[0].strips[0].channelbags[0].fcurves
    for f in fc:
        for p in f.keyframe_points:p.interpolation='BEZIER';p.handle_left_type=p.handle_right_type='AUTO_CLAMPED'
        f.update();V[:,f.array_index]=[f.evaluate(i) for i in range(n)]
    o=0;c={}
    for k in K:
        w=len(np.atleast_1d(np.array(REST[k])));c[k]=V[:,o:o+w] if w>1 else V[:,o];o+=w
    hip=c['hip'];O={'pelvis':np.array([rot(*v) for v in c['pel']]),'chest':np.array([rot(*(v+w*.55)) for v,w in zip(c['chest'],c['pel'])]),'head':np.array([rot(*(v+w*.4+u*.35)) for v,w,u in zip(c['head'],c['pel'],c['chest'])])}
    feet={};hands={};pole={};ep={};fh={};hh={}
    for q in'LR':
        F=c['f'+q]+np.array([0,ANK,0]);A=hip+O['pelvis']@(HIP*[SD[q],1,1]);feet[q]=F-A;pole[q]=nrm(c['k'+q]);O['foot'+q]=np.array([rot(t,y) for t,y in zip(c['t'+q],c['y'+q])]);fh[q]=F[:,1]
        hands[q]=np.einsum('nij,nj->ni',O['chest'],c['h'+q]);ep[q]=O['chest']@np.array([SD[q]*.35,-.35,1.]);hh[q]=np.full(n,9.)
    return dict(n=n,hip=hip,O=O,feet=feet,hands=hands,pole=pole,epole=ep,fh=fh,hh=hh)
ease=lambda u,p:u**p
def made():
    C={}
    def rec(name,f,a,b,face,n,rev=False,t=None,w=7):
        r=solve(lay(*take(f,a,b,rev,w)[:2],face));m=r['n'];u=np.linspace(0,1,n);C[name]=warp(r,(t(u) if t else u)*(m-1))
    rec('fallB','90_18',17,48,0,20,t=lambda u:np.interp(u,[0,.16,.72,1],[0,.13,.62,1]))
    rec('upB','140_08',44,166,-1,52)
    rec('fallF','140_01',36,148,0,26,True,lambda u:np.interp(u,[0,.25,.5,.72,.86,1],[0,.20,.42,.72,.92,1]))
    rec('upF','140_01',36,150,-1,50)
    def key(name,n,ks):
        r=solve(keyed(ks),1);C[name]=warp(r,np.linspace(0,r['n']-1,n))
    # one knee down: the right one, the left foot flat ahead; the back stays straight so that it can still aim
    key('kneel',14,[(0,{}),(.25,dict(hip=(0,7.3,.1),pel=(-.10,0,0),fR=(1.5,.35,1.1),tR=-.35)),(.62,dict(hip=(0,5.0,.35),pel=(-.12,.10,0),fL=(-1.75,0,-2.3),fR=(1.6,.55,3.3),tR=-.95,kL=(-.35,.1,-1),kR=(.30,-.5,-1))),(.86,dict(hip=(0,3.85,.35),pel=(-.05,.12,.02),fL=(-1.8,0,-2.45),fR=(1.55,.62,3.75),tR=-1.25,kR=(.28,-.9,-.8))),(1.05,dict(hip=(0,4.05,.35),pel=(-.03,.12,.02)))])
    # thrown back a step, hips first, then the other foot catches it
    key('hitF',16,[(0,{}),(.10,dict(hip=(0,7.75,.5),pel=(.14,0,0),chest=(.30,0,0),head=(-.35,0,0),hL=(-1.5,-2.5,-1.9),hR=(1.4,-2.5,-2.0))),(.30,dict(hip=(0,7.1,1.9),pel=(.16,-.10,0),chest=(.26,-.12,0),head=(-.05,0,0),fR=(1.7,.75,2.2),tR=.25,hL=(-2.0,-1.9,-1.4),hR=(1.9,-2.1,-1.2))),(.50,dict(hip=(0,6.55,2.9),pel=(-.05,-.16,0),chest=(-.18,-.16,0),head=(.10,0,0),fR=(1.75,0,4.0),tR=0,hL=(-1.5,-2.7,-1.6),hR=(1.4,-2.8,-1.3))),(.80,dict(hip=(0,7.05,2.7),pel=(-.08,-.10,0),chest=(-.14,-.08,0),fL=(-1.5,.35,.6),tL=-.2,hL=(-.9,-3.1,-1.2),hR=(.9,-3.1,-1.3))),(1.15,dict(hip=(0,8.1,2.9),pel=(0,0,0),chest=(-.03,0,0),head=(0,0,0),fL=(-1.5,0,2.65),fR=(1.5,0,3.15),tL=0,hL=(-.55,-3.3,-.9),hR=(.55,-3.2,-1.2)))])
    key('hitB',16,[(0,{}),(.10,dict(hip=(0,7.8,-.5),pel=(-.16,0,0),chest=(.10,0,0),head=(.35,0,0),hL=(-1.3,-2.9,1.2),hR=(1.2,-2.9,1.0))),(.32,dict(hip=(0,6.9,-2.0),pel=(-.30,.10,0),chest=(-.30,.1,0),head=(.30,0,0),fL=(-1.7,.8,-2.4),tL=.2,hL=(-1.6,-2.4,-1.6),hR=(1.6,-2.5,-1.2))),(.52,dict(hip=(0,6.2,-3.1),pel=(-.26,.16,0),chest=(-.34,.14,0),fL=(-1.8,0,-4.5),tL=0,fR=(1.5,.35,.25),tR=-.55,hL=(-1.4,-2.8,-1.9),hR=(1.4,-2.9,-1.6))),(.85,dict(hip=(0,7.1,-3.2),pel=(-.10,.08,0),chest=(-.12,.06,0),head=(.05,0,0),fR=(1.5,.6,-2.2),tR=-.2,hL=(-.9,-3.1,-1.2),hR=(.9,-3.1,-1.3))),(1.2,dict(hip=(0,8.1,-3.3),pel=(0,0,0),chest=(-.03,0,0),head=(0,0,0),fL=(-1.5,0,-3.55),fR=(1.5,0,-3.05),tR=0,hL=(-.55,-3.3,-.9),hR=(.55,-3.2,-1.2)))])
    # struck from the left: folds over the blow, crosses a step to the right
    key('hitL',16,[(0,{}),(.10,dict(hip=(.5,7.8,0),pel=(0,-.10,.12),chest=(-.05,-.22,.30),head=(0,.15,-.30),hL=(-1.9,-2.2,-1.0),hR=(.3,-3.0,-1.6))),(.32,dict(hip=(1.9,6.9,.1),pel=(-.05,-.14,.05),chest=(-.12,-.24,.16),fR=(3.6,.7,.3),hL=(-2.1,-2.2,-.6),hR=(1.9,-2.2,-.9))),(.52,dict(hip=(2.9,6.3,.1),pel=(-.08,-.06,-.10),chest=(-.14,-.08,-.20),head=(.05,0,.14),fR=(4.8,0,.3),hL=(-1.3,-2.9,-1.2),hR=(2.0,-2.4,-.9))),(.85,dict(hip=(2.9,7.2,0),pel=(-.05,0,-.02),chest=(-.08,0,-.04),fL=(.1,.4,-.2),hL=(-.8,-3.2,-1),hR=(.9,-3.1,-1.2))),(1.2,dict(hip=(3.1,8.1,0),pel=(0,0,0),chest=(-.03,0,0),head=(0,0,0),fL=(1.6,0,-.25),fR=(4.6,0,.25),hL=(-.55,-3.3,-.9),hR=(.55,-3.2,-1.2)))])
    # power gone: the knees give, it drops on both of them, the trunk folds and hangs there
    key('slump',22,[(0,{}),(.25,dict(hip=(0,7.7,.2),pel=(-.05,0,.03),chest=(-.10,.05,.02),head=(-.30,.1,.1),hL=(-.5,-3.7,-.3),hR=(.5,-3.7,-.4))),(.70,dict(hip=(0,5.6,.1),pel=(-.10,.05,.05),chest=(-.22,.08,.04),fL=(-1.6,.45,1.7),fR=(1.7,.45,2.0),tL=-.7,tR=-.75,kL=(-.25,-.4,-1),kR=(.25,-.4,-1))),(.95,dict(hip=(0,3.75,-.2),pel=(-.06,.08,.07),chest=(-.10,.10,.06),head=(-.25,.1,.1),fL=(-1.6,.62,3.1),fR=(1.75,.62,3.3),tL=-1.25,tR=-1.25,kL=(-.25,-1,-.8),kR=(.25,-1,-.8),hL=(-.9,-3.5,-.9),hR=(.9,-3.5,-1))),(1.2,dict(hip=(0,3.25,.9),pel=(-.02,.08,.09),chest=(-.42,.12,.10),head=(-.55,.15,.12),hL=(-.35,-3.95,-.3),hR=(.35,-3.95,-.5))),(1.7,dict(hip=(0,3.1,1.1),pel=(.02,.08,.10),chest=(-.58,.14,.12),head=(-.75,.2,.14)))])
    return C
def preview(C,d):
    """a plain jointed figure for every clip, rendered as a strip, and the armature saved with all its actions"""
    bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;B={};bx=dict(pelvis=((0,-.1,0),(1.9,1.0,1.1)),chest=((0,1.6,.3),(2.1,1.35,1.6)),head=((0,.55,0),(.55,.6,.65)));
    for q in'LR':bx['thigh'+q]=((0,-TH/2,0),(.6,TH/2,.65));bx['shin'+q]=((0,-SN/2,.05),(.65,SN/2,.75));bx['foot'+q]=((0,-.65,-.25),(.6,.42,1.2));bx['uarm'+q]=((0,-UA/2,0),(.42,UA/2,.45));bx['farm'+q]=((0,-FA/2,0),(.5,FA/2,.5));bx['hand'+q]=((0,0,-.3),(.3,.35,.45))
    Z=Matrix(((1,0,0,0),(0,0,-1,0),(0,1,0,0),(0,0,0,1)))
    def mat(n,c):m=bpy.data.materials.new(n);m.use_nodes=True;m.node_tree.nodes['Principled BSDF'].inputs[0].default_value=(*c,1);return m
    MA=dict(L=mat('l',(.15,.3,.7)),R=mat('r',(.7,.2,.12)),c=mat('c',(.75,.75,.72)),g=mat('g',(.3,.32,.3)))
    bpy.ops.mesh.primitive_plane_add(size=900);bpy.context.object.data.materials.append(MA['g']);N=12;S.render.engine='BLENDER_WORKBENCH' if False else 'CYCLES';S.cycles.samples=6;S.cycles.device='CPU';S.cycles.use_denoising=False;S.render.resolution_x=1800;S.render.resolution_y=230
    w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[1].default_value=.9;w.node_tree.nodes['Background'].inputs[0].default_value=(.8,.85,.9,1);l=bpy.data.lights.new('s','SUN');l.energy=3;o=bpy.data.objects.new('s',l);o.rotation_euler=(.7,.2,.5);S.collection.objects.link(o)
    cam=bpy.data.cameras.new('c');cam.type='ORTHO';cam.ortho_scale=200;co=bpy.data.objects.new('c',cam);S.collection.objects.link(co);S.camera=co;obs=[]
    for name,c in C.items():
        for o in obs:bpy.data.objects.remove(o)
        obs=[]
        for j in range(N):
            i=round(j*(c['n']-1)/(N-1));hp=c['hip'][i];P=chain(c,i)
            for p,(ct,h) in bx.items():
                bpy.ops.mesh.primitive_cube_add(size=2);o=bpy.context.object;o.data.materials.append(MA['c' if p in('pelvis','chest','head') else p[-1]]);M=Matrix.Translation(Vector(P[p])+Vector(hp))@c['q'][p][i].to_matrix().to_4x4()@Matrix.Translation(ct)@Matrix.Diagonal((*h,1));T=Matrix.Translation((0,(j-(N-1)/2)*16.3,0))@Z;o.matrix_world=T@M;obs.append(o)
        co.location=(-120,0,30);co.rotation_euler=(math.radians(79),0,math.radians(-90));S.render.filepath=f'{d}/act_{name}.png';bpy.ops.render.render(write_still=True)
def chain(c,i):
    q={p:np.array(c['q'][p][i].to_matrix()) for p in PARTS};P={'pelvis':np.zeros(3),'chest':np.zeros(3),'head':q['chest']@HEAD}
    for s in'LR':
        P['thigh'+s]=q['pelvis']@(HIP*[SD[s],1,1]);P['shin'+s]=P['thigh'+s]-q['thigh'+s][:,1]*TH;P['foot'+s]=P['shin'+s]-q['shin'+s][:,1]*SN;P['uarm'+s]=q['chest']@(SH*[SD[s],1,1]);P['farm'+s]=P['uarm'+s]-q['uarm'+s][:,1]*UA;P['hand'+s]=P['farm'+s]-q['farm'+s][:,1]*FA
    return P
def write(C):
    o={}
    for k,c in C.items():
        a=[]
        for i in range(c['n']):
            a+=[x/LEG*4000 for x in c['hip'][i]]
            for p in PARTS:
                q=c['q'][p][i];a+=[q.x*30000,q.y*30000,q.z*30000,q.w*30000]
        o[k]=dict(n=c['n'],d=base64.b64encode(np.clip(np.round(a),-32767,32767).astype('<i2').tobytes()).decode())
    s='// actdata.js : falling, getting up, kneeling, being knocked about. Recorded from people (CMU Motion Capture Database, mocap.cs.cmu.edu) or keyed by hand, fitted to the machine in Blender by tools/mocap/acts.py\nwindow.ACTS='+json.dumps(dict(parts=PARTS,**o),separators=(',',':'))+';\n';open(OUT,'w').write(s);print(len(s),{k:c['n'] for k,c in C.items()})
if __name__=='__main__':
    C=made();write(C)
    if PRE:preview(C,PRE)
