"""Managed Offices client review, scoped to the existing category page."""
import re
ARROW='<svg aria-hidden="true" focusable="false" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round"><path d="M9 5l7 7-7 7"/></svg>'
DIALOG='''<dialog id="speak-dialog" aria-labelledby="speak-title"><div class="we-form-panel"><button type="button" class="modal-close" id="speak-close" aria-label="Close consultation form">×</button><p class="we-form-kicker" id="speak-kicker">OFFICE CONSULTATION</p><h2 id="speak-title">Book a consultation</h2><p class="we-form-intro">Tell us what you need and our team will get in touch shortly.</p><form id="speak-form" class="we-form we-form-modal"><div class="field-grid">
<div class="field we-field"><label for="speak-name">First name</label><input id="speak-name" name="name" required autocomplete="given-name" placeholder=" " maxlength="120"></div>
<div class="field we-field"><label for="speak-last">Last name (optional)</label><input id="speak-last" name="lastName" autocomplete="family-name" placeholder=" " maxlength="120"></div>
<div class="field we-field"><label for="speak-phone">WhatsApp number</label><input id="speak-phone" name="phone" required autocomplete="tel" type="tel" inputmode="tel" placeholder=" " maxlength="32"></div>
<div class="field we-field"><label for="speak-email">Email</label><input id="speak-email" name="email" required autocomplete="email" type="email" placeholder=" " maxlength="160"></div>
<div class="field we-field"><label for="speak-team">Team size</label><select id="speak-team" name="teamSize" required><option value=""></option><option>1 person</option><option>2–5 people</option><option>6–20 people</option><option>21–50 people</option><option>51+ people</option></select></div>
<div class="field we-field"><label for="speak-city">Preferred city</label><select id="speak-city" name="location" required><option value=""></option><option>Bangalore</option><option>Birmingham</option></select></div>
<div class="field full we-field"><label for="speak-workspace">Office preference</label><select id="speak-workspace" name="workspaceType" required><option value=""></option><option>Managed office</option><option>Coworking</option><option>Day pass</option><option>Meeting and conference rooms</option><option>Virtual office</option><option>Enterprise and GCC</option><option>Other</option></select></div>
<div class="field full we-field"><label for="speak-requirements">Requirements (optional)</label><textarea id="speak-requirements" name="requirements" placeholder=" " rows="2" maxlength="2000"></textarea></div>
</div><p class="speak-privacy">By submitting, you agree to our <a href="/legal/privacy-policy/">Privacy Policy</a>.</p><button type="submit">Request a callback</button><p class="form-status" id="speak-status" role="status" hidden></p></form></div></dialog>'''
SCRIPT=r'''/* we-independent-consultation */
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
   field('workspaceType').value='Managed office';
   if(offer)field('requirements').value='Interested in the 1 month rent free offer (subject to selected plans and terms).';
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
   payload.name=[payload.name.trim(),payload.lastName.trim()].filter(Boolean).join(' ');
   if(offer){payload.office='One Person Office';payload.offer='1 month rent free';}
   const submit=f.querySelector('button[type=submit]');sending=true;submit.disabled=true;
   try{const result=await EmlenLead.deliver(EmlenLead.format(payload,'Hello Workspace by Emlen, I would like to discuss my office options.'),payload,status);if(result.mode==='api')f.reset();}
   catch(err){status.hidden=false;status.textContent='We could not send your request. Please try again or call +91 98149 53954.'}
   finally{sending=false;submit.disabled=false}
 });
 d.dataset.ready='true';
})();'''
def patch_managed_review(body):
    # Keep navigation reflections intact while the original More Services
    # shine sweeps on its own non-interactive, aria-hidden layer.
    body, count = re.subn(r'(<span class="office-glass">)', r'\1<span class="we-office-shine" aria-hidden="true"></span>', body)
    if count != 7: raise ValueError('office shine layers '+str(count))
    body,n=re.subn(r'(<span\b[^>]*class="office-arrow"[^>]*>)↗(</span>)',lambda m:m[1]+ARROW+m[2],body)
    if n!=7:raise ValueError('office arrows '+str(n))
    body,n=re.subn(r'Looking for a different office<br\s*/?>solution\?', 'Looking for a <span class="other-highlight">different office solution</span>?',body,count=1)
    if n!=1:raise ValueError('more services heading')
    body,n=re.subn(r'<div class="consult-copy">\s*(<p class="consult-kicker">[\s\S]*?</p>)\s*<h2 id="consult-heading">[\s\S]*?</h2>',r'<div class="consult-copy"><div class="consult-heading-row">\1<h2 id="consult-heading">Talk to us before <em>you choose.</em></h2></div>',body,count=1)
    if n!=1:raise ValueError('consult heading')
    body,n=re.subn(r'<a class="consult-call" href="tel:[^"]+">[\s\S]*?</a>', '<button class="consult-call" type="button" id="open-speak" aria-haspopup="dialog">Book a consultation <span class="we-cta-chevron" aria-hidden="true">↗</span></button>',body,count=1)
    if n!=1:raise ValueError('consult CTA')
    # Keep original field identifiers and lead API contract. Full name is
    # assembled from the required first name and optional surname.
    body,n=re.subn(r'<label for="fullName">Full name</label>(<input\b[^>]*\bid="fullName"[^>]*>)</div>',lambda m:'<label for="fullName">First name</label>'+m[1].replace('autocomplete="name"','autocomplete="given-name"')+'</div><div class="field we-field"><label for="lastName">Last name (optional)</label><input autocomplete="family-name" id="lastName" name="lastName" placeholder=" " type="text"></div>',body,count=1)
    if n!=1:raise ValueError('first name field')
    body,n=re.subn(r'<div class="field full we-field">(?=<label for="interest">)', '<div class="field we-field">',body,count=1)
    if n!=1:raise ValueError('interest field')
    # Retain all choices and existing JS preselection values.
    body=body.replace("<label for=\"interest\">I'm interested in <span>(optional)</span></label>", '<label for="interest">Office preference (optional)</label>')
    full="f.elements.namedItem('fullName').value"
    if body.count(full)!=2:raise ValueError('enquiry name bindings')
    body=body.replace(full,"[f.elements.namedItem('fullName').value.trim(),f.elements.namedItem('lastName').value.trim()].filter(Boolean).join(' ')")
    body,n=re.subn(r'<span class="star">\s*★\s*</span>', '',body,count=1)
    # All action arrows, including the services, FAQ and benefit buttons;
    # not the select down-caret, check marks or decorative plus markers.
    body=re.sub(r'(<span\b[^>]*>)\s*↗\s*(</span>)',lambda m:m[1]+ARROW.replace('<svg ','<svg class="we-action-chevron" ',1)+m[2],body)
    body=body.replace('<span class="arr">','<span class="arr" aria-hidden="true">')
    dialog=DIALOG.replace('Request a callback</button>','Request a callback <span aria-hidden="true">'+ARROW.replace('<svg ','<svg class="we-action-chevron" ',1)+'</span></button>')
    # Measure the visible eyebrow lettering rather than its line-box edge.
    spacing="""(()=>{const copy=document.querySelector('#top.hero .copy'),nav=document.querySelector('.em-nav'),sub=copy?.querySelector('.eyebrow');if(!copy||!nav||!sub)return;let frame;const measure=()=>{cancelAnimationFrame(frame);frame=requestAnimationFrame(()=>{const navBottom=nav.getBoundingClientRect().bottom;document.documentElement.style.setProperty('--managed-enquiry-sticky-top',(navBottom+20)+'px');const e=sub;const s=getComputedStyle(e),ctx=document.createElement('canvas').getContext('2d');ctx.font=s.fontWeight+' '+s.fontSize+' '+s.fontFamily;let label=e.textContent.trim();if(s.textTransform==='uppercase')label=label.toUpperCase();else if(s.textTransform==='lowercase')label=label.toLowerCase();const m=ctx.measureText(label),line=parseFloat(s.lineHeight);const ink=Number.isFinite(m.fontBoundingBoxAscent)&&Number.isFinite(m.fontBoundingBoxDescent)?Math.max(0,(line-m.fontBoundingBoxAscent-m.fontBoundingBoxDescent)/2+m.fontBoundingBoxAscent-m.actualBoundingBoxAscent):5;const gap=sub.getBoundingClientRect().top+window.scrollY-navBottom+ink;const current=parseFloat(getComputedStyle(copy).marginTop)||0;if(Math.abs(gap-80)>.5)copy.style.setProperty('--managed-hero-top',(current+80-gap)+'px')})};measure();window.addEventListener('resize',measure,{passive:true});if('ResizeObserver'in window){const observer=new ResizeObserver(measure);observer.observe(nav);observer.observe(sub)}document.fonts?.ready.then(measure);document.fonts?.addEventListener('loadingdone',measure)})();"""
    return body+'\n'+dialog+'\n<script>'+SCRIPT+'\n'+spacing+'</script>\n'
