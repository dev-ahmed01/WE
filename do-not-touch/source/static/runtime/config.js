/* Built for the unified Hostinger WE deployment. Use same-origin POST to our private API.
 *
 * leadEndpoint  URL that accepts a JSON POST for every enquiry. Point this at your OWN
 *               self-hosted admin lead API so enquiries are stored on your server and shown
 *               in the admin Leads panel - NOT at any third-party or online service, so no
 *               lead data ever leaves your infrastructure. For this project that endpoint is
 *               the WE backend through /api/leads, proxied by the public Nginx service.
 *               It stores submissions in PostgreSQL for the admin Leads tab; no browser
 *               CORS exception or public database port is needed.
 *               When the endpoint is not configured, the frontend falls back to WhatsApp.
 *               Do not report successful submissions until API acknowledgement.
 * appStoreUrl / playStoreUrl  Real store links for the "Download for iOS / Android" buttons on the home page.
 *               While empty, those buttons are shown as "coming soon" and are not clickable.
 */
window.EMLEN_CONFIG = {
  leadEndpoint: '/api/leads',
  whatsappNumber: '919814953954',
  appStoreUrl: '',
  playStoreUrl: ''
};
