# outpost buildings: control tower (52 m), hangar block (40 m long), twin gun. Rides inside crew.js: props.py base, embed.py base, crewfoe.sh
TILE = dict(tower=(0, 0, 1, 2), hangar=(1, 0, 1, 2), turret=(0, 1, 1, 2)); SIZE = 2048
for n, M, S, tris in (('tower', FX, 40., 15000), ('hangar', FX, 40., 9000), ('turret', FX, 13., 6000)):
    P, N, U, I = load(n); q = P @ M.T * S; q[:, 1] -= q[:, 1].min(); put(n, TILE[n], q, N @ M.T, U, I, np.ones(len(I), bool), tris)
