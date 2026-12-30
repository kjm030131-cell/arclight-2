// worker.js : the door. No file of the game leaves the server until the visitor is signed in, and an account is only made with a code the owner handed out
import LOGIN from './login.html';
import ADMIN from './admin.html';

const DAY = 86400e3, KEEP = 30 * DAY, ABC = '23456789ABCDEFGHJKMNPQRSTUVWXYZ', enc = new TextEncoder();
const hex = b => [...new Uint8Array(b)].map(v => v.toString(16).padStart(2, '0')).join('');
const sha = async s => hex(await crypto.subtle.digest('SHA-256', enc.encode(s)));
const rnd = n => hex(crypto.getRandomValues(new Uint8Array(n)));
const same = (a, b) => { if (a.length !== b.length) return false; let d = 0; for (let i = 0; i < a.length; i++) d |= a.charCodeAt(i) ^ b.charCodeAt(i); return d === 0; };
const mkCode = () => { let s = ''; while (s.length < 12) for (const v of crypto.getRandomValues(new Uint8Array(16))) if (v < 248 && s.length < 12) s += ABC[v % 31]; return s; };
const tidy = s => String(s || '').toUpperCase().replace(/[^0-9A-Z]/g, '');
const GUARD = { 'X-Content-Type-Options': 'nosniff', 'Referrer-Policy': 'same-origin', 'X-Robots-Tag': 'noindex, nofollow', 'X-Frame-Options': 'DENY', 'Strict-Transport-Security': 'max-age=31536000' };
const json = (o, status = 200, h = {}) => new Response(JSON.stringify(o), { status, headers: { 'Content-Type': 'application/json; charset=utf-8', 'Cache-Control': 'no-store', ...GUARD, ...h } });
const page = html => new Response(html, { headers: { 'Content-Type': 'text/html; charset=utf-8', 'Cache-Control': 'no-store', ...GUARD } });
const go = to => new Response(null, { status: 302, headers: { Location: to, 'Cache-Control': 'no-store' } });
class No extends Error { constructor(status, m) { super(m); this.status = status; } }

let ready = null;
const boot = db => ready ||= db.batch([
  `CREATE TABLE IF NOT EXISTS users(id TEXT PRIMARY KEY, name TEXT NOT NULL, low TEXT NOT NULL UNIQUE, role TEXT NOT NULL, salt TEXT NOT NULL, pass TEXT NOT NULL, off INTEGER NOT NULL DEFAULT 0, made INTEGER NOT NULL, seen INTEGER NOT NULL)`,
  `CREATE TABLE IF NOT EXISTS codes(code TEXT PRIMARY KEY, memo TEXT NOT NULL, kind TEXT NOT NULL, uid TEXT, used INTEGER, off INTEGER NOT NULL DEFAULT 0, made INTEGER NOT NULL)`,
  `CREATE TABLE IF NOT EXISTS sessions(id TEXT PRIMARY KEY, uid TEXT NOT NULL, ends INTEGER NOT NULL)`,
  `CREATE INDEX IF NOT EXISTS sessions_uid ON sessions(uid)`,
  `CREATE TABLE IF NOT EXISTS saves(uid TEXT PRIMARY KEY, data TEXT NOT NULL, at INTEGER NOT NULL)`,
  `CREATE TABLE IF NOT EXISTS tries(k TEXT PRIMARY KEY, n INTEGER NOT NULL, ends INTEGER NOT NULL)`,
].map(q => db.prepare(q))).catch(e => { ready = null; throw e; });

/* wrong guesses are counted per address and per name; the address itself is never stored, only a hash that changes every day */
const slow = async (db, keys, max) => { const t = Date.now(); for (const k of keys) { const r = await db.prepare('SELECT n, ends FROM tries WHERE k=?').bind(k).first(); if (r && r.ends > t && r.n >= max) throw new No(429, '너무 많이 틀렸습니다. 10분 뒤에 다시 시도하세요'); } };
const miss = (db, keys) => { const t = Date.now(); return db.batch([db.prepare('DELETE FROM tries WHERE ends<?').bind(t), ...keys.map(k => db.prepare('INSERT INTO tries(k,n,ends) VALUES(?1,1,?2) ON CONFLICT(k) DO UPDATE SET n=n+1').bind(k, t + 600e3))]); };
const who = (rq, tag) => sha(tag + (rq.headers.get('CF-Connecting-IP') || '') + new Date().toISOString().slice(0, 10)).then(h => tag + h.slice(0, 32));

