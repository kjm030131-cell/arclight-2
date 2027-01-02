# mech.py : the bench the SWIFT is built on. Every piece is a solid of its own: cut by planes, carved, inset, milled at the edges, then hung on a named joint.
# space is the game's: x right, y up, -z ahead. Letters name the stuff: A B C paint, D dark frame, I iron, T bare steel, S gold, L lamp, K black, G lens, R red, H hose
import bpy,bmesh,math,json,base64,zlib,random,numpy as np
from mathutils import Vector as V,Matrix,Euler
from mathutils.bvhtree import BVHTree
PI=math.pi;bpy.ops.wm.read_factory_settings(use_empty=True);SC=bpy.context.scene
PIVOT={};LAYER=[''];MAT='ABCDITSLKGRHOYE';N={};rnd=random.Random(9);FLIP=[False]
def E3(r):return Euler(r,'XYZ').to_matrix()
SOFT=[0] # degrees: faces that meet at less than this run into one another like a panel pressed over a buck; 0 keeps every face flat
def emit(n,bm,soft=None,tone=1,M=None):
  """corners of a finished solid go to its joint. layer m = stuff, k = 0 face 1 milled edge 2 sunk face"""
  lm=bm.faces.layers.int['m'];lk=bm.faces.layers.int['k'];bm.normal_update();out=N.setdefault(n+LAYER[0],[]);tn=tone*(.95+rnd.random()*.10);cs=math.cos(math.radians(soft or 50))
  cf=math.cos(math.radians(SOFT[0]));ar={f:max(f.calc_area(),1e-6) for f in bm.faces} if SOFT[0] else None
  def flow(v,f):
    if not SOFT[0]:return f.normal
    s=V()
    for g in v.link_faces:
      if g is f or g[lk]==f[lk] and g[lm]==f[lm] and g.normal.dot(f.normal)>cf:s+=g.normal*ar[g]
    return s
  for f in bm.faces:
    k=f[lk];vs=[]
    for v in f.verts:
      if soft:
        s=V()
        for g in v.link_faces:
          if g.normal.dot(f.normal)>cs:s+=g.normal*max(g.calc_area(),1e-6)
      elif k!=1:s=flow(v,f)
      else:
        P=[g for g in v.link_faces if g[lk]!=1 and g.normal.dot(f.normal)>.3]
        if P:s=flow(v,max(P,key=lambda g:g.calc_area()))
        else:
          s=V()
          for g in v.link_faces:s+=g.normal
      vs.append((v.co.copy(),s.normalized() if s.length>1e-7 else f.normal.copy()))
    t=tn*(1.28 if k==1 else .62 if k==2 else 1)
    for i in range(1,len(vs)-1):
      q=[vs[0],vs[i],vs[i+1]]
      if (q[1][0]-q[0][0]).cross(q[2][0]-q[0][0]).length<1e-7:continue
      out.append((MAT[f[lm]],q,t))
  bm.free()
def new():
  bm=bmesh.new();bm.faces.layers.int.new('m');bm.faces.layers.int.new('k');return bm
def paint(bm,m,k=0):
  lm=bm.faces.layers.int['m'];lk=bm.faces.layers.int['k']
  for f in bm.faces:f[lm]=MAT.index(m);f[lk]=k
def hull(pts,grow=0):
  bm=new();[bm.verts.new(p) for p in pts];r=bmesh.ops.convex_hull(bm,input=bm.verts);bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS')
  bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bmesh.ops.dissolve_limit(bm,angle_limit=math.radians(1.2),verts=bm.verts,edges=bm.edges)
  if grow:
    c=sum((v.co for v in bm.verts),V())/len(bm.verts)
    P=[(f.normal.copy(),f.normal.dot(f.verts[0].co)+grow) for f in bm.faces];bm.free();bm=new();bmesh.ops.create_cube(bm,size=60);[setattr(v,'co',v.co+c) for v in bm.verts]
    for q,d in P:half(bm,q*d,q)
    lo=[min(p[i] for p in pts) for i in range(3)];hi=[max(p[i] for p in pts) for i in range(3)]
    if any(v.co[i]<lo[i]-max(grow,0)*3-1e-3 or v.co[i]>hi[i]+max(grow,0)*3+1e-3 for v in bm.verts for i in range(3)):bm.free();bm=new() # too thin to have an inside
  return bm
