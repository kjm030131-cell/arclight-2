# seats the sculpted parts in the cockpit: cuts them, bends the pilot into the seat, writes skin/pit.js and its three pictures
# python3 fit.py <folder with one decoded model per name, see ../hero/dec.mjs> <skin folder> [maps]
import numpy as np, json, os, subprocess, sys
from PIL import Image
D, OUT = sys.argv[1], sys.argv[2]; HERE = os.path.dirname(os.path.abspath(__file__)); v = lambda *a: np.array(a, float); ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
# where each model's picture lies in the shared one: x, y, size in 1024 squares
TILE = {'pilot': (0, 0, 2), 'grip': (2, 0, 2), 'seat': (0, 2, 2), 'stick': (2, 2, 1), 'point': (3, 2, 1), 'monitor': (2, 3, 1), 'button': (3, 3, .5), 'knob': (3.5, 3, .5), 'boot': (3, 3.5, .5)}
def load(n):
    f = lambda k, w, t='<f4': np.fromfile(f'{D}/{n}/{k}', t).reshape(-1, w)
    return f('POSITION.f32', 3).astype(float), f('NORMAL.f32', 3).astype(float), f('TEXCOORD_0.f32', 2).astype(float), f('idx.u32', 3, '<u4').astype(int)
FRONT = v(*[[0, 0, 1], [0, 1, 0], [-1, 0, 0]]).reshape(3, 3) if 0 else np.array([[0, 0, 1], [0, 1, 0], [-1, 0, 0]], float) # the sculpts face +x, the pilot looks down -z
rx = lambda a: np.array([[1, 0, 0], [0, np.cos(a), -np.sin(a)], [0, np.sin(a), np.cos(a)]]); ry = lambda a: np.array([[np.cos(a), 0, np.sin(a)], [0, 1, 0], [-np.sin(a), 0, np.cos(a)]])
parts = []; blob = []
def put(name, src, P, N, I, keep, tris, mirror=False):
    tx, ty, ts = TILE[src]; U = np.clip(load(src)[2], .0008, .9992) * ts / 4 + v(tx, ty) / 4; F = I[keep]; us, iv = np.unique(F, return_inverse=True); F = iv.reshape(-1, 3); P = P[us]; N = N[us]; N = N / np.maximum(np.linalg.norm(N, axis=1), 1e-9)[:, None]
    if mirror: P = P * v(-1, 1, 1); N = N * v(-1, 1, 1); F = F[:, ::-1]
    parts.append({'n': name, 'v': len(P), 'f': len(F), 't': tris}); blob.append(P.astype('<f4').tobytes() + N.astype('<f4').tobytes() + U[us].astype('<f4').tobytes() + F.astype('<u4').tobytes()); print(name, len(F), P.min(0).round(3), P.max(0).round(3))
bone = lambda a, b, f: (lambda Y: (lambda X: np.stack([X, Y, np.cross(X, Y)]))((lambda q: q / np.linalg.norm(q))(np.cross(Y, f))))((b - a) / np.linalg.norm(b - a))

# ---- the pilot: hips and knees bent to the seat and the foot rests
P, N, _, I = load('pilot'); P = P @ FRONT.T; N = N @ FRONT.T; side = np.where(P[:, 0] >= 0, 1., -1.); A = P * np.stack([side, side * 0 + 1, side * 0 + 1], 1); An = N * np.stack([side, side * 0 + 1, side * 0 + 1], 1)
S = 1.62; HIP, KNEE, ANK = v(.085, -.01, .035), v(.182, -.215, -.075), v(.172, -.425, .012); hip, knee, ank = v(.125, -.690, .085), v(.185, -.450, -.415), v(.196, -.775, -.770)
f0 = v(0, 0, -1); ORG = v(0, -.01, .035); lean = rx(-.16)
def torso(p, n): q = (p - ORG) * v(S, 1.44, S * .84); return q @ rx(.13).T + v(0, -.665, .125), n @ rx(.13).T
def limb(a, b, a1, b1, w, fa, fb):
    R0, R1 = bone(a, b, fa), bone(a1, b1, fb); s = v(w, np.linalg.norm(b1 - a1) / np.linalg.norm(b - a), w); return (lambda p, n: ((((p - a) @ R0.T) * s) @ R1 + a1, ((n @ R0.T) / s) @ R1))
thigh = limb(HIP, KNEE, hip, knee, 1.72, v(0, .5, -1), v(0, 1, -.4)); shin = limb(KNEE, ANK, knee, ank, 1.72, f0, v(0, .7, -.7))
FT = rx(.52) @ ry(.62); foot = lambda p, n: ((p - ANK) * 1.72 @ FT.T + ank, n @ FT.T)
along = lambda a, b: ((A - a) @ (b - a)) / np.linalg.norm(b - a)
leg = (P[:, 1] < .0) | (along(HIP, KNEE) > .02); w1 = ss(-.035, .075, along(HIP, KNEE)) * (A[:, 1] < .06) * ss(.0, .035, A[:, 0]); kn = ss(-.05, .05, .5 * along(KNEE, ANK) + .5 * (along(HIP, KNEE) - np.linalg.norm(KNEE - HIP))); an = ss(-.02, .025, along(KNEE, ANK) - np.linalg.norm(ANK - KNEE))
W = [(1 - w1), w1 * (1 - kn), w1 * kn * (1 - an), w1 * kn * an]; A0 = A.copy(); A = np.where((A[:, 1] > .13)[:, None], np.minimum(A, v(.124, .287, 9)), A) # cut ends are pressed flat, which closes them
Q = np.zeros_like(P); M = np.zeros_like(N)
for w, f in zip(W, (torso, thigh, shin, foot)):
    p, n = f(A, An); n = n / np.maximum(np.linalg.norm(n, axis=1), 1e-9)[:, None]; Q += w[:, None] * p; M += w[:, None] * n
