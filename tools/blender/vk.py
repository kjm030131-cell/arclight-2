# vk.py : small vertex-painted models for things seen in thousands: vehicles and street furniture. Shape in Blender, light baked into the corners,
# one number per corner says what it is made of (0 paint, 1 glass, 2 rubber and dark trim, 3 metal, 4 head lamp, 5 tail lamp, 6 plain, 7 sign that glows)
import bpy,bmesh,math,json,base64,sys,numpy as np
from mathutils import Vector,Matrix,Euler
from mathutils.bvhtree import BVHTree
PI=math.pi;bpy.ops.wm.read_factory_settings(use_empty=True);SC=bpy.context.scene;OBJ={}
def lin(h):
  c=[int(h[i:i+2],16)/255 for i in(1,3,5)];return tuple(x/12.92 if x<.04045 else((x+.055)/1.055)**2.4 for x in c)
def put(n,bm,col,m,loc=(0,0,0),rot=(0,0,0),b=0,seg=1,ang=35,sub=0,flat=False,mir=False):
  bm.normal_update();bmesh.ops.recalc_face_normals(bm,faces=bm.faces);me=bpy.data.meshes.new(n);bm.to_mesh(me);bm.free();me.transform(Matrix.Translation(loc)@Euler(rot,'XYZ').to_matrix().to_4x4())
  o=bpy.data.objects.new(n,me);SC.collection.objects.link(o);o['c']=[*(lin(col) if isinstance(col,str) else col)];o['m']=m
  if mir:
    q=o.modifiers.new('m','MIRROR');q.use_axis[0]=True
  if b:
    q=o.modifiers.new('b','BEVEL');q.width=b;q.segments=seg;q.limit_method='ANGLE';q.angle_limit=math.radians(ang);q.use_clamp_overlap=True
  if sub:
    q=o.modifiers.new('s','SUBSURF');q.levels=q.render_levels=sub
  me.polygons.foreach_set('use_smooth',[not flat]*len(me.polygons));OBJ.setdefault(n,[]).append(o);return o
def box(n,c,m,s,loc,rot=(0,0,0),b=.02,seg=1,mir=False):
  bm=bmesh.new();bmesh.ops.create_cube(bm,size=1);bmesh.ops.scale(bm,vec=s,verts=bm.verts);return put(n,bm,c,m,loc,rot,min(b,min(s)*.4),seg,mir=mir)
def cyl(n,c,m,r,h,loc,axis='z',k=14,b=0,r2=None,rot=None,mir=False,cap=True):
  bm=bmesh.new();bmesh.ops.create_cone(bm,cap_ends=cap,segments=k,radius1=r,radius2=r if r2 is None else r2,depth=h);return put(n,bm,c,m,loc,{'z':(0,0,0),'x':(0,PI/2,0),'y':(PI/2,0,0)}[axis] if rot is None else rot,b,1,mir=mir)
def poly(n,c,m,P,z0,z1,axis='z',b=.01,mir=False,loc=(0,0,0)):
  """outline pushed from z0 to z1. axis x: outline is (z,y)"""
  bm=bmesh.new();f=(lambda u,v,w:(u,v,w)) if axis=='z' else (lambda u,v,w:(w,v,u));A=[bm.verts.new(f(u,v,z0)) for u,v in P];B=[bm.verts.new(f(u,v,z1)) for u,v in P];k=len(P);bm.faces.new(A);bm.faces.new(B)
  for i in range(k):bm.faces.new((A[i],A[(i+1)%k],B[(i+1)%k],B[i]))
  return put(n,bm,c,m,loc,(0,0,0),b,1,mir=mir)
def strip(n,c,m,P,w,t,up=(0,1,0)):
  """a flat bar along points"""
  bm=bmesh.new();R=[]
  for i,p in enumerate(P):
    a=Vector(P[max(i-1,0)]);b=Vector(P[min(i+1,len(P)-1)]);d=(b-a).normalized();s=d.cross(Vector(up)).normalized();u=s.cross(d);p=Vector(p);R.append([bm.verts.new(p+s*x*w/2+u*y*t/2) for x,y in((-1,-1),(1,-1),(1,1),(-1,1))])
  for A,B in zip(R,R[1:]):
    for i in range(4):bm.faces.new((A[i],A[(i+1)%4],B[(i+1)%4],B[i]))
  bm.faces.new(R[0]);bm.faces.new(R[-1]);return put(n,bm,c,m,flat=True)