def half(bm,p,n): # keep what lies behind the plane, close the cut
  r=bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],dist=1e-5,plane_co=p,plane_no=n,clear_outer=True);e=[x for x in r['geom_cut'] if isinstance(x,bmesh.types.BMEdge)]
  if e:bmesh.ops.contextual_create(bm,geom=e)
def carve(bm,cut):
  """take one solid out of another. A cut that comes back larger than the work is thrown away"""
  for x in(bm,cut):
    bmesh.ops.recalc_face_normals(x,faces=x.faces)
    if x.calc_volume(signed=True)<0:bmesh.ops.reverse_faces(x,faces=x.faces)
  box=lambda vs:[f(v[i] for v in vs) for i in range(3) for f in(min,max)];B0=box([v.co for v in bm.verts]);v0=bm.calc_volume();a=bpy.data.meshes.new('a');b=bpy.data.meshes.new('b');lm=bm.faces.layers.int['m'];m0=bm.faces[:][0][lm] if len(bm.faces) else 0
  bm.to_mesh(a);keep=bm;cut.to_mesh(b);cut.free();o=bpy.data.objects.new('a',a);c=bpy.data.objects.new('b',b);SC.collection.objects.link(o);SC.collection.objects.link(c);q=o.modifiers.new('x','BOOLEAN');q.operation='DIFFERENCE';q.object=c;r=None
  for solver,own in(('EXACT',False),('EXACT',True),('MANIFOLD',False),('FLOAT',False)):
    try:q.solver=solver;q.use_self=own
    except TypeError:continue
    e=o.evaluated_get(bpy.context.evaluated_depsgraph_get());me=e.to_mesh();r=new();r.from_mesh(me);e.to_mesh_clear();B1=box([v.co for v in r.verts]) if len(r.verts) else None
    if B1 and abs(r.calc_volume())<=v0*1.002 and all((B1[i]>B0[i]-.01) if i%2==0 else (B1[i]<B0[i]+.01) for i in range(6)):break
    r.free();r=None
  bpy.data.objects.remove(o);bpy.data.objects.remove(c)
  if r is None:print('carve kept whole',[round(x,2) for x in B0]);return keep
  keep.free();lm=r.faces.layers.int['m']
  for f in r.faces:f[lm]=m0
  bmesh.ops.remove_doubles(r,verts=r.verts,dist=1e-4);bmesh.ops.dissolve_limit(r,angle_limit=math.radians(.8),verts=r.verts,edges=r.edges);return r
def mill(bm,b,seg=2,ang=18):
  if b<=0:return bm
  lk=bm.faces.layers.int['k'];bm.normal_update();e=[x for x in bm.edges if len(x.link_faces)==2 and x.calc_face_angle(0)>math.radians(ang)]
  r=bmesh.ops.bevel(bm,geom=e,offset=b,offset_type='WIDTH',segments=seg,profile=.6,affect='EDGES',clamp_overlap=True,material=-1)
  for f in r['faces']:f[lk]=1
  return bm
def sink(bm,d,t,h,m=None,least=.02):
  """press the broadest face that looks along d inwards"""
  d=V(d).normalized();bm.normal_update();L=[f for f in bm.faces if f.normal.dot(d)>.86 and f.calc_area()>least]
  if not L:return
  f=max(L,key=lambda f:f.calc_area());lk=bm.faces.layers.int['k'];lm=bm.faces.layers.int['m'];bmesh.ops.inset_region(bm,faces=[f],thickness=t,depth=0,use_even_offset=True);r=bmesh.ops.inset_region(bm,faces=[f],thickness=abs(h)*.35,depth=-h,use_even_offset=True);f[lk]=2
  if m:f[lm]=MAT.index(m)
  for g in r['faces']:
    g[lk]=2
    if m:g[lm]=MAT.index(m)
