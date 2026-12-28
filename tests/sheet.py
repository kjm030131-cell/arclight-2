import sys
from PIL import Image
# sheet.py out cols w h files...
o,c,w,h=sys.argv[1],*map(int,sys.argv[2:5]);F=sys.argv[5:];W=Image.new('RGB',(c*w,-(-len(F)//c)*h))
for i,f in enumerate(F):
  try: W.paste(Image.open(f).convert('RGB').resize((w,h)),(i%c*w,i//c*h))
  except Exception as e: print(f,e)
W.save(o,quality=88)