const COOKIE = 'al_s', cookie = (v, age) => `${COOKIE}=${v}; Path=/; HttpOnly; Secure; SameSite=Lax; Max-Age=${age}`;
const token = rq => (rq.headers.get('Cookie') || '').match(/(?:^|;\s*)al_s=([0-9a-f]{64})(?:;|$)/)?.[1];
const user = async (rq, db) => { const t = token(rq); if (!t) return null; const n = Date.now(), u = await db.prepare('SELECT u.id, u.name, u.role, u.seen FROM sessions s JOIN users u ON u.id=s.uid WHERE s.id=? AND s.ends>? AND u.off=0').bind(await sha(t), n).first(); if (u && n - u.seen > 600e3) await db.prepare('UPDATE users SET seen=? WHERE id=?').bind(n, u.id).run(); return u; };
const enter = async (db, uid) => { const t = rnd(32), n = Date.now(); await db.batch([db.prepare('DELETE FROM sessions WHERE ends<?').bind(n), db.prepare('INSERT INTO sessions VALUES(?,?,?)').bind(await sha(t), uid, n + KEEP), db.prepare('UPDATE users SET seen=? WHERE id=?').bind(n, uid)]); return json({ ok: 1 }, 200, { 'Set-Cookie': cookie(t, KEEP / 1000) }); };

const body = async (rq, max = 4096) => { if (!(rq.headers.get('Content-Type') || '').startsWith('application/json')) throw new No(415, '잘못된 요청입니다'); if (+(rq.headers.get('Content-Length') || 0) > max) throw new No(413, '내용이 너무 큽니다'); const s = await rq.text(); if (s.length > max) throw new No(413, '내용이 너무 큽니다'); try { const o = JSON.parse(s); if (o && typeof o === 'object') return o; } catch (e) {} throw new No(400, '잘못된 요청입니다'); };
/* the browser stretches the password (600,000 rounds) before it is sent, so the server never sees it; what arrives is salted and hashed once more here */
const pass = o => { if (!/^[0-9a-f]{64}$/.test(o.key || '')) throw new No(400, '비밀번호를 다시 입력하세요'); return o.key; };
const nameOf = o => { const n = String(o.name || '').normalize('NFC').trim(); if (!/^[0-9A-Za-z가-힣_]{2,16}$/.test(n)) throw new No(400, '아이디는 한글, 영문, 숫자로 2~16자여야 합니다'); return n; };

