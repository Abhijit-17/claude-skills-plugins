// content-triage read-post.js, build 2026-11-27.1. Needs common.js.
// Reads X post pages (a Thread: the author's own chain) and single web links.
// Start: await CT.readPosts([{id, h}], maxChars)   continue: await CT.readPosts()
// Start: await CT.readLinks([{key, url}], maxWords, withRefs) continue: await CT.readLinks()
// withRefs = true (only for an item that gets a Learn or Skill Proposal): also list the links of the page,
// one level, for the reference check (reading.md, "References of an item").
// Output per post: POST|id|handle|parts|flags|links  then  TEXT|id|<text>   (links: `https://t.co/x <shown text or card title> ; ...`; open a t.co link to read the target)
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
    try { await CT.tab.page.waitForFunction(() => !!document.querySelector('article a[href^="https://t.co/"], article [data-testid="card.wrapper"] a[href]'), null, { timeout: 2500 }); } catch (e) {}
    const r = await CT.tab.page.evaluate((p) => {
      const arts = [...document.querySelectorAll('article')];
      const by = a => { const u = a.querySelector('[data-testid="User-Name"]'); return u ? u.innerText : ''; };
      let i = arts.findIndex(a => by(a).toLowerCase().includes('@' + p.h.toLowerCase()));
      if (i < 0) return null;
      const parts = [], links = [];
      for (; i < arts.length && by(arts[i]).toLowerCase().includes('@' + p.h.toLowerCase()); i++) {
        const a = arts[i]; const tt = a.querySelector('[data-testid="tweetText"]');
        parts.push(tt ? tt.innerText : '');
        // Take each link that leaves x.com (build 2026-11-22.2: X shows link cards in more than one form) and each link of
        // a card. Keep the shown text or the card title (build 2026-11-26.1: the reference check uses it).
        for (const l of a.querySelectorAll('a[href]')) {
          const u = l.href || '';
          if (!/^https?:/.test(u)) continue;
          if (/^https?:\/\/(www\.)?(x|twitter)\.com\//.test(u) && !l.closest('[data-testid="card.wrapper"]')) continue;
          const x = (l.innerText || '').replace(/\s+/g, ' ').trim().slice(0, 90);
          const k = links.find(k => k[0] === u);
          if (!k) links.push([u, x]); else if (x.length > k[1].length) k[1] = x;
        }
      }
      let flags = '';
      if (!parts[0]) { flags += 'A'; const m = document.querySelector('main'); parts[0] = m ? m.innerText : ''; }
      return { parts, links: links.slice(0, 6), flags };
    }, p);
    if (!r) return [`x:${p.id}|FAIL|main post not found`];
    const text = C(r.parts.join(' // ')).slice(0, CT.postMax);
    return [`POST|${p.id}|${p.h}|${r.parts.length}|${r.flags}|${r.links.map(k => k[0] + ' ' + CT.clean(k[1])).join(' ; ')}`, `TEXT|${p.id}|${text}`];
  });
};
CT.readLinks = async function (list, maxWords, withRefs) {
  CT.usage.scripts++;
  if (list) { CT.linkMax = maxWords || 5000; CT.linkRefs = !!withRefs; }
  await CT.loop('linkState', list, async (l) => {
    await CT.go(l.url);
    const r = await CT.tab.page.evaluate((withRefs) => {
      const el = document.querySelector('article') || document.querySelector('main') || document.body;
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
