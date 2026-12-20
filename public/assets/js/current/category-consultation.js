/* we-independent-consultation */
(()=> {
 const d=document.getElementById('speak-dialog'),f=document.getElementById('speak-form'),status=document.getElementById('speak-status');
 if(!d||!f||d.dataset.ready==='true')return;
 let trigger=null,closing=false,sending=false,previousOverflow='',offer=false;
 const field=name=>f.elements.namedItem(name);
 function open(button){
   if(d.open||closing||sending)return;
   trigger=button;offer=button.id==='unlock-offer';
   d.dataset.activation=button.id;
   HTMLFormElement.prototype.reset.call(f);status.hidden=true;status.textContent='';
   document.getElementById('speak-kicker').textContent=offer?'SPECIAL OFFER':'OFFICE CONSULTATION';
   document.getElementById('speak-title').textContent=offer?'Unlock your office offer':'Book a consultation';

   previousOverflow=document.body.style.overflow;
   d.showModal();d.dataset.activation='opened:'+button.id;document.body.style.overflow='hidden';
   requestAnimationFrame(()=>requestAnimationFrame(()=>{if(d.open&&!closing)d.classList.add('is-visible')}));
 }
 function close(){
   if(!d.open||closing)return;closing=true;d.classList.remove('is-visible');
   const finish=()=>{if(d.open)d.close();closing=false};
   if(matchMedia('(prefers-reduced-motion: reduce)').matches)finish();else setTimeout(finish,220);
 }
 // Delegate in the capture phase so older anchor and scroll handlers
 // cannot intercept these two dedicated lead actions.
 document.querySelectorAll('#open-speak,#unlock-offer').forEach(button=>{
   button.setAttribute('aria-haspopup','dialog');
   button.addEventListener('click',e=>{
     e.preventDefault();e.stopImmediatePropagation();
     try{open(button)}catch(error){d.dataset.activation='error:'+error.message;console.error('Consultation dialog:',error);throw error}
   },true);
 });
 document.getElementById('speak-close').addEventListener('click',close);
 d.addEventListener('cancel',e=>{e.preventDefault();close()});
 d.addEventListener('click',e=>{if(e.target===d){const r=d.getBoundingClientRect();if(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom)close()}});
 d.addEventListener('close',()=>{d.classList.remove('is-visible');document.body.style.overflow=previousOverflow;trigger?.focus({preventScroll:true})});
 f.addEventListener('submit',async e=>{
   e.preventDefault();if(sending||closing||!f.reportValidity())return;
   const payload=Object.assign({source:offer?'one-person-unlock-offer':'category-consultation'},Object.fromEntries(new FormData(f)));
   payload.name=payload.name.trim();payload.workspaceType='Managed office';
   if(offer){payload.office='One Person Office';payload.offer='1 month rent free';}
   const submit=f.querySelector('button[type=submit]');sending=true;submit.disabled=true;
   try{const result=await EmlenLead.deliver(EmlenLead.format(payload,'Hello Workspace by Emlen, I would like to discuss my office options.'),payload,status);if(result.mode==='api')f.reset();}
   catch(err){status.hidden=false;status.textContent='We could not send your request. Please try again or call +91 98149 53954.'}
   finally{sending=false;submit.disabled=false}
 });
 d.dataset.ready='true';
})();
(()=>{const copy=document.querySelector('#top.hero .copy'),nav=document.querySelector('.em-nav'),sub=copy?.querySelector('.eyebrow');if(!copy||!nav||!sub)return;let frame;const measure=()=>{cancelAnimationFrame(frame);frame=requestAnimationFrame(()=>{const navBottom=nav.getBoundingClientRect().bottom;document.documentElement.style.setProperty('--managed-enquiry-sticky-top',(navBottom+20)+'px');const e=sub;const s=getComputedStyle(e),ctx=document.createElement('canvas').getContext('2d');ctx.font=s.fontWeight+' '+s.fontSize+' '+s.fontFamily;let label=e.textContent.trim();if(s.textTransform==='uppercase')label=label.toUpperCase();else if(s.textTransform==='lowercase')label=label.toLowerCase();const m=ctx.measureText(label),line=parseFloat(s.lineHeight);const ink=Number.isFinite(m.fontBoundingBoxAscent)&&Number.isFinite(m.fontBoundingBoxDescent)?Math.max(0,(line-m.fontBoundingBoxAscent-m.fontBoundingBoxDescent)/2+m.fontBoundingBoxAscent-m.actualBoundingBoxAscent):5;const gap=sub.getBoundingClientRect().top+window.scrollY-navBottom+ink;const current=parseFloat(getComputedStyle(copy).marginTop)||0;if(Math.abs(gap-80)>.5)copy.style.setProperty('--managed-hero-top',(current+80-gap)+'px')})};measure();window.addEventListener('resize',measure,{passive:true});if('ResizeObserver'in window){const observer=new ResizeObserver(measure);observer.observe(nav);observer.observe(sub)}document.fonts?.ready.then(measure);document.fonts?.addEventListener('loadingdone',measure)})();