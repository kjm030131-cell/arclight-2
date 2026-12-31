"""eclipse.py : the carrier Eclipse and her catapult, shaped in Blender in the game's axes (x right, y up, -z ahead) in metres. Original design.
usage: eclipse.py <font.otf> look <out.jpg> | eclipse.py <font.otf> pack
stuffs: 0 pale armour 1 navy armour 2 bare frame 3 dark plant 4 lit window 5 amber lamp 6 flight deck coat 7 gold trim 8 engine throat 9 paint 10 red lamp 11 blue lamp"""
import bpy,bmesh,math,random,json,base64,sys,os,multiprocessing as mp,numpy as np
from mathutils import Vector,Matrix,Euler
from mathutils.bvhtree import BVHTree
HERE=os.path.dirname(os.path.abspath(__file__));A=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else sys.argv[1:]
PI=math.pi;bpy.ops.wm.read_factory_settings(use_empty=True);SC=bpy.context.scene;R=random.Random(11);OBJ={};N='hull'
COL={0:(.60,.605,.60),1:(.035,.052,.105),2:(.20,.21,.225),3:(.062,.066,.074),4:(.75,.92,1.),5:(1.,.55,.16),6:(.105,.112,.122),7:(.52,.33,.09),8:(.09,.08,.08),9:(.72,.72,.69),10:(1.,.10,.05),11:(.25,.65,1.)}
def part(n):
  global N;N=n
def put(bm,m,c=None,loc=(0,0,0),rot=(0,0,0),b=0,seg=1,mir=False,ang=30,scale=1):
  bm.normal_update();bmesh.ops.recalc_face_normals(bm,faces=bm.faces);me=bpy.data.meshes.new(N);bm.to_mesh(me);bm.free();me.transform(Matrix.Translation(loc)@Euler(rot,'XYZ').to_matrix().to_4x4()@Matrix.Scale(scale,4))
  o=bpy.data.objects.new(N,me);SC.collection.objects.link(o);o['c']=[*(COL[m] if c is None else [q*c for q in COL[m]] if isinstance(c,(int,float)) else c)];o['m']=m
  if mir:q=o.modifiers.new('m','MIRROR');q.use_axis[0]=True;q.use_mirror_merge=False
  if b:q=o.modifiers.new('b','BEVEL');q.width=b;q.segments=seg;q.limit_method='ANGLE';q.angle_limit=math.radians(ang);q.use_clamp_overlap=True
  OBJ.setdefault(N,[]).append(o);return o
def box(m,s,loc,rot=(0,0,0),b=.15,mir=False,c=None):
  bm=bmesh.new();bmesh.ops.create_cube(bm,size=1);bmesh.ops.scale(bm,vec=s,verts=bm.verts);return put(bm,m,c,loc,rot,min(b,min(s)*.4),1,mir)
def cyl(m,r,h,loc,ax='y',k=20,r2=None,b=0,mir=False,c=None,rot=None):
  bm=bmesh.new();bmesh.ops.create_cone(bm,cap_ends=True,segments=k,radius1=r,radius2=r if r2 is None else r2,depth=h);return put(bm,m,c,loc,rot or {'z':(0,0,0),'x':(0,PI/2,0),'y':(-PI/2,0,0)}[ax],b,1,mir)
def lathe(m,pts,loc,ax='z',k=32,mir=False,c=None,b=0):
  """pts: (radius, along)"""
  bm=bmesh.new();L=[]
  for r,z in pts:L.append([bm.verts.new((math.cos(a)*r,math.sin(a)*r,z)) for a in [i/k*2*PI for i in range(k)]])
  for P,Q in zip(L,L[1:]):
    for i in range(k):bm.faces.new((P[i],P[(i+1)%k],Q[(i+1)%k],Q[i]))
  o=put(bm,m,c,loc,{'z':(0,0,0),'x':(0,PI/2,0),'y':(-PI/2,0,0)}[ax],b,1,mir);return o
