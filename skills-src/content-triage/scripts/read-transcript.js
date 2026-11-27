// content-triage read-transcript.js, build 2026-11-27.1. Needs common.js.
// Opens each video, opens the description, then "Show transcript" (two steps:
// YouTube adds the button only after the description opens). The page cuts the
// parts, so only the parts pass through the model.
// Start: await CT.transcripts([ids], partWords, full)  continue: await CT.transcripts()
// full = 'count' (build 2026-11-22.2): only the VID line with the word count. Use it to see the
// token cost before a full read (about 1.35 tokens for each word).
// Output: VID|id|words|flags|title   DESC|id|<600 chars>   LINKS|id|<links of the description, up to 8>   T|id|<start> ... <middle> ... <end>
// flags: no_transcript, part_read. Tested on 2026-11-22: one video (69 min) in 5.7 s, one call.
CT.transcripts = async function (ids, partWords, full) {
  CT.usage.scripts++;
  if (ids) { CT.trWords = partWords || 500; CT.trFull = full === 'count' ? 'count' : !!full; }
  const C = CT.clean;
  await CT.loop('trState', ids && ids.map(id => ({ key: 'yt:' + id, id })), async (v) => {
    await CT.go('https://www.youtube.com/watch?v=' + v.id, 'ytd-text-inline-expander #expand', 18000);
    const pg = CT.tab.page;
    await pg.evaluate(() => { const vd = document.querySelector('video'); if (vd) vd.pause(); document.querySelector('ytd-text-inline-expander #expand').click(); });
    let has = true;
    try {
      await CT.waitDraw('ytd-video-description-transcript-section-renderer button', 6000);
      await pg.evaluate(() => document.querySelector('ytd-video-description-transcript-section-renderer button').click());
      await CT.waitDraw('transcript-segment-view-model, ytd-transcript-segment-renderer', 10000);
    } catch (e) { has = false; }
    const r = await pg.evaluate(({ n, full }) => {
      const title = (document.querySelector('h1 yt-formatted-string') || {}).textContent || document.title;
      const desc = ((document.querySelector('#description-inline-expander') || {}).innerText || '').slice(0, 600);
      const links = [];
      for (const a of document.querySelectorAll('#description-inline-expander a[href]')) {
        let u = a.href;
        try { const x = new URL(u); if (x.pathname === '/redirect' && x.searchParams.get('q')) u = x.searchParams.get('q'); } catch (e) {}
        if (!/^https?:/.test(u) || /^https?:\/\/(www\.)?youtube\.com\/(hashtag|results|@|channel|c\/|user\/)/.test(u) || /[?&]t=\d+s?$/.test(u)) continue;
        u = u.replace(/[?&](utm_[a-z]+|si|feature)=[^&]*/g, '').replace(/[?&]$/, '');
        if (!links.includes(u)) links.push(u);
        if (links.length >= 8) break;
      }
      let segs = [...document.querySelectorAll('transcript-segment-view-model')].map(s => s.innerText);
      if (!segs.length) segs = [...document.querySelectorAll('ytd-transcript-segment-renderer .segment-text')].map(s => s.innerText);
      const words = segs.join(' ')
        .replace(/\b\d+:\d+(:\d+)?\b/g, ' ')
        .replace(/\b\d*\s*(hours?|minutes?|seconds?),?\s*/gi, ' ')
        .split(/\s+/).filter(Boolean);
      let t;
      if (full === 'count') t = '';
      else if (full || words.length <= 3 * n) t = words.join(' ');
      else { const m = Math.floor(words.length / 2 - n / 2); t = words.slice(0, n).join(' ') + ' [...] ' + words.slice(m, m + n).join(' ') + ' [...] ' + words.slice(-n).join(' '); }
      return { title, desc, links, count: words.length, t };
    }, { n: CT.trWords, full: CT.trFull });
    const f = [];
    if (!has || !r.count) f.push('no_transcript');
    else if (!CT.trFull && r.count > 3 * CT.trWords) f.push('part_read');
    if (CT.trFull === 'count') return [`VID|${v.id}|${r.count}|${f.join(',')}|${C(r.title).slice(0, 110)}`];
    return [`VID|${v.id}|${r.count}|${f.join(',')}|${C(r.title).slice(0, 110)}`, `DESC|${v.id}|${C(r.desc)}`, `LINKS|${v.id}|${r.links.join(' ')}`, `T|${v.id}|${C(r.t)}`];
  });
};
