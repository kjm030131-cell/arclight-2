// gov.js : which chip draws, and, only when the pilot asks for it, a smaller picture while frames are slow
(() => {
const G = window.G, Z = G.gov = { lv: 0, cpu: 0, gpu: '' };
/* the look is the pilot's choice: effects, shadows and edges are never touched. Only if the setting for it is on does the picture get a little smaller */
const S = Z.S = [{ d: 1 }, { d: .92 }, { d: .85 }, { d: .8 }];
let ema = .016, busy = .004, grace = 3, hold = 8, upAt = -99, good = 0, t = 0, was = 0, idle = 0, lock = 0;
const set = n => { Z.lv = n; const { d, ...c } = S[n]; G.gfx.cut = c; G.dyn = d; G.resize(); grace = 1.2; ema = 0; good = 0; };
Z.reset = () => { if (Z.lv) { G.gfx.cut = {}; } Z.lv = Z.cpu = 0; was = idle = lock = 0; hold = 8; ema = 0; grace = 2; };
Z.set = set;
/* raw: seconds between two pictures, cpu: seconds of it spent in script */
Z.step = (raw, cpu) => {
  t += raw; if (G.gfx.v.dyn !== '1') { if (Z.lv || Z.cpu) { Z.reset(); G.dyn = 1; G.resize(); } return; }
  if (raw > .4 || G.state !== 'play') { grace = Math.max(grace, .6); return; } if ((grace -= raw) > 0) return;
  if (!ema) { ema = raw; busy = cpu; good = -1; } const k = 1 - Math.exp(-raw / .6); ema += (raw - ema) * k; busy += (cpu - busy) * k; if (good < 0) { good = 0; grace = 0; Z.age = 0; } Z.age = (Z.age || 0) + raw; if (Z.age < 1.2) return;
  const cap = +G.gfx.v.cap, goal = Math.max(.0235, cap ? 1.25 / cap : 0);
  /* did the last step buy anything? twice for nothing means the picture is not what is slow */
  if (was) { if (ema > was * .955) idle++; else idle = 0; was = 0; if (idle >= 2 && Z.lv >= 2) { idle = 0; lock = t + 45; if (busy > ema * .6) { Z.age = 0; return set(Math.max(0, Z.lv - 2)); } } }
  if (ema > goal) { good = 0; if (busy > ema * .75) if (t < lock && ema < .05 || Z.lv >= S.length - 1) return; if (t - upAt < 14) hold = Math.min(120, hold * 2); was = ema; Z.age = 0; set(Math.min(S.length - (ema > .036 ? 1 : 2), Z.lv + (ema > .055 ? 2 : 1))); }
  else if (ema < goal * .82) { good += raw; if (good > hold) { good = 0; if (Z.lv) { upAt = t; Z.age = 0; set(Z.lv - 1); } else if (Z.cpu && ema < goal * .75) Z.cpu = 0; } } else good = 0; };
/* which chip draws: a laptop may hand the page to the weaker of its two */
Z.name = () => { if (Z.gpu) return Z.gpu; try { const g = G.renderer.getContext(), e = g.getExtension('WEBGL_debug_renderer_info'), s = String(g.getParameter(e ? e.UNMASKED_RENDERER_WEBGL : g.RENDERER)); Z.gpu = (s.match(/(GeForce [\w ]*?\d+\w*(?: Ti| SUPER)?|Radeon[^,(]*|Intel[^,(]*(?:\(\w+\))?[^,(]*|Apple [^,)]*|Adreno[^,)]*|Mali[^,)]*|SwiftShader|Basic Render)/) || [0, s])[1].replace(/\((R|TM)\)/g, '').trim().slice(0, 40); } catch (e) { Z.gpu = '알 수 없음'; } return Z.gpu; };
Z.weak = () => /Intel|SwiftShader|Basic|Radeon(\(TM\))? (Graphics|Vega)/.test(Z.name()) && !/Arc/.test(Z.name());
Z.label = () => `, ${Z.name()}${Z.lv ? `, 해상도 ${S[Z.lv].d * 100 | 0}%` : ''}`;
})();