def bake(n,ground=True,rays=96,dist=2.2,angle=38):
  dg=bpy.context.evaluated_depsgraph_get();V=[];F=[];C=[];M=[]
  P=[];N=[];col=[];mt=[];idx=[]
  parts=[]
  for o in OBJ[n]:
    e=o.evaluated_get(dg);me=e.to_mesh();bm=bmesh.new();bm.from_mesh(me);bmesh.ops.triangulate(bm,faces=bm.faces);bmesh.ops.split_edges(bm,edges=[x for x in bm.edges if len(x.link_faces)==2 and x.calc_face_angle(0)>math.radians(angle)]);bm.normal_update();bm.verts.ensure_lookup_table()
    fm=bm.faces.layers.int.get('mt');fc=bm.faces.layers.int.get('ci');v0=len(V)
    if fm: # one skin of several stuffs: cut along the borders
      bmesh.ops.split_edges(bm,edges=[x for x in bm.edges if len(x.link_faces)==2 and x.link_faces[0][fm]!=x.link_faces[1][fm]]);
      nn={v:v.normal.copy() for v in bm.verts}
    bm.normal_update();bm.verts.ensure_lookup_table();bm.verts.index_update()
    b0=len(P);parts.append((o,b0));kk={}
    for v in bm.verts:
      m=o['m'];c=o['c']
      if fm and v.link_faces:m=v.link_faces[0][fm];c=PAL[m]
      P.append(v.co.copy());N.append(v.normal.copy());col.append(tuple(c));mt.append(m)
    for f in bm.faces:idx+=[b0+v.index for v in f.verts]
    bm.free();e.to_mesh_clear()
  # seams inside one skin keep a common normal so the light runs on across them
  key={}
  for i,(p,q) in enumerate(zip(P,N)):key.setdefault((round(p.x,3),round(p.y,3),round(p.z,3)),[]).append(i)
  N2=[q.copy() for q in N]
  for L in key.values():
    if len(L)>1:
      for i in L:
        s=Vector()
        for j in L:
          if N[i].dot(N[j])>math.cos(math.radians(angle)):s+=N[j]
        N2[i]=s.normalized() if s.length>1e-6 else N[i]
  N=N2;T=[tuple(idx[i:i+3]) for i in range(0,len(idx),3)];pv=[tuple(p) for p in P]
  if WALL and n not in('hut',): # what hangs on a wall is shaded by the wall
    k=len(pv);pv+=[(-60,-60,-.002),(60,-60,-.002),(60,60,-.002),(-60,60,-.002)];T=T+[(k,k+1,k+2),(k,k+2,k+3)]
  if ground and not(WALL and n not in('lobby','porch','hut','shopa','shopb','shopc','shopd')):
    k=len(pv);pv+=[(-60,-.005,-60),(60,-.005,-60),(60,-.005,60),(-60,-.005,60)];T=T+[(k,k+1,k+2),(k,k+2,k+3)]
  bv=BVHTree.FromPolygons(pv,T);ao=[];g=(1+5**.5)/2
  H=[]
  for i in range(rays):
    z=math.sqrt((i+.5)/rays);r=math.sqrt(1-z*z);a=2*PI*i/g;H.append(Vector((r*math.cos(a),r*math.sin(a),z)))
  for p,q in zip(P,N):
    if q.length<.5:ao.append(1);continue
    M3=q.to_track_quat('Z','Y').to_matrix();o=p+q*.012;s=0
    for h in H:
      t=bv.ray_cast(o,M3@h,dist)
      if t[0] is not None:s+=(1-t[3]/dist)**1.5
    ao.append(1-s/rays)
  P,N,col,mt,ao,idx=weld(P,N,col,mt,ao,idx)
  return dict(P=np.array([tuple(p) for p in P]),N=np.array([tuple(q) for q in N]),C=np.array(col,float),M=np.array(mt),A=np.array(ao),I=np.array(idx))
def weld(P,N,C,M,A,I):
  at={};mp=[];keep=[]
  for i in range(len(P)):
    k=(round(P[i].x*500),round(P[i].y*500),round(P[i].z*500),round(N[i].x*12),round(N[i].y*12),round(N[i].z*12),tuple(round(c,3) for c in C[i]),M[i])
    if k not in at:at[k]=len(keep);keep.append(i)
    mp.append(at[k])
  T=[]
  for a,b,c in zip(I[::3],I[1::3],I[2::3]):
    t=(mp[a],mp[b],mp[c])
    if len(set(t))==3:T+=t
  g=lambda L:[L[i] for i in keep];return g(P),g(N),g(C),g(M),g(A),T
