# ads.py : the pictures on the big boards, photographed in a Blender studio: own products, no maker's shape. python ads.py <out dir> [names]; then adpack.py -> js/adpack.js
import sys,os,math,random;HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,HERE)
import bpy,bmesh;from mathutils import Vector,Matrix
PI=math.pi;OUT=sys.argv[1];ONLY=sys.argv[2:];sys.argv=sys.argv[:1]
def lin(h):return tuple((c/12.92 if c<.04045 else((c+.055)/1.055)**2.4) for c in (int(h[i:i+2],16)/255 for i in(1,3,5)))
def fresh():
  bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.samples=56;s.cycles.use_denoising=True;s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast';w=bpy.data.worlds.new('w');s.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.5,.55,.6,1);w.node_tree.nodes['Background'].inputs[1].default_value=.18;return s
def mat(c,rough=.4,metal=0,coat=0,trans=0,em=0,bump=0,scale=60,ior=1.45,sheen=0):
  m=bpy.data.materials.new('m');m.use_nodes=True;t=m.node_tree;b=t.nodes['Principled BSDF'];I=b.inputs;c=lin(c) if isinstance(c,str) else c;I['Base Color'].default_value=(*c,1);I['Roughness'].default_value=rough;I['Metallic'].default_value=metal;I['Coat Weight'].default_value=coat;I['Coat Roughness'].default_value=.04;I['Transmission Weight'].default_value=trans;I['IOR'].default_value=ior;I['Sheen Weight'].default_value=sheen
  if em:I['Emission Color'].default_value=(*c,1);I['Emission Strength'].default_value=em
  if bump:n=t.nodes.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=scale;n.inputs['Detail'].default_value=6;u=t.nodes.new('ShaderNodeBump');u.inputs['Strength'].default_value=bump;u.inputs['Distance'].default_value=.02;t.links.new(n.outputs[0],u.inputs['Height']);t.links.new(u.outputs[0],I['Normal'])
  return m
def add(bm,m,smooth=True,sub=0,bev=0,M=None,ang=40):
  me=bpy.data.meshes.new('o');bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(me);bm.free();o=bpy.data.objects.new('o',me);bpy.context.scene.collection.objects.link(o);me.materials.append(m);me.polygons.foreach_set('use_smooth',[smooth]*len(me.polygons))
  if bev:q=o.modifiers.new('b','BEVEL');q.width=bev;q.segments=4;q.limit_method='ANGLE'
  if sub:q=o.modifiers.new('s','SUBSURF');q.levels=q.render_levels=sub
  if M is not None:o.matrix_world=M
  return o
def lathe(P,m,k=96,M=None,sub=0): # outline (radius, height) turned round z
  bm=bmesh.new();R=[[bm.verts.new((r*math.cos(a/k*2*PI),r*math.sin(a/k*2*PI),z)) for a in range(k)] if r>1e-5 else [bm.verts.new((0,0,z))] for r,z in P]
  for A,B in zip(R,R[1:]):
    for i in range(k):
      q=[A[i%len(A)],A[(i+1)%k%len(A)],B[(i+1)%k%len(B)],B[i%len(B)]];q=[v for j,v in enumerate(q) if v not in q[:j]]
      if len(q)>2:bm.faces.new(q)
  return add(bm,m,M=M,sub=sub)
def rbox(s,m,bev,M=None):
  bm=bmesh.new();bmesh.ops.create_cube(bm,size=1);bmesh.ops.scale(bm,vec=s,verts=bm.verts);return add(bm,m,bev=bev,M=M)
def tube(P,r,m,k=20,flat=1,up=(0,1,0),cyc=False): # a round bar along points
  bm=bmesh.new();R=[];n=len(P);P=[Vector(p) for p in P]
  for i,p in enumerate(P):
    d=(P[(i+1)%n if cyc else min(i+1,n-1)]-P[(i-1)%n if cyc else max(i-1,0)]).normalized();x=d.cross(Vector(up)).normalized();y=x.cross(d);R.append([bm.verts.new(p+x*math.cos(a/k*2*PI)*r+y*math.sin(a/k*2*PI)*r*flat) for a in range(k)])
  for A,B in zip(R,R[1:]+(R[:1] if cyc else [])):
    for i in range(k):bm.faces.new((A[i],A[(i+1)%k],B[(i+1)%k],B[i]))
  if not cyc:bm.faces.new(R[0]);bm.faces.new(R[-1])
  return add(bm,m)
