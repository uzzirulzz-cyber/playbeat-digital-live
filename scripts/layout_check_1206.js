/* DOM layout sanity of the beneficiary panel on the live Manual tab.
   Note: the storefront renders duplicate (hidden) drawer instances, so count
   ONLY the value spans inside the found panel. */
const { chromium } = require('playwright');
(async () => {
  const browser = await chromium.launch();
  const ctx = await browser.newContext({ viewport: { width: 1440, height: 900 } });
  await ctx.route('**/api/checkout-gate.js', (r) => r.fulfill({ contentType: 'application/javascript', body: '/* stub */' }));
  const page = await ctx.newPage();
  await page.goto('https://www.playbeat.digital/', { waitUntil: 'domcontentloaded', timeout: 60000 });
  await page.waitForSelector('button:has-text("Buy Now")', { timeout: 45000 });
  await page.click('button:has-text("Buy Now")');
  await page.waitForSelector('button[aria-label^="Open cart"]', { timeout: 20000 });
  await page.click('button[aria-label^="Open cart"]');
  await page.waitForTimeout(800);
  await page.evaluate(() => { const b = [...document.querySelectorAll('button')].find((x) => x.textContent.includes('Checkout')); if (b) b.click(); });
  await page.waitForSelector('[role=tablist]', { timeout: 20000 });
  await page.click('button[role=tab]:has-text("Manual Pay")');
  await page.waitForSelector('text=Local Transfer (PKR)', { timeout: 20000 });
  await page.waitForTimeout(600);
  const layout = await page.evaluate(() => {
    // pick the VISIBLE panel (the one attached to a visible drawer)
    const headers = [...document.querySelectorAll('p')].filter(p => p.textContent.includes('Local Transfer (PKR)'));
    const panels = headers.map(h => h.closest('div[class*=rounded-xl]')).filter(Boolean);
    const visible = panels.find(p => p.getBoundingClientRect().height > 0 && p.getBoundingClientRect().width > 0) || panels[0];
    const r = visible.getBoundingClientRect();
    const valueSpans = [...visible.querySelectorAll('span.font-mono')];
    const cards = [...visible.querySelectorAll('p')].filter(p => p.textContent.includes('Local Transfer (PKR)') || p.textContent.includes('International Wire (USD)')).length;
    const copyBtns = [...visible.querySelectorAll('button')].filter(b => b.textContent.trim() === 'Copy');
    const rowDivs = [...visible.children[0] ? [] : []];
    const rows = [...visible.querySelectorAll('div')].filter(d => d.className.includes('items-start') && d.textContent.trim().length > 0 && d.querySelectorAll(':scope > span').length === 2);
    const heights = valueSpans.map(s => Math.round(s.getBoundingClientRect().height));
    const uniq = new Set(valueSpans.map(s => s.textContent.trim()));
    return {
      panelBox: { x: Math.round(r.x), y: Math.round(r.y), w: Math.round(r.width), h: Math.round(r.height) },
      panelsInDom: panels.length,
      valueSpans: valueSpans.length, uniqueValues: uniq.size,
      cardHeaders: cards, copyButtons: copyBtns.length, rowCount: rows.length,
      rowHeights: heights, maxRowHeight: Math.max(...heights, 0),
    };
  });
  console.log(JSON.stringify(layout, null, 1));
  if (layout.valueSpans !== 12 || layout.uniqueValues !== 12 || layout.copyButtons !== 12 || layout.rowCount !== 12) throw new Error('LAYOUT CHECK FAILED');
  console.log('LAYOUT CHECK PASSED');
  await browser.close();
})().catch(e => { console.error('FAILED:', e.message); process.exit(1); });
