// Local unit test of the USDT rail helpers (extracted from the patched worker).
// Pacing-aware: TronGrid free tier throttles bursts from a single IP.
const fs = require('fs');
const src = fs.readFileSync('/home/z/my-project/pbwork/worker.final.js', 'utf8');

const usdtBlock = src.slice(src.indexOf('var USDT_RAIL'), src.indexOf('var worker_src_default'));
const __name = (t) => t;
eval(usdtBlock + '; globalThis.USDT_RAIL = USDT_RAIL; globalThis.usdtConfigPayload = usdtConfigPayload; globalThis.usdtVerifyTx = usdtVerifyTx;');

const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

(async () => {
  console.log('--- config payload ---');
  console.log(JSON.stringify(usdtConfigPayload(), null, 1));

  console.log('--- fake txid (no network) ---');
  console.log(JSON.stringify(await globalThis.usdtVerifyTx('deadbeef'.repeat(8), 0)));

  console.log('waiting 20s for TronGrid rate-limit window...');
  await sleep(20000);

  // Full verify path with a recent real incoming transfer (txid taken from
  // the wallet's on-chain history; amount threshold set just below it).
  const txid = '6f238c40e216226a7f67bfa663a14a1cf576d83b2c9745bcc1afa2a40c4962dd';
  console.log('--- real txid full verify ---');
  const result = await globalThis.usdtVerifyTx(txid, 38.99);
  console.log(JSON.stringify(result, null, 1));
  if (!result.ok || !result.verified) {
    console.error('VERIFY RESULT NOT CLEAN');
    process.exit(1);
  }
})().catch((e) => { console.error('TEST FAIL:', e.message); process.exit(1); });
