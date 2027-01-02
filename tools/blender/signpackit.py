# signpackit.py : the photographs of signsheet.py on one sheet of 4096 x 4096 -> js/signsheet.js (webp with alpha; board list: make, colour of the tray; trade -> its boards)
import sys,os,io,base64,json
from PIL import Image
H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H)
from signwords import W,T
A=Image.new('RGBA',(4096,4096),(0,0,0,0))
for y,f in((0,'board0'),(512,'board32'),(1024,'board64'),(1536,'board96'),(1664,'blade'),(2368,'film'),(2816,'ban')):A.paste(Image.open(f'/tmp/sg/{f}.png').convert('RGBA'),(0,y))
def lin(h):
  c=[int(h[i:i+2],16)/255 for i in(1,3,5)];return [round(v/12.92 if v<.04045 else((v+.055)/1.055)**2.4,3) for v in c]
b=[[q[2],lin(W[q[3]][0])] for _,L in T for q in L];t=[];i=0
for _,L in T:t.append(list(range(i,i+len(L))));i+=len(L)
# colour runs on under the cut edge, so that no dark line shows round a letter from afar
import numpy as np
from scipy import ndimage as N
a=np.asarray(A).copy();m=a[...,3]>200;ix=N.distance_transform_edt(~m,return_distances=False,return_indices=True) if m.any() else None;a[...,:3]=a[...,:3][ix[0],ix[1]]
o=io.BytesIO();Image.fromarray(a).crop((0,0,4096,3232)).save(o,'WEBP',quality=84,method=5,exact=True,alpha_quality=80)
open(os.path.join(H,'../../js/signsheet.js'),'w').write('// signsheet.js : sign faces built and photographed in Blender (tools/blender/signsheet.py, words: signwords.py). All names are made up\nwindow.SIGNSHEET=%s;\n'%json.dumps(dict(b=b,t=t,src='data:image/webp;base64,'+base64.b64encode(o.getvalue()).decode()),separators=(',',':')))
Image.fromarray(a).resize((2048,2048)).save('/tmp/sg/all.png');print(len(b),len(o.getvalue()))
