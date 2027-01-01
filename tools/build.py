# joins the scripts in page order into js/game.js for the web copy. python3 build.py <source> <out> [--public]: --public leaves the maker's panel out
import re, sys, os, json, shutil
pub = '--public' in sys.argv; src, out = [a for a in sys.argv[1:] if a[0] != '-']; h = open(f'{src}/index.html').read(); m = re.search(r"for \(const f of (\[[^\]]*\])\)", h); L = [n for n in json.loads(m[1].replace("'", '"')) if not (pub and n == 'dev')]
os.makedirs(f'{out}/js', exist_ok=True)
open(f'{out}/js/game.js', 'w').write('\n;\n'.join(open(f'{src}/js/{n}.js').read() for n in L))
open(f'{out}/index.html', 'w').write(h.replace(m[1], "['game']")); shutil.copy(f'{src}/style.css', out); shutil.copy(f'{src}/thumb.jpg', out); print(len(L), 'scripts')
os.makedirs(f'{out}/js/mech/swift', exist_ok=True); [shutil.copy(f'{src}/js/mech/swift/{n}.js', f'{out}/js/mech/swift') for n in ('gutpack', 'sheet')] # fetched only when the armour comes off
