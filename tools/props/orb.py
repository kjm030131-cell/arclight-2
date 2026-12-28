# space scenery: broken freighter (84 m half), solar plant core (110 m), relay satellite (90 m span). Rides inside crew.js: props.py orb, embed.py orb, crewfoe.sh
TILE = dict(hulk=(0, 0, 1, 2), core=(1, 0, 1, 2), relay=(0, 1, 1, 2)); SIZE = 2048
for n, S, tris in (('hulk', 170., 24000), ('core', 150., 14000), ('relay', 100., 9000)):
    P, N, U, I = load(n); q = P * S; q -= (q.min(0) + q.max(0)) / 2; put(n, TILE[n], q, N, U, I, np.ones(len(I), bool), tris)