def solid(n,m,pts,b=.045,cuts=(),mats='',ins=(),hole=(),mir=False,seg=2,core=.05,at=None,rot=None,soft=None,tone=1,grow=0):
  """pts wrapped into armour. cuts: (point, normal, gap) split it for real and a dark core shows in the gaps; mats letters per piece ('.' drops one); ins: (way, rim, depth, stuff); hole: clouds to carve out"""
  for s in((1,-1) if mir else(1,)):
    T=lambda p:V((p[0]*s,p[1],p[2]));bm=hull([T(p) for p in pts],grow);L=[bm]
    for h in hole:
      paint(L[0],mats[0] if mats else m);L=[carve(L[0],hull([T(p) for p in h]))]
    for p0,n0,*g in cuts:
      g=g[0] if g else .045;q=T(n0).normalized();p=T(p0);K=[]
      for x in L:
        for w in(1,-1):
          y=x.copy();half(y,p-q*w*g/2,q*w)
          if len(y.faces)>3:K.append(y)
          else:y.free()
        x.free()
      L=K
    if cuts and core:
      c=hull([T(p) for p in pts],grow-core)
      if len(c.faces)>3:
        for h in hole:paint(c,'K');c=carve(c,hull([T(p) for p in h],core))
        paint(c,'K');put(n,c,at,rot,None,.8)
      else:c.free()
    for i,x in enumerate(L):
      q=(mats[min(i,len(mats)-1)] if mats else m)
      if q=='.':x.free();continue
      paint(x,q)
      lim=max(max(abs(c) for c in v.co) for v in x.verts)+.25;src=x
      for k in(1,.6,.3,0): # a mill that runs off the work is taken back and tried finer
        x=src.copy()
        for w in ins:
          if len(w)>4 and w[4]!=i:continue
          sink(x,T(w[0]),*w[1:4])
        mill(x,b*k,seg)
        if all(abs(c)<lim for v in x.verts for c in v.co):break
        x.free()
      src.free();put(n,x,at,rot,soft,tone)
def put(n,bm,at=None,rot=None,soft=None,tone=1):
  if rot:bmesh.ops.transform(bm,matrix=E3(rot).to_4x4(),verts=bm.verts)
  if at:bmesh.ops.translate(bm,vec=at,verts=bm.verts)
  bmesh.ops.recalc_face_normals(bm,faces=bm.faces);emit(n,bm,soft,tone)
def side(L):return [q for z,y,w,*i in L for q in((w,y,z),(-(i[0] if i else w),y,z))] # profile (z,y,half width out, in)
def face(L,zf,zb):return [q for x,y,*z in L for q in((x,y,z[0] if z else zf),(x,y,z[1] if len(z)>1 else zb))] # profile (x,y)
def ring(R,c=.45):return [(a+(r[4] if len(r)>4 else 0),r[0],b+(r[5] if len(r)>5 else 0)) for r in R for w,f,k in[(r[1],r[2],r[3])] for a,b in((-w*c,-f),(w*c,-f),(w,-f*c),(w,k*c),(w*c,k),(-w*c,k),(-w,k*c),(-w,-f*c))]
def box(n,m,s,at,rot=None,b=.03,mir=False,seg=1,ins=()):
  x,y,z=[q/2 for q in s];P=[(i*x,j*y,k*z) for i in(1,-1) for j in(1,-1) for k in(1,-1)]
  for q in((1,-1) if mir else(1,)):solid(n,m,P,min(b,min(s)*.3),seg=seg,at=(at[0]*q,at[1],at[2]),rot=rot and(rot[0],rot[1]*q,rot[2]*q),ins=ins)
