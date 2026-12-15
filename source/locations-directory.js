(function(){
  function init(){
    var city=document.getElementById('directoryLocation'),country=document.getElementById('directoryCountry'),count=document.getElementById('directoryCount');
    var solution=document.getElementById('directorySolution');
    if(!city||!country||!count||!solution)return;
    var groups=Array.from(document.querySelectorAll('.we-location-country'));
    var keys={bangalore:'india',bengaluru:'india',india:'india',birmingham:'uk',uk:'uk','location-jayanagar':'india','location-jp-nagar':'india','location-bannerghatta-road':'india','location-arekere':'india','location-birmingham':'uk'};
    function update(){
      var total=0;
      Array.from(city.options).forEach(function(option){option.disabled=!!option.value&&!!country.value&&option.value!==country.value;});
      if(city.value&&country.value&&city.value!==country.value)city.value='';
      groups.forEach(function(group){
        var show=(!country.value||group.dataset.country===country.value)&&(!city.value||group.dataset.country===city.value);
        var visible=0;
        group.querySelectorAll('.lk').forEach(function(card){card.hidden=!show||!!solution.value&&!(card.dataset.solutions||'').split(' ').includes(solution.value);if(!card.hidden)visible++;});
        group.hidden=visible===0;total+=visible;
      });
      count.textContent=total+' workspace'+(total===1?'':'s')+(solution.value?' with confirmed matching solution information':'');
    }
    function fromUrl(){
      var url=new URL(location.href),requested=url.searchParams.get('location')||url.hash.slice(1);
      country.value=keys[url.searchParams.get('country')]||'';
      city.value=keys[requested]||'';
      solution.value=['managed','coworking','meeting'].includes(url.searchParams.get('solution'))?url.searchParams.get('solution'):'';
      if(city.value&&country.value&&city.value!==country.value)country.value='';
      update();
    }
    function changed(){
      var url=new URL(location.href);url.hash='';
      if(country.value)url.searchParams.set('country',country.value);else url.searchParams.delete('country');
      if(city.value)url.searchParams.set('location',city.value==='uk'?'birmingham':'bangalore');else url.searchParams.delete('location');
      if(solution.value)url.searchParams.set('solution',solution.value);else url.searchParams.delete('solution');
      history.replaceState(null,'',url);update();
    }
    country.addEventListener('change',function(){if(country.value&&city.value!==country.value)city.value='';changed();});
    city.addEventListener('change',changed);
    solution.addEventListener('change',changed);
    window.addEventListener('hashchange',fromUrl);window.addEventListener('popstate',fromUrl);fromUrl();
  }
  if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',init,{once:true});else init();
})();
