import zlib
# livery.py : one painted sheet for all the armour of a machine. Every plate is unfolded, and what a builder would put on it is drawn in the plate's own space:
# an inner line that follows its outline, screws along that line, access hatches where there is room, split lines, stencils, and the dirt that gathers in all of these.
import mech,bpy,bmesh,math,os,io,base64,json;from mech import *
from scipy.spatial import cKDTree
from scipy import ndimage as ND
from PIL import Image,ImageDraw,ImageFont
def unfold(O,keys,margin=.0015):
  """-> {key: [tri][3](u,v)} 0..1"""
  for o in list(SC.objects):bpy.data.objects.remove(o)
  # linings and faces that never see daylight take no room on the sheet
  see={n:[m in 'ABC' and max(c for _,_,c in o)>.44 for m,o in O[n]] for n in keys};full={n:np.full((len(O[n]),3,2),-1.,'f4') for n in keys};O={n:[t for t,k in zip(O[n],see[n]) if k] for n in keys}
  me=bpy.data.meshes.new('a');P=[];F=[];at={};ids={}
  for n in keys:
    at[n]=len(F)
    for _,o in O[n]:
      f=[]
      for p,_,_ in o:
        k=(n,round(p[0],4),round(p[1],4),round(p[2],4))
        if k not in ids:ids[k]=len(P);P.append(tuple(p))
        f.append(ids[k])
      F.append(f)
  bad=[i for i,f in enumerate(F) if len(set(f))<3]
  me.from_pydata(P,[],[f if len(set(f))==3 else (f[0],f[0]+1 if f[0]+1<len(P) else 0,f[0]+2 if f[0]+2<len(P) else 1) for f in F]);o=bpy.data.objects.new('a',me);SC.collection.objects.link(o);bpy.context.view_layer.objects.active=o;o.select_set(True)
  bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.smart_project(angle_limit=math.radians(62),island_margin=margin,area_weight=.3,correct_aspect=False,scale_to_bounds=False);bpy.ops.uv.select_all(action='SELECT');bpy.ops.uv.average_islands_scale();bpy.ops.uv.pack_islands(rotate=True,rotate_method='CARDINAL',scale=True,margin_method='FRACTION',margin=margin,shape_method='CONCAVE');bpy.ops.object.mode_set(mode='OBJECT')
  uv=np.zeros(len(me.loops)*2,'f4');me.uv_layers.active.data.foreach_get('uv',uv);uv=uv.reshape(-1,3,2).clip(0,1);assert len(uv)==len(F)
  for n in keys:full[n][np.array(see[n],bool)]=uv[at[n]:at[n]+len(O[n])]
  print('shown',sum(map(sum,see.values())),'of',sum(map(len,see.values())));return full