const api = {
  async 'POST join'(rq, env) {
    const db = env.DB, o = await body(rq), ip = [await who(rq, 'j')]; await slow(db, ip, 10); const code = tidy(o.code), name = nameOf(o), low = name.toLowerCase(), key = pass(o), salt = rnd(16), hash = await sha(salt + key), t = Date.now(), uid = rnd(12), own = tidy(env.OWNER_CODE);
    const bad = async () => { await miss(db, ip); throw new No(403, '코드가 맞지 않거나 이미 쓴 코드입니다'); }, taken = () => { throw new No(409, '이미 있는 아이디입니다. 다른 아이디를 쓰세요'); }, dup = async () => !!await db.prepare('SELECT 1 FROM users WHERE low=?').bind(low).first();
    if (own.length >= 10 && same(await sha(code), await sha(own))) { if (await db.prepare(`SELECT 1 FROM users WHERE role='owner'`).first()) return bad(); if (await dup()) taken(); const r = await db.prepare(`INSERT INTO users SELECT ?1,?2,?3,'owner',?4,?5,0,?6,?6 WHERE NOT EXISTS(SELECT 1 FROM users WHERE role='owner')`).bind(uid, name, low, salt, hash, t).run(); return r.meta.changes ? enter(db, uid) : bad(); }
    const c = code.length === 12 && await db.prepare('SELECT * FROM codes WHERE code=? AND off=0 AND used IS NULL').bind(code).first(); if (!c) return bad();
    if (c.kind === 'reset') { const u = await db.prepare('SELECT id FROM users WHERE id=? AND low=? AND off=0').bind(c.uid, low).first(); if (!u) return bad(); const r = await db.batch([db.prepare('UPDATE users SET salt=?1, pass=?2 WHERE id=?3 AND EXISTS(SELECT 1 FROM codes WHERE code=?4 AND used IS NULL)').bind(salt, hash, u.id, code), db.prepare('UPDATE codes SET used=? WHERE code=? AND used IS NULL').bind(t, code), db.prepare('DELETE FROM sessions WHERE uid=?').bind(u.id)]); return r[0].meta.changes ? enter(db, u.id) : bad(); }
    if (await dup()) taken(); let r; try { r = await db.batch([db.prepare(`INSERT INTO users SELECT ?1,?2,?3,'tester',?4,?5,0,?6,?6 WHERE EXISTS(SELECT 1 FROM codes WHERE code=?7 AND used IS NULL AND off=0)`).bind(uid, name, low, salt, hash, t, code), db.prepare('UPDATE codes SET uid=?1, used=?2 WHERE code=?3 AND used IS NULL AND EXISTS(SELECT 1 FROM users WHERE id=?1)').bind(uid, t, code)]); } catch (e) { if (await dup()) taken(); throw e; }
    return r[0].meta.changes ? enter(db, uid) : bad();
  },
  async 'POST login'(rq, env) {
    const db = env.DB, o = await body(rq), low = nameOf(o).toLowerCase(), key = pass(o), ip = await who(rq, 'l'), ks = [ip, ip + (await sha(low)).slice(0, 16)]; await slow(db, [ks[0]], 40); await slow(db, [ks[1]], 8);
    const u = await db.prepare('SELECT id, salt, pass, off FROM users WHERE low=?').bind(low).first(), ok = same(await sha((u?.salt || '-') + key), u?.pass || '-'); if (!u || !ok) { await miss(db, ks); throw new No(403, '아이디나 비밀번호가 맞지 않습니다'); } if (u.off) throw new No(403, '사용이 중지된 계정입니다'); return enter(db, u.id);
  },
  async 'POST logout'(rq, env) { const t = token(rq); if (t) await env.DB.prepare('DELETE FROM sessions WHERE id=?').bind(await sha(t)).run(); return json({ ok: 1 }, 200, { 'Set-Cookie': cookie('', 0) }); },
  async 'GET me'(rq, env, u) { const s = await env.DB.prepare('SELECT data, at FROM saves WHERE uid=?').bind(u.id).first(); return json({ id: u.id, name: u.name, role: u.role, save: s ? JSON.parse(s.data) : null, at: s?.at || 0 }); },
  /* a save made on another device since this one last looked is never written over: the browser is told, and takes the newer one */
  async 'POST save'(rq, env, u) { const o = await body(rq, 200000), d = {}; for (const k in o.save || {}) if (/^(im|al)-[a-z0-9]{1,16}$/.test(k) && typeof o.save[k] === 'string') d[k] = o.save[k]; const t = Date.now(), r = await env.DB.prepare('INSERT INTO saves VALUES(?1,?2,?3) ON CONFLICT(uid) DO UPDATE SET data=?2, at=?3 WHERE at=?4').bind(u.id, JSON.stringify(d), t, +o.at || 0).run(); return r.meta.changes ? json({ at: t }) : json({ error: '다른 기기에서 저장한 기록이 더 새것입니다' }, 409); },
  async 'GET admin/list'(rq, env, u) { const db = env.DB, [c, p] = await db.batch([db.prepare('SELECT code, memo, kind, uid, used, off, made FROM codes ORDER BY made DESC LIMIT 500'), db.prepare('SELECT id, name, role, off, made, seen FROM users ORDER BY made DESC LIMIT 500')]); return json({ codes: c.results, users: p.results }); },
  async 'POST admin/code'(rq, env) { const o = await body(rq), n = Math.min(50, Math.max(1, o.n | 0)), memo = String(o.memo || '').slice(0, 40), t = Date.now(), L = Array.from({ length: n }, mkCode); await env.DB.batch(L.map(c => env.DB.prepare(`INSERT INTO codes(code,memo,kind,made) VALUES(?,?,'invite',?)`).bind(c, memo, t))); return json({ codes: L }); },
  async 'POST admin/codeoff'(rq, env) { const o = await body(rq); await env.DB.prepare('UPDATE codes SET off=? WHERE code=? AND used IS NULL').bind(o.off ? 1 : 0, tidy(o.code)).run(); return json({ ok: 1 }); },
  async 'POST admin/useroff'(rq, env) { const o = await body(rq), id = String(o.id); await env.DB.batch([env.DB.prepare(`UPDATE users SET off=? WHERE id=? AND role<>'owner'`).bind(o.off ? 1 : 0, id), env.DB.prepare(`DELETE FROM sessions WHERE uid IN (SELECT id FROM users WHERE id=? AND off=1)`).bind(id)]); return json({ ok: 1 }); },
  async 'POST admin/reset'(rq, env) { const o = await body(rq), v = await env.DB.prepare('SELECT id, name FROM users WHERE id=?').bind(String(o.id)).first(); if (!v) throw new No(404, '없는 사용자입니다'); const c = mkCode(); await env.DB.batch([env.DB.prepare(`UPDATE codes SET off=1 WHERE uid=? AND kind='reset' AND used IS NULL`).bind(v.id), env.DB.prepare(`INSERT INTO codes(code,memo,kind,uid,made) VALUES(?,?,'reset',?,?)`).bind(c, v.name + ' 비밀번호 재설정', v.id, Date.now())]); return json({ codes: [c] }); },
};
const OPEN = new Set(['POST join', 'POST login', 'POST logout']);

