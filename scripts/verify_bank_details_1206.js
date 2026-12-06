/* Verify the Manual-tab beneficiary bank-details panel (2026-12-06 deploy
   70677329). Checks on the LIVE storefront www.playbeat.digital:
   1. Stub /api/checkout-gate.js -> no-op (UI-only; gate already live-verified)
   2. Add first product to cart -> Checkout -> click the "Manual Pay" tab
   3. Assert the beneficiary panel: NayaPay PKR (IBAN/account/NayaPay ID) and
      JPMorgan Chase USD wire (account/routing/SWIFT) with Copy buttons
   4. Click the IBAN Copy button -> clipboard must contain the compact IBAN
   5. Regression: /api/config.manualBank, PayPal 410, manual order 401
   6. Screenshots (desktop + mobile) */
const { chromium } = require('playwright');

const STORE = 'https://www.playbeat.digital';
const SHOT_DIR = '/home/z/my-project/download/panel-screenshots';

(async () => {
  const browser = await chromium.launch();

  /* ── 1) desktop pass ─────────────────────────────────────────────── */
  const ctx = await browser.newContext({ viewport: { width: 1440, height: 900 } });
  await ctx.grantPermissions(['clipboard-read', 'clipboard-write'], { origin: STORE });
  await ctx.route('**/api/checkout-gate.js', (r) => r.fulfill({ contentType: 'application/javascript', body: '/* stubbed for UI verification */' }));
  const page = await ctx.newPage();
  await page.goto(STORE + '/', { waitUntil: 'domcontentloaded', timeout: 60000 });
  await page.waitForSelector('button:has-text("Buy Now")', { timeout: 45000 });
  await page.click('button:has-text("Buy Now")');
  await page.waitForSelector('button[aria-label^="Open cart"]', { timeout: 20000 });
  await page.click('button[aria-label^="Open cart"]');
  await page.waitForSelector('[role=tablist]', { timeout: 20000 }).catch(async () => {
    await page.evaluate(() => { const b = [...document.querySelectorAll('button')].find((x) => x.textContent.includes('Checkout')); if (b) b.click(); });
  });
  await page.waitForSelector('[role=tablist]', { timeout: 20000 });
  await page.click('button[role=tab]:has-text("Manual Pay")');
  await page.waitForSelector('text=Local Transfer (PKR)', { timeout: 20000 });
  await page.waitForTimeout(600);

  const panel = await page.evaluate(() => {
    const txt = document.body.innerText;
    const need = [
      'Manual Transfer Instructions',
      'Beneficiary Details',
      'Local Transfer (PKR)',
      'NayaPay',
      'PK67 NAYA 7887 2745 0402 5902',
      '7887 2745 0402 5902',
      'playbeatdigital@nayapay',
      'International Wire (USD)',
      'JPMorgan Chase',
      '30000001028806',
      '028000024',
      '021000021',
      'CHASUS33',
      'JP MORGAN CHASE BANK, N.A.',
    ];
    return { missing: need.filter((t) => !txt.includes(t)), copyButtons: [...document.querySelectorAll('button')].filter((b) => b.textContent.trim() === 'Copy').length };
  });
  console.log('missing texts:', JSON.stringify(panel.missing));
  console.log('copy buttons:', panel.copyButtons);
  if (panel.missing.length || panel.copyButtons < 11) throw new Error('PANEL CHECK FAILED: ' + JSON.stringify(panel));

  /* click the IBAN copy button (row where value contains PK67) */
  await page.evaluate(() => {
    const rows = [...document.querySelectorAll('button')].filter((b) => b.textContent.trim() === 'Copy');
    const ibanRow = rows.find((b) => b.parentElement && b.parentElement.textContent.includes('PK67'));
    ibanRow && ibanRow.click();
  });
  await page.waitForTimeout(400);
  const clip = await page.evaluate(() => navigator.clipboard.readText());
  console.log('clipboard after IBAN copy:', JSON.stringify(clip));
  if (clip !== 'PK67NAYA7887274504025902') throw new Error('IBAN COPY CHECK FAILED: ' + clip);

  const copiedLabel = await page.evaluate(() => {
    const rows = [...document.querySelectorAll('button')].filter((b) => b.textContent.trim() === 'Copied');
    return rows.length;
  });
  console.log('buttons flipped to "Copied":', copiedLabel);

  await page.screenshot({ path: SHOT_DIR + '/shot-checkout-bank-details.png', fullPage: false });
  console.log('desktop screenshot saved');

  /* ── 2) mobile pass ──────────────────────────────────────────────── */
  const mctx = await browser.newContext({ viewport: { width: 390, height: 844 } });
  await mctx.route('**/api/checkout-gate.js', (r) => r.fulfill({ contentType: 'application/javascript', body: '/* stub */' }));
  const mp = await mctx.newPage();
  await mp.goto(STORE + '/', { waitUntil: 'domcontentloaded', timeout: 60000 });
  await mp.waitForSelector('button:has-text("Buy Now")', { timeout: 45000 });
  await mp.click('button:has-text("Buy Now")');
  await mp.waitForSelector('button[aria-label^="Open cart"]', { timeout: 20000 });
  await mp.click('button[aria-label^="Open cart"]');
  await mp.waitForTimeout(800);
  await mp.evaluate(() => { const b = [...document.querySelectorAll('button')].find((x) => x.textContent.includes('Checkout')); if (b) b.click(); });
  await mp.waitForSelector('[role=tablist]', { timeout: 20000 });
  const ovBefore = await mp.evaluate(() => document.documentElement.scrollWidth - document.documentElement.clientWidth);
  await mp.click('button[role=tab]:has-text("Manual Pay")');
  await mp.waitForSelector('text=Local Transfer (PKR)', { timeout: 20000 });
  await mp.waitForTimeout(500);
  const overflow = await mp.evaluate(() => document.documentElement.scrollWidth - document.documentElement.clientWidth);
  console.log('mobile horizontal overflow px (before panel / with panel):', ovBefore, '/', overflow);
  await mp.screenshot({ path: SHOT_DIR + '/shot-checkout-bank-details-mobile.png' });
  if (overflow - ovBefore > 1) throw new Error('MOBILE OVERFLOW ADDED BY PANEL: ' + (overflow - ovBefore) + 'px (pre-existing ' + ovBefore + 'px is not from this deploy)');

  /* ── 3) API regression ───────────────────────────────────────────── */
  const cfg = await (await fetch(STORE + '/api/config?cb=' + Date.now())).json();
  if (!cfg.manualBank || !cfg.manualBank.local.iban || !cfg.manualBank.international.swiftBic) throw new Error('manualBank config missing');
  const pp = await fetch(STORE + '/api/paypal/create-order', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: '{}' });
  console.log('paypal create-order status:', pp.status);
  const mo = await fetch(STORE + '/api/orders/manual', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ items: [], customerEmail: 'x@example.com' }) });
  console.log('manual order unauthenticated status:', mo.status);
  if (pp.status !== 410 || mo.status !== 401) throw new Error('REGRESSION FAILED: paypal ' + pp.status + ' manual ' + mo.status);

  await browser.close();
  console.log('ALL CHECKS PASSED');
})().catch((e) => { console.error('FAILED:', e.message); process.exit(1); });
