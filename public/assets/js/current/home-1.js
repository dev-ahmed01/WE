(function(){
  function initHomeHeadingGap(){
    var main=document.querySelector('section.hero > .main');
    var heading=main&&main.querySelector('h1');
    if(!main||!heading)return;
    // The first two animated words form the first line. A zero-size baseline
    // marker gives their actual inline baseline even when the H1 box includes
    // font leading, masked spans, or overflow above its own top.
    var words=Array.from(heading.querySelectorAll('.wmask > i')).slice(0,2);
    var probes=words.map(function(word){
      var label=word.textContent.trim();
      var probe=document.createElement('span');
      probe.setAttribute('aria-hidden','true');
      probe.style.cssText='display:inline-block;width:0;height:0;padding:0;margin:0;border:0;vertical-align:baseline;pointer-events:none';
      word.appendChild(probe);
      return {word:word,probe:probe,label:label};
    });
    var ctx=document.createElement('canvas').getContext('2d');
    var observedNav=null;
    var observer=window.ResizeObserver?new ResizeObserver(measure):null;
    function inkTop(){
      var tops=probes.map(function(p){
        if(!ctx)return Infinity;
        var s=getComputedStyle(p.word);
        ctx.font=s.fontWeight+' '+s.fontSize+' '+s.fontFamily;
        var m=ctx.measureText(p.label);
        if(!Number.isFinite(m.actualBoundingBoxAscent))return Infinity;
        var shift=s.transform==='none'?0:new DOMMatrixReadOnly(s.transform).m42;
        return p.probe.getBoundingClientRect().top-shift-m.actualBoundingBoxAscent+window.scrollY;
      });
      var top=Math.min.apply(Math,tops);
      return Number.isFinite(top)?top:heading.getBoundingClientRect().top+window.scrollY-20;
    }
    function measure(){
      var nav=document.getElementById('we-global-nav')||document.querySelector('section.hero header.nav');
      if(!nav)return;
      if(observer&&observedNav!==nav){
        if(observedNav)observer.unobserve(observedNav);
        observer.observe(nav);observedNav=nav;
      }
      // Measure to visible lettering (the ruler reference), not the H1 box.
      var navBottom=nav.getBoundingClientRect().bottom+(getComputedStyle(nav).position==='fixed'?0:window.scrollY);
      var padding=parseFloat(getComputedStyle(main).paddingTop)||0;
      var target=Math.max(0,padding+80-(inkTop()-navBottom));
      if(Math.abs(padding-target)>.1)main.style.setProperty('--home-heading-offset',target+'px');
      main.dataset.visibleNavGap=String(Math.round((inkTop()-navBottom)*10)/10);
    }
    measure();
    window.addEventListener('resize',measure,{passive:true});
    window.addEventListener('load',measure,{once:true});
    heading.addEventListener('animationend',measure);
    if(document.fonts){document.fonts.ready.then(measure);document.fonts.addEventListener('loadingdone',measure);}
  }
  if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',initHomeHeadingGap,{once:true});
  else initHomeHeadingGap();
})();;
(function(){
  /* Record each solution tag's collapsed width so the hover card can animate between two real widths. */
  function measure(){
    document.querySelectorAll('.hero-tag__card').forEach(function(card){
      card.style.removeProperty('--w0');
      if(card.offsetWidth>0)card.style.setProperty('--w0',card.offsetWidth+'px');
    });
  }
  if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',measure,{once:true});else measure();
  if(document.fonts&&document.fonts.ready)document.fonts.ready.then(measure);
  window.addEventListener('resize',function(){if(!document.querySelector('.hero-tag:is(:hover,:focus-visible)'))measure();},{passive:true});
})();;