export default {
  async fetch(rq, env) {
    const url = new URL(rq.url), p = url.pathname;
    try {
      if (p === '/skin/title.jpg' || p === '/thumb.jpg') return env.ASSETS.fetch(rq);
      if (!env.DB) throw new No(503, '데이터베이스가 연결되지 않았습니다'); await boot(env.DB);
      if (p.startsWith('/api/')) {
        const k = rq.method + ' ' + p.slice(5), f = Object.hasOwn(api, k) && api[k]; if (!f) throw new No(404, '없는 주소입니다');
        if (rq.method !== 'GET' && rq.headers.get('Origin') !== url.origin) throw new No(403, '잘못된 요청입니다');
        if (OPEN.has(k)) return await f(rq, env); const u = await user(rq, env.DB); if (!u) throw new No(401, '로그인이 필요합니다'); if (k.includes(' admin/') && u.role !== 'owner') throw new No(404, '없는 주소입니다'); return await f(rq, env, u);
      }
      if (rq.method !== 'GET' && rq.method !== 'HEAD') throw new No(405, '잘못된 요청입니다');
      const u = await user(rq, env.DB);
      if (p === '/login') return u ? go('/') : page(LOGIN);
      if (!u) return p === '/' || p === '/admin' || p === '/index.html' ? go('/login') : new Response(null, { status: 401, headers: { 'Cache-Control': 'no-store', ...GUARD } });
      if (p === '/admin') return u.role === 'owner' ? page(ADMIN) : go('/');
      // compared after decoding and case folding, so no other spelling of the path reaches the owner's bundle
      let q = p; try { q = decodeURIComponent(p); } catch (e) {} if (/game-owner/i.test(q)) return new Response(null, { status: 404 });
      const to = p === '/js/game.js' && u.role === 'owner' ? new Request(new URL('/js/game-owner.js', url), rq) : rq, a = await env.ASSETS.fetch(to), r = new Response(a.body, a); r.headers.set('Cache-Control', 'private, no-cache'); r.headers.set('Vary', 'Cookie'); for (const h in GUARD) r.headers.set(h, GUARD[h]); return r;
    } catch (e) {
      if (e instanceof No) return p.startsWith('/api/') ? json({ error: e.message }, e.status) : new Response(e.message, { status: e.status, headers: { 'Content-Type': 'text/plain; charset=utf-8' } });
      console.error(e.stack || String(e)); return p.startsWith('/api/') ? json({ error: '서버에 문제가 생겼습니다. 잠시 뒤 다시 시도하세요' }, 500) : new Response('서버에 문제가 생겼습니다', { status: 500, headers: { 'Content-Type': 'text/plain; charset=utf-8' } });
    }
  },
};
