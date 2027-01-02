# fracture.py : how a wall breaks. A slab of 4 x 4 m is cut into the pieces it would break into, the pieces are set apart, tipped and chipped as a mesh, and light and
# relief are baked from it in Cycles. The same map says for every spot which piece it belongs to, so that cracks, torn edges and what falls agree -> js/fracpack.js
# usage: fracture.py maps /tmp/fr | bake /tmp/fr | pack /tmp/fr
import sys,os,io,base64,numpy as np
N=512;M=4.;OUT=sys.argv[2]
def noise(f,seed,n=N): # tiles; f waves across
  r=np.random.default_rng(seed);g=r.random((f,f));t=np.arange(n)/n*f;i=t.astype(int);q=t-i;q=q*q*(3-2*q);j=(i+1)%f
  a=g[i][:,i];b=g[i][:,j];c=g[j][:,i];d=g[j][:,j];return (a*(1-q)+b*q)*(1-q[:,None])+(c*(1-q)+d*q)*q[:,None]
def vor(X,Y,P,n=3): # nearest points on a torus of M: distances, ids, and the way to them
  from scipy.spatial import cKDTree
  d,ix=cKDTree(P%M,boxsize=M).query(np.stack([X%M,Y%M],-1).reshape(-1,2)%M,k=n);d=d.reshape(N,N,n).transpose(2,0,1);ix=ix.reshape(N,N,n).transpose(2,0,1);O=np.stack([(P[ix][...,0]-X+M/2)%M-M/2,(P[ix][...,1]-Y+M/2)%M-M/2]);return d,ix,O
def points(n,seed,it=1,sq=1.): # scattered, then a little evened out
  r=np.random.default_rng(seed);P=r.random((n,2))*M
  for _ in range(it):
    s=r.random((n*60,2))*M;e=(s[:,None]-P[None]+M/2)%M-M/2;k=(e**2).sum(2).argmin(1)
    for i in range(n):
      if (k==i).any():P[i]=(P[i]+.6*e[k==i,i].mean(0))%M
  return P
def border(X,Y,P,d,ix): # true distance to the edge between the two nearest pieces
  a=P[ix[0]];b=P[ix[1]];ax=(a[...,0]-X+M/2)%M-M/2;ay=(a[...,1]-Y+M/2)%M-M/2;bx=(b[...,0]-X+M/2)%M-M/2;by=(b[...,1]-Y+M/2)%M-M/2
  l=np.hypot(bx-ax,by-ay)+1e-6;return np.abs(((ax+bx)*(bx-ax)+(ay+by)*(by-ay))/2/l)
def make(kind):
  y,x=np.mgrid[0:N,0:N]/N*M
  if kind=='wall': # concrete and render: big uneven pieces, split again near their edges
    wx=(noise(5,1)-.5)*.50+(noise(13,2)-.5)*.20+(noise(41,3)-.5)*.065;wy=(noise(5,4)-.5)*.50+(noise(13,5)-.5)*.20+(noise(41,6)-.5)*.065
    C=points(2600,7,0);dc,ic,oc=vor(x,y,C[:1400],2);gx,gy=oc[0,0],oc[1,0] # chips of some 10 cm
    X=x+gx*.80;Y=y+gy*.80;X=X+wx;Y=Y+wy;P=points(34,11,1)
  else: # glass: slivers, longer one way
    wx=(noise(7,21)-.5)*.10;wy=(noise(7,22)-.5)*.10;X=x+wx;Y=y+wy;P=points(300,23,0)
  d,ix,O=vor(X,Y,P,2);ox=O[0,0]+(X-x);oy=O[1,0]+(Y-y)
  i0,i1=np.minimum(ix[0],ix[1]),np.maximum(ix[0],ix[1]);h=np.modf(np.sin(i0*12.9898+i1*78.233)*43758.5453)[0]%1.
  if kind=='wall': # cracks run along the same borders, but finer warped ones: no chips in them
    Xs=x+wx;Ys=y+wy;ds,js,_=vor(Xs,Ys,P,2);b=border(Xs,Ys,P,ds,js);i0,i1=np.minimum(js[0],js[1]),np.maximum(js[0],js[1]);h=np.modf(np.sin(i0*12.9898+i1*78.233)*43758.5453)[0]%1.
    Q=points(150,31,0);wX=x+wx*.7+(noise(29,8)-.5)*.10;wY=y+wy*.7+(noise(29,9)-.5)*.10;e,k,_=vor(wX,wY,Q,2);b2=border(wX,wY,Q,e,k);j0,j1=np.minimum(k[0],k[1]),np.maximum(k[0],k[1]);h2=np.modf(np.sin(j0*12.9898+j1*78.233)*43758.5453)[0]%1.
    return dict(ox=ox,oy=oy,b=b,s=(h>.42)*(.25+.75*np.clip((h-.42)/.5,0,1)),b2=b2,s2=h2*.55*(h2>.66),id=js[0])
  return dict(ox=ox,oy=oy,b=border(X,Y,P,d,ix),s=h,id=ix[0])
