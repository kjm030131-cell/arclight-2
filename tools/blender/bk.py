# bk.py : hard-surface modelling helpers for Blender (bpy as a module). Meshes are written straight in the game's axes: x right, y up, -z ahead
import bpy,bmesh,math,numpy as np
from mathutils import Matrix,Vector,Euler
PI=math.pi
bpy.ops.wm.read_factory_settings(use_empty=True)
SC=bpy.context.scene;PARTS={}
MATS={}
def mat(n,col,rough,metal,wear=.5,grime=.5,bare=(.42,.43,.44)):MATS[n]=dict(col=col,rough=rough,metal=metal,wear=wear,grime=grime,bare=bare);return n
def put(part,bm,m,loc=(0,0,0),rot=(0,0,0),bevel=.01,seg=2,ang=35,smooth=True):
  me=bpy.data.meshes.new(part);bm.normal_update();bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(me);bm.free();o=bpy.data.objects.new(part,me);SC.collection.objects.link(o)
  M=Matrix.Translation(loc)@Euler(rot,'XYZ').to_matrix().to_4x4();me.transform(M)
  if bevel:
    b=o.modifiers.new('b','BEVEL');b.width=bevel;b.segments=seg;b.limit_method='ANGLE';b.angle_limit=math.radians(ang);b.harden_normals=False;b.use_clamp_overlap=True
  if smooth:me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
  o['mt']=m;PARTS.setdefault(part,[]).append(o);return o
def box(p,m,s,loc,rot=(0,0,0),b=.012,seg=2):
  bm=bmesh.new();bmesh.ops.create_cube(bm,size=1);bmesh.ops.scale(bm,vec=s,verts=bm.verts);return put(p,bm,m,loc,rot,min(b,min(s)*.45),seg)
def cyl(p,m,r,h,loc,axis='z',n=24,b=.008,r2=None,rot=None):
  bm=bmesh.new();bmesh.ops.create_cone(bm,cap_ends=True,segments=n,radius1=r,radius2=r if r2 is None else r2,depth=h);R={'z':(0,0,0),'x':(0,PI/2,0),'y':(PI/2,0,0)}[axis] if rot is None else rot;return put(p,bm,m,loc,R,min(b,h*.4,r*.4),2,ang=40)
def prism(p,m,poly,z0,z1,loc=(0,0,0),rot=(0,0,0),b=.012,seg=2):
  bm=bmesh.new();a=[bm.verts.new((x,y,z0)) for x,y in poly];c=[bm.verts.new((x,y,z1)) for x,y in poly];n=len(poly);bm.faces.new(a);bm.faces.new(c)
  for i in range(n):bm.faces.new((a[i],a[(i+1)%n],c[(i+1)%n],c[i]))
  return put(p,bm,m,loc,rot,b,seg,ang=25)
def ring(p,m,O,I,z0,z1,b=.012,seg=2):
  bm=bmesh.new();V=[[bm.verts.new((x,y,z)) for x,y in L] for L,z in((O,z0),(I,z0),(I,z1),(O,z1))];n=len(O)
  for k in range(4):
    A,B=V[k],V[(k+1)%4]
    for i in range(n):bm.faces.new((A[i],A[(i+1)%n],B[(i+1)%n],B[i]))
  return put(p,bm,m,bevel=b,seg=seg,ang=25)
def tray(p,m,poly,depth,z,inset=.05,floor=.6,loc=(0,0,0),rot=(0,0,0),b=.01):
  """a pressed pan: raised lip round a sunk floor"""
  bm=bmesh.new();f=bm.faces.new([bm.verts.new((x,y,0)) for x,y in poly]);bmesh.ops.recalc_face_normals(bm,faces=[f])
  if f.normal.z<0:f.normal_flip()
  e=bmesh.ops.extrude_face_region(bm,geom=[f]);v=[q for q in e['geom'] if isinstance(q,bmesh.types.BMVert)];bmesh.ops.translate(bm,vec=(0,0,depth),verts=v);t=[q for q in e['geom'] if isinstance(q,bmesh.types.BMFace)][0]
  bmesh.ops.inset_individual(bm,faces=[t],thickness=inset);bmesh.ops.inset_individual(bm,faces=[t],thickness=inset*.35);bmesh.ops.translate(bm,vec=(0,0,-depth*floor),verts=list(t.verts))
  return put(p,bm,m,(loc[0],loc[1],loc[2]+z),rot,b,2,ang=20)
