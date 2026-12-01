(function(){
  function init(){
    var picker=document.getElementById('directoryLocation'),count=document.getElementById('directoryCount');
    if(!picker||!count)return;
    var groups=Array.from(document.querySelectorAll('.we-location-country'));
    var cities={birmingham:'uk',bangalore:'india',bengaluru:'india'};
    function update(){
      var total=0;
      groups.forEach(function(group){group.hidden=!!picker.value&&group.dataset.country!==picker.value;if(!group.hidden)total+=group.querySelectorAll('.lk').length;});
      count.textContent=total+' workspace'+(total===1?'':'s');
    }
    function fromUrl(){
      var url=new URL(location.href),city=url.searchParams.get('location')||'',hash=url.hash.slice(1);
      if(!city&&cities[hash]){city=hash;url.hash='';url.searchParams.set('location',city);history.replaceState(null,'',url);}
      picker.value=cities[city]||'';update();
      if(hash&&!cities[hash]){var target=document.getElementById(hash),group=target&&target.closest('.we-location-country');if(group&&group.hidden){picker.value='';update();}}
      if(cities[hash])requestAnimationFrame(function(){window.scrollTo({top:0,behavior:'instant'});});
    }
    picker.addEventListener('change',function(){var url=new URL(location.href);url.hash='';if(picker.value)url.searchParams.set('location',picker.value==='uk'?'birmingham':'bangalore');else url.searchParams.delete('location');history.replaceState(null,'',url);update();});
    window.addEventListener('hashchange',fromUrl);window.addEventListener('popstate',fromUrl);fromUrl();
  }
  if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',init,{once:true});else init();
})();
