import sys
from PIL import Image
t=sys.argv[1];n=sys.argv[2:] or ['apt','street','park','field','hill','resid','port','village','high','plain','apron','gimpo'];r=-(-len(n)//3);im=Image.new('RGB',(1980,r*372))
for i,k in enumerate(n):
  try: im.paste(Image.open(f'/tmp/grd_{t}_{k}.jpg').convert('RGB').resize((660,372)),(i%3*660,i//3*372))
  except Exception as e: print(k,e)
im.save('/tmp/grd_%s.jpg'%t,quality=88)
