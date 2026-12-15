(function(){
  function init(){
    var city=document.getElementById('directoryLocation'),country=document.getElementById('directoryCountry'),empty=document.getElementById('directoryEmpty'),solution=document.getElementById('directorySolution');
    if(!city||!country||!empty||!solution)return;
    var groups=Array.from(document.querySelectorAll('.we-location-country'));
    var keys={bangalore:'india',bengaluru:'india',india:'india',birmingham:'uk',uk:'uk','location-jayanagar':'india','location-jp-nagar':'india','location-bannerghatta-road':'india','location-arekere':'india','location-birmingham':'uk'};
    var aliases={managed:'managed-offices',coworking:'coworking-access-plans',meeting:'meeting-rooms'};
    function cities(selected){
      city.replaceChildren(new Option(country.value?'All cities':'Select country first',''));
      if(country.value)city.add(new Option(country.value==='india'?'Bangalore':'Birmingham',country.value));
      city.disabled=!country.value;
      city.value=selected===country.value?selected:'';
    }
    function update(){
      var total=0;
      groups.forEach(function(group){
        var show=(!country.value||group.dataset.country===country.value)&&(!city.value||group.dataset.country===city.value);
        var visible=0;
        group.querySelectorAll('.lk').forEach(function(card){card.hidden=!show||!!solution.value&&!(card.dataset.solutions||'').split(' ').includes(solution.value);if(!card.hidden)visible++;});
        group.hidden=visible===0;total+=visible;
      });
      empty.hidden=total!==0;
    }
    function fromUrl(){
      var url=new URL(location.href),requested=url.searchParams.get('location')||url.hash.slice(1),requestedCity=keys[requested]||'';
      country.value=keys[url.searchParams.get('country')]||requestedCity;
      cities(requestedCity);
      var s=url.searchParams.get('solution')||'';
      solution.value=aliases[s]||s;
      if(solution.selectedIndex<0)solution.value='';
      update();
    }
    function changed(){
      var url=new URL(location.href);url.hash='';
      if(country.value)url.searchParams.set('country',country.value);else url.searchParams.delete('country');
      if(city.value)url.searchParams.set('location',city.value==='uk'?'birmingham':'bangalore');else url.searchParams.delete('location');
      if(solution.value)url.searchParams.set('solution',solution.value);else url.searchParams.delete('solution');
      history.replaceState(null,'',url);update();
    }
    country.addEventListener('change',function(){cities('');changed();});
    city.addEventListener('change',changed);
    solution.addEventListener('change',changed);
    window.addEventListener('hashchange',fromUrl);window.addEventListener('popstate',fromUrl);fromUrl();
  }
  if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',init,{once:true});else init();
})();