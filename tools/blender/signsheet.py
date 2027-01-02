# signsheet.py : every sign face of the streets, built at true size out of panels, rails and raised letters and photographed square on -> /tmp/sg/sheet.png (4096 x 4096, see LAY)
# python signsheet.py <part 0..n> : a part is one band of the sheet. Fonts (all OFL): /tmp/kf, see merge.py there
import bpy,sys,os,math,random
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from signwords import W,T
K='/tmp/kf/';F=dict(han=K+'black-han-sans-400.ttf',doh=K+'do-hyeon-400.ttf',jua=K+'jua-400.ttf',gug=K+'gugi-400.ttf',got=K+'nanum-gothic-800.ttf',myj=K+'nanum-myeongjo-800.ttf',hah=K+'hahmlet-700.ttf',yeo=K+'yeon-sung-400.ttf',son=K+'song-myung-400.ttf',pen=K+'nanum-pen-script-400.ttf',sun=K+'sunflower-700.ttf',kir=K+'kirang-haerang-400.ttf',pxb=K+'pretendard/package/dist/public/static/Pretendard-ExtraBold.otf',pbd=K+'pretendard/package/dist/public/static/Pretendard-Bold.otf',pmd=K+'pretendard/package/dist/public/static/Pretendard-Medium.otf')
PX=128. # dots to the metre
def lin(h):
  c=[int(h[i:i+2],16)/255 for i in(1,3,5)];return tuple(v/12.92 if v<.04045 else((v+.055)/1.055)**2.4 for v in c)
bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;FC={};MC={}
def font(k):
  if k not in FC:FC[k]=bpy.data.fonts.load(F[k])
  return FC[k]
def mat(col,kind='paint'):
  k=(col,kind)
  if k in MC:return MC[k]
  m=bpy.data.materials.new(str(k));m.use_nodes=True;N=m.node_tree.nodes;L=m.node_tree.links;b=N['Principled BSDF'];c=lin(col)
  tc=N.new('ShaderNodeNewGeometry')
  def noise(sc,det=4,st=(1,1,1)):
    mp=N.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=st;n=N.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=sc;n.inputs['Detail'].default_value=det;L.new(tc.outputs['Position'],mp.inputs['Vector']);L.new(mp.outputs['Vector'],n.inputs['Vector']);return n
  def ramp(n,a,b_,va,vb):
    r=N.new('ShaderNodeMapRange');r.inputs[1].default_value=a;r.inputs[2].default_value=b_;r.inputs[3].default_value=va;r.inputs[4].default_value=vb;L.new(n.outputs[0],r.inputs[0]);return r
  def mul(a,b_):
    q=N.new('ShaderNodeMath');q.operation='MULTIPLY';L.new(a.outputs[0],q.inputs[0]);L.new(b_.outputs[0],q.inputs[1]);return q
  f=mul(ramp(noise(2.2),.3,.75,.90,1.05),ramp(noise(9,3,(1,.06,1)),.5,.8,1.,.86 if kind in('paint','iron') else .93)) # uneven fade, rain streaks
  v=N.new('ShaderNodeVectorMath');v.operation='SCALE';v.inputs[0].default_value=c;L.new(f.outputs[0],v.inputs['Scale'])
  if kind=='wood':
    g=ramp(noise(26,6,(.05,1,1)),.3,.7,.55,1.25);q=mul(f,g);L.new(q.outputs[0],v.inputs['Scale'])
  L.new(v.outputs[0],b.inputs['Base Color'])
  b.inputs['Roughness'].default_value=dict(paint=.42,flex=.38,metal=.32,wood=.7,iron=.6,acryl=.22).get(kind,.5);b.inputs['Metallic'].default_value=1. if kind=='metal' else 0.
  if kind in('flex','iron','wood'):
    u=N.new('ShaderNodeBump');u.inputs['Strength'].default_value=dict(flex=.10,iron=.35,wood=.5)[kind];u.inputs['Distance'].default_value=.02;L.new((noise(1.1,2,(.6,2,1)) if kind=='flex' else noise(60 if kind=='iron' else 30,5,(1,1,1) if kind=='iron' else (.05,1,1))).outputs[0],u.inputs['Height']);L.new(u.outputs[0],b.inputs['Normal'])
  if kind in('acryl','lit'):b.inputs['Emission Color'].default_value=(*c,1);b.inputs['Emission Strength'].default_value=.22 if kind=='acryl' else .5
  MC[k]=m;return m
