# the hardware: stick, display frames, keys, knobs. Run from inside fit.py
lerp = lambda x, a, b: np.interp(x, a, b)
# ---- stick: the box and gaiter stay on the arm rest; the whole handle shows only while the hand is away from it
P, N, _, I = load('stick'); c = P[I].mean(1); o = v(0, -.2, .187); put('foot', 'stick', (P - o) * .17 + v(0, -.090, 0), N, I, c[:, 1] < -.195, 9000); put('free', 'stick', (P - o) * .26 + v(0, -.092, 0), N, I, c[:, 1] >= -.21, 14000)
# ---- display frames: the panel of the sculpt, stretched between its edges to the size of each glass and bent to the curve of js/cockpit.js
P, N, _, I = load('monitor'); n = v(.9936589, .11243643 + .029, 0); n /= np.linalg.norm(n); w = v(-n[1], n[0], 0); d = P @ n; h = P @ w; d = d - np.median(d[(N @ n > .95) & (h > .1) & (h < .4) & (abs(P[:, 2]) < .4)]); u = -P[:, 2]; c = lambda q: q[I].mean(1); keep = (c(d) > -.115) & (c(h) > -.100) & (c(d) < .06) & ~((abs(c(u)) < .445) & (c(h) > -.05) & (c(h) < .41) & (c(d) > -.03)) # the glass itself is drawn by the game
R0, Y0, R1, Y1, RC = .664, -.110, .616, -.312, 1.30; WD = .64 / RC
for nm, a0, a1 in (('m-main', -.400, .400), ('m-left', -.9190, -.4075), ('m-right', .4075, .9190)):
    e = .0048 / .64; a = lerp(u, [-.5, -.468, .468, .5], [a0 - e, a0, a1, a1 + e]); f = lerp(h, [-.100, -.072, .432, .458], [1.034, 1.004, -.004, -.034]); q = .0030 - np.clip(d, 0, .05) * .36 - np.minimum(d, 0) * .20; q = np.where((abs(u) < .455) & (h > -.055) & (h < .415), np.maximum(q, .0022), q)
    r = RC + (R1 - R0) * f + q; t = a * WD; Q = np.stack([np.sin(t) * r, Y0 + (Y1 - Y0) * f, -np.cos(t) * r + RC - R0], 1); m = np.stack([N @ v(0, 0, -1), N @ w, N @ n], 1); X = np.stack([np.cos(t), 0 * t, np.sin(t)], 1); Zb = np.stack([-np.sin(t), 0 * t, np.cos(t)], 1); M_ = m[:, :1] * X + m[:, 1:2] * v(0, 1, 0) + m[:, 2:] * Zb
    put(nm, 'monitor', Q, M_, I, keep, 9000)
# ---- key: 1 by 1 across, face at z = 0, so that desk.js can stretch it; the frame is squeezed to a narrow rim
P, N, _, I = load('button'); g = lambda x, i, o: lerp(x, [-o, -i, i, o], [-.5, -.445, .445, .5]); c = P[I].mean(1)
put('key', 'button', np.stack([g(-P[:, 2], .365, .5), g(P[:, 1] + .008, .275, .396), lerp(P[:, 0], [-.5, .10, .257, .392], [-1.6, -1.2, -.42, 0])], 1), np.stack([-N[:, 2], N[:, 1], N[:, 0]], 1), I, c[:, 0] > .08, 1600)
# ---- knob: pointer up, standing on z = 0
P, N, _, I = load('knob'); put('knob', 'knob', np.stack([P[:, 2] * .034, P[:, 0] * .034, (P[:, 1] + .475) * .021], 1), np.stack([N[:, 2], N[:, 0], N[:, 1]], 1), I, np.ones(len(I), bool), 3000)
