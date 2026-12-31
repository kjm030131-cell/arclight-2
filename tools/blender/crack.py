"""broken ground: three fields of plates round a footfall, five lumps of what they are made of, and the net of cracks that runs on past them.
usage: crack.py <out js>. A field is one crater wide (radius 1); the game sizes it, sets it on the slope and moves the plates"""
import bpy,bmesh,math,sys,json,base64,io,random
import numpy as np
from mathutils import Vector,noise
from scipy.spatial import Voronoi
from PIL import Image,ImageDraw,ImageFilter
bpy.ops.wm.read_factory_settings(use_empty=True)
b64=lambda a:base64.b64encode(np.ascontiguousarray(a).tobytes()).decode();TAU=math.tau
def wob(x,z,sd,k=1):return noise.noise_vector(Vector((x*2.6,z*2.6,sd)))*.075*k+noise.noise_vector(Vector((x*8,z*8,sd+9)))*.030*k
def field(sd):
  rnd=random.Random(sd);S=[]
  for r,n in((.10,3),(.34,7),(.60,10),(.88,13),(1.18,14),(1.50,13),(1.95,16),(2.5,16)):
    o=rnd.random()*TAU
    for i in range(n):a=o+(i+rnd.uniform(-.34,.34))/n*TAU;q=r*rnd.uniform(.88,1.12);S.append((math.cos(a)*q,math.sin(a)*q))
  v=Voronoi(np.array(S));P=[];N=[];C=[];K=[];I=[];cells=[]
  for si,(x,z) in enumerate(S):
    d=math.hypot(x,z);reg=v.regions[v.point_region[si]]
    if d>1.72 or -1 in reg or (d>1.2 and rnd.random()<(d-1.2)*.95):continue
    poly=[v.vertices[i] for i in reg]
    # each side is cut fine and pushed by one field of noise, so that neighbours still fit each other
    L=[]
    for i,a in enumerate(poly):
      b=poly[(i+1)%len(poly)];m=max(1,round(np.hypot(*(b-a))/.085))
      for j in range(m):q=a+(b-a)*j/m;w=wob(q[0],q[1],sd);L.append((q[0]+w.x,q[1]+w.y))
    cx=sum(p[0] for p in L)/len(L);cz=sum(p[1] for p in L)/len(L);gap=rnd.uniform(.004,.013);th=rnd.uniform(.075,.12)*(1 if d<1.2 else .8);bm=bmesh.new();n=len(L);R=[]
    def ring(ins,y,jag):
      o=[]
      for px,pz in L:
        dx,dz=cx-px,cz-pz;l=math.hypot(dx,dz) or 1;k=min(.8,(ins+jag*rnd.random())/l);o.append(bm.verts.new((px+dx*k,y+(jag*.35*rnd.uniform(-1,1) if jag else 0),pz+dz*k)))
      return o
    R=[ring(gap+.014,0,.006),ring(gap,-.012,.006),ring(gap+.004,-th*.45,.030),ring(gap+.03,-th,.05)]
    mid=bm.verts.new((cx,0,cz))
    for i in range(n):bm.faces.new((R[0][i],R[0][(i+1)%n],mid)).material_index=0
    for a in range(3):
      for i in range(n):bm.faces.new((R[a][i],R[a+1][i],R[a+1][(i+1)%n],R[a][(i+1)%n])).material_index=1
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.normal_update()
    # open below: make sure the top looks up
    if sum(f.normal.y for f in bm.faces if f.material_index==0)<0:bmesh.ops.reverse_faces(bm,faces=bm.faces);bm.normal_update()
    bmesh.ops.triangulate(bm,faces=bm.faces);bm.normal_update();vm={}
    for f in bm.faces:
      for lp in f.loops:
        u=lp.vert;top=f.material_index==0 # sides take their light from the slope of the face itself
        key=(id(u),top)
        if key not in vm:vm[key]=len(P);P.append(u.co[:]);C.append(0 if top else 255);K.append(len(cells))
        I.append(vm[key])
    bm.free();cells.append([round(cx,4),round(cz,4),round(d,3),round(rnd.random(),3),round(rnd.uniform(-1,1),3),round(rnd.uniform(-1,1),3)])
  P=np.array(P);assert np.abs(P).max()<2.6 and len(cells)<256
  return dict(p=b64((P*12000).round().astype('<i2')),s=b64(np.array(C,'u1')),k=b64(np.array(K,'u1')),i=b64(np.array(I,'<u2')),c=cells),len(P),len(I)//3