def impact(seed): # lines in a pane that was hit and still hangs: runs that fork, a few broken rings, crushed middle; 2 x 2 m
  from PIL import Image,ImageDraw
  import random,math
  S=4;r=random.Random(seed);im=Image.new('L',(N*S,N*S),0);d=ImageDraw.Draw(im);c=(N*S*r.uniform(.38,.62),N*S*r.uniform(.38,.62));n=r.randint(9,13);A=sorted((i+r.uniform(-.36,.36))/n*6.2832 for i in range(n));R=[]
  def run(p,a,l,w,dep):
    L=[p];q=0
    while q<l:
      st=r.uniform(.02,.06)*N*S;a+=r.gauss(0,.055);p=(p[0]+math.cos(a)*st,p[1]+math.sin(a)*st);q+=st;L.append(p)
      if dep<2 and r.random()<.07:run(p,a+r.choice((-1,1))*r.uniform(.25,.6),l*r.uniform(.15,.5),w*.6,dep+1)
    for i,(u,v) in enumerate(zip(L,L[1:])):d.line((u,v),fill=int(255*min(1,w*(1-.6*i/len(L)))),width=max(1,round(S*(1.25*w*(1-.55*i/len(L))))))
    return L
  for a in A:R.append(run(c,a,N*S*r.choice((.25,.5,.8,1.)),r.uniform(.55,1),0))
  for k in(.045,.085,.15,.25,.40):
    for i in range(n):
      if r.random()<(.85 if k<.1 else .45):
        at=lambda L,f:next((z for z in L if math.hypot(z[0]-c[0],z[1]-c[1])>f*N*S),None);p=at(R[i],k*r.uniform(.8,1.2));q=at(R[(i+1)%n],k*r.uniform(.8,1.2))
        if not p or not q or math.hypot(p[0]-q[0],p[1]-q[1])>.5*N*S:continue
        m=((p[0]+q[0])/2+r.gauss(0,4*S),(p[1]+q[1])/2+r.gauss(0,4*S));d.line((p,m,q),fill=int(r.uniform(110,220)),width=S)
  for _ in range(46):
    a=r.uniform(0,6.28);u=abs(r.gauss(0,.022))*N*S;p=(c[0]+math.cos(a)*u,c[1]+math.sin(a)*u);d.line((p,(p[0]+r.gauss(0,9*S),p[1]+r.gauss(0,9*S))),fill=255,width=S)
  return np.asarray(im.resize((N,N),Image.LANCZOS)).astype(float)/255
if sys.argv[1]=='maps':
  from PIL import Image
  w=make('wall');g=make('glass');r=np.random.default_rng(3);tip=(r.random(40)-.5)*.05;tx=(r.random(40)-.5)*.09;ty=(r.random(40)-.5)*.09
  # relief in metres: open joints with crumbled lips, pieces that sit a little crooked, pits
  wd=.010+.030*noise(23,40)**2;cr=np.clip(1-w['b']/wd,0,1)*w['s'];lip=np.exp(-w['b']/.05)*w['s']*(noise(61,41)>.55)*noise(47,42);c2=np.clip(1-w['b2']/.007,0,1)*w['s2']
  H=tip[w['id']]*.5+tx[w['id']]*w['ox']*.35+ty[w['id']]*w['oy']*.35-.055*cr-.022*lip-.016*c2+.003*(noise(128,43)-.5)+.006*(noise(51,44)-.5)
  np.savez(OUT+'/m.npz',**{'w_'+k:v for k,v in w.items()},**{'g_'+k:v for k,v in g.items()},H=H,cr=cr,c2=c2,lip=lip,I0=impact(5),I1=impact(9))
  print('ox',np.abs(w['ox']).max(),np.abs(w['oy']).max(),'glass',np.abs(g['ox']).max());a=lambda q:np.clip(q*255,0,255).astype('u1')
  Image.fromarray(np.hstack([a(.5+w['ox']/2.6),a(1-cr*.9-c2*.8),a(.5+H*6),a(.5+g['ox']),a(1-np.load(OUT+'/m.npz')['I0'])])).save('/tmp/fr/see.png')