def box(x0,y0,x1,y1,z0,z1,m,bev=.006):
  me=bpy.data.meshes.new('b');V=[(x,y,z) for z in(z0,z1) for y in(y0,y1) for x in(x0,x1)];me.from_pydata(V,[],[(0,2,3,1),(4,5,7,6),(0,1,5,4),(2,6,7,3),(0,4,6,2),(1,3,7,5)]);o=bpy.data.objects.new('b',me);S.collection.objects.link(o);me.materials.append(m)
  if bev:q=o.modifiers.new('b','BEVEL');q.width=bev;q.segments=2
  return o
def text(s,fk,cx,cy,w,h,z,d,m,sh=None,al='CENTER',sp=1.,bev=.004,grow=0.): # fitted into w by h; d thick, face at z+d
  c=bpy.data.curves.new('t','FONT');c.body=s;c.font=font(fk);c.size=1;c.align_x='LEFT';c.align_y='BOTTOM_BASELINE';c.space_character=sp;c.resolution_u=5;c.offset=grow
  o=bpy.data.objects.new('t',c);S.collection.objects.link(o);bpy.context.view_layer.update();B=[o.bound_box[i] for i in(0,6)];bw=B[1][0]-B[0][0];bh=B[1][1]-B[0][1];k=min(w/max(bw,1e-4),h/max(bh,1e-4))
  c.extrude=d/2/k;c.bevel_depth=bev/k if d>.01 else 0;c.bevel_resolution=1;o.scale=(k,k,k);W2=bw*k;x=cx-W2/2 if al=='CENTER' else cx if al=='LEFT' else cx-W2;o.location=(x-B[0][0]*k,cy-bh*k/2-B[0][1]*k,z+d/2);c.materials.append(m);return W2,bh*k
def pick(t,look,r):
  if t in('치과','피부과','안과','정형외과','은행','세무회계','의원','사무실','휴대폰','안경'):return r.choice(['pxb','got','pbd','doh'])
  if t in('한의원','국밥','국수','횟집','고깃집'):return r.choice(['yeo','son','myj','han','doh'])
  if t in('커피','의류','화장품','네일','꽃집','빵집','미용실','초밥','모텔'):return r.choice(['pbd','hah','myj','sun','pmd','gug'])
  if t in('분식','치킨','식당','호프','편의점','마트','문구','미술학원','동물병원','피자'):return r.choice(['jua','doh','han','sun','kir' if t in('호프','분식') else 'jua'])
  return r.choice(['doh','han','got','pxb','jua'])
