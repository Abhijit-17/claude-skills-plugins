// content-triage collect-x.js, build 2026-12-11.1. Needs common.js.
// Reads X profiles and the Bookmarks list with page loads and wheel scrolls.
// Read-only. No JSON endpoints (dropped by AB on 2026-11-22, ADR 0010).
// Start: await CT.xCollect({profiles:[{h,cursor}], bookmarks:{seen:[ids], max:50}|null, maxPosts:20})
// Continue after CONTINUE: await CT.xCollect()
// Output: src|id|handle|iso|flags|text   src|CURSOR|id   src|FAIL|reason   src|CHECK|reason   x|FAIL|ALL_ZERO: ...
// iso: the time from the post ID, (id >> 22) + 1288834974657 ms (build 2026-12-11.1; the page has no time element now).
// flags: P pinned, R repost, T thread candidate, Q quote, A no post text (an X Article or media only: read the post page)
// Bookmarks: links follow as L:<url>. Tested on 2026-11-22: one profile 3 to 4 s, Bookmarks 3.5 s.
// Build 2026-12-11.1: X changed its web layout (found 2026-12-10): no `time` element and no `data-testid`.
// A quoted post is an `article` inside the main `article`. The main post ID is the first status link of the
// article itself (not in the quoted article, not in the link that wraps it). The time comes from the post ID.
CT.xRead = async function (full) {
  return await CT.tab.page.evaluate((full) => {
    const rows = [];
    const strip = s => String(s || '').replace(/window\.__xClientTextFormatters[\s\S]*?\}\);?/g, ' ');
    for (const a of document.querySelectorAll('article')) {
      if (a.parentElement && a.parentElement.closest('article')) continue;  // a quoted post: context only
      const own = e => e.closest('article') === a && !e.querySelector('article');
      const l0 = [...a.querySelectorAll('a[href*="/status/"]')].find(l => own(l) && /^\/[^/]+\/status\/\d+$/.test(l.getAttribute('href')));
      if (!l0) continue;
      const m = l0.getAttribute('href').match(/^\/([^/]+)\/status\/(\d+)$/);
      const tt = [...a.querySelectorAll('div[dir][lang]')].find(e => e.closest('article') === a);
      const raw = strip(a.innerText);
      const head = raw.slice(0, 80);
      if (/(^|\n)Ad(\n|$)/.test(raw.slice(0, 200))) continue;  // a paid post
      let f = '';
      if (/^\s*Pinned/.test(head)) f += 'P';
      if (/^[^\n@]{0,50}\s?reposted/.test(head)) f += 'R';
      if (/Show (this )?thread/i.test(raw)) f += 'T';
      if (a.querySelector('article')) f += 'Q';
      if (!tt) f += 'A';
      const text = tt ? strip(tt.innerText) : raw.replace(/^[\s\S]*?@\w+\s*(·\s*)?(\d+[smhd]|[A-Z][a-z]{2} \d+(, \d{4})?)\s*/, '');
      const links = [];
      for (const l of a.querySelectorAll('a[href]')) {  // each link that leaves x.com (quoted post included)
        const u = l.href || '';
        if (!/^https?:/.test(u) || /^https?:\/\/(www\.)?(x|twitter)\.com\//.test(u)) continue;
        if (!links.some(x => x.startsWith(u + ' '))) links.push(u + ' ' + (l.textContent || '').slice(0, 60));
      }
      const iso = new Date(Number((BigInt(m[2]) >> 22n) + 1288834974657n)).toISOString();
      rows.push({ id: m[2], h: m[1], iso, f, text: text.slice(0, full ? 1000 : 150), links: full ? links.slice(0, 4) : [] });
    }
    return rows;
  }, full);
};
CT.xOne = async function (src, url, stopFn, max, full) {
  if (url) await CT.go(url, 'article', 15000).catch(async () => { await CT.go(url, 'article', 15000); });
  const vp = (await CT.tab.page.viewportSize()) || { width: 800, height: 900 };
  const got = new Map(); let idle = 0, stop = false;
  for (let step = 0; step < 40 && idle < 3 && !stop; step++) {
    const before = got.size;
    for (const r of await CT.xRead(full)) {
      if (got.has(r.id)) continue;
      got.set(r.id, r);
      if (stopFn(r)) { stop = true; }
    }
    if (max && [...got.values()].filter(r => !/[PR]/.test(r.f)).length >= max) stop = true;
    idle = got.size === before ? idle + 1 : 0;
    if (!stop) { await CT.scrollDown(vp, step === 0); await CT.tab.page.waitForTimeout(700); }
  }
  return [...got.values()];
};
CT.xCollect = async function (job) {
  CT.usage.scripts++;
  let list = null;
  if (job) {
    CT.xJob = job; list = (job.profiles || []).map(p => ({ key: '@' + p.h, ...p }));
    if (job.bookmarks) list.push({ key: 'bookmarks', bm: job.bookmarks });
  }
  const C = CT.clean, J = CT.xJob;
  if (job) J.own = {};
  await CT.loop('xState', list, async (it) => {
    const out = [];
    if (it.bm) {
      await CT.go('https://x.com/i/history', 'article', 20000);
      const tab = CT.tab.page.getByRole('tab', { name: 'Bookmarks' });
      if ((await tab.count()) && (await tab.getAttribute('aria-selected')) !== 'true') { await tab.click(); await CT.waitDraw('article', 10000); }
      const seen = new Set(it.bm.seen || []);
      const rows = await CT.xOne('bookmarks', null, r => seen.has(r.id), it.bm.max || 0, true);
      for (const r of rows) {
        if (seen.has(r.id) || (it.bm.max && out.length >= it.bm.max)) break;
        out.push(['bookmarks', r.id, r.h, r.iso, r.f, C(r.text)].join('|') + (r.links.length ? '|L:' + r.links.map(C).join(' ; ') : ''));
      }
      return out;
    }
    const own = r => r.h.toLowerCase() === it.h.toLowerCase() && !/[PR]/.test(r.f);
    const curN = it.cursor ? BigInt(it.cursor) : null;
    const rows = await CT.xOne(it.key, 'https://x.com/' + it.h, r => curN !== null && own(r) && BigInt(r.id) <= curN, J.maxPosts || 20, false);
    const mine = rows.filter(own).sort((a, b) => (BigInt(b.id) > BigInt(a.id) ? 1 : -1));
    J.own[it.key] = mine.length;
    if (mine[0]) out.push(`${it.key}|CURSOR|${mine[0].id}`);
    // Build 2026-11-22.2: a profile with no new post is not a failure. But when the page showed
    // fewer than 3 posts of the profile, the read may be incomplete: say so (CHECK line).
    if (curN !== null && !mine.some(r => BigInt(r.id) > curN) && mine.length < 3) out.push(`${it.key}|CHECK|only ${mine.length} own posts on the page`);
    const fresh = mine.filter(r => curN === null || BigInt(r.id) > curN).slice(0, J.maxPosts || 20);
    // Thread candidates: the next older own post is less than 15 min older and looks like a continuation.
    for (let i = 0; i < fresh.length; i++) {
      const o = fresh[i + 1];
      if (o && (Date.parse(fresh[i].iso) - Date.parse(o.iso)) < 900000 && /^\s*(\d+[\/.)]|↓|cont)/i.test(fresh[i].text)) fresh[i].f += 'T';
      out.push([it.key, fresh[i].id, fresh[i].h, fresh[i].iso, fresh[i].f, C(fresh[i].text)].join('|'));
    }
    return out;
  }, 22000, (out) => {
    // Build 2026-12-11.1: 0 own posts on ALL profiles means that the read failed (a layout change, a sign-out),
    // not that no profile posted. Then each profile gets a FAIL line and no CURSOR line, and the run is a failure
    // (run.md Step 4: no Cursor moves, no Shutdown Request).
    const keys = Object.keys(J.own || {});
    if (keys.length < 2 || keys.some(k => J.own[k] > 0)) return out;
    const bad = new Set(keys);
    return ['x|FAIL|ALL_ZERO: 0 own posts on all ' + keys.length + ' profiles. The X page layout or the sign-in changed: check the selectors'].concat(
      out.filter(l => !bad.has(l.split('|')[0])),
      keys.map(k => k + '|FAIL|0 own posts (ALL_ZERO)'));
  });
};
