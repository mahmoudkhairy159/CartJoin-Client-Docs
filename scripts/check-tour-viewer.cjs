const assert = require('node:assert/strict');
const { test, before, after } = require('node:test');
const { chromium } = require('playwright');

const origin = process.env.DOCS_BASE_URL || 'http://localhost:3100';
let browser;
before(async () => { browser = await chromium.launch({ channel: process.env.PLAYWRIGHT_CHANNEL }); });
after(async () => { await browser?.close(); });

async function checkStep(dialog, number) {
  await dialog.locator('.tour-controls bdi').filter({ hasText: `${number} / 5` }).waitFor();
  const marker = dialog.locator('.tour-marker[aria-pressed="true"]');
  assert.equal(await marker.textContent(), String(number));
  assert.ok(await marker.evaluate(node => {
    const bounds = node.getBoundingClientRect();
    const frame = node.closest('.tour-modal-image-scroll').getBoundingClientRect();
    return bounds.left >= frame.left && bounds.right <= frame.right &&
      bounds.top >= frame.top && bounds.bottom <= frame.bottom;
  }), 'The selected marker must be visible without panning');
  assert.ok(await dialog.evaluate(node => node.scrollHeight <= node.clientHeight + 1),
    'The title and controls must fit without scrolling the whole dialog');
}

for (const lang of ['en', 'ar']) {
  test(lang + ' only loads a tour video after expanding it', async t => {
    const page = await browser.newPage({ viewport: { width: 390, height: 844 } });
    t.after(() => page.close());
    const media = [];
    page.on('request', request => {
      if (new URL(request.url()).pathname.startsWith('/docs/videos/')) media.push(request.url());
    });
    await page.goto(origin + '/docs/' + lang + '/learn', { waitUntil: 'networkidle' });
    assert.deepEqual(media, []);
    const disclosure = page.locator('.tour-video').first();
    const summary = disclosure.locator(':scope > summary');
    await summary.press('Enter');
    const player = disclosure.locator('video');
    await player.waitFor();
    assert.equal(await page.locator('video').count(), 1);
    assert.equal(await player.locator('track[default]').getAttribute('srclang'), lang);
    await player.evaluate(video => video.play());
    await page.waitForFunction(() => document.querySelector('.tour-video video')?.currentTime > 0);
    await summary.press('Enter');
    await page.waitForFunction(() => document.querySelector('.tour-video video')?.paused);
    assert.equal(await disclosure.evaluate(node => node.open), false);
  });

  test(lang + ' loads the payment diagram on approach', async t => {
    const page = await browser.newPage({ viewport: { width: 390, height: 844 } });
    t.after(() => page.close());
    await page.goto(origin + '/docs/' + lang + '/features/payments', { waitUntil: 'networkidle' });
    const diagram = page.locator('.guide-mermaid-frame').first();
    assert.equal(await diagram.locator('svg').count(), 0);
    await diagram.scrollIntoViewIfNeeded();
    await diagram.locator('.guide-mermaid svg').waitFor();
  });

  for (const [width, height, reducedMotion] of [[320, 568, 'no-preference'], [768, 400, 'reduce']]) {
    test(`${lang} checkout tour at ${width}×${height}`, async t => {
      const page = await browser.newPage({ viewport: { width, height }, reducedMotion });
      t.after(() => page.close());
      await page.goto(`${origin}/docs/${lang}/features/checkout`, { waitUntil: 'networkidle' });
      const tour = page.locator('.system-tour:visible').first();
      const trigger = tour.locator('.tour-image-toolbar button');
      await trigger.focus();
      await page.keyboard.press('Enter');
      const dialog = page.getByRole('dialog');
      await dialog.waitFor();
      await dialog.evaluate(node => Promise.all(node.getAnimations().map(animation => animation.finished)));
      assert.equal(await dialog.getAttribute('dir'), lang === 'ar' ? 'rtl' : 'ltr');
      await checkStep(dialog, 1);
      const buttons = dialog.locator('.tour-controls button');
      await buttons.last().press('Enter');
      await checkStep(dialog, 2);
      await buttons.first().press('Enter');
      await checkStep(dialog, 1);
      assert.ok(await buttons.first().evaluate(node => node === document.activeElement));
      await page.keyboard.press('Enter');
      await checkStep(dialog, 1);
      await page.keyboard.press('Escape');
      await dialog.waitFor({ state: 'hidden' });
      await tour.locator('.tour-image-toolbar button:focus').waitFor();
      assert.ok(await tour.locator('.tour-controls').evaluate(node =>
        node.scrollWidth <= node.clientWidth && node.querySelector('bdi').getClientRects().length === 1));
    });
  }
}
