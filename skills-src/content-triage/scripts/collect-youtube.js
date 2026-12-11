// content-triage collect-youtube.js, build 2026-12-11.2. Needs common.js.
// One script reads all YouTube lists with same-origin GET fetch (the sign-in
// is sent, so Watch later works). It returns only the new videos.
// Input: {lists:{name:url}, cursors:{name:id|null}, seen:[ids], firstMax:10}
// Output lines: name|id|length|age|title   name|CURSOR|id   name|NO_DATA
CT.ytCollect = async function (input) {
  CT.usage.scripts++;
  if (!/youtube\.com/.test(await CT.url()))  // build 2026-12-11.1: a blank tab has no url
    await CT.go('https://www.youtube.com/robots.txt');
  const out = await CT.tab.page.evaluate(async (inp) => {
    const seen = new Set(inp.seen || []);
    const txt = t => t ? (t.simpleText || (t.runs || []).map(r => r.text).join('')) : '';
    const secs = s => s.split(':').reduce((a, b) => a * 60 + (+b || 0), 0);
    const clean = s => String(s || '').replace(/[\r\n\t|]+/g, ' ').trim();
    const res = [];
    await Promise.all(Object.entries(inp.lists).map(async ([name, url]) => {
      let h = '';
      try { h = await (await fetch(url, { credentials: 'include' })).text(); } catch (e) {}
      const m = h.match(/var ytInitialData = (\{.*?\});<\/script>/s);
      if (!m) { res.push(name + '|NO_DATA'); return; }
      const rows = [], ids = new Set();
      (function walk(o) {
        if (!o || typeof o !== 'object') return;
        const v = o.videoRenderer || o.playlistVideoRenderer;
        if (v && v.videoId && !ids.has(v.videoId)) {
          ids.add(v.videoId);
          const badges = JSON.stringify(v.badges || '') + JSON.stringify(v.thumbnailOverlays || '');
          rows.push({ id: v.videoId, len: txt(v.lengthText), age: txt(v.publishedTimeText) || txt((v.videoInfo || {})), title: txt(v.title), live: /LIVE|UPCOMING/.test(badges) });
        } else if (o.lockupViewModel && o.lockupViewModel.contentType === 'LOCKUP_CONTENT_TYPE_VIDEO' && !ids.has(o.lockupViewModel.contentId)) {
          const l = o.lockupViewModel; ids.add(l.contentId);
          const s = JSON.stringify(l);  // new layout (checked 2026-11-22): length and age are in badge and metadata text
          rows.push({ id: l.contentId, len: (s.match(/"text":"(\d+:\d\d(?::\d\d)?)"/) || [])[1] || '',
            age: (s.match(/"content":"([^"]*ago)"/) || [])[1] || '', title: l.metadata?.lockupMetadataViewModel?.title?.content || '',
            live: /"text":"(LIVE|Upcoming|Premieres?)/i.test(s) });
        }
        for (const k in o) walk(o[k]);
      })(JSON.parse(m[1]));
      if (!rows.length) { res.push(name + '|NO_DATA'); return; }
      const isInbox = !(name in (inp.cursors || {}));
      const cur = (inp.cursors || {})[name];
      if (!isInbox && rows[0]) res.push(`${name}|CURSOR|${rows[0].id}`);
      let n = 0;
      for (const r of rows) {
        if (!isInbox && (r.id === cur || seen.has(r.id))) break;
        if (isInbox && seen.has(r.id)) continue;
        if (r.live) continue;
        if (r.len && secs(r.len) < 60) continue;
        if (!isInbox && !cur && n >= (inp.firstMax || 10)) break;
        res.push([name, r.id, r.len, clean(r.age), clean(r.title).slice(0, 110)].join('|')); n++;
      }
    }));
    return res;
  }, input);
  CT.usage.fetches += Object.keys(input.lists).length;
  console.log(out.join('\n'));
};
