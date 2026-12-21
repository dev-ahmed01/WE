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
   const payload=Object.assign({source:offer?'one-person-unlock-offer':'small-team-office-consultation'},Object.fromEntries(new FormData(f)));
   payload.name=payload.name.trim();payload.workspaceType='Managed office';
   if(offer){payload.office='One Person Office';payload.offer='1 month rent free';}
   const submit=f.querySelector('button[type=submit]');sending=true;submit.disabled=true;
   try{const result=await EmlenLead.deliver(EmlenLead.format(payload,'Hello Workspace by Emlen, I would like to discuss my office options.'),payload,status);if(result.mode==='api')f.reset();}
   catch(err){status.hidden=false;status.textContent='We could not send your request. Please try again or call +91 98149 53954.'}
   finally{sending=false;submit.disabled=false}
 });
 d.dataset.ready='true';
})();