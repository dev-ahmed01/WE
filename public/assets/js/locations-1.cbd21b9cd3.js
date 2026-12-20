(function(){
      var trigger=document.getElementById('weBrochureOpen'),template=document.getElementById('weBrochureTemplate'),dialog=null,closing=false,sending=false,previousOverflow='';
      function closeDialog(){
        if(!dialog||closing)return;closing=true;
        var current=dialog;current.classList.remove('is-visible');current.classList.add('is-closing');
        var finish=function(){if(dialog!==current)return;current.close();current.remove();dialog=null;closing=false;sending=false;document.body.style.overflow=previousOverflow;trigger.focus({preventScroll:true});};
        if(matchMedia('(prefers-reduced-motion: reduce)').matches){finish();return;}setTimeout(finish,220);
      }
      trigger.addEventListener('click',function(){
        if(dialog)return;
        document.body.appendChild(template.content.cloneNode(true));dialog=document.getElementById('weBrochureDialog');
        var current=dialog,form=current.querySelector('form'),status=current.querySelector('[role=status]'),pdf=current.querySelector('#weBrochurePdf'),submit=form.querySelector('[type=submit]');
        previousOverflow=document.body.style.overflow;document.body.style.overflow='hidden';current.showModal();
        requestAnimationFrame(function(){requestAnimationFrame(function(){if(dialog===current&&!closing)current.classList.add('is-visible');});});
        current.querySelector('.we-brochure-close').addEventListener('click',closeDialog);
        current.addEventListener('cancel',function(e){e.preventDefault();closeDialog();});
        current.addEventListener('click',function(e){if(e.target!==current)return;var r=current.getBoundingClientRect();if(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom)closeDialog();});
        form.addEventListener('submit',function(e){
          e.preventDefault();if(sending||closing||!form.reportValidity())return;
          if(!window.EmlenLead){status.hidden=false;status.textContent='Please try again or contact our team.';return;}
          var payload=Object.assign({source:'locations-consultation',location:document.getElementById('directoryLocation').selectedOptions[0]?.textContent||''},Object.fromEntries(new FormData(form)));payload.name=payload.name.trim();
          sending=true;submit.disabled=true;
          EmlenLead.deliver(EmlenLead.format(payload,'Hello Workspace by Emlen, I am looking for a workspace in a different location.'),payload,status).then(function(result){
            if(dialog!==current||closing)return;
            if(pdf){pdf.hidden=false;pdf.click();}
            if(result.mode==='api'){form.reset();status.textContent=pdf?'Thank you. Your brochure is ready to download.':'Thank you. Our team will be in touch shortly.';}
            else{status.textContent=pdf?'Your brochure is ready. Please press Send in WhatsApp to complete your enquiry.':'Please press Send in WhatsApp to complete your enquiry.';}
            status.hidden=false;
          }).catch(function(){}).finally(function(){if(dialog===current&&!closing){sending=false;submit.disabled=false;}});
        });
      });
    })();;