def sweep(c,c2=None,y=6,h=14): # the paper roll behind everything
  P=[(-9,0)]+[(y-3+3*math.sin(a/12*PI/2),3-3*math.cos(a/12*PI/2)) for a in range(13)]+[(y,h)];bm=bmesh.new();A=[bm.verts.new((-20,a,b)) for a,b in P];B=[bm.verts.new((20,a,b)) for a,b in P]
  for i in range(len(P)-1):bm.faces.new((A[i],B[i],B[i+1],A[i+1]))
  m=mat(c,.75)
  return add(bm,m)
def light(loc,at,size,power,col=(1,1,1),sy=None):
  l=bpy.data.lights.new('l','AREA');l.energy=power;l.size=size;l.color=col
  if sy:l.shape='RECTANGLE';l.size_y=sy
  o=bpy.data.objects.new('l',l);o.location=loc;o.rotation_euler=(Vector(at)-Vector(loc)).to_track_quat('-Z','Y').to_euler();bpy.context.scene.collection.objects.link(o)
def shoot(n,res,cam,at,lens,f=None):
  s=bpy.context.scene;c=bpy.data.cameras.new('c');c.lens=lens;o=bpy.data.objects.new('c',c);o.location=cam;o.rotation_euler=(Vector(at)-Vector(cam)).to_track_quat('-Z','Y').to_euler();s.collection.objects.link(o);s.camera=o
  if f:c.dof.use_dof=True;c.dof.focus_distance=(Vector(at)-Vector(cam)).length;c.dof.aperture_fstop=f
  s.render.resolution_x,s.render.resolution_y=res;s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=90;s.render.filepath=os.path.join(OUT,n+'.jpg');bpy.ops.render.render(write_still=True)
def phones(): # headphones standing on a stone
  fresh();sweep('#b9ab9a');blk=mat('#1b1c1f',.38,coat=.3);al=mat('#c9ccd0',.22,1);lea=mat('#2a2220',.55,bump=.35,scale=90);cu=mat('#b87a4b',.25,1);st=mat('#8d8478',.85,bump=.9,scale=7)
  P=[(1.12*math.sin(t),0,2.55+1.18*math.cos(t)) for t in [(-1.62+i*3.24/40) for i in range(41)]];tube(P,.05,al,flat=2.6);Q=[(1.03*math.sin(t),0,2.55+1.08*math.cos(t)) for t in [(-.95+i*1.9/30) for i in range(31)]];tube(Q,.085,lea,flat=2.5)
  for s in(-1,1):
    tube([(s*1.12,0,2.66),(s*1.16,0,2.30),(s*1.17,0,2.0)],.045,al,flat=1.6)
    M=Matrix.Translation((s*1.06,0,1.75))@Matrix.Rotation(s*PI/2,4,'Y')@Matrix.Scale(1.18,4,(1,0,0));lathe([(0,.27),(.30,.265),(.48,.24),(.56,.17),(.575,.05),(.56,-.02),(0,-.02)],blk,M=M);lathe([(.33,.266),(.35,.285),(.37,.285),(.39,.258)],cu,M=M);lathe([(.56,-.02),(.60,-.06),(.61,-.17),(.55,-.26),(.44,-.27),(.36,-.20),(.34,-.06),(0,-.05)],lea,M=M)
  lathe([(0,0),(1.72,0),(1.78,.10),(1.74,1.02),(1.66,1.09),(0,1.09)],st,k=64);light((-4,-4,6),(0,0,2),3,520,(1,.93,.84));light((4.5,-2,3.5),(0,0,2),1.2,260,(.8,.9,1),5);light((0,4,7),(0,0,2),2.5,300)
  shoot('tall0',(512,1024),(3.2,-9.6,3.2),(0,0,2.75),52,2.8)