def tube(p,m,pts,r,n=10,k=8,b=0):
  P=[Vector(q) for q in pts];L=[]
  for i in range(len(P)-1):
    a,b0,c,d=P[max(i-1,0)],P[i],P[i+1],P[min(i+2,len(P)-1)]
    for j in range(k):
      t=j/k;L.append(.5*((2*b0)+(c-a)*t+(2*a-5*b0+4*c-d)*t*t+(3*b0-a-3*c+d)*t**3))
  L.append(P[-1]);bm=bmesh.new();R=[];up=Vector((.13,.31,.94)).normalized()
  for i,q in enumerate(L):
    d=(L[min(i+1,len(L)-1)]-L[max(i-1,0)]).normalized();u=d.cross(up).normalized();w=d.cross(u);R.append([bm.verts.new(q+(u*math.cos(a)+w*math.sin(a))*r) for a in np.arange(n)/n*2*PI])
  for A,B in zip(R,R[1:]):
    for i in range(n):bm.faces.new((A[i],A[(i+1)%n],B[(i+1)%n],B[i]))
  bm.faces.new(R[0]);bm.faces.new(R[-1]);return put(p,bm,m,bevel=0)
FONT=None
def text(p,m,s,h,loc,rot=(0,0,0),d=.0015,align='CENTER'):
  global FONT
  if not FONT:FONT=bpy.data.fonts.load('/tmp/ptd/package/dist/public/static/Pretendard-Bold.otf')
  c=bpy.data.curves.new('t','FONT');c.body=s;c.font=FONT;c.size=h;c.extrude=d;c.align_x=align;c.align_y='CENTER';c.resolution_u=2;o=bpy.data.objects.new('t',c);SC.collection.objects.link(o);dg=bpy.context.evaluated_depsgraph_get();me=bpy.data.meshes.new_from_object(o.evaluated_get(dg));bpy.data.objects.remove(o)
  bm=bmesh.new();bm.from_mesh(me);return put(p,bm,m,loc,rot,0,smooth=False)
def crect(hx,hy,c,cy=0,c2=None):
  c2=c if c2 is None else c2;return [(hx,cy-hy+c2),(hx,cy+hy-c),(hx-c,cy+hy),(-hx+c,cy+hy),(-hx,cy+hy-c),(-hx,cy-hy+c2),(-hx+c2,cy-hy),(hx-c2,cy-hy)]
