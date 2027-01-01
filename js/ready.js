// ready.js : nothing waits for a shader. The graphics driver prepares a new surface on threads of its own; until it says "done" the piece that wears it is passed over,
// for a picture or a few, where the whole game used to stand still. Behind the loading screen the same is used to have everything prepared at once and wait for all of it
(() => {
const G = window.G, Z = G.ready = { on: true, skip: 0, asked: 0 }, seen = new WeakMap(), due = new Set(); let can = null, busy = false, now = null, cam = null, deep = 0;
Z.open = R => { can ??= !!R.extensions.get('KHR_parallel_shader_compile'); Z.skip = 0; };
/* which set is being drawn, and by which camera: the world, the cabin or the hangar. Pictures drawn inside a picture, and everything else, are waited for as ever */
Z.hook = R => { const f = R.render; R.render = function (s, c) { const a = now, b = cam; now = s === G.scene || s === G.cockpit?.scene || s === G.hangar?.scene ? s : null; cam = c; deep++; try { f.call(R, s, c); } finally { now = a; cam = b; deep--; } }; };
/* asked before every piece that is drawn: true = not yet, leave it out of this picture */
Z.wait = (R, s, m, o) => {
  if (!can || !Z.on || busy || !now || deep > 1 || s !== null && s !== now || !m || m.userData.now) return false; const a = o.geometry?.attributes, k = (s === null ? 3 : m.side) | (o.isInstancedMesh ? o.instanceColor ? 12 : 4 : 0) | (o.isSkinnedMesh ? 16 : 0) | (a?.color?.itemSize === 4 ? 32 : 0) | (a?.tangent ? 64 : 0); /* everything about a piece that changes the shader of what it wears */
  let L = seen.get(m); if (!L) seen.set(m, L = []); let r = L[k]; if (r && r.ok && r.v !== m.version && !m.transparent) r = null; /* changed since: asked anew */ if (r) { if (r.ok) return false; } else { /* a stand-in for the piece that wears just this surface: its shader is ordered, not waited for */
    r = L[k] = { ok: false, p: null, v: m.version }; const q = Object.create(o, { material: { value: m } }), one = { traverse: f => f(q), traverseVisible() {} }; busy = true;
    try { const far = R.properties.get(m); R.compile(one, cam, now); r.p = far.currentProgram; Z.asked++; if (r.p && !r.p.isReady()) due.add(r.p); } catch (e) { console.warn('ready', e); } busy = false; if (!r.p) { r.ok = true; return false; } }
  if (r.p.isReady()) { due.delete(r.p); r.ok = true; r.p = null; return false; } Z.skip++; return true; };
/* behind the loading screen: one picture orders everything that is in sight, the next one is drawn when all of it has come. Two or three do */
Z.all = async (draw, say, ms = 90000) => { const t0 = performance.now(), nap = k => new Promise(r => setTimeout(r, k)), late = () => performance.now() - t0 > ms; let all = 0; Z.hold = true; try { for (;;) { draw(); if (!Z.skip || late()) break; all = Math.max(all, due.size); while (due.size && !late()) { for (const p of due) if (p.isReady()) due.delete(p); say?.(1 - due.size / all); await nap(40); } await nap(0); } } finally { Z.hold = false; } due.clear(); return performance.now() - t0; };
})();
