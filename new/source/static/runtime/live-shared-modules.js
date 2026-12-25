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
      // Some enquiry dialogs are cloned from <template> after page load.
      // Apply the same approved copy to newly inserted nodes.
      const observer = new MutationObserver(mutations => {
        for (const mutation of mutations) {
          mutation.addedNodes.forEach(node => {
            if (node.nodeType === 1) apply(data, node);
          });
        }
      });
      observer.observe(document.body, {childList: true, subtree: true});
    } catch (_) {
      // Keep original static copy if the CMS endpoint is unavailable.
      summary.status = 'unavailable';
    }
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', load, {once: true});
  } else load();
})();
