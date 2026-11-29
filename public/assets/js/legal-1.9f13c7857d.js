document.addEventListener('DOMContentLoaded',()=>{
  const main=document.querySelector('.legal-main'), heading=main.querySelector('h1'), nav=document.querySelector('.em-nav');
  function measure(){
    if(!nav)return;
    const first=main.querySelector('.legal-back')||heading;
    const s=getComputedStyle(heading),context=document.createElement('canvas').getContext('2d');
    context.font=s.fontWeight+' '+s.fontSize+' '+s.fontFamily;
    const label=heading.textContent.trim(),m=context.measureText(label),line=parseFloat(s.lineHeight);
    const ink=Number.isFinite(m.fontBoundingBoxAscent)&&Number.isFinite(m.fontBoundingBoxDescent)?Math.max(0,(line-m.fontBoundingBoxAscent-m.fontBoundingBoxDescent)/2+m.fontBoundingBoxAscent-m.actualBoundingBoxAscent):0;
    const bottom=nav.getBoundingClientRect().bottom;
    const firstInk=first===heading?ink:0;
    main.style.setProperty('--legal-top',(bottom+80-firstInk)+'px');
    main.style.setProperty('--legal-anchor-offset',(bottom+24)+'px');
    main.dataset.visibleNavGap=String(Math.round((first.getBoundingClientRect().top+scrollY-bottom+firstInk)*10)/10);
  }
  addEventListener('resize',measure,{passive:true});
  if(nav)new ResizeObserver(measure).observe(nav);
  document.fonts?.ready.then(measure);
  document.fonts?.addEventListener('loadingdone',measure);
  measure();
});;