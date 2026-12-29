# space scenery: broken freighter (84 m half), solar plant core (110 m), relay satellite (90 m span). Rides inside crew.js: props.py orb, embed.py orb, crewfoe.sh
SIZE = {}
for n, S, tris in (('hulk', 170., 70000), ('core', 150., 60000), ('relay', 100., 50000)):
    P, N, U, I = load(n); q = P * S; q -= (q.min(0) + q.max(0)) / 2; put(n, n, q, N, U, I, np.ones(len(I), bool), tris)
