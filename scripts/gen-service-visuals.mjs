// Playbeat Digital — Services section visual generator
// Generates 32 branded service card visuals + 1 hero banner.
import ZAI from 'z-ai-web-dev-sdk';
import fs from 'fs';
import path from 'path';

const RAW_DIR = '/home/z/my-project/creed-repo/public/img/services/raw';
fs.mkdirSync(RAW_DIR, { recursive: true });

const STYLE =
  'dark navy blue tech aesthetic, glowing electric blue and golden yellow accent lighting, photorealistic 3D render, premium digital agency portfolio style, cinematic soft depth of field, high quality, detailed, all interface labels in clean simple English only, absolutely no Chinese characters, no CJK letters, no garbled text, minimal abstract placeholder UI';

const ITEMS = [
  { key: 'hero-banner', size: '1440x640', subject: 'Futuristic digital agency command center, wide panoramic composition, floating holographic screens showing website dashboards, e-commerce stores and CRM charts, dark navy blue environment, cinematic depth' },
  { key: 'bw-corp', size: '1344x768', subject: 'Premium corporate business website presented on a floating laptop and smartphone mockup, modern glass office tower in the background' },
  { key: 'bw-cms', size: '1344x768', subject: 'Enterprise content management admin panel interface on a floating screen, drag and drop content building blocks around it' },
  { key: 'bw-portal', size: '1344x768', subject: 'Multi-page business portal website with floating stacked page screens connected by a glowing navigation structure' },
  { key: 'ec-store', size: '1344x768', subject: 'Premium e-commerce online store interface with product grid and glowing shopping cart on a floating screen' },
  { key: 'ec-digi', size: '1344x768', subject: 'Digital products marketplace concept, colorful glowing game key cards, gift cards and download arrows floating in space, clean icon-based cards with almost no lettering' },
  { key: 'ec-plat', size: '1344x768', subject: 'Complete e-commerce platform concept, customer shopping app on a phone mockup beside an analytics admin dashboard screen, pure clean 3D scene, minimal abstract charts with no lettering' },
  { key: 'ec-multi', size: '1344x768', subject: 'Multi-category marketplace concept with glowing product aisles and category shelves inside a futuristic digital store hall' },
  { key: 'crm-dash', size: '1344x768', subject: 'Business CRM dashboard with sales pipeline kanban board and customer cards on a floating screen' },
  { key: 'crm-sales', size: '1344x768', subject: 'Glossy 3D sales funnel sculpture with a golden growth arrow curving upward, floating glowing customer icons and coin particles around it, pure 3D scene with no screens and no interface' },
  { key: 'crm-omni', size: '1344x768', subject: 'Omnichannel communication hub with chat bubbles, email and messaging icons converging into one glowing platform sphere' },
  { key: 'crm-ent', size: '1344x768', subject: 'Enterprise operations command center with a large curved monitoring wall showing multiple communication dashboards' },
  { key: 'lead-dash', size: '1344x768', subject: 'Lead management dashboard with ranked lead table, glowing score badges and conversion charts on a floating screen' },
  { key: 'lead-auto', size: '1344x768', subject: 'Automated AI lead intelligence concept, glowing robot assistant sorting glowing lead cards on a conveyor of data streams' },
  { key: 'lead-pulse', size: '1344x768', subject: 'Enterprise lead pulse visualization, glowing heartbeat pulse line over a world map with scattered glowing lead points' },
  { key: 're-agency', size: '1344x768', subject: 'Real estate agency website on a floating laptop mockup with a modern luxury house photo hero section' },
  { key: 're-portal', size: '1344x768', subject: 'Property listing portal interface with a grid of house cards and search filters on a floating screen' },
  { key: 're-maps', size: '1344x768', subject: 'Premium property marketplace with a 3D city map, glowing location pins and floating house models' },
  { key: 'edu-web', size: '1344x768', subject: 'Online course website interface with a video lesson player and course module cards on a floating screen' },
  { key: 'edu-lms', size: '1344x768', subject: 'Learning management system dashboard with course progress rings, student avatars and lesson timeline on a floating screen' },
  { key: 'edu-ai', size: '1344x768', subject: 'AI language learning platform with glowing speech bubbles, translation waves and a holographic globe' },
  { key: 'fin-dash', size: '1344x768', subject: 'Financial analytics dashboard with candlestick charts, line graphs and KPI widgets on a floating screen' },
  { key: 'fin-asset', size: '1344x768', subject: 'Digital asset market dashboard with glowing gold coins, asset cards and portfolio charts on a floating screen' },
  { key: 'fin-plat', size: '1344x768', subject: 'Custom fintech web platform with mobile banking app mockups and payment flow on floating screens' },
  { key: 'adm-dash', size: '1344x768', subject: 'Custom admin dashboard with sidebar navigation, stat widgets and data tables on a floating screen' },
  { key: 'adm-rbac', size: '1344x768', subject: 'Enterprise admin panel with a glowing security shield, role permission matrix and user management table on a floating screen' },
  { key: 'adm-multi', size: '1344x768', subject: 'Glowing 3D team avatar cards arranged in a grid, connected upward into an organizational pyramid of translucent glass tiers, no text labels at all, pure icon and figure based scene' },
  { key: 'auto-wf', size: '1344x768', subject: 'Business workflow automation node diagram, connected glowing process nodes with arrows and a robot icon' },
  { key: 'auto-crm', size: '1344x768', subject: 'CRM marketing automation concept with an email campaign funnel, glowing message icons and a robot assistant' },
  { key: 'auto-ent', size: '1344x768', subject: 'Enterprise automation suite with glowing gears, server racks and interconnected workflow streams' },
  { key: 'cust-mvp', size: '1344x768', subject: 'MVP web application launch concept, glowing rocket lifting off from a code editor screen with startup growth charts' },
  { key: 'cust-saas', size: '1344x768', subject: 'SaaS platform development concept with modular cloud architecture blocks and subscription dashboard on floating screens' },
  { key: 'cust-ent', size: '1344x768', subject: 'Enterprise custom web application with a layered 3D architecture stack, microservice modules and data streams' },
];

