/* Global content modules (Form, Experience, Reviews): read-only live feed.
 * Patches only the text of elements explicitly marked data-we-shared="<key>".
 * Never injects HTML, never adds or removes elements, never touches a form. */
(() => {
  'use strict';
  const nodes = document.querySelectorAll('[data-we-shared]');
  if (!nodes.length) return;
  const summary = {applied: 0, skipped: 0, status: 'idle'};
  Object.defineProperty(window, '__weSharedModules', {value: summary, configurable: false});

  function applyValue(node, value) {
    if (typeof value !== 'string' || value.length > 3000) return false;
    if (node.closest('form') || node.children.length) return false;
    node.textContent = value;
    return true;
  }

  async function load() {
    try {
      const response = await fetch('/_we_live/shared-modules', {
        cache: 'no-store', credentials: 'omit', redirect: 'error'
      });
      if (!response.ok) throw new Error('Shared modules feed unavailable');
      const data = await response.json();
      if (!data || typeof data !== 'object') throw new Error('Invalid shared modules payload');
      const apply = () => {
        let applied = 0, skipped = 0;
        nodes.forEach(node => {
          const key = node.getAttribute('data-we-shared');
          if (Object.prototype.hasOwnProperty.call(data, key) && applyValue(node, data[key])) applied++;
          else skipped++;
        });
        summary.applied = applied;
        summary.skipped = skipped;
        summary.status = skipped ? 'partially-applied' : 'applied';
      };
      if (document.readyState === 'complete') apply();
      else window.addEventListener('load', apply, {once: true});
    } catch (_) {
      // The static public page remains usable (with its built-in copy) if
      // the CMS is unavailable.
      summary.status = 'unavailable';
    }
  }
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', load, {once: true});
  } else load();
})();
