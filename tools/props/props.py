# seats sculpted props (carrier, guns, shields, booster) in the game's own axes and packs them: python3 props.py <pack> <folder of decoded models> <skin folder> [maps]
import numpy as np, json, os, subprocess, sys
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); pack, D, OUT = sys.argv[1:4]; v = lambda *a: np.array(a, float)
def load(n):
    f = lambda k, w, t='<f4': np.fromfile(f'{D}/{n}/{k}', t).reshape(-1, w)
    return f('POSITION.f32', 3).astype(float), f('NORMAL.f32', 3).astype(float), f('TEXCOORD_0.f32', 2).astype(float), f('idx.u32', 3, '<u4').astype(int)
FX = np.array([[0, 0, 1], [0, 1, 0], [-1, 0, 0]], float)   # model front +x  -> game front -z
FZ = np.diag([-1., 1, -1])                                  # model front +z  -> game front -z
SX = np.array([[-1, 0, 0], [0, 1, 0], [0, 0, 1]], float)
parts, blob, meta = [], [], {}
def put(name, tile, P, N, U, I, keep, tris):
    tx, ty, ts, tot = tile; U = np.clip(U, .0008, .9992) * ts / tot + v(tx, ty) / tot; F = I[keep]; us, iv = np.unique(F, return_inverse=True); F = iv.reshape(-1, 3); P = P[us]; N = N[us]; N = N / np.maximum(np.linalg.norm(N, axis=1), 1e-9)[:, None]
    parts.append({'n': name, 'v': len(P), 'f': len(F), 't': tris}); blob.append(P.astype('<f4').tobytes() + N.astype('<f4').tobytes() + U[us].astype('<f4').tobytes() + F.astype('<u4').tobytes()); print(name, len(F), P.min(0).round(2), P.max(0).round(2))
exec(open(f'{HERE}/{pack}.py').read())
open(f'/tmp/{pack}.bin', 'wb').write(b''.join(blob)); json.dump(parts, open(f'/tmp/{pack}.json', 'w')); subprocess.check_call(['node', HERE + '/simp.mjs', f'/tmp/{pack}', f'{OUT}/{pack}.js', pack, json.dumps(meta)])
if len(sys.argv) > 4:
    for i, (nm, q) in enumerate(((pack, 88), (pack + '-orm', 84), (pack + '-n', 86))):
        z = SIZE if i != 1 else SIZE // 2; im = Image.new('RGB', (z, z), (128, 128, 255) if i == 2 else (0, 0, 0))
        for n, (tx, ty, ts, tot) in TILE.items():
            t = Image.open(f'{D}/{n}/img{i}').convert('RGB').resize((int(ts * z / tot),) * 2, Image.LANCZOS); im.paste(t, (int(tx * z / tot), int(ty * z / tot)))
        im.save(f'{OUT}/{nm}.jpg', quality=q); print(nm, os.path.getsize(f'{OUT}/{nm}.jpg'))
