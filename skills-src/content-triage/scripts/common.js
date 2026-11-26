// content-triage common.js, build 2026-11-26.1. ASD-STE100.
// Paste this first in browser_repl, once per session, then: CT.tab = undefined; await CT.open().
// A hidden Browser pane stops page drawing: CT.open() calls browser.show(). It opens one tab without
// a page print (a print of a real page costs about 50,000 characters).
// Read-only: the scripts only open pages, scroll, click to expand, and read.
var CT = globalThis.CT || (globalThis.CT = {});
CT.build = '2026-11-26.1';
CT.usage = CT.usage || { scripts: 0, pages: 0, fetches: 0 };
CT.clean = s => String(s || '').replace(/[\r\n\t|]+/g, ' ').replace(/\s+/g, ' ').trim();
CT.open = async function () {
  CT.usage.scripts++;
  await browser.show();
  if (CT.tab) { try { if (!(await CT.tab.page.isClosed())) return 'tab ok'; } catch (e) {} }
  try { CT.tab = await browser.tabs.create('about:blank', { active: true }); }
  catch (e) { CT.tab = await browser.tabs.create('https://www.youtube.com/robots.txt', { active: true }); }
  return 'tab open, visible=' + (await browser.isVisible());
};
// waitForSelector fails when a page has more than one match: check in the page.
// A hidden pane does not draw YouTube pages until a small screenshot is taken (open defect of build 2026-11-22.1, fixed 2026-11-26,
// live test on 2 videos: waitForFunction alone timed out, this loop worked). Poll in the page and take a 10 % screenshot every third poll.
CT.wait = async (sel, ms) => {
  const t0 = Date.now(); ms = ms || 12000; let n = 0;
  while (Date.now() - t0 < ms) {
    const ok = await CT.tab.page.evaluate(s => !!document.querySelector(s), sel);
    if (ok) return true;
    if (n++ % 3 === 0) { try { await CT.tab.screenshot({ scale: 0.1 }); } catch (e) {} }
    await CT.tab.page.waitForTimeout(700);
  }
  throw new Error('wait timeout: ' + sel);
};
CT.go = async function (url, sel, ms) {
  CT.usage.pages++;
  await CT.tab.page.goto(url, { waitUntil: 'domcontentloaded', timeout: 20000 });
  if (sel) await CT.wait(sel, ms);
};
// A resumable loop: run fn(item) for each item until the time budget ends.
// Call again with no list to continue. Prints CONTINUE when work is left.
CT.loop = async function (key, list, fn, budgetMs) {
  const t0 = Date.now(); budgetMs = budgetMs || 36000;
  if (list) CT[key] = { todo: list.slice(), out: [] };
  const st = CT[key];
  while (st.todo.length && Date.now() - t0 < budgetMs) {
    const it = st.todo.shift();
    try { st.out.push(...(await fn(it))); }
    catch (e) { st.out.push(`${it.key || it.id || it}|FAIL|${CT.clean(e.message).slice(0, 120)}`); }
  }
  if (st.todo.length) { console.log(`CONTINUE ${key}: ${st.todo.length} left, ${st.out.length} lines kept`); return; }
  console.log(st.out.join('\n')); CT[key] = null;
};
