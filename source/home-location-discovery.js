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
  // The detail pages are not published yet: buttons have no navigation or submission.
  rail.querySelectorAll('.lk-c').forEach(function(button){button.addEventListener('click',function(e){e.preventDefault();e.stopPropagation()})});
  update();
})();