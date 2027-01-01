/* Read-only shared editorial values for Form, Experience and Reviews.
 * Only text nodes explicitly marked by the site builder are updated.
 * Never change form controls, input names, validation, destination URLs or HTML. */
(() => {
  'use strict';
  const selector = '[data-we-shared]';
  const editableTags = new Set(['P', 'H1', 'H2', 'H3', 'H4', 'H5', 'H6',
    'LABEL', 'SPAN', 'STRONG', 'SMALL', 'BLOCKQUOTE', 'DIV']);
  const summary = {applied: 0, skipped: 0, status: 'idle'};
  Object.defineProperty(window, '__weSharedModules', {
    value: summary, configurable: false
  });

  function safeTextTarget(node) {
    if (!node || !editableTags.has(node.tagName) || node.children.length) return false;
    if (node.closest('script, style, template, [contenteditable], [data-we-shared-disabled]')) return false;
    // Labels and spans *within* forms are editorial copy. Only modifying
    // actual inputs/validation would be unsafe; those are never targets.
    return true;
  }

  function updateReviews(data, root = document) {
    const items = data.module_reviews;
    if (!Array.isArray(items) || !items.length) return;
    // Preserve the existing card/carousel markup and its motion handlers.
    // Each rendered review slot uses the same published review data.
    const regions = [];
    if (root.matches?.('[data-we-shared-reviews]')) regions.push(root);
    root.querySelectorAll?.('[data-we-shared-reviews]').forEach(el => regions.push(el));
    regions.forEach(region => {
      const slots = Array.from(region.querySelectorAll(
        '.testimonial-card, .tm-card, .review-card, .review-item, .testimonial, .review-content'
      ));
      slots.forEach((slot, index) => {
        // Spotlight review fields have their own editorial bindings. Do not
        // overwrite them with a rotating-list entry.
        if (slot.querySelector('[data-we-shared]')) return;
        const item = items[index % items.length];
        if (!item || typeof item.quote !== 'string' || typeof item.author !== 'string') return;
        const quote = slot.querySelector('.review-quote, .testimonial-quote, blockquote, p');
        const name = slot.querySelector('.review-author strong, .testimonial-author strong, .review-name, cite');
        const role = slot.querySelector('.review-company, .review-author small, .testimonial-role');
        if (quote && !quote.children.length) quote.textContent = item.quote;
        if (name && !name.children.length) name.textContent = item.author;
        if (role && !role.children.length) role.textContent = item.role || '';
      });
    });
  }

  function apply(data, root = document) {
    let applied = 0, skipped = 0;
    const nodes = [];
    if (root.nodeType === 1 && root.matches?.(selector)) nodes.push(root);
    root.querySelectorAll?.(selector).forEach(node => nodes.push(node));
    nodes.forEach(node => {
      const key = node.getAttribute('data-we-shared');
      const value = Object.prototype.hasOwnProperty.call(data, key) ? data[key] : null;
      if (typeof value !== 'string' || value.length > 3000 || !safeTextTarget(node)) {
        skipped++;
        return;
      }
      if (node.textContent !== value) node.textContent = value;
      applied++;
    });
    summary.applied += applied;
    summary.skipped += skipped;
    summary.status = skipped ? 'partially-applied' : 'applied';
  }

  async function load() {
    try {
      const response = await fetch('/_we_live/shared-modules', {
        cache: 'no-store', credentials: 'omit', redirect: 'error'
      });
      if (!response.ok) throw new Error('Shared modules feed unavailable');
      const data = await response.json();
      if (!data || typeof data !== 'object' || Array.isArray(data)) {
        throw new Error('Invalid shared modules payload');
      }
      apply(data);
      updateReviews(data);
      // Some enquiry dialogs are cloned from <template> after page load.
      // Apply the same approved copy to newly inserted nodes.
      const observer = new MutationObserver(mutations => {
        for (const mutation of mutations) {
          // A legacy review carousel may rotate its local quote after the
          // shared snapshot was applied. Restore only approved shared fields.
          if (mutation.type === 'characterData') {
            const target = mutation.target.parentElement?.closest?.('[data-we-shared]');
            if (target) apply(data, target);
          }
          mutation.addedNodes?.forEach(node => {
            if (node.nodeType === 1) { apply(data, node); updateReviews(data, node); }
            if (node.nodeType === 3 && node.parentElement?.matches?.('[data-we-shared]')) {
              apply(data, node.parentElement);
            }
          });
        }
      });
      observer.observe(document.body, {childList: true, subtree: true, characterData: true});
    } catch (_) {
      // Keep original static copy if the CMS endpoint is unavailable.
      summary.status = 'unavailable';
    }
  }

  async function updateArchives() {
    const path = location.pathname;
    const solutions = path === '/solutions/';
    const properties = path === '/locations/';
    if (!solutions && !properties) return;
    try {
      const response = await fetch('/_we_live/archive-index', {
        cache: 'no-store', credentials: 'omit', redirect: 'error'
      });
      if (!response.ok) return;
      const data = await response.json();
      const items = data[solutions ? 'solutions' : 'properties'];
      if (!Array.isArray(items) || !items.length) return;
      const container = solutions
        ? document.querySelector('#workspace-solutions-catalogue .catalogue-cards')
        : document.querySelector('#workspace-locations-directory #locations');
      if (!container) return;
      const existing = new Set(Array.from(document.querySelectorAll('a[href]'))
        .map(a => new URL(a.getAttribute('href'), location.origin).pathname));
      let destination = container;
      if (properties) {
        destination = document.createElement('div');
        destination.className = 'we-auto-archive';
        const heading = document.createElement('h2');
        heading.textContent = 'More published workspaces';
        destination.appendChild(heading);
      }
      let added = 0;
      items.forEach(item => {
        if (!item || typeof item.title !== 'string' || typeof item.href !== 'string') return;
        if (!new RegExp('^/[a-z0-9/-]+/
        existing.add(item.href);
        const a = document.createElement('a');
        a.href = item.href;
        a.className = solutions ? 'catalogue-tile' : 'we-auto-archive-link';
        if (solutions) {
          const content = document.createElement('span');
          content.className = 'catalogue-tile-content';
          const label = document.createElement('span');
          label.className = 'catalogue-tile-name';
          label.textContent = item.title;
          content.appendChild(label);
          a.appendChild(content);
        } else a.textContent = item.title;
        destination.appendChild(a);
        added++;
      });
      if (properties && added) container.appendChild(destination);
    } catch (_) {
      // Original approved archive remains intact if the feed is unavailable.
    }
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', updateArchives, {once:true});
  } else updateArchives();

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', load, {once: true});
  } else load();
})();
).test(item.href) || item.href.includes('//') || existing.has(item.href)) return;
        existing.add(item.href);
        const a = document.createElement('a');
        a.href = item.href;
        a.className = solutions ? 'catalogue-tile' : 'we-auto-archive-link';
        if (solutions) {
          const content = document.createElement('span');
          content.className = 'catalogue-tile-content';
          const label = document.createElement('span');
          label.className = 'catalogue-tile-name';
          label.textContent = item.title;
          content.appendChild(label);
          a.appendChild(content);
        } else a.textContent = item.title;
        destination.appendChild(a);
        added++;
      });
      if (properties && added) container.appendChild(destination);
    } catch (_) {
      // Original approved archive remains intact if the feed is unavailable.
    }
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', updateArchives, {once:true});
  } else updateArchives();

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', load, {once: true});
  } else load();
})();
