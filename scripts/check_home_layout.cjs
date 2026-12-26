// Run with Playwright against the StatePort root, e.g. node scripts/check_home_layout.cjs https://example.org/StatePort-Site/
const { chromium } = require('playwright');
const assert = require('node:assert/strict');
const root = new URL(process.argv[2]);
const widths = [320, 340, 360, 375, 380, 381, 390, 400, 410, 411, 430, 520, 600, 720, 721, 760, 761, 800, 801, 826, 840, 841, 960, 961, 1024, 1050, 1051, 1200, 1366, 1440, 1920];

function measure() {
  const box = s => document.querySelector(s).getBoundingClientRect();
  const img = document.querySelector('.brand img');
  const icon = img.getBoundingClientRect();
  const header = box('.site-header');
  const nav = box('.site-nav');
  const problems = [];
  if (!img.complete || !img.naturalWidth || icon.width < 71.9 ||
      Math.abs(icon.width - icon.height) > .5 || icon.top < header.top - 1 ||
      icon.bottom > header.bottom + 1) problems.push('mascot size');
  if ((box('.brand').bottom > nav.top + 1 && box('.brand').right > nav.left) || nav.right > innerWidth - 10 ||
      document.documentElement.scrollWidth > innerWidth) problems.push('header overflow');
  if (document.documentElement.classList.contains('js') && nav.height > 46) problems.push('navigation wraps');
  if (document.querySelector('.hero')) {
    const title = box('#hero-title');
    const copy = box('.hero-deck');
    const shot = box('.hero-visual img');
    const platform = document.querySelector('.hero .eyebrow');
    const lines = el => Math.round(el.offsetHeight / parseFloat(getComputedStyle(el).lineHeight));
    if (lines(platform) > (innerWidth < 340 ? 2 : 1)) problems.push('platform label wraps');
    if (lines(document.querySelector('#hero-title')) > 2) problems.push('headline wraps');
    if (innerWidth > 720 && innerWidth <= 960 && Math.abs(shot.top - copy.top) > 4)
      problems.push('screenshot disconnected from overview');
    if (innerWidth > 960 && shot.top > title.top + 24) problems.push('empty space above screenshot');
    if (innerWidth <= 720 && shot.top < box('.release-note').bottom + 12)
      problems.push('screenshot crowds release note');
    if (shot.right > innerWidth - 12 || shot.left < 12 || Math.abs(shot.width / shot.height - 1.6) > .01)
      problems.push('screenshot clipped or distorted');
  }
  return problems;
}

(async () => {
  const browser = await chromium.launch({executablePath: process.env.CHROMIUM_BIN || '/usr/bin/chromium'});
  const failures = [];
  let checked = 0;
  try {
    for (const javaScriptEnabled of [true, false]) {
      const page = await browser.newPage({javaScriptEnabled, reducedMotion:'reduce'});
      for (const path of ['./', 'docs/', 'releases/', 'papers/']) {
        const response = await page.goto(new URL(path, root).href, {waitUntil:'domcontentloaded'});
        assert(response.ok(), response.url());
        await page.evaluate(() => document.fonts.ready);
        await page.locator('.brand img').evaluate(img => img.decode());
        for (const width of widths) {
          await page.setViewportSize({width,height:902});
          if (javaScriptEnabled)
            await page.waitForFunction(compact => !!document.querySelector('.site-nav .local-menu') === compact,
              width <= 720, {timeout:3000});
          const issues = await page.evaluate(measure);
          if (issues.length) failures.push({path,javaScriptEnabled,width,issues});
          checked++;
        }
      }
      await page.close();
    }
  } finally { await browser.close(); }
  console.log(checked, 'layouts checked,', failures.length, 'failures');
  if (failures.length) {
    for (const f of failures) console.error(f.path, f.width, f.javaScriptEnabled, f.issues.join(', '));
    process.exitCode = 1;
  }
})().catch(err => { console.error(err); process.exitCode = 1; });
