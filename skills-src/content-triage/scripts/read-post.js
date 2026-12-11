// content-triage read-post.js, build 2026-12-11.1. Needs common.js.
// Reads X post pages (a Thread: the author's own chain) and single web links.
// Start: await CT.readPosts([{id, h}], maxChars)   continue: await CT.readPosts()
// Start: await CT.readLinks([{key, url}], maxWords, withRefs) continue: await CT.readLinks()
// withRefs = true (only for an item that gets a Learn or Skill Proposal): also list the links of the page,
// one level, for the reference check (reading.md, "References of an item").
// Output per post: POST|id|handle|parts|flags|links  then  TEXT|id|<text>  then  QUOTE|id|qhandle|qid|<quoted text> (context only)   (links: `https://t.co/x <shown text or card title> ; ...`; open a t.co link to read the target)
// Output per link: LINK|key|words|status  then  TEXT|key|<text>  then (withRefs) REF|key|url|anchor|context
CT.readPosts = async function (list, maxChars) {
  CT.usage.scripts++;
  if (list) CT.postMax = maxChars || 6000;
  const C = CT.clean;
  await CT.loop('postState', list && list.map(p => ({ key: 'x:' + p.id, ...p })), async (p) => {
    await CT.go(`https://x.com/${p.h}/status/${p.id}`, 'article', 15000);
    // A link card draws late (1 to 2 s after the post text), and a hidden pane does not draw it at all (builds
    // 2026-11-22.2 and 2026-11-26.1). Take one small screenshot, then wait at most 2.5 s for a t.co or card link.
    await CT.shot();
    try { await CT.tab.page.waitForFunction(() => !!document.querySelector('article a[href^="https://t.co/"]'), null, { timeout: 2500 }); } catch (e) {}
    const r = await CT.tab.page.evaluate((p) => {
      // Build 2026-12-11.1 (X layout of 2026-12-10): no data-testid. The author is the first profile link
      // `a[href="/<handle>"]` of the article. A quoted post is an `article` inside the article: context only.
      const strip = s => String(s || '').replace(/window\.__xClientTextFormatters[\s\S]*?\}\);?/g, ' ');
      const top = [...document.querySelectorAll('article')].filter(a => !(a.parentElement && a.parentElement.closest('article')));
      const mine = a => e => e.closest('article') === a;
      const by = a => { const l = [...a.querySelectorAll('a[href]')].filter(mine(a)).map(l => l.getAttribute('href')).find(h => /^\/\w+$/.test(h)); return l ? l.slice(1).toLowerCase() : ''; };
      const textOf = a => { const d = [...a.querySelectorAll('div[dir][lang]')].find(mine(a)); return d ? strip(d.innerText) : ''; };
      const linksOf = (a, links) => {
        for (const l of a.querySelectorAll('a[href]')) {
          const u = l.href || '';
          if (!/^https?:/.test(u) || /^https?:\/\/(www\.)?(x|twitter)\.com\//.test(u)) continue;
          const x = (l.innerText || '').replace(/\s+/g, ' ').trim().slice(0, 90);
          const k = links.find(k => k[0] === u);
          if (!k) links.push([u, x]); else if (x.length > k[1].length) k[1] = x;
        }
      };
      const h = p.h.toLowerCase();
      // The main post: the top article with a link to /status/<id> (on the post page these are /history or /analytics),
      // else the first top article of the author.
      let i = top.findIndex(a => [...a.querySelectorAll('a[href*="/status/' + p.id + '"]')].some(mine(a)));
      if (i < 0) i = top.findIndex(a => by(a) === h);
      if (i < 0) return null;
      const parts = [], links = [], quotes = [];
      for (; i < top.length && by(top[i]) === h; i++) {
        const a = top[i];
        parts.push(textOf(a));
        linksOf(a, links);
        const q = a.querySelector('article');
        if (q) {
          const qs = [...q.querySelectorAll('a[href*="/status/"]')].map(l => (l.getAttribute('href') || '').match(/^\/([^/]+)\/status\/(\d+)/)).find(Boolean);
          quotes.push({ id: qs ? qs[2] : '', h: qs ? qs[1] : by(q), text: textOf(q) || strip(q.innerText) });
        }
      }
      let flags = quotes.length ? 'Q' : '';
      if (!parts[0]) { flags += 'A'; const m = document.querySelector('main'); parts[0] = strip(m ? m.innerText : top[0].innerText); }
      return { parts, links: links.slice(0, 6), flags, quotes };
    }, p);
    if (!r) return [`x:${p.id}|FAIL|main post not found`];
    const text = C(r.parts.join(' // ')).slice(0, CT.postMax);
    return [`POST|${p.id}|${p.h}|${r.parts.length}|${r.flags}|${r.links.map(k => k[0] + ' ' + CT.clean(k[1])).join(' ; ')}`, `TEXT|${p.id}|${text}`,
      ...r.quotes.map(q => `QUOTE|${p.id}|${q.h}|${q.id}|${C(q.text).slice(0, 1500)}`)];
  });
};
CT.readLinks = async function (list, maxWords, withRefs) {
  CT.usage.scripts++;
  if (list) { CT.linkMax = maxWords || 5000; CT.linkRefs = !!withRefs; }
  await CT.loop('linkState', list, async (l) => {
    await CT.go(l.url);
    // Build 2026-12-11.1: some pages (claude.dev) draw their text late and have no article or main element.
    try { await CT.tab.page.waitForFunction(() => (document.body.innerText || '').length > 400, null, { timeout: 6000 }); } catch (e) { await CT.shot(); }
    const r = await CT.tab.page.evaluate((withRefs) => {
      const words = e => ((e && e.innerText) || '').split(/\s+/).length;
      let el = document.querySelector('article') || document.querySelector('main');
      if (!el || words(el) < 150) el = document.body;
      const t = (el.innerText || '').slice(0, 60000);
      const wall = /subscribe to (continue|read)|sign in to (continue|read)|create a free account/i.test(t.slice(0, 3000));
      const refs = [];
      if (withRefs) {
        const seen = new Set([location.href.split('#')[0]]);
        const skip = /\/(share|intent|sharer|subscribe|signup|sign-up|login|privacy|terms|cookie)\b|^mailto:|facebook\.com\/sharer|linkedin\.com\/(share|sharing)|reddit\.com\/submit/i;
        for (const a of el.querySelectorAll('a[href^="http"]')) {
          const u = a.href.split('#')[0].replace(/[?&](utm_[a-z]+|ref|ref_src|s|si)=[^&]*/g, '').replace(/[?&]$/, '');
          if (seen.has(u) || skip.test(u)) continue;
          seen.add(u);
          const p = a.closest('p, li, blockquote, td') || a.parentElement;
          refs.push([u, (a.innerText || '').trim().slice(0, 50), (p ? p.innerText : '').trim().slice(0, 160)]);
          if (refs.length >= 14) break;
        }
      }
      return { t, wall, refs };
    }, CT.linkRefs);
    const words = CT.clean(r.t).split(' ');
    return [`LINK|${l.key}|${words.length}|${r.wall ? 'wall' : 'ok'}`, `TEXT|${l.key}|${words.slice(0, CT.linkMax).join(' ')}`,
      ...r.refs.map(x => `REF|${l.key}|${x[0]}|${CT.clean(x[1])}|${CT.clean(x[2])}`)];
  });
};
