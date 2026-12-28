# unmanned jet, watching satellite and escort ship. The pictures travel inside crew.js behind the ground crew: props.py foe, embed.py foe, then crewfoe.sh joins them
BX = np.array([[0, 0, -1], [0, 1, 0], [1, 0, 0]], float)   # model bow -x -> game front -z
TILE = dict(frigate=(0, 0, 1, 2), drone=(1, 0, 1, 2), eye=(0, 1, 1, 2)); SIZE = 2048
for n, M, S, tris in (('frigate', BX, 300., 26000), ('drone', FX, 10.5, 9000), ('eye', FX, 30., 12000)):
    P, N, U, I = load(n); q = P @ M.T * S; put(n, TILE[n], q, N @ M.T, U, I, np.ones(len(I), bool), tris)
