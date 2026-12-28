# the carrier: fans ahead, square nozzles astern, the deck between them at y = 0
TILE = {'skiff': (0, 0, 1, 1)}; SIZE = 3072
P, N, U, I = load('skiff'); P = P @ FX.T; N = N @ FX.T; c = P[I].mean(1); A = P[I]; n = np.cross(A[:, 1] - A[:, 0], A[:, 2] - A[:, 0]); ar = np.linalg.norm(n, axis=1); up = n[:, 1] / np.maximum(ar, 1e-12) > .95
m = up & (np.abs(c[:, 0]) < .12) & (np.abs(c[:, 2]) < .2); h, e = np.histogram(c[m, 1], 60, weights=ar[m]); y0 = e[h.argmax()] + (e[1] - e[0]) / 2; print('deck', y0)
S = v(18.4, 17.0, 20.0); P = P * S - v(0, y0 * S[1], 0); N = N / S
put('carrier', TILE['skiff'], P, N, U, I, np.ones(len(I), bool), 46000); put('carrierfar', TILE['skiff'], P, N, U, I, np.ones(len(I), bool), 7000)
c = P[I].mean(1); q = c[(c[:, 2] > 8.2) & (c[:, 0] > 0)]; print('stern', q.min(0), q.max(0))
for x0 in (1.0, 1.5, 2.0, 2.5, 3.0): b = up & (np.abs(np.abs(c[:, 0]) - x0) < .2) & (np.abs(c[:, 2]) < 9); print(x0, [round(float(np.average(c[b & (np.abs(c[:, 2] - z) < .5), 1], weights=ar[b & (np.abs(c[:, 2] - z) < .5)] + 1e-12)), 2) if (b & (np.abs(c[:, 2] - z) < .5)).any() else None for z in range(-7, 8)])