(function(){
  function init(){
    var city=document.getElementById('directoryLocation'),country=document.getElementById('directoryCountry'),empty=document.getElementById('directoryEmpty'),solution=document.getElementById('directorySolution');
    if(!city||!country||!empty||!solution)return;
    var groups=Array.from(document.querySelectorAll('.we-location-country'));
    var keys={bangalore:'india',bengaluru:'india',india:'india',birmingham:'uk',uk:'uk','location-jayanagar':'india','location-jp-nagar':'india','location-bannerghatta-road':'india','location-arekere':'india','location-birmingham':'uk'};
    var aliases={managed:'managed-office','managed-offices':'managed-office','one-person-office':'managed-office','one-person-offices':'managed-office','small-team-office':'managed-office','small-team-offices':'managed-office','large-team-office':'managed-office','large-team-offices':'managed-office','specialist-office':'managed-office',coworking:'coworking-solutions','dedicated-desk':'coworking-solutions','access-plans':'coworking-solutions','coworking-access-plans':'coworking-solutions','day-coworking':'day-pass','day-office':'day-pass','day-offices':'day-pass','part-time-office':'day-pass',meeting:'meeting-room','meeting-rooms':'meeting-room','conference-rooms':'meeting-room','interview-rooms':'meeting-room','training-rooms':'meeting-room','hourly-meetings':'meeting-room','event-space':'meeting-room','event-spaces':'meeting-room','private-offices':'private-office','business-address':'virtual-office','company-registration':'virtual-office','call-answering':'virtual-office','vo-pro-plans':'virtual-office','enterprise-gcc':'enterprise-solutions','full-floor-office':'enterprise-solutions','full-floor-offices':'enterprise-solutions','entire-building':'enterprise-solutions'};
    var controls=[], opened=null, reduce=matchMedia('(prefers-reduced-motion: reduce)');
    function close(focus){if(!opened)return;var item=opened;opened=null;item.panel.hidden=true;item.button.setAttribute('aria-expanded','false');item.field.classList.remove('is-open','opens-up');if(focus)item.button.focus();}
    function render(item){
      var select=item.select,selected=select.options[select.selectedIndex];
      item.value.textContent=selected?selected.text:'';
      item.button.disabled=select.disabled;
      item.button.setAttribute('aria-label',item.label+': '+item.value.textContent);
      item.panel.replaceChildren();
      Array.from(select.options).forEach(function(option){
        var choice=document.createElement('button');choice.type='button';choice.className='we-filter-option';choice.setAttribute('role','option');choice.setAttribute('aria-selected',String(option.selected));choice.tabIndex=-1;
        choice.textContent=option.text;
        choice.addEventListener('click',function(){select.value=option.value;close(true);select.dispatchEvent(new Event('change',{bubbles:true}));});
        item.panel.append(choice);
      });
    }
    function open(item,last){
      if(item.button.disabled)return;
      if(opened===item){close(true);return;}
      close(false);opened=item;item.panel.hidden=false;item.field.classList.add('is-open');item.button.setAttribute('aria-expanded','true');
      var rect=item.field.getBoundingClientRect(),spaceBelow=innerHeight-rect.bottom,spaceAbove=rect.top-110;
      if(spaceBelow<item.panel.offsetHeight+8&&spaceAbove>spaceBelow)item.field.classList.add('opens-up');
      var choices=Array.from(item.panel.children),target=last?choices[choices.length-1]:item.panel.querySelector('[aria-selected="true"]')||choices[0];
      if(target)target.focus({preventScroll:true});
      var bounds=item.panel.getBoundingClientRect();if(bounds.bottom>innerHeight||bounds.top<110)item.panel.scrollIntoView({block:bounds.top<110?'center':'end',behavior:reduce.matches?'instant':'smooth'});
    }
    [country,city,solution].forEach(function(select){
      var field=select.parentElement,label=field.querySelector('span').textContent;
      var button=document.createElement('button');button.type='button';button.className='we-filter-trigger';button.setAttribute('aria-haspopup','listbox');button.setAttribute('aria-expanded','false');button.setAttribute('aria-controls',select.id+'Options');
      button.innerHTML='<span class="we-filter-copy"><span class="we-filter-label"></span><span class="we-filter-value"></span></span><svg class="we-filter-chevron" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m6 9 6 6 6-6"/></svg>';
      button.querySelector('.we-filter-label').textContent=label;
      var panel=document.createElement('div');panel.id=select.id+'Options';panel.className='we-filter-panel';panel.hidden=true;panel.setAttribute('role','listbox');panel.setAttribute('aria-label',label);
      var item={select:select,field:field,label:label,button:button,panel:panel,value:button.querySelector('.we-filter-value')};controls.push(item);
      field.append(button,panel);field.classList.add('is-enhanced');select.tabIndex=-1;select.setAttribute('aria-hidden','true');
      button.addEventListener('click',function(){open(item,false);});
      button.addEventListener('keydown',function(e){if(e.key==='ArrowDown'||e.key==='ArrowUp'){e.preventDefault();open(item,e.key==='ArrowUp');}});
      panel.addEventListener('keydown',function(e){
        var choices=Array.from(panel.children),i=choices.indexOf(document.activeElement),next;
        if(e.key==='Escape'){e.preventDefault();close(true);return;}
        if(e.key==='Tab'){close(true);return;}
        if(e.key==='ArrowDown')next=Math.min(i+1,choices.length-1);else if(e.key==='ArrowUp')next=Math.max(i-1,0);else if(e.key==='Home')next=0;else if(e.key==='End')next=choices.length-1;else if(e.key.length===1&&!e.ctrlKey&&!e.metaKey&&e.key!==' '){next=choices.findIndex(function(n,j){return j>i&&n.textContent.toLowerCase().startsWith(e.key.toLowerCase());});if(next<0)next=choices.findIndex(function(n){return n.textContent.toLowerCase().startsWith(e.key.toLowerCase());});}
        if(next>=0){e.preventDefault();choices[next].focus();}
      });
    });
    document.addEventListener('pointerdown',function(e){if(opened&&!opened.field.contains(e.target))close(false);});
    document.addEventListener('focusin',function(e){if(opened&&!opened.field.contains(e.target))close(false);});
    function cities(selected){
      city.replaceChildren(new Option(country.value?'All cities':'Select country first',''));
      if(country.value)city.add(new Option(country.value==='india'?'Bangalore':'Birmingham',country.value));
      city.disabled=!country.value;
      city.value=selected===country.value?selected:'';
    }
    function animate(card){if(!reduce.matches&&card.animate)card.animate([{opacity:.4,transform:'translateY(12px)'},{opacity:1,transform:'translateY(0)'}],{duration:320,easing:'cubic-bezier(.2,.7,.2,1)'});}
    var observer='IntersectionObserver' in window?new IntersectionObserver(function(entries){entries.forEach(function(e){if(e.isIntersecting){animate(e.target);observer.unobserve(e.target);}});},{threshold:.12}):null;
    function update(interactive){
      var total=0;
      groups.forEach(function(group){
        var show=(!country.value||group.dataset.country===country.value)&&(!city.value||group.dataset.country===city.value);
        var visible=0;
        group.querySelectorAll('.lk').forEach(function(card){var wasHidden=card.hidden;card.hidden=!show||!!solution.value&&!(card.dataset.solutions||'').split(' ').includes(solution.value);if(!card.hidden){visible++;if(interactive&&wasHidden)animate(card);}});
        group.hidden=visible===0;total+=visible;
      });
      empty.hidden=total!==0;controls.forEach(render);
    }
    function fromUrl(){
      close(false);
      var url=new URL(location.href),requested=url.searchParams.get('location')||url.hash.slice(1),requestedCity=keys[requested]||'';
      country.value=keys[url.searchParams.get('country')]||requestedCity;
      cities(requestedCity);
      var s=url.searchParams.get('solution')||'';
      solution.value=aliases[s]||s;
      if(solution.selectedIndex<0)solution.value='';
      update(false);
    }
    function changed(){
      var url=new URL(location.href);url.hash='';
      if(country.value)url.searchParams.set('country',country.value);else url.searchParams.delete('country');
      if(city.value)url.searchParams.set('location',city.value==='uk'?'birmingham':'bangalore');else url.searchParams.delete('location');
      if(solution.value)url.searchParams.set('solution',solution.value);else url.searchParams.delete('solution');
      history.replaceState(null,'',url);update(true);
    }
    country.addEventListener('change',function(){cities('');changed();});
    city.addEventListener('change',changed);
    solution.addEventListener('change',changed);
    window.addEventListener('hashchange',fromUrl);window.addEventListener('popstate',fromUrl);fromUrl();
    if(observer)groups.forEach(function(group){group.querySelectorAll('.lk').forEach(function(card){observer.observe(card);});});
  }
  if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',init,{once:true});else init();
})();;