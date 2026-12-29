# unmanned jet, watching satellite and escort ship. The pictures travel inside crew.js behind the ground crew: props.py foe, embed.py foe, then crewfoe.sh joins them
BX = np.array([[0, 0, -1], [0, 1, 0], [1, 0, 0]], float)   # model bow -x -> game front -z
SIZE = {}
for n, M, S, tris in (('frigate', BX, 300., 39000), ('drone', FX, 10.5, 29000), ('eye', FX, 30., 29000)):
    P, N, U, I = load(n); q = P @ M.T * S; put(n, n, q, N @ M.T, U, I, np.ones(len(I), bool), tris)
