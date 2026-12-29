# levels and stencils on the joined sheet, then the three pictures of the pack. run before pack.py
import sys
exec(open('seg.py').read().split('\nif __name__')[0])
from PIL import ImageDraw,ImageFont,ImageFilter
from scipy.ndimage import distance_transform_edt
import io,json
W=4096;U=np.load('uv.npy').astype('f4');im=np.asarray(Image.open('at_c.png').convert('RGB')).astype('f4').reshape(-1,3).copy()
uv=U[I]*W;e1=uv[:,1]-uv[:,0];e2=uv[:,2]-uv[:,0];ua=np.abs(e1[:,0]*e2[:,1]-e1[:,1]*e2[:,0]);w_=np.isin(lab,[g(q) for q in('pad','chest','thigh','shin','pelvis','uarm')]);cnt=np.where(w_,np.ceil(ua*1.5+3),0).astype(int);k=np.repeat(np.arange(len(I)),cnt);r=np.random.default_rng(3);b1=r.random((len(k),2),'f4');q=b1.sum(1)>1;b1[q]=1-b1[q];w3=np.stack([1-b1.sum(1),b1[:,0],b1[:,1]],1);print(len(k))
t=np.einsum('ij,ijk->ik',w3,uv[k].astype('f4')).astype(int).clip(0,W-1);ix=t[:,1]*W+t[:,0];pm=np.zeros((W*W,3),'f4');nm=np.zeros((W*W,3),'f4');lm=np.full(W*W,-1,'i2');pm[ix]=np.einsum('ij,ijk->ik',w3,P[I[k]].astype('f4'));nm[ix]=n[k];lm[ix]=lab[k];del k,t,b1,w3
for _ in range(3):
  for s in(1,-1,W,-W):
    e=np.nonzero(lm<0)[0];f=(e+s)%(W*W);h=lm[f]>=0;pm[e[h]]=pm[f[h]];nm[e[h]]=nm[f[h]];lm[e[h]]=lm[f[h]]
L0=im.mean(1);white=L0>130;WH=np.median(im[white&(lm>=0)],0);print('white',WH);GN=202/WH.mean()
q=np.clip((L0-90)/70,0,1)[:,None];im=im*(1+(GN-1)*q);im=np.where(im>205,205+(im-205)*.5,im)
x,y,z=pm.T;ax=np.abs(x);F=-z;nx,ny,nz=nm.T;INK=(46,50,60);RED=(150,46,34)
font=lambda s:ImageFont.truetype(next(p for p in['/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf','/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf'] if os.path.exists(p)),s)
def stencil(m,u,v,cu,cv,h,text,c,flip=1,a=.88):
  S=160;f=font(S);bb=f.getbbox(text);A=Image.new('L',(bb[2]+20,S+60));ImageDraw.Draw(A).text((10,0),text,font=f,fill=255);b=A.getbbox();A=np.asarray(A)[b[1]:b[3],b[0]:b[2]];hh,ww=A.shape;s=hh/h;X=((u-cu)*flip*s+ww/2);Y=((cv-v)*s+hh/2);o=np.nonzero(m&white&(X>=0)&(X<ww-1)&(Y>=0)&(Y<hh-1))[0];al=(A[Y[o].astype(int),X[o].astype(int)]/255.*a*np.clip(L0[o]/170,.3,1))[:,None];im[o]=im[o]*(1-al)+np.array(c)*al;print(text,len(o))
pad,ch,th,sh,pe,ua_=[lm==g(q) for q in('pad','chest','thigh','shin','pelvis','uarm')];out=nx*np.sign(x)>.3
for s in(1,-1):
  e=x*s>0;stencil(pad&e&(nz<-.15),x,y,s*.185,.352,.024,'07',INK,-1);stencil(pad&e&(nz>.15),x,y,s*.2,.35,.026,'07',INK)
  stencil(ch&(nz>.25)&e&(F<-.1),x,y,s*.115,.36,.007,'NO STEP' if s>0 else 'ECLIPSE',RED if s>0 else INK);stencil(ch&(nz<-.2)&e&(F>.0),x,y,s*.085,.295,.0068,'TERRA' if s>0 else 'TA-07',INK,-1)
  stencil(ch&out&e&(F<-.08),F,y,-.105,.27,.02,'07',INK,s);stencil(pe&out&e,F,y,0,.05,.018,'07',INK,s);stencil(th&out&e,F,y,.0,-.035,.0075,'LIFT 38T',RED,s);stencil(sh&out&e,F,y,-.02,-.345,.0115,'TA-07',INK,s);stencil(ua_&out&e,F,y,.0,.225,.012,'EODF',INK,s)
import pickle
D_=np.load('done.npy');d=distance_transform_edt(~D_)
def save(a,sz,ql,flat):
  a=np.where((d>10)[...,None],np.array(flat,'f4'),a);p=Image.fromarray(a.clip(0,255).astype('u1'));p=p if sz==W else p.resize((sz,sz),Image.LANCZOS);b=io.BytesIO();p.save(b,'WEBP',quality=ql,method=5,use_sharp_yuv=True);return b.getvalue(),sz
rd=lambda n_:np.asarray(Image.open(n_).convert('RGB')).astype('f4')
from concurrent.futures import ThreadPoolExecutor as TP
sh_=np.asarray(Image.fromarray(im.reshape(W,W,3).clip(0,255).astype('u1')).filter(ImageFilter.UnsharpMask(1.4,40,2))).astype('f4')
with TP(3) as ex:R_=list(ex.map(lambda j:save(*j),[(sh_,4096,88,(120,120,118)),(rd('at_o.png'),2048,82,(255,150,0)),(rd('at_n.png'),4096,88,(128,128,255))]))
got=[];at=0
for b,s in R_:got.append([at,len(b),s]);at+=len(b)
open('/tmp/arclight.roll','wb').write(b''.join(b for b,_ in R_));json.dump({'main':got},open('/tmp/arclight.pics.json','w'));print('pictures',got)