def can():
  fresh();sweep('#0c8f7e');random.seed(4);al=mat('#d7dcdd',.20,1);g=mat('#7fc41f',.24,.75,coat=.8);w=mat('#f4ffe0',.3,.2,coat=.8);dr=mat('#ffffff',.0,trans=1,ior=1.33)
  prof=[(0,.05),(.72,.05),(.80,0),(.92,.10),(1,.26),(1,3.5),(.97,3.62),(.80,3.86),(.79,3.96),(.84,4.0),(.82,4.04),(.77,4.0),(.75,3.88),(0,3.88)];lathe(prof[:5]+[(1,.34)],al);lathe([(1,.34),(1,1.2)],g);lathe([(1,1.2),(1.001,1.26)],al);lathe([(1,1.26),(1,2.9)],w);lathe([(1.001,2.9),(1,2.96)],al);lathe([(1,2.96),(1,3.5)],g);lathe(prof[5:],al)
  bm=bmesh.new();bmesh.ops.create_circle(bm,cap_ends=True,radius=.24,segments=24);add(bm,al,M=Matrix.Translation((0,-.25,3.9)))
  t=bpy.data.curves.new('t','FONT');F=next((p for p in ('/usr/share/fonts/truetype/nanum/NanumGothicExtraBold.ttf','/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc','/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc') if os.path.exists(p)),None)
  for i in range(260):
    a=random.uniform(-2.9,-.2);z=random.uniform(.3,3.5);r=random.choice((.014,.02,.028,.045,.06));bm=bmesh.new();bmesh.ops.create_uvsphere(bm,u_segments=14,v_segments=9,radius=r);add(bm,dr,M=Matrix.Translation((1.0*math.cos(a),1.0*math.sin(a),z))@Matrix.Rotation(a,4,'Z')@Matrix.Diagonal((.55,1,1.15,1)))
  rind=mat('#3f8f12',.35,bump=.4,scale=120,coat=.4);pulp=mat('#b9e04a',.18,coat=1,bump=.5,scale=14);pith=mat('#eef7c8',.5)
  for x,y,z,rx,rz in((-1.35,-.95,.52,1.25,.5),(1.35,-1.1,.5,1.35,-.5),(.55,-1.75,.13,0,0)):
    M=Matrix.Translation((x,y,z))@Matrix.Rotation(rz,4,'Z')@Matrix.Rotation(rx,4,'X');lathe([(0,.10),(.50,.10),(.545,.06),(.545,-.06),(.50,-.10),(0,-.10)],rind,M=M)
    for s in(-1,1):
      lathe([(0,s*.101),(.50,s*.101)],pith,M=M)
      for k in range(9):
        a0=k/9*2*PI+.05;a1=(k+1)/9*2*PI-.05;bm=bmesh.new();P=[(.05*math.cos((a0+a1)/2),.05*math.sin((a0+a1)/2))]+[(.445*math.cos(a0+(a1-a0)*j/8),.445*math.sin(a0+(a1-a0)*j/8)) for j in range(9)];bm.faces.new([bm.verts.new((u,v,s*.112)) for u,v in P]);add(bm,pulp,M=M)
  ice=mat('#eafcff',.03,trans=1,ior=1.31)
  for x,y,r in((-.75,-1.75,.5),(1.9,-.3,.2),(-1.95,-.2,.9),(-.1,-2.3,.25)):rbox((.46,.46,.46),ice,.06,Matrix.Translation((x,y,.24))@Matrix.Rotation(r,4,'Z')@Matrix.Rotation(.12,4,'X'))
  light((-4,-3,5),(0,0,2),2,420,sy=5);light((4,-2.5,3),(0,0,2),1,320,(.9,1,.9),5);light((0,4.5,6),(0,0,1.5),3,420,(.8,1,.7));shoot('tall1',(512,1024),(.5,-11,2.9),(0,-.3,2.75),62,4)