AX={'z':(0,0,0),'x':(0,PI/2,0),'y':(-PI/2,0,0)}
def press(n,w,p):
  """the last sizing (BIG in swiftplate) stretches a part unevenly. What is round about the axis w is pressed the other way first, so that it leaves truly round"""
  from swiftplate import BIG
  k=BIG.get(n.split('.')[0].rstrip('!?2') if not n.startswith('gun') else n)
  if not k:return p
  w=V(w).normalized();i=max(range(3),key=lambda j:abs(w[j]))
  if abs(w[i])<.94:return p
  a,b=[j for j in range(3) if j!=i];g=math.sqrt(k[a]*k[b]);q=V(p);q[a]*=g/k[a];q[b]*=g/k[b];return q
def true(bm,M,n):
  w=M.to_3x3()@V((0,0,1))
  for v in bm.verts:v.co=press(n,w,v.co)
def lath(n,m,P,at=(0,0,0),ax='y',k=28,rot=None,mir=False,soft=32,tone=1):
  """turned on a lathe: (radius, height) along the axis. stuff may change on the way: m is a letter or one letter per step"""
  for s in((1,-1) if mir else(1,)):
    bm=new();lm=bm.faces.layers.int['m'];R=[]
    for r,h in P:R.append([bm.verts.new((math.cos(2*PI*j/k)*r,math.sin(2*PI*j/k)*r,h)) for j in range(k)] if r>1e-6 else [bm.verts.new((0,0,h))])
    for i,(A,B) in enumerate(zip(R,R[1:])):
      for j in range(k):
        q=[A[j%len(A)],A[(j+1)%len(A)],B[(j+1)%len(B)],B[j%len(B)]];q=[v for c,v in enumerate(q) if v not in q[:c]]
        if len(q)>2:bm.faces.new(q)[lm]=MAT.index(m[min(i,len(m)-1)])
    for A,i in((R[0],0),(R[-1],-1)):
      if len(A)>2:bm.faces.new(A)[lm]=MAT.index(m[i])
    M=E3(rot if rot else AX[ax]).to_4x4();bmesh.ops.transform(bm,matrix=M,verts=bm.verts);true(bm,M,n);bmesh.ops.translate(bm,vec=at,verts=bm.verts)
    if s<0:bmesh.ops.transform(bm,matrix=Matrix.Scale(-1,4,(1,0,0)),verts=bm.verts)
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces);emit(n,bm,soft,tone)
def cyl(n,m,r,h,at,ax='y',k=24,b=.03,rot=None,mir=False,r2=None):
  q=r if r2 is None else r2;b=min(b,h*.3,r*.3);lath(n,m,[(r-b,-h/2),(r,-h/2+b),(q,h/2-b),(q-b,h/2)],at,ax,k,rot,mir)
def tube(n,m,P,r,k=8,sm=5,mir=False):
  P=[V(p) for p in P];Q=[]
  for i in range(len(P)-1):
    a,b,c,d=[P[max(0,min(len(P)-1,i+j))] for j in(-1,0,1,2)]
    for s in range(sm):t=s/sm;Q.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
  Q.append(P[-1])
  for s in((1,-1) if mir else(1,)):
    bm=new();R=[];u=None
    for i,p in enumerate(Q):
      d=(Q[min(i+1,len(Q)-1)]-Q[max(i-1,0)]).normalized();e=(u-d*u.dot(d)).normalized() if u else d.orthogonal().normalized();u=e;w=e.cross(d);rr=r(i) if callable(r) else r;R.append([bm.verts.new(p+(e*math.cos(2*PI*j/k)+w*math.sin(2*PI*j/k))*rr) for j in range(k)])
    for A,B in zip(R,R[1:]):[bm.faces.new((A[j],A[(j+1)%k],B[(j+1)%k],B[j])) for j in range(k)]
    bm.faces.new(R[0]);bm.faces.new(R[-1]);paint(bm,m)
    if s<0:bmesh.ops.transform(bm,matrix=Matrix.Scale(-1,4,(1,0,0)),verts=bm.verts)
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces);emit(n,bm,50)
def hose(n,P,r,m='H',mir=False):tube(n,m,P,lambda i:r if i%2 else r*.82,8,7,mir)
def rod(n,a,b,r,mir=False): # a finished ram: barrel, gland, bright rod, eyes
  for s in((1,-1) if mir else(1,)):
    A=V((a[0]*s,a[1],a[2]));B=V((b[0]*s,b[1],b[2]));d=B-A;l=d.length;q=d.to_track_quat('Z','Y').to_euler()
    lath(n,'IIIIIIITTTI',[(0,-r),(r*1.1,-r*.6),(r*1.35,0),(r*1.7,r*.6),(r*1.7,l*.54),(r*1.95,l*.55),(r*1.95,l*.62),(r,l*.625),(r,l-r),(r*1.3,l-r*.8),(r*1.3,l+r*.6),(0,l+r)],tuple(A),k=14,rot=tuple(q))
def bolts(n,L,r=.045,d=(0,0,-1),mir=False):
  for p in L:
    for s in((1,-1) if mir else(1,)):
      w=V((d[0]*s,d[1],d[2])).normalized();q=w.to_track_quat('Z','Y').to_euler();lath(n,'TTK',[(r,-.02),(r,.022),(r*.55,.024),(r*.5,.006)],(p[0]*s,p[1],p[2]),k=8,rot=tuple(q))
def lamp(n,a,b,w,d,mir=False,m='L'):
  """a strip of light from a to b, width w, lying in a black frame that faces d"""
  for s in((1,-1) if mir else(1,)):
    A=V((a[0]*s,a[1],a[2]));B=V((b[0]*s,b[1],b[2]));D=V((d[0]*s,d[1],d[2])).normalized();u=(B-A).normalized();t=u.cross(D).normalized()
    for g,h,q in((.045,.035,'K'),(0,.055,m)):
      c=[A-u*g,B+u*g];solid(n,q,[x+t*e*(w/2+g)+D*z for x in c for e in(1,-1) for z in(-.05,h)],b=.008,seg=1)
def bell(n,at,rot,r,l,mir=False):
  """a rocket bell looking down +z before it is turned: throat, gimbal ring, ribbed skirt, hot inside"""
  lath(n,'DDIIIICTTKKKKL',[(r*.35,-l*.75),(r*.62,-l*.72),(r*.66,-l*.42),(r*.86,-l*.38),(r*.86,-l*.22),(r*.60,-l*.16),(r*.72,l*.05),(r*.97,l*.52),(r*1.0,l*.60),(r*.93,l*.60),(r*.84,l*.35),(r*.66,l*.0),(r*.5,-l*.1),(0,-l*.1)],at,k=32,rot=rot,mir=mir)
  M=E3(rot)
  for s in((1,-1) if mir else(1,)):
    for i in range(12):
      a=2*PI*i/12;c=V((math.cos(a),math.sin(a),0));p=M@(c*r*.87+V((0,0,l*.26)))+V(at);d=M@V((c.x*.28*r/l*1.6,c.y*.28*r/l*1.6,1)).normalized();e=M@c;t=e.cross(d)
      bm=hull([(p+d*z*l*.24+t*x*r*.035+e*h)*1 for z in(-1,1) for x in(1,-1) for h in(-.06*r,.075*r)]);paint(bm,'I')
      if s<0:bmesh.ops.transform(bm,matrix=Matrix.Scale(-1,4,(1,0,0)),verts=bm.verts)
      put(n,bm)
def slats(n,m,c,w,h,k,d=.22,tilt=.5,mir=False,ax='y'):
  """louvres: k blades in a window centred on c, facing ahead"""
  for i in range(k):
    o=(i-(k-1)/2)*h/k
    if ax=='y':box(n,m,(w,h/k*.42,d),(c[0],c[1]+o,c[2]),(tilt,0,0),.012,mir)
    else:box(n,m,(w/k*.42,h,d),(c[0]+o*w/h,c[1],c[2]),(0,tilt,0),.012,mir)
