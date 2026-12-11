// content-triage common.js, build 2026-12-11.1. ASD-STE100.
// Paste this first in browser_repl, once per session, then: CT.tab = undefined; await CT.open().
// It opens one tab without a page print (a print of a real page costs about 50,000 characters).
// Read-only: the scripts only open pages, scroll, click to expand, and read.
// Build 2026-11-22.2 (AB, 2026-11-22): the run works with a HIDDEN Browser pane. A scheduled run
// starts a new session, so its pane is often hidden. A hidden pane does not draw pages, and
// tab.scroll() refuses to act on a tab that has no fresh picture. CT.shot() takes a very small
// screenshot (scale 0.1, few tokens): this makes the page draw and lets the wheel scroll act.
var CT = globalThis.CT || (globalThis.CT = {});
CT.build = '2026-12-11.1';
CT.usage = CT.usage || { scripts: 0, pages: 0, fetches: 0, shots: 0 };
CT.clean = s => String(s || '').replace(/[\r\n\t|]+/g, ' ').replace(/\s+/g, ' ').trim();
CT.open = async function () {
  CT.usage.scripts++;
  await browser.show();
  if (CT.tab) { try { if (!(await CT.tab.page.isClosed())) return 'tab ok'; } catch (e) {} }
  try { CT.tab = await browser.tabs.create('about:blank', { active: true }); }
  catch (e) { CT.tab = await browser.tabs.create('https://www.youtube.com/robots.txt', { active: true }); }
  CT.visible = await browser.isVisible();
  return 'tab open, visible=' + CT.visible;
};
// page.url() throws on a blank tab (found 2026-12-10). CT.url() gives '' then.
CT.url = async function () { try { return await CT.tab.page.url(); } catch (e) { return ''; } };
CT.shot = async function () { CT.usage.shots++; try { await CT.tab.screenshot({ scale: 0.1 }); } catch (e) {} };
// waitForSelector fails when a page has more than one match: check in the page.
CT.wait = async (sel, ms) => CT.tab.page.waitForFunction(s => !!document.querySelector(s), sel, { timeout: ms || 12000 });
// Wait in short steps. After each step with no match, take a small screenshot (a hidden pane draws then).
CT.waitDraw = async function (sel, ms) {
  const end = Date.now() + (ms || 15000);
  for (;;) {
    try { await CT.wait(sel, Math.min(3500, Math.max(500, end - Date.now()))); return; }
    catch (e) { if (Date.now() >= end) throw new Error('no ' + sel + ' after ' + (ms || 15000) + ' ms'); await CT.shot(); }
  }
};
CT.go = async function (url, sel, ms) {
  CT.usage.pages++;
  await CT.tab.page.goto(url, { waitUntil: 'domcontentloaded', timeout: 20000 });
  if (sel) await CT.waitDraw(sel, ms);
};
// One wheel scroll. The first scroll on a page needs a fresh picture of the tab.
// If the wheel scroll still fails, scroll the page with a script (fewer new posts load, but the run goes on).
CT.scrollDown = async function (vp, fresh) {
  if (fresh) await CT.shot();
  try { await CT.tab.scroll(Math.round(vp.width / 2), Math.round(vp.height / 2), 'down', 10); }
  catch (e) {
    await CT.shot();
    try { await CT.tab.scroll(Math.round(vp.width / 2), Math.round(vp.height / 2), 'down', 10); }
    catch (e2) { await CT.tab.page.evaluate(() => window.scrollBy(0, 2600)); }
  }
};
// Print in parts. The tool cuts a result at 50,000 characters, and the cut lines are lost.
// CT.print keeps the lines and prints at most maxChars. Then it prints "MORE <n> lines": call CT.more().
CT.print = function (lines, maxChars) {
  CT.pending = (CT.pending || []).concat(lines);
  CT.more(maxChars);
};
CT.more = function (maxChars) {
  const max = maxChars || 30000; const out = []; let n = 0;
  while (CT.pending && CT.pending.length && n + CT.pending[0].length + 1 <= max) { const l = CT.pending.shift(); out.push(l); n += l.length + 1; }
  // A line longer than max (a full transcript) goes out in pieces; the rest stays in CT.pending.
  if (!out.length && CT.pending && CT.pending.length) { const l = CT.pending[0]; out.push(l.slice(0, max)); CT.pending[0] = l.slice(max); if (!CT.pending[0]) CT.pending.shift(); }
  console.log(out.join('\n'));
  if (CT.pending && CT.pending.length) console.log(`MORE ${CT.pending.length} lines: call CT.more()`);
};
// A resumable loop: run fn(item) for each item until the time budget ends.
// Call again with no list to continue. Prints CONTINUE when work is left.
// finish(out) (optional, build 2026-12-11.1) can change the lines once, when all items are done.
// One browser_repl call stops after 45 s, and one item can take 15 s or more with a hidden pane.
// So the budget is 22 s at most (build 2026-11-22.2; it was 36 s).
CT.loop = async function (key, list, fn, budgetMs, finish) {
  const t0 = Date.now(); budgetMs = Math.min(budgetMs || 22000, 22000);
  if (list) CT[key] = { todo: list.slice(), out: [], finish };
  const st = CT[key];
  if (!st) { console.log(`NOTHING ${key}: no work left`); return; }
  while (st.todo.length && Date.now() - t0 < budgetMs) {
    const it = st.todo.shift();
    try { st.out.push(...(await fn(it))); }
    catch (e) { st.out.push(`${it.key || it.id || it}|FAIL|${CT.clean(e.message).slice(0, 120)}`); }
  }
  if (st.todo.length) { console.log(`CONTINUE ${key}: ${st.todo.length} left, ${st.out.length} lines kept`); return; }
  const out = st.finish ? st.finish(st.out) : st.out; CT[key] = null; CT.print(out);
};
