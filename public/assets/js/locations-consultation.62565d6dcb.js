/* we-independent-consultation */
/* Independent, idempotent safety net for the existing locations enquiry
   dialog. If a legacy bundled script fails, the lead form still opens. */
(function () {
  'use strict';
  function ensureVisible() {
    var existing = document.getElementById('weBrochureDialog');
    if (existing) {
      if (!existing.open && typeof existing.showModal === 'function') existing.showModal();
      existing.classList.add('is-visible');
      return;
    }
    var template = document.getElementById('weBrochureTemplate');
    if (!template || !template.content) return;
    var copy = template.content.cloneNode(true);
    document.body.appendChild(copy);
    var dialog = document.getElementById('weBrochureDialog');
    if (!dialog) return;
    dialog.showModal();
    dialog.classList.add('is-visible');
    function close() { dialog.classList.remove('is-visible'); dialog.close(); dialog.remove(); }
    var closeButton = dialog.querySelector('.we-brochure-close');
    if (closeButton) closeButton.addEventListener('click', close);
    dialog.addEventListener('cancel', function (event) { event.preventDefault(); close(); });
    dialog.addEventListener('click', function (event) {
      if (event.target !== dialog) return;
      var box = dialog.getBoundingClientRect();
      if (event.clientX < box.left || event.clientX > box.right ||
          event.clientY < box.top || event.clientY > box.bottom) close();
    });
    var form = dialog.querySelector('form');
    if (form) form.addEventListener('submit', function (event) {
      event.preventDefault();
      if (!form.reportValidity()) return;
      var status = dialog.querySelector('[role=status]');
      var lead = window.EmlenLead;
      if (!lead) {
        if (status) { status.hidden = false; status.textContent = 'Please contact our team to complete your enquiry.'; }
        return;
      }
      var payload = Object.assign({ source: 'locations-consultation' },
        Object.fromEntries(new FormData(form)));
      var submit = form.querySelector('[type=submit]');
      if (submit) submit.disabled = true;
      lead.deliver(lead.format(payload, 'Hello Workspace by Emlen, I would like to discuss a new location.'),
        payload, status).then(function (result) {
          if (!status) return;
          status.hidden = false;
          status.textContent = result.mode === 'api'
            ? 'Thank you. Our team will be in touch shortly.'
            : 'Please press Send in WhatsApp to complete your enquiry.';
        }).catch(function () {
          if (status) { status.hidden = false; status.textContent = 'Please try again or contact our team.'; }
        }).finally(function () { if (submit) submit.disabled = false; });
    });
  }
  document.addEventListener('click', function (event) {
    if (!event.target.closest('#weBrochureOpen')) return;
    // Let the existing original script run first, without replacing it.
    setTimeout(ensureVisible, 60);
  }, true);
}());