# repaints the picture that came with the sculpt: armour white, joints and accents navy, thin gold lines, stencils. run before pack.py
import sys
exec(open('seg.py').read().split("if __name__")[0])
from PIL import ImageDraw,ImageFont,ImageFilter
from scipy.ndimage import gaussian_filter
exec(open('soft.py').read());JF=J
W=4096;T=np.asarray(Image.open(D+'img0').convert('RGB').resize((W,W),Image.LANCZOS)).astype('f4')
uv=U[I]*W;e1=uv[:,1]-uv[:,0];e2=uv[:,2]-uv[:,0];ua=np.abs(e1[:,0]*e2[:,1]-e1[:,1]*e2[:,0]);cnt=np.ceil(ua*1.6+3).astype(int);k=np.repeat(np.arange(len(I)),cnt);r=np.random.default_rng(3);b1=r.random((len(k),2),'f4');q=b1.sum(1)>1;b1[q]=1-b1[q];w3=np.stack([1-b1.sum(1),b1[:,0],b1[:,1]],1);print(len(k))
t=np.einsum('ij,ijk->ik',w3,uv[k].astype('f4')).astype(int).clip(0,W-1);ix=t[:,1]*W+t[:,0];pv=np.einsum('ij,ijk->ik',w3,P[I[k]].astype('f4'));c_=np.maximum(np.bincount(ix,minlength=W*W),1)
pm=np.stack([np.bincount(ix,pv[:,j],W*W)/c_ for j in range(3)],1).astype('f4');nm=np.zeros((W*W,3),'f4');lm=np.full(W*W,-1,int);nm[ix]=n[k];lm[ix]=lab[k]
for _ in range(3): # bleed over the seams
  for s in(1,-1,W,-W):
    e=np.nonzero(lm<0)[0];f=(e+s)%(W*W);h=lm[f]>=0;pm[e[h]]=pm[f[h]];nm[e[h]]=nm[f[h]];lm[e[h]]=lm[f[h]]
