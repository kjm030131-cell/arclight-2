# frontsheet.py : puts the tiles of fronts.py on three sheets (colour; slope and depth; stuff) -> js/facepack.js
import sys,json,base64,io,numpy as np
from PIL import Image
D=sys.argv[1];info=json.load(open(D+'/info.json'));N=512;C=4;R=(len(info)+C-1)//C;S={}
for k in 'chm':
  A=Image.new('RGB',(C*N,R*N))
  for i in range(len(info)):A.paste(Image.open(f'{D}/{i:02d}{k}.png').convert('RGB'),((i%C)*N,(i//C)*N))
  S[k]=A
# sixteen bits come in as eight through PIL's convert: read the real depth where it matters
def enc(im,**k):
  b=io.BytesIO();im.save(b,**k);return b.getvalue()
o=dict(c=('webp',enc(S['c'],format='WEBP',quality=80,method=6)),h=('jpeg',enc(S['h'],format='JPEG',quality=90,subsampling=0)),m=('webp',enc(S['m'],format='WEBP',quality=60,method=6)))
open(sys.argv[2],'w').write('window.FACEPACK={"n":%d,"info":%s,%s};\n'%(len(info),json.dumps(info,separators=(',',':')),','.join('"%s":"data:image/%s;base64,%s"'%(k,t,base64.b64encode(b).decode()) for k,(t,b) in o.items())))
print({k:len(b) for k,(t,b) in o.items()})
