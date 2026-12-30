import bpy,json,numpy as np,math,sys
from mathutils import Vector,Matrix,Euler
bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;b=open('/home/user/hat/shelter.bin','rb').read();o=0;ME={}
a=bpy.data.materials.new('m');a.use_nodes=True;T=a.node_tree;p=T.nodes['Principled BSDF'];t=T.nodes.new('ShaderNodeTexImage');t.image=bpy.data.images.load('/home/user/hat/shelter_col.png');T.links.new(t.outputs[0],p.inputs[0]);p.inputs['Roughness'].default_value=.6
for h in json.load(open('/home/user/hat/shelter.json')):
    n=h['v'];f=h['f'];P=np.frombuffer(b,'<f4',n*3,o).reshape(-1,3)*8;o+=n*24;U=np.frombuffer(b,'<f4',n*2,o).reshape(-1,2).copy();o+=n*8;I=np.frombuffer(b,'<u4',f*3,o);o+=f*12;U[:,1]=1-U[:,1]
    m=bpy.data.meshes.new(h['n']);m.vertices.add(n);m.vertices.foreach_set('co',np.stack([P[:,0],-P[:,2],P[:,1]],1).ravel());m.loops.add(f*3);m.loops.foreach_set('vertex_index',I.astype('i'));m.polygons.add(f);m.polygons.foreach_set('loop_start',np.arange(f,dtype='i')*3);u=m.uv_layers.new();u.data.foreach_set('uv',U[I].ravel());m.update();m.materials.append(a);ME[h['n']]=m
def put(n,x=0,y=0,z=0,ry=0):
    q=bpy.data.objects.new(n,ME[n]);q.location=(x,-z,y);q.rotation_euler=(0,0,ry);S.collection.objects.link(q)
for i in range(8):put('bay',0,0,-20+i*5);put('bay',0,0,-15+i*5,math.pi)
for z in(-14,-4,1):put('stores',0,0,z)
put('stores',0,0,-9,math.pi);put('rack',-10,0,8);put('rack',-10,0,13);put('back');put('front')
d=float(sys.argv[1]) if len(sys.argv)>1 else 1
for s in(-1,1):put('leaf',s*(8.4+6.2*d),0,-20.5);put('leaf',s*(2.85+11.6*d),0,-21)
put('tower',5.6,0,2);put('tower',-5.6,0,2,math.pi)
for y in(6.4,12.4):put('arm',4.4,y,3.4);put('arm',-4.4,y,3.4,math.pi)
put('crane',0,0,12);put('hook',3,0,12)
w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.6,.7,.9,1);w.node_tree.nodes['Background'].inputs[1].default_value=.7
l=bpy.data.lights.new('s','SUN');l.energy=3;q=bpy.data.objects.new('s',l);q.rotation_euler=(.8,.2,.5);S.collection.objects.link(q)
for z in range(-15,20,7):l=bpy.data.lights.new('p','AREA');l.energy=6000;l.size=6;q=bpy.data.objects.new('p',l);q.location=(0,-z,19);S.collection.objects.link(q)
g=bpy.data.meshes.new('g');g.from_pydata([(-200,-200,0),(200,-200,0),(200,200,0),(-200,200,0)],[],[(0,1,2,3)]);S.collection.objects.link(bpy.data.objects.new('g',g))
S.render.engine='CYCLES';S.cycles.samples=16;S.cycles.use_denoising=False;S.render.resolution_x=800;S.render.resolution_y=500;c=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',c);S.collection.objects.link(co);S.camera=co
for j,(e,a2,ln) in enumerate([((34,-62,16),(0,-14,11),30),((0,-17,9),(0,16,11),16),((9,15,14),(-4,-16,8),18),((3,26,3) if 0 else (-6,-12,4),(8,6,9),18)]):
    e=Vector((e[0],-e[1],e[2]));d2=Vector((a2[0],-a2[1],a2[2]))-e;co.location=e;co.rotation_euler=d2.to_track_quat('-Z','Y').to_euler();c.lens=ln;S.render.filepath=f'/tmp/sl_{j}.jpg';S.render.image_settings.file_format='JPEG';bpy.ops.render.render(write_still=True)
