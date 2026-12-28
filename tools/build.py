# joins the scripts in page order into js/game.js for the web copy. python3 build.py <source> <out>
import re, sys, os, json, shutil
src, out = sys.argv[1:]; h = open(f'{src}/index.html').read(); m = re.search(r"for \(const f of (\[[^\]]*\])\)", h); L = json.loads(m[1].replace("'", '"'))
os.makedirs(f'{out}/js', exist_ok=True)
open(f'{out}/js/game.js', 'w').write('\n;\n'.join(open(f'{src}/js/{n}.js').read() for n in L))
open(f'{out}/index.html', 'w').write(h.replace(m[1], "['game']")); shutil.copy(f'{src}/style.css', out); shutil.copy(f'{src}/thumb.jpg', out); print(len(L), 'scripts')
