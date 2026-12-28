# ground crew and their gear: feet at y 0, facing -z. The pictures travel inside crew.js, so the pack stays one file
TILE = dict(mechanic=(0, 0, 1, 2), marshal=(1, 0, 1, 2), tug=(0, 1, 1, 2), crate=(1, 1, 1, 2)); SIZE = 2048
for n, M, S, tris in (('mechanic', FX, 1.86, 9000), ('marshal', np.eye(3), 1.86, 9000), ('tug', FX, 13.0, 16000), ('crate', None, 3.4, 5000)):
    P, N, U, I = load(n); e = np.ptp(P, axis=0); M = (FX if e[0] > e[2] else np.eye(3)) if M is None else M; q = P @ M.T * S; q[:, 1] -= q[:, 1].min(); put(n, TILE[n], q, N @ M.T, U, I, np.ones(len(I), bool), tris)
