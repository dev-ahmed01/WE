(function(){var f=document.getElementById('eqForm'),box=document.getElementById('eqFm');if(!f)return;
var CFG={leadEndpoint:''};
function bad(el,on){el.classList.toggle('bad',on);el.setAttribute('aria-invalid',on?'true':'false')}
['eqN','eqP'].forEach(function(id){document.getElementById(id).addEventListener('input',function(){bad(this,false)})});
f.addEventListener('submit',function(e){e.preventDefault();var n=document.getElementById('eqN'),p=document.getElementById('eqP');
var okN=n.value.trim().length>1,okP=/^[+]?[0-9\s-]{10,15}$/.test(p.value.trim());bad(n,!okN);bad(p,!okP);if(!okN){n.focus();return}if(!okP){p.focus();return}
var email=document.getElementById('eqEmail');if(!email.checkValidity()){email.reportValidity();return;}var d={name:[n.value.trim(),document.getElementById('eqLast').value.trim()].filter(Boolean).join(' '),email:email.value.trim(),phone:p.value.trim(),teamSize:f.team.value,workspaceType:f.type.value,requirements:f.req.value.trim(),source:'home-enquiry'};
function done(){box.classList.add('done');box.scrollIntoView({block:'nearest',behavior:'smooth'})}
var sb=f.querySelector('button[type=submit]'),lbl=sb.textContent;sb.disabled=true;sb.textContent='Sending\u2026';EmlenLead.submit(d,{intro:'Hello Workspace by Emlen, I would like a callback about a workspace.'}).then(function(res){sb.disabled=false;sb.textContent=lbl;if(res&&res.mode==='whatsapp'){var op=box.querySelector('.ok p');if(op)op.textContent='WhatsApp has opened with your details. Please press Send there so our team receives them.'}done()}).catch(function(){sb.disabled=false;sb.textContent='Could not send. Try again';setTimeout(function(){sb.textContent=lbl},3500)})})})();;
(function(){
  var rail=document.getElementById('lcTr'),prev=document.getElementById('lcPrev'),next=document.getElementById('lcNext'),picker=document.getElementById('lcLocation');
  if(!rail||!prev||!next||!picker)return;
  var reduced=matchMedia('(prefers-reduced-motion: reduce)').matches;
  function behavior(){return reduced?'instant':'smooth'}
  function step(){var card=rail.querySelector('.lk');return card.getBoundingClientRect().width+(parseFloat(getComputedStyle(rail).columnGap)||0)}
  function update(){prev.disabled=rail.scrollLeft<=2;next.disabled=rail.scrollLeft>=rail.scrollWidth-rail.clientWidth-2}
  function move(direction){rail.scrollBy({left:direction*step(),behavior:behavior()})}
  prev.addEventListener('click',function(){move(-1)});
  next.addEventListener('click',function(){move(1)});
  rail.addEventListener('scroll',update,{passive:true});
  window.addEventListener('resize',update,{passive:true});
  rail.addEventListener('keydown',function(e){if(e.target!==rail)return;if(e.key==='ArrowRight'||e.key==='ArrowLeft'){e.preventDefault();move(e.key==='ArrowRight'?1:-1)}});
  picker.addEventListener('change',function(){var item=document.getElementById(picker.value);if(!item){rail.scrollTo({left:0,behavior:behavior()});return}rail.scrollTo({left:rail.scrollLeft+item.getBoundingClientRect().left-rail.getBoundingClientRect().left-2,behavior:behavior()})});
  update();
})();;