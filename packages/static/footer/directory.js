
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
})();