def hub(n,at,r,w,ax='x',mir=False): # a joint seen from its end: race, cap, six bolts
  lath(n,'IITTIIDDSSK',[(r,-w/2),(r,w/2-.05),(r*.96,w/2),(r*.84,w/2),(r*.82,w/2-.05),(r*.66,w/2-.05),(r*.63,w/2+.03),(r*.40,w/2+.05),(r*.38,w/2+.02),(r*.27,w/2+.02),(r*.24,w/2-.03),(0,w/2-.03)],at,ax,32,mir=mir)
  M=E3(AX[ax])
  for i in range(6):a=i*PI/3;p=M@V((math.cos(a)*r*.52,math.sin(a)*r*.52,w/2+.035))+V(at);bolts(n,[tuple(p)],r*.07,tuple(M@V((0,0,1))),mir)

def bake(rays=40,dist=1.1):
  """light that finds its way between the plates, kept as one tone per corner"""
  H=[];g=(1+5**.5)/2
  for i in range(rays):z=math.sqrt((i+.5)/rays);r=math.sqrt(1-z*z);a=2*PI*i/g;H.append(V((r*math.cos(a),r*math.sin(a),z)))
  O={}
  for n,T in N.items():
    P=[tuple(q[0]) for a in((n,n[:-1]) if n[-1]=='?' else(n,n[:-1] if n[-1]=='!' else n+'!')) for _,t,_ in N.get(a,[]) for q in t];bv=BVHTree.FromPolygons(P,[(i,i+1,i+2) for i in range(0,len(P),3)]);memo={};L=[];H_=H[::4] if n[-1]=='?' and len(H)>24 else H
    for m,t,k in T:
      o=[]
      for p,q in t:
        key=(round(p.x,2),round(p.y,2),round(p.z,2),round(q.x,1),round(q.y,1),round(q.z,1));a=memo.get(key)
        if a is None:
          M=q.to_track_quat('Z','Y').to_matrix();s=0;b=p+q*.02
          for h in H_:
            r=bv.ray_cast(b,M@h,dist)
            if r[0] is not None:s+=(1-r[3]/dist)**1.3
          a=memo[key]=1-s/len(H_)
        o.append((p,q,min(1.99,k*(.30+.70*a))))
      L.append((m,o))
    O[n]=L
  return O
def save(O,path,var,extra,UV={}):
  S=lambda b,w:np.frombuffer(b,'u1').reshape(-1,w).T.tobytes();blob=b'';D={};tot=0
  for n,L in O.items():
    for m in MAT:
      ids={};vs=[];ix=[]
      uv=UV.get(n)
      for j,(q,o) in enumerate(L):
        if q!=m:continue
        for e,(p,w,t) in enumerate(o):
          k=(*[round(c*1000) for c in p],*[round(c*127) for c in w],round(t*127),*(uv[j][e] if uv is not None else ()))
          if k not in ids:ids[k]=len(vs);vs.append(k)
          ix.append(ids[k])
      if not ix:continue
      a=np.array(vs,'i4');i=np.array(ix,'i4');big=int(len(vs)>65535);assert abs(a[:,:3]).max()<32767 and not big,n
      blob+=S(np.diff(a[:,:3],axis=0,prepend=0).astype('<i2').tobytes(),6)+a[:,3:6].astype('i1').T.tobytes()+a[:,6].astype('u1').tobytes()+(S(a[:,7:9].astype('<u2').tobytes(),4) if uv is not None else b'')+S(np.diff(i,prepend=0).astype('<i2').tobytes(),2);D.setdefault(n,[]).append([m,len(vs),len(ix)]+([1] if uv is not None else []));tot+=len(ix)//3
  c=zlib.compressobj(9,8,-15);z=c.compress(blob)+c.flush();open(path,'w').write(f'window.{var}='+json.dumps({'k':D,'len':len(blob),'z':base64.b64encode(z).decode(),**extra},separators=(',',':'))+';');print('tris',tot,'bytes',len(z)*4//3)