def board(i,t,name,small,look,cs): # 4 by 1 metres, lower left at 0,0
  r=random.Random(i*31+7);g,a,c=W[cs];X=(i%8)*4.;Y=-(i//8+1)*1.;fk=pick(t,look,r);e=.02;x0,x1,y0,y1=X+e,X+4-e,Y+e,Y+1-e
  sm='got' if fk in('han','jua','doh','kir','pen') else 'pbd';n=len(name.replace(' ',''))
  if look=='f': # printed cloth in an alloy frame; a block in the second colour carries the small line
    box(x0,y0,x1,y1,0,.05,mat('#a9adb0','metal'));box(x0+.035,y0+.035,x1-.035,y1-.035,.04,.056,mat(g,'flex'),0);k=r.randrange(4);z=.057;bx0,bx1,by0,by1=x0+.05,x1-.05,y0+.05,y1-.05
    if k==0:
      w=1.05;box(bx0-.014,by0-.014,bx0+w,by1+.014,z-.02,z,mat(c,'flex'),0);text(t,'han' if r.random()<.5 else 'doh',bx0+w/2,Y+.60,w*.80,.36,z,.001,mat(g,'flex'));text(small.split(' · ')[0],sm,bx0+w/2,Y+.24,w*.82,.13,z,.001,mat(g,'flex'));text(name,fk,bx0+w+(bx1-bx0-w)/2,Y+.5,(bx1-bx0-w)*.88,.56,z,.001,mat(a,'flex'))
    elif k==1:
      box(bx0-.014,by0-.014,bx1+.014,by0+.20,z-.02,z,mat(c,'flex'),0);text(small,sm,(bx0+bx1)/2,by0+.093,3.3,.125,z,.001,mat(g,'flex'),sp=1.15);text(name,fk,(bx0+bx1)/2,Y+.60,3.45,.50,z,.001,mat(a,'flex'))
    elif k==2:
      w=.95;box(bx1-w,by0-.014,bx1+.014,by1+.014,z-.02,z,mat(c,'flex'),0);P=small.split(' · ');m=len(P[:3])
      for j,q in enumerate(P[:3]):text(q,sm,bx1-w/2,Y+.5+((m-1)/2-j)*.26,w*.82,.17,z,.001,mat(g,'flex'))
      text(name,fk,bx0+(bx1-bx0-w)/2,Y+.5,(bx1-bx0-w)*.9,.58,z,.001,mat(a,'flex'))
    else:
      text(name,fk,(bx0+bx1)/2,Y+.56,3.0,.58,z+.0005,.001,mat(a,'flex'));text(small,sm,(bx0+bx1)/2,by0+.10,3.2,.115,z,.001,mat(c,'flex'),sp=1.1)
      for s in(bx0+.16,bx1-.16):box(s-.10,by0+.02,s+.10,by1-.02,z-.02,z,mat(c,'flex'),0)
  elif look=='c': # raised letters on a folded panel
    box(x0,y0,x1,y1,0,.10,mat(g));
    for q in(1,2):box(X+q*4/3-.004,y0,X+q*4/3+.004,y1,.099,.1005,mat('#14161a'),0)
    k=r.randrange(3);z=.10;fm=mat(a,'acryl');TH=.03 if sum(lin(a))<sum(lin(g)) else .06
    if k==0:w,_=text(name,fk,X+.28,Y+.5,2.45,.52,z+.006,TH,fm,al='LEFT');text(small,sm,x1-.18,Y+.36,min(.95,3.4-w-.1),.16,z,.02,mat(c,'acryl'),al='RIGHT',bev=.001)
    elif k==1:text(name,fk,X+2,Y+.60,3.3,.46,z+.006,TH,fm);text(small,sm,X+2,Y+.19,3.0,.15,z,.02,mat(c,'acryl'),bev=.001,sp=1.12)
    else:
      box(X+.22,Y+.2,X+.82,Y+.8,z,z+.03,mat(c,'acryl'),.03);text(t[0] if len(t)>2 else t[:2],'han',X+.52,Y+.5,.42,.36,z+.03,.012,mat(g),bev=.001);text(name,fk,X+2.38,Y+.57 if r.random()<.6 else Y+.5,2.9,.48,z+.006,TH,fm);text(small,sm,X+2.38,Y+.17,2.6,.125,z,.016,mat(a,'acryl'),bev=.001)
  elif look=='r': # letters on a bare rail, the wall itself behind them
    w,h=text(name,fk,X+2,Y+.56,3.5,.56,.07,.07,mat(a if g in('#eceae4','#f1efea','#eef1f2') else '#f4f4f0','acryl'));m=mat('#8e9296','metal')
    for y in(.44,.66):box(X+2-w/2-.05,Y+y-.022,X+2+w/2+.05,Y+y+.022,.02,.06,m,.004)
    text(small,sm,X+2+w/2,Y+.16,2.4,.13,.03,.03,mat(c if c!='#ffffff' else a,'acryl'),al='RIGHT',bev=.001)
  elif look=='w': # planks or an iron plate
    wd=cs in('brown','ivory') or r.random()<.5
    if wd:
      for q in range(4):box(x0,y0+q*(y1-y0)/4+.004,x1,y0+(q+1)*(y1-y0)/4-.004,0,.05+.006*r.random(),mat(g if cs!='black' else '#2b211a','wood'),.004)
    else:
      box(x0,y0,x1,y1,0,.05,mat('#26272a','iron'))
      for q in(.10,3.90):
        for y in(.1,.9):box(X+q-.02,Y+y-.02,X+q+.02,Y+y+.02,.05,.062,mat('#77797c','metal'),.008)
    text(name,fk,X+2,Y+.58,2.7 if n<5 else 3.3,.50,.065,.03,mat(a if cs!='ivory' else a,'acryl'));text(small,sm,X+2,Y+.17,2.8,.12,.055,.01,mat(a,'acryl'),bev=.001,sp=1.25)
  else: # quiet letters standing off a plain plate, lit from behind
    box(x0,y0,x1,y1,0,.06,mat(g));text(name,fk,X+2,Y+.56,2.5 if n<5 else 3.2,.42,.10,.03,mat(a),sp=1.06);text(small,sm,X+2,Y+.20,2.4,.10,.06,.008,mat(a),bev=.0005,sp=1.3)
def blade(i,t,cs): # 1 by 2.75, a light box on edge; the block at the top is left empty for the storey (TAG)
  r=random.Random(i*17+3);g,a,c=W[cs];X=(i%32)*1.;Y=-(i//32+1)*2.75;x0,x1,y0,y1=X+.01,X+.99,Y+.01,Y+2.74;k=i%3;box(x0,y0,x1,y1,0,.04,mat(g,'flex'),.01);z=.041;top=y1-.46;bot=y0
  box(x0+.01,y1-.46,x1-.01,y1-.01,z-.01,z+.001,mat('#1b1c1f' if k==0 else '#b3161c' if k==1 else '#12305f','flex'),0)
  if k==2:box(x0+.01,y0+.01,x1-.01,y0+.10,z-.01,z+.001,mat(c,'flex'),0);bot=y0+.10
  if k==1:
    for q in(x0+.03,x1-.06):box(q,y0+.04,q+.03,top-.04,z-.01,z+.001,mat(c,'flex'),0)
  if t=='약국':
    bpy.ops.mesh.primitive_cylinder_add(vertices=48,radius=.36,depth=.03,location=(X+.5,Y+1.60,.05));bpy.context.object.data.materials.append(mat('#b3161c','flex'));text('약','han',X+.5,Y+1.60,.42,.42,.066,.001,mat('#ffffff','flex'))
    for j,ch in enumerate('약국'):text(ch,'han',X+.5,Y+.92-j*.5,.5,.42,z,.001,mat(a,'flex'))
    return
  L=list(t);n=len(L);st=(top-bot-.10)/n;hh=min(.66,st*.86);fk=r.choice(['han','doh','pxb','jua','got'])
  for j,ch in enumerate(L):text(ch,fk,X+.5,top-.05-(j+.5)*st,.74,hh,z,.001,mat(a,'flex'))
PANE='치과 피부과 한의원 안과 정형외과 의원 태권도 음악학원 미술학원 독서실 학원 헬스장 노래연습장 당구장 피시방 마사지 네일 미용실 세무회계 호프 커피'.split()
FILM=['#f4f4f0','#d8362c','#f4f4f0','#f2c53a','#f4f4f0','#4f9be0','#f4f4f0']
def film(i,t): # one letter a pane: 9 trades of 5 letters a row, 84 dots a letter
  fk=['pxb','doh','got','han'][i%4]
  for j,ch in enumerate(t):X=(i%9*5+j)*84/PX;Y=-(i//9+1)*84/PX;text(ch,fk,X+42/PX,Y+42/PX,74/PX,74/PX,0,.001,mat(FILM[i*3%7],'lit'))
BAN=[('임대 문의','1층 상가 40평 · 권리금 없음','#f3f2ec','#b3201f','#1c1d1f'),('겨울방학 특강 모집','초등 · 중등 · 고등 수학','#12305f','#ffd34d','#ffffff'),('축 개업','오늘 오픈 · 전 메뉴 할인','#b3161c','#ffffff','#ffd34d'),('신규 회원 모집','3개월 등록 시 1개월 더','#1b1c1f','#ffe14d','#ffffff'),('점포 정리','마지막 세일 · 전 품목 50%','#ffdf2e','#b3161c','#1c1d1f'),('주민총회 안내','1월 15일 저녁 7시 주민센터','#f3f2ec','#0d4a92','#1c1d1f'),('재건축 조합 설립','동의서 접수 중','#0e5233','#ffffff','#ffe08a'),('대피소 안내','지하철역 2번 출구 방향','#0f6b57','#ffffff','#ffe08a')]
def banner(i,a,b,g,c1,c2): # printed cloth, 8 by 1.625
  X=(i%4)*8.;Y=-(i//4+1)*1.625;r=random.Random(i);box(X+.02,Y+.03,X+7.98,Y+1.595,0,.012,mat(g,'flex'),0);text(a,['han','doh','jua','pxb'][i%4],X+4,Y+1.02,7.0,.72,.013,.001,mat(c1,'flex'));text(b,'got',X+4,Y+.33,6.6,.34,.013,.001,mat(c2,'flex'))
  for s in(.10,7.90):
    for y in(.14,1.48):box(X+s-.03,Y+y-.03,X+s+.03,Y+y+.03,.012,.02,mat('#8e9296','metal'),.01)
def shoot(W_,H_,out,samp=24): # W_ by H_ metres from 0,0 down
  cam=bpy.data.cameras.new('c');cam.type='ORTHO';cam.ortho_scale=W_;o=bpy.data.objects.new('c',cam);S.collection.objects.link(o);o.location=(W_/2,-H_/2,10);S.camera=o
  su=bpy.data.lights.new('s','SUN');su.energy=2.1;su.angle=.5;so=bpy.data.objects.new('s',su);S.collection.objects.link(so);so.rotation_euler=(-.55,.28,0) # from above, a little from the left
  w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.9,.95,1,1);w.node_tree.nodes['Background'].inputs[1].default_value=.55
  S.render.engine='CYCLES';S.cycles.samples=samp;S.cycles.use_denoising=True;S.cycles.max_bounces=3;S.render.film_transparent=True;S.view_settings.view_transform='Standard';S.render.resolution_x=round(W_*PX);S.render.resolution_y=round(H_*PX);S.render.image_settings.color_mode='RGBA';S.render.filepath=out;bpy.ops.render.render(write_still=True)
ALL=[(t,*q) for t,b in T for q in b]
if __name__=='__main__':
  p=sys.argv[1];a,b=(int(v) for v in(sys.argv[2:4] if len(sys.argv)>3 else (0,999)))
  if p=='board':
    for i,q in enumerate(ALL):
      if a<=i<b:board(i-a,*q)
    shoot(32.,math.ceil((min(b,len(ALL))-a)/8)*1.,f'/tmp/sg/board{a}.png')
  if p=='blade':
    CS=list(W)
    for i in range(64):t,q=T[i%50][0],T[i%50][1];blade(i,t,q[0][3] if i<50 else CS[i*5%len(CS)])
    shoot(32.,5.5,'/tmp/sg/blade.png')
  if p=='film':
    for i,t in enumerate(PANE):film(i,t)
    shoot(32.,2.,'/tmp/sg/film.png',8)
  if p=='ban':
    for i,q in enumerate(BAN):banner(i,*q)
    shoot(32.,3.25,'/tmp/sg/ban.png')
