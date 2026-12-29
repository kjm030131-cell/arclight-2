# ground crew and their gear: feet at y 0, facing -z. The pictures travel inside crew.js, so the pack stays one file
SIZE = dict(mechanic=(1024, 512, 1024), marshal=(1024, 512, 1024), crate=(1024, 512, 1024))
for n, M, S, tris in (('mechanic', FX, 1.86, 29000), ('marshal', np.eye(3), 1.86, 29000), ('tug', FX, 13.0, 38000), ('crate', None, 3.4, 13400)):
    P, N, U, I = load(n); e = np.ptp(P, axis=0); M = (FX if e[0] > e[2] else np.eye(3)) if M is None else M; q = P @ M.T * S; q[:, 1] -= q[:, 1].min(); put(n, n, q, N @ M.T, U, I, np.ones(len(I), bool), tris)
