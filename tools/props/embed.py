# moves a pack's three pictures into its js file: python3 embed.py <skin folder> <pack>
import base64,os,sys
D,n=sys.argv[1:3];o=[]
for k,s in (('c',''),('o','-orm'),('n','-n')):
    f=f'{D}/{n}{s}.jpg';o.append(f'{k}:"data:image/jpeg;base64,{base64.b64encode(open(f,"rb").read()).decode()}"');os.remove(f)
open(f'{D}/{n}.js','a').write(f'window.SKINS["{n}"].img={{{",".join(o)}}};\n');print(os.path.getsize(f'{D}/{n}.js'))
