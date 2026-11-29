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

  // Existing administrative sign-in. No separate member portal is configured in this site.
  var login = 'https://admin.workspacebyemlen.co.uk/';
  var findOffice = '/workspaces/#solutions';
  var chevron = '<svg aria-hidden="true" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"><path d="m4 6 4 4 4-4"/></svg>';
  var userIcon = '<svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"><circle cx="12" cy="8" r="3.5"/><path d="M5 20v-2a7 7 0 0 1 14 0v2"/></svg>';
  var menus = [
    {id:'locations',label:'Locations',intro:'Find a workspace closer to you.',groups:[
      {title:'South Bengaluru',links:[['Jayanagar','/#location-jayanagar','Explore Jayanagar 3rd Block'],['JP Nagar','/#location-jp-nagar','Explore JP Nagar']]},
      {title:'More locations',links:[['Bannerghatta Road','/#location-bannerghatta-road','Explore Bannerghatta Road'],['Arekere','/#location-arekere','Explore Arekere']]}],action:['View all locations','/#locations']},
    {id:'solutions',label:'Workspace solutions',intro:'The right space for the way you work.',groups:[
      {title:'Office space',links:[['Managed Offices','/managed-office/south-bangalore/','Move-in ready private offices'],['One-Person Office','/managed-office/one-person-office/','A dedicated space of your own']]},
      {title:'Flexible workspaces',links:[['Coworking','/workspaces/?solution=Coworking#solutions','Flexible shared workspaces'],['Meeting Rooms','/workspaces/?solution=Meeting%20Rooms#solutions','Space to meet and collaborate'],['Additional solutions','/workspaces/?solution=Additional#solutions','Explore additional workspace options']]}],action:['Explore all solutions','/workspaces/#solutions']},
    {id:'audiences',label:'Who we serve',intro:'Workspace for every stage of your business.',groups:[
      {title:'Individuals & small teams',links:[['Freelancers & independent professionals','/managed-office/one-person-office/','A place to focus'],['Startups & small businesses','/managed-office/south-bangalore/','Ready-to-use offices for your team']]},
      {title:'Growing organisations',links:[['Growing teams','/managed-office/south-bangalore/','Flexible space as your team grows'],['Established businesses','/workspaces/#solutions','Explore workspace options for your business']]}],action:['Find your fit','/#find-fit']}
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
          return '<a class="em-mega__item'+(mobile?' em-nav__mobile-link':'')+'" href="'+link[1]+'"><strong>'+link[0]+'</strong><span>'+link[2]+'</span></a>';
        }).join('')+'</div>';
      }).join('');
    }
    function desktopPanels(){
      return menus.map(function(menu){
        var title=menu.id==='locations'?'Find<br>a workspace<br>closer<br>to you':menu.intro;
        var action=menu.id==='locations'?'':'<a class="em-mega__all" href="'+menu.action[1]+'">'+menu.action[0]+' <span aria-hidden="true">→</span></a>';
        return '<div class="em-mega" id="em-mega-'+menu.id+'" hidden><div class="em-mega__intro"><div class="em-mega__title">'+title+'</div>'+action+'</div>'+groups(menu,false)+'</div>';
      }).join('');
    }
    function mobileGroups(){
      return menus.map(function(menu){
        return '<details class="em-mega-mobile"><summary>'+menu.label+chevron+'</summary><div class="em-mega-mobile__content">'+groups(menu,true)+'<a class="em-mega__all" href="'+menu.action[1]+'">'+menu.action[0]+'</a></div></details>';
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
        '<a class="em-nav__cta" href="' + findOffice + '">Find Office</a>' +
        '<a class="em-nav__call em-nav__login" href="' + login + '">' + userIcon + '<span>Login</span></a>' +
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
          '<a class="em-nav__mobile-cta" href="' + findOffice + '">Find Office</a>' +
          '<a class="em-nav__mobile-call" href="' + login + '">' + userIcon + 'Login</a>' +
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
