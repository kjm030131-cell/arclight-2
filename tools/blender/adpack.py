# adpack.py <dir of ads.py> : the photographed boards -> js/adpack.js
import sys,os,base64,io
from PIL import Image
D=sys.argv[1];o=[]
for n in('tall0','tall1','tall3','land1','land5'):
  b=io.BytesIO();Image.open(os.path.join(D,n+'.jpg')).convert('RGB').save(b,'JPEG',quality=86,optimize=True,progressive=True);o.append(f"{n}:'data:image/jpeg;base64,{base64.b64encode(b.getvalue()).decode()}'");print(n,len(b.getvalue()))
open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../js/adpack.js'),'w').write('// adpack.js : pictures for the big boards, taken in Blender (tools/blender/ads.py)\nwindow.ADPACK={'+',\n'.join(o)+'};\n')
