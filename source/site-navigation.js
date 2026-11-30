/* Workspace by Emlen | primary cross-page navigation
 * Four page routes, translucent liquid-glass surface, accessible mobile panel.
 * Keeps all original page sections, source markup and animation bindings intact.
 */
(function () {
  'use strict';

  var pages = [
    { path: '/', label: 'Home' },
    { path: '/workspaces/', label: 'Workspaces' },
    { path: '/managed-office/south-bangalore/', label: 'Managed Offices' },
    { path: '/managed-office/one-person-office/', label: 'One-Person Office' }
  ];

  var byPage = {
    '/': { original: 'header.nav', enquire: '#enquire' },
    '/workspaces/': { original: 'header.we-nav', enquire: '#enquiry' },
    '/managed-office/south-bangalore/': { original: 'nav.nav', enquire: '#enquiry' },
    '/managed-office/one-person-office/': { original: 'header.site-nav', enquire: '#enquiry' },
    '/legal/': { original: 'header.legal-original', enquire: '/workspaces/#enquiry' }
  };

  // Public contact number is already used by the site's existing Call now links.
  var phone = 'tel:+919814953954';
  var phoneIcon = '<svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round">' +
    '<path d="M22 16.9v3a2 2 0 0 1-2.2 2A19.7 19.7 0 0 1 3 5.2 2 2 0 0 1 5 3h3a2 2 0 0 1 2 1.7l.5 2.9a2 2 0 0 1-.6 1.8L8.4 11a16 16 0 0 0 4.6 4.6l1.6-1.5a2 2 0 0 1 1.8-.6l2.9.5a2 2 0 0 1 1.7 2.9Z"/>' +
    '</svg>';
  var chevron = '<svg aria-hidden="true" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"><path d="m4 6 4 4 4-4"/></svg>';
  var arrow = '<svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="M4 12h15m-6-6 6 6-6 6"/></svg>';
  var rightChevron = '<svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="m9 5 7 7-7 7"/></svg>';
  var tagIcon = '<svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"><path d="M20 13 13 20a2 2 0 0 1-3 0L3 13V3h10l7 7a2 2 0 0 1 0 3Z"/><circle cx="8" cy="8" r="1.2"/></svg>';
  var menus = [
    {id:'locations',label:'Locations',description:'Find a workspace closer to where you want to be.',href:'/workspaces/',groups:[
      {title:'United Kingdom',links:[['Birmingham','/workspaces/#enquiry']]},
      {title:'India',links:[['Bangalore','/workspaces/']]}],
      offer:['Save up to','30%<span>OFF</span>','on your next workspace.','Selected plans · Subject to availability and terms.']},
    {id:'solutions',label:'Workspace solutions',description:'The right space for every way you work.',href:'/workspaces/#solutions',groups:[
      {title:'Office spaces',links:[['Managed Offices','/managed-office/south-bangalore/'],['Private Offices','/managed-office/south-bangalore/'],['One-Person Office','/managed-office/one-person-office/']]},
      {title:'Flexible workspaces',links:[['Coworking','/workspaces/?solution=Coworking#solutions'],['Meeting Rooms','/workspaces/?solution=Meeting%20Rooms#solutions'],['Event Space','/workspaces/?solution=Additional#solutions'],['Day Pass','/workspaces/?solution=Additional#solutions'],['Virtual Office','/workspaces/?solution=Additional#solutions']]}],
      offer:['Find your perfect fit','The right space.<br><em>Less overhead.</em>','Explore options that work for your budget.','']},
    {id:'audiences',label:'Who we serve',description:'Workspaces built around you, and the people you work with.',href:'/workspaces/#solutions',groups:[
      {title:'Individuals & small teams',links:[['Freelancers & professionals','/managed-office/one-person-office/'],['Startups & small businesses','/managed-office/south-bangalore/']]},
      {title:'Growing organisations',links:[['Growing teams','/managed-office/south-bangalore/'],['Established businesses','/workspaces/#solutions']]}],
      offer:['Make room for growth','Your team.<br><em>Your space.</em>','Find a workspace that fits the way you work.','']}
  ];

  function start() {
    var path = window.location.pathname.replace(/\/index\.html$/, '/');
    if (path !== '/' && !path.endsWith('/')) path += '/';
    // All standalone legal policies inherit the legal directory's shared header.
    var config = byPage[path] || (path.indexOf('/legal/') === 0 ? byPage['/legal/'] : null);
    if (!config) return;

    var original = document.querySelector(config.original);
    var brand = original && original.querySelector('a img');
    if (!original || !brand || !brand.getAttribute('src')) return;

    function triggerLinks() {
      return menus.map(function(menu){
        var active=menu.id==='solutions'&&path.indexOf('/managed-office/')===0;
        return '<button type="button" class="em-nav__link em-nav__trigger'+(active?' is-current':'')+'" data-mega="'+menu.id+'" aria-expanded="false" aria-controls="em-mega-'+menu.id+'">'+menu.label+chevron+'</button>';
      }).join('');
    }
    function groups(menu,mobile){
      return menu.groups.map(function(group){
        return '<div class="em-mega__group"><div class="em-mega__label">'+group.title+'</div>'+group.links.map(function(link){
          return '<a class="em-mega__item'+(mobile?' em-nav__mobile-link':'')+'" href="'+link[1]+'"><strong>'+link[0]+'</strong>'+rightChevron+'</a>';
        }).join('')+'</div>';
      }).join('');
    }
    function intro(menu){
      return '<div class="em-mega__intro"><a class="em-mega__title" href="'+menu.href+'">'+menu.label+arrow+'</a><p>'+menu.description+'</p></div>';
    }
    function magnet(menu){
      var c=menu.offer;
      return '<div class="em-mega__magnet'+(menu.id==='locations'?'':' em-mega__magnet--alt')+'"><div class="em-mega__ticket"><div class="em-mega__offer-top">'+c[0]+tagIcon+'</div><div class="em-mega__discount">'+c[1]+'</div><p class="em-mega__copy">'+c[2]+'</p><div class="em-mega__perforation"></div><a class="em-mega__talk" href="'+config.enquire+'">Talk with us '+arrow+'</a></div>'+(c[3]?'<p class="em-mega__note">'+c[3]+'</p>':'')+'</div>';
    }
    function desktopPanels(){
      return menus.map(function(menu){
        return '<div class="em-mega" id="em-mega-'+menu.id+'" hidden>'+intro(menu)+groups(menu,false)+magnet(menu)+'</div>';
      }).join('');
    }
    function mobileGroups(){
      return menus.map(function(menu){
        return '<details class="em-mega-mobile"><summary>'+menu.label+chevron+'</summary><div class="em-mega-mobile__content">'+groups(menu,true)+magnet(menu)+'</div></details>';
      }).join('');
    }

    var header = document.createElement('header');
    header.className = 'em-nav';
    header.id = 'we-global-nav';
    header.setAttribute('aria-label', 'Workspace by Emlen site navigation');
    header.innerHTML =
      '<a class="em-nav__brand" href="/" aria-label="Workspace by Emlen home">' +
        '<span class="em-nav__wordmark" aria-hidden="true"><span class="em-nav__wordmark-name">workspace</span><span>by emlen</span><span class="em-nav__tm">TM</span></span>' +
      '</a>' +
      '<nav class="em-nav__links" aria-label="Explore pages">' +
        triggerLinks() +
      '</nav>' +
      '<div class="em-nav__actions">' +
        '<a class="em-nav__call" href="' + phone + '" aria-label="Call Workspace by Emlen">' +
          phoneIcon + '<span>Call now</span></a>' +
        '<a class="em-nav__cta" href="' + config.enquire + '">Enquire now</a>' +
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
          '<a class="em-nav__mobile-call" href="' + phone + '">' + phoneIcon + 'Call now</a>' +
          '<a class="em-nav__mobile-cta" href="' + config.enquire + '">Enquire now</a>' +
        '</div>' +
      '</div>';

    // Replace only the visual header once the shared header is ready.
    // Inert original stays in the DOM for legacy site-specific scripts.
    document.body.appendChild(header);
    original.setAttribute('inert', '');
    original.setAttribute('aria-hidden', 'true');
    original.classList.add('em-nav-replaced');
    document.documentElement.classList.add('em-site-navigation-ready');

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
        if(tab)tab.click();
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

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', start, { once: true });
  } else {
    start();
  }
})();
