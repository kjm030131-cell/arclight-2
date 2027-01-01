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
  pos=np.zeros((R,R,3),'f4');nrm=np.zeros((R,R,3),'f4');own=np.full((R,R),-1,'i4');T=[];NR=[];UVs=[];KI=[]
  for ki,n in enumerate(keys):
    k=UV[n][:,0,0]>=0
    if k.any():T.append(np.array([[tuple(p) for p,_,_ in o] for _,o in O[n]],'f4')[k]);UVs.append(UV[n][k]);KI+=[ki]*int(k.sum())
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
  EX=np.full(M,9.,'f4');LN=np.full(M,9.,'f4');GV=np.full(M,.5,'f4');SK=np.zeros(M,'f4')
  for c in range(nc):
    q=order[cut[c]:cut[c+1]];s=so[scut[c]:scut[c+1]]
    if len(q)<40 or len(s)<3:continue
    p=P[q];nn=Nn[q];d=cKDTree(SP[s]).query(p,workers=-1)[0].astype('f4');EX[q]=d;h=np.zeros(len(q),'f4');col=np.full(len(q),(rng.random()-.5)*.11,'f4');dm=d.max();y_=p[:,1];lo_,hi_=np.percentile(y_,[1,99]);GV[q]=np.clip((y_-lo_)/max(.5,hi_-lo_),0,1)
    gr=lambda v,w=ln:np.exp(-(v/w)**2)
    def line(f,ok=1,k=.95):
      """a real panel joint: a narrow groove with one lip a shade higher than the other"""
      nonlocal h
      h-=k*gr(f,ln*(.72+.28*k))*ok;h+=.16*k*np.clip(f/ln,0,1)*np.exp(-np.maximum(f,0)/.05)*ok;D[q]+=.34*np.exp(-np.abs(f)/.014)*ok;LN[q]=np.minimum(LN[q],np.where(ok,np.abs(f)+(.95-k)*.05,9))
    if area[c]<.16 or dm<.09:H[q]=h;C[q]+=col;continue
    ins=min(.095,dm*.40);ctr=p.mean(0);w_,v_=np.linalg.eigh(np.cov((p-ctr).T)+1e-9*np.eye(3));ax=v_[:,2];e=(p-ctr)@ax;ex=np.percentile(e,[2,98]);span=ex[1]-ex[0];side=np.cross(nn.mean(0)+1e-6,ax);side/=np.linalg.norm(side)+1e-9;z=(p-ctr)@side;sz=np.std(z)+1e-6;inner=d>ins*.35
    if area[c]>1.6 and dm>.24: # a border joint, open on one stretch so that it does not read as a frame drawn round the plate
      a0=rng.uniform(ex[0],ex[1]);op=np.abs(e-a0)<span*rng.uniform(.14,.24);_,fi=np.unique(np.round(nn*9).astype(int)@np.array([1,40,1600]),return_inverse=True);fm=np.zeros(fi.max()+1,'f4');np.maximum.at(fm,fi,d);line(d-ins,~op&(fm[fi]>max(.17,ins*1.7)),.42)
      band=np.nonzero(np.abs(d-ins*.50)<tx*1.2)[0]
      if len(band)>6: # flush screws, far apart
        bp=p[band];bp=bp[np.argsort((bp-ctr)@ax,kind='stable')];got=[];step=.46
        for x in bp[::max(1,len(bp)//4000)]:
          if all(((x-g)**2).sum()>step*step for g in got):got.append(x)
        r=cKDTree(np.array(got)).query(p)[0];rr=max(.017,tx*1.7);h-=.7*gr(r-rr,ln*.75);h-=.6*(np.abs((p-ctr)@side-0)<-1);D[q]+=.25*np.exp(-r/.020)
    # the plate is built of two or three sheets: a joint across it with a dog-leg, and a short one that branches off
    cuts=[]
    if span>.95:
      m_=int(span/1.05)+1
      for k in range(1,m_+(m_<2)):
        e0=ex[0]+span*(k+rng.uniform(-.14,.14))/max(2,m_+(m_<2));jog=rng.choice([-1,1])*rng.uniform(.07,.16);z0=rng.uniform(-.5,.5)*sz;sl=rng.uniform(-.22,.22);f=e-e0-sl*z-jog*np.clip((z-z0)/.10+.5,0,1);line(f,inner,rng.choice([.95,.95,.5]));cuts.append(f);col+=(f>0)*rng.choice([-1,1])*rng.uniform(.04,.085)
      for f in cuts[:1]:
        if rng.random()<.75:z1=rng.uniform(-.8,.8)*sz;u=rng.choice([-1,1]);line(z-z1-u*.25*f,inner*(f*u>0)*(f*u<rng.uniform(.35,.8)),.45)
    # where two sheets were welded the bead stands proud, a row of small scales
    if cuts and rng.random()<.45:
      f=cuts[-1];s_=(p-ctr)@side+(p-ctr)@nn.mean(0)*.3;bead=np.exp(-((f-ln*2.2)/(ln*1.1))**2)*inner;h+=.62*bead*(.62+.38*np.abs(np.sin(s_*PI/max(.030,tx*3.2))));col-=.05*bead
    # one door where there is real room: square to the plate, corners cut, four screws and a latch
    free=np.minimum(d,.9)
    for f in cuts:free=np.minimum(free,np.abs(f)*.9)
    for k in range(int(area[c]>1.5)+int(area[c]>5.5)+int(area[c]>12)):
      i=int(np.argmax(free*(.85+.3*rng.random(len(q)))));room=free[i]
      if room<.17:break
      o=p[i];nv=nn[i];t=ax-nv*(ax@nv);t/=np.linalg.norm(t)+1e-9;b=np.cross(nv,t);v=p-o;a1=v@t;b1=v@b;on=(np.abs(v@nv)<.10)&((nn@nv)>.80);w=min(.26,room*.62)*rng.uniform(.85,1);hh=w*rng.choice([.45,.60]);ty=rng.random();f=box_(a1,b1,w,hh,.030);free=np.where(on,np.minimum(free,np.maximum(0,f-.10)),free);h=np.where((f<.02)&on,0,h)
      if ty<.34: # three slots, pressed in
        for j in(-1,0,1):g=box_(a1-j*w*.55,b1,w*.14,hh*.85,.02);h-=.95*np.clip(.5-g/(tx*1.5),0,1)*on;col-=.20*np.clip(.5-g/(tx*1.5),0,1)*on;D[q]+=.3*np.exp(-np.abs(g)/.014)*on
      else:
        h-=.95*gr(f)*on;D[q]+=.30*np.exp(-np.abs(f)/.014)*on;col+=(f<0)*on*rng.choice([-.11,-.07,.05]);LN[q]=np.minimum(LN[q],np.where(on,np.abs(f),9))
        for x,y in((1,1),(1,-1),(-1,1),(-1,-1)):r=np.hypot(a1-x*(w-.042),b1-y*(hh-.040));h-=.7*gr(r-max(.013,tx*1.3),ln*.65)*on
        g=box_(a1,b1,w*.24,max(.012,tx*1.3),.003);h-=.7*np.clip(.5-g/tx,0,1)*on
    if area[c]>.5:
      got=[];cand=np.nonzero((d>.085)&(d<.17)&(free>.05))[0];rng.shuffle(cand)
      for i in cand[:400]:
        if len(got)<2+int(area[c]*.9) and all(((p[i]-g)**2).sum()>.55**2 for g in got):got.append(p[i])
      if got:r=cKDTree(np.array(got)).query(p)[0];rs_=max(.022,tx*2.2);k=np.clip((rs_-r)/tx+.5,0,1);h=h*(1-k)-1.15*k;SK[q]=np.maximum(k,.30*np.exp(-np.maximum(r-rs_,0)/.022));h+=.22*np.exp(-((r-rs_-tx*1.5)/(tx*1.2))**2)
    H[q]=h;C[q]+=col
  A1=A2=np.ones(M,'f4')
  if ao is not None:k=ao[0].shape[0]/R;yx=[(ys+.5)*k-.5,(xs+.5)*k-.5];A1,A2=[ND.map_coordinates(a,yx,order=1,mode='nearest').clip(0,1) for a in ao]
  # dirt: lies in every gap, runs down from what holds water, and is never even
  n1=fbm(P,2.3);n2=fbm(P+5.3,.9);n3=fbm(P+1.7,8.);run=fbm(np.stack([P[:,0]*9,P[:,1]*.9,P[:,2]*9],1),1.);rs=fbm(np.stack([P[:,0]*26,P[:,1]*1.6,P[:,2]*26],1),1.);wall=np.abs(Nn[:,1])<.85;gap=np.clip((.86-A1)*1.5,0,1)
  D=np.clip(D*(.20+1.0*n1)+gap*(.35+.9*n1)+(.50*np.clip(run-.50,0,1)*2.2+.30*np.clip(rs-.56,0,1)*3)*wall*(.4+1.2*n2)+.20*np.clip(n2-.5,0,1),0,1)
  # wear: paint goes first where a corner sticks out, in flakes, with a few nicks further in
  # what is kept is not the bare metal itself but how soon each spot gives way, 0 never .. 1 first: the game draws the line lower the longer the machine has been in the fight
  cv=np.clip((A1-.62)*3.4,0,1);rag=.5*fbm(P+2.9,19.)+.5*fbm(P+7.7,43.);long_=np.clip((fbm(P+4.4,1.5)-.36)*3.2,0,1);edge=np.exp(-EX/(.030+.055*long_));W=edge*(.30+.70*long_)*np.clip(.30+1.45*rag,0,1.3)
  nick=np.clip((fbm(P+11.,15.)-.66)*5,0,1)*np.clip((n3-.42)*4,0,1);W=np.clip(np.maximum(W,nick*.72)*cv,0,1);H-=.30*np.clip((W-.62)*6,0,1);H+=.085*(fbm(P+1.1,46.)-.5)+.07*(fbm(P+3.3,21.)-.5)
  # paint: hand-sprayed, so the tone drifts; deeper in the hollows, paler where hands and wind have been
  # the shade a painter lays in: dark along every joint and inside every border, each plate darker toward its foot and under its belly, a pale line where an edge catches the light
  n4=fbm(P+6.1,5.);gn=fbm(P+8.8,70.);edge_=np.exp(-np.maximum(EX-.018,0)/(.055+.07*n1))*(.35+1.1*n1)
  lay=(1-.27*np.exp(-LN/.030)-.13*np.exp(-LN/.11)*(.4+1.2*n4))*(1-.27*np.clip(edge_,0,1))*(.84+.20*GV)*(1+.06*np.clip(Nn[:,1],-1,1)-.10*np.clip(-Nn[:,1],0,1))*(1-.78*SK)
  C=.75*np.clip((1+C-.5)*lay*(1+.20*(n2-.5)+.16*(n1-.5)+.12*(n3-.5)+.10*(gn-.5)+.20*(run-.5)*wall+.10*(rs-.5)*wall)*(.24+.76*np.clip(A1*1.06,0,1)**1.35)*(.48+.52*np.clip(A2*1.1,0,1)),0,1.3)+.085*np.exp(-(EX/.016)**2)*cv
  D=np.where(W>.22,.5-.5*(W-.22)/.78,.5+.5*D)
  out=[];full=np.zeros((R,R),bool);full[ys,xs]=True;gd,ix=ND.distance_transform_edt(~full,return_distances=True,return_indices=True)
  for v,f in((H,lambda v:128+95*np.clip(v,-1.3,1.3)),(C,lambda v:255*np.clip(v,0,1)),(D,lambda v:255*v)):
    im=np.zeros((R,R),'f4');im[ys,xs]=f(v);im=im[ix[0],ix[1]];im[gd>9]=f(np.float32({0:0,1:.75,2:.5}[len(out)]));out.append(Image.fromarray(im.clip(0,255).astype('u1'))) # row 0 is v=0
  return out
def write(imgs,path,var,q=(78,80,55)):
  o=[]
  for im,k in zip(imgs,q):b=io.BytesIO();im.convert('RGB').save(b,'WEBP',quality=k,method=6);o.append(base64.b64encode(b.getvalue()).decode());print('sheet bytes',len(o[-1]))
  open(path,'w').write(f'window.{var}='+json.dumps(o)+';')
