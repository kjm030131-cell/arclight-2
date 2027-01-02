// sword.js : the energy sword in the hand and the shield on the arm. Poses keyed by hand, how one stroke runs into the next, and what a block does
(() => {
const T = window.THREE, G = window.G, X = G.models, Z = G.sword = {}, sm = G.smooth, cl = G.clamp, V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), P = () => G.player;

/* ---------- strokes ----------
   One row is one moment: when, sword hand (from the right shoulder, in arm lengths), blade direction, chest turn / lean / tilt, hips turn, how deep the knees go, how far the weight moves forward,
   left and right foot forward, left hand (from the left shoulder), how much the left hand joins the hilt.
   Weight goes back first, the front foot lands, hips open, shoulders follow, the hand leads and the blade comes last. */
const REST = [.02, -.50, -.50, -.34, .62, -.70, -.20, -.05, 0, -.26, .45, 0, -.95, .95, -.16, -.52, -.42, 0];
const K = {
  // down across the body, from the right shoulder to the left hip
  h: [[0, ...REST],
    [.17, .30, .30, -.05, .30, .82, .48, -.50, .05, -.06, -.36, .30, .45, -1.0, 1.15, .05, -.12, -.72, 0],
    [.32, .30, .42, .10, .16, .60, .78, -.66, .07, -.08, -.44, .42, .55, -1.05, 1.2, .02, -.06, -.78, 0],
    [.41, .14, .30, -.66, .26, .95, -.18, -.12, -.03, -.03, .02, .60, -.20, -1.1, .1, -.10, -.30, -.50, 0],
    [.48, -.24, -.06, -.90, -.22, .16, -.96, .30, -.15, .05, .26, .90, -1.0, -.8, -2.3, -.30, -.45, -.10, 0],
    [.56, -.62, -.44, -.62, -.84, -.46, -.28, .60, -.20, .09, .40, 1.05, -1.3, -.6, -2.7, -.42, -.42, .22, 0],
    [.70, -.76, -.58, -.34, -.86, -.30, .42, .70, -.20, .09, .44, 1.05, -1.25, -.6, -2.7, -.44, -.40, .28, 0],
    [.85, -.42, -.58, -.46, -.66, .34, -.67, .28, -.12, .04, .12, .75, -.45, -.95, -.6, -.30, -.48, -.12, 0],
    [1, ...REST]],
  // back the other way, from the left hip rising to the right
  r: [[0, ...REST],
    [.17, -.74, -.46, -.26, -.72, -.08, .69, .70, -.12, .07, .42, .85, .10, -.9, -1.2, -.40, -.42, .20, 0],
    [.32, -.76, -.38, -.18, -.52, .04, .85, .82, -.12, .07, .50, .90, .20, -.9, -1.0, -.42, -.40, .24, 0],
    [.41, -.50, -.20, -.70, -.95, .06, -.30, .42, -.12, .02, .26, .92, -.35, -1.0, -.6, -.34, -.44, .06, 0],
    [.48, .02, -.02, -.95, -.22, .12, -.97, -.02, -.10, -.03, -.06, .90, -.85, -2.1, .2, -.22, -.46, -.20, 0],
    [.56, .52, .16, -.68, .84, .28, -.46, -.42, -.06, -.08, -.32, .85, -1.05, -2.5, .7, -.05, -.42, -.52, 0],
    [.70, .72, .28, -.22, .78, .45, .43, -.60, -.02, -.09, -.42, .80, -1.0, -2.5, .8, .02, -.36, -.62, 0],
    [.85, .46, -.14, -.42, .20, .72, -.66, -.42, -.04, -.04, -.34, .62, -.40, -1.4, .8, -.06, -.46, -.52, 0],
    [1, ...REST]],
  // both hands, straight down, with the whole body behind it
  v: [[0, ...REST],
    [.18, -.20, .52, -.30, .04, .72, .69, -.24, .10, 0, -.14, .10, .35, -.8, 1.0, 0, 0, 0, .9],
    [.35, -.30, .70, -.02, .02, .22, .97, -.16, .20, 0, -.08, -.10, .55, -.8, 1.15, 0, 0, 0, 1],
    [.43, -.34, .56, -.62, 0, .97, -.24, .0, .02, 0, .0, .30, -.25, -.9, .0, 0, 0, 0, 1],
    [.49, -.38, .08, -.92, 0, .26, -.97, .10, -.20, 0, .06, .95, -.95, -.8, -1.9, 0, 0, 0, 1],
    [.56, -.38, -.42, -.80, 0, -.52, -.86, .14, -.32, 0, .10, 1.40, -1.25, -.7, -2.2, 0, 0, 0, 1],
    [.72, -.36, -.54, -.72, 0, -.62, -.79, .12, -.34, 0, .10, 1.50, -1.25, -.7, -2.2, 0, 0, 0, 1],
    [.87, -.20, -.50, -.60, -.16, .20, -.97, -.06, -.16, 0, -.06, .90, -.55, -.85, -.6, -.10, -.50, -.50, .4],
    [1, ...REST]],
  // a thrust that uses the whole length of the arm
  s: [[0, ...REST],
    [.18, .24, -.30, .18, -.10, .04, -1, -.62, -.04, -.03, -.42, .62, .35, -1.0, 1.2, .10, -.14, -.80, 0],
    [.34, .26, -.26, .28, -.10, .03, -1, -.74, -.05, -.04, -.50, .72, .50, -1.0, 1.25, .12, -.10, -.84, 0],
    [.44, -.16, -.08, -.90, -.05, .02, -1, .22, -.18, 0, .16, .95, -.85, -1.0, -1.4, -.24, -.42, -.05, 0],
    [.50, -.34, -.04, -.99, -.03, .02, -1, .52, -.22, 0, .34, 1.15, -1.35, -.9, -2.4, -.40, -.40, .26, 0],
    [.68, -.34, -.06, -.98, -.03, .02, -1, .52, -.22, 0, .34, 1.18, -1.35, -.9, -2.4, -.40, -.40, .26, 0],
    [.85, -.10, -.40, -.60, -.22, .30, -.92, .10, -.10, 0, .02, .75, -.55, -.95, -.6, -.26, -.48, -.16, 0],
    [1, ...REST]]
};
/* the other half of the fencing book is keyed in Blender (tools/mocap/blades.py): u rising, w full turn, o leap, d draw and pass, b shield bash, c blades meet. They carry one more column, the turn of the whole body */
REST.push(0); if (window.BLADES) Object.assign(K, window.BLADES.K);
const GUARD = [-.14, -.12, -.66, -.88, .44, -.18, .14, -.08, .03, .05, .85, .10, -1.0, .95, -.10, -.44, -.52, 0, 0], COVER = [.30, -.40, -.10, -.12, .46, -.88, -.46, -.12, 0, -.34, 1.0, -.10, -1.35, 1.15, .42, -.26, -.66, 0, 0];
/* the same strokes from the seat. Hand and blade only, laid out so the cut crosses the glass and never sits in the middle of it */
const FREST = [2.75, 2.75, -4.7, -.30, .80, -.52], FGUARD = [1.7, 3.5, -5.2, -.93, .36, -.12];
const F = {
  h: [[0, ...FREST], [.17, 3.1, 4.9, -4.3, .42, .88, .22], [.32, 3.2, 5.2, -4.1, .46, .80, .38], [.41, 2.3, 5.0, -5.1, .36, .86, -.36], [.48, .5, 4.3, -5.9, -.40, .36, -.84], [.56, -1.5, 3.4, -5.3, -.93, -.20, -.32], [.70, -2.2, 2.8, -4.6, -.95, -.22, .20], [.85, 1.0, 2.3, -4.6, -.62, .50, -.60], [1, ...FREST]],
  r: [[0, ...FREST], [.17, -1.9, 3.1, -4.4, -.90, .10, .42], [.32, -2.1, 3.3, -4.2, -.82, .14, .56], [.41, -1.0, 3.6, -5.2, -.96, .16, -.26], [.48, .6, 4.1, -5.9, -.20, .26, -.94], [.56, 2.6, 4.5, -5.1, .88, .30, -.36], [.70, 3.3, 4.4, -4.3, .82, .46, .30], [.85, 3.0, 3.3, -4.5, .12, .82, -.55], [1, ...FREST]],
  v: [[0, ...FREST], [.18, 1.4, 5.5, -4.6, -.02, .90, .42], [.35, 1.2, 5.9, -4.3, -.03, .62, .78], [.43, 1.1, 5.6, -5.3, -.04, .99, -.14], [.49, 1.0, 4.6, -6.0, -.05, .46, -.88], [.56, .9, 3.5, -5.8, -.05, -.22, -.97], [.72, .9, 3.0, -5.6, -.05, -.42, -.90], [.87, 1.8, 2.5, -4.9, -.20, .42, -.88], [1, ...FREST]],
  s: [[0, ...FREST], [.18, 2.7, 3.4, -3.5, -.14, .08, -1], [.34, 2.8, 3.5, -3.2, -.14, .08, -1], [.44, 2.6, 4.2, -5.4, -.22, .02, -1], [.50, 2.5, 4.4, -6.3, -.22, .02, -1], [.68, 2.5, 4.4, -6.2, -.22, .02, -1], [.85, 2.2, 2.8, -4.9, -.24, .52, -.82], [1, ...FREST]]
};
for (const n in K) for (const r of K[n]) while (r.length < 20) r.push(0); if (window.BLADES) Object.assign(F, window.BLADES.F);
/* smooth through every row without running past any of them */
const prep = k => { const n = k.length, m = k[0].length - 1, t = k.map(r => r[0]), tan = k.map(() => new Float32Array(m)); for (let c = 0; c < m; c++) { const d = []; for (let i = 0; i < n - 1; i++) d.push((k[i + 1][c + 1] - k[i][c + 1]) / (t[i + 1] - t[i])); for (let i = 1; i < n - 1; i++) { if (d[i - 1] * d[i] <= 0) continue; const a = t[i] - t[i - 1], b = t[i + 1] - t[i], u = 2 * b + a, w = b + 2 * a; tan[i][c] = (u + w) / (u / d[i - 1] + w / d[i]); } } return { k, t, tan, m }; };
/* how the body carries each stroke comes from a swordsman's recorded strokes; the hand and the blade stay laid out for our reach. The left hand follows the recording too, unless it holds the hilt */
if (window.STROKES) for (const n in window.STROKES) window.STROKES[n].forEach((q, i) => { const r = K[n][i + 1], b = .68, m = (j, v) => { r[j] += (v - r[j]) * b; }; m(7, cl(q[0], -.95, .95)); m(8, cl(q[1] * .6 - .04, -.46, .06)); m(9, cl(q[2] * .7, -.22, .22)); m(10, cl(q[3], -.72, .72)); r[11] += q[4] * .6; if (r[18] < .05) { m(15, q[7]); m(16, q[8]); m(17, q[9]); } });
for (const S of [K, F]) for (const n in S) S[n] = prep(S[n]);
const at = (s, x, out) => { const { k, t, tan, m } = s; x = cl(x, 0, 1); let i = 0; while (i < t.length - 2 && x > t[i + 1]) i++; const h = t[i + 1] - t[i], u = (x - t[i]) / h, u2 = u * u, u3 = u2 * u, a = 2 * u3 - 3 * u2 + 1, b = (u3 - 2 * u2 + u) * h, c = 3 * u2 - 2 * u3, d = (u3 - u2) * h; for (let j = 0; j < m; j++) out[j] = a * k[i][j + 1] + b * tan[i][j] + c * k[i + 1][j + 1] + d * tan[i + 1][j]; return out; };
Z.move = (id, x, out) => at(K[id] || K.h, x, out); Z.fmove = (id, x, out) => at(F[id] || F.h, x, out);

/* ---------- what the rig asks for each frame ----------
   o.melee stroke position or -1, o.cutDir which stroke, o.saber 0..1 how far the draw has got (left out: draws itself when a stroke starts), o.guard, o.bear 1 with a shield on the arm */
const mix = (a, b, q) => { for (let i = 0; i < a.length; i++) a[i] += (b[i] - a[i]) * q; };
Z.eval = (rig, o, dt) => {
  const m = o.melee ?? -1, on = m >= 0, S = rig.sab ||= { u: 0, w: 0, b: new Float32Array(19), f: new Float32Array(6), fb: new Float32Array(19), ff: new Float32Array(6), x: 1, m: -1, d: '', len: 0 }; S.u = o.saber ?? cl(S.u + (on || o.guard > .02 && !rig.shield ? dt / .22 : -dt / .5), 0, 1); if (S.u <= 0 && !on) { S.m = -1; S.w = 0; return null; }
  const auto = o.saber === undefined, u = S.u, d = o.cutDir || 'h', g = on ? 0 : o.guard || 0, hold = !!(rig.shield && g > .02);
  if (on && (S.m < 0 || m < S.m - .02 || d !== S.d) || !on && S.m >= 0 && S.m < .97) { S.fb.set(S.b); S.fb[18] -= Math.round(S.fb[18] / 6.2832) * 6.2832; S.ff.set(S.f); S.x = 0; } S.m = m; S.d = d; S.x = Math.min(1, S.x + dt / (on ? .13 : .22));
  if (on) { Z.move(d, m, S.b); Z.fmove(d, m, S.f); } else { S.b.set(REST); S.f.set(FREST); const br = o.air ? Math.sin(G.time * 1.15) : 0; S.b[1] += br * .012; S.b[4] += br * .02; S.b[7] += br * .008; S.f[1] += br * .03; if (g > 0) { mix(S.b, hold ? COVER : GUARD, g); if (!hold) mix(S.f, FGUARD, g); } }
  if (S.x < 1) { const q = 1 - sm(0, 1, S.x); mix(S.b, S.fb, q); mix(S.f, S.ff, q); }
  if (auto) { S.w = sm(.1, 1, u); S.len = sm(.2, 1, u); S.stow = sm(0, .6, u); S.reach = 0; } else { S.w = sm(.42, 1, u); S.len = sm(.60, .92, u); S.stow = sm(.26, .50, u); S.reach = Math.sin(Math.PI * cl(u / .84, 0, 1)); } S.g = g; if (rig.shield && o.bear !== 0 && S.b[17] > .005) { /* a stroke meant for two hands, and the left one has a shield on it: that arm is held out ahead for the lift and pulled back past the ribs as the blade falls */ const k = S.b[17], q = on ? sm(.36, .50, m) : 0; S.b[14] += k * (-.30 - .10 * q); S.b[15] += k * (-.34 - .14 * q); S.b[16] += k * (-.62 + .78 * q); } S.bash = on && d === 'b' ? sm(.16, .36, m) * (1 - sm(.70, .95, m)) : 0; return S;
};
/* hang a carried thing somewhere else without taking it off the part that owns it */
const im = new T.Matrix4(), wm = new T.Matrix4(), pos = V(), quat = new T.Quaternion(), one = V(1, 1, 1), sc = V(), p0 = V(), q0 = new T.Quaternion();
/* the one place every gun is hung: on the side of the backpack, muzzle down. The spot is read off the machine's own back, once, and it moves with the chest */
const rk = new T.Vector3(), rq = new T.Quaternion(), RQ = new T.Quaternion().setFromEuler(new T.Euler(-Math.PI / 2 - .07, 0, 0));
const pack = rig => { if (rig.pk) return rig.pk; const c = rig.p.chest, xs = [], v = V(), S = rig.D.sh || [2, 3, 0]; if (!c) return { x: S[0] - .2, y: S[1] - .4, z: 1.7 }; c.updateWorldMatrix(true, true); const inv = new T.Matrix4().copy(c.matrixWorld).invert(), m = new T.Matrix4();
  c.traverse(o => { const g = o.isMesh && o.geometry?.attributes.position; if (!g || g.count < 200) return; m.multiplyMatrices(inv, o.matrixWorld); for (let i = 0, k = Math.max(1, g.count / 4000 | 0); i < g.count; i += k) { v.fromBufferAttribute(g, i).applyMatrix4(m); if (v.z > .9 && v.y > S[1] - 2.2 && v.y < S[1] + 1.2) xs.push([Math.abs(v.x), v.z]); } });
  if (xs.length < 30) return { x: S[0] - .2, y: S[1] - .4, z: 1.7 }; xs.sort((a, b) => a[0] - b[0]); const e = xs[xs.length * .97 | 0][0], zs = xs.map(q => q[1]).sort((a, b) => a - b), zm = zs[zs.length * .9 | 0]; return rig.pk = { x: G.clamp(e, .8, S[0] + 1.2), y: S[1] - .5, z: (.9 + zm) / 2 + .1 }; };
/* moved out until the gun it has to hold touches nothing: once for each gun */
const spot = (rig, sd) => { const k = pack(rig), g = rig.gunO?.(), id = (rig.gun || 'x') + sd; if (!g || !G.clear || !rig.p.chest) return rk.set(sd * (k.x + .5), k.y, k.z); const C = rig.hung ||= {}; if (!C[id]) { rk.set(sd * (k.x + .5), k.y, k.z); if (G.clear.hang(rig, g, rk, RQ)) C[id] = rk.clone(); return rk; } return rk.copy(C[id]); };
Z.rack = (rig, sd) => { const k = pack(rig), c = rig.p.chest; spot(rig, sd); rq.copy(RQ); if (c) { rk.applyQuaternion(c.quaternion).add(c.position); rq.premultiply(c.quaternion); } return { at: rk, q: rq, x: k.x }; };
Z.carry = (obj, part, at, q, w, out = 0) => { if (w < .001) { obj.position.set(0, 0, 0); obj.quaternion.identity(); obj.scale.set(1, 1, 1); return; } p0.copy(part.position); q0.copy(part.quaternion); pos.lerpVectors(p0, at, w); if (out) { const k = Math.sin(Math.PI * w); pos.x += out * 1.9 * k; pos.z += .9 * k; pos.y -= .5 * k; } /* round the shoulder, not through it */ quat.copy(q0).slerp(q, w); wm.compose(pos, quat, part.scale); im.compose(part.position, part.quaternion, part.scale).invert().multiply(wm).decompose(obj.position, obj.quaternion, sc); obj.scale.copy(sc); };

/* ---------- shields ---------- */
const SH = Z.SHIELDS = {
  none: { name: '없음', price: 0, w: 0, hp: 0, text: '가장 가볍습니다. 막기 키를 누르면 꺼내 든 광선검으로만 막습니다.', bars: [0, 0, 10] },
  kite: { name: '표준 쉴드', price: 0, w: .03, hp: 260, back: 26, text: '왼팔에 다는 표준 방패. 무게와 내구도가 고릅니다.', bars: [6, 5, 7], from: 'arclight' },
  light: { name: '경량 쉴드', price: 2500, w: .01, hp: 170, back: 34, text: '작고 가벼워 기동이 거의 줄지 않습니다.', bars: [4, 7, 9], from: 'falcon' },
  tower: { name: '대형 쉴드', price: 6000, w: .08, hp: 460, back: 30, text: '몸을 거의 다 가립니다. 단단하지만 무겁습니다.', bars: [10, 4, 3], from: 'breakwater' },
  beam: { name: '빔 쉴드', price: 11000, w: 0, hp: 210, back: 62, text: '막을 때만 빛의 막이 펼쳐집니다. 가장 빨리 회복됩니다.', bars: [5, 10, 10] }
};
const forms = X.shields ||= {}, cache = {};
const paneMat = new T.ShaderMaterial({ transparent: true, depthWrite: false, side: T.DoubleSide, blending: T.AdditiveBlending, uniforms: { t: { value: 0 }, k: { value: 0 }, h: { value: 0 }, c: { value: new T.Vector3(.22, .62, 1.0) } }, vertexShader: 'varying vec2 v;void main(){v=uv*2.-1.;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
  fragmentShader: 'varying vec2 v;uniform float t,k,h;uniform vec3 c;void main(){vec2 p=abs(v);float d=max(p.x+max(0.,p.y-.55)*.9,p.y);float o=smoothstep(k,k-.03,d);float rim=smoothstep(k-.13,k-.01,d)*o;float flow=.5+.5*sin(v.y*26.-t*5.+sin(v.x*6.+t)*1.2);float a=o*(.07+.05*flow)+rim*.75+o*h*.5*exp(-dot(v,v)*2.);gl_FragColor=vec4(c*a*1.5,1.);}' });
/* one shield built once per frame and kind, in that frame's paint */
const make = (fid, id) => { const key = fid + id; if (cache[key]) return cache[key]; const pal = X.palettes[fid], k = new G.Kit(.3), A = X.forge.bench(k, pal, -1), g = new T.Group(); if (id === 'beam') { A.b('A', [[-.75, .5, .16], [.75, .5, .16], [.55, -.9, .12], [-.55, -.9, .12]], { x: .62, b: .05 }).b('B', [[-.4, .3, .2], [.4, .3, .2], [.3, -.6, .16], [-.3, -.6, .16]], { x: .74, b: .04 }).lamp(.12, .7, .96, -.1, 0, 0, Math.PI / 2); } else g.add(X.skin.piece('arms', 'sh_' + id)); if (id === 'beam') g.add(k.build()); return cache[key] = g; };
X.bear = (rig, id) => { const fid = rig.frame; if (rig.bears === id) return; const h = rig.p.farmL; if (rig.shield) h.remove(rig.shield); rig.shield = null; rig.pane = null; rig.bears = id; rig.tagged = false; if (!SH[id] || id === 'none') return; const g = make(fid, id).clone(true); g.name = 'shield'; g.traverse(o => { delete o.userData.slot; }); if (id === 'beam') { const m = new T.Mesh(new T.PlaneGeometry(6.4, 8.4).rotateY(-Math.PI / 2).translate(-1.7, -.3, 0), paneMat); m.renderOrder = 5; m.visible = false; g.add(m); rig.pane = m; } h.add(g); rig.shield = g; };
Z.usual = id => ({ arclight: 'kite', breakwater: 'tower' })[id] || 'none';
/* held up in front: outer face forward, long axis upright, tipped a little with the forearm */
const face = (o, yaw, tilt) => { const e = new T.Euler(tilt, yaw, 0, 'YXZ'), b = new T.Matrix4().makeBasis(V(0, 0, 1), V(0, 1, 0), V(-1, 0, 0)); return o.setFromEuler(e).multiply(new T.Quaternion().setFromRotationMatrix(b)); }, qF = face(new T.Quaternion(), .16, -.10), qC = face(new T.Quaternion(), .34, -.06), hp = V();
/* carried: the plate rides a swivel on the outside of the forearm, so it hangs beside the body with its tip down whatever the arm does, and streams back in the wind */
const cq = new T.Quaternion(), cE = new T.Euler(0, 0, 0, 'YXZ'), cp = V(), gq = new T.Quaternion();
Z.cover = (rig, o, S, dt = .016) => { const g = Math.max(o.guard || 0, rig.sab?.bash || 0), s = rig.shield; if (!s) return; if (o.fp) { s.visible = g > .03; hp.set(-2.75 - (1 - g) * 2.2, 3.7 - (1 - g) * 4.4, -5.0 + (1 - g) * .6); Z.carry(s, rig.p.farmL, hp, qC, 1); s.scale.multiplyScalar(.74); } else { s.visible = true; const A = rig.p.farmL.position, H = rig.p.handL.position, f = rig.fv, sw = rig.sw, F = Math.max(0, -f.z), air = o.air ? 1 : 0, w = sm(0, 1, g), t = rig.t || 0;
  cE.set(cl(-.10 - F * (air ? .85 - .42 * (rig.tk || 0) : o.slide ? .85 : .15) + Math.max(0, f.z) * .35 + sw.z * .45 - cl((A.z - H.z) * .04, -.1, .16) + .02 * Math.sin(t * .8), -1.25, .55), -.30 + cl(rig.yr || 0, -2, 2) * .10 + F * .16 * air + (.10 + .16 * F) * (rig.tk || 0), -.13 + .15 * (rig.tk || 0) - Math.abs(f.x) * .10 + cl(sw.x, -1, 1) * .22 - (rig.wg || 0) * .03 * Math.cos(o.phase || 0)); cq.setFromEuler(cE).premultiply(gq.setFromAxisAngle(cp.set(0, 1, 0), (rig.hy || 0) * .35));
  const q = rig.shQ ||= cq.clone(), mt = rig.bears === 'vane' && rig.mount; if (mt) { /* bolted to the forearm by its own saddle: it goes wherever the arm goes */ { const fq = rig.p.farmL.quaternion; cp.set(0, -1, 0).applyQuaternion(gq.copy(fq).invert()); const a = Math.hypot(cp.y, cp.z) > .15 ? cl(Math.atan2(-cp.z, -cp.y) * .72, -1.15, 1.15) * (1 - .8 * F * air) : 0; mt.a = (mt.a || 0) + (a - (mt.a || 0)) * (1 - Math.exp(-dt * 7)); /* its swivel lets the point hang toward the ground */ q.copy(fq).multiply(gq.setFromAxisAngle(cp.set(1, 0, 0), mt.a)).multiply(mt.q); } cp.fromArray(mt.at).applyQuaternion(rig.p.farmL.quaternion).add(A); } else { q.slerp(cq, 1 - Math.exp(-dt * 9)); cp.copy(A).lerp(H, .52); cp.x -= .12; } gq.copy(q).slerp(qF, w); hp.set(-.75, S[1] - 1.5, -3.45); hp.lerpVectors(cp, hp, w); if (G.clear) { const k = mt ? G.clear.gap(s) * w : G.clear.gap(s); hp.add(cp.set(-k, 0, 0).applyQuaternion(gq)); if (w > 0 && rig.shO) hp.addScaledVector(rig.shO, w); if (!mt && rig.shX > .01) hp.add(cp.set(-rig.shX * (1 - w), 0, 0).applyQuaternion(gq)); } Z.carry(s, rig.p.farmL, hp, gq, 1); } if (rig.pane) { rig.pane.visible = g > .05; } };

/* ---------- the pilot's side ---------- */
const TIME = { h: .80, r: .74, v: .98, s: .92, u: .80, w: 1.10, o: 1.12, d: 1.0, b: .72, c: .66 }, CUT = { h: .72, r: .72, v: 1.3, s: 1.05, u: .80, w: 1.05, o: 1.6, d: 1.25, b: .35, c: 0 }, GO = .63;
/* three strokes that follow one another: across, back, and down from overhead. A machine may be given a book of its own here */
const BOOK = Z.BOOK = {}; Z.book = id => BOOK[id] || ['h', 'r', 'v']; Z.pace = d => .8 / (TIME[d] || .8); const two = Z.two = d => d === 'v' || d === 'o';
Z.reset = () => { const p = P(); Object.assign(p, { saber: false, sb: 0, gOn: false, gAt: -9, combo: 0, comboT: 9, melQ: 0, melSet: new Set(), flash: 0 }); p.shB = 0; p.shHp = SH[Z.id].hp; p.shT = 9; };
Z.id = 'none'; Z.fit = id => { Z.id = SH[id] ? id : 'none'; const p = P(); if (p.mech) X.bear(p.mech, Z.id); p.shHp = SH[Z.id].hp; p.shB = 0; if (p.mech) G.arms.fit(G.arms.id); };
Z.draw = v => { const p = P(); if (p.saber === v) return; if (v && !G.wreck.hands()) return G.hud.alert('광선검을 쥘 팔이 없습니다'); p.saber = v; p.charge = 0; G.audio.stop('chargeUp'); G.audio.play('servoUp', { gain: .5, rate: 1.3 }); if (v) p.sbS = false; else G.audio.play('saberOff', { gain: .6 }); };
/* the right button belongs to whatever can stop a shot: the shield on the arm, with the rifle out as well, or the sword. Without either it marks targets, as the missile key always does */
Z.rmb = () => { const p = P(); return !p.formOn && (p.saber || Z.id !== 'none' && p.shB < 1e4); };
Z.ready = () => !!P().saber && P().sb > .9;
const swing = (dir, reach) => {
  const p = P(), i = p.inp, chain = p.mel >= 0, fwd = G.camera.getWorldDirection(V()); if (!dir) { if (p.comboT > .55) p.combo = 0; const L = Z.book(p.F.id); dir = L[p.combo % L.length]; p.combo++; } else p.combo = 1; p.cutDir = dir; p.mel = chain ? .10 : 0; p.melN++; p.melHit = false; p.melSet.clear(); p.melWait = 0; p.melQ = 0; p.comboT = 0; p.kick(.08); G.audio.play('servoUp', { gain: .5, rate: 1.4 });
  let b = null, bd = reach || p.F.lun * .8; for (const e of G.enemies) { const d = e.pos.clone().sub(p.pos), D = d.length() - (e.radius > 8 ? e.radius : 0); if (D < bd && d.angleTo(fwd) < .75) { bd = D; b = e; } } p.melTgt = b; };
Z.swing = swing;
const land = (e, dir) => { const p = P(); p.melSet.add(e); const at = e.mid().lerp(p.pos, .3), first = !p.melHit; p.melHit = true; if (e.mel >= 0 && e.mel < .62 && e.dir !== 'c' && p.cutDir !== 'b') return G.combat.clash(e, at); if (p.cutDir === 's' && G.pierce?.take(e, dir)) return; p.cutting = true; e.hurt(p.F.cut * CUT[p.cutDir] * (p.gk || 1) * (p.hp.armR > 0 ? 1 : .55) * (G.time < (p.parD || 0) ? 1.35 : 1), at, null); p.cutting = false; if (p.cutDir === 'b') { e.stag = 1; if (e.stun !== undefined) e.stun = Math.max(e.stun, .7); if (e.fireT !== undefined) e.fireT = Math.max(e.fireT, 1.1); e.vel.addScaledVector(dir, 40); G.fx.sparks(at, 40, [5, 3.8, 2.4], 50); G.fx.flash(at, 1.4, [2, 1.7, 1.4], .08); p.kick(.7); p.sv -= 1.4; G.hitstop = .09; G.audio.play('clash', { gain: 1.1, rate: .72 }); G.hud.note('방패 치기', 0); return; } if (!(e.gdT > 0)) G.melt?.land(e); if (e.gdT > 0) { p.vel.addScaledVector(dir, -26); return; } e.vel.addScaledVector(dir, two(p.cutDir) ? 40 : 24); G.blade.cut(at, G.blade.dirOf(p.cutDir), 6, e); G.fx.sparks(at, first ? 70 : 30, [6, 4, 2], 70); if (!first) return; G.hud.note('명중', 1); G.fx.light(at, 0xffb060, 110, 8); G.fx.flash(at, 2.2, [2, 1.5, .9], .09); p.kick(two(p.cutDir) ? .9 : .6); G.hitstop = two(p.cutDir) ? .15 : p.cutDir === 'd' ? .13 : .10; G.audio.play('cut', { gain: 1.2 }); };
/* before the guns: with the sword out the trigger cuts and the missile button blocks */
Z.pre = (dt, on) => {
  const p = P(), i = p.inp, only = G.duel.only(), s = SH[Z.id]; p.comboT += p.mel < 0 ? dt : 0; p.flash = Math.max(0, p.flash - dt * 4);
  p.shT += dt; if (p.shB > 0 && p.shB < 1e4) { if ((p.shB -= dt) <= 0) { p.shHp = s.hp * .5; G.hud.alert('쉴드 복구'); G.audio.play('ready', { gain: .5 }); } } else if (p.shT > 2 && !p.gOn) p.shHp = Math.min(s.hp, p.shHp + (s.back || 0) * dt);
  if (only) { p.saber = true; p.sb = 1; return; } if (p.saber && !G.wreck.hands()) { p.saber = false; p.mel = -1; }
  if (i.melee) { i.melee = false; if (on) { if (p.formOn) i.morph = true; else if (!p.saber) { Z.draw(true); const f = G.camera.getWorldDirection(V()); if (G.enemies.some(e => e.threat > 2 && e.pos.distanceTo(p.pos) < 60 && e.pos.clone().sub(p.pos).angleTo(f) < .8)) p.melQ = .8; } else if (p.mel < 0) Z.draw(false); } }
  if (p.formOn && p.saber) { p.saber = false; p.mel = -1; }
  const was = p.sb, near = p.saber && p.sb < 1 && G.enemies.some(e => e.alive && e.pos.distanceToSquared(p.pos) < 3600); /* somebody is already at arm's length */ p.sb = cl(p.sb + (p.saber ? dt / (near ? .38 : .62) : p.mel < 0 ? -dt / .55 : 0), 0, 1); if (p.saber && was < .60 && p.sb >= .60) G.audio.play('saberOn', { gain: .8 }); if (!p.saber && was > .5 && p.sb <= .5) G.audio.play('clamp', { gain: .4 });
  G.audio.loop('saber', p.sb > .7 ? .55 + .45 * p.flash : 0, p.swv || 0);
  let g = i.guard || p.saber && i.paint; const can = Z.id !== 'none' && p.shB <= 0 || p.saber && p.sb > .8;
  if (g && !can && !p.gNo && on) { p.gNo = true; G.hud.alert(p.shB > 0 ? p.shB > 1e4 ? '왼팔과 쉴드를 잃었습니다' : `쉴드 복구까지 ${Math.ceil(p.shB)}초` : Z.id === 'none' ? '쉴드가 없습니다. 광선검을 꺼내면 검으로 막습니다' : ''); } if (!g) p.gNo = false;
  g = g && can && on && !p.formOn && p.stun <= 0 && (p.mel < 0 || p.mel > GO); if (g && !p.gOn) { p.gAt = G.time; if (p.mel >= 0) p.mel = -1; G.audio.play(Z.id === 'beam' ? 'saberOn' : 'servoUp', { gain: .5, rate: 1.5 }); if (Z.id !== 'none') G.audio.play('clamp', { gain: .35 }); } p.gOn = !!g;
  if (p.saber) { i.paint = false; const hv = i.heavy && !p.hvH; p.hvH = i.heavy; i.heavy = false; const f = i.fire, press = f && !p.fH; p.fH = f; p.fT = f ? (p.fT || 0) + dt : 0; if (p.tor && (!f || !on || p.gOn || p.stun > 0)) { p.tor = 0; p.mel = .7; } i.fire = false; p.melQ = Math.max(0, p.melQ - dt); if (press) p.melQ = .45; if (on && press && p.gOn && Z.id !== 'none' && p.shB <= 0 && p.stun <= 0 && p.sb > .86 && window.BLADES && (p.mel < 0 || p.mel > GO)) { p.gOn = false; p.melQ = 0; swing('b'); } else if (on && !p.gOn && p.stun <= 0 && p.sb > .86) { if (hv && (p.mel < 0 || p.mel > GO)) swing('s', p.F.lun * 1.35); else if (p.tor ? f : f && p.fT > .34 && !(p.target?.alive && p.tDist < 48) && !G.duel.only() && (p.mel < 0 || p.mel > GO)) { if (!p.tor) { p.tor = .01; p.melTgt = null; p.melHit = true; } p.cutDir = 's'; p.mel = .56; p.melQ = 0; } else if ((p.melQ > 0 || f && (p.fT < .34 || p.target?.alive)) && (p.mel < 0 || p.mel > GO)) swing(p.boosting && p.mel < 0 && (!p.target || p.tDist > 26) ? 's' : ''); } } else p.fH = i.fire, p.hvH = i.heavy;
  if (p.gOn && !p.saber) i.heavy = false; /* the rifle goes on firing past the edge of the shield */
};
/* held out: the point stays where the pilot looks, and whatever wall is there runs */
const tq = new window.THREE.Quaternion(), tv = V(), tw = V(); let hiss = 0, tcr = 0; const torch = dt => { const p = P(); p.tor = Math.min(1, p.tor + dt * 3); const cam = G.camera, d = cam.getWorldDirection(V()), o = cam.position.clone(), back = Math.max(0, tv.copy(p.pos).sub(o).dot(d)); o.addScaledVector(d, back); let q = null, e = null; for (const g of G.enemies) { if (!g.alive) continue; const v = g.pos.clone().sub(o), l = v.dot(d); if (l > 0 && l < 24 && v.addScaledVector(d, -l).length() < g.radius * .8) { e = g; q = o.clone().addScaledVector(d, Math.max(3, l - g.radius * .7)); } }
  if (e) { if ((tcr -= dt) < 0) { tcr = .12; p.cutting = true; e.hurt(p.F.cut * .16, q, null); p.cutting = false; } } else if (G.brk && G.korea.on && !G.orbit.on) q = G.brk.torch(o, d, 24); p.torAt = q; if (!q) return;
  G.fx.sparks(q, 3, [6, 3.4, 1.3], 26); if ((hiss -= dt) < 0) { hiss = .11; G.audio.play('cut', { pos: q, gain: .28, rate: .55 + Math.random() * .25 }); G.fx.light(q, 0xff8a3c, 60, 7); p.kick(.05); G.fx.smoke.add({ x: q.x, y: q.y, z: q.z, vx: -d.x * 2, vy: 3, vz: -d.z * 2, drag: .9, life: 1.1, s0: .4, s1: 2.4, a: .2, c: [.10, .09, .085], k: 1, w: 0 }); if (G.melt) G.melt.drip(q.clone(), .5 + Math.random() * 1.4); } };
/* the hand follows the point */
Z.lead = rig => { const p = P(), b = rig?.p?.blade; if (!b || !p.tor || !p.torAt || p.mel < 0) return; b.parent.updateWorldMatrix(true, false); b.parent.worldToLocal(tw.copy(p.torAt)).sub(b.position); if (tw.z > -1) return; X.aimQ(tq, tw.normalize(), V(0, 1, 0)); b.quaternion.slerp(tq, p.tor); };
/* the stroke itself */
Z.step = (dt, dir) => {
  const p = P(), i = p.inp, only = G.duel.only(); if (only && i.melee) { const d = p.cutDir; swing(d || 'h'); if (!d) p.cutDir = 'h'; } i.melee = false; if (p.mel < 0) { p.tor = 0; return; } if (p.tor) { p.mel = .56; torch(dt); return; } const c = p.cutDir, m0 = p.mel, tg = p.melTgt && p.melTgt.alive ? p.melTgt : null; p.mel += dt / ((TIME[c] || .8) * (only ? 1.08 : 1.40));
  const cross = q => m0 < q && p.mel >= q; if (c === 'c') { if (p.mel >= 1) p.mel = -1; return; }
  if (c === 'o' && !G.orbit.on) { if (cross(.12) && p.landed) { p.landed = false; p.airT = 0; p.hop = true; p.upT = 0; p.vel.y = Math.max(p.vel.y, 17); G.audio.play('dash', { gain: .7, rate: .8 }); } if (cross(.40)) p.vel.y = Math.min(p.vel.y, -46); if (cross(.52) && p.pos.y - p.floor < 16) { const f = G.fwd(p.aimYaw, 0), q = p.pos.clone().addScaledVector(f, 9); q.y = p.floor + .5; for (let k = 0; k < 14; k++) G.fx.dust(q.x + (Math.random() - .5) * 9, q.y, q.z + (Math.random() - .5) * 9, 8); G.fx.sparks(q, 34, [5, 3.4, 1.8], 46); p.kick(.6); G.audio.play('land', { gain: .9, rate: .8 }); } }
  if (c === 'd' && cross(.38)) { G.fwd(p.aimYaw, 0, p.dashV); p.burT = .2; p.burS = p.landed ? 50 : 62; G.audio.play('dash', { gain: .6, rate: 1.2 }); }
  if (cross(.35)) { G.audio.play('brand', { gain: c === 'b' ? .25 : two(c) ? 1.3 : 1.05, rate: ({ h: 1, r: 1.12, v: .84, s: 1.22, u: 1.08, w: .9, o: .78, d: 1.28 }[c] || 1) * (.96 + Math.random() * .08) }); p.sv -= .7; if (!tg && p.landed) p.vel.addScaledVector(G.fwd(p.aimYaw, 0), c === 's' ? 34 : c === 'd' || c === 'o' ? 0 : 15); }
  if (cross(.48) && p.landed) { p.sv -= two(c) ? 2 : 1; G.audio.play('step', { gain: .8, rate: .9 }); const f = G.fwd(p.aimYaw, 0); for (let k = 0; k < 5; k++) G.fx.dust(p.pos.x + f.x * 3, p.pos.y - 7, p.pos.z + f.z * 3, 4); }
  if (cross(.66) && !p.melHit && tg && !only) G.hud.note('빗나감', 0);
  if (tg && p.mel > .3 && p.mel < .36 && tg.pos.distanceTo(p.pos) > 20 + p.F.rch + (tg.radius > 8 ? tg.radius : 0) && (p.melWait += dt) < .9) p.mel = .3;
  if (p.mel > .38 && p.mel < .60) { for (const e of G.enemies) { if (p.melSet.has(e)) continue; const d = e.pos.clone().sub(p.pos); if (d.length() < e.radius + 16 + p.F.rch && d.angleTo(dir) < (c === 's' || two(c) || c === 'b' ? .8 : c === 'w' ? 3.2 : 1.15)) land(e, dir); }
    if (c !== 'b' && G.brk && G.korea.on && !G.orbit.on) { const T3 = window.THREE, k = (p.mel - .38) / .22, c0 = p.pos.clone().add({ x: 0, y: 2.6, z: 0 }), rt = new T3.Vector3(-dir.z, 0, dir.x).normalize(), a = (k * 2 - 1) * 1.02; for (const e of [a - .10, a]) { const d = dir.clone(); if (two(c)) d.applyAxisAngle(rt, -e); else if (c !== 's') { d.applyAxisAngle(new T3.Vector3(0, 1, 0), c === 'r' || c === 'd' ? -e : e); d.y += (c === 'r' ? .28 : c === 'u' ? .55 : c === 'h' ? -.28 : 0) * e; d.normalize(); } const q = G.brk.torch(c0, d, 21, true); if (q) { G.fx.sparks(q, 9, [6, 3.6, 1.6], 34); if (G.melt && Math.random() < .6) G.melt.drip(q, .6 + Math.random() * 2.2); if (!p.melHit) { p.melHit = true; G.audio.play('cut', { gain: .9, rate: .8 }); G.audio.play('crash', { gain: .6 }); p.kick(.4); } } } }
    else if (p.mel > .42 && !p.melHit) { const b = G.world.at(p.pos.x + dir.x * 12, p.pos.z + dir.z * 12, 1); if (b && b.top > p.pos.y) { p.melHit = true; G.world.damageBuilding(b, 260); const q = p.pos.clone().addScaledVector(dir, 10); G.fx.sparks(q, 26, [5, 3.4, 1.8], 40); for (let k = 0; k < 6; k++) G.fx.dust(q.x, q.y, q.z, 7); p.kick(.5); G.audio.play('crash', { gain: .9 }); } } }
  if (p.mel >= 1) p.mel = -1;
};
/* put away by itself when somebody else is flying the machine */
Z.idle = dt => { const p = P(); p.gOn = false; p.mel = -1; if (p.saber) p.saber = false; p.sb = Math.max(0, p.sb - dt / .5); G.audio.loop('saber', 0); };
/* a hit on its way in. Gives back what still gets through */
Z.block = (d, l, dir, type) => {
  const p = P(), s = SH[Z.id], has = Z.id !== 'none' && p.shB <= 0, front = l.z > .3; if (!front) return d; if (!p.gOn || p.guard < .35) return has && Z.id !== 'beam' && p.mel < 0 ? d * .86 : d;
  const q = p.pos.clone().addScaledVector(dir, -6); q.y += 1.6; p.flash = 1; if (rigPane()) paneMat.uniforms.h.value = 1; p.hitDir = G.yawTo(-dir.x, -dir.z);
  if (type === 'stream') { if (Math.random() < .3) G.fx.sparks(q, 5, [5, 4, 3], 30); if (has) p.shHp -= d; else return d * .5; }
  else {
    const now = G.time - p.gAt < .24; G.fx.sparks(q, now ? 60 : 34, has && Z.id === 'beam' ? [1.4, 3, 5] : [5, 3.8, 2.4], 50); G.fx.light(q, 0xffe0c0, 120, 10); G.fx.flash(q, 1.3, [2, 1.7, 1.5], .08); p.sv -= 1.2;
    if (now) { G.stats.score += 100; p.parT = G.time + .9; p.parD = G.time + 1.6; G.hud.note('완벽한 막기', 1); G.audio.play('parry', { gain: 1.1 }); G.hitstop = Math.max(G.hitstop || 0, .08); const f = G.camera.getWorldDirection(V()), t = p.target && p.lead ? p.lead.clone().sub(q).normalize() : f;
      if (type === 'beam') G.combat.bolt({ p: q, v: t.multiplyScalar(900), own: true, dmg: 40 + d * 4, w: .5, len: 22, c: [3.4, 2.2, 1.2], life: 1 }); if (type === 'blade') { let e = null, bd = 40; for (const o of G.enemies) { const D = o.pos.distanceTo(p.pos); if (D < bd) { bd = D; e = o; } } if (e) { e.vel.addScaledVector(dir, -34); e.stag = 1; if (e.stun !== undefined) e.stun = Math.max(e.stun, 1.1); e.mel = e.mel >= 0 ? .75 : -1; e.fireT = Math.max(e.fireT || 0, 1.4); } } p.shT = 9; return 0; }
    G.audio.play(type === 'blade' ? 'clash' : 'shield', { gain: .9 }); p.kick(type === 'blade' ? .5 : .22); p.vel.addScaledVector(dir, Math.min(26, d)); if (!has) return d * (type === 'missile' ? .75 : .35); p.shHp -= d * (type === 'blade' ? 1.6 : 1.2);
  }
  p.shT = 0; if (p.shHp <= 0) { p.shHp = 0; p.shB = 8; p.gOn = false; G.hud.alert('쉴드 파손. 8초 뒤 복구'); G.audio.play('crash', { gain: .9 }); G.fx.sparks(q, 60, [5, 3, 1.4], 60); p.kick(.7); return d * .4; } return 0;
};
const rigPane = () => P().mech && P().mech.pane;
Z.glow = dt => { const u = paneMat.uniforms; u.t.value += dt; u.h.value = Math.max(0, u.h.value - dt * 3.5); u.k.value = G.damp(u.k.value, P().gOn ? 1 : 0, 14, dt); };
Z.warn = () => { const n = G.keys.name, p = P(); return G.touch ? '적기 근접. 막거나 회피' : `적기 근접. ${p.saber ? '좌클릭으로 받아치거나 우클릭으로 막기' : Z.id !== 'none' ? `우클릭으로 막거나 ${n('melee')}로 광선검 꺼내기` : `${n('melee')}로 받아치거나 ${n('boost')}로 회피`}`; };
/* for the instruments */
Z.label = () => { const p = P(), s = SH[Z.id]; return Z.id === 'none' ? null : { name: s.name, f: p.shB > 0 ? 0 : cl(p.shHp / s.hp, 0, 1), t: p.shB > 1e4 ? '상실' : p.shB > 0 ? `복구 ${Math.ceil(p.shB)}초` : `${Math.round(p.shHp / s.hp * 100)}%`, bad: p.shB > 0 }; };
})();