def prism(m,P,a,b_,ax='z',b=.15,mir=False,c=None,loc=(0,0,0),rot=(0,0,0)):
  f={'z':lambda u,v,w:(u,v,w),'x':lambda u,v,w:(w,v,u),'y':lambda u,v,w:(u,w,v)}[ax];bm=bmesh.new();U=[bm.verts.new(f(u,v,a)) for u,v in P];W=[bm.verts.new(f(u,v,b_)) for u,v in P];k=len(P);bm.faces.new(U);bm.faces.new(W)
  for i in range(k):bm.faces.new((U[i],U[(i+1)%k],W[(i+1)%k],W[i]))
  return put(bm,m,c,loc,rot,b,1,mir)
def loft(m,S,b=.2,mir=False,c=None,cap=True,rings=None):
  bm=bmesh.new();L=[[bm.verts.new(p) for p in s] for s in S];k=len(S[0])
  for P,Q in zip(L,L[1:]):
    for i in range(k):bm.faces.new((P[i],P[(i+1)%k],Q[(i+1)%k],Q[i]))
  if cap:bm.faces.new(L[0]);bm.faces.new(L[-1])
  if rings:cut(bm,*rings)
  return put(bm,m,c,b=b,mir=mir)
def cut(bm,p,w,d,area=(20,1e9)):
  """sink or raise a share of the faces: hatches, access plates"""
  F=[f for f in bm.faces if area[0]<f.calc_area()<area[1] and R.random()<p]
  for f in F:
    r=bmesh.ops.inset_individual(bm,faces=[f],thickness=w,use_even_offset=True);bmesh.ops.translate(bm,vec=-f.normal*d*(1 if R.random()<.7 else -.7),verts=list(f.verts))
def beam(m,P,w,h=None,c=None,mir=False,up=(0,1,0)):
  h=h or w;bm=bmesh.new();L=[]
  for i,p in enumerate(P):
    d=(Vector(P[min(i+1,len(P)-1)])-Vector(P[max(i-1,0)])).normalized();s=d.cross(Vector(up));s=s.normalized() if s.length>.01 else Vector((1,0,0));u=s.cross(d);L.append([bm.verts.new(Vector(p)+s*x*w/2+u*y*h/2) for x,y in((-1,-1),(1,-1),(1,1),(-1,1))])
  for P1,Q in zip(L,L[1:]):
    for i in range(4):bm.faces.new((P1[i],P1[(i+1)%4],Q[(i+1)%4],Q[i]))
  bm.faces.new(L[0]);bm.faces.new(L[-1]);return put(bm,m,c,mir=mir)
def pipe(m,P,r,k=8,mir=False,c=None):
  bm=bmesh.new();L=[]
  for i,p in enumerate(P):
    d=(Vector(P[min(i+1,len(P)-1)])-Vector(P[max(i-1,0)])).normalized();s=d.cross(Vector((.02,1,.03))).normalized();u=s.cross(d);L.append([bm.verts.new(Vector(p)+(s*math.cos(a)+u*math.sin(a))*r) for a in [q/k*2*PI for q in range(k)]])
  for P1,Q in zip(L,L[1:]):
    for i in range(k):bm.faces.new((P1[i],P1[(i+1)%k],Q[(i+1)%k],Q[i]))
  bm.faces.new(L[0]);bm.faces.new(L[-1]);return put(bm,m,c,mir=mir)
FONT=bpy.data.fonts.load(A[0])
def text(s,h,loc,X,Y,m=9,c=None,d=.06):
  """letters lying in the plane of X (reading way) and Y (up)"""
  q=bpy.data.curves.new('t','FONT');q.body=s;q.font=FONT;q.size=h;q.extrude=d;q.align_x='CENTER';q.align_y='CENTER';q.resolution_u=2;o=bpy.data.objects.new('t',q);SC.collection.objects.link(o);me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()));bpy.data.objects.remove(o)
  bm=bmesh.new();bm.from_mesh(me);X=Vector(X).normalized();Y=Vector(Y).normalized();Z=X.cross(Y);M=Matrix((X,Y,Z)).transposed().to_4x4();M.translation=Vector(loc);bm.transform(M);return put(bm,m,c)
