// content-triage collect-x.js, build 2026-11-27.1. Needs common.js.
// Reads X profiles and the Bookmarks list with page loads and wheel scrolls.
// Read-only. No JSON endpoints (dropped by AB on 2026-11-22, ADR 0010).
// Start: await CT.xCollect({profiles:[{h,cursor}], bookmarks:{seen:[ids], max:50}|null, maxPosts:20})
// Continue after CONTINUE: await CT.xCollect()
// Output: src|id|handle|iso|flags|text   src|CURSOR|id   src|FAIL|reason   src|CHECK|reason
// flags: P pinned, R repost, T thread candidate, Q quote, A no post text (an X Article or media only: read the post page)
// Bookmarks: links follow as L:<url>. Tested on 2026-11-22: one profile 3 to 4 s, Bookmarks 3.5 s.
CT.xRead = async function (full) {
  return await CT.tab.page.evaluate((full) => {
    const rows = [];
    for (const a of document.querySelectorAll('article')) {
      const t = a.querySelector('a[href*="/status/"] time'); if (!t) continue;
      const href = t.closest('a').getAttribute('href'); const m = href.match(/^\/([^/]+)\/status\/(\d+)/); if (!m) continue;
      const sc = (a.querySelector('[data-testid="socialContext"]') || {}).textContent || '';
      const tt = a.querySelector('[data-testid="tweetText"]');
      let text = tt ? tt.innerText : '';
      const links = [];
      for (const l of a.querySelectorAll('a[href]')) {  // build 2026-11-22.2: each link that leaves x.com
        const u = l.href || '';
        if (!/^https?:/.test(u) || /^https?:\/\/(www\.)?(x|twitter)\.com\//.test(u)) continue;
        if (!links.some(x => x.startsWith(u + ' '))) links.push(u + ' ' + (l.textContent || '').slice(0, 60));
      }
      let f = '';
      if (/Pinned/i.test(sc)) f += 'P';
      if (/reposted/i.test(sc)) f += 'R';
      if (/Show this thread/i.test(a.innerText)) f += 'T';
      if (a.querySelectorAll('time').length > 1) f += 'Q';
      if (!tt) f += 'A';
      rows.push({ id: m[2], h: m[1], iso: t.getAttribute('datetime'), f, text: text.slice(0, full ? 1000 : 150), links: full ? links.slice(0, 4) : [] });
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
  });
};
