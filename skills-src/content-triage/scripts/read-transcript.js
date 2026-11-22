// content-triage read-transcript.js, build 2026-11-22.1. Needs common.js.
// Opens each video, opens the description, then "Show transcript" (two steps:
// YouTube adds the button only after the description opens). The page cuts the
// parts, so only the parts pass through the model.
// Start: await CT.transcripts([ids], partWords, full)  continue: await CT.transcripts()
// Output: VID|id|words|flags|title   DESC|id|<600 chars>   T|id|<start> ... <middle> ... <end>
// flags: no_transcript, part_read. Tested on 2026-11-22: one video (69 min) in 5.7 s, one call.
CT.transcripts = async function (ids, partWords, full) {
  CT.usage.scripts++;
  if (ids) { CT.trWords = partWords || 500; CT.trFull = !!full; }
  const C = CT.clean;
  await CT.loop('trState', ids && ids.map(id => ({ key: 'yt:' + id, id })), async (v) => {
    await CT.go('https://www.youtube.com/watch?v=' + v.id, 'ytd-text-inline-expander #expand', 25000);
    const pg = CT.tab.page;
    await pg.evaluate(() => { const vd = document.querySelector('video'); if (vd) vd.pause(); document.querySelector('ytd-text-inline-expander #expand').click(); });
    let has = true;
    try {
      await CT.wait('ytd-video-description-transcript-section-renderer button', 5000);
      await pg.evaluate(() => document.querySelector('ytd-video-description-transcript-section-renderer button').click());
      await CT.wait('transcript-segment-view-model, ytd-transcript-segment-renderer', 10000);
    } catch (e) { has = false; }
    const r = await pg.evaluate(({ n, full }) => {
      const title = (document.querySelector('h1 yt-formatted-string') || {}).textContent || document.title;
      const desc = ((document.querySelector('#description-inline-expander') || {}).innerText || '').slice(0, 600);
      let segs = [...document.querySelectorAll('transcript-segment-view-model')].map(s => s.innerText);
      if (!segs.length) segs = [...document.querySelectorAll('ytd-transcript-segment-renderer .segment-text')].map(s => s.innerText);
      const words = segs.join(' ')
        .replace(/\b\d+:\d+(:\d+)?\b/g, ' ')
        .replace(/\b\d*\s*(hours?|minutes?|seconds?),?\s*/gi, ' ')
        .split(/\s+/).filter(Boolean);
      let t;
      if (full || words.length <= 3 * n) t = words.join(' ');
      else { const m = Math.floor(words.length / 2 - n / 2); t = words.slice(0, n).join(' ') + ' [...] ' + words.slice(m, m + n).join(' ') + ' [...] ' + words.slice(-n).join(' '); }
      return { title, desc, count: words.length, t };
    }, { n: CT.trWords, full: CT.trFull });
    const f = [];
    if (!has || !r.count) f.push('no_transcript');
    else if (!CT.trFull && r.count > 3 * CT.trWords) f.push('part_read');
    return [`VID|${v.id}|${r.count}|${f.join(',')}|${C(r.title).slice(0, 110)}`, `DESC|${v.id}|${C(r.desc)}`, `T|${v.id}|${C(r.t)}`];
  }, 38000);
};