const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

async function main() {
  const only = process.argv.slice(2); // allow regenerating specific keys
  const targets = only.length ? ITEMS.filter((i) => only.includes(i.key)) : ITEMS;
  const zai = await ZAI.create();
  const results = { ok: [], failed: [] };

  for (const item of targets) {
    const outPath = path.join(RAW_DIR, `${item.key}.png`);
    if (fs.existsSync(outPath) && fs.statSync(outPath).size > 50000 && !only.includes(item.key)) {
      console.log(`SKIP ${item.key} (exists)`);
      results.ok.push(item.key);
      continue;
    }
    const prompt = `${item.subject}, ${STYLE}`;
    let done = false;
    for (let attempt = 1; attempt <= 3 && !done; attempt++) {
      try {
        const t0 = Date.now();
        const response = await zai.images.generations.create({ prompt, size: item.size });
        const b64 = response?.data?.[0]?.base64;
        if (!b64) throw new Error('empty base64');
        const buf = Buffer.from(b64, 'base64');
        if (buf.length < 30000) throw new Error(`suspiciously small (${buf.length}B)`);
        fs.writeFileSync(outPath, buf);
        console.log(`OK ${item.key} ${(buf.length / 1024).toFixed(0)}KB ${(Date.now() - t0) / 1000}s`);
        results.ok.push(item.key);
        done = true;
      } catch (err) {
        console.log(`ERR ${item.key} attempt ${attempt}: ${err.message}`);
        if (attempt < 3) await sleep(2500 * attempt);
      }
    }
    if (!done) results.failed.push(item.key);
    await sleep(400);
  }

  fs.writeFileSync('/home/z/my-project/scripts/gen-service-visuals.log.json', JSON.stringify(results, null, 2));
  console.log(`DONE ok=${results.ok.length} failed=${results.failed.length}${results.failed.length ? ' -> ' + results.failed.join(',') : ''}`);
}

main().catch((e) => { console.error('FATAL', e); process.exit(1); });
