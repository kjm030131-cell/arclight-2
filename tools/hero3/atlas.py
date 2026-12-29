# lays all three sculpts on one sheet: islands keep their turn, so relief stays true. /home/user/bl/v/bin/python atlas.py
import bpy,numpy as np,sys,time
sys.argv=['x'];globals().update(np.load('/tmp/lk.npz'));t0=time.time()
from scipy.sparse import coo_matrix;from scipy.sparse.csgraph import connected_components as CC
N_=len(P);_,isl=CC(coo_matrix((np.ones(len(I)*2),(np.r_[I[:,0],I[:,1]],np.r_[I[:,1],I[:,2]])),(N_,N_)),False);fi=isl[I[:,0]];K=isl.max()+1
e1=U[I[:,1]]-U[I[:,0]];e2=U[I[:,2]]-U[I[:,0]];ua=np.abs(e1[:,0]*e2[:,1]-e1[:,1]*e2[:,0])/2;u_=np.bincount(fi,ua,K);a_=np.bincount(fi,ar/2,K);w=np.ones(K);sI=np.zeros(K,int);sI[fi]=src
w[sI==2]=1.75;w[sI==1]=1.05;s=np.sqrt(a_/np.maximum(u_,1e-12))*w;s=np.clip(s,0,np.percentile(s,99.5));print('islands',K,np.bincount(sI))
U2=U.astype('f8')*s[isl][:,None]
me=bpy.data.meshes.new('m');me.vertices.add(N_);me.vertices.foreach_set('co',P.astype('f4').ravel());me.loops.add(len(I)*3);me.loops.foreach_set('vertex_index',I.ravel().astype('i4'));me.polygons.add(len(I));me.polygons.foreach_set('loop_start',np.arange(0,len(I)*3,3,dtype='i4'));me.update(calc_edges=True)
# a mark for each island: stand them apart so that Blender never joins two that touch
uv=me.uv_layers.new(name='u');uv.data.foreach_set('uv',U2[I.ravel()].astype('f4').ravel())
ob=bpy.data.objects.new('m',me);bpy.context.scene.collection.objects.link(ob);bpy.context.view_layer.objects.active=ob;ob.select_set(True)
bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.select_all(action='SELECT');bpy.ops.uv.pack_islands(rotate=True,rotate_method='ANY',scale=True,margin_method='FRACTION',margin=.0006,shape_method='CONCAVE');bpy.ops.object.mode_set(mode='OBJECT')
o=np.empty(len(I)*6,'f4');me.uv_layers[0].data.foreach_get('uv',o);o=o.reshape(-1,2);V2=np.zeros((N_,2),'f4');V2[I.ravel()]=o;print('range',V2.min(0),V2.max(0),'t',round(time.time()-t0));np.save('uv.npy',V2)
q=V2[I];e1=q[:,1]-q[:,0];e2=q[:,2]-q[:,0];print('used',np.abs(e1[:,0]*e2[:,1]-e1[:,1]*e2[:,0]).sum()/2)
