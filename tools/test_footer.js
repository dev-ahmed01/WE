/* Footer geometry across layout boundaries; no forms are submitted. */
const { chromium } = require('playwright');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const base = process.argv[2] || 'http://127.0.0.1:8802';
const shots = process.env.EMLEN_NAV_SCREENSHOTS || '/tmp/we-navigation-screenshots';

(async () => {
  const browser = await chromium.launch({ executablePath: process.env.EMLEN_CHROMIUM_PATH || undefined, headless: true });
  try {
    fs.mkdirSync(shots, { recursive: true });
    const page = await browser.newPage();
    for (const width of [320, 375, 640, 768, 1024, 1120, 1440, 1920]) {
      await page.setViewportSize({ width, height: 1000 });
      await page.goto(base + '/', { waitUntil: 'domcontentloaded' });
      const footer = page.locator('.we-universal-footer');
      await footer.scrollIntoViewIfNeeded();
      const geometry = await footer.evaluate(e => {
        const rect = selector => e.querySelector(selector).getBoundingClientRect();
        const inner = rect('.we-footer-inner'), legal = rect('.we-footer-legal-column');
        const contact = rect('.we-footer-contact'), ai = rect('.we-footer-icon-group');
        const solutions = rect('.we-footer-solutions'), workspaces = rect('.we-footer-properties');
        const grid = getComputedStyle(e.querySelector('.we-footer-grid'));
        const labelWidths = [...e.querySelectorAll('.we-footer-grid a')].map(a => ({
          label: a.textContent, width: a.getBoundingClientRect().width,
          available: a.closest('li')?.getBoundingClientRect().width || inner.width,
        }));
        return {
          overflow: e.scrollWidth > e.clientWidth + 1,
          balanced: Math.abs(inner.left - (innerWidth - inner.right)) < 2,
          ordered: contact.top >= rect('.we-footer-properties ul').bottom + 16 && ai.top >= legal.bottom + 14,
          aligned: Math.abs(rect('.we-footer-properties ul').left - contact.left) < 2 && Math.abs(legal.left - ai.left) < 2,
          gap: parseFloat(grid.columnGap), solutionGap: workspaces.left - solutions.right,
          labelWidths,
        };
      });
      assert.ok(!geometry.overflow, width + ': footer fits viewport');
      assert.ok(geometry.balanced, width + ': equal outer padding');
      assert.ok(geometry.ordered && geometry.aligned, width + ': Contact below Workspaces and AI below Legal');
      assert.ok(geometry.labelWidths.every(l => l.width <= l.available + 1), width + ': link labels stay within their columns');
      if (width > 1100) assert.ok(geometry.gap >= 32 && geometry.solutionGap >= 32, width + ': categories have breathing room');
      await footer.screenshot({ path: path.join(shots, 'footer-' + width + '.png') });
      console.log('FOOTER OK: ' + width);
    }
    for (const route of ['/workspaces/', '/legal/', '/enquiry/', '/locations/bangalore/', '/locations/india/']) {
      await page.goto(base + route, { waitUntil: 'domcontentloaded' });
      assert.equal(await page.locator('footer.we-universal-footer').count(), 1, route);
      assert.equal(await page.locator('link[href*="site-footer."]').count(), 1, route + ': shared stylesheet');
      assert.equal(await page.locator('.we-footer-properties .we-footer-contact').count(), 1, route + ': contact under Workspaces');
      assert.equal(await page.locator('.we-footer-right .we-footer-icon-group').count(), 1, route + ': AI under Legal');
      console.log('SHARED FOOTER OK: ' + route);
    }
  } finally {
    await browser.close();
  }
})().catch(error => { console.error(error); process.exitCode = 1; });
