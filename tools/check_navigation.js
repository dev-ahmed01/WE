/* Build-time audit for the shared page navigation; no browser dependency. */
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const root = path.resolve(process.argv[2] || 'public');
const nav = fs.readFileSync(path.resolve('do-not-touch/source/static/navigation/navigation.js'), 'utf8');
const routes = ['/', '/workspaces/', '/locations/', '/solutions/', '/managed-office/south-bangalore/', '/managed-office/one-person-office/'];

function matchOne(pattern, label) {
  const found = nav.match(pattern);
  if (!found) throw new Error('Cannot extract ' + label + ' from site-navigation.js');
  return found[1];
}

const pages = vm.runInNewContext('(' + matchOne(/var pages = (\[[\s\S]*?\]);\s*var byPage/, 'page list') + ')');
const pageConfig = vm.runInNewContext('(' + matchOne(/var byPage = (\{[\s\S]*?\});\s*\/\/ Public contact/, 'page config') + ')');

for (const route of routes) {
  const htmlPath = path.join(root, route === '/' ? 'index.html' : route.slice(1) + 'index.html');
  const html = fs.readFileSync(htmlPath, 'utf8');
  const cfg = pageConfig[route];
  if (!cfg) throw new Error(route + ': missing navigation configuration');
  if (!pages.some(p => p.path === route)) throw new Error(route + ': missing global navigation route');
  if (!/href="\/assets\/css\/site-navigation\.[a-f0-9]{10}\.css"/.test(html)) throw new Error(route + ': versioned navigation CSS missing');
  if (!/src="\/assets\/js\/site-navigation\.[a-f0-9]{10}\.js"/.test(html)) throw new Error(route + ': versioned navigation JS missing');
  const enquiryPage=cfg.enquire.startsWith('/')?fs.readFileSync(path.join(root,cfg.enquire.split('#')[0].slice(1),'index.html'),'utf8'):html;
  if (!enquiryPage.includes('id="' + cfg.enquire.split('#')[1] + '"')) throw new Error(route + ': enquiry anchor missing');
  if (!nav.includes("var phone = 'tel:+919814953954'") || !nav.includes('href="/enquiry/">Talk with us') || !nav.includes('class="em-nav__call" href="https://hub.workspacebyemlen.com/book" target="_blank" rel="noopener noreferrer">Book Day Pass') || !nav.includes('class="em-nav__mobile-call" href="https://hub.workspacebyemlen.com/book" target="_blank" rel="noopener noreferrer">Book Day Pass')) {
    throw new Error(route + ': Contact or Book Day Pass Hub destination missing');
  }
  if (nav.includes('em-mega__country-link')) throw new Error(route + ': redundant country navigation links');
  if (nav.includes('On this page') || nav.includes('em-nav__sections')) {
    throw new Error(route + ': section dropdown must be removed');
  }
  console.log('NAVIGATION OK: ' + route + ' (mega menus, Call now + Enquire now)');
}

for (const page of pages) {
  if (!routes.includes(page.path)) throw new Error('Unexpected page route: ' + page.path);
}

const category = fs.readFileSync(path.join(root, 'managed-office/south-bangalore/index.html'), 'utf8');
if (category.includes('Explore One-Person Office plans') || category.includes('class="sl-more"')) {
  throw new Error('Managed Offices must not display the redundant One-Person Office plans CTA');
}
const onePersonCard = category.match(/<a\b[^>]*id="one-person-office"[^>]*>/);
if (!onePersonCard ||
    !onePersonCard[0].includes('href="/managed-office/one-person-office/"') ||
    onePersonCard[0].includes('data-office=')) {
  throw new Error('One-Person Office card must open its detail page');
}
console.log('NAVIGATION OK: category office card links to its detail page');
const enquiry=fs.readFileSync(path.join(root,'enquiry/index.html'),'utf8');
if(!enquiry.includes('id="weDedicatedEnquiry"'))throw new Error('Dedicated enquiry form missing');
if(nav.includes("id:'audiences'"))throw new Error('Retired audience menu found');

for(const marker of ['we-founder-note','Amaan Mirza','500+','109+','No Deception in Dealing','No Unnecessary Constraints','No Compromise on Quality','No Hidden Terms &amp; Charges'])if(!enquiry.includes(marker))throw new Error('Dedicated enquiry missing '+marker);
console.log('NAVIGATION OK: dedicated enquiry includes founder and trust content');
