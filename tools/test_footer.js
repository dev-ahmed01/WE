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

    // CMS registry -> footer: a published Solution lands under its real
    // category column, an unmapped category falls back to the generic
    // "More" list (unhidden), a Property lands under Workspaces, the page
    // never links to itself, and duplicate/malformed entries are ignored.
    const here = '/managed-office/one-person-office/';
    await page.route('**/_we_live/pages', route => route.fulfill({
      status: 200, contentType: 'application/json', body: JSON.stringify([
        { group: 'coworking', name: 'Flexible Suite Test', kind: 'Solution', path: '/coworking/flexible-suite-test/' },
        { group: 'enterprise', name: 'GCC Hub Test', kind: 'Solution', path: '/enterprise/gcc-hub-test/' },
        { group: 'locations', name: 'Koramangala Hub Test', kind: 'Property', path: '/spaces/koramangala-hub-test/' },
        { group: 'managed-office', name: 'Self Link', kind: 'Solution', path: here },
        { group: 'managed-office', name: 'Already Linked', kind: 'Solution', path: '/managed-office/one-person-office/#already' },
        { group: 'coworking', name: 'Bad Path', kind: 'Solution', path: 'not-a-path' },
      ]),
    }));
    await page.goto(base + here, { waitUntil: 'networkidle' });
    const cmsFooter = page.locator('footer.we-universal-footer');
    assert.equal(await cmsFooter.locator('ul[data-we-footer-group="coworking"] a[href="/coworking/flexible-suite-test/"]').count(), 1,
      'CMS Solution routes into its real footer category');
    assert.equal(await cmsFooter.locator('#we-footer-cms-solutions a[href="/enterprise/gcc-hub-test/"]').count(), 1,
      'ungrouped category falls back to the generic More list');
    await cmsFooter.locator('#we-footer-cms-solutions').evaluate(el => {
      if (el.hasAttribute('hidden')) throw new Error('fallback list should be revealed once populated');
    });
    assert.equal(await cmsFooter.locator('#we-footer-properties-list a[href="/spaces/koramangala-hub-test/"]').count(), 1,
      'CMS Property routes under Workspaces');
    // Self-exclusion is a script-level concern (never *add* a self-link),
    // not a rule against a pre-existing hand-authored link to this same
    // page (the "Offices" column already has one, since this is itself
    // the real One-Person Office page) -- so the count must stay at
    // exactly that one hand-authored link, never two.
    assert.equal(await cmsFooter.locator(`ul[data-we-footer-group="managed-office"] a[href="${here}"]`).count(), 1,
      'script never adds a duplicate/self link to its own category list');
    assert.equal(await cmsFooter.locator(`#we-footer-cms-solutions a[href="${here}"]`).count(), 0,
      'script never adds a self-link to the fallback list either');
    assert.equal(await cmsFooter.locator('a[href="not-a-path"]').count(), 0, 'malformed path is ignored');
    console.log('FOOTER CMS REGISTRY OK');
  } finally {
    await browser.close();
  }
})().catch(error => { console.error(error); process.exitCode = 1; });
