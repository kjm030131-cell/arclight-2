import bpy,numpy as np
def raw(D):
    f=lambda k,w,t='<f4':np.fromfile(f'{D}/{k}',t).reshape(-1,w)
    return f('POSITION.f32',3).astype(float),f('NORMAL.f32',3).astype(float),f('TEXCOORD_0.f32',2).astype(float),f('idx.u32',3,'<u4').astype(int)
def obj(n,P,U,I,D=None):
    m=bpy.data.meshes.new(n); m.vertices.add(len(P)); m.vertices.foreach_set('co',np.stack([P[:,0],-P[:,2],P[:,1]],1).astype('f').ravel()); F=len(I); m.loops.add(F*3); m.loops.foreach_set('vertex_index',I.astype('i').ravel()); m.polygons.add(F); m.polygons.foreach_set('loop_start',np.arange(F,dtype='i')*3); m.polygons.foreach_set('use_smooth',np.ones(F,bool))
    u=m.uv_layers.new(name='UVMap'); q=U[I.ravel()].copy(); q[:,1]=1-q[:,1]; u.data.foreach_set('uv',q.astype('f').ravel()); m.update(); m.validate(); o=bpy.data.objects.new(n,m); bpy.context.scene.collection.objects.link(o)
    if D:
        a=bpy.data.materials.new(n); a.use_nodes=True; T=a.node_tree; b=T.nodes['Principled BSDF']
        import shutil
        for k,(s,cs) in {'img1':('Base Color','sRGB'),'img2':('rm','Non-Color'),'img0':('n','Non-Color')}.items():
            shutil.copy(f'{D}/{k}',f'{D}/{k}.jpg'); t=T.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(f'{D}/{k}.jpg'); t.image.colorspace_settings.name=cs
            if s=='rm': x=T.nodes.new('ShaderNodeSeparateColor'); T.links.new(t.outputs[0],x.inputs[0]); T.links.new(x.outputs[1],b.inputs['Roughness']); T.links.new(x.outputs[2],b.inputs['Metallic'])
            elif s=='n': x=T.nodes.new('ShaderNodeNormalMap'); T.links.new(t.outputs[0],x.inputs[1]); T.links.new(x.outputs[0],b.inputs['Normal'])
            else: T.links.new(t.outputs[0],b.inputs[s])
        m.materials.append(a)
    return o
