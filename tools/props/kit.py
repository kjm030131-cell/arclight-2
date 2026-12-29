# bolt-on armour for the hero, in unit size (height 1), front to -z; kit.js puts each where it belongs. Rides inside crew.js: props.py kit, crewfoe.sh kit
Z1 = (1024, 512, 1024); SIZE = {n: Z1 for n in ('boost', 'rack', 'pad', 'hip', 'shin')}; BK = np.array([[0, 0, -1], [0, 1, 0], [1, 0, 0]], float); OUT_L = np.diag([-1., 1, -1])
for n, M, tris in (('boost', BK, 24000), ('rack', FX, 24000), ('pad', OUT_L, 15000), ('hip', FX, 12000), ('shin', FX, 12000)):
    P, N, U, I = load(n); q = P @ M.T; q[:, 1] -= np.ptp(q[:, 1]) / 2; put(n, n, q, N @ M.T, U, I, np.ones(len(I), bool), tris)