def plant(P0,U,V,n,nu,nv,lo=.4,hi=2.2,sz=(1.2,4.5),ms=(3,3,3,2,2),mir=False,fill=.8,pipes=2):
  """a field of machinery on the plane P0 + u U + v V: blocks, vents, tanks, pipe runs"""
  P0,U,V=Vector(P0),Vector(U),Vector(V);lu,lv=U.length,V.length;u,v=U/lu,V/lv;W=Vector(n).normalized();rot=Matrix((u,W,v)).transposed().to_euler('XYZ')
  for i in range(nu):
    for j in range(nv):
      if R.random()>fill:continue
      a=(i+.5+R.uniform(-.2,.2))/nu*lu;e=(j+.5+R.uniform(-.2,.2))/nv*lv;w=min(R.uniform(*sz),lu/nu*.95);d=min(R.uniform(*sz),lv/nv*.95);h=R.uniform(lo,hi);p=P0+u*a+v*e+W*(h/2-.1);m=R.choice(ms);q=R.random()
      if q<.62:
        box(m,(w,h,d),p,rot,.12,mir,R.uniform(.7,1.35))
        if q<.2:
          for t in(-.3,0,.3):box(2,(w*.8,.12,d*.12),P0+u*a+v*(e+t*d)+W*(h-.05),rot,0,mir)
      elif q<.80:
        c=cyl(m,min(w,d)*.42,h,(0,0,0),'z',14,b=.1,mir=False);c.data.transform(Matrix.Translation(p)@Matrix((u,v,W)).transposed().to_4x4())
        if mir:t=c.modifiers.new('m','MIRROR');t.use_axis[0]=True
      else:
        pipe(2,[p-u*w*.5,p+u*w*.5],h*.25,8,mir,R.uniform(.8,1.3))
  for k in range(pipes):
    e=R.uniform(.08,.92)*lv;r=R.uniform(.18,.42);pipe(R.choice((2,2,7)) if r<.3 else 2,[P0+v*e+W*(r+.2),P0+u*lu*.33+v*(e+R.uniform(-1,1))+W*(r+.2),P0+u*lu*.66+v*(e+R.uniform(-1,1))+W*(r+.2),P0+u*lu+v*e+W*(r+.2)],r,8,mir)
def windows(P0,U,n,W,s=(.9,.5),m=4,mir=False,p=.72,rows=1,V=(0,1.6,0)):
  P0,U,V,W=Vector(P0),Vector(U),Vector(V),Vector(W).normalized();u=U.normalized();v=W.cross(u);rot=Matrix((u,v,W)).transposed().to_euler('XYZ')
  for j in range(rows):
    for i in range(n):
      if R.random()<p:box(m if R.random()<.86 else 5,(s[0],s[1],.16),P0+U*((i+.5)/n)+V*j,rot,0,mir,R.uniform(.55,1.1))
# ---- the hull's cross section, half of it from the spine to the keel, by station
ST=[(-114,46,24,20),(-60,50,30,30),(20,52,31,36),(100,48,29,36),(160,41,26,31),(206,30,20,23)]
def prof(z,g=0):
  for (z0,*a),(z1,*b) in zip(ST,ST[1:]):
    if z<=z1 or z1==ST[-1][0]:t=max(0,min(1,(z-z0)/(z1-z0)));w,t_,k=[p+(q-p)*t for p,q in zip(a,b)];break
  P=[(0,t_),(.42*w,t_),(.74*w,.80*t_),(.98*w,.36*t_),(w,.02*t_),(.93*w,-.34*k),(.62*w,-.86*k),(.30*w,-k),(0,-k)]
  return [(x+(g*.55 if x>.7*w else g*.35 if x>.4*w else 0)*1,y+(g if y>.5*t_ else -g if y<-.5*k else 0)) for x,y in P]
