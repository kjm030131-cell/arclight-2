# livery.py : one painted sheet for all the armour of a machine. Every plate is unfolded, and what a builder would put on it is drawn in the plate's own space:
# an inner line that follows its outline, screws along that line, access hatches where there is room, split lines, stencils, and the dirt that gathers in all of these.
import mech,bpy,bmesh,math,os,io,base64,json;from mech import *
from scipy.spatial import cKDTree
from scipy import ndimage as ND
from PIL import Image,ImageDraw,ImageFont
def unfold(O,keys,margin=.0015):
  """-> {key: [tri][3](u,v)} 0..1"""
  for o in list(SC.objects):bpy.data.objects.remove(o)
  # linings and faces that never see daylight take no room on the sheet
  see={n:[m in 'ABC' and max(c for _,_,c in o)>.44 for m,o in O[n]] for n in keys};full={n:np.full((len(O[n]),3,2),-1.,'f4') for n in keys};O={n:[t for t,k in zip(O[n],see[n]) if k] for n in keys}
  me=bpy.data.meshes.new('a');P=[];F=[];at={};ids={}
  for n in keys:
    at[n]=len(F)
    for _,o in O[n]:
      f=[]
      for p,_,_ in o:
        k=(n,round(p[0],4),round(p[1],4),round(p[2],4))
        if k not in ids:ids[k]=len(P);P.append(tuple(p))
        f.append(ids[k])
      F.append(f)
  bad=[i for i,f in enumerate(F) if len(set(f))<3]
  me.from_pydata(P,[],[f if len(set(f))==3 else (f[0],f[0]+1 if f[0]+1<len(P) else 0,f[0]+2 if f[0]+2<len(P) else 1) for f in F]);o=bpy.data.objects.new('a',me);SC.collection.objects.link(o);bpy.context.view_layer.objects.active=o;o.select_set(True)
  bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.smart_project(angle_limit=math.radians(62),island_margin=margin,area_weight=.3,correct_aspect=False,scale_to_bounds=False);bpy.ops.uv.select_all(action='SELECT');bpy.ops.uv.average_islands_scale();bpy.ops.uv.pack_islands(rotate=True,rotate_method='CARDINAL',scale=True,margin_method='FRACTION',margin=margin,shape_method='CONCAVE');bpy.ops.object.mode_set(mode='OBJECT')
  uv=np.zeros(len(me.loops)*2,'f4');me.uv_layers.active.data.foreach_get('uv',uv);uv=uv.reshape(-1,3,2).clip(0,1);assert len(uv)==len(F)
  for n in keys:full[n][np.array(see[n],bool)]=uv[at[n]:at[n]+len(O[n])]
  print('shown',sum(map(sum,see.values())),'of',sum(map(len,see.values())));return full
rng=np.random.default_rng(7)
LAT=rng.random((32,32,32)).astype('f4')
def noise(P,f):return ND.map_coordinates(LAT,(P*f).T%32,order=1,mode='grid-wrap')
def fbm(P,f):return (noise(P,f)+.5*noise(P+9.1,f*2.1)+.25*noise(P+3.7,f*4.3))/1.75
def glyph(t,h=96):
  ft=ImageFont.truetype(FONT,h) if FONT else ImageFont.load_default(h);b=ft.getbbox(t);im=Image.new('L',(b[2]-b[0]+8,b[3]-b[1]+8));ImageDraw.Draw(im).text((4-b[0],4-b[1]),t,255,font=ft);return np.array(im,'f4')/255