def screw(p,m,x,y,z,r=.018,d=1):cyl(p,m,r,.014,(x,y,z+.005*d),'z',10,.003);cyl(p,m,r*.55,.004,(x,y,z+.0125*d),'z',6,.0)
def shader(name,q,mode):
  """mode col|orm : everything goes out as light, so that one pass writes it"""
  m=bpy.data.materials.new(name+mode);m.use_nodes=True;t=m.node_tree;N=t.nodes;N.clear();lk=t.links.new
  def n(k,**a):
    o=N.new('ShaderNode'+k)
    for i,v in a.items():setattr(o,i,v)
    return o
  out=n('OutputMaterial');em=n('Emission');lk(em.outputs[0],out.inputs[0]);geo=n('NewGeometry');co=n('TexCoord')
  # edges: where a rounded normal leaves the flat one
  bv=n('Bevel',samples=8);bv.inputs['Radius'].default_value=.018;dt=n('VectorMath',operation='DOT_PRODUCT');lk(bv.outputs[0],dt.inputs[0]);lk(geo.outputs['Normal'],dt.inputs[1])
  no=n('TexNoise');no.inputs['Scale'].default_value=9;no.inputs['Detail'].default_value=8;no.inputs['Roughness'].default_value=.68;lk(co.outputs['Object'],no.inputs['Vector'])
  fn=n('TexNoise');fn.inputs['Scale'].default_value=60;fn.inputs['Detail'].default_value=4;lk(co.outputs['Object'],fn.inputs['Vector'])
  def ma(op,a,b,c=None,cl=False):
    o=n('Math',operation=op,use_clamp=cl)
    for i,v in enumerate((a,b,c)):
      if v is None:continue
      if hasattr(v,'node'):lk(v,o.inputs[i])
      else:o.inputs[i].default_value=v
    return o.outputs[0]
  def ss(x,a,b):
    o=n('MapRange',interpolation_type='SMOOTHSTEP');lk(x,o.inputs[0]);o.inputs[1].default_value=a;o.inputs[2].default_value=b;return o.outputs[0]
  edge=ma('SUBTRACT',1,dt.outputs['Value']);w=ma('MULTIPLY',ss(ma('ADD',ma('MULTIPLY',edge,2.2),ma('MULTIPLY',no.outputs[0],.75)),.62-.16*q['wear'],.70-.10*q['wear']),q['wear'] and 1.);w=ma('MULTIPLY',w,ss(edge,.012,.05))
  scr=ma('MULTIPLY',ss(fn.outputs[0],.70,.74),ss(no.outputs[0],.55,.62));w=ma('MAXIMUM',w,ma('MULTIPLY',scr,.8*q['wear']))
  ao=n('AmbientOcclusion',samples=8);ao.inputs['Distance'].default_value=.22;gr=ma('MULTIPLY',ss(ma('ADD',ma('SUBTRACT',1,ao.outputs['AO']),ma('MULTIPLY',ma('SUBTRACT',no.outputs[0],.5),.9)),.18,.75),q['grime'])
  def mix(a,b,f):
    o=n('Mix',data_type='RGBA')
    for i,v in((6,a),(7,b)):
      if hasattr(v,'node'):lk(v,o.inputs[i])
      else:o.inputs[i].default_value=(*v,1)
    lk(f,o.inputs[0]) if hasattr(f,'node') else setattr(o.inputs[0],'default_value',f);return o.outputs[2]
  if mode=='col':
    c=q['col'];v=ma('ADD',.90,ma('MULTIPLY',no.outputs[0],.2));b=mix(tuple(x*.86 for x in c),tuple(min(1,x*1.1) for x in c),no.outputs[0]);b=mix(b,(.03,.026,.022),gr);b=mix(b,q['bare'],w)
    k=n('Mix',data_type='RGBA',blend_type='MULTIPLY');k.inputs[0].default_value=1;lk(b,k.inputs[6]);cc=n('CombineColor');a=ma('POWER',ao.outputs['AO'],.75)
    for i in range(3):lk(a,cc.inputs[i])
    lk(cc.outputs[0],k.inputs[7]);lk(k.outputs[2],em.inputs[0])
  else:
    cc=n('CombineColor');r=ma('ADD',q['rough']-.06,ma('MULTIPLY',no.outputs[0],.12));r=ma('ADD',r,ma('MULTIPLY',gr,.3));r=ma('ADD',ma('MULTIPLY',r,ma('SUBTRACT',1,w)),ma('MULTIPLY',w,.34),cl=True);lk(ao.outputs['AO'],cc.inputs[0]);lk(r,cc.inputs[1]);lk(ma('MAXIMUM',ma('MULTIPLY',w,.9),q['metal']),cc.inputs[2]);lk(cc.outputs[0],em.inputs[0])
  return m
