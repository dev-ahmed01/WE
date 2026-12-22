(()=>{'use strict';
const selector='[data-card-variant="quadrant"] .we-hl__card';
const cards=[...document.querySelectorAll(selector)];
let touchMode=false;
function origin(card,event){
 const r=card.getBoundingClientRect();
 const x=event?Math.max(0,Math.min(r.width,event.clientX-r.left)):r.width/2;
 const y=event?Math.max(0,Math.min(r.height,event.clientY-r.top)):r.height/2;
 card.style.setProperty('--we-fill-x',x+'px');
 card.style.setProperty('--we-fill-y',y+'px');
 card.style.setProperty('--we-fill-size',(2*Math.hypot(Math.max(x,r.width-x),Math.max(y,r.height-y))+8)+'px');
}
document.addEventListener('pointerdown',event=>{
 touchMode=event.pointerType==='touch';
 if(touchMode&&!event.target.closest(selector))cards.forEach(card=>card.classList.remove('is-active'));
});
cards.forEach(card=>{
 card.addEventListener('pointerenter',event=>{if(event.pointerType!=='touch')origin(card,event)});
 card.addEventListener('pointerleave',event=>{if(event.pointerType!=='touch')origin(card,event)});
 card.addEventListener('pointerdown',event=>{if(event.pointerType==='touch')origin(card,event)});
 card.addEventListener('focus',()=>{if(card.matches(':focus-visible'))origin(card)});
 card.addEventListener('click',()=>{
  if(!touchMode)return;
  const active=card.classList.contains('is-active');
  cards.forEach(item=>item.classList.remove('is-active'));
  if(!active)card.classList.add('is-active');
 });
});
})();;
(()=>{const grid=document.querySelector('#homeHighlights');if(!grid)return;[...grid.querySelectorAll('.we-hl__card')].forEach(c=>{const set=e=>{const r=c.getBoundingClientRect();c.style.setProperty('--mx',(e.clientX-r.left)+'px');c.style.setProperty('--my',(e.clientY-r.top)+'px')};c.addEventListener('pointerenter',set);c.addEventListener('pointerleave',set)});})();;
(function(){
  document.querySelectorAll('.we-footer-directory').forEach(function(directory){
    const tabs=Array.from(directory.querySelectorAll('[role="tab"]'));
    const panels=Array.from(directory.querySelectorAll('[role="tabpanel"]'));
    if(!tabs.length||tabs.length!==panels.length)return;
    function select(index,focus){
      tabs.forEach(function(tab,i){
        tab.setAttribute('aria-selected',String(i===index));
        tab.tabIndex=i===index?0:-1;
        panels[i].hidden=i!==index;
      });
      if(focus)tabs[index].focus();
    }
    tabs.forEach(function(tab,i){
      tab.addEventListener('click',function(){select(i,false);});
      tab.addEventListener('keydown',function(event){
        let next=i;
        if(event.key==='ArrowRight')next=(i+1)%tabs.length;
        else if(event.key==='ArrowLeft')next=(i+tabs.length-1)%tabs.length;
        else if(event.key==='Home')next=0;
        else if(event.key==='End')next=tabs.length-1;
        else return;
        event.preventDefault();select(next,true);
      });
    });
    select(0,false);
    directory.classList.add('we-footer-ready');
  });
})();

