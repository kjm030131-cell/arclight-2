# pack.py <base> <pack id> <out dir>: pictures to webp in one roll, shapes through kit.mjs
import sys,json,subprocess
from PIL import Image
import io
B,I,O=sys.argv[1:4];out=[];got=[];at=0
# lean pack: the roughness map at half size, slightly firmer compression
for k,q in(('col',80),('orm',78),('nrm',82)):
  im=Image.open(f'{B}_{k}.png').convert('RGB');im=im.resize((im.size[0]//2,)*2,Image.LANCZOS) if k=='orm' else im;b=io.BytesIO();im.save(b,'WEBP',quality=q,method=5,use_sharp_yuv=True);d=b.getvalue();out.append(d);got.append([at,len(d),im.size[0]]);at+=len(d)
open(f'/tmp/{I}.roll','wb').write(b''.join(out));p=json.load(open(B+'.json'));
for h in p:h['t']='m'
json.dump(p,open(B+'.json','w'));print([g[1] for g in got]);subprocess.check_call(['node','simp.mjs',B,f'{O}/{I}.js',I,json.dumps({'pics':{'m':got}})],cwd='/home/user/hat')
import shutil
shutil.move(f'{O}/{I}.js',f'{O}/../js/{I}pack.js')
