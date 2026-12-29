# outpost buildings: control tower (52 m), hangar block (40 m long), twin gun. Rides inside crew.js: props.py base, embed.py base, crewfoe.sh
SIZE = {}
for n, M, S, tris in (('tower', FX, 40., 45000), ('hangar', FX, 40., 30000), ('turret', FX, 13., 32000)):
    P, N, U, I = load(n); q = P @ M.T * S; q[:, 1] -= q[:, 1].min(); put(n, n, q, N @ M.T, U, I, np.ones(len(I), bool), tris)