def shade(O,UV,keys,R=2048,near=.32,far=1.5,spp=48):
  """how much sky every spot of the sheet sees, looked up with real rays: (tight gaps, broad hollows) 0..1. Each part stands alone, with its frame inside it"""
  import time;t0=time.time()
  for o in list(SC.objects):bpy.data.objects.remove(o)
  P=[];F=[];U=[]
  for i,n in enumerate(keys):
    off=np.array([i%8*40.,i//8*40.,0]);
    for k in(n,n.rstrip('!')):
      for j,(m,t) in enumerate(O.get(k,())):
        b=len(P);P+=[tuple(np.array(tuple(q[0]))+off) for q in t];F.append((b,b+1,b+2));U+=[tuple(c) for c in UV[n][j]] if k==n and UV[n][j][0][0]>=0 else [(-3,-3),(-3.01,-3),(-3,-3.01)]
  me=bpy.data.meshes.new('ao');me.from_pydata(P,[],F);l=me.uv_layers.new(name='u');l.data.foreach_set('uv',np.array(U,'f4').ravel());o=bpy.data.objects.new('ao',me);SC.collection.objects.link(o);bpy.context.view_layer.objects.active=o;o.select_set(True)
  im=bpy.data.images.new('ao',R,R,float_buffer=True,is_data=True);mt=bpy.data.materials.new('ao');mt.use_nodes=True;t=mt.node_tree;t.nodes.clear();out=t.nodes.new('ShaderNodeOutputMaterial');em=t.nodes.new('ShaderNodeEmission');cb=t.nodes.new('ShaderNodeCombineColor');t.links.new(cb.outputs[0],em.inputs[0]);t.links.new(em.outputs[0],out.inputs[0])
  for d,k in((near,0),(far,1)):a=t.nodes.new('ShaderNodeAmbientOcclusion');a.inputs['Distance'].default_value=d;a.samples=1;t.links.new(a.outputs['AO'],cb.inputs[k])
  tn=t.nodes.new('ShaderNodeTexImage');tn.image=im;t.nodes.active=tn;me.materials.append(mt);SC.render.engine='CYCLES';SC.cycles.samples=spp;SC.cycles.use_denoising=False;SC.render.bake.margin=6;bpy.ops.object.bake(type='EMIT')
  a=np.zeros(R*R*4,'f4');im.pixels.foreach_get(a);a=a.reshape(R,R,4);print('shade',round(time.time()-t0,1));return ND.gaussian_filter(a[...,0],.7),ND.gaussian_filter(a[...,1],1.2)
rng=np.random.default_rng(7)
LAT=rng.random((32,32,32)).astype('f4')
def noise(P,f):return ND.map_coordinates(LAT,(P*f).T%32,order=1,mode='grid-wrap')
def fbm(P,f):return (noise(P,f)+.5*noise(P+9.1,f*2.1)+.25*noise(P+3.7,f*4.3))/1.75
def glyph(t,h=96):
  ft=ImageFont.truetype(FONT,h) if FONT else ImageFont.load_default(h);b=ft.getbbox(t);im=Image.new('L',(b[2]-b[0]+8,b[3]-b[1]+8));ImageDraw.Draw(im).text((4-b[0],4-b[1]),t,255,font=ft);return np.array(im,'f4')/255
FONT=next((f for f in('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf','/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf') if os.path.exists(f)),None)
def sheet(O,UV,keys,R=2048,mid=(),words=(),calm=False,ao=None):
  """-> height, paint, dirt : 0..255 images. mid: parts that are not mirrored, so they may carry letters"""
  ML=[];pos=np.zeros((R,R,3),'f4');nrm=np.zeros((R,R,3),'f4');own=np.full((R,R),-1,'i4');T=[];NR=[];UVs=[];KI=[]
  for ki,n in enumerate(keys):
    k=UV[n][:,0,0]>=0
    if k.any():T.append(np.array([[tuple(p) for p,_,_ in o] for _,o in O[n]],'f4')[k]);ML+=[m for (m,_),q in zip(O[n],k) if q];UVs.append(UV[n][k]);KI+=[ki]*int(k.sum())
  T=np.concatenate(T);U=np.concatenate(UVs)*R-.5;KI=np.array(KI);fn=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);A=np.linalg.norm(fn,axis=1);fn/=np.maximum(A,1e-9)[:,None]
  # bodies: plates that share corners
  K=np.round(T.reshape(-1,3)*2000).astype('i8');K=np.c_[np.repeat(KI,3),K];_,vid=np.unique(K,axis=0,return_inverse=True);vid=vid.reshape(-1,3)
  from scipy.sparse import coo_matrix;from scipy.sparse.csgraph import connected_components as CC
  nv=vid.max()+1;g=coo_matrix((np.ones(len(vid)*2),(np.r_[vid[:,0],vid[:,1]],np.r_[vid[:,1],vid[:,2]])),(nv,nv));nc,lab=CC(g,directed=False);body=lab[vid[:,0]]
  # edges where a plate turns sharply are its outline
  E=np.sort(np.r_[vid[:,[0,1]],vid[:,[1,2]],vid[:,[2,0]]],axis=1);ft=np.tile(np.arange(len(vid)),3);VX=np.zeros((nv,3),'f4');VX[vid.ravel()]=T.reshape(-1,3);od=np.lexsort((E[:,1],E[:,0]));E=E[od];ft=ft[od];same=(E[1:]==E[:-1]).all(1);i=np.nonzero(same)[0];sh=(fn[ft[i]]*fn[ft[i+1]]).sum(1)<math.cos(math.radians(30));ee=E[i[sh]];eb=body[ft[i[sh]]]
  # a corner that belongs to no real outline (a stub where two faces barely miss each other) would draw a ring round itself: only runs of some length count
  g2=coo_matrix((np.ones(len(ee)),(ee[:,0],ee[:,1])),(nv,nv));_,run_=CC(g2,directed=False);le=np.linalg.norm(VX[ee[:,0]]-VX[ee[:,1]],axis=1);tot=np.bincount(run_[ee[:,0]],le,run_.max()+1);ok_=tot[run_[ee[:,0]]]>.45;ee=ee[ok_];eb=eb[ok_]
  SP=[];SB=[]
  for (a,b),c in zip(ee,eb):
    L=np.linalg.norm(VX[a]-VX[b]);k=max(2,int(L/.025)+1);t=np.linspace(0,1,k)[:,None];SP.append(VX[a]*(1-t)+VX[b]*t);SB.append(np.full(k,c))
  SP=np.concatenate(SP);SB=np.concatenate(SB)
  # every texel learns where on the machine it lies
  for j in range(len(T)):
    u=U[j];lo=np.maximum(np.floor(u.min(0)).astype(int),0);hi=np.minimum(np.ceil(u.max(0)).astype(int),R-1);d=(u[1,0]-u[0,0])*(u[2,1]-u[0,1])-(u[2,0]-u[0,0])*(u[1,1]-u[0,1])
    if abs(d)<1e-6 or (hi<lo).any():continue
    X=np.arange(lo[0],hi[0]+1)[None,:];Y=np.arange(lo[1],hi[1]+1)[:,None];b=((X-u[0,0])*(u[2,1]-u[0,1])-(u[2,0]-u[0,0])*(Y-u[0,1]))/d;c=((u[1,0]-u[0,0])*(Y-u[0,1])-(X-u[0,0])*(u[1,1]-u[0,1]))/d;e=.5/max(1,abs(d)**.5)+.02;ok=(b>=-e)&(c>=-e)&(b+c<=1+e)
    if not ok.any():continue
    y,x=np.nonzero(ok);b=b[y,x,None];c=c[y,x,None];y+=lo[1];x+=lo[0];pos[y,x]=T[j,0]*(1-b-c)+T[j,1]*b+T[j,2]*c;nrm[y,x]=fn[j];own[y,x]=j
  ys,xs=np.nonzero(own>=0);P=pos[ys,xs];Nn=nrm[ys,xs];ow=own[ys,xs];B=body[ow];M=len(P);print('sheet fill',round(M/R/R,2),'texel',round(math.sqrt(A.sum()/2/M)*1000,1),'mm, plates',nc)
  H=np.zeros(M,'f4');C=np.full(M,.5,'f4');D=np.zeros(M,'f4');order=np.argsort(B,kind='stable');cut=np.searchsorted(B[order],np.arange(nc+1));so=np.argsort(SB,kind='stable');scut=np.searchsorted(SB[so],np.arange(nc+1));area=np.bincount(body,A/2,nc);tx=math.sqrt(A.sum()/2/M);ln=max(.0095,tx*1.15);name=[keys[k] for k in KI];first=np.zeros(nc,int);first[body[::-1]]=np.arange(len(body))[::-1];gl=[glyph(w) for w in words];wi=0;tri=glyph('▲') if FONT else None
  box_=lambda a,b,w,h,ch:np.maximum(np.maximum(np.abs(a)-w,np.abs(b)-h),(np.abs(a)+np.abs(b)-w-h+ch)*.707)
  EX=np.full(M,9.,'f4');GR=np.zeros(M,'f4');LP=np.zeros(M,'f4');GV=np.full(M,.5,'f4')
  # a joint between two sheets is milled, not drawn: a level floor W wide each side of its middle, steep walls, lips that are broken. Everything below is laid out square to the plate:
  # cuts run across it with a 45 degree step, fields are let in between them, screws sit where a fitter would want them
  name=[keys[k] for k in KI];first=np.zeros(nc,int);first[body[::-1]]=np.arange(len(body))[::-1];W=max(.0095,tx*1.25);ss=lambda x:(lambda t:t*t*(3-2*t))(np.clip(x,0,1))
  for c in range(nc):
    q=order[cut[c]:cut[c+1]];s=so[scut[c]:scut[c+1]]
    if len(q)<40 or len(s)<3:continue
    p=P[q];nn=Nn[q];d=cKDTree(SP[s]).query(p,workers=-1)[0].astype('f4');EX[q]=d;h=np.zeros(len(q),'f4');g_=np.zeros(len(q),'f4');l_=np.zeros(len(q),'f4');col=np.full(len(q),(rng.random()-.5)*.07,'f4');dm=d.max();y_=p[:,1];lo_,hi_=np.percentile(y_,[1,99]);GV[q]=np.clip((y_-lo_)/max(.5,hi_-lo_),0,1)
    def groove(f,ok=1,w=1.,deep=1.):
      nonlocal g_,l_
      w=max(W*w,tx*.95);a=np.abs(f);g_=np.maximum(g_,deep*ss((w*1.75-a)/(w*.95))*ok);l_=np.maximum(l_,min(1,deep*1.15)*np.exp(-((a-w*2.35)/(w*.75))**2)*ok)
    # two whites and a grey, slate beside the navy: which plate wears which goes by where it sits, the same left and right
    m0=p.mean(0);ky=f"{name[first[c]]} {abs(m0[0]):.1f} {m0[1]:.1f} {m0[2]:.1f}";hv=zlib.crc32(ky.encode())%1000/1000
    if not name[first[c]].startswith('gun') and area[c]<7:
      if ML[first[c]]=='A':col+=-.25 if hv<.13 else -.125 if hv<.40 else 0
      else:col+=.30 if hv<.22 else .12 if hv<.45 else 0
    if area[c]<.16 or dm<.09:C[q]+=col;continue
    small=name[first[c]].startswith('gun') # a weapon is milled from the solid: finer joints, no screws across it
    ins=min(.10,dm*.42);ctr=p.mean(0);w_,v_=np.linalg.eigh(np.cov((p-ctr).T)+1e-9*np.eye(3));ax=v_[:,2];e=(p-ctr)@ax;ex=np.percentile(e,[1.5,98.5]);span=ex[1]-ex[0];side=np.cross(nn.mean(0)+1e-6,ax)
    if np.linalg.norm(side)<.2:side=v_[:,1]
    side/=np.linalg.norm(side)+1e-9;z=(p-ctr)@side;zl=np.percentile(z,[4,96]);z=z-zl.mean();zr=max(.05,(zl[1]-zl[0])/2);inner=(d>.012).astype('f4');cuts=[];free=np.minimum(d,.9)
    face=np.abs(nn@nn.mean(0))/max(1e-6,np.linalg.norm(nn.mean(0))) # how squarely a spot faces the way the plate faces
    white=ML[first[c]]=='A'
    # one plate, one idea: its joints run the way its own ends run, and no two weigh the same. Most are plain; a step is rare
    lean=rng.choice([-1,1])*rng.choice([0,.18,.30,.42],p=[.34,.24,.24,.18]);tilt=e+z*lean
    if span>.95:
      m_=max(1,int(round(span/1.55)));spots=np.sort(np.clip(np.linspace(0,1,m_+2)[1:-1]+rng.uniform(-.16,.16,m_)/(m_+.5),.12,.88))
      for k,u_ in enumerate(spots):
        e0=ex[0]+span*u_;way=rng.random();J=rng.choice([-1,1])*min(.16,max(.05,zr*.26));heavy=k%2==0
        f=tilt-e0 if way<.78 else tilt-e0-J*np.clip((z-zr*rng.uniform(-.5,.5))/abs(J)+.5,0,1)+J*.5
        groove(f,inner,(.90 if heavy else .55)*(.7 if small else 1),(.80 if heavy else .42));cuts.append(f);col+=(f>0)*rng.choice([-1,1])*rng.uniform(.012,.034)-(f*(1 if hv<.5 else -1)>0)*(.10 if heavy and k==0 and white and m_>1 and hv>.55 else 0);free=np.minimum(free,np.abs(f))
        if heavy and not small and rng.random()<.55: # a strap of the other tone beside it, masked and sprayed
          w_s=rng.uniform(.07,.13);side_=rng.choice([-1,1]);v=f*side_;band=ss((v-.022)/.006)*ss((w_s-v)/.006)*inner;col-=.060*band;groove(v-w_s,inner,.5,.30)
        if heavy and not small: # flush screws beside a joint, in one row
          cand=np.nonzero((np.abs(np.abs(f)-.055)<.012)&(d>.06)&(d<.34))[0];rng.shuffle(cand);got=[]
          for i in cand[:200]:
            if len(got)<4 and all(((p[i]-g)**2).sum()>.13**2 for g in got):got.append(p[i])
          if got:r=cKDTree(np.array(got)).query(p)[0];rr=max(.010,tx*1.7);g_=np.maximum(g_,.55*ss((tx*1.2-np.abs(r-rr))/(tx*1.0)));l_=np.maximum(l_,.5*(r<rr-tx*.6))
    # a line that keeps its distance from the border for part of the way round, then stops against a joint
    if area[c]>.9 and dm>.16 and not small:
      o_=min(dm*.55,rng.uniform(.10,.22));part_=ss((z*rng.choice([-1,1])-zr*rng.uniform(-.3,.3))/.01)*ss((d-.012)/.004);groove(d-o_,part_*(free>.0),.50,.36);free=np.where(part_>.5,np.minimum(free,np.abs(d-o_)),free)
    # a door only where there is real room for one, with its latch, and the lines of small print that go with it
    if area[c]>3.2 and not small:
      i=int(np.argmax(free*(face>.8)*(.85+.3*rng.random(len(q)))));room=free[i]
      if room>.17:
        o=p[i];nv=nn[i];t=ax-nv*(ax@nv);t/=np.linalg.norm(t)+1e-9;b=np.cross(nv,t);v=p-o;a1=v@t;b1=v@b;on=(np.abs(v@nv)<.10)&((nn@nv)>.80);w=min(.19,room*.66);hh=w*rng.choice([.50,.68]);f=box_(a1,b1,w,hh,.034);free=np.where(on,np.minimum(free,np.maximum(0,f-.08)),free)
        groove(f,on,.60,.62);col+=(f<0)*on*rng.choice([-.040,.025]);g_=np.maximum(g_,.8*ss((.004-box_(a1-w*.62,b1,max(.009,tx*1.5),hh*.30,.002))/(tx*1.5))*on)
    for k in range(int(area[c]>.7)+int(area[c]>2.5)+int(area[c]>6)):
      if small:break
      i=int(np.argmax(np.minimum(free,.13)*(face>.7)*(.5+rng.random(len(q)))))
      if free[i]<.07:break
      o=p[i];nv=nn[i];t=ax-nv*(ax@nv);t/=np.linalg.norm(t)+1e-9;b=np.cross(nv,t);v=p-o;a1=v@t;b1=v@b;on=(np.abs(v@nv)<.06)&((nn@nv)>.85);ink=np.zeros(len(q),'f4');u=.050
      for j in range(3): # print too small to read from outside: rows of short words
        y0=(j-1)*max(.019,tx*3);wr=np.floor((b1+u)/max(.012,tx*1.8));word=(np.sin(wr*12.9898+j*78.2+c)*43758.5453)%1;ink=np.maximum(ink,ss((max(.0055,tx*.85)-np.abs(a1-y0))/(tx*.6))*ss((u*(1-.25*j*((c+j)%2))-np.abs(b1))/(tx*.6))*(word>.24))
      if rng.random()<.45:f=np.maximum(np.abs(b1)+(a1+.062)*.58-.0,-(a1+.062+.030));tri_=ss((.028-np.maximum(np.abs(b1)*1.73+(a1+.085),-(a1+.085)*2))/(tx));ink=np.maximum(ink,tri_)
      col+=(-.34 if white else .26)*ink*on;free=np.where(on&(np.abs(a1)<.12)&(np.abs(b1)<.09),0,free)
    # every larger plate has a rim: a shallow step that follows its outline
    if area[c]>1.1 and dm>.20 and rng.random()<.35:h+=.13*ss((d-ins)/.016);l_=np.maximum(l_,.45*np.exp(-((d-ins-.016)/.011)**2))
    # a weld bead beside one joint, now and then
    if cuts and rng.random()<.22:f=cuts[-1];bead=np.exp(-((f-W*4.2)/(W*1.1))**2)*inner;h+=.30*bead*(.62+.38*np.abs(np.sin(z*PI/max(.030,tx*3.2))))
    H[q]=h;C[q]+=col;GR[q]=g_;LP[q]=l_*(1-np.clip(g_*1.4,0,1));D[q]+=.55*np.clip(g_,0,1)+.16*np.clip(l_,0,1)
  H-=GR
  A1=A2=np.ones(M,'f4')
  if ao is not None:k=ao[0].shape[0]/R;yx=[(ys+.5)*k-.5,(xs+.5)*k-.5];A1,A2=[ND.map_coordinates(a,yx,order=1,mode='nearest').clip(0,1) for a in ao]
  # dirt: lies in every gap, runs down from what holds water, and is never even
  n1=fbm(P,2.3);n2=fbm(P+5.3,.9);n3=fbm(P+1.7,8.);run=fbm(np.stack([P[:,0]*9,P[:,1]*.9,P[:,2]*9],1),1.);rs=fbm(np.stack([P[:,0]*26,P[:,1]*1.6,P[:,2]*26],1),1.);wall=np.abs(Nn[:,1])<.85;gap=np.clip((.86-A1)*1.5,0,1)
  D=np.clip(D*(.20+1.0*n1)+gap*(.35+.9*n1)+(.50*np.clip(run-.50,0,1)*2.2+.30*np.clip(rs-.56,0,1)*3)*wall*(.4+1.2*n2)+.20*np.clip(n2-.5,0,1),0,1)
  # wear: paint goes first where a corner sticks out, in flakes, with a few nicks further in
  # what is kept is not the bare metal itself but how soon each spot gives way, 0 never .. 1 first: the game draws the line lower the longer the machine has been in the fight
  cv=np.clip((A1-.62)*3.4,0,1);rag=.5*fbm(P+2.9,19.)+.5*fbm(P+7.7,43.);long_=np.clip((fbm(P+4.4,1.5)-.36)*3.2,0,1);edge=np.exp(-EX/(.018+.040*long_));W=edge*(.30+.70*long_)*np.clip(.30+1.45*rag,0,1.3)
  nick=np.clip((fbm(P+11.,15.)-.66)*5,0,1)*np.clip((n3-.42)*4,0,1);W=np.clip(np.maximum(W,nick*.72)*cv,0,1);H-=.30*np.clip((W-.62)*6,0,1);H+=.085*(fbm(P+1.1,46.)-.5)+.07*(fbm(P+3.3,21.)-.5)
  # paint: hand-sprayed, so the tone drifts; deeper in the hollows, paler where hands and wind have been
  # the shade a painter lays in: dark along every joint and inside every border, each plate darker toward its foot and under its belly, a pale line where an edge catches the light
  n4=fbm(P+6.1,5.);gn=fbm(P+8.8,70.);edge_=np.exp(-np.maximum(EX-.014,0)/(.030+.05*n1))*(.25+1.1*n1)
  lay=(1-.62*np.clip(GR,0,1))*(1-.16*np.clip(edge_,0,1))*(.87+.16*GV)*(1+.05*np.clip(Nn[:,1],-1,1)-.10*np.clip(-Nn[:,1],0,1))
  hair=np.clip((fbm(np.stack([P[:,0]*3+P[:,1]*31,P[:,1]*2-P[:,2]*3,P[:,2]*33+P[:,1]*9],1),1.)-.70)*5,0,1)*np.clip((n4-.42)*4,0,1) # fine scratches, only where hands and tools have been
  C=.75*np.clip((1+C-.5)*lay*(1+.15*(n2-.5)+.14*(n1-.5)+.13*(n3-.5)+.13*(gn-.5)+.15*(run-.5)*wall+.10*(rs-.5)*wall)*(.28+.72*np.clip(A1*1.06,0,1)**1.35)*(.54+.46*np.clip(A2*1.1,0,1)),0,1.3)+(.060*LP+.095*np.exp(-(EX/.014)**2)+.035*hair)*cv
  D=np.where(W>.22,.5-.5*(W-.22)/.78,.5+.5*D)
  out=[];full=np.zeros((R,R),bool);full[ys,xs]=True;gd,ix=ND.distance_transform_edt(~full,return_distances=True,return_indices=True)
  for v,f in((H,lambda v:128+95*np.clip(v,-1.3,1.3)),(C,lambda v:255*np.clip(v,0,1)),(D,lambda v:255*v)):
    im=np.zeros((R,R),'f4');im[ys,xs]=f(v);im=im[ix[0],ix[1]];im[gd>9]=f(np.float32({0:0,1:.75,2:.5}[len(out)]));out.append(Image.fromarray(im.clip(0,255).astype('u1'))) # row 0 is v=0
  return out
def write(imgs,path,var,q=(78,80,55)):
  o=[]
  for im,k in zip(imgs,q):b=io.BytesIO();im.convert('RGB').save(b,'WEBP',quality=k,method=6);o.append(base64.b64encode(b.getvalue()).decode());print('sheet bytes',len(o[-1]))
  open(path,'w').write(f'window.{var}='+json.dumps(o)+';')