if sys.argv[1]=='bake': # the slab as it lies: light in the joints and the slope of every face, seen from straight above
  import bpy
  H=np.load(OUT+'/m.npz')['H'];K=3;n=N+2*64;h=np.pad(H,64,mode='wrap');bpy.ops.wm.read_factory_settings(use_empty=True);yy,xx=np.mgrid[0:n,0:n];s=M/N
  V=np.stack([(xx-64+.5)*s-M/2,-((yy-64+.5)*s-M/2),h],-1).reshape(-1,3);i=(yy[:-1,:-1]*n+xx[:-1,:-1]).ravel();F=np.stack([i,i+n,i+n+1,i+1],-1)
  me=bpy.data.meshes.new('s');me.vertices.add(len(V));me.vertices.foreach_set('co',V.ravel());me.loops.add(F.size);me.loops.foreach_set('vertex_index',F.ravel());me.polygons.add(len(F));me.polygons.foreach_set('loop_start',np.arange(0,F.size,4));me.update(calc_edges=True);o=bpy.data.objects.new('s',me);S=bpy.context.scene;S.collection.objects.link(o)
  cam=bpy.data.cameras.new('c');cam.type='ORTHO';cam.ortho_scale=M;co=bpy.data.objects.new('c',cam);co.location=(0,0,5);S.collection.objects.link(co);S.camera=co
  S.render.engine='CYCLES';S.cycles.samples=48;S.cycles.use_denoising=False;S.render.resolution_x=S.render.resolution_y=N;S.render.image_settings.file_format='OPEN_EXR';S.render.image_settings.color_depth='32';S.view_settings.view_transform='Raw'
  W=bpy.data.worlds.new('w');S.world=W
  m=bpy.data.materials.new('a');m.use_nodes=True;t=m.node_tree;t.nodes.clear();ou=t.nodes.new('ShaderNodeOutputMaterial');em=t.nodes.new('ShaderNodeEmission');t.links.new(em.outputs[0],ou.inputs[0]);me.materials.append(m)
  ao=t.nodes.new('ShaderNodeAmbientOcclusion');ao.inputs['Distance'].default_value=.12;ao.samples=12;ge=t.nodes.new('ShaderNodeNewGeometry')
  for nm,so in(('ao',ao.outputs['AO']),('nor',ge.outputs['Normal'])):
    t.links.new(so,em.inputs[0]);S.render.filepath=OUT+'/'+nm+'.exr';S.cycles.samples=48 if nm=='ao' else 8;bpy.ops.render.render(write_still=True);im=bpy.data.images.load(OUT+'/'+nm+'.exr');im.colorspace_settings.name='Non-Color';p=np.empty(N*N*4,'f4');im.pixels.foreach_get(p);np.save(OUT+'/'+nm+'.npy',p.reshape(N,N,4)[::-1,:,:3]);print(nm,p.min(),p.max())
if sys.argv[1]=='pack':
  from PIL import Image
  q=np.load(OUT+'/m.npz');ao=np.load(OUT+'/ao.npy')[...,0];no=np.load(OUT+'/nor.npy');b=lambda v:np.clip(np.round(v*255),0,255).astype('u1')
  L=[np.stack([b(.5+q['w_ox']/2.56),b(.5+q['w_oy']/2.56),b(ao)],-1), # which piece: way to its middle, 2.56 m wide; B light in the joints
     np.stack([b(.5+no[...,0]*.5),b(.5+no[...,1]*.5),b(np.maximum(np.clip(1-q['w_b']/.045,0,1)*q['w_s'],np.clip(1-q['w_b2']/.016,0,1)*q['w_s2']))],-1), # slope; B how near a joint, and how strong that joint is
     np.stack([b(.5+q['g_ox']/1.28),b(.5+q['g_oy']/1.28),b(q['I0'])],-1), # slivers of glass, 1.28 wide on a 4 m sheet; B a struck pane
     np.stack([b(q['I1']),b(np.clip(1-q['g_b']/.012,0,1)),b(.5+q['H']*6)],-1)]
  f=io.BytesIO();Image.fromarray(np.vstack(L)).save(f,'WEBP',lossless=True,quality=100,method=6);d=f.getvalue();p=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../js/fracpack.js')
  open(p,'w').write('// fracpack.js : how walls and panes break, four sheets of 512 (tools/blender/fracture.py)\nwindow.FRACPACK="data:image/webp;base64,'+base64.b64encode(d).decode()+'";\n');print(len(d));Image.fromarray(np.hstack(L)).save('/tmp/fr/pack.png')