def plate(i0,i1,z0,z1,g=3.,th=2.2,m=0,nz=4,c=None,b=.28,p=.3,mir=True,d=.4):
  """one shell of armour standing off the inner hull, with sunk and raised panels"""
  bm=bmesh.new();G=[];I=[]
  for j in range(nz+1):
    z=z0+(z1-z0)*j/nz;O=prof(z,g);Q=prof(z,g-th);G.append([bm.verts.new((*O[i],z)) for i in range(i0,i1+1)]);I.append([bm.verts.new((*Q[i],z)) for i in range(i0,i1+1)])
  F=[]
  for j in range(nz):
    for i in range(i1-i0):F.append(bm.faces.new((G[j][i],G[j][i+1],G[j+1][i+1],G[j+1][i])));bm.faces.new((I[j][i],I[j+1][i],I[j+1][i+1],I[j][i+1]))
    bm.faces.new((G[j][0],G[j+1][0],I[j+1][0],I[j][0]));bm.faces.new((G[j][-1],I[j][-1],I[j+1][-1],G[j+1][-1]))
  for i in range(i1-i0):bm.faces.new((G[0][i],I[0][i],I[0][i+1],G[0][i+1]));bm.faces.new((G[-1][i],G[-1][i+1],I[-1][i+1],I[-1][i]))
  bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
  for f in F:
    if R.random()<p and f.calc_area()>30:
      t=min(1.6,math.sqrt(f.calc_area())*.14);bmesh.ops.inset_individual(bm,faces=[f],thickness=t,use_even_offset=True);bmesh.ops.inset_individual(bm,faces=[f],thickness=.18,depth=-d if R.random()<.65 else d)
  return put(bm,m,c,b=b,mir=mir)
exec(open(os.path.join(HERE,'eclipse_parts.py')).read())
# ---- light in the corners, then the pack
def mesh_of(n):
  dg=bpy.context.evaluated_depsgraph_get();P=[];Q=[];C=[];M=[];I=[]
  for o in OBJ[n]:
    e=o.evaluated_get(dg);me=e.to_mesh();bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=bm.faces) if len(o.modifiers) and o.modifiers[0].type=='MIRROR' else None;bmesh.ops.triangulate(bm,faces=bm.faces)
    k=[x for x in bm.edges if len(x.link_faces)==2 and x.calc_face_angle(0)>math.radians(32)];bmesh.ops.split_edges(bm,edges=k);bm.normal_update();bm.verts.ensure_lookup_table();bm.verts.index_update();b=len(P)
    for v in bm.verts:P.append(v.co[:]);Q.append(v.normal[:]);C.append(o['c'][:]);M.append(o['m'])
    for f in bm.faces:I+=[b+v.index for v in f.verts]
    bm.free();e.to_mesh_clear()
  return np.array(P),np.array(Q),np.array(C),np.array(M),np.array(I).reshape(-1,3)
def shade(a):
  P,Q,far,rays=a;out=[];g=(1+5**.5)/2;H=[]
  for i in range(rays):z=math.sqrt((i+.5)/rays);r=math.sqrt(1-z*z);t=2*PI*i/g;H.append(Vector((r*math.cos(t),r*math.sin(t),z)))
  for p,q in zip(P,Q):
    q=Vector(q)
    if q.length<.5:out.append(1.);continue
    M=q.to_track_quat('Z','Y').to_matrix();o=Vector(p)+q*.06;s=0
    for h in H:
      t=BV.ray_cast(o,M@h,far)
      if t[0] is not None:s+=(1-t[3]/far)**1.2
    out.append(1-s/rays)
  return out
def bake(names,occ,far,rays=40):
  global BV;D={n:mesh_of(n) for n in set(names)|set(occ)};V=[];F=[];b=0
  for n in occ:P=D[n][0];V.append(P);F.append(D[n][4]+b);b+=len(P)
  BV=BVHTree.FromPolygons(np.concatenate(V).tolist(),np.concatenate(F).tolist());out={}
  with mp.get_context('fork').Pool(4) as pool:
    for n in names:
      P,Q,C,M,I=D[n];K=[(P[i:i+1500],Q[i:i+1500],far,rays) for i in range(0,len(P),1500)];ao=np.array(sum(pool.map(shade,K),[]));out[n]=(P,Q,C,M,I,ao);print(n,'verts',len(P),'tris',len(I),flush=True)
  return out
