# outposts: command tower (33 m), gun turret, and the hangar in modules (tools/blender/shelter.py, drawn at one eighth). Rides inside crew.js: props.py base <dir>, crewfoe.sh <skin> base
PERM = ('tower', 'turret')
SIZE = {'shelter': (4096, 1024, 2048), 'tower': (2560, 1024, 2048)}
for n, M, S, tris in (('tower', FX, 34., 62000), ('turret', FX, 11., 28000)):
    P, N, U, I = load(n); q = P @ M.T * S; q[:, 1] -= q[:, 1].min(); put(n, n, q, N @ M.T, U, I, np.ones(len(I), bool), tris)
b = open('/home/user/hat/shelter.bin', 'rb').read(); o = 0
for h in json.load(open('/home/user/hat/shelter.json')):
    n, f = h['v'], h['f']; P = np.frombuffer(b, '<f4', n * 3, o).reshape(-1, 3) * 8; r = b[o + n * 12:o + n * 32 + f * 12]; o += n * 32 + f * 12
    parts.append({'n': 'h_' + h['n'], 'v': n, 'f': f, 'l': [[10**9, 0, 0], [f * .4, .012, 70], [f * .12, .05, 220]], 't': 'shelter'}); blob.append(P.astype('<f4').tobytes() + r)