def phone():
  fresh();sweep('#5f7df0');fr=mat('#c7cbd3',.18,1);gl=mat('#05060a',.03,coat=1);M=Matrix.Translation((0,0,2.45))@Matrix.Rotation(.30,4,'Z')@Matrix.Rotation(-.10,4,'X')@Matrix.Rotation(.10,4,'Y')
  rbox((2.0,.20,4.1),fr,.095,M);m=mat('#ffffff',.05,coat=1);t=m.node_tree;b=t.nodes['Principled BSDF'];tc=t.nodes.new('ShaderNodeTexCoord');sp=t.nodes.new('ShaderNodeTexNoise');sp.inputs['Scale'].default_value=.55;sp.inputs['Distortion'].default_value=2.2;cr=t.nodes.new('ShaderNodeValToRGB');E=cr.color_ramp.elements;E[0].position=.30;E[0].color=(*lin('#1a1f9c'),1);E[1].position=.72;E[1].color=(*lin('#ffb06a'),1)
  for p,c in((.44,'#7b3ff0'),(.54,'#ff4f9a'),(.63,'#ff7d52')):e=E.new(p);e.color=(*lin(c),1)
  t.links.new(tc.outputs['Object'],sp.inputs['Vector']);t.links.new(sp.outputs[0],cr.inputs[0]);t.links.new(cr.outputs[0],b.inputs['Emission Color']);b.inputs['Emission Strength'].default_value=1.0;b.inputs['Base Color'].default_value=(0,0,0,1)
  rbox((1.90,.02,4.0),gl,.008,M@Matrix.Translation((0,-.10,0)));rbox((1.80,.01,3.9),m,.004,M@Matrix.Translation((0,-.112,0)));lathe([(0,0),(.055,0),(.055,.01),(0,.01)],gl,M=M@Matrix.Translation((0,-.117,1.78))@Matrix.Rotation(PI/2,4,'X'))
  for z,l in((.9,.55),(.2,.30)):rbox((.03,.07,l),fr,.012,M@Matrix.Translation((1.005,0,z)))
  rbox((3.4,2.2,.34),mat('#3c56c9',.5),.05,Matrix.Translation((0,.1,.17)));light((-4,-3,6),(0,0,2),2,360,sy=5);light((4,-1.5,3),(0,0,2.4),.8,300,(1,.8,.9),5);light((0,4,6),(0,0,2),3,260,(.7,.8,1));shoot('tall3',(512,1024),(0,-11.5,3.0),(0,0,3.0),62,4)
def coffee():
  fresh();sweep('#4a2412');random.seed(2);cer=mat('#f3ede2',.22,coat=.6);cof=mat('#2a0f05',.08,coat=1);cre=mat('#b9783c',.35);wood=mat('#5b3118',.5,bump=.5,scale=9);be=mat('#2b1409',.35,coat=.4)
  rbox((16,7,.3),wood,.04,Matrix.Translation((0,-1,.15)));M=Matrix.Translation((1.45,-.6,.3));lathe([(0,.06),(.7,.06),(.8,.10),(1.5,.28),(1.62,.34),(1.60,.38),(1.46,.34),(.8,.17),(0,.15)],cer,M=M);lathe([(0,.18),(.5,.18),(.56,.24),(.78,.55),(.95,.95),(1.02,1.32),(1.0,1.35),(.96,1.32),(.88,.95),(.7,.5),(.4,.3),(0,.28)],cer,M=M,k=128);lathe([(0,1.17),(.80,1.17),(.935,1.175)],cof,M=M);lathe([(.60,1.176),(.78,1.186),(.90,1.184),(.936,1.178)],cre,M=M)
  P=[(.93,0,1.15),(1.06,0,1.19)]+[(1.10+.46*math.sin(t),0,.84+.34*math.cos(t)) for t in [(.25+i*2.45/24) for i in range(25)]]+[(1.08,0,.53),(.86,0,.58),(.76,0,.62)];o=tube(P,.07,cer,flat=1.5);o.matrix_world=M@Matrix.Rotation(-.5,4,'Z')
  for i in range(46):
    x,y=random.uniform(-.9,4.6),random.uniform(-3.2,-1.9) if i%4 else random.uniform(-1.6,1.5)
    if (x-1.75)**2+(y+.6)**2<3.1:continue
    bm=bmesh.new();bmesh.ops.create_uvsphere(bm,u_segments=24,v_segments=14,radius=.14)
    for v in bm.verts:
      v.co.y*=.72;v.co.z*=.55
      if v.co.z>0:v.co.z-=.05*math.exp(-(v.co.y/.018)**2)
    add(bm,be,M=Matrix.Translation((x,y,.375))@Matrix.Rotation(random.uniform(0,6),4,'Z')@Matrix.Rotation(random.uniform(-.4,.4),4,'X'))
  light((-3,2.5,5),(1.5,-.5,.8),1.6,420,(1,.80,.56));light((6,-3,3),(1.5,-.5,.8),1.2,140,(1,.9,.8));light((1.5,3.5,2.6),(1.5,0,1.2),1.5,160,(1,.75,.5));v=bpy.data.materials.new('v');shoot('land1',(1024,512),(.35,-8.6,3.3),(.25,-.6,1.05),50,2.8)
