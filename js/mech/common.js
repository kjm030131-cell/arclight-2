// common.js : small makers several bodies are cut with. Not a machine: changing one of these changes every body that calls it, so new machines bring their own
(() => {
const T = window.THREE, G = window.G, X = G.models, PI2 = Math.PI / 2;
/* bare trunk: waist segments, ribcage block, shoulder axles */
const trunk = (A, S, c, o = {}) => { const { w = 1, x = c.sh[0], d = 1 } = o; for (const [y, a, b] of [[.95, .62, .5], [1.32, .56, .46], [1.69, .62, .52]]) A.r('D', [[y - .15, a * w, b * w, b * w], [y + .15, a * w * .97, b * w * .97, b * w * .97]], { det: 0 }); for (const s of [-1, 1]) S(s).rod([.42 * w, .8, -.38 * w], [.68 * w, 1.9, -.4 * w], .07).pipe('D', [[.45 * w, .8, .42], [.74 * w, 1.25, .5], [.7 * w, 1.95, .5]], .07).cyl('D', .42 * w, .42 * w, 1.0, x - .5, c.sh[1], c.sh[2], 0, 0, PI2).tor('S', .4 * w, .035, x - .38, c.sh[1], c.sh[2], 0, PI2); A.r('D', [[1.8, .7 * w, .6 * d, .6], [2.5, 1.18 * w, .8 * d, .85], [4.0, 1.26 * w, .7 * d, .9], [4.3, .9 * w, .5 * d, .8]], { det: 0 }).cyl('D', .28 * w, .38 * w, .7, 0, c.headAt[1] - .5, 0, -.05, 0, 0, 18); };
const yoke = (A, w = 1) => A.f('D', [[-1.0 * w, .75], [1.0 * w, .75], [1.12 * w, .1], [.5 * w, -.95], [-.5 * w, -.95], [-1.12 * w, .1]], { zf: -.62 * w, zb: .66 * w, det: 0 });
/* wrap-round visor strip on a black band */
const visor = (A, S, y, w, z, h = .1) => { A.b('K', [[z + .03, y + .1, w * .5], [z + .03, y - .13, w * .48], [z + .45, y - .15, w], [z + .45, y + .1, w]], { b: .01, det: 0 }); for (const s of [-1, 1]) S(s).h('L', [[0, y + h / 2, z], [0, y - h / 2, z], [w * .5, y + h / 2, z + .02], [w * .5, y - h / 2, z + .02], [w * .94, y + h * .3, z + .34], [w * .94, y - h * .3, z + .34], [0, y, z + .25]], { b: 0, det: 0 }); };
const HALF = (q, L) => L.map(p => [p[0] * q, p[1], p[2]]);
X.kit = { trunk, yoke, visor, HALF };
X.palette = X.palette || (o => ({ D: G.mat.dark, I: G.mat.iron, K: G.mat.black, ...o }));
const paint = m => ({ A: m.onyx, B: m.wine, S: m.steelg, L: m.ember });
/* a slit across the whole face with one lens that sits off centre */
const eye = (A, y, w, z, x = 0) => { A.b('K', [[z + .02, y + .1, w * .55], [z + .02, y - .1, w * .5], [z + .5, y - .12, w], [z + .5, y + .12, w]], { b: .01, det: 0 }).cyl('L', .085, .085, .05, x, y, z + .01, PI2, 0, 0, 16).tor('S', .11, .02, x, y, z, 0, 0, 0); };
X.kit.paint = paint; X.kit.eye = eye;
})();
