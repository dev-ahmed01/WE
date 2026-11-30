(function(){
  function init(){
    var picker=document.getElementById('directoryLocation'),count=document.getElementById('directoryCount');
    if(!picker||!count)return;
    var groups=Array.from(document.querySelectorAll('.we-location-country'));
    function update(){
      var total=0;
      groups.forEach(function(group){
        group.hidden=!!picker.value&&group.dataset.country!==picker.value;
        if(!group.hidden)total+=group.querySelectorAll('.lk').length;
      });
      count.textContent=total+' workspace'+(total===1?'':'s');
    }
    picker.addEventListener('change',update);
    function revealHash(){
      var target=document.getElementById(location.hash.slice(1));
      var group=target&&target.closest('.we-location-country');
      if(group&&group.hidden){
        picker.value='';update();target.scrollIntoView({block:'start'});
      }
    }
    window.addEventListener('hashchange',revealHash);
    update();revealHash();
  }
  if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',init,{once:true});else init();
})();