/* Edit this file on the server after deploy - it is deliberately NOT fingerprinted or cached.
 *
 * leadEndpoint  URL that accepts a JSON POST for every enquiry. Point this at your OWN
 *               self-hosted admin lead API so enquiries are stored on your server and shown
 *               in the admin Leads panel - NOT at any third-party or online service, so no
 *               lead data ever leaves your infrastructure. For this project that endpoint is
 *               the Dashboard-WE API:  https://<your-admin-host>/api/leads
 *               (the admin backend stores each submission in its own database and lists it
 *               under Leads; the public site only POSTs to it). On the admin API set its
 *               CORS origin to https://workspacebyemlen.co.uk so only this site may submit.
 *               While leadEndpoint is empty, every form hands the enquiry to WhatsApp instead,
 *               so no lead is lost and nothing is sent anywhere online.
 * appStoreUrl / playStoreUrl  Real store links for the "Download for iOS / Android" buttons on the home page.
 *               While empty, those buttons are shown as "coming soon" and are not clickable.
 */
window.EMLEN_CONFIG = {
  leadEndpoint: 'https://admin.workspacebyemlen.co.uk/api/leads',
  whatsappNumber: '919814953954',
  appStoreUrl: '',
  playStoreUrl: ''
};
