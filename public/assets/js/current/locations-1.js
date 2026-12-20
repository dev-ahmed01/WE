(function(){
      var trigger=document.getElementById('weBrochureOpen'),template=document.getElementById('weBrochureTemplate'),dialog=null,closing=false,sending=false,previousOverflow='';
      function closeDialog(){
        if(!dialog||closing)return;closing=true;
        var current=dialog;current.classList.remove('is-visible');current.classList.add('is-closing');
        var finish=function(){if(dialog!==current)return;current.close();current.remove();dialog=null;closing=false;sending=false;document.body.style.overflow=previousOverflow;trigger.focus({preventScroll:true});};
        if(matchMedia('(prefers-reduced-motion: reduce)').matches){finish();return;}setTimeout(finish,220);
      }
      trigger.addEventListener('click',function(){
        if(dialog)return;
        document.body.appendChild(template.content.cloneNode(true));dialog=document.getElementById('weBrochureDialog');
        var current=dialog,form=current.querySelector('form'),status=current.querySelector('[role=status]'),pdf=current.querySelector('#weBrochurePdf'),submit=form.querySelector('[type=submit]');
        previousOverflow=document.body.style.overflow;document.body.style.overflow='hidden';current.showModal();
        requestAnimationFrame(function(){requestAnimationFrame(function(){if(dialog===current&&!closing)current.classList.add('is-visible');});});
        current.querySelector('.we-brochure-close').addEventListener('click',closeDialog);
        current.addEventListener('cancel',function(e){e.preventDefault();closeDialog();});
        current.addEventListener('click',function(e){if(e.target!==current)return;var r=current.getBoundingClientRect();if(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom)closeDialog();});
        form.addEventListener('submit',function(e){
          e.preventDefault();if(sending||closing||!form.reportValidity())return;
          if(!window.EmlenLead){status.hidden=false;status.textContent='Please try again or contact our team.';return;}
          var payload=Object.assign({source:'locations-consultation',location:document.getElementById('directoryLocation').selectedOptions[0]?.textContent||''},Object.fromEntries(new FormData(form)));payload.name=payload.name.trim();
          sending=true;submit.disabled=true;
          EmlenLead.deliver(EmlenLead.format(payload,'Hello Workspace by Emlen, I'd like a managed office built in a new location.'),payload,status).then(function(result){
            if(dialog!==current||closing)return;
            if(pdf){pdf.hidden=false;pdf.click();}
            if(result.mode==='api'){form.reset();status.textContent=pdf?'Thank you. Your brochure is ready to download.':'Thank you. Our team will be in touch shortly.';}
            else{status.textContent=pdf?'Your brochure is ready. Please press Send in WhatsApp to complete your enquiry.':'Please press Send in WhatsApp to complete your enquiry.';}
            status.hidden=false;
          }).catch(function(){}).finally(function(){if(dialog===current&&!closing){sending=false;submit.disabled=false;}});
        });
      });
    })();;