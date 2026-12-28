# the elevation source holds a few dozen false needles up to 2.7 km tall: find them and lay the ground flat again
import numpy as np,glob,math,sys
from PIL import Image
from scipy.ndimage import median_filter,maximum_filter,minimum_filter,label,binary_dilation
Z=open('/dev/null','w'); T=0; ch=[]
for f in sorted(glob.glob('/home/user/haetae/geo/8*_*.png')):
    im=np.asarray(Image.open(f)).copy(); w=513; h=(im[1024:1537,:w].astype(int)*256+im[1024:1537,w:])/4; o=h.copy()
    if f.endswith('_392.png'): h[0]=h[1]
    m=median_filter(h,11); d=h-m; st=np.zeros_like(h); gy=np.abs(np.diff(h,axis=0)); gx=np.abs(np.diff(h,axis=1)); st[1:]=np.maximum(st[1:],gy); st[:-1]=np.maximum(st[:-1],gy); st[:,1:]=np.maximum(st[:,1:],gx); st[:,:-1]=np.maximum(st[:,:-1],gx)
    seed=(d>90)&(st>125); g=d>22; L,n=label(g,np.ones((3,3))); ids=[i for i in np.unique(L[seed]) if i]; k=np.zeros_like(g); big=0
    for i in ids:
        q=L==i
        if q.sum()<140: k|=q
        else:
            s=binary_dilation(q&seed,np.ones((3,3)),iterations=3)&q; 
            if d[q&seed].max()>200 and (h[q&seed].max()-m[q&seed].max())>200: k|=s; big+=1
    if k.any(): k=binary_dilation(k,np.ones((3,3))); h[k]=median_filter(h,21)[k]
    if (h!=o).any():
        v=np.round(h*4).astype(np.uint16); im[1024:1537,:w]=v>>8; im[1024:1537,w:]=v&255; T+=int(k.sum()); ch.append(f)
        print(f[-11:],int(k.sum()),'comp',len(ids),'big',big,'max fall',round(float((o-h).max())),end=' | ',file=sys.stderr if 0 else sys.stdout)
        if len(sys.argv)>1: Image.fromarray(im).save(f,compress_level=9)
print('\n',len(ch),T)
