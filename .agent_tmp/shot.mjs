import { chromium } from 'playwright';
const b = await chromium.launch({ executablePath: '/usr/bin/chromium', args: ['--no-sandbox'] });
const p = await b.newPage({ viewport: { width: 1100, height: 1100 } });
const errs = []; p.on('pageerror', (e) => errs.push(e.message));
const pages = [
  ['fr', 'pluriel-des-noms'], ['el', 'to-rima-echo'], ['ru', 'u-menya-est'], ['en', 'possessive-adjectives'],
];
for (const [lang, slug] of pages) {
  await p.goto(`http://127.0.0.1:12010/manuals/${lang}/grammar/a1/topics/${slug}.html`, { waitUntil: 'networkidle' });
  await p.waitForTimeout(400);
  const el = await p.$('.cosy-gap-table');
  if (!el) { console.log(lang, slug, 'NO TABLE'); continue; }
  const info = await p.evaluate(() => {
    const t = document.querySelector('.cosy-gap-table');
    return { gaps: t.querySelectorAll('details.cosy-gap').length,
             chips: [...t.querySelectorAll('.cosy-gap-chip')].map((c) => c.textContent),
             scroll: document.documentElement.scrollWidth, view: window.innerWidth };
  });
  console.log(lang, slug, JSON.stringify(info));
  await el.scrollIntoViewIfNeeded();
  await p.screenshot({ path: `/tmp/shots/m-${lang}-${slug}.png` });
  // open the first two gaps
  await p.evaluate(() => document.querySelectorAll('.cosy-gap > summary').forEach((s, i) => { if (i < 2) s.click(); }));
  await p.waitForTimeout(200);
  await p.screenshot({ path: `/tmp/shots/m-${lang}-${slug}-open.png` });
}
console.log('errors:', errs.length ? errs : 'none');
await b.close();
