# Blender pass over a sculpt: weld, throw out crumbs and shells nobody can see, cut and close the back of the shield, soften the shading. python clean.py <in dir> <out dir> [cut]
import sys,os,shutil,math; sys.path.insert(0,'/home/user/t')
import bpy,bmesh,numpy as np,bl_io
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
A,B=sys.argv[1:3]; cut=float(sys.argv[3]) if len(sys.argv)>3 else None
bpy.ops.wm.read_factory_settings(use_empty=True); P,N,U,I=bl_io.raw(A)
_,ix,iv=np.unique(np.round(P*60000).astype(int),axis=0,return_index=True,return_inverse=True); Q=P[ix]; J=iv.ravel()[I]; ok=(J[:,0]!=J[:,1])&(J[:,1]!=J[:,2])&(J[:,0]!=J[:,2]); I=I[ok];J=J[ok]
_,lb=connected_components(coo_matrix((np.ones(len(J)*2),(np.r_[J[:,0],J[:,1]],np.r_[J[:,1],J[:,2]])),(len(Q),)*2),directed=False); fl=lb[J[:,0]]
T=Q[J]; ar=np.linalg.norm(np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]),axis=1)/2; nf=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); nf/=np.maximum(np.linalg.norm(nf,axis=1),1e-12)[:,None]
k,inv=np.unique(fl,return_inverse=True); sz=np.bincount(inv,ar); keep=np.ones(len(k),bool)
bv=BVHTree.FromPolygons([tuple(q) for q in Q],[tuple(q) for q in J]); rng=np.random.default_rng(1); D=rng.normal(size=(40,3)); D/=np.linalg.norm(D,axis=1)[:,None]; order=np.argsort(inv,kind='stable'); st=np.searchsorted(inv[order],np.arange(len(k)+1))
hid=0;cr=0
for i in range(len(k)):
    F=order[st[i]:st[i+1]]
    if sz[i]<2e-7: keep[i]=False;cr+=1;continue
    if sz[i]>.25*sz.max(): continue
    see=False
    for f in rng.choice(F,min(len(F),24),replace=False):
        c=Q[J[f]].mean(0)
        for d in D[:20]:
            d=d if d@nf[f]>0 else -d
            if d@nf[f]>.12 and bv.ray_cast(Vector(c+nf[f]*4e-4),Vector(d))[0] is None: see=True;break
        if see:break
    if not see: keep[i]=False;hid+=1
m=keep[inv]; print(os.path.basename(A),'pieces',len(k),'crumbs',cr,'hidden',hid,'faces',len(I),'->',m.sum(),flush=True); I=I[m]
if cut is not None:
    o=bl_io.obj('s',P,U,I); bm=bmesh.new(); bm.from_mesh(o.data); r=bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=(cut,0,0),plane_no=(-1,0,0),clear_outer=True); bmesh.ops.triangulate(bm,faces=bm.faces[:]); bm.verts.ensure_lookup_table(); uv=bm.loops.layers.uv.active; V=[];W=[];F=[]
    for f in bm.faces:
        for l in f.loops: V.append((l.vert.co.x,l.vert.co.z,-l.vert.co.y)); W.append((l[uv].uv.x,1-l[uv].uv.y))
    V=np.array(V);W=np.array(W); K=np.c_[np.round(V*1e6),np.round(W*1e5)]; _,ix,iv=np.unique(K,axis=0,return_index=True,return_inverse=True); P,U,I=V[ix],W[ix],iv.ravel().reshape(-1,3); print('cut',len(I))
# normals by area and angle over the welded surface, split at 38 degrees
o=bl_io.obj('n',P,U,I); me=o.data; bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm,verts=bm.verts[:],dist=2e-5); bm.to_mesh(me); bm.free()
me.set_sharp_from_angle(angle=math.radians(38)); L=len(me.loops); vi=np.empty(L,'i4'); me.loops.foreach_get('vertex_index',vi); co=np.empty(len(me.vertices)*3,'f4'); me.vertices.foreach_get('co',co); co=co.reshape(-1,3); cn=np.empty(L*3,'f4'); me.corner_normals.foreach_get('vector',cn); cn=cn.reshape(-1,3); uv=np.empty(L*2,'f4'); me.uv_layers.active.data.foreach_get('uv',uv); uv=uv.reshape(-1,2); uv[:,1]=1-uv[:,1]
X=co[vi]; sw=lambda a:np.stack([a[:,0],a[:,2],-a[:,1]],1); X=sw(X); cn=sw(cn); K=np.c_[vi,np.round(cn*200),np.round(uv*20000)]; _,ix,iv=np.unique(K.astype('i8'),axis=0,return_index=True,return_inverse=True)
os.makedirs(B,exist_ok=True); X[ix].astype('<f4').tofile(B+'/POSITION.f32'); cn[ix].astype('<f4').tofile(B+'/NORMAL.f32'); uv[ix].astype('<f4').tofile(B+'/TEXCOORD_0.f32'); iv.ravel().astype('<u4').tofile(B+'/idx.u32')
for q in('img0','img1','img2'): shutil.copy(f'{A}/{q}',f'{B}/{q}')
print('out',len(ix),L//3,X.min(0).round(3),X.max(0).round(3))