def car():
  import importlib,vk
  s=bpy.context.scene;s.render.engine='CYCLES'
  import cars;OB=vk.OBJ['sedan'];MT={0:('#14181f',.22,.6),1:('#07090c',.03,.3),2:('#0b0b0c',.6,0),3:('#b9bdc2',.2,1),4:('#ffffff',.1,0),5:('#c00c0c',.15,0),6:('#3a3a3a',.5,0),7:('#eeeeee',.4,0)}
  keep=[(o.data.copy(),[(m.type,{k:getattr(m,k) for k in ('width','segments','limit_method','angle_limit','use_axis','levels','render_levels','use_clamp_overlap') if hasattr(m,k)}) for m in o.modifiers],int(o['m'])) for o in OB];dg=bpy.context.evaluated_depsgraph_get();D=[]
  for o in OB:
    e=o.evaluated_get(dg);me=e.to_mesh();mi=me.attributes.get('mt');V=[tuple(v.co) for v in me.vertices];F=[tuple(p.vertices) for p in me.polygons];K=[(mi.data[p.index].value if mi and mi.domain=='FACE' else int(o['m'])) for p in me.polygons];Sm=[p.use_smooth for p in me.polygons];D.append((V,F,K,Sm,tuple(tuple(r) for r in o.matrix_world)))
  s=fresh();sweep('#1c2733',y=9,h=16);mm={k:mat(c,r,m,coat=1 if k==0 else .2,em=14 if k==4 else .6 if k==5 else 0) for k,(c,r,m) in MT.items()};ks=sorted(mm)
  for V,F,K,Sm,M in D:
    me=bpy.data.meshes.new('c');me.from_pydata(V,[],F);[me.materials.append(mm[k]) for k in ks];me.polygons.foreach_set('material_index',[ks.index(k) if k in ks else 6 for k in K]);me.polygons.foreach_set('use_smooth',Sm);o=bpy.data.objects.new('c',me);o.matrix_world=Matrix.Translation((1.6,0,0))@Matrix.Rotation(2.25,4,'Z')@Matrix.Rotation(PI/2,4,'X')@Matrix(M);s.collection.objects.link(o)
  light((1.5,1.6,5.2),(1.5,.4,0),6,420,(.75,.88,1),.5);light((1.5,6,2.6),(1.5,0,.9),7,260,(.55,.75,1),1);light((-6,-2,1.3),(0,0,.7),.6,60,(1,.9,.8),3);shoot('land5',(1024,512),(.2,-11.5,1.7),(.2,0,1.15),50)
os.makedirs(OUT,exist_ok=True)
for n,f in dict(tall0=phones,tall1=can,tall3=phone,land1=coffee,land5=car).items():
  if not ONLY or n in ONLY:f();print('done',n,flush=True)
