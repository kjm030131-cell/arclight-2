exec(open('seg.py').read().split("if __name__")[0])
import sys
src=sys.argv[1] if len(sys.argv)>1 else None
if src:
  T2=np.asarray(Image.open(src).convert('RGB').resize((2048,2048),Image.LANCZOS)).astype('f4');px=T2[np.clip((uc[:,1]*2048).astype(int),0,2047),np.clip((uc[:,0]*2048).astype(int),0,2047)]
c=px*1.35;c[lab<0]=0;R=1500
Image.fromarray(np.concatenate([view(c,0,1,2,-1,(-.3,.3),R,-.02,.5),view(c,0,-1,2,1,(-.3,.3),R,-.02,.5)],1)).save('/tmp/up.jpg',quality=88)
Image.fromarray(np.concatenate([view(c,0,1,2,-1,(-.23,.23),R,-.5,.18),view(c,2,-1,0,1,(-.16,.16),R,-.5,.18),view(c,0,-1,2,1,(-.23,.23),R,-.5,.18)],1)).save('/tmp/lo.jpg',quality=88)
