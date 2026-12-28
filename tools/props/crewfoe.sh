# the game may hold 512 files, so later packs ride at the end of crew.js: bash crewfoe.sh <skin folder> <pack>
cd "$1"; python3 - "${2:-foe}" <<'P'
import sys,re
n=sys.argv[1]; L=re.split(r'\n/\*(\w+)\*/\n',open('crew.js').read().rstrip('\n')); D=dict(zip(L[1::2],L[2::2])); D[n]=open(n+'.js').read().rstrip('\n')
open('crew.js','w').write(L[0]+''.join(f'\n/*{k}*/\n{v}' for k,v in D.items())+'\n')
P
rm "${2:-foe}.js"; ls -la crew.js
