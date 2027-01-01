/* Workspace by Emlen | primary cross-page navigation
 * Four page routes, translucent liquid-glass surface, accessible mobile panel.
 * Keeps all original page sections, source markup and animation bindings intact.
 */
(function () {
  'use strict';

  var pages = [
    { path: '/', label: 'Home' },
    { path: '/workspaces/', label: 'Workspaces' },
    { path: '/locations/', label: 'All locations' },
    { path: '/solutions/', label: 'Workspace solutions' },
    { path: '/solutions/managed-office/south-bangalore/', label: 'Managed Offices' },
    { path: '/solutions/managed-office/one-person-office/', label: 'One-Person Office' }
  ];

  var byPage = {
    '/': { original: 'header.nav', enquire: '#enquire' },
    '/workspaces/': { original: 'header.we-nav', enquire: '#enquiry' },
    '/solutions/': { original: 'header.legal-original', enquire: '/workspaces/#enquiry' },
    '/locations/': { original: 'header.legal-original', enquire: '/#enquire' },
    '/country/india/': { original: 'header.legal-original', enquire: '#city-enquiry' },
    '/country/united-kingdom/': { original: 'header.legal-original', enquire: '#city-enquiry' },
    '/city/bangalore/': { original: 'header.legal-original', enquire: '#city-enquiry' },
    '/solutions/managed-office/south-bangalore/': { original: 'nav.nav', enquire: '#enquiry' },
    '/solutions/managed-office/one-person-office/': { original: 'header.site-nav', enquire: '#enquiry' },
    '/legal/': { original: 'header.legal-original', enquire: '/workspaces/#enquiry' },
    '/enquiry/': { original: 'header.legal-original', enquire: '/enquiry/' }
  };

  // Public contact number is already used by the site's existing Call now links.
  var phone = 'tel:+919814953954';
  var phoneIcon = '<svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round">' +
    '<path d="M22 16.9v3a2 2 0 0 1-2.2 2A19.7 19.7 0 0 1 3 5.2 2 2 0 0 1 5 3h3a2 2 0 0 1 2 1.7l.5 2.9a2 2 0 0 1-.6 1.8L8.4 11a16 16 0 0 0 4.6 4.6l1.6-1.5a2 2 0 0 1 1.8-.6l2.9.5a2 2 0 0 1 1.7 2.9Z"/>' +
    '</svg>';
  var chevron = '<svg aria-hidden="true" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"><path d="m4 6 4 4 4-4"/></svg>';
  var arrow = '<svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="M4 12h15m-6-6 6 6-6 6"/></svg>';
  var rightChevron = '<svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="m9 5 7 7-7 7"/></svg>';
  var solutionGroups = [{"id": "managed-office", "title": "Managed Office Solutions", "href": "/solutions/managed-office/south-bangalore/", "products": [{"name": "Managed Offices", "href": "/solutions/managed-office/south-bangalore/"}, {"name": "Private Offices", "href": "/solutions/managed-office/private-office/"}, {"name": "One-Person Office", "href": "/solutions/managed-office/one-person-office/"}, {"name": "Small Team Office", "href": "/solutions/managed-office/small-team-office/"}, {"name": "Large Team Office", "href": "/solutions/managed-office/large-team-office/"}, {"name": "Full Floor Office", "href": "/solutions/managed-office/full-floor-office/"}]}, {"id": "coworking", "title": "Coworking Solutions", "href": "/solutions/coworking/", "products": [{"name": "Dedicated Desk", "href": "/solutions/coworking/dedicated-desk/"}, {"name": "Coworking Access Plans", "href": "/solutions/coworking/access-plans/"}, {"name": "Day Pass", "href": "/solutions/coworking/day-pass/"}]}, {"id": "meeting-events", "title": "Meeting & Event Spaces", "href": "/solutions/meeting-rooms/", "products": [{"name": "Meeting Rooms", "href": "/solutions/meeting-rooms/"}, {"name": "Conference Rooms", "href": "/solutions/meeting-rooms/"}, {"name": "Interview Rooms", "href": "/solutions/meeting-rooms/"}, {"name": "Training Rooms", "href": "/solutions/meeting-rooms/training-rooms/"}, {"name": "Event Space", "href": "/solutions/meeting-rooms/event-space/"}]}, {"id": "virtual-office", "title": "Virtual Office Solutions", "href": "/solutions/virtual-office/", "products": [{"name": "Virtual Office", "href": "/solutions/virtual-office/"}, {"name": "Business Address", "href": "/solutions/virtual-office/"}, {"name": "Company Registration", "href": "/solutions/virtual-office/"}, {"name": "Call Answering", "href": "/solutions/virtual-office/"}, {"name": "Virtual Office Plans", "href": "/solutions/virtual-office/"}]}, {"id": "on-demand", "title": "On Demand Workspace Access", "products": [{"name": "Day Office", "href": "/solutions/managed-office/day-office/"}, {"name": "Day Pass", "href": "/solutions/coworking/day-pass/"}, {"name": "Hourly Meeting Rooms", "href": "/solutions/meeting-rooms/"}, {"name": "Part-Time Office", "href": "/solutions/managed-office/day-office/"}]}, {"id": "enterprise", "title": "Enterprises & GCC Solutions", "href": "/solutions/managed-office/enterprise-gcc/", "products": [{"name": "Enterprise & GCC", "href": "/solutions/managed-office/enterprise-gcc/"}, {"name": "Full Floor Office", "href": "/solutions/managed-office/full-floor-office/"}, {"name": "Entire Building", "href": "/solutions/managed-office/enterprise-gcc/"}, {"name": "Specialist Office", "href": "/solutions/managed-office/south-bangalore/"}, {"name": "Emergency Office", "href": "/solutions/managed-office/private-office/"}]}];
  var menus = [
    {id:'locations',label:'Locations',description:'Explore workspace locations that support your business.',href:'/locations/',groups:[
      {id:'india-locations',title:'India',href:'/country/india/',products:[
        {name:'Bangalore',href:'/city/bangalore/'}]},
      {id:'uk-locations',title:'United Kingdom',href:'/country/united-kingdom/',products:[
        {name:'Birmingham',href:'/locations/?location=birmingham'}]}]},
    {id:'solutions',label:'Workspace solutions',description:'Workspace solutions built around your business needs.',href:'/solutions/',groups:solutionGroups},

  ];

  function start() {
    var path = window.location.pathname.replace(/\/index\.html$/, '/');
    if (path !== '/' && !path.endsWith('/')) path += '/';
    // All standalone legal policies inherit the legal directory's shared header.
    var config = byPage[path] ||
      (path.indexOf('/solutions/') === 0 ? byPage['/solutions/'] : null) ||
      (path.indexOf('/city/') === 0 ? byPage['/city/bangalore/'] : null) ||
      (path.indexOf('/country/') === 0 ? byPage['/country/india/'] : null) ||
      ((path.indexOf('/legal/') === 0 || path.indexOf('/properties/') === 0) ? byPage['/legal/'] : null) ||
      // CMS-created pages use the same existing master source, but their
      // path did not exist at build time. Detect the source header safely.
      (document.querySelector('header.site-nav') ? byPage['/solutions/managed-office/one-person-office/'] :
        document.querySelector('nav.nav') ? byPage['/solutions/managed-office/south-bangalore/'] :
          document.querySelector('header.legal-original') ? byPage['/legal/'] : null);
    if (!config) return;

    var original = document.querySelector(config.original);
    var brand = original && original.querySelector('a img');
    if (!original || !brand || !brand.getAttribute('src')) return;

    function triggerLinks() {
      return menus.map(function(menu){
        var active=(menu.id==='locations'&&(path.indexOf('/locations/')===0||path.indexOf('/city/')===0||path.indexOf('/country/')===0))||(menu.id==='solutions'&&path.indexOf('/solutions/')===0);
        return '<button type="button" class="em-nav__link em-nav__trigger'+(active?' is-current':'')+'" data-mega="'+menu.id+'" aria-expanded="false" aria-controls="em-mega-'+menu.id+'">'+menu.label+chevron+'</button>';
      }).join('');
    }
    function productLinks(group,mobile){
      return group.products.map(function(p){return '<a class="em-mega__item'+(mobile?' em-nav__mobile-link':'')+'" href="'+p.href.replace(/&/g,'&amp;')+'"><strong>'+p.name.replace(/&/g,'&amp;')+'</strong>'+arrow+'</a>';}).join('');
    }
    function groups(menu,mobile){
      if(menu.groups.every(function(g){return Array.isArray(g.products);})){
        var catalogue=menu.groups, cta=menu.id==='locations'?'Explore all locations':menu.id==='solutions'?'Explore all solutions':'Explore solutions';
        if(mobile)return '<a class="btn-line em-mega__all-products em-nav__mobile-link" href="'+menu.href+'">'+cta+'</a>'+catalogue.map(function(g){var isLink=!!g.href;
          var title=g.title.replace(/&/g,'&amp;');
          return '<details class="em-mega-mobile em-mega-mobile-category'+(isLink?' em-mega-mobile-country':'')+'"><summary>'+(isLink?'<a class="em-mobile-country-name" href="'+g.href+'">'+title+'</a><span class="em-mobile-country-chevron">'+chevron+'</span>':title+chevron)+'</summary><div class="em-mega-mobile__content">'+productLinks(g,true)+'</div></details>';}).join('');
        return '<div class="em-mega__group em-mega__category-list" role="group" aria-label="'+(menu.id==='locations'?'Countries':'Workspace categories')+'">'+catalogue.map(function(g,i){
          var isLink=!!g.href;
          var tag=isLink?'a':'button', attrs=isLink?' href="'+g.href+'"':' type="button"';
          return '<'+tag+attrs+' class="em-mega__category'+(isLink&&path.indexOf(g.href)===0?' is-active':'')+'" data-solution-group="'+g.id+'" aria-controls="em-sol-'+g.id+'" aria-expanded="'+String(i===0)+'"'+(isLink&&path.indexOf(g.href)===0?' aria-current="page"':'')+'><span><strong class="em-mega__label">'+g.title.replace(/&/g,'&amp;')+'</strong></span>'+rightChevron+'</'+tag+'>';
        }).join('')+'</div><div class="em-mega__group em-mega__product-list">'+catalogue.map(function(g,i){return '<div id="em-sol-'+g.id+'" class="em-mega__products"'+(i?' hidden':'')+'>'+productLinks(g,false)+'</div>';}).join('')+'</div>';
      }
      return (mobile?'<a class="btn-line em-mega__all-products em-nav__mobile-link" href="/locations/">Explore all locations</a>':'')+menu.groups.map(function(group){
        return '<div class="em-mega__group"><div class="em-mega__label">'+group.title+'</div>'+group.links.map(function(link){
          return '<a class="em-mega__item'+(mobile?' em-nav__mobile-link':'')+'" href="'+link[1]+'"><strong>'+link[0]+'</strong>'+arrow+'</a>';
        }).join('')+'</div>';
      }).join('');
    }
    function intro(menu){
      return '<div class="em-mega__intro"><a class="em-mega__title" href="'+menu.href+'">'+menu.label+'</a><p>'+menu.description+'</p>'+((menu.id==='locations')?'<a class="btn-line em-mega__all-products" href="/locations/">Explore all locations</a>':(menu.id==='solutions'||menu.id==='audiences')?'<a class="btn-line em-mega__all-products" href="/solutions/">'+(menu.id==='solutions'?'Explore all solutions':'Explore solutions')+'</a>':'')+'</div>';
    }
    function magnet(){
      var c=['Save up to','30%<span>OFF</span>','on your next workspace.'];
      return '<div class="em-mega__magnets" role="group" aria-label="Workspace offers and featured property"><div class="em-mega__magnet"><div class="em-mega__offer-top">'+c[0]+'</div><div class="em-mega__discount">'+c[1]+'</div><p class="em-mega__copy">'+c[2]+'</p><a class="em-mega__talk" href="/enquiry/">Talk with us '+arrow+'</a></div><div class="em-mega__thought"><strong class="em-mega__thought-title">Jayanagar</strong><p class="em-mega__thought-copy">Bangalore, WE 1001</p><a class="em-mega__thought-link" href="/workspaces/">Explore property '+arrow+'</a></div></div>';
    }
    function desktopPanels(){
      return menus.map(function(menu){
        return '<div class="em-mega" id="em-mega-'+menu.id+'" hidden>'+intro(menu)+groups(menu,false)+magnet()+'</div>';
      }).join('');
    }
    function mobileGroups(){
      return menus.map(function(menu){
        return '<details class="em-mega-mobile"><summary>'+menu.label+chevron+'</summary><div class="em-mega-mobile__content">'+groups(menu,true)+magnet()+'</div></details>';
      }).join('');
    }

    var header = document.createElement('header');
    header.className = 'em-nav';
    header.id = 'we-global-nav';
    header.setAttribute('aria-label', 'Workspace by Emlen site navigation');
    header.innerHTML =
      '<a class="em-nav__brand" href="/" aria-label="Workspace by Emlen home">' +
        '<img src="/assets/img/workspace-by-emlen-d50fe795.png" alt="Workspace by Emlen" width="640" height="85" decoding="async">' +
      '</a>' +
      '<nav class="em-nav__links" aria-label="Explore pages">' +
        triggerLinks() +
      '</nav>' +
      '<div class="em-nav__actions">' +
        '<a class="em-nav__cta" href="/locations/"'+(path==='/locations/'?' aria-current="page"':'')+'>Find Office</a>' +
        '<a class="em-nav__call" href="https://hub.workspacebyemlen.com/book" target="_blank" rel="noopener noreferrer">Book Day Pass</a>' +
        '<button type="button" class="em-nav__toggle" aria-controls="em-nav-mobile-panel"' +
          ' aria-expanded="false" aria-label="Open navigation">' +
          '<span></span><span></span><span></span>' +
        '</button>' +
      '</div>' +
      desktopPanels() +
      '<div class="em-nav__mobile" id="em-nav-mobile-panel" hidden>' +
        '<span class="em-nav__eyebrow">EXPLORE WORKSPACE BY EMLEN</span>' +
        '<nav class="em-nav__mobile-pages" aria-label="Mobile page navigation">' +
          mobileGroups() +
        '</nav>' +
        '<div class="em-nav__mobile-actions">' +
          '<a class="em-nav__mobile-cta" href="/locations/"'+(path==='/locations/'?' aria-current="page"':'')+'>Find Office</a>' +
          '<a class="em-nav__mobile-call" href="https://hub.workspacebyemlen.com/book" target="_blank" rel="noopener noreferrer">Book Day Pass</a>' +
        '</div>' +
      '</div>';

    // Replace only the visual header once the shared header is ready.
    // Inert original stays in the DOM for legacy site-specific scripts.
    document.body.appendChild(header);

    // Add only activated CMS links. The public feed is read-only, same-origin,
    // and contains no draft content. Create text nodes, never inject CMS HTML.
    fetch('/_we_live/pages', {cache: 'no-store', credentials: 'omit'})
      .then(function(response){return response.ok ? response.json() : [];})
      .then(function(items){
        if (!Array.isArray(items) || items.length > 500) return;
        var menuIndex = menus.findIndex(function(menu){return menu.id === 'solutions';});
        var menu = menus[menuIndex];
        if (!menu || !Array.isArray(menu.groups)) return;
        var mobileMenus = header.querySelectorAll('.em-nav__mobile-pages > details');
        var mobile = mobileMenus[menuIndex];
        var mobileGroups = mobile ? mobile.querySelectorAll('.em-mega-mobile-category') : [];
        items.forEach(function(item){
          if (!item || typeof item.group !== 'string' ||
              typeof item.name !== 'string' || item.name.length > 200 ||
              typeof item.path !== 'string' ||
              !/^[/][a-z0-9-]+(?:[/][a-z0-9-]+)*[/]$/.test(item.path)) return;
          var index = menu.groups.findIndex(function(group){return group.id === item.group;});
          if (index < 0) return;
          var group = menu.groups[index];
          var desktop = header.querySelector('#em-sol-' + group.id);
          var mobileContent = mobileGroups[index] &&
            mobileGroups[index].querySelector('.em-mega-mobile__content');
          [desktop, mobileContent].forEach(function(container, i){
            if (!container) return;
            if (Array.from(container.querySelectorAll('a[href]')).some(
              function(link){return link.getAttribute('href') === item.path;})) return;
            var link = document.createElement('a');
            link.className = 'em-mega__item' + (i ? ' em-nav__mobile-link' : '');
            link.href = item.path;
            var strong = document.createElement('strong');
            strong.textContent = item.name;
            link.appendChild(strong);
            link.insertAdjacentHTML('beforeend', arrow);
            if (item.kind === 'Solution Category' && container.firstChild) {
              container.insertBefore(link, container.firstChild);
            } else container.appendChild(link);
          });
        });
      })
      .catch(function(){/* The bundled static menu remains fully usable. */});

    original.setAttribute('inert', '');
    original.setAttribute('aria-hidden', 'true');
    original.classList.add('em-nav-replaced');
    document.documentElement.classList.add('em-site-navigation-ready');

    var categoryButtons=Array.from(header.querySelectorAll('[data-solution-group]'));
    function activateCategory(button){
      categoryButtons.filter(function(b){return b.closest('.em-mega')===button.closest('.em-mega')}).forEach(function(b){b.setAttribute('aria-expanded',String(b===button));var products=document.getElementById(b.getAttribute('aria-controls'));if(products)products.hidden=b!==button;});
    }
    categoryButtons.forEach(function(button){
      button.addEventListener('pointerenter',function(e){if(e.pointerType==='mouse')activateCategory(button)});
      button.addEventListener('focus',function(){activateCategory(button)});
      button.addEventListener('click',function(){activateCategory(button)});
    });
    var triggers=Array.from(header.querySelectorAll('.em-nav__trigger'));
    var megaPanels=Array.from(header.querySelectorAll('.em-mega'));
    var activeTrigger=null;
    var pinnedTrigger=null;
    var hoverTimer;
    function setMega(id){
      activeTrigger=triggers.find(function(t){return t.dataset.mega===id;})||null;
      if(pinnedTrigger!==activeTrigger)pinnedTrigger=null;
      triggers.forEach(function(t){t.setAttribute('aria-expanded',String(t===activeTrigger));});
      megaPanels.forEach(function(p){p.hidden=p.id!=='em-mega-'+id;});
    }
    triggers.forEach(function(t){
      t.addEventListener('pointerenter',function(e){if(e.pointerType==='mouse'){clearTimeout(hoverTimer);setMega(t.dataset.mega);}});
      t.addEventListener('click',function(){
        if(pinnedTrigger===t){setMega(null);return;}
        setMega(t.dataset.mega);pinnedTrigger=t;
      });
      t.addEventListener('keydown',function(e){
        if(e.key==='ArrowDown'){e.preventDefault();setMega(t.dataset.mega);header.querySelector('#em-mega-'+t.dataset.mega+' a').focus();}
      });
    });
    header.addEventListener('pointerenter',function(){clearTimeout(hoverTimer);});
    header.addEventListener('pointerleave',function(e){if(e.pointerType==='mouse')hoverTimer=setTimeout(function(){if(!pinnedTrigger&&!header.contains(document.activeElement))setMega(null);},180);});
    header.addEventListener('focusout',function(e){if(!header.contains(e.relatedTarget))setMega(null);});
    document.addEventListener('pointerdown',function(e){if(!header.contains(e.target))setMega(null);});
    document.addEventListener('keydown',function(e){if(e.key==='Escape'&&activeTrigger){var t=activeTrigger;setMega(null);t.focus();}});
    header.addEventListener('click',function(e){if(e.target.closest('.em-mega a'))setMega(null);});
    window.addEventListener('resize',function(){if(innerWidth<=1180)setMega(null);},{passive:true});
    if(path==='/workspaces/'){
      var requested=new URLSearchParams(location.search).get('solution');
      if(requested)window.addEventListener('load',function(){
        var tab=Array.from(document.querySelectorAll('.we-solution-tab')).find(function(t){return t.dataset.category===requested;});
        if(tab){tab.click();var product=new URLSearchParams(location.search).get('product');if(product){var row=Array.from(document.querySelectorAll('.we-solution-row')).find(function(r){return r.querySelector('h3')?.textContent===product});if(row)row.scrollIntoView({block:'center',behavior:'instant'});}}
      },{once:true});
    }

    var toggle = header.querySelector('.em-nav__toggle');
    var panel = header.querySelector('.em-nav__mobile');
    function setMobile(open) {
      if(open)setMega(null);
      panel.hidden = !open;
      toggle.setAttribute('aria-expanded', String(open));
      toggle.setAttribute('aria-label', open ? 'Close navigation' : 'Open navigation');
      header.classList.toggle('em-nav--open', open);
    }

    toggle.addEventListener('click', function () {
      setMobile(panel.hidden);
      if (!panel.hidden) {
        var first = panel.querySelector('summary');
        if (first) first.focus({ preventScroll: true });
      }
    });
    panel.addEventListener('click', function (event) {
      if (event.target.closest('a[href]')) setMobile(false);
    });
    document.addEventListener('keydown', function (event) {
      if (event.key === 'Escape' && !panel.hidden) {
        setMobile(false);
        toggle.focus({ preventScroll: true });
      }
    });
    document.addEventListener('pointerdown', function (event) {
      if (!header.contains(event.target) && !panel.hidden) setMobile(false);
    });
    window.addEventListener('resize', function () {
      if (window.innerWidth > 1180 && !panel.hidden) setMobile(false);
    }, { passive: true });
  }

  document.addEventListener('click',function(event){
    var link=event.target.closest('a[href]');
    if(!link||event.button!==0||event.ctrlKey||event.metaKey||event.shiftKey||event.altKey)return;
    var href=link.getAttribute('href'),url=new URL(link.href,location.href);
    if(!(/^#(?:enquire|enquiry)$/.test(href)|| (url.origin===location.origin&&url.pathname==='/enquiry/')))return;
    if(location.pathname==='/enquiry/'&&url.pathname==='/enquiry/'&&!url.search)return;
    event.preventDefault();event.stopImmediatePropagation();
    var dest=new URL('/enquiry/',location.origin);
    if(url.pathname==='/enquiry/')dest.search=url.search;
    if(link.id==='dpCta')dest.searchParams.set('solution','day-pass');
    var interest=link.dataset.office||link.dataset.service;
    if(interest)dest.searchParams.set('interest',interest);
    if(link.dataset.service){var service=link.dataset.service.toLowerCase();if(service.includes('coworking'))dest.searchParams.set('solution','coworking');else if(/meeting|conference|interview|training/.test(service))dest.searchParams.set('solution','meeting');else if(/virtual|registration|answering/.test(service))dest.searchParams.set('solution','virtual-office');else dest.searchParams.set('solution','other');}
    if(['/locations/bangalore/','/locations/india/'].includes(location.pathname))dest.searchParams.set('city','Bangalore');
    if(location.pathname==='/locations/united-kingdom/')dest.searchParams.set('city','Birmingham');
    if(location.pathname==='/workspaces/'){dest.searchParams.set('city','Bangalore');dest.searchParams.set('property','Jayanagar');}
    if(location.pathname.startsWith('/solutions/managed-office/')){dest.searchParams.set('city','Bangalore');if(!dest.searchParams.has('solution'))dest.searchParams.set('solution','managed-office');}
    location.assign(dest.href);
  },true);

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', start, { once: true });
  } else {
    start();
  }
})();