def pack(D,scale):
  out={}
  for n,(P,Q,C,M,I,ao) in D.items():
    assert len(P)<65536,(n,len(P));p=np.round(P*1000/scale);assert abs(p).max()<32767,n;f=lambda x:base64.b64encode(x.tobytes()).decode()
    out[n]=dict(p=f(p.astype('<i2')),n=f(np.concatenate([np.round(np.clip(Q,-1,1)*127).astype('i1'),np.clip(ao*255,0,255).round().astype('u1')[:,None].view('i1')],1)),c=f(np.concatenate([np.clip(C,0,1)**.5*255,M[:,None]],1).round().astype('u1')),i=f(I.ravel().astype('<u2')))
  return out
BODY=['bow','house','hull','spine','flank','keel','aft'];SHIP=BODY+['ring'];CAT=['track','sled','shield','lift','well','shaft']
if A[1]=='pack':
  O=pack(bake(BODY,BODY,26),20);O.update(pack(bake(['ring'],['ring'],18),20))
  for n in CAT:O.update(pack(bake([n],[n],9),20))
  f=os.path.join(HERE,'../../js/eclipsepack.js');open(f,'w').write('window.ECLIPSEPACK='+json.dumps(O,separators=(',',':'))+';');os.system(f'{sys.executable} {HERE}/vkzip.py {f}')
else:
  MT={}
  def mk(m,c):
    k=(m,tuple(round(q,3) for q in c))
    if k in MT:return MT[k]
    x=bpy.data.materials.new('p');x.use_nodes=True;b=x.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*[min(q,1) for q in c],1);rg,me={0:(.45,.1),1:(.4,.2),2:(.4,.8),3:(.6,.4),6:(.85,0),7:(.35,.8),8:(.5,.6),9:(.6,0)}.get(m,(.5,0));b.inputs['Roughness'].default_value=rg;b.inputs['Metallic'].default_value=me
    if m in(4,5,10,11):b.inputs['Emission Color'].default_value=(*c,1);b.inputs['Emission Strength'].default_value=3
    MT[k]=x;return x
  show=SHIP+['track'] if A[1]=='look' else A[4].split(',')
  for n,L in OBJ.items():
    for o in L:
      o.data.materials.append(mk(o['m'],o['c'][:]));o.hide_render=n not in show
      if n=='ring':o.location=(0,-3,74.8)
  w=bpy.data.worlds.new('w');SC.world=w;w.use_nodes=True;b=w.node_tree.nodes['Background'];b.inputs[0].default_value=(.10,.16,.28,1);b.inputs[1].default_value=.9
  l=bpy.data.lights.new('s','SUN');l.energy=4.5;l.angle=.01;lo=bpy.data.objects.new('s',l);lo.rotation_euler=Vector((-.62,-.52,-.42)).to_track_quat('-Z','Y').to_euler();SC.collection.objects.link(lo)
  V_=[((-420,150,-520),(0,10,-60),35),((330,90,420),(0,10,-20),35),((-60,36,-250),(6,30,-90),24),((-190,-70,-60),(0,0,60),28)] if A[1]=='look' else [tuple(eval(A[3]))]
  SC.render.engine='CYCLES';SC.cycles.samples=12;SC.cycles.use_denoising=False;SC.render.resolution_x,SC.render.resolution_y=1100,620;SC.render.image_settings.file_format='JPEG';SC.view_settings.view_transform='AgX';SC.cycles.max_bounces=3
  for i,(cam,look,lens) in enumerate(V_):
    c=bpy.data.cameras.new('c');c.lens=lens;c.clip_end=5000;co=bpy.data.objects.new('c',c);d=Vector(look)-Vector(cam);z=-d.normalized();x=Vector((0,1,0)).cross(z).normalized();y=z.cross(x);co.matrix_world=Matrix.Translation(cam)@Matrix((x,y,z)).transposed().to_4x4();SC.collection.objects.link(co);SC.camera=co;SC.render.filepath=A[2].replace('.jpg',f'{i}.jpg');bpy.ops.render.render(write_still=True)