ok=lm>=0;im=T.reshape(-1,3).copy();L0=im.mean(1);x,y,z=pm.T;ax=np.abs(x);F=-z;nx,ny,nz=nm.T
pad,ch,th,sh,fa,pe,ft,hd,ua_=[lm==g(q) for q in('pad','chest','thigh','shin','farm','pelvis','foot','head','uarm')]
hue=gaussian_filter((T[...,2]-T[...,0]),3).ravel();sat=hue/np.maximum(gaussian_filter(L0.reshape(W,W),3).ravel(),20);deep=(sat>.36)&(L0<118);blue=ok&(hue>9)&deep|ok&(hue>2)&(L0>12)&(L0<150)&(sh|fa|ch&((F>-.03)|(ax>.043)));pale=ok&(L0>84)&~blue
WH=np.median(im[pale],0);print('white',WH,'navy',np.median(im[blue],0))
# local light and shade of the blue coat, kept when it turns white
m2=blue.reshape(W,W).astype('f4');lb=(gaussian_filter(L0.reshape(W,W)*m2,19)/np.maximum(gaussian_filter(m2,19),.02)).ravel();ref=np.median(L0[blue]);L1=gaussian_filter(L0.reshape(W,W),.9).ravel()
det=np.clip(L1/np.maximum(lb,8),.42,1.18)**.55*np.clip(lb/ref,.6,1.2)**.35
okf=np.maximum(gaussian_filter(ok.reshape(W,W).astype('f4'),4),.02);ok1=np.maximum(gaussian_filter(ok.reshape(W,W).astype('f4'),1.3),.02)
def soft(m,wide=True):a=(gaussian_filter((m&ok).reshape(W,W).astype('f4'),4 if wide else 1.3)/(okf if wide else ok1)).ravel();a=np.clip((a-.3)/.4,0,1);return a*a*(3-2*a)  # a paint edge, not a stair
knee=sh&(F>.008+.0*y)&(y>-.215)&(y<-.07)&(F>.034+(-.13-y)*.35)
kp=sh&(y>-.205)&(F>np.where(y>-.13,.012,.012+(-.13-y)*.55))
cap=ok&kp&pale&(F>.034);pale&=~cap;blue|=cap   # the knee plate is one navy piece, without white splashes
hatch=ch&(ax<.042)&(nz<.2)&(F>-.03)
toW=blue&(L0>np.where(sat>.3,9,20))&((ch&~hatch&((F>-.06)|(ax>.043)))|(sh&~kp&~((y<-.345)&(F>-.03)))|fa)
under=fa&(ny<-.35);
white=toW|pale;rest=blue&~toW;GN=196/WH.mean();sl=lambda q:np.where(q>185,185+(q-185)*.45,q)   # the engine expects light armour at this level
aT,aP,aR=soft(toW),soft(pale),soft(rest);sm=np.maximum(aT+aP+aR,1)
A1=sl((WH*np.array([.97,.985,1.02])*.93)*det[:,None]*GN);A2=sl((.35*im+.65*L0[:,None]*WH/WH.mean())*np.array([.975,.99,1.025])*GN);A3=np.array((50,60,82.))*np.clip(L1/np.median(L0[rest]),.45,3)[:,None]**.45
im=(A1*aT[:,None]+A2*aP[:,None]+A3*aR[:,None]+im*np.maximum(sm-aT-aP-aR,0)[:,None])/sm[:,None];wA=np.clip(aT+aP,0,1);del A1,A2,A3
def coat(m,c):a=(soft(m,False)*wA)[:,None];i=np.nonzero(a[:,0]>0)[0];im[i]=im[i]*(1-a[i])+np.array(c)*np.clip(im[i].mean(1)/190,.25,1.15)[:,None]*a[i]
NAVY=(48,58,78);RED=(150,46,34);GOLD=(178,126,52);INK=(50,54,64)
yel=ok&(im[:,0]-im[:,2]>38)&(L0>70)&(ch|pe);im[yel]=np.array([.62,.63,.66])*L0[yel][:,None]              # no yellow vents
coat(hd&(ax<.018)&(y>.452),NAVY);coat(pe&(ax>.1)&(y<.076),NAVY);coat(pe&(ax>.1)&(np.abs(y-.079)<.0018),GOLD)
coat(ua_&(y<.283)&(ax>.18)&(ax<.24)&(ny<-.2),NAVY)
coat(pad&(ax>.232),NAVY);coat(pad&(np.abs(ax-.229)<.0017),GOLD)
coat(th&(np.abs(y+.052-.25*F)<.0045)&(nx*np.sign(x)>.35),NAVY);coat(th&(np.abs(y+.043-.25*F)<.0016)&(nx*np.sign(x)>.35),GOLD)
coat(sh&(np.abs(y+.335)<.0018)&(F>-.03),GOLD);coat(fa&(ax>.352)&(ax<.368),NAVY);coat(fa&(np.abs(ax-.349)<.0016),GOLD)
coat(ch&(F>0)&(np.abs(y-.272-.3*(ax-.05))<.0018)&(ax>.05),GOLD)
font=lambda s:ImageFont.truetype(next(p for p in['/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf','/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf'] if os.path.exists(p)),s)
def stencil(m,u,v,cu,cv,h,text,c,flip=1,a=.9):
  S=160;f=font(S);bb=f.getbbox(text);A=Image.new('L',(bb[2]+20,S+60));ImageDraw.Draw(A).text((10,0),text,font=f,fill=255);b=A.getbbox();A=np.asarray(A)[b[1]:b[3],b[0]:b[2]];hh,ww=A.shape;s=hh/h;X=((u-cu)*flip*s+ww/2);Y=((cv-v)*s+hh/2);o=np.nonzero(m&white&(X>=0)&(X<ww-1)&(Y>=0)&(Y<hh-1))[0];al=(A[Y[o].astype(int),X[o].astype(int)]/255.*a*np.clip(im[o].mean(1)/170,.3,1))[:,None];im[o]=im[o]*(1-al)+np.array(c)*al;print(text,len(o))
fr=nz<-.25;bk=nz>.25;out=nx*np.sign(x)>.3
for s in(1,-1):
  e=x*s>0;stencil(pad&e&(nz<-.15),x,y,s*.165,.402,.021,'07',INK,-1);stencil(pad&e&(nz>.15),x,y,s*.165,.402,.021,'07',INK)
  stencil(ch&fr&e,x,y,s*.07,.335,.0072,'TERRA' if s>0 else 'TA-07',INK,-1);stencil(ch&bk&e&(F<-.1),x,y,s*.0655,.31,.0062,'NO STEP' if s>0 else 'ECLIPSE',RED if s>0 else INK)
  stencil(pe&out&e,F,y,-.0,.13,.032,'07',INK,s);stencil(th&out&e,F,y,.012,-.022,.0075,'LIFT 38T',RED,s);stencil(sh&out&e,F,y,-.045,-.185,.012,'TA-07',INK,s);stencil(ua_&out&e,F,y,.0,.3,.013,'EODF',INK,s)
o=im.reshape(W,W,3).clip(0,255).astype('u1');import io,json;out=[];got=[];at=0
for t,q in((Image.fromarray(o).filter(ImageFilter.UnsharpMask(1.5,45,2)),90),(Image.open(D+'img2').convert('RGB'),92)):b=io.BytesIO();t.save(b,'WEBP',quality=q,method=5,use_sharp_yuv=True);out.append(b.getvalue());got.append([at,len(out[-1]),t.size[0]]);at+=len(out[-1])
open('/tmp/arclight.roll','wb').write(b''.join(out));json.dump({'main':[got[0],None,got[1]]},open('/tmp/arclight.pics.json','w'));print('pictures',at)
