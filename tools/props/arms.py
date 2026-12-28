# guns (barrel to -z, grip at the origin), shields (worn on the left forearm, face to -x) and the ascent booster
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
TILE = {n: (x, y, 1, 4) for n, (x, y) in dict(rifle90=(2, 0), carbine=(3, 0), shotgun=(2, 1), gatling=(3, 1), bazooka=(0, 2), rail=(1, 2), plasma=(2, 2), shield=(3, 2), light=(0, 3), tower=(1, 3), booster=(2, 3)).items()}; TILE['rifle'] = (0, 0, 2, 4); SIZE = 4096
G = dict(beam=('rifle', FZ, 9.0, (.338, -.105), 15000), rifle=('rifle90', FZ, 8.0, (.397, -.035), 13000), carbine=('carbine', FZ, 7.4, (.183, -.11), 13000), shotgun=('shotgun', FZ, 7.6, (.18, -.11), 12000), gatling=('gatling', FZ, 7.4, (.338, -.05), 14000), bazooka=('bazooka', FX, 8.6, (.0, -.2), 12000), rail=('rail', FZ, 11.6, (.425, -.255), 14000), plasma=('plasma', FX, 7.8, (.385, -.105), 14000))
meta['muz'] = {}
for g, (n, M, S, (gz, gy), tris) in G.items():
    P, N, U, I = load(n); P = P @ M.T; N = N @ M.T; keep = np.ones(len(I), bool)
    if n == 'rail':   # the sculpt came with two guns; the one along z is kept
        _, iv = np.unique(np.round(P * 20000).astype(int), axis=0, return_inverse=True); J = iv.ravel()[I]; _, lb = connected_components(coo_matrix((np.ones(len(J) * 2), (np.r_[J[:, 0], J[:, 1]], np.r_[J[:, 1], J[:, 2]])), (J.max() + 1,) * 2), directed=False); fl = lb[J[:, 0]]; c = P[I].mean(1); keep = np.zeros(len(I), bool)
        for q in np.unique(fl):
            m = fl == q; d = np.ptp(c[m], axis=0)
            if m.sum() > 20000: print('  piece', m.sum(), c[m].min(0).round(2), c[m].max(0).round(2))
            if np.abs(c[m][:, 0]).max() < .16: keep |= m
        keep = np.zeros(len(I), bool) if not keep.any() else keep
    c = P[I].mean(1); o = v(.05 if n == 'rail' else 0, gy, gz); q = (P - o) * S + v(0, -.28, -.02); cen = c[keep]; front = cen[cen[:, 2] < cen[:, 2].min() + .03]; meta['muz'][g] = [round(float(t), 2) for t in ((v(0, (front[:, 1].min() + front[:, 1].max()) / 2, cen[:, 2].min()) - o) * S + v(0, -.28, -.02))[1:]]
    if n == 'gatling':
        keep &= ~((c[:, 1] < -.15) & (c[:, 2] > .16)); sp = (c[:, 2] < -.085) & (c[:, 1] > .0) & (c[:, 1] < .22); ax = v(0, (.107 - gy) * S - .28, 0); put('gatspin', TILE[n], q - ax, N, U, I, sp, 5000); meta['spin'] = float(ax[1]); keep &= ~sp
    put(g, TILE[n], q, N, U, I, keep, tris)
W = np.array([[-1, 0, 0], [0, 1, 0], [0, 0, -1]], float)   # model front +x -> outward from the left arm
for g, n, S, at, far in (('kite', 'shield', (6.6, 7.4, 6.6), (-1.35, -.9, 0), -.075), ('light', 'light', (2.6, 4.6, 4.6), (-1.0, -.7, 0), -.02), ('tower', 'tower', (3.4, 9.2, 5.6), (.35, -1.5, 0), .16)):
    P, N, U, I = load(n); c = P[I].mean(1); keep = c[:, 0] > far; q = (P @ W.T) * v(*S) + v(*at); put('sh_' + g, TILE[n], q, N @ W.T, U, I, keep, 11000)
P, N, U, I = load('booster'); B = np.array([[0, 0, -1], [0, 1, 0], [1, 0, 0]], float); put('booster', TILE['booster'], (P @ B.T) * v(12.2, 12.6, 9.4) + v(0, .5, 4.45), N @ B.T, U, I, np.ones(len(I), bool), 30000)
print(meta)
