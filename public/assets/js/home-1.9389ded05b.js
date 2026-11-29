(function(){
var hero=document.querySelector('.hero');if(!hero)return;
var ills=hero.querySelectorAll('.ill-px');if(!ills.length)return;
if(matchMedia('(prefers-reduced-motion: reduce)').matches||!matchMedia('(pointer: fine)').matches)return;
var raf,px=0,py=0;
function apply(){ills.forEach(function(el,i){var k=i?-1:1;el.style.setProperty('--px',(px*k).toFixed(2)+'px');el.style.setProperty('--py',(py*.6).toFixed(2)+'px')})}
hero.addEventListener('pointermove',function(e){var r=hero.getBoundingClientRect();px=((e.clientX-r.left)/r.width-.5)*16;py=((e.clientY-r.top)/r.height-.5)*16;cancelAnimationFrame(raf);raf=requestAnimationFrame(apply)},{passive:true});
hero.addEventListener('pointerleave',function(){px=0;py=0;cancelAnimationFrame(raf);raf=requestAnimationFrame(apply)});
})();;