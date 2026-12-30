# seats sculpted props (carrier, guns, shields, booster) in the game's own axes and packs them: python3 props.py <pack> <folder of decoded models> <skin folder> [maps]. Writes <pack>.js and <pack>.jpg, where every picture of the pack lies end to end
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
def put(name, item, P, N, U, I, keep, tris):
    F = I[keep]; us, iv = np.unique(F, return_inverse=True); F = iv.reshape(-1, 3); P = P[us]; N = N[us]; N = N / np.maximum(np.linalg.norm(N, axis=1), 1e-9)[:, None]; r = np.linalg.norm(np.ptp(P, axis=0))
    # steps of detail: triangles, error, and how far off each one takes over (metres, from the size of the thing)
    l = [[tris, .004, 0], [tris * .22, .01, round(max(3.2 * r, 9), 1)], [tris * .04, .04, round(max(10 * r, 30), 1)]] + ([[tris * .008, .1, round(30 * r, 1)]] if tris > 60000 else [])
    parts.append({'n': name, 'v': len(P), 'f': len(F), 'l': l, 't': item, 'perm': item in globals().get('PERM', ())}); blob.append(P.astype('<f4').tobytes() + N.astype('<f4').tobytes() + U[us].astype('<f4').tobytes() + F.astype('<u4').tobytes()); print(name, len(F), P.min(0).round(2), P.max(0).round(2))
exec(open(f'{HERE}/{pack}.py').read())
sys.path.insert(0, HERE); import pics
got = pics.roll(OUT, pack, D, sorted({p['t'] for p in parts}, key=[p['t'] for p in parts].index), SIZE, len(sys.argv) > 4, globals().get('TINT', {}))
open(f'/tmp/{pack}.bin', 'wb').write(b''.join(blob)); json.dump(parts, open(f'/tmp/{pack}.json', 'w')); subprocess.check_call(['node', HERE + '/simp.mjs', f'/tmp/{pack}', f'{OUT}/{pack}.js', pack, json.dumps({**meta, 'pics': got})])
