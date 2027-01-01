# gaspack.py : the four sheets on one picture, and their sizes, into js/gaspack.js. python3 gaspack.py <sheet dir>
import sys,json,base64,io
from PIL import Image
d=sys.argv[1];A=Image.new('RGBA',(3072,1920));L=dict(blast=(0,0,8,6),plume=(1536,0,8,6),dust=(0,1152,8,4),burst=(1536,1152,8,4));K={}
for k,(x,y,c,r) in L.items():A.paste(Image.open(f'{d}/{k}.png'),(x,y));K[k]=dict(x=x/3072,y=y/1920,c=c,r=r,s=json.load(open(f'{d}/{k}.json')))
b=io.BytesIO();A.save(b,'WEBP',quality=82,alpha_quality=88,method=6);open('js/gaspack.js','w').write('// made by tools/blender/gaspack.py from gas.py simulations\nwindow.GASPACK='+json.dumps(dict(w=3072,h=1920,px=192,k=K),separators=(',',':'))[:-1]+',"img":"data:image/webp;base64,'+base64.b64encode(b.getvalue()).decode()+'"};\n');print(len(b.getvalue()))