def join(gap=12):
  """all parts into one mesh, each moved well clear of the others so that they do not shade one another"""
  bpy.ops.object.select_all(action='DESELECT');dg=bpy.context.evaluated_depsgraph_get();names=list(PARTS);objs=[]
  mi=list(MATS);sl=[bpy.data.materials.new(k) for k in mi]
  for pi,p in enumerate(names):
    for o in PARTS[p]:
      me=bpy.data.meshes.new_from_object(o.evaluated_get(dg));me.materials.clear()
      for s in sl:me.materials.append(s)
      me.polygons.foreach_set('material_index',[mi.index(o['mt'])]*len(me.polygons));me.transform(Matrix.Translation((pi*gap,0,0)));a=me.attributes.new('part','INT','FACE');a.data.foreach_set('value',[pi]*len(me.polygons));q=bpy.data.objects.new('j',me);SC.collection.objects.link(q);objs.append(q)
  for q in objs:q.select_set(True)
  bpy.context.view_layer.objects.active=objs[0];bpy.ops.object.join();J=bpy.context.object
  for p in names:
    for o in PARTS[p]:o.hide_render=True
  m=J.modifiers.new('w','WEIGHTED_NORMAL');m.keep_sharp=True;m.weight=80;bpy.ops.object.modifier_apply(modifier='w')
  t=J.modifiers.new('t','TRIANGULATE');t.keep_custom_normals=True if hasattr(t,'keep_custom_normals') else None;bpy.ops.object.modifier_apply(modifier='t');return J,names
def unwrap(J,margin=.0012,ang=50):
  bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.smart_project(angle_limit=math.radians(ang),island_margin=margin,area_weight=0,correct_aspect=False,scale_to_bounds=False);bpy.ops.object.mode_set(mode='OBJECT')
def bake(J,size,out,spp=24,normal=True):
  SC.render.engine='CYCLES';SC.cycles.device='CPU';SC.cycles.samples=spp;SC.cycles.use_denoising=False;SC.render.bake.margin=6;SC.view_settings.view_transform='Raw' if 0 else SC.view_settings.view_transform
  for mode,typ,sp in(('col','EMIT','sRGB'),('orm','EMIT','Non-Color'))+((('nrm','NORMAL','Non-Color'),) if normal else ()):
    sz=size if mode=='col' else size//2 if mode=='orm' else size;im=bpy.data.images.new(mode,sz,sz,alpha=False,float_buffer=False);im.colorspace_settings.name=sp
    for i,(k,q) in enumerate(MATS.items()):
      if mode=='nrm':
        m=bpy.data.materials.new(k+'n');m.use_nodes=True;b=m.node_tree.nodes.new('ShaderNodeBevel');b.samples=8;b.inputs[0].default_value=.008;m.node_tree.links.new(b.outputs[0],m.node_tree.nodes['Principled BSDF'].inputs['Normal'])
      else:m=shader(k,q,mode)
      t=m.node_tree.nodes.new('ShaderNodeTexImage');t.image=im;m.node_tree.nodes.active=t;J.data.materials[i]=m
    bpy.ops.object.select_all(action='DESELECT');J.select_set(True);bpy.context.view_layer.objects.active=J;bpy.ops.object.bake(type=typ,margin=6);im.filepath_raw=f'{out}_{mode}.png';im.file_format='PNG';im.save()
def dump(J,names,base,gap=12):
  import json
  me=J.data;nf=len(me.polygons);nl=nf*3;v=np.empty(len(me.vertices)*3,'f4');me.vertices.foreach_get('co',v);v=v.reshape(-1,3);li=np.empty(nl,'i4');me.loops.foreach_get('vertex_index',li);nn=np.empty(nl*3,'f4');me.corner_normals.foreach_get('vector',nn);nn=nn.reshape(-1,3);uv=np.empty(nl*2,'f4');me.uv_layers.active.data.foreach_get('uv',uv);uv=uv.reshape(-1,2).copy();uv[:,1]=1-uv[:,1];pa=np.empty(nf,'i4');me.attributes['part'].data.foreach_get('value',pa);pl=np.repeat(pa,3);H=[]
  with open(base+'.bin','wb') as f:
    for i,n in enumerate(names):
      k=pl==i;P=v[li[k]]-np.array([i*gap,0,0],'f4');A=np.concatenate([P,nn[k],uv[k]],1);_,ix,inv=np.unique(np.round(A,4),axis=0,return_index=True,return_inverse=True);A=A[ix].astype('<f4');F=inv.reshape(-1,3).astype('<u4');f.write(A[:,:3].tobytes()+A[:,3:6].tobytes()+A[:,6:].tobytes()+F.tobytes());H.append({'n':n,'v':len(A),'f':len(F),'l':[[10**9,0,0]]});print(n,len(A),len(F))
  json.dump(H,open(base+'.json','w'))