// Add only activated CMS links, mirroring the same read-only, same-origin
// feed the shared navigation script consumes (see navigation.js and
// Dashboard-WE's dynamic_pages.py::dynamic_navigation, the single registry
// both read from). A published Solution page is sorted into its own
// category column -- the same "Offices" / "Coworking" / "Meeting & events" /
// "Virtual office" lists the hand-authored links already live in, found via
// each list's data-we-footer-group attribute -- so it shows up exactly
// where a visitor would expect it, not in an undifferentiated pile. Only a
// category with no footer column of its own (Enterprise, On Demand,
// Other Locations) falls back to the generic #we-footer-cms-solutions
// "More" group, so nothing is ever silently dropped. Property pages are
// appended to the existing Workspaces list. Everything here is additive --
// the hand-authored static links are never touched or removed -- and a page
// never links to itself in its own footer.
(function(){
  var solutionsMore=document.getElementById('we-footer-cms-solutions');
  var propertiesList=document.getElementById('we-footer-properties-list');
  var categoryLists={};
  document.querySelectorAll('[data-we-footer-group]').forEach(function(ul){
    categoryLists[ul.getAttribute('data-we-footer-group')]=ul;
  });
  if(!solutionsMore&&!propertiesList&&!Object.keys(categoryLists).length)return;
  var here=location.pathname;
  fetch('/_we_live/pages',{cache:'no-store',credentials:'omit'})
    .then(function(response){return response.ok?response.json():[];})
    .then(function(items){
      if(!Array.isArray(items)||items.length>500)return;
      var solutionsUl=solutionsMore&&solutionsMore.querySelector('ul');
      var addedSolutions=false;
      items.forEach(function(item){
        if(!item||typeof item.name!=='string'||item.name.length>200||
           typeof item.path!=='string'||
           !/^[/][a-z0-9-]+(?:[/][a-z0-9-]+)*[/]$/.test(item.path))return;
        if(item.path===here)return; // never link a page to itself
        var isSolution=item.kind==='Solution'||item.kind==='Solution Category';
        var target=isSolution?(categoryLists[item.group]||solutionsUl):
          item.kind==='Property'?propertiesList:null;
        if(!target)return;
        if(Array.from(target.querySelectorAll('a[href]')).some(
          function(link){return link.getAttribute('href')===item.path;}))return;
        var li=document.createElement('li');
        var a=document.createElement('a');
        a.href=item.path;
        a.textContent=item.name;
        li.appendChild(a);
        target.appendChild(li);
        if(target===solutionsUl)addedSolutions=true;
      });
      if(addedSolutions&&solutionsMore)solutionsMore.hidden=false;
    })
    .catch(function(){/* The bundled static footer remains fully usable. */});
})();;
/* Shared visual refinements: keep non-action controls and page-specific content intact. */
(()=>{
  const ns='http://www.w3.org/2000/svg', path='M9 5l7 7-7 7';
  const actions='a.solid-btn,a.btn-red,a.btn-yellow,a.we-btn--red,a.btn-line,a.we-btn--line,.em-nav__cta,.em-nav__mobile-cta,.hero .actions .button:first-child,.callback-btn,.submit-btn,.form-submit,.we-form button[type=submit],.lk-c,.dp a,.we-am__more,.we-pop__cta,.we-lc__cta,.ticket-unlock,.sol-link,.cz-cta,.consult-call,.lm-cta,.location-card,.other-pill,.office-tile';
  function icon(){
    const svg=document.createElementNS(ns,'svg'),p=document.createElementNS(ns,'path');
    for(const [k,v] of Object.entries({class:'we-action-chevron','aria-hidden':'true',focusable:'false',viewBox:'0 0 24 24',fill:'none',stroke:'currentColor','stroke-width':'2.8','stroke-linecap':'round','stroke-linejoin':'round'}))svg.setAttribute(k,v);
    p.setAttribute('d',path);svg.append(p);return svg;
  }
  function polish(el){
    if(el.closest('.em-nav-replaced')||el.matches('[inert]'))return;
    if(el.querySelector('svg.we-action-chevron,svg path[d="M9 5l7 7-7 7"]'))return;
    if(/sending|could not send|try again/i.test(el.textContent)&&el.matches('button[type=submit]'))return;
    const slots=el.querySelectorAll('.arr,.round-arrow,.pill-arr,.office-arrow,span[aria-hidden=true]');
    for(const slot of slots){
      if(/^[\s↗→➜›]+$/.test(slot.textContent)&&slot.textContent.trim()){
        slot.replaceChildren(icon());return;
      }
    }
    for(const s of el.querySelectorAll('svg')){
      const p=s.querySelector('path');
      if(p&&(/M7 17L17 7|M5 12h14M13 6|M9\.5 5\.5L16 12|M5 12h14|M7 17[L ]17 7/i.test(p.getAttribute('d')||''))){
        s.replaceWith(icon());return;
      }
    }
    for(const node of [...el.childNodes]){
      if(node.nodeType===Node.TEXT_NODE&&/[↗→➜›]/.test(node.textContent)){
        node.textContent=node.textContent.replace(/[↗→➜›]/g,'').trimEnd();
        el.append(icon());return;
      }
    }
    // Do not replace illustrations, card imagery, or meaningful standalone icons.
    if(el.matches('.location-card,.office-tile,.other-pill')||el.querySelector('svg'))return;
    el.append(icon());
  }
  const run=()=>document.querySelectorAll(actions).forEach(polish);
  let frame;
  const schedule=()=>{cancelAnimationFrame(frame);frame=requestAnimationFrame(run)};
  run();
  new MutationObserver(records=>{
    if(records.some(r=>r.type==='childList'&&(r.target.closest?.(actions)||[...r.addedNodes].some(n=>n.nodeType===1&&(n.matches(actions)||n.querySelector(actions))))))schedule();
  }).observe(document.body,{subtree:true,childList:true});
  // Workspaces starts with the H1; measure its visible lettering, not its box.
  // Home and One Person Office deliberately have different approved hero compositions.
  const hero=document.querySelector('#top.hp-b'),heroHeading=hero?.querySelector('h1'),nav=document.querySelector('.em-nav');
  const oneHero=document.querySelector('#home.hero-section:has(.hero-panel)'),onePhoto=oneHero?.querySelector('.hero-photo');
  const panel=document.querySelector('.we-form-main')?.closest('.we-form-panel');
  const layout=panel?.closest('.eq-w,.enquiry-grid,.why-layout');
  const sticky=layout?.querySelector(':scope > .glass-area')||panel;
  function measure(){
    if(!nav)return;
    const bottom=nav.getBoundingClientRect().bottom;
    document.documentElement.style.setProperty('--we-sticky-top',(bottom+20)+'px');
    if(hero&&heroHeading){
      const s=getComputedStyle(heroHeading),ctx=document.createElement('canvas').getContext('2d');
      ctx.font=s.fontWeight+' '+s.fontSize+' '+s.fontFamily;
      const label=s.textTransform==='uppercase'?heroHeading.textContent.trim().toUpperCase():heroHeading.textContent.trim();
      const m=ctx.measureText(label),line=parseFloat(s.lineHeight);
      const ink=Number.isFinite(m.fontBoundingBoxAscent)&&Number.isFinite(m.fontBoundingBoxDescent)?Math.max(0,(line-m.fontBoundingBoxAscent-m.fontBoundingBoxDescent)/2+m.fontBoundingBoxAscent-m.actualBoundingBoxAscent):5;
      const gap=heroHeading.getBoundingClientRect().top+scrollY-bottom+ink;
      const current=parseFloat(getComputedStyle(hero).paddingTop)||0;
      if(Math.abs(gap-80)>.5)hero.style.setProperty('--we-workspaces-hero-top',(current+80-gap)+'px');
      hero.dataset.visibleNavGap=String(Math.round((heroHeading.getBoundingClientRect().top+scrollY-bottom+ink)*10)/10);
    }
    if(oneHero&&onePhoto){
      // Align the top of the visual composition (the photo), not the
      // centered text inside its deliberately overlapping glass panel.
      const gap=onePhoto.getBoundingClientRect().top+scrollY-bottom;
      const current=parseFloat(getComputedStyle(oneHero).paddingTop)||0;
      if(Math.abs(gap-80)>.5)oneHero.style.setProperty('--we-one-person-hero-top',(current+80-gap)+'px');
      oneHero.dataset.visibleNavGap=String(Math.round((onePhoto.getBoundingClientRect().top+scrollY-bottom)*10)/10);
    }
    if(layout&&sticky&&panel){
      layout.classList.add('we-enquiry-layout');
      layout.closest('section')?.classList.add('we-enquiry-section');
      const workspaces=!!hero,onePerson=!!document.querySelector('#officeEnquiry');
      // The WE 1001 workspaces page enquiry form stays in normal flow with no
      // internal scroll area, per client request; other pages keep their sticky panel.
      sticky.classList.toggle('we-sticky-enquiry',innerWidth>=1101&&!workspaces);
      sticky.style.setProperty('--we-enquiry-panel-height',panel.getBoundingClientRect().height+'px');
      // Preserve a small sticky travel distance even when the optional enquiry
      // fields are taller than the left-side business cards.
      if(workspaces&&innerWidth>=1101)layout.style.setProperty('--we-enquiry-height',(panel.getBoundingClientRect().height+48)+'px');
      if(onePerson&&innerWidth>=1101)layout.style.setProperty('--we-one-person-enquiry-height',(sticky.getBoundingClientRect().height+48)+'px');
    }
  }
  // Navigation is injected before these page scripts; also handle late font loads.
  const observer=new ResizeObserver(measure);
  if(nav)observer.observe(nav);
  if(heroHeading)observer.observe(heroHeading);
  if(onePhoto)observer.observe(onePhoto);
  if(panel)observer.observe(panel);
  addEventListener('resize',measure,{passive:true});
  document.fonts?.ready.then(measure);document.fonts?.addEventListener('loadingdone',measure);
  measure();
})();;
(function(){
  function setup(){
    const tags=[...document.querySelectorAll('button.hero-amenity')];
    function open(tag){tags.forEach(t=>t.setAttribute('aria-expanded',String(t===tag)));}
    function close(tag){tag.setAttribute('aria-expanded','false');}
    const pressed=new WeakMap();
    tags.forEach(tag=>{
      tag.addEventListener('pointerdown',e=>{pressed.set(tag,{type:e.pointerType,expanded:tag.getAttribute('aria-expanded')==='true'});});
      tag.addEventListener('pointercancel',()=>pressed.delete(tag));
      tag.addEventListener('pointerenter',e=>{if(e.pointerType==='mouse'&&matchMedia('(hover:hover)').matches)open(tag);});
      tag.addEventListener('pointerleave',e=>{if(e.pointerType!=='touch'&&!tag.matches(':focus-visible'))close(tag);});
      tag.addEventListener('focus',()=>{if(!pressed.has(tag)&&tag.matches(':focus-visible'))open(tag);});
      tag.addEventListener('blur',()=>{if(!tag.matches(':hover')||!matchMedia('(hover:hover)').matches)close(tag);});
      tag.addEventListener('click',e=>{const press=pressed.get(tag);pressed.delete(tag);if((press?.type||e.pointerType)==='mouse'&&matchMedia('(hover:hover)').matches){open(tag);return;}const expanded=press?press.expanded:tag.getAttribute('aria-expanded')==='true';if(expanded)close(tag);else open(tag);});
      tag.addEventListener('keydown',e=>{if(e.key==='Escape'){close(tag);e.stopPropagation();}});
    });
    document.addEventListener('pointerdown',e=>{if(!e.target.closest('.hero-amenity'))tags.forEach(close);});
  }
  if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',setup,{once:true});else setup();
})();;