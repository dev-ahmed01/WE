/* we-independent-property-drawer */
(()=>{const trigger=document.getElementById('wePropertyMore'),drawer=document.getElementById('wePropertyDrawer'),closeButton=document.getElementById('wePropertyDrawerClose');if(!trigger||!drawer||!closeButton)return;
let closing=false,previousOverflow='',timer;
const reduced=()=>matchMedia('(prefers-reduced-motion: reduce)').matches;
function open(){if(drawer.open||closing)return;previousOverflow=document.body.style.overflow;drawer.showModal();document.body.style.overflow='hidden';drawer.querySelector('.we-property-drawer-body').scrollTop=0;closeButton.focus({preventScroll:true});if(reduced()){drawer.classList.add('is-visible');return;}requestAnimationFrame(()=>requestAnimationFrame(()=>{if(drawer.open&&!closing)drawer.classList.add('is-visible')}));}
function close(){if(!drawer.open||closing)return;closing=true;drawer.classList.remove('is-visible');if(reduced()){drawer.close();return;}timer=setTimeout(()=>{if(drawer.open)drawer.close()},300);}
trigger.addEventListener('click',open);closeButton.addEventListener('click',close);
drawer.addEventListener('cancel',e=>{e.preventDefault();close()});
drawer.addEventListener('click',e=>{if(e.target!==drawer)return;const r=drawer.getBoundingClientRect();if(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom)close()});
drawer.addEventListener('close',()=>{clearTimeout(timer);closing=false;drawer.classList.remove('is-visible');document.body.style.overflow=previousOverflow;trigger.focus({preventScroll:true})});
drawer.dataset.ready='true';
})();