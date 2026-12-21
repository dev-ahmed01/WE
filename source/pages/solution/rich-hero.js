(()=>{
 document.getElementById('unlock-offer')?.addEventListener('click',()=>{
   const extra=document.getElementById('requirements');
   const note='Interested in the 1 month rent free offer (subject to selected plans and terms).';
   if(extra && !extra.value.includes(note))extra.value=(extra.value.trim()?extra.value.trim()+'\n':'')+note;
 });
})();
