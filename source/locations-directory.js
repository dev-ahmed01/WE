(function(){
  function init(){
    var picker=document.getElementById('directoryLocation'),count=document.getElementById('directoryCount');
    if(!picker||!count)return;
    var groups=Array.from(document.querySelectorAll('.we-location-country'));
    var cities={birmingham:'uk',bangalore:'india',bengaluru:'india',india:'india',uk:'uk'};
    var properties=['location-jayanagar','location-jp-nagar','location-bannerghatta-road','location-arekere','location-birmingham'];
    function update(){
      var total=0,selection=picker.value,property=properties.includes(selection);
      groups.forEach(function(group){
        var groupTotal=0;
        group.querySelectorAll('.lk').forEach(function(card){
          card.hidden=property?card.id!==selection:!!selection&&group.dataset.country!==selection;
          if(!card.hidden)groupTotal++;
        });
        group.hidden=groupTotal===0;total+=groupTotal;
      });
      count.textContent=total+' workspace'+(total===1?'':'s');
    }
    function valueFor(key){return cities[key]||(key==='location-birmingham'?'uk':properties.includes(key)?key:'');}
    function fromUrl(){
      var url=new URL(location.href),requested=url.searchParams.get('location')||'',hash=url.hash.slice(1);
      if(!requested&&cities[hash]){requested=hash;url.hash='';url.searchParams.set('location',requested);history.replaceState(null,'',url);}
      picker.value=valueFor(requested||hash);update();
      if(hash&&!cities[hash]){var target=document.getElementById(hash),group=target&&target.closest('.we-location-country');if(group&&(group.hidden||target.hidden)){picker.value=valueFor(hash);update();}}
      if(cities[hash])requestAnimationFrame(function(){window.scrollTo({top:0,behavior:'instant'});});
    }
    picker.addEventListener('change',function(){var url=new URL(location.href);url.hash='';if(picker.value)url.searchParams.set('location',picker.value==='uk'?'birmingham':picker.value==='india'?'bangalore':picker.value);else url.searchParams.delete('location');history.replaceState(null,'',url);update();});
    window.addEventListener('hashchange',fromUrl);window.addEventListener('popstate',fromUrl);fromUrl();
  }
  if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',init,{once:true});else init();
})();
