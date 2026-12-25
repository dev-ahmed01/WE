/* Read-only live CMS content layer. No credentials, HTML injection or client-side editor. */
(() => {
  'use strict';
  const routes = Object.freeze({
    '/managed-office/south-bangalore/': 'managed-office',
    '/managed-office/one-person-office/': 'one-person-office',
    '/managed-office/private-office/': 'private-office',
    '/managed-office/small-team-office/': 'small-team-office',
    '/managed-office/large-team-office/': 'large-team-office',
    '/managed-office/full-floor-office/': 'full-floor-office',
    '/managed-office/day-office/': 'day-office',
    '/managed-office/enterprise-gcc/': 'enterprise-gcc',
    '/coworking/dedicated-desk/': 'dedicated-desk',
    '/coworking/access-plans/': 'coworking-access-plans',
    '/coworking/day-pass/': 'day-pass',
    '/meeting-rooms/': 'meeting-rooms',
    '/meeting-rooms/training-rooms/': 'training-rooms',
    '/meeting-rooms/event-space/': 'event-space',
    '/virtual-office/': 'virtual-office',
    '/workspaces/': 'we-1001-jayanagar',
    '/legal/privacy-policy/': 'legal-privacy-policy'
  });
  const path = location.pathname.endsWith('/') ? location.pathname : location.pathname + '/';
  const target = routes[path];
  if (!target) return;
  const summary = {target, revision: null, applied: 0, skipped: 0, status: 'idle'};
  // Diagnostic only; never used by the server as proof of a successful push.
  Object.defineProperty(window, '__weCmsLive', {value: summary, configurable: false});

  const safeLink = value =>
    (value.startsWith('/') && !value.startsWith('//')) ||
    (value.startsWith('#') && value.length < 101) ||
    /^https:\/\/[^\s]+$/i.test(value) ||
    /^(mailto:[^\s@]+@[^\s@]+|tel:[+\d()\- ]+)$/i.test(value);
  const safeImage = value =>
    (value.startsWith('/') && !value.startsWith('//')) ||
    /^https:\/\/[^\s]+$/i.test(value);

  function applyPatch(patch) {
    if (!patch || typeof patch.selector !== 'string' ||
        !['text','src','href'].includes(patch.mode) ||
        typeof patch.value !== 'string' || patch.value.length > 6000) return false;
    let node;
    try { node = document.querySelector(patch.selector); } catch (_) { return false; }
    if (!node || node.tagName.toLowerCase() !== patch.tag ||
        node.closest('form')) return false;
    if (patch.mode === 'text') {
      // A page rebuild is required to safely edit nested decorated headings.
      if (node.children.length) return false;
      node.textContent = patch.value;
      return true;
    }
    if (patch.mode === 'src' && node.tagName === 'IMG' && safeImage(patch.value)) {
      node.setAttribute('src', patch.value);
      return true;
    }
    if (patch.mode === 'href' && node.tagName === 'A' && safeLink(patch.value)) {
      node.setAttribute('href', patch.value);
      return true;
    }
    return false;
  }

  async function load() {
    try {
      const response = await fetch('/_we_live/' + encodeURIComponent(target), {
        cache: 'no-store', credentials: 'omit', redirect: 'error'
      });
      if (response.status === 204 || response.status === 404) {
        summary.status = 'no-edits';
        return;
      }
      if (!response.ok) throw new Error('Content feed unavailable');
      const data = await response.json();
      if (!data || data.target !== target || data.route !== path ||
          !Number.isSafeInteger(data.version) || !Array.isArray(data.patches) ||
          data.patches.length > 200) throw new Error('Invalid content revision');
      summary.revision = data.version;
      // Apply after ordinary static HTML and any page initialisation scripts.
      const apply = () => {
        let count = 0, skipped = 0;
        for (const patch of data.patches) {
          if (applyPatch(patch)) count++; else skipped++;
        }
        summary.applied = count;
        summary.skipped = skipped;
        summary.status = skipped ? 'partially-applied' : 'applied';
      };
      if (document.readyState === 'complete') apply();
      else window.addEventListener('load', apply, {once: true});
    } catch (_) {
      // The static public page remains usable if the CMS is unavailable.
      summary.status = 'unavailable';
    }
  }
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', load, {once: true});
  } else load();
})();
