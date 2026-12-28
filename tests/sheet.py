# contact sheet: python3 sheet.py out.jpg a.jpg b.jpg ...
import sys
from PIL import Image
o,*L=sys.argv[1:];w,h=800,450;im=Image.new('RGB',(w*2,h*((len(L)+1)//2)))
for i,n in enumerate(L): im.paste(Image.open(n).convert('RGB').resize((w,h)),(i%2*w,i//2*h))
im.save(o)