PAL={};WALL=0
def pack(n,D):
  p=np.round(D['P']*1000).astype('<i2') if abs(D['P']).max()<32 else None;q=np.round(np.clip(D['N'],-1,1)*127).astype('i1');c=np.clip(D['C'],0,1)**.5*255;r=np.concatenate([c,D['M'][:,None]],1).round().astype('u1')
  a=np.clip(D['A']*255,0,255).round().astype('u1')[:,None];n4=np.concatenate([q,a.view('i1')],1);i=D['I'].astype('<u2')
  assert len(p)<65536;f=lambda x:base64.b64encode(x.tobytes()).decode();print(n,'verts',len(p),'tris',len(i)//3);return dict(p=f(p),n=f(n4),c=f(r),i=f(i))
def save(names,path,var,**k):
  out={n:pack(n,bake(n,**k)) for n in names};s=f'window.{var}='+json.dumps(out,separators=(',',':'))+';';open(path,'w').write(s);print(path,len(s))

def preview(names,out,step=4.2,cam=(9,5,-11),look=(0,1,0),paint=((.5,.03,.02),(.7,.71,.72),(.02,.05,.12),(.6,.6,.58),(.03,.03,.035),(.05,.2,.4)),res=(1600,620),lens=40,stand=None):
  """a quick look with real light, to judge the shape before it goes in the game"""
  for o in list(SC.collection.objects):o.hide_render=True
  mats=[]
  def mk(m,c,rg,mt,em=0):
    x=bpy.data.materials.new('p');x.use_nodes=True;b=x.node_tree.nodes['Principled BSDF'];t=x.node_tree;a=t.nodes.new('ShaderNodeVertexColor');a.layer_name='C';t.links.new(a.outputs[0],b.inputs['Base Color']);b.inputs['Roughness'].default_value=rg;b.inputs['Metallic'].default_value=mt
    if em:t.links.new(a.outputs[0],b.inputs['Emission Color']);b.inputs['Emission Strength'].default_value=em
    return x
  MT=[mk(0,0,.25,.1),mk(1,0,.05,.2),mk(2,0,.7,0),mk(3,0,.3,.9),mk(4,0,.1,0,.6),mk(5,0,.2,0,.8),mk(6,0,.7,0),mk(7,0,.5,0,1),mk(8,0,.8,0),mk(9,0,.9,0)]
  for k,n in enumerate(names):
    D=bake(n);me=bpy.data.meshes.new(n);me.from_pydata([tuple(p) for p in D['P']],[],[tuple(D['I'][i:i+3]) for i in range(0,len(D['I']),3)]);C=D['C'].copy();pc=np.array(paint[k%len(paint)]);C[(D['M']==0)|(D['M']==8)]*=pc;C*=D['A'][:,None];L=me.color_attributes.new('C','FLOAT_COLOR','POINT');L.data.foreach_set('color',np.concatenate([C,np.ones((len(C),1))],1).ravel())
    for m in MT:me.materials.append(m)
    me.polygons.foreach_set('material_index',[int(D['M'][D['I'][i]]) for i in range(0,len(D['I']),3)]);me.polygons.foreach_set('use_smooth',[True]*len(me.polygons));me.normals_split_custom_set_from_vertices([tuple(q) for q in D['N']])
    o=bpy.data.objects.new(n,me);o.location=((k-(len(names)-1)/2)*step,0,0)
    if stand:o.rotation_euler=(-PI/2,0,0);o.scale=(stand[0],stand[1],stand[2]);o.location.y=stand[2]/2+.1
    SC.collection.objects.link(o)
  bpy.ops.mesh.primitive_plane_add(size=200);p=bpy.context.object;p.rotation_euler=(PI/2,0,0);p.data.materials.append(bpy.data.materials.new('g'))
  w=bpy.data.worlds.new('w');SC.world=w;w.use_nodes=True;b=w.node_tree.nodes['Background'];b.inputs[0].default_value=(.55,.68,.85,1);b.inputs[1].default_value=.7
  l=bpy.data.lights.new('s','SUN');l.energy=3.2;l.angle=.02;lo=bpy.data.objects.new('s',l);lo.rotation_euler=(Vector((-.5,-.9,.55))).to_track_quat('-Z','Y').to_euler();SC.collection.objects.link(lo)
  c=bpy.data.cameras.new('c');c.lens=lens;co=bpy.data.objects.new('c',c);co.location=cam;d=Vector(look)-Vector(cam);z=-d.normalized();x=Vector((0,1,0)).cross(z).normalized();y=z.cross(x);co.matrix_world=Matrix.Translation(cam)@Matrix((x,y,z)).transposed().to_4x4();SC.collection.objects.link(co);SC.camera=co
  SC.render.engine='CYCLES';SC.cycles.samples=24;SC.cycles.use_denoising=False;SC.render.resolution_x,SC.render.resolution_y=res;SC.render.image_settings.file_format='JPEG';SC.view_settings.view_transform='AgX';SC.render.filepath=out;bpy.ops.render.render(write_still=True)
