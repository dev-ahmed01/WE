/* Workspaces refinements: browser-level regression checks. */
const { chromium } = require('playwright');
const assert = require('node:assert/strict');

const BASE = process.argv[2] || 'http://127.0.0.1:8802';

(async () => {
  const browser = await chromium.launch({ executablePath: process.env.EMLEN_CHROMIUM_PATH || undefined, headless: true });
  try {
    for (const width of [1440, 1264, 1024, 390]) {
      const page = await browser.newPage({ viewport: { width, height: 900 } });
      await page.goto(BASE + '/workspaces/', { waitUntil: 'domcontentloaded' });
      const directives = (await page.locator('meta[name="robots"]').getAttribute('content'))
        .split(',').map(x=>x.trim());
      assert.ok(directives.includes('noindex') && directives.includes('nofollow'),
        'Workspaces remains noindex and nofollow');
      assert.equal(await page.locator('#spaces').count(), 0, 'redundant office carousel removed');
      const hero=page.locator('#top.hp-b');
      assert.equal(await hero.locator('.hp-left .hp-sub').innerText(),'Flexible, Ready to Use Spaces for Teams of Any Size.');
      assert.equal(await hero.locator('.hp-eyebrow').count(),0,'removed hero eyebrow');
      assert.equal(await page.locator('.eyebrow-line').count(),0,'all decorative heading bars removed');
      assert.equal(await hero.locator('h1').innerText(),'Workspace for Every Business');
      await page.waitForFunction(()=>Math.abs(Number(document.querySelector('#top.hp-b').dataset.visibleNavGap)-80)<=1);
      const heading=await hero.locator('h1').evaluate(h=>{const r=h.getBoundingClientRect(),s=getComputedStyle(h),range=document.createRange();range.selectNodeContents(h);const rects=[...range.getClientRects()];return {height:r.height,line:parseFloat(s.lineHeight),font:s.fontFamily,weight:s.fontWeight,size:parseFloat(s.fontSize),fits:rects.every(x=>x.left>=r.left-1&&x.right<=r.right+1),accent:getComputedStyle(h.querySelector('em')).color,display:getComputedStyle(h.querySelector('em')).display};});
      assert.ok(heading.fits,'hero heading stays within its column '+JSON.stringify(heading));
      assert.ok(heading.font.includes('Bricolage Grotesque')&&heading.weight==='700','approved H1 typography');
      if(width>1100){assert.equal(heading.size,48);assert.ok(heading.height<=heading.line+1,'single-line desktop title');}
      assert.equal(heading.accent,'rgb(237, 32, 36)');assert.equal(heading.display,'inline');
      const layout=await hero.evaluate(e=>{
        const d=e.querySelector('.hp-desc'),g=e.querySelector('.hp-grid'),h=e.querySelector('h1'),sub=e.querySelector('.hp-sub');
        const s=getComputedStyle(d),b=getComputedStyle(e),r=h.getBoundingClientRect(),sr=sub.getBoundingClientRect();
        return {background:b.backgroundColor,gradient:b.backgroundImage,descBg:s.backgroundImage,shadow:s.boxShadow,blur:s.backdropFilter,leftBorder:s.borderLeftWidth,columns:getComputedStyle(g).gridTemplateColumns.split(' ').length,headingAboveSub:sr.top>=r.bottom,subSize:getComputedStyle(sub).fontSize,subWeight:getComputedStyle(sub).fontWeight};
      });
      assert.deepEqual(layout,{background:'rgb(255, 255, 255)',gradient:'none',descBg:'none',shadow:'none',blur:'none',leftBorder:'2px',columns:width>1100?2:1,headingAboveSub:true,subSize:'16px',subWeight:'600'},'approved plain editorial layout');
      assert.equal(await hero.locator('.we-pills').evaluate(e=>getComputedStyle(e).marginTop),width>1100?'72px':width>640?'56px':'48px','pills lowered 20px');
      await page.evaluate(()=>document.fonts.ready);
      assert.equal(await page.locator('#photos .we-ph__head,#photos h2,#photos .right-copy').count(),0,'gallery editorial header removed');
      assert.equal(await page.locator('#photos').getAttribute('aria-label'),'Workspace photo gallery');
      assert.equal(await page.locator('#photos > .container > #weGal:first-child').count(),1,'gallery starts the section');
      assert.deepEqual(await page.locator('main > section').evaluateAll(els=>els.map(e=>e.id)),['top','photos','property-about','highlights','amenities','locations','solutions','property-brochure','testimonials','enquiry','faqs'],'approved Workspaces section order');
      const rhythm=await page.evaluate(()=>{
        const sections=[...document.querySelectorAll('main > section')];
        const gaps=sections.slice(1).map((s,i)=>{
          const prev=sections[i],a=getComputedStyle(prev),b=getComputedStyle(s);
          return {from:prev.id,to:s.id,gap:s.getBoundingClientRect().top-prev.getBoundingClientRect().bottom+parseFloat(a.paddingBottom)+parseFloat(b.paddingTop)};
        });
        const hero=document.querySelector('#top .hp-wrap'),gallery=document.querySelector('#photos > .container');
        return {gaps,first:gallery.getBoundingClientRect().top-hero.getBoundingClientRect().bottom};
      });
      assert.ok(Math.abs(rhythm.first-60)<=2,'actual hero-to-gallery gap '+JSON.stringify(rhythm));
      for(const pair of rhythm.gaps)assert.ok(Math.abs(pair.gap-(pair.from==='top'&&pair.to==='photos'?60:pair.from==='photos'&&pair.to==='property-about'?28:pair.to==='property-brochure'||pair.from==='property-brochure'?36:90))<=2,'consistent section spacing '+JSON.stringify(pair));
      assert.ok(await page.evaluate(()=>{const g=document.querySelector('#weGal').getBoundingClientRect(),p=document.querySelector('#property-about p').getBoundingClientRect();return p.top-g.bottom>=26&&p.top-g.bottom<=32;}),'gallery description has only a small reading gap');
      if(width>1100){
        const panel=page.locator('#enquiry .form-card');
        const geometry=await panel.evaluate(p=>{const g=p.closest('.enquiry-grid'),s=getComputedStyle(p),r=g.getBoundingClientRect();return {pos:s.position,top:parseFloat(s.top),height:p.getBoundingClientRect().height,gridTop:r.top+scrollY,gridHeight:r.height};});
        assert.equal(geometry.pos,'sticky','desktop enquiry sticky');
        assert.ok(geometry.gridHeight-geometry.height>=8,'sticky travel available '+JSON.stringify(geometry));
        await page.evaluate(y=>scrollTo({top:y,behavior:'instant'}),geometry.gridTop-geometry.top+(geometry.gridHeight-geometry.height)/2);
        await page.waitForFunction(()=>{const p=document.querySelector('#enquiry .form-card');return Math.abs(p.getBoundingClientRect().top-parseFloat(getComputedStyle(p).top))<=2});
        await page.evaluate(()=>scrollTo({top:0,behavior:'instant'}));
      }
      const pills=hero.locator('.we-pill');
      assert.deepEqual(await pills.locator('.hp-category-label').allTextContents(),['Private Office','Coworking','Meeting Rooms','Event Space','Day Pass','Virtual Office']);
      assert.equal(await pills.locator('svg.hp-category-icon').count(),6,'six category-specific icons');
      assert.equal(await hero.locator('.hp-deco').isVisible(),false,'no decorative background');
      for(const [index,category,formValue] of [[0,'Private Offices','Private Office'],[1,'Coworking','Coworking'],[2,'Meeting Rooms','Meeting Rooms']]){
        await pills.nth(index).click();
        assert.equal(await pills.nth(index).getAttribute('aria-pressed'),'true');
        await page.locator('#lightbox.is-open').waitFor({state:'visible'});
        assert.equal(await page.locator('#lbDock button[aria-pressed=true]').getAttribute('data-cat'),category,'hero opens selected gallery category');
        assert.match(await page.locator('#lbCount').innerText(),/^01\s*\//,'first category photo');
        assert.equal(await page.locator('#type').inputValue(),formValue,'enquiry preselection retained');
        await page.locator('#lbClose').click();
        await page.locator('#lightbox').waitFor({state:'hidden'});
      }
      // All preview tabs, including the already selected category, open the lightbox.
      const galleryTabs=page.locator('#gDock button[data-cat]');
      for(const category of ['All Photos','Private Offices','Coworking','Meeting Rooms','Meeting Rooms']){
        const tab=galleryTabs.filter({hasText:category==='All Photos'?/All photos/i:category==='Private Offices'?/Private offices/i:category==='Meeting Rooms'?/Meeting rooms/i:/Coworking/i});
        await tab.click();
        await page.locator('#lightbox.is-open').waitFor({state:'visible'});
        assert.equal(await page.locator('#lbDock button[aria-pressed=true]').getAttribute('data-cat'),category);
        assert.match(await page.locator('#lbCount').innerText(),/^01\s*\//,'preview tab opens first category photo');
        assert.equal(await tab.getAttribute('aria-haspopup'),'dialog');
        await page.locator('#lbClose').click();
        await page.locator('#lightbox').waitFor({state:'hidden'});
        assert.ok(await tab.evaluate(e=>document.activeElement===e),'focus returns to gallery tab');
      }
      await galleryTabs.first().click();
      await page.locator('#lightbox.is-open').waitFor({state:'visible'});
      await page.locator('#lbDock button[data-cat="Coworking"]').click();
      assert.equal(await page.locator('#lbDock button[aria-pressed=true]').getAttribute('data-cat'),'Coworking');
      assert.ok(await page.locator('#lightbox').isVisible(),'internal category changes stay in the lightbox');
      await page.keyboard.press('Escape');
      await page.locator('#lightbox').waitFor({state:'hidden'});
      assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+2),'no horizontal overflow');
      assert.match(await page.locator('#locations h2').innerText(), /Jayanagar workspace/);
      assert.equal(await page.locator('#locations .we-lc__bar').isVisible(), false,
        'locations carousel not visible');
      assert.equal(await page.locator('#locationMap').count(), 1, 'neighbourhood map retained');
      assert.equal(await page.locator('#locations .we-lc__copy').count(),0,'location description removed');
      await page.locator('#weLcCard .we-lc__cta').waitFor({state:'attached'});
      const locationGlass=await page.locator('#weLcCard').evaluate(e=>{const n=document.querySelector('.em-nav'),a=getComputedStyle(e),b=getComputedStyle(n);return ['backgroundImage','backgroundColor','borderTopColor','boxShadow','backdropFilter'].map(k=>[k,a[k],b[k]])});
      assert.ok(locationGlass.every(([,a,b])=>a===b),'location card matches navigation material '+JSON.stringify(locationGlass));
      assert.ok((await page.locator('#weLcCard .we-lc__cta').getAttribute('href')),'directions action retained');
      assert.equal(await page.locator('#weLc .we-lc__maptop,#weLc .we-lc__mapbot,#weLcCard .we-lc__addr').count(),0,'no redundant map labels, external map link or address');
      await page.waitForFunction(()=>document.querySelector('#locationMap').src.includes('maps.google.com/maps'));
      assert.match(await page.locator('#locationMap').getAttribute('title'),/Jayanagar/);
      const mapGeometry=await page.locator('#weLc .we-lc__mapcard').evaluate(e=>{
        const r=e.getBoundingClientRect(),f=e.querySelector('.we-lc__mapframe').getBoundingClientRect();
        return {width:r.width,height:r.height,mapWidth:f.width,mapHeight:f.height,gridWidth:document.querySelector('#weLc').getBoundingClientRect().width};
      });
      assert.ok(mapGeometry.mapWidth>=mapGeometry.width-3&&mapGeometry.mapHeight>=mapGeometry.height-3,'map fills its card '+JSON.stringify(mapGeometry));
      assert.ok(mapGeometry.mapHeight>=360,'larger map at every tested viewport');
      if(width>1100)assert.ok(mapGeometry.width/mapGeometry.gridWidth>=.55,'map is dominant in the location row');

      if(width>1100){
        const panels=await page.locator('#weLc :is(.we-lc__photo,.we-lc__mapcard,.we-lc__near)').evaluateAll(els=>els.map(e=>{const r=e.getBoundingClientRect();return {top:r.top,bottom:r.bottom,height:r.height}}));
        assert.equal(panels.length,3);assert.ok(panels.every(p=>Math.abs(p.top-panels[0].top)<=2&&Math.abs(p.bottom-panels[0].bottom)<=2),'three equally aligned panels '+JSON.stringify(panels));
        assert.ok(panels[0].height>=390&&panels[0].height<=460,'larger aligned location explorer');
      }
      const tile = page.locator('#weAm .we-am__item').first();
      await tile.scrollIntoViewIfNeeded();
      await tile.hover();
      assert.equal(await tile.evaluate(el => getComputedStyle(el, '::before').display), 'none',
        'no red fill pseudo-element on amenities');
      const density = await tile.evaluate(e=>{const s=getComputedStyle(e),i=getComputedStyle(e.querySelector('.we-am__ic'));return [s.minHeight,i.width,i.height]});
      assert.deepEqual(density,[width<=560?'84px':'60px','36px','36px'],'compact preview amenities');
      const tileText = tile.locator('h3');
      assert.equal(await tileText.evaluate(el=>getComputedStyle(el).fontWeight),'400','regular amenity label');
      assert.equal(await tileText.evaluate(el => getComputedStyle(el).color), 'rgb(22, 22, 22)',
        'amenities remain dark on hover');

      await page.locator('#viewAmenities').click();
      await page.locator('#weAmPop.is-open').waitFor({ timeout: 8000 });
      assert.equal(await page.locator('#amenityModalTitle').count(),0,'no redundant amenities modal title');
      assert.equal(await page.locator('#weAmPop').getAttribute('aria-label'),'All amenities');
      assert.equal(await page.locator('#weAmPop .we-pop__foot p').count(),0,'no disclaimer');
      const close=page.locator('#closeAmenities');
      assert.equal((await close.textContent()).trim(),'','icon-only close');
      assert.equal(await close.locator('svg').count(),1);
      assert.equal(await close.getAttribute('aria-label'),'Close all amenities');
      assert.equal(await close.evaluate(e=>getComputedStyle(e).backgroundColor),'rgba(0, 0, 0, 0)','transparent close');
      assert.equal(await page.locator('#weAmPop .we-pop__cta').count(),1,'enquiry CTA retained');
      const drawer=page.locator('#weAmPop .we-pop__card');
      await page.waitForFunction(()=>{const e=document.querySelector('#weAmPop .we-pop__card'),r=e.getBoundingClientRect();return Math.abs(r.right-innerWidth)<=2&&Math.abs(r.top)<=2});
      const drawerGeometry=await drawer.evaluate(e=>({width:e.getBoundingClientRect().width,height:e.getBoundingClientRect().height,viewport:innerWidth,viewportHeight:innerHeight,overflow:getComputedStyle(e).overflowY}));
      assert.ok(Math.abs(drawerGeometry.width-drawerGeometry.viewport*(width<=760?1:.8))<=2,'right aligned drawer width');
      assert.ok(Math.abs(drawerGeometry.height-drawerGeometry.viewportHeight)<=2,'full-height drawer');
      assert.equal(drawerGeometry.overflow,'auto','drawer scrolls independently');
      const groups = page.locator('#weAmPop .we-pop__column');
      assert.equal(await groups.count(), 4, 'four semantic amenity groups');
      assert.deepEqual(await groups.locator('.we-pop__category').allInnerTexts(),
        ['Work & technology','Comfort & convenience','Site services & security','Community & events']);
      assert.deepEqual(await groups.locator('.we-pop__tile').count(), 16);
      assert.deepEqual(await groups.locator('.we-pop__tile').evaluateAll(els=>els.map(e=>{const s=getComputedStyle(e),i=getComputedStyle(e.querySelector('.we-am__ic'));return [s.minHeight,i.width,i.height]})),Array.from({length:16},()=>['60px','36px','36px']),'compact modal amenities');
      assert.deepEqual(await groups.locator('.we-pop__tile h3').evaluateAll(els=>els.map(e=>getComputedStyle(e).fontWeight)),Array(16).fill('400'),'all modal amenities regular weight');
      assert.deepEqual(await groups.evaluateAll(els => els.map(el=>el.querySelectorAll('.we-pop__tile').length)),
        [5,4,4,3], 'all amenities categorized by purpose');
      assert.equal(await page.locator('#weAmPop .we-pop__tile').first()
        .evaluate(el => getComputedStyle(el,'::before').display), 'none', 'no modal red fill');
      await page.locator('#closeAmenities').click();
      await page.locator('#weAmPop').waitFor({ state: 'hidden', timeout: 8000 });
      const catalogue=page.locator('#solutions');
      assert.deepEqual(await catalogue.locator('[role=tab]').allInnerTexts(),['Private Office','Coworking','Meeting Rooms','Additional']);
      await catalogue.locator('.we-solution-row').first().waitFor();
      assert.deepEqual(await catalogue.locator('.we-solution-row h3').allInnerTexts(),['One Person Office','Small Team Office','Large Team Office','Full Floor Office']);
      for(const [category,count] of [['Coworking',3],['Meeting Rooms',2],['Additional',4],['Private Office',4]]){
        await catalogue.locator('[role=tab]').filter({hasText:category}).click();
        assert.equal(await catalogue.locator('.we-solution-row').count(),count);
        assert.equal(await catalogue.locator('[aria-selected=true]').innerText(),category);
        assert.deepEqual(await catalogue.locator('.we-solution-hook').allInnerTexts(),Array(count).fill('Talk with us for a better offer.'));
        assert.equal(await catalogue.locator('.we-solution-pricing').count(),count,'each card shows starting-price information');
        assert.equal(await catalogue.locator('.we-category-price,.we-price-action-row').count(),0,'no duplicate category pricing action');
        assert.equal(await catalogue.locator('.we-solution-pricing small').count(),0,'no per-card illustrative tag');
        assert.equal(await catalogue.locator('#weSolutionRateNote').count(),0,'standalone pricing note removed');
        const rateLabels=await catalogue.locator('.we-solution-pricing').evaluateAll(els=>els.map(e=>e.firstChild.textContent.trim()));
        const expectedLabels=Array.from({length:count},(_,i)=>category==='Private Office'||(category==='Coworking'&&i<2)||(category==='Additional'&&(i===0||i===3))?'Sample daily equivalent':'Sample rate');
        assert.deepEqual(rateLabels,expectedLabels,'unapproved rates and daily equivalents remain accurately labelled inline');
        const rates=await catalogue.locator('.we-solution-pricing span').allInnerTexts();
        for(const price of rates)assert.match(price,/^₹[\d,]+ \/ (day|hour|booking)$/);
        if(category==='Private Office')assert.deepEqual(rates,['₹270 / day','₹600 / day','₹1,500 / day','₹3,330 / day']);
      }
      assert.equal(await catalogue.locator('.we-solution-row img').count(),4);
      assert.equal(await page.locator('#property-about p').count(),1,'compact property description follows gallery');
      assert.equal(await page.locator('#wePropertyDrawer p').count(),2,'both existing paragraphs available in drawer');
      assert.equal(await page.locator('#property-about h2').count(),0,'no visible property overview heading');
      const guide=page.locator('#property-brochure');
      assert.equal(await guide.locator('.we-brochure-benefits li').count(),4);
      assert.equal(await guide.locator('.we-brochure-download').innerText(),'Download brochure');
      assert.equal(await guide.locator('small').count(),0);
      assert.equal(await guide.locator('.we-brochure-copy #weBrochureOpen').count(),1);
      assert.equal(await guide.locator('.we-brochure-action .we-brochure-benefits li').count(),4);
      const download=await page.request.get(new URL(await page.locator('#weBrochureTemplate').evaluate(t=>t.content.querySelector('a[download]').getAttribute('href')),page.url()).href);
      await guide.locator('#weBrochureOpen').click();
      const brochureModal=page.locator('#weBrochureDialog');
      await brochureModal.waitFor({state:'visible'});
      assert.equal(await brochureModal.locator('.we-field').count(),3);
      await brochureModal.locator('.we-brochure-close').click();
      await brochureModal.waitFor({state:'detached'});
      assert.ok(download.ok());assert.equal((await download.body()).subarray(0,5).toString(),'%PDF-');
      assert.ok(await guide.evaluate(e=>{const r=s=>e.querySelector(s).getBoundingClientRect(),w=r('.we-brochure-wrap'),a=r('.we-brochure-copy'),b=r('.we-brochure-action');return w.left>=0&&w.right<=innerWidth+1&&(innerWidth<=900?a.bottom<=b.top+1:a.right<=b.left+1); }),'responsive Jayanagar guide');
      const description=page.locator('#wePropertyMore'),propertyDrawer=page.locator('#wePropertyDrawer');
      assert.ok(!(await propertyDrawer.isVisible()),'additional description initially hidden');
      assert.equal(await description.innerText(),'View more');
      assert.ok(await description.isVisible());
      assert.equal(await page.locator('#faqs .faq-side a').count(),0,'FAQ introduction has no CTA');
      assert.ok(await page.locator('#property-about .container').evaluate(e=>{const r=e.getBoundingClientRect(),s=getComputedStyle(e),w=r.width-parseFloat(s.paddingLeft)-parseFloat(s.paddingRight);const p=e.querySelector('p');return Math.abs(p.getBoundingClientRect().width-w)<=2&&getComputedStyle(p).textAlign==='left';}),'preview uses full content width');
      const nextTop=await page.locator('#highlights').evaluate(e=>e.getBoundingClientRect().top+scrollY);
      await description.click();await propertyDrawer.waitFor({state:'visible'});
      await page.waitForFunction(()=>Math.abs(document.getElementById('wePropertyDrawer').getBoundingClientRect().right-innerWidth)<1);
      assert.ok(await propertyDrawer.evaluate(e=>{const r=e.getBoundingClientRect();return r.left>=-1&&Math.abs(r.right-innerWidth)<1&&Math.abs(r.height-innerHeight)<2&& (innerWidth<=700?Math.abs(r.width-innerWidth)<2:r.width<innerWidth); }),'right-side responsive drawer fits viewport');
      assert.ok(await propertyDrawer.locator('p').last().isVisible());
      assert.ok(Math.abs(await page.locator('#highlights').evaluate(e=>e.getBoundingClientRect().top+scrollY)-nextTop)<2,'drawer does not expand page content');
      await page.locator('#wePropertyDrawerClose').click();
      await propertyDrawer.waitFor({state:'hidden'});
      assert.equal(await catalogue.locator('.we-category-price').count(),0,'redundant pricing button removed');
      assert.equal(await catalogue.locator('.we-solution-desc a').count(),0,'solution descriptions have no Learn more link');
      assert.equal(await catalogue.locator('.we-solution-cta').count(),4);
      assert.equal(await catalogue.locator('.we-solutions-intro').count(),1);
      assert.equal(await catalogue.locator('.we-solution-highlights span').count(),12);
      assert.equal(await catalogue.locator('.we-solution-hook').count(),4,'one hook per card');
      assert.deepEqual(await catalogue.locator('.we-solution-cta').allInnerTexts(),Array(4).fill('Unlock offer'));
      assert.deepEqual(await catalogue.locator('.we-solution-highlights svg path').evaluateAll(els=>els.map(e=>e.getAttribute('d'))),Array(12).fill('m5 12 4 4L19 6'));
      assert.equal(await catalogue.locator('.section-title').evaluate(e=>getComputedStyle(e).marginBottom),'30px');
      const solutionLayout=await catalogue.locator('.we-solution-row').first().evaluate(e=>{
        const box=s=>e.querySelector(s).getBoundingClientRect();
        const image=box('.we-solution-image'),head=box('.we-solution-heading'),features=box('.we-solution-highlights'),price=box('.we-solution-pricing'),hook=box('.we-solution-hook'),cta=box('.we-solution-cta');
        const rate=box('.we-solution-rate-copy');
        return {stacked:image.bottom<=head.top+1,side:image.right<=head.left+1,ordered:head.bottom<=features.top+1&&features.bottom<=price.top+1&&price.bottom<=hook.top+1,actionSide:rate.right<=cta.left+1&&Math.abs((rate.top+rate.bottom)/2-(cta.top+cta.bottom)/2)<=2,actionBelow:hook.bottom<=cta.top+1,height:e.getBoundingClientRect().height,ctaColor:getComputedStyle(e.querySelector('.we-solution-cta')).backgroundColor};
      });
      assert.ok(solutionLayout.ordered,'heading, description, highlights, price and hook in order');
      assert.ok(width<=640?solutionLayout.actionBelow:solutionLayout.actionSide,'CTA aligns with pricing on desktop and stacks on mobile '+JSON.stringify(solutionLayout));
      if(width>640)assert.ok(solutionLayout.height<=260,'compact desktop card '+JSON.stringify(solutionLayout));
      assert.ok(width<=640?solutionLayout.stacked:solutionLayout.side,'responsive photo layout');
      assert.equal(solutionLayout.ctaColor,'rgb(237, 32, 36)','Emlen red CTA');
      assert.ok(await catalogue.evaluate(e=>e.scrollWidth<=e.clientWidth+1),'solutions fit viewport');
      await catalogue.locator('.we-solution-cta').first().click();
      const dialog=page.locator('#weOfferDialog');
      await dialog.waitFor({state:'visible'});
      assert.equal(await dialog.locator('#weOfferSelection').innerText(),'One Person Office · Jayanagar');
      assert.deepEqual(await dialog.locator('input,textarea').evaluateAll(els=>els.map(e=>[e.name,e.required])),[['name',true],['phone',true],['email',true]]);
      await page.keyboard.press('Escape');
      await dialog.waitFor({state:'hidden'});
      await catalogue.locator('.we-solution-cta').nth(1).click();
      await dialog.waitFor({state:'visible'});
      assert.equal(await dialog.locator('#weOfferSelection').innerText(),'Small Team Office · Jayanagar');
      // Mock the existing shared delivery path: do not send a real lead.
      await page.evaluate(()=>{window.EmlenLead.deliver=(message,payload,status)=>{window.__offerTest={message,payload};return Promise.resolve({mode:'api'})}});
      await dialog.locator('#weOfferFirst').fill('Test User');
      assert.equal(await dialog.locator('input').count(),3);
      await dialog.locator('#weOfferMobile').fill('9876543210');
      await dialog.locator('button[type=submit]').click();
      assert.equal(await page.evaluate(()=>!!window.__offerTest),false,'missing email prevents sending');
      await dialog.locator('#weOfferEmail').fill('test@example.com');
      await dialog.locator('button[type=submit]').click();
      await page.waitForFunction(()=>!!window.__offerTest);
      const lead=await page.evaluate(()=>window.__offerTest.payload);
      assert.equal(lead.office,'Small Team Office');
      assert.equal(lead.name,'Test User');
      assert.equal(lead.workspaceType,'Private Office');
      assert.equal(lead.source,'workspaces-unlock-offer');
      assert.equal(lead.email,'test@example.com');
      await dialog.locator('.we-offer-close').click();
      await dialog.waitFor({state:'hidden'});
      await page.close();
      console.log('WORKSPACES UI OK: width=' + width);
    }
    const response = await browser.newPage();
    const sitemap = await response.request.get(BASE + '/sitemap.xml');
    assert.equal(sitemap.status(), 200, 'empty deployment-compatibility sitemap is served');
    const sitemapText = await sitemap.text();
    assert.ok(!sitemapText.includes('<loc>') && !sitemapText.includes('<url>'),
      'the compatibility sitemap contains no public URLs');
    const robots = await (await response.request.get(BASE + '/robots.txt')).text();
    assert.ok(!robots.includes('Sitemap:'), 'no sitemap is advertised');
    for (const path of ['/', '/workspaces/', '/managed-office/south-bangalore/',
                        '/managed-office/one-person-office/']) {
      await response.goto(BASE + path);
      const flags = (await response.locator('meta[name="robots"]').getAttribute('content'))
        .split(',').map(x => x.trim());
      assert.ok(flags.includes('noindex') && flags.includes('nofollow'), path + ' excluded from indexes');
    }
    await response.goto(BASE+'/workspaces/');
    await response.locator('footer a[href="/legal/"]').click();
    await response.waitForURL('**/legal/');
    assert.equal(await response.locator('h1').innerText(),'Terms & Policies');
    assert.equal(await response.locator('details.legal-policy').count(),0,'no accordions');
    assert.equal(await response.locator('.legal-directory a').count(),6);
    assert.equal(await response.locator('.legal-directory a[href="/legal/equal-opportunity-statement/"]').count(),0,'equal opportunity excluded from directory');
    assert.equal(await response.locator('.legal-breadcrumb').count(),0);
    await response.waitForFunction(()=>Math.abs(Number(document.querySelector('.legal-main').dataset.visibleNavGap)-80)<=1);
    assert.ok((await response.locator('meta[name="robots"]').getAttribute('content')).includes('noindex'));
    const findOffice=response.locator('.em-nav__cta');
    assert.equal(await findOffice.getAttribute('href'),'/locations/');
    assert.equal(await findOffice.innerText(),'Find Office');
    assert.equal(await findOffice.evaluate(e=>getComputedStyle(e).backgroundColor),'rgb(237, 32, 36)','red primary CTA on legal pages');
    assert.equal(await response.locator('.em-nav__call').innerText(),'Book Day Pass');
    assert.equal(await response.locator('.em-nav__call').evaluate(e=>getComputedStyle(e).borderTopColor),'rgb(237, 32, 36)','red outlined secondary CTA on legal pages');
    await response.locator('.legal-directory a[href="/legal/terms-of-use/"]').click();
    await response.waitForURL('**/legal/terms-of-use/');
    assert.equal(await response.locator('h1').innerText(),'Terms of Use');
    assert.equal(await response.locator('.legal-article a[href="/legal/privacy-policy/"]').count(),2);
    const privacyLink=response.locator('.legal-article a[href="/legal/privacy-policy/"]').first();
    await privacyLink.evaluate(el=>{for(let parent=el.parentElement;parent;parent=parent.parentElement)if(parent.tagName==='DETAILS')parent.open=true});
    await privacyLink.click();
    await response.waitForURL('**/legal/privacy-policy/');
    const policyCards=response.locator('.legal-article .we-policy-section');
    assert.equal(await policyCards.count(),18,'original 18 numbered clauses');
    assert.ok(await response.locator('.we-policy-preamble > p').first().isVisible(),'preamble is plain visible text');
    assert.equal(await policyCards.first().locator('summary').innerText(),'1. INTRODUCTION');
    assert.equal(await policyCards.last().locator('summary').innerText(),'18. COMPLAINTS AND QUESTIONS');
    await response.setViewportSize({width:390,height:844});
    await response.goto(BASE+'/legal/');
    assert.ok(await response.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+2),'legal directory mobile without overflow');
    await response.locator('.legal-directory a[href="/legal/house-rules/"]').click();
    await response.waitForURL('**/legal/house-rules/');
    assert.ok(await response.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+2),'policy mobile without overflow');
    await response.close();
    console.log('WORKSPACES SEO OK');
  } finally {
    await browser.close();
  }
})().catch(e => { console.error(e); process.exit(1); });
