# paints colour blocks, stencils and stripes into the picture that came with the mesh. python3 paint.py out.jpg
import numpy as np,sys
from PIL import Image,ImageDraw,ImageFont,ImageFilter
exec(open('seg.py').read().split("np.save('lab.npy'")[0])
W=4096;T=np.asarray(Image.open(D+'img0').convert('RGB').resize((W,W),Image.LANCZOS)).astype('f4');g=lambda q:names.index(q);uv=U[I]*W;e1=uv[:,1]-uv[:,0];e2=uv[:,2]-uv[:,0];ua=np.abs(e1[:,0]*e2[:,1]-e1[:,1]*e2[:,0]);cnt=np.ceil(ua*3+5).astype(int);k=np.repeat(np.arange(len(I)),cnt);r=np.random.default_rng(3);b1=r.random((len(k),2)).astype('f4');q=b1.sum(1)>1;b1[q]=1-b1[q];w3=np.stack([1-b1.sum(1),b1[:,0],b1[:,1]],1)
t=(uv[k]*w3[:,:,None]).sum(1).astype(int).clip(0,W-1);ix=t[:,1]*W+t[:,0];print(len(k))
pm=np.zeros((W*W,3),'f4');nm=np.zeros((W*W,3),'f4');lm=np.full(W*W,-1,int);pv=(P[I[k]]*w3[:,:,None]).sum(1).astype('f4');c_=np.maximum(np.bincount(ix,minlength=W*W),1);pm=np.stack([np.bincount(ix,pv[:,j],W*W)/c_ for j in range(3)],1).astype('f4');nm[ix]=n[k];lm[ix]=lab[k]
for _ in range(4): # bleed over the seams
  for s in(1,-1,W,-W):
    e=np.nonzero(lm<0)[0];f=(e+s)%(W*W);h=lm[f]>=0;pm[e[h]]=pm[f[h]];nm[e[h]]=nm[f[h]];lm[e[h]]=lm[f[h]]
ok=lm>=0;im=T.reshape(-1,3).copy();L0=im.mean(1);x,y,z=pm.T;ax=np.abs(x);F=-z;nx,ny,nz=nm.T;white=ok&(L0>105)
im[white]=im[white]*np.array([.955,.985,1.045]) # cooler white
shade=lambda m:np.clip(L0[m]/205,.25,1.15)[:,None]
def coat(m,c):m=m&white;im[m]=np.array(c)*shade(m)
NAVY=(48,58,76);RED=(150,46,34);GOLD=(176,122,46)
pad,ch,th,sh,fa,pe,ft,hd,ua_=[lm==g(q) for q in('pad','chest','thigh','shin','farm','pelvis','foot','head','uarm')]
# colour blocks follow the folds in the armour
fold=.371-.10*np.maximum(0,ax-.19);coat(pad&(y<fold),NAVY)
coat(ch&(F>.0)&(ax<.047)&(y<.262),NAVY)            # hatch below the intake
coat(ch&(F<-.07)&(ax<.03),NAVY)                      # spine between the thrusters
coat(sh&(y<-.352)&(F>-.02)&(ax<.2),NAVY)              # ankle guard
coat(pe&(ax>.055)&(y<.122)&(y>.0),NAVY)              # hem of the side skirts
coat(hd&(ax<.013)&(y>.445),NAVY)                     # crest line
coat(fa&(ax>.372),NAVY)                              # wrist cuff
# thin edge stripes
coat(pad&(np.abs(y-fold-.0055)<.0022),GOLD);coat(sh&(np.abs(y+.348)<.002)&(F>-.02),GOLD);coat(th&(np.abs(y+.036-.25*(F-.02))<.0022)&(nx*np.sign(x)>.35),GOLD);coat(th&(np.abs(y+.046-.25*(F-.02))<.005)&(nx*np.sign(x)>.35),NAVY)
coat(ch&(F>0)&(np.abs(y-.317-.35*(ax-.05))<.0022)&(ax>.045),GOLD)
font=lambda s:ImageFont.truetype(next(p for p in['/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf','/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf'] if __import__('os').path.exists(p)),s)
def stencil(m,u,v,cu,cv,h,text,c,flip=1,a=.9):
  S=160;f=font(S);bb=f.getbbox(text);A=Image.new('L',(bb[2]+20,S+60));ImageDraw.Draw(A).text((10,0),text,font=f,fill=255)
  # cut stencil bridges
  A=np.asarray(A);bb=Image.fromarray(A).getbbox();A=A[bb[1]:bb[3],bb[0]:bb[2]];hh,ww=A.shape;s=hh/h;X=((cu-u)*flip*s+ww/2);Y=((cv-v)*s+hh/2);o=m&white&(X>=0)&(X<ww-1)&(Y>=0)&(Y<hh-1);o=np.nonzero(o)[0];al=(A[Y[o].astype(int),X[o].astype(int)]/255.*a*np.clip(L0[o]/200,.3,1))[:,None];im[o]=im[o]*(1-al)+np.array(c)*al
fr=nz<-.25;bk=nz>.3;out=nx*np.sign(x)>.3;up=ny>.3
stencil(pad&(x>0)&(nz<-.2)&(y>fold),x,y,.165,.388,.019,'07',(40,44,52));stencil(pad&(x<0)&(nz<-.2)&(y>fold),x,y,-.165,.388,.019,'07',(40,44,52))
stencil(ch&fr&(x>0),x,y,.066,.297,.0075,'TERRA',(60,64,72));stencil(ch&fr&(x<0),x,y,-.066,.297,.0075,'TA-07',(60,64,72))
stencil(ch&bk&(x>0),x,y,.071,.335,.012,'NO STEP',(150,46,34),-1);stencil(ch&bk&(x<0),x,y,-.071,.335,.012,'ECLIPSE',(60,64,72),-1)
stencil(th&out&(x>0),F,y,.03,.02,.028,'07',(60,64,72),-1);stencil(th&out&(x<0),F,y,.03,.02,.028,'07',(60,64,72),1)
stencil(sh&out&(x>0),F,y,-.01,-.235,.0075,'LIFT 38T',(150,46,34),-1);stencil(sh&out&(x<0),F,y,-.01,-.235,.0075,'LIFT 38T',(150,46,34),1)
o=im.reshape(W,W,3).clip(0,255).astype('u1');Image.fromarray(o).resize((3072,3072),Image.LANCZOS).filter(ImageFilter.UnsharpMask(2,50,2)).save(sys.argv[1],quality=84)