def lump(sd,flat):
  bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3,radius=.62);o=bpy.context.object;bm=bmesh.new();bm.from_mesh(o.data);rnd=random.Random(sd)
  for i in range(9):
    n=Vector((rnd.gauss(0,1),rnd.gauss(0,1)*(2.2 if flat else 1),rnd.gauss(0,1))).normalized();g=bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=n*rnd.uniform(.24,.42),plane_no=n,clear_outer=True)
    e=[q for q in g['geom_cut'] if isinstance(q,bmesh.types.BMEdge)]
    if e:bmesh.ops.contextual_create(bm,geom=e)
  bmesh.ops.triangulate(bm,faces=bm.faces);bmesh.ops.subdivide_edges(bm,edges=[e for e in bm.edges if e.calc_length()>.22],cuts=1,use_grid_fill=True);bmesh.ops.triangulate(bm,faces=bm.faces)
  for v in bm.verts:w=noise.noise_vector(v.co*4+Vector((sd,0,0)));v.co+=w*.055+noise.noise_vector(v.co*11+Vector((0,sd,0)))*.022
  bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(o.data);bm.free();m=o.modifiers.new('d','DECIMATE');m.ratio=min(1,170/len(o.data.polygons));me=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh();me.calc_loop_triangles()
  V=np.array([v.co[:] for v in me.vertices]);V-=(V.max(0)+V.min(0))/2;V/=np.ptp(V,axis=0);T=[q for t in me.loop_triangles for q in t.vertices];return dict(p=b64((V[T]*30000).round().astype('<i2'))),len(T)//3
def net(px=1024,ss=2):
  rnd=random.Random(5);W=px*ss;im=Image.new('L',(W,W),0);D=ImageDraw.Draw(im);c=W/2
  def walk(x,y,a,w,l,dep):
    while l>0 and w>.7:
      # concrete parts along straight runs that kink, it does not curve
      s=W*rnd.uniform(.004,.016);a+=rnd.gauss(0,.05)+(rnd.choice((-1,1))*rnd.uniform(.1,.3) if rnd.random()<.12 else 0);t=a+rnd.gauss(0,.42);X=x+math.cos(t)*s;Y=y+math.sin(t)*s
      if not(20<X<W-20 and 20<Y<W-20):return
      D.line((x,y,X,Y),fill=min(255,int(120+w*14)),width=max(1,int(w*rnd.uniform(.7,1.3))));x,y=X,Y;l-=s;w*=.975
      if dep<3 and rnd.random()<(.13 if dep==0 else .07):walk(x,y,a+rnd.choice((-1,1))*rnd.uniform(.5,1.2),w*.62,l*rnd.uniform(.25,.6),dep+1)
  for i in range(15):a=(i+rnd.uniform(-.3,.3))/15*TAU;q=W*.10;walk(c+math.cos(a)*q,c+math.sin(a)*q,a,rnd.uniform(6,13)*ss/2,W*rnd.uniform(.22,.40),0)
  for r in(.17,.24,.32):
    for j in range(9):
      a=rnd.random()*TAU;q=W*r*rnd.uniform(.9,1.1);walk(c+math.cos(a)*q,c+math.sin(a)*q,a+1.57,rnd.uniform(3,6)*ss/2,W*rnd.uniform(.04,.13),2)
  crk=im.resize((px,px),Image.LANCZOS);y,x=np.mgrid[0:px,0:px]/px*2-1;r=np.hypot(x,y);g=np.random.default_rng(3);n=np.zeros((px,px))
  for k,w in((6,.5),(14,.3),(40,.2)):n+=w*np.asarray(Image.fromarray((g.random((k,k))*255).astype('u1')).resize((px,px),Image.BICUBIC))/255
  st=np.clip(1.15-r*1.15+(n-.5)*1.1,0,1)**1.5*np.clip((1-r)*5,0,1)
  grit=Image.new('L',(W,W),0);D=ImageDraw.Draw(grit)
  for i in range(5200):
    a=rnd.random()*TAU;q=abs(rnd.gauss(.30,.17))*W*.5*1.2+W*.02;s=rnd.expovariate(1/3.2)*ss*.6+1;X=c+math.cos(a)*q;Y=c+math.sin(a)*q;D.polygon([(X+math.cos(t+a)*s*rnd.uniform(.5,1),Y+math.sin(t+a)*s*rnd.uniform(.5,1)) for t in(0,1.3,2.5,3.7,5)],fill=rnd.randint(90,255))
  M=np.dstack([np.asarray(crk),(st*255).astype('u1'),np.asarray(grit.resize((px,px),Image.LANCZOS))]).astype('u1');b=io.BytesIO();Image.fromarray(M).save(b,'WEBP',quality=82,method=6);Image.fromarray(M).save('/tmp/crk/net.png');return base64.b64encode(b.getvalue()).decode()
F=[];
for s in(11,23,37):f,a,b=field(s);F.append(f);print('field',a,'verts',b,'tris',len(f['c']),'plates')
L=[]
for s,fl in((3,0),(8,0),(15,1),(21,1),(34,0)):l,b=lump(s,fl);L.append(l);print('lump',b)
n=net();open(sys.argv[1],'w').write('window.CRACKPACK='+json.dumps(dict(f=F,l=L,net='data:image/webp;base64,'+n),separators=(',',':'))+';');print('net',len(n),'total',__import__('os').path.getsize(sys.argv[1]))
