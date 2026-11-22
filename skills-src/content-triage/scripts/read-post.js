// content-triage read-post.js, build 2026-11-22.1. Needs common.js.
// Reads X post pages (a Thread: the author's own chain) and single web links.
// Start: await CT.readPosts([{id, h}], maxChars)   continue: await CT.readPosts()
// Start: await CT.readLinks([{key, url}], maxWords) continue: await CT.readLinks()
// Output per post: POST|id|handle|parts|flags|links  then  TEXT|id|<text>
// Output per link: LINK|key|words|status  then  TEXT|key|<text>
CT.readPosts = async function (list, maxChars) {
  CT.usage.scripts++;
  if (list) CT.postMax = maxChars || 6000;
  const C = CT.clean;
  await CT.loop('postState', list && list.map(p => ({ key: 'x:' + p.id, ...p })), async (p) => {
    await CT.go(`https://x.com/${p.h}/status/${p.id}`, 'article', 15000);
    const r = await CT.tab.page.evaluate((p) => {
      const arts = [...document.querySelectorAll('article')];
      const by = a => { const u = a.querySelector('[data-testid="User-Name"]'); return u ? u.innerText : ''; };
      let i = arts.findIndex(a => by(a).toLowerCase().includes('@' + p.h.toLowerCase()));
      if (i < 0) return null;
      const parts = [], links = [];
      for (; i < arts.length && by(arts[i]).toLowerCase().includes('@' + p.h.toLowerCase()); i++) {
        const a = arts[i]; const tt = a.querySelector('[data-testid="tweetText"]');
        parts.push(tt ? tt.innerText : '');
        for (const l of a.querySelectorAll('a[href^="https://t.co/"], [data-testid="card.wrapper"] a[href]')) {
          const u = l.getAttribute('href'); if (u && !links.includes(u)) links.push(u);
        }
      }
      let flags = '';
      if (!parts[0]) { flags += 'A'; const m = document.querySelector('main'); parts[0] = m ? m.innerText : ''; }
      return { parts, links: links.slice(0, 4), flags };
    }, p);
    if (!r) return [`x:${p.id}|FAIL|main post not found`];
    const text = C(r.parts.join(' // ')).slice(0, CT.postMax);
    return [`POST|${p.id}|${p.h}|${r.parts.length}|${r.flags}|${r.links.join(' ')}`, `TEXT|${p.id}|${text}`];
  });
};
CT.readLinks = async function (list, maxWords) {
  CT.usage.scripts++;
  if (list) CT.linkMax = maxWords || 5000;
  await CT.loop('linkState', list, async (l) => {
    await CT.go(l.url);
    const r = await CT.tab.page.evaluate(() => {
      const el = document.querySelector('article') || document.querySelector('main') || document.body;
      const t = (el.innerText || '').slice(0, 60000);
      const wall = /subscribe to (continue|read)|sign in to (continue|read)|create a free account/i.test(t.slice(0, 3000));
      return { t, wall };
    });
    const words = CT.clean(r.t).split(' ');
    return [`LINK|${l.key}|${words.length}|${r.wall ? 'wall' : 'ok'}`, `TEXT|${l.key}|${words.slice(0, CT.linkMax).join(' ')}`];
  });
};