Q[:, 0] *= side; M[:, 0] *= side
sh = along(KNEE, ANK) / np.linalg.norm(ANK - KNEE); sh = np.where(leg & (w1 > .9), sh, 0); tuck = 1 - .42 * ss(.24, .36, sh); u = ank - knee; L = u @ u; O = np.stack([side, side * 0 + 1, side * 0 + 1], 1); q = Q * O; axis = knee + ((q - knee) @ u / L)[:, None] * u; Q = (axis + (q - axis) * tuck[:, None]) * O # the trouser legs go into the boots
c = P[I].mean(1); ax = np.abs(c[:, 0]); arm = (ax > .118) & (c[:, 1] > .13) | (ax > .072) & (c[:, 1] > .225); put('body', 'pilot', Q, M, I, (c[:, 1] < .345) & ~arm & (sh[I].mean(1) < .50), 60000)
# ---- upper arm: hangs from the shoulder at the origin, its elbow at y = -1 (stretched to length when it is posed)
a, b = v(.135, .285, .058), v(.292, .265, .055); R = bone(b, a, v(0, 1, 0)); s = 1.55
A = np.maximum(A0, v(.160, -9, -9)); put('uarm', 'pilot', ((A - a) @ R.T) * v(s, 1 / np.linalg.norm(b - a), s), An @ R.T, I, (c[:, 0] > .140) & (c[:, 0] < .312) & (c[:, 1] > .13), 8000)
# ---- boots: the ankle opened from a right angle to the pose of the leg, the loop on the toe of the sculpt left out
P, N, _, I = load('boot'); c = P[I].mean(1); BZ = .47; P = P * v(-1, 1, -1); N = N * v(-1, 1, -1); a = v(0, -.24, .235); up = (knee - ank) / np.linalg.norm(knee - ank); R1 = rx(np.arctan2(up[2], up[1]) + .05); R0 = rx(.52); w = ss(-.10, .16, P[:, 1] - a[1])[:, None]
q = (1 - w) * ((P - a) @ R0.T) + w * ((P - a) @ R1.T); n = (1 - w) * (N @ R0.T) + w * (N @ R1.T); O = ry(-.09); at = ank
for nm, mir in (('boot-r', False), ('boot-l', True)): put(nm, 'boot', q * BZ @ O.T + at, n @ O.T, I, (c[:, 2] < .243) & ~((c[:, 2] > .200) & (c[:, 1] > -.345)), 9000, mir)
# ---- seat, without its swinging arms and its feet
P, N, _, I = load('seat'); P = P @ FRONT.T; N = N @ FRONT.T; c = P[I].mean(1); ax = np.abs(c[:, 0]); cut = (ax > .262) | (ax > .238) & (c[:, 1] > -.10) & (c[:, 1] < .19) & (c[:, 2] < .12) | (c[:, 1] < -.385); put('seat', 'seat', P * v(1.36, 1.36, 1.30) + v(0, -.655, .215), N, I, ~cut, 40000)
# ---- the hand that holds the stick; the handle runs through the origin along y
P, N, _, I = load('grip'); r = v(-1, 1, -1); P = P * r; N = N * r; c = P[I].mean(1); put('grip', 'grip', (P - v(-.143, .19, -.277)) * .36, N, I, c[:, 1] > (-.075 if 1 else -9) * (c[:, 2] < -.2) - 9 * (c[:, 2] >= -.2), 60000)
# ---- the hand that presses: finger tip at the origin, arm straight back along +z
P, N, _, I = load('point'); u = P - P.mean(0); w, e = np.linalg.eigh(u.T @ u); d = e[:, 2]; d = d if d[2] > 0 else -d; Z = d; X = np.cross(v(0, 1, 0), Z); X /= np.linalg.norm(X); R = np.stack([X, np.cross(Z, X), Z]); q = u @ R.T; tip = q[q[:, 2] < q[:, 2].min() + .01].mean(0); put('point', 'point', (q - tip) * .42, N @ R.T, I, np.ones(len(I), bool), 30000, True)
exec(open(HERE + '/gear.py').read()) if os.path.exists(D + '/knob/idx.u32') else None
open('/tmp/pit.bin', 'wb').write(b''.join(blob)); json.dump(parts, open('/tmp/pit.json', 'w')); subprocess.check_call(['node', HERE + '/simp.mjs', '/tmp/pit', OUT + '/pit.js'])
if len(sys.argv) > 3:
    for i, (nm, q) in enumerate((('pit', 88), ('pit-orm', 84), ('pit-n', 88))):
        z = 4096 if i != 1 else 2048; im = Image.new('RGB', (z, z), (128, 128, 255) if i == 2 else (0, 0, 0))
        for n, (tx, ty, ts) in TILE.items():
            f = f'{D}/{n}/img{i}'
            if not os.path.exists(f): continue
            t = Image.open(f).convert('RGB').resize((int(ts * z / 4),) * 2, Image.LANCZOS)
            if n == 'point' and i == 0: g = t.convert('L').convert('RGB'); t = Image.blend(t, g, .7).point([min(255, int(x * k)) for k in (.86, .90, .97) for x in range(256)])
            if n == 'boot' and i == 0: t = Image.blend(t, t.convert('L').convert('RGB'), .9).point([min(255, int(x * k)) for k in (.62, .66, .72) for x in range(256)])
            im.paste(t, (int(tx * z / 4), int(ty * z / 4)))
        im.save(f'{OUT}/{nm}.jpg', quality=q); print(nm, os.path.getsize(f'{OUT}/{nm}.jpg'))