FONT=next((f for f in('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf','/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf') if os.path.exists(f)),None)
def sheet(O,UV,keys,R=2048,mid=(),words=(),calm=False):
  """-> height, paint, dirt : 0..255 images. mid: parts that are not mirrored, so they may carry letters"""
  pos=np.zeros((R,R,3),'f4');nrm=np.zeros((R,R,3),'f4');own=np.full((R,R),-1,'i4');T=[];NR=[];UVs=[];KI=[]
  for ki,n in enumerate(keys):
    k=UV[n][:,0,0]>=0
    if k.any():T.append(np.array([[tuple(p) for p,_,_ in o] for _,o in O[n]],'f4')[k]);UVs.append(UV[n][k]);KI+=[ki]*int(k.sum())
  T=np.concatenate(T);U=np.concatenate(UVs)*R-.5;KI=np.array(KI);fn=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);A=np.linalg.norm(fn,axis=1);fn/=np.maximum(A,1e-9)[:,None]
  # bodies: plates that share corners
  K=np.round(T.reshape(-1,3)*2000).astype('i8');K=np.c_[np.repeat(KI,3),K];_,vid=np.unique(K,axis=0,return_inverse=True);vid=vid.reshape(-1,3)
  from scipy.sparse import coo_matrix;from scipy.sparse.csgraph import connected_components as CC
  nv=vid.max()+1;g=coo_matrix((np.ones(len(vid)*2),(np.r_[vid[:,0],vid[:,1]],np.r_[vid[:,1],vid[:,2]])),(nv,nv));nc,lab=CC(g,directed=False);body=lab[vid[:,0]]
  # edges where a plate turns sharply are its outline
  E=np.sort(np.r_[vid[:,[0,1]],vid[:,[1,2]],vid[:,[2,0]]],axis=1);ft=np.tile(np.arange(len(vid)),3);VX=np.zeros((nv,3),'f4');VX[vid.ravel()]=T.reshape(-1,3);od=np.lexsort((E[:,1],E[:,0]));E=E[od];ft=ft[od];same=(E[1:]==E[:-1]).all(1);i=np.nonzero(same)[0];sh=(fn[ft[i]]*fn[ft[i+1]]).sum(1)<math.cos(math.radians(30));ee=E[i[sh]];eb=body[ft[i[sh]]]
  SP=[];SB=[]
  for (a,b),c in zip(ee,eb):
    L=np.linalg.norm(VX[a]-VX[b]);k=max(2,int(L/.025)+1);t=np.linspace(0,1,k)[:,None];SP.append(VX[a]*(1-t)+VX[b]*t);SB.append(np.full(k,c))
  SP=np.concatenate(SP);SB=np.concatenate(SB)
  # every texel learns where on the machine it lies
  for j in range(len(T)):
    u=U[j];lo=np.maximum(np.floor(u.min(0)).astype(int),0);hi=np.minimum(np.ceil(u.max(0)).astype(int),R-1);d=(u[1,0]-u[0,0])*(u[2,1]-u[0,1])-(u[2,0]-u[0,0])*(u[1,1]-u[0,1])
    if abs(d)<1e-6 or (hi<lo).any():continue
    X=np.arange(lo[0],hi[0]+1)[None,:];Y=np.arange(lo[1],hi[1]+1)[:,None];b=((X-u[0,0])*(u[2,1]-u[0,1])-(u[2,0]-u[0,0])*(Y-u[0,1]))/d;c=((u[1,0]-u[0,0])*(Y-u[0,1])-(X-u[0,0])*(u[1,1]-u[0,1]))/d;e=.5/max(1,abs(d)**.5)+.02;ok=(b>=-e)&(c>=-e)&(b+c<=1+e)
    if not ok.any():continue
    y,x=np.nonzero(ok);b=b[y,x,None];c=c[y,x,None];y+=lo[1];x+=lo[0];pos[y,x]=T[j,0]*(1-b-c)+T[j,1]*b+T[j,2]*c;nrm[y,x]=fn[j];own[y,x]=j
  ys,xs=np.nonzero(own>=0);P=pos[ys,xs];Nn=nrm[ys,xs];ow=own[ys,xs];B=body[ow];M=len(P);print('sheet fill',round(M/R/R,2),'texel',round(math.sqrt(A.sum()/2/M)*1000,1),'mm, plates',nc)
  H=np.zeros(M,'f4');C=np.full(M,.5,'f4');D=np.zeros(M,'f4');order=np.argsort(B,kind='stable');cut=np.searchsorted(B[order],np.arange(nc+1));so=np.argsort(SB,kind='stable');scut=np.searchsorted(SB[so],np.arange(nc+1));area=np.bincount(body,A/2,nc);tx=math.sqrt(A.sum()/2/M);ln=max(.0085,tx*.72);name=[keys[k] for k in KI];first=np.zeros(nc,int);first[body[::-1]]=np.arange(len(body))[::-1];gl=[glyph(w) for w in words];wi=0;tri=glyph('▲') if FONT else None
  box_=lambda a,b,w,h,ch:np.maximum(np.maximum(np.abs(a)-w,np.abs(b)-h),(np.abs(a)+np.abs(b)-w-h+ch)*.707)
  for c in range(nc):
    q=order[cut[c]:cut[c+1]];s=so[scut[c]:scut[c+1]]
    if len(q)<40 or len(s)<3:continue
    p=P[q];nn=Nn[q];d=cKDTree(SP[s]).query(p)[0].astype('f4');h=np.zeros(len(q),'f4');col=np.zeros(len(q),'f4');dm=d.max();key=name[first[c]];col+=(rng.random()-.5)*(.015 if calm else .05)
    gr=lambda v,w=ln:np.exp(-(v/w)**2)
    D[q]+=.42*np.exp(-d/.030)
    if area[c]>.25 and dm>.14:
      ins=min(.11,dm*.42);kind=rng.random()
      if kind<.62 or calm:h-=.9*gr(d-ins)
      else:h+=.55*np.clip((d-ins)/.018+.5,0,1);D[q]+=.3*np.exp(-np.abs(d-ins)/.016)
      # screws along the line, as even as the plate allows
      band=np.nonzero(np.abs(d-ins*.52)<.008)[0]
      ctr=p.mean(0);w_,v_=np.linalg.eigh(np.cov((p-ctr).T)+1e-9*np.eye(3));ax=v_[:,2]
      if len(band)>6:
        bp=p[band];bp=bp[np.argsort((bp-ctr)@ax,kind='stable')];got=[];step=(.24 if area[c]<1.5 else .30)*(2.1 if calm else 1)
        cell={}
        for x in bp:
          k=tuple((x//step).astype(int));
          if any(((x-g)**2).sum()<step*step for i in(-1,0,1) for j in(-1,0,1) for l in(-1,0,1) for g in cell.get((k[0]+i,k[1]+j,k[2]+l),())):continue
          cell.setdefault(k,[]).append(x);got.append(x)
        r=cKDTree(np.array(got)).query(p)[0];rr=max(.020,tx*1.5);h-=.75*gr(r-rr,ln*.8);h+=.25*(r<rr*.7);D[q]+=.35*np.exp(-r/.022)
      # long plates are made of two or three
      e=(p-ctr)@ax;ex=np.percentile(e,[2,98]);span=ex[1]-ex[0];side=np.cross(nn.mean(0)+1e-6,ax);side/=np.linalg.norm(side)+1e-9;z=(p-ctr)@side
      if span>1.15:
        for k in range(1,int(span/.85)+1):
          e0=ex[0]+span*(k+rng.uniform(-.12,.12))/(int(span/.85)+1);jog=rng.choice([-1,1])*rng.uniform(.05,.10);z0=rng.uniform(-.3,.3)*np.std(z);f=e-e0-jog*np.clip((z-z0)/.07+.5,0,1);ok=d>ins*1.0;h-=.95*gr(f)*ok;col+=(f>0)*(rng.random()-.5)*(.02 if calm else .07)*ok;D[q]+=.30*np.exp(-np.abs(f)/.016)*ok
      # hatches: where there is most room, square to the plate
      free=d.copy()
      for k in range(int(area[c]>2.2)+int(area[c]>7) if calm else 1+int(area[c]>1.2)+int(area[c]>3)+int(area[c]>6)): # calm: one colour to a plate. Lines, a few screws, a hatch where there is real room, and nothing printed on it
        free_=np.where(h<-.35,0,free);i=int(np.argmax(free_*(.85+.3*rng.random(len(q)))));room=free[i]
        if room<.17:break
        o=p[i];nv=nn[i];t=ax-nv*(ax@nv);t/=np.linalg.norm(t)+1e-9;b=np.cross(nv,t);v=p-o;a1=v@t;b1=v@b;on=(np.abs(v@nv)<.10)&((nn@nv)>.72);w=min(.34,room*.66)*rng.uniform(.8,1);hh=w*rng.choice([.42,.55,.7]);ty=.5 if calm else rng.random();f=box_(a1,b1,w,hh,hh*.35)
        free=np.where(on,np.minimum(free,np.maximum(0,f-.03)),free);near=f<.02;h=np.where(near&on,h*0,h);col=np.where((f<0)&on,col+(-.10 if ty<.22 else .0),col)
        h-=.95*gr(f)*on;D[q]+=.4*np.exp(-np.abs(f)/.016)*on
        letters=len(gl) and any(key.startswith(m) for m in mid)
        if ty<.22: # a grille
          g=(f<-.035)&on;h-=g*.9*(.5+.5*np.sign(np.sin(b1/max(.030,tx*2.4)*math.pi)));col=np.where(g,-.16,col)
        elif ty<.72 or not letters: # four screws and a latch
          for x,y in((1,1),(1,-1),(-1,1),(-1,-1)):r=np.hypot(a1-x*(w-.05),b1-y*(hh-.045));h-=.8*gr(r-max(.016,tx*1.3),ln*.7)*on
          h-=.8*(box_(a1,b1,w*.30,max(.014,tx*1.3),.004)<0)*on
        if letters and k<2: # stencil beside it
          G=gl[wi%len(gl)];wi+=1;tw=min(w*1.5,.50);th=tw*G.shape[0]/G.shape[1]
          if th>.12:tw*=.12/th;th=.12
          up=np.array([0,1,0])-nv*nv[1];up=up/np.linalg.norm(up) if np.linalg.norm(up)>.3 else b;rt=np.cross(up,nv);A1=v@rt;B1=v@up+hh*.0+ (abs(t@up)*w+abs(b@up)*hh) +.05+th/2;gx=((A1*(-1 if key.startswith('shield') else 1)/tw+.5)*G.shape[1]);gy=((.5-B1/th)*G.shape[0]);ins_=(gx>=0)&(gx<G.shape[1]-1)&(gy>=0)&(gy<G.shape[0]-1)&on
          col=np.where(ins_,np.maximum(col,ND.map_coordinates(G,[gy.clip(0,G.shape[0]-1),gx.clip(0,G.shape[1]-1)],order=1)*.5*(d>.02)),col)
        elif not calm and room>.24 and rng.random()<.5: # a warning flash instead: three slanted bars
          A1=a1;B1=b1-hh-.07;g=(np.abs(A1)<w*.6)&(np.abs(B1)<.028)&on&(np.mod(A1+B1,.085)<.045)&(d>.02);col=np.where(g,.5,col)
      if not calm and area[c]>2.5 and rng.random()<.55: # a fine line of colour inside the edge
        g=(np.abs(d-ins*1.55)<max(.010,tx))&(h>-.3)&(((p-ctr)@ax)>ex[0]+span*.55);col=np.where(g,.5,col)
    H[q]=h;C[q]+=col
  # dirt: runs down from everything that holds water, and is never even
  q=np.stack([P[:,0]*9,P[:,1]*1.1,P[:,2]*9],1);run=fbm(q,1.);D=np.clip(D*(.25+1.1*fbm(P,2.3))+.55*np.clip(run-.52,0,1)*2*(np.abs(Nn[:,1])<.8)+.25*np.clip(fbm(P,1.1)-.5,0,1),0,1)
  out=[];full=np.zeros((R,R),bool);full[ys,xs]=True;ix=ND.distance_transform_edt(~full,return_distances=False,return_indices=True)
  for v,f in((H,lambda v:128+95*np.clip(v,-1.3,1.3)),(C,lambda v:255*np.clip(v,0,1)),(D,lambda v:255*v)):
    im=np.zeros((R,R),'f4');im[ys,xs]=f(v);im=im[ix[0],ix[1]];out.append(Image.fromarray(im.clip(0,255).astype('u1'))) # row 0 is v=0
  return out
def write(imgs,path,var,q=(78,80,55)):
  o=[]
  for im,k in zip(imgs,q):b=io.BytesIO();im.convert('RGB').save(b,'WEBP',quality=k,method=6);o.append(base64.b64encode(b.getvalue()).decode());print('sheet bytes',len(o[-1]))
  open(path,'w').write(f'window.{var}='+json.dumps(o)+';')
