/* Verify the applied-default PlayBeat Premium theme + storefront premium CSS.
   1. POST /api/admin/login (fallback admin password) -> token
   2. Fresh browser context (no localStorage) -> open admin dashboard
   3. Assert .pbadmin wrapper + <html> mirror = data-pb-theme="playbeat-premium"
      with NO pb-admin-theme key stored (i.e. it is the applied default)
   4. Screenshot admin dashboard + storefront home
*/
const { chromium } = require('playwright');

const ADMIN = 'https://admin.playbeat.digital';
const STORE = 'https://www.playbeat.digital';
const PASSWORD = ''; // documented fallback admin password (pbwork/README.md)

(async () => {
  // 1) admin token
  const res = await fetch(ADMIN + '/api/admin/login', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ password: PASSWORD }),
  });
  const body = await res.json().catch(() => ({}));
  if (!res.ok || !body.token) throw new Error('admin login failed: ' + res.status + ' ' + JSON.stringify(body).slice(0, 120));
  const token = body.token;
  console.log('admin token obtained: ok');

  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1440, height: 900 } });

  // 2) inject token into a FRESH context (no pb-admin-theme key at all)
  await page.goto(ADMIN + '/login/', { waitUntil: 'domcontentloaded' });
  await page.evaluate((t) => localStorage.setItem('pb_admin_token_v2', t), token);
  await page.goto(ADMIN + '/', { waitUntil: 'domcontentloaded', timeout: 60000 });
  await page.waitForSelector('.pbadmin', { timeout: 30000 });
  await page.waitForTimeout(3000);

  // 3) assertions
  const state = await page.evaluate(() => ({
    wrapper: document.querySelector('.pbadmin')?.getAttribute('data-pb-theme') || null,
    htmlMirror: document.documentElement.getAttribute('data-pb-theme') || null,
    storedChoice: localStorage.getItem('pb-admin-theme'),
    sidebarBg: getComputedStyle(document.querySelector('.pbadmin aside, .pbadmin [class*="sidebar"], .pbadmin header') || document.body).backgroundImage.slice(0, 80),
  }));
  console.log('theme state:', JSON.stringify(state, null, 2));
  const ok = state.wrapper === 'playbeat-premium' && state.htmlMirror === 'playbeat-premium' && state.storedChoice === null;
  if (!ok) throw new Error('DEFAULT THEME CHECK FAILED — expected playbeat-premium everywhere with no stored choice');

  await page.screenshot({ path: '/home/z/my-project/download/verify-admin-default-premium.png' });
  console.log('admin screenshot saved');

  // 4) storefront
  const p2 = await browser.newPage({ viewport: { width: 1440, height: 900 } });
  await p2.goto(STORE + '/', { waitUntil: 'domcontentloaded', timeout: 60000 });
  await p2.waitForTimeout(3000);
  const sf = await p2.evaluate(() => {
    const btn = document.querySelector('.btn.gold');
    const cs = btn ? getComputedStyle(btn) : null;
    const tag = document.querySelector('.brand .tag');
    return {
      goldVar: getComputedStyle(document.documentElement).getPropertyValue('--gold').trim(),
      btnBgImage: cs ? cs.backgroundImage.slice(0, 90) : null,
      btnColor: cs ? cs.color : null,
      fontFirst: getComputedStyle(document.body).fontFamily.split(',')[0],
      contactBlock: !!document.querySelector('[data-pb-contact-identity]'),
    };
  });
  console.log('storefront state:', JSON.stringify(sf, null, 2));
  if (sf.goldVar !== '#22d3ee') throw new Error('storefront --gold remap missing: ' + sf.goldVar);
  if (!/linear-gradient/.test(sf.btnBgImage || '')) throw new Error('storefront premium button gradient missing: ' + sf.btnBgImage);
  if (sf.btnColor !== 'rgb(255, 255, 255)') throw new Error('premium button text not white: ' + sf.btnColor);
  await p2.screenshot({ path: '/home/z/my-project/download/verify-storefront-premium.png' });
  console.log('storefront screenshot saved');

  await browser.close();
  console.log('VERIFICATION PASSED — admin default = playbeat-premium (fresh device), storefront premium layer live');
})().catch((e) => { console.error('FAIL:', e.message); process.exit(1); });
