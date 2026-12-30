# contact sheet of glb files: python bl_look.py out.png a.glb ...
import bpy,sys,math,bl_io
from mathutils import Vector
out=sys.argv[1]
for k,f in enumerate(sys.argv[2:]):
    bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene
    P,N,U,I=bl_io.raw(f); bl_io.obj('m',P,U,I,f); bpy.context.view_layer.update(); M=[o for o in S.objects if o.type=='MESH']
    P=[o.matrix_world@Vector(c) for o in M for c in o.bound_box]; lo=Vector([min(p[i] for p in P) for i in range(3)]); hi=Vector([max(p[i] for p in P) for i in range(3)])
    print(f,'lo',tuple(round(v,3) for v in lo),'hi',tuple(round(v,3) for v in hi),'faces',sum(len(o.data.polygons) for o in M),flush=True)
    c=(lo+hi)/2; r=(hi-lo).length
    w=bpy.data.worlds.new('w'); S.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.75,.8,.88,1); w.node_tree.nodes['Background'].inputs[1].default_value=.8
    l=bpy.data.lights.new('s','SUN'); l.energy=3; o=bpy.data.objects.new('s',l); o.rotation_euler=(.8,.2,.7); S.collection.objects.link(o)
    S.render.engine='CYCLES'; S.cycles.samples=10; S.cycles.device='CPU'; S.cycles.use_denoising=False; S.render.resolution_x=560; S.render.resolution_y=420
    cam=bpy.data.cameras.new('c'); cam.lens=50; co=bpy.data.objects.new('c',cam); S.collection.objects.link(co); S.camera=co
    for j,d in enumerate([(1,-.8,.55),(-1,.9,.4)]):
        d=Vector(d).normalized(); co.location=c+d*r*1.5; co.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler(); S.render.filepath=f'{out}_{k}{j}.jpg'; S.render.image_settings.file_format='JPEG'; bpy.ops.render.render(write_still=True)
