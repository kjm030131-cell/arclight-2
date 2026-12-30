# all pictures of a pack end to end; kit.mjs puts the shapes in front of them in one file, because the game may hold 512 files: colour, roughness and metal, relief of every model
import io, json, os
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
def one(a):
    f, z, i, tint = a; t = Image.open(f).convert('RGB'); t = t if t.size[0] <= z else t.resize((z, z), Image.LANCZOS); t = tint(t) if tint and i == 0 else t; b = io.BytesIO(); t.save(b, 'WEBP', quality=[int(q) for q in os.environ.get('Q', '87,80,87').split(',')][i], method=5, use_sharp_yuv=True); return b.getvalue(), t.size[0]
def roll(out, pack, D, items, size, make, tint={}):
    memo = f'/tmp/{pack}.pics.json'
    if not make and os.path.exists(memo): return json.load(open(memo))
    jobs = [(f'{D}/{n}/img{i}', size.get(n, (2048, 1024, 2048))[i], i, tint.get(n)) for n in items for i in range(3)]
    with ThreadPoolExecutor(4) as p: R = list(p.map(one, jobs))
    o = 0; got = {}
    with open(f'/tmp/{pack}.roll', 'wb') as f:
        for k, (b, z) in enumerate(R): got.setdefault(items[k // 3], []).append([o, len(b), z]); f.write(b); o += len(b)
    json.dump(got, open(memo, 'w')); print(pack + ' pictures', o); return got
