import sys
from PIL import Image
n=len(sys.argv)//2-0
L=sys.argv[2:]; W,H=1500,900; im=Image.new('RGB',(W,H*len(L)))
for i,a in enumerate(L):
    f,x,y=a.split(','); im.paste(Image.open(f).crop((int(x),int(y),int(x)+W,int(y)+H)),(0,i*H))
im.save(sys.argv[1])
