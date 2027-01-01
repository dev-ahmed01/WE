/* Cross-page navigation E2E smoke test at desktop and mobile viewport. */
const { chromium } = require('playwright');
const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');

const BASE = process.argv[2] || 'http://127.0.0.1:8802';
const SHOTS = process.env.EMLEN_NAV_SCREENSHOTS || '/tmp/we-navigation-screenshots';
fs.mkdirSync(SHOTS, { recursive: true });

const routes = [
  '/',
  '/workspaces/',
  '/managed-office/south-bangalore/',
  '/managed-office/one-person-office/'
];


/* Every major page background must be white at both tested breakpoints.
   Nested component backgrounds are intentionally not included in this assertion. */
async function checkPageBackground(page,route){
  const state = await page.evaluate(() => {
    const selectors = 'html,body,body > main,body > section,body > main > section,body > footer';
    return [...document.querySelectorAll(selectors)].map(el => {
      const style=getComputedStyle(el);
      return {element:el.tagName+'#'+el.id+'.'+el.className, color:style.backgroundColor,image:style.backgroundImage,hero:el.matches('section.hero,section.hero-section,section.we-hero.hp.hp-b'),role:style.getPropertyValue('--we-section-family').trim()};
    });
  });
  assert.ok(state.length>=8,route+': main sections found');
  for(const surface of state){
    assert.equal(surface.color,'rgb(255, 255, 255)',route+': approved surface '+surface.element);
    if(surface.hero){
      assert.equal(surface.role,'hero',route+': documented hero family');
      if(route==='/workspaces/'){
        assert.equal(surface.image,'none','approved plain property hero');
        continue;
      }
      // Chromium serializes alpha channels with rounding. Check both colors and
      // their numerical opacity, not the exact decimal string.
      const colors=[...surface.image.matchAll(/rgba\(\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)\s*,\s*([\d.]+)\s*\)/g)].map(m=>m.slice(1).map(Number));
      assert.equal((surface.image.match(/radial-gradient\(/g)||[]).length,2,route+': two hero washes '+surface.image);
      assert.ok(colors.some(([r,g,b,a])=>r===255&&g===185&&b===0&&Math.abs(a-.065)<.006),route+': restrained yellow wash '+surface.image);
      assert.ok(colors.some(([r,g,b,a])=>r===237&&g===32&&b===36&&Math.abs(a-.055)<.006),route+': restrained red wash '+surface.image);
    }else{
      assert.equal(surface.image,'none',route+': white section without competing gradient '+surface.element);
      if(surface.element.startsWith('SECTION'))assert.ok(['cards','lead-magnet','subsection'].includes(surface.role),route+': section family '+surface.element);
    }
  }
}


/* Nine typography roles from WE Design System. Check real computed CSS, not token names alone. */
async function checkTypography(page,route,mobile){
  const main = await page.locator('h1').first().evaluate(el => {
    const s=getComputedStyle(el);return {size:parseFloat(s.fontSize),weight:s.fontWeight,family:s.fontFamily};
  });
  assert.equal(main.weight,'700',route+': main heading weight');
  assert.ok(main.family.includes('Bricolage Grotesque'),route+': main heading face');
  if(mobile) assert.ok(main.size>=32 && main.size<=38,route+': responsive main heading');
  else assert.equal(main.size,48,route+': main heading size');
  const roles = await page.evaluate(() => {
    const pick = selector => {
      const el=document.querySelector(selector);if(!el)return null;
      const s=getComputedStyle(el); return {size:parseFloat(s.fontSize),weight:s.fontWeight,family:s.fontFamily};
    };
    return {
      section:pick('section h2:not(.enquiry-panel h2)'),
      card:pick('.home-solution-tile h3,.cd h3,.we-hl__art h3,.we-hl__txt h3,.hero .card-title'),
      body:pick('.desc,.hp-b .hp-desc p,.solutions-desc,.hero .copy p:not(.eyebrow),.hero-intro'),
      action:pick('.em-nav__cta'),
      anchor:pick('.em-nav__link')
    };
  });
  for(const [role,value] of Object.entries(roles)){
    assert.ok(value,route+': '+role+' present');
    const heading=role==='section'||role==='card';
    assert.ok(value.family.includes(heading?'Bricolage Grotesque':'Poppins'),route+': '+role+' face');
    const weights={section:'700',card:'600',body:'400',action:'600',anchor:'500'};
    assert.equal(value.weight,weights[role],route+': '+role+' weight');
    if(role==='section'&&mobile) assert.ok(value.size>=27 && value.size<=32,route+': responsive section heading');
    else assert.equal(value.size,{section:36,card:mobile&&route==='/'?18:21,body:14,action:13,anchor:14}[role],route+': '+role+' size');
  }
}



/* Verify every section heading, rather than only the first sample. Check the
   specific component roles where legacy selectors previously beat the tokens. */
async function checkTypographyCoverage(page,route,mobile){
  const rows=await page.evaluate(()=>{
    const roles=[
      ['section','section h2:not(.enquiry-panel h2,.we-form-panel h2)'],
      ['form title','.we-form-panel h2,.we-form-panel h3'],
      ['card','.home-solution-tile h3,.home-solution-group>h3,.we-hl__art h3,.we-hl__txt h3,.cd h3,.benefit-card h3,.bn-row-heading,.bn-title,.sol-name,.office-glass strong'],
      ['highlight','.we-form-panel .we-form-kicker,.we-form-panel .form-kicker,.metric>span:not(.star),.stat-card>span:not(.star),.stat-card.glass p,.eq-s>span'],
      ['subheading','.faq-item summary,button.faq-toggle,.faq-q span:first-child,.ql h4,.cz-label'],
      ['bullet','.bn-points li,.bn-row-points li,.consult-points li,.lm-points li,.ap-ls li'],
      ['body','.bn-text,.bn-row-desc,.we-hl__txt p,.we-form-intro,.form-subtitle,.section-note'],
      ['button','.we-form-main button[type=submit],.em-nav__cta,.em-nav__call,.sol-link,.consult-call,.consult-call strong,.lm-cta-main,.lm-cta-num'],
      ['anchor','.em-nav__link']
    ];
    return roles.flatMap(([role,sel])=>[...document.querySelectorAll(sel)].map(e=>{
      const s=getComputedStyle(e);
      return {role,text:e.textContent.trim().slice(0,70),size:parseFloat(s.fontSize),weight:s.fontWeight,family:s.fontFamily,option:e.matches('#offices .office-glass strong'),solutionTile:e.matches('.home-solution-tile h3')};
    }));
  });
  assert.ok(rows.filter(x=>x.role==='section').length>=4,route+': section coverage');
  for(const r of rows){
    const label=route+' '+r.role+' '+r.text;
    const head=['section','card','form title'].includes(r.role);
    const size={'section':36,'card':21,'form title':21,'highlight':16,'subheading':16,'bullet':16,'body':14,'button':13,'anchor':14}[r.role];
    const weight={'section':'700','card':'600','form title':'600','highlight':'600','subheading':'600','bullet':'400','body':'400','button':'600','anchor':'500'}[r.role];
    assert.ok(r.family.includes(head?'Bricolage Grotesque':'Poppins'),label+' font');
    assert.equal(r.weight,r.option?'600':weight,label+' weight');
    if(mobile&&r.role==='section')assert.ok(r.size>=27 && r.size<=32,label+' responsive size');
    else assert.equal(r.size,r.option||mobile&&r.solutionTile?18:size,label+' size');
  }
  console.log('TYPOGRAPHY COVERAGE OK: '+route+' '+(mobile?'mobile':'desktop')+' ('+rows.length+' elements)');
}


async function checkButtons(page,route,mobile){
  const items=await page.evaluate(()=>[...document.querySelectorAll('button,a')].filter(e=>!e.closest('[inert],.em-nav-replaced')&&e.getClientRects().length&&getComputedStyle(e).visibility==='visible').map(e=>{
    const s=getComputedStyle(e);
    return {navLink:e.matches('.em-nav__link,.em-nav__mobile-link'),role:s.getPropertyValue('--we-control-role').trim(),text:e.textContent.trim().slice(0,65),font:s.fontFamily,size:s.fontSize,weight:s.fontWeight,radius:s.borderRadius,border:s.borderTopWidth,bg:s.backgroundColor,img:s.backgroundImage,borderColor:s.borderTopColor,color:s.color,secondaryHero:e.matches('#top.hero .actions .button:nth-child(2)')};
  }).filter(x=>x.role));
  assert.ok(items.length>=5,route+': shared button roles applied');
  for(const i of items){
    const label=route+' '+i.role+' '+i.text;
    assert.ok(i.font.includes('Poppins'),label+' font');
    if(i.role!=='icon'){assert.equal(i.size,i.navLink?'14px':'13px',label+' size');assert.equal(i.weight,i.navLink?'500':i.role==='anchor'?'400':'600',label+' weight');}
    if(i.role==='main'){assert.equal(i.radius,'13px',label+' radius');assert.equal(i.border,'0px',label+' border');assert.ok(['rgb(237, 32, 36)','rgb(255, 185, 0)','rgb(22, 22, 22)'].includes(i.bg),label+' approved solid color '+i.bg);}
    if(i.role==='secondary')assert.equal(i.radius,'13px',label+' radius');
    if(i.role==='hero-action'){
      assert.equal(i.radius,'13px',label+' radius');
      assert.equal(i.border,'1px',label+' outline');
      if(i.secondaryHero){
        assert.notEqual(i.borderColor,'rgb(237, 32, 36)',label+' neutral border until hover');
        assert.equal(i.color,'rgb(22, 22, 22)',label+' neutral text');
        assert.ok(i.img.includes('gradient')&&!i.img.includes('rgb(237, 32, 36)'),label+' neutral frosted surface');
      }else assert.ok(i.img.includes('rgb(237, 32, 36)'),label+' directional brand fill');
    }
    if(i.role.startsWith('pill'))assert.equal(i.radius,'999px',label+' pill radius');
    if(i.role==='fit-choice')assert.equal(i.radius,'10px',label+' rectangular choice radius');
  }
  assert.equal(await page.locator('.em-nav__cta').evaluate(e=>getComputedStyle(e).backgroundColor),'rgb(237, 32, 36)',route+': red Find Office navigation CTA');
  const c=page.locator('.we-form-main button[type=submit]');
  assert.equal(await c.evaluate(e=>getComputedStyle(e).backgroundColor),'rgb(237, 32, 36)',route+': primary callback red');
  console.log('BUTTON SYSTEM OK: '+route+' '+(mobile?'mobile':'desktop')+' ('+items.length+' controls)');
}


/* Verify the actual card surfaces and role coverage at both breakpoints.
   Existing interaction tests remain responsible for navigation and animations. */
async function checkCardFamilies(page,route,mobile){
  const data=await page.evaluate(()=>{
    const families={
      'highlight-illustration':'.we-hl__card',
      'benefit-a':'.eq-c:not(.eq-s),.benefit-card',
      'highlight-point':'#weAm .we-am__item,.eq-c.eq-s,.metric,.stat-card',
      'process':'#how-it-works .hs-card',
      'benefit-b':'#benefits .bn-card,#benefits .bn-row',
      'accordion':'.faq-item',
      'testimonial':'.tq,.t-card,.testimonial',
      'option-a':'#weGal .we-tile',
      'option-b':'.lk,.office-tile,.sol-card,.location-card.choose-location,.we-lc__photo'
    };
    return Object.entries(families).flatMap(([family,sel])=>[...document.querySelectorAll(sel)].filter(e=>e.getClientRects().length).map(e=>{
      const s=getComputedStyle(e);
      return {family,role:s.getPropertyValue('--we-card-family').trim(),cls:e.className,
        radius:s.borderRadius,bg:s.backgroundColor,bgImage:s.backgroundImage,shadow:s.boxShadow,
        photo:!!e.querySelector('img'),art:e.querySelectorAll('.we-hl__art svg').length,titlePanel:!!e.querySelector('.we-hl__art > h3')};
    }));
  });
  assert.equal(data.filter(c=>c.family==='highlight-illustration').length,route==='/'?0:4,route+': correct shared illustration card count');
  for(const c of data){
    const label=route+' '+c.family+' '+c.cls;
    assert.equal(c.role,c.family,label+' shared family');
    const radii={'highlight-illustration':mobile?'22px':'24px','highlight-point':mobile?'16px':'18px',
      'accordion':mobile?'16px':'18px','option-a':mobile?'18px':'20px'};
    assert.equal(c.radius,radii[c.family]||(mobile?'22px':'24px'),label+' shared radius');
    if(['highlight-illustration','benefit-a','highlight-point','process','accordion','testimonial'].includes(c.family)){
      assert.equal(c.bg,'rgb(255, 255, 255)',label+' white surface');
      assert.equal(c.bgImage,'none',label+' no competing fill');
    }
    if(c.family==='highlight-illustration'){
      assert.equal(c.art,1,label+' quadrant symbol only');assert.ok(c.titlePanel,label+' heading in dotted panel');
    }
  }
  assert.ok(await page.locator('.we-hl__card > .we-hl__art').evaluateAll(els=>els.every(e=>getComputedStyle(e).borderRadius===getComputedStyle(e.parentElement).borderRadius)),route+': matching inner and outer highlight radii');
  if(route==='/')return; // The homepage now has icon-based solution groups; other pages retain quadrant cards.
  const cards=page.locator('[data-card-variant="quadrant"] .we-hl__card');
  const panels=await cards.evaluateAll(els=>els.map(el=>{
    const a=el.querySelector('.we-hl__art'),h=a.querySelector('h3'),p=el.querySelector('.we-hl__txt p'),q=a.querySelector('.we-quadrant-symbol'),ar=a.getBoundingClientRect(),hr=h.getBoundingClientRect(),pr=p.getBoundingClientRect(),qr=q.getBoundingClientRect();
    return {aria:a.getAttribute('aria-hidden'),heading:getComputedStyle(h).fontSize,height:ar.height,minHeight:getComputedStyle(a).minHeight,layoutHeight:a.offsetHeight,divider:getComputedStyle(q,'::before').display,texture:getComputedStyle(a,'::before').backgroundImage,fit:hr.right<=qr.left+1&&hr.bottom<=ar.bottom+1,desc:pr.top>=ar.bottom-.5,ratio:(qr.width/ar.width),path:q.querySelector('path').getAttribute('d'),tab:el.tabIndex,stroke:getComputedStyle(q.querySelector('line')).strokeWidth,highlightStroke:getComputedStyle(q.querySelector('path')).strokeWidth,fill:getComputedStyle(el,'::before').backgroundImage};
  }));
  assert.deepEqual(panels.map(p=>p.path),['M24 3 V24 H45','M45 24 H24 V45','M24 45 V24 H3','M3 24 H24 V3'],route+': four distinct quadrants');
  for(const p of panels){assert.equal(p.aria,null);assert.equal(p.heading,'21px');assert.equal(p.minHeight,mobile?'60px':'62px',route+': panel minimum height '+JSON.stringify(p));assert.ok(p.layoutHeight>=(mobile?60:62)&&p.height>=(mobile?59.5:61.5),route+': actual panel height '+JSON.stringify(p));assert.equal(p.divider,'none',route+': no divider before plus');assert.ok(p.texture.includes('radial-gradient'));assert.ok(p.fit&&p.desc&&Math.abs(p.ratio-.25)<.02,route+': panel split and text fit '+JSON.stringify(p));assert.equal(p.tab,0);assert.equal(p.stroke,'5px');assert.equal(p.highlightStroke,'5px');assert.ok(p.fill.includes('radial-gradient')&&p.fill.includes('237, 32, 36'),route+': radial fill');}
  const first=cards.first(),second=cards.nth(1);
  if(mobile){
    await first.tap();
    assert.ok(await first.evaluate(e=>e.classList.contains('is-active')),route+': tap activates card');
    await second.tap();
    assert.ok(await second.evaluate(e=>e.classList.contains('is-active')));assert.ok(await first.evaluate(e=>!e.classList.contains('is-active')));
    await second.tap();
    assert.ok(await second.evaluate(e=>!e.classList.contains('is-active')));
  }else{
    const previousMotion=await page.evaluate(()=>matchMedia('(prefers-reduced-motion: reduce)').matches?'reduce':'no-preference');
    await page.emulateMedia({reducedMotion:'no-preference'});
    await first.scrollIntoViewIfNeeded();await page.mouse.move(0,0);await first.hover({position:{x:15,y:20}});
    const origin=await first.evaluate(e=>{const s=e.style,p=getComputedStyle(e,'::before');return {x:parseFloat(s.getPropertyValue('--we-fill-x')),y:parseFloat(s.getPropertyValue('--we-fill-y')),duration:p.transitionDuration}});
    assert.ok(Math.abs(origin.x-15)<=4&&Math.abs(origin.y-20)<=4&&origin.duration.includes('0.8s'),route+': pointer-origin fill '+JSON.stringify(origin));
    await page.waitForFunction(()=>{const e=document.querySelector('[data-card-variant="quadrant"] .we-hl__card');return Math.abs(new DOMMatrix(getComputedStyle(e,'::before').transform).a-1)<.001&&getComputedStyle(e.querySelector('.we-q-highlight')).strokeDashoffset==='0px'&&getComputedStyle(e.querySelector('h3')).color==='rgb(255, 255, 255)'&&getComputedStyle(e.querySelector('.we-hl__art')).backgroundColor==='rgb(201, 22, 27)'});
    await page.waitForFunction(()=>{const e=document.querySelector('[data-card-variant="quadrant"] .we-hl__card');return ['.we-q-horizontal','.we-q-vertical'].every(s=>getComputedStyle(e.querySelector(s)).stroke==='rgb(255, 255, 255)')});
     const state=await first.evaluate(e=>({panel:getComputedStyle(e.querySelector('.we-hl__art')).backgroundColor,ink:getComputedStyle(e.querySelector('h3')).color,desc:getComputedStyle(e.querySelector('p')).color,yellow:getComputedStyle(e.querySelector('.we-q-highlight')).stroke}));
    assert.deepEqual(state,{panel:'rgb(201, 22, 27)',ink:'rgb(255, 255, 255)',desc:'rgb(255, 255, 255)',yellow:'rgb(255, 185, 0)'},route+': reference hover colours');
    await page.mouse.move(0,0);await page.waitForFunction(()=>{const e=document.querySelector('[data-card-variant="quadrant"] .we-hl__card');return Math.abs(new DOMMatrix(getComputedStyle(e,'::before').transform).a)<.001&&getComputedStyle(e.querySelector('h3')).color==='rgb(22, 22, 22)'});
    await page.emulateMedia({reducedMotion:'reduce'});
    await first.hover({position:{x:15,y:20}});
    const reduced=await first.evaluate(e=>({duration:getComputedStyle(e,'::before').transitionDuration,scale:new DOMMatrix(getComputedStyle(e,'::before').transform).a}));
    assert.deepEqual(reduced,{duration:'0s',scale:1},route+': reduced-motion static fill');
    await page.mouse.move(0,0);
    await page.emulateMedia({reducedMotion:previousMotion});
  }
  console.log('CARD SYSTEM OK: '+route+' '+(mobile?'mobile':'desktop')+' ('+data.length+' cards)');
}


async function checkSectionPanels(page,route,mobile){
  const items=await page.evaluate(()=>Array.from(document.querySelectorAll('#find-fit .mm,.ap .dp,#other-solutions,.cz-panel,.we-gal__shell,.we-lc__mapcard,.we-form-panel:not(#speak-dialog *)')).map(el=>{
    const s=getComputedStyle(el);return {cls:el.className,role:s.getPropertyValue('--we-section-panel').trim(),radius:s.borderRadius,bg:s.backgroundImage};
  }));
  for(const item of items){
    assert.ok(['lead-magnet','subsection'].includes(item.role),route+': panel role '+item.cls);
    assert.equal(item.radius,mobile?'25px':'30px',route+': shared panel radius '+item.cls);
    assert.ok(item.bg.includes('linear-gradient'),route+': retained glass or brand surface '+item.cls);
  }
  if(route==='/workspaces/'){
    const more=page.locator('#wePropertyMore'),drawer=page.locator('#wePropertyDrawer');
    assert.equal(await more.count(),1);
    assert.equal(await more.innerText(),'View more');
    assert.equal(await drawer.getAttribute('data-ready'),'true');
    assert.ok(!(await drawer.isVisible()),'description drawer initially closed');
    await more.click();
    await drawer.waitFor({state:'visible'});
    await page.waitForFunction(()=>{const d=document.getElementById('wePropertyDrawer');return d.open&&Math.abs(d.getBoundingClientRect().right-innerWidth)<1});
    assert.ok(await drawer.locator('p').last().isVisible(),'full property description visible');
    await page.locator('#wePropertyDrawerClose').click();
    await drawer.waitFor({state:'hidden'});
    await page.waitForFunction(()=>document.activeElement?.id==='wePropertyMore');
    await more.click();await drawer.waitFor({state:'visible'});
    await page.keyboard.press('Escape');await drawer.waitFor({state:'hidden'});
    const tiles=page.locator('#weGal .we-tile');
    assert.ok(await tiles.count()>=5,'gallery tiles retained');
    for(const tile of await tiles.all()){
      assert.equal(await tile.evaluate(e=>getComputedStyle(e,'::before').content),'none','no View photo overlay');
    }
  }
}


async function checkFaqIndicators(page,route){
  if(route==='/')return;
  const side=page.locator(':is(#faq,#faqs) :is(.faq-left,.faq-copy,.faq-side)').first();
  const sideStyle=await side.evaluate(el=>({position:getComputedStyle(el).position,align:getComputedStyle(el).alignSelf}));
  assert.equal(sideStyle.position,(await page.viewportSize()).width>=1101?'sticky':'relative',route+': FAQ side remains anchored');
  assert.equal(sideStyle.align,'start',route+': FAQ left aligns at top');
  assert.equal(await side.locator('a').count(),0,'FAQ introduction has no CTA');
  if((await page.viewportSize()).width>=1101){
    const aligned=await side.evaluate(e=>{const r=e.closest('.faq-grid,.faq-layout').getBoundingClientRect(),l=e.closest('.faq-grid,.faq-layout').querySelector('.faq-list').getBoundingClientRect();return Math.abs(r.top-l.top)<=1});
    assert.ok(aligned,route+': FAQ list begins at grid top');
  }
  const questions=page.locator('.faq-item');
  assert.ok(await questions.count()>0,route+': FAQ questions retained');
  const button=questions.first().locator('summary,button.faq-q,button.faq-toggle').first();
  const icon=button.locator('.plus,.faq-sign,span.faq-toggle').first();
  const state=()=>icon.evaluate(e=>{const p=getComputedStyle(e,'::before'),s=getComputedStyle(e);return {symbol:p.content,transform:s.transform,w:s.width,h:s.height};});
  const expanded=()=>button.evaluate(e=>e.tagName==='SUMMARY'?e.parentElement.open:e.getAttribute('aria-expanded')==='true');
  if(await expanded())await button.click();
  assert.equal((await state()).symbol,'"+"',route+': collapsed plus');
  await button.scrollIntoViewIfNeeded();
  await button.click();
  assert.equal(await expanded(),true,route+': FAQ expanded');
  assert.deepEqual(await state(),{symbol:'"−"',transform:'none',w:'30px',h:'30px'},route+': expanded minus, not rotated cross');
  await button.click();
  assert.equal(await expanded(),false,route+': FAQ collapsed');
  assert.equal((await state()).symbol,'"+"',route+': plus restored');
}


async function checkSharedFooter(page){
  const priorScroll=await page.evaluate(()=>({x:scrollX,y:scrollY}));
  const footer=page.locator('footer.we-universal-footer');
  assert.equal(await footer.count(),1,'exactly one shared footer');
  const login=footer.locator('.we-footer-login');
  assert.equal(await login.getAttribute('href'),'https://hub.workspacebyemlen.com/login');
  assert.equal(await footer.locator('.we-footer-brand .we-footer-login').count(),1,'login in left brand column');
  assert.equal(await footer.locator('.we-footer-bottom .we-footer-login').count(),0);
  const icons=footer.locator('.we-footer-socials a');
  assert.equal(await icons.count(),6,'two social and four AI icons');
  assert.equal(await footer.locator('.we-footer-ai-row a').count(),4);
  assert.equal(await footer.locator('.we-footer-follow-row a').count(),2);
  assert.equal(await footer.locator('.we-footer-brand .we-footer-ai').count(),0);
  assert.equal(await footer.locator('.we-footer-right .we-footer-ai').count(),4);
  assert.equal(await footer.locator('.we-footer-right .we-footer-follow-row a').count(),0);
  assert.equal(await footer.locator('.we-footer-bottom .we-footer-follow-row a').count(),2,'social buttons in closing copyright row');
  assert.ok(await footer.locator('.we-footer-follow-row svg').evaluateAll(els=>els.every(e=>getComputedStyle(e).fill==='rgb(89, 89, 89)')),'monochrome social marks');
  assert.ok(await footer.locator('.we-footer-bottom').evaluate(e=>{const row=e.getBoundingClientRect(),copy=e.querySelector('small').getBoundingClientRect(),social=e.querySelector('.we-footer-follow-row').getBoundingClientRect();return Math.abs(row.right-social.right)<=2&&(innerWidth>640?Math.abs((copy.top+copy.bottom)-(social.top+social.bottom))<=4:social.top>=copy.bottom-1||social.left>=copy.right); }),'socials right-aligned with copyright without overlap');
  assert.ok(await footer.locator('.we-footer-brand').evaluate(e=>e.querySelector('.we-footer-login').getBoundingClientRect().top>=e.querySelector('p').getBoundingClientRect().bottom+8),'login directly below brand copy');
  for(const ai of await footer.locator('.we-footer-ai').all()){const href=new URL(await ai.getAttribute('href'));assert.ok(['chatgpt.com','www.perplexity.ai','claude.ai','gemini.google.com'].includes(href.hostname));if(['chatgpt.com','www.perplexity.ai'].includes(href.hostname))assert.match(href.searchParams.get('q'),/Workspace by Emlen/);assert.equal(await ai.getAttribute('target'),'_blank');}
  await page.mouse.move(0,0);
  assert.deepEqual(await login.evaluate(e=>{const s=getComputedStyle(e);return {bg:s.backgroundColor,color:s.color,opacity:s.opacity,role:s.getPropertyValue('--we-control-role').trim(),border:s.borderTopWidth};}),{bg:'rgb(237, 32, 36)',color:'rgb(255, 255, 255)',opacity:'1',role:'main',border:'0px'},'solid red visible login');
  assert.doesNotMatch(await footer.textContent(),/enquir/i,'no enquiry wording anywhere in the shared footer, including inactive tabs');
  const s=await footer.evaluate(e=>{const c=getComputedStyle(e),grid=e.querySelector('.we-footer-grid'),bottom=e.querySelector('.we-footer-bottom');return {top:c.borderTopWidth,space:c.paddingTop,bg:c.backgroundColor,align:c.textAlign,columns:getComputedStyle(grid).gridTemplateColumns.split(' ').length,bottom:getComputedStyle(bottom).borderTopWidth,width:innerWidth,overflow:e.scrollWidth>e.clientWidth+2}});
  assert.equal(s.top,'0px','footer has no top separator');
  assert.equal(s.space,s.width<=640?'47px':s.width<=760?'63px':'78px','consistent responsive footer clearance');
  assert.equal(s.bg,'rgb(255, 255, 255)');
  assert.equal(s.align,'left');
  assert.equal(s.columns,s.width<=1100?2:4);
  assert.equal(s.bottom,'0px','no footer divider');
  assert.ok(!s.overflow,'footer fits viewport');
  assert.deepEqual(await footer.locator('h4').allTextContents(),['Solutions','Workspaces','Contact','Legal']);
  const legalColumn=footer.locator('.we-footer-legal-column');
  assert.deepEqual(await legalColumn.locator('a').allTextContents(),['All policies','Privacy Policy','Terms and Conditions','Payment & Refund','House Rules']);
  assert.ok(await footer.evaluate(e=>{
    const workspace=e.querySelector('.we-footer-properties');
    const links=workspace.querySelector('ul').getBoundingClientRect();
    const contact=workspace.querySelector('.we-footer-contact').getBoundingClientRect();
    const legal=e.querySelector('.we-footer-legal-column').getBoundingClientRect();
    const ai=e.querySelector('.we-footer-icon-group').getBoundingClientRect();
    return contact.top>=links.bottom+16&&ai.top>=legal.bottom+14
      &&Math.abs(contact.left-links.left)<2&&Math.abs(ai.left-legal.left)<2;
  }),'Contact below Workspaces and AI directly below Legal');
  assert.ok(await footer.locator('.we-footer-inner').evaluate(e=>Math.abs(e.getBoundingClientRect().left-(innerWidth-e.getBoundingClientRect().right))<2),'equal footer outer padding');
  assert.equal(await footer.locator('.we-footer-solution-grid').locator('> *').count(),2,'all products fit into two editorial footer columns');
  assert.equal(await footer.locator('.we-footer-solutions a').count(),14);
  assert.ok(await footer.locator('.we-footer-solutions h5').evaluateAll(els=>els.every(e=>Number(getComputedStyle(e).fontWeight)>=700)),'solution group headings are bold');
  assert.equal(await footer.locator('.we-footer-properties > ul a').count(),6);
  assert.equal(await footer.locator('.we-footer-properties a').first().innerText(),'All workspaces');
  assert.equal(await footer.locator('.we-footer-solutions a').evaluateAll(els=>new Set(els.map(e=>e.textContent)).size),14,'no duplicate selected products in footer');
  const directory=footer.locator('.we-footer-directory');
  assert.ok(await directory.evaluate(e=>e.nextElementSibling?.classList.contains('we-footer-bottom')&&e.nextElementSibling===e.parentElement.lastElementChild),'location explorer above closing copyright');
  assert.equal(await directory.count(),1);
  assert.equal(await directory.locator(':scope > summary').innerText(),'Explore workspaces by location');
  const summary=directory.locator(':scope > summary');
  // Use an instant, centered scroll before real pointer input. Mobile
  // smooth scrolling and lazy image layout can otherwise move the hit target.
  const clickSummary=async()=>{
    await summary.evaluate(e=>e.scrollIntoView({block:'center',inline:'nearest',behavior:'instant'}));
    await summary.click({trial:true,timeout:10000}).catch(async error=>{
      const diagnostics=await summary.evaluate(e=>{const rect=n=>{const r=n.getBoundingClientRect();return {x:r.x,y:r.y,w:r.width,h:r.height,bottom:r.bottom}};const r=e.getBoundingClientRect(),hit=document.elementFromPoint(r.x+r.width/2,r.y+r.height/2),grid=e.closest('footer').querySelector('.we-footer-grid');return {summary:rect(e),grid:rect(grid),hit:hit?.outerHTML.slice(0,250),width:innerWidth,scrollWidth:document.documentElement.scrollWidth,scrollY,visualViewport:window.visualViewport?{width:visualViewport.width,height:visualViewport.height,offsetTop:visualViewport.offsetTop,scale:visualViewport.scale}:null};});
      console.error('FOOTER HIT TEST',JSON.stringify(diagnostics));throw error;
    });
    await summary.click();
  };
  await clickSummary();
  const categories=directory.getByRole('tab');
  const layout=await directory.locator('.we-footer-categories').evaluate(e=>({columns:getComputedStyle(e).gridTemplateColumns.split(' ').length,width:innerWidth,top:getComputedStyle(e.parentElement).borderTopWidth,categoryTop:getComputedStyle(e.firstElementChild).borderTopWidth}));
  assert.equal(layout.columns,layout.width<=640?2:layout.width<=1100?3:5,'responsive category tabs');
  assert.equal(layout.top,'0px');assert.equal(layout.categoryTop,'0px');
  assert.deepEqual(await categories.allTextContents(),['Office space','Coworking','Meeting & event spaces','Virtual office','On-demand workspace']);
  const office=directory.getByRole('tabpanel',{name:'Office space',exact:true});
  assert.ok(await office.getByRole('link',{name:'Managed office in Bangalore',exact:true}).isVisible());
  assert.ok(await office.getByRole('link',{name:'Managed office in Birmingham',exact:true}).isVisible());
  const cityLayout=await office.locator('.we-footer-city-grid').evaluate(e=>({columns:getComputedStyle(e).gridTemplateColumns.split(' ').length,width:innerWidth,overflow:e.scrollWidth>e.clientWidth+2}));
  assert.equal(cityLayout.columns,cityLayout.width<=640?1:2);
  assert.ok(!cityLayout.overflow,'city links fit shared panel');
  await categories.nth(1).click();
  assert.equal(await categories.nth(1).getAttribute('aria-selected'),'true');
  assert.equal(await office.isVisible(),false);
  assert.ok(await directory.getByRole('tabpanel',{name:'Coworking',exact:true}).getByRole('link',{name:'Dedicated desk in Bangalore',exact:true}).isVisible());
  assert.equal(await directory.locator('[role="tabpanel"]:visible').count(),1);
  await categories.nth(1).press('ArrowLeft');
  assert.equal(await categories.first().getAttribute('aria-selected'),'true');
  assert.ok(await office.isVisible());
  await clickSummary();
  await page.evaluate(({x,y})=>{document.activeElement?.blur();scrollTo({left:x,top:y,behavior:'instant'});},priorScroll);
}
async function checkFinalConsistency(page,route,mobile){
  await checkSharedFooter(page);
  const founder=page.locator('.we-founder-note');
  assert.equal(await founder.count(),1,route+': founder introduction');
  assert.ok(await founder.getByText('Amaan Mirza',{exact:true}).isVisible());
  assert.ok(await founder.locator('img').evaluate(async e=>{await e.decode();return e.naturalWidth===96}));
  assert.ok((await founder.textContent()).includes('109+ companies'));
  const trust=page.locator(route==='/'?'#enquire .eq-l':route==='/workspaces/'?'#enquiry .enquiry-copy':'#why-us :is(.why-copy,.why-left)');
  const copy=await trust.textContent();
  for(const value of ['No Deception in Dealing','No Unnecessary Constraints','No Compromise on Quality','No Hidden Terms & Charges','500+','109+'])assert.ok(copy.includes(value),route+': '+value);
  assert.equal(await trust.locator('.we-value-plus').count(),4,route+': four branded promise cards');
  assert.ok(await trust.locator('.we-value-plus').evaluateAll(icons=>icons.every(icon=>{const card=icon.parentElement,h=card.querySelector('h3'),p=card.querySelector('p');return h.getBoundingClientRect().left>=icon.getBoundingClientRect().right-1&&Math.abs(h.getBoundingClientRect().left-p.getBoundingClientRect().left)<=1;})),route+': value title and copy aligned in a full-width row');
  assert.ok(await trust.locator('.we-value-plus').evaluateAll(icons=>icons.every(icon=>{const h=icon.parentElement.querySelector('h3'),a=icon.getBoundingClientRect(),b=h.getBoundingClientRect();return a.right<=b.left+1&&a.top>=b.top-4&&a.top<=b.bottom;})),route+': branded plus aligned beside heading');
  assert.equal(await page.locator('.we-footer-socials a').count(),6,route+': footer social and AI icons');
  assert.ok(await page.locator('.we-footer-socials a').evaluateAll(els=>els.every(e=>{const s=getComputedStyle(e),r=e.getBoundingClientRect(),ai=e.classList.contains('we-footer-ai');return s.borderTopWidth==='1px'&&s.borderRadius===(ai?'12px':'50%')&&r.width===42&&r.height===42&&s.backgroundColor===(ai?'rgb(244, 245, 246)':'rgb(255, 255, 255)')&&!!e.querySelector('svg path');})),route+': branded AI tiles and circular social buttons');
  assert.equal(await page.getByText('We use your details only to get back to you about this enquiry.',{exact:true}).count(),0);
  assert.ok(!(await trust.innerText()).includes('Rated on Google'),route+': seats replace rating');
  const state=await page.evaluate(()=>{
    const footer=document.querySelector('footer.we-universal-footer');
    const marker=[...document.querySelectorAll('.we-hl__art')].map(e=>({width:getComputedStyle(e,'::after').width,bg:getComputedStyle(e,'::after').backgroundImage,stroke:e.querySelector('svg[stroke-width],svg [stroke-width]')?getComputedStyle(e.querySelector('svg[stroke-width],svg [stroke-width]')).strokeWidth:null}));
    const sections=[...document.querySelectorAll('body > section,body > main > section')].filter(e=>!e.matches('.hero,.hero-section,.we-hero,#how-it-works,.benefits-section')).map(e=>({id:e.id||e.className,top:getComputedStyle(e).paddingTop,bottom:getComputedStyle(e).paddingBottom}));
    const special=[...document.querySelectorAll('section.hero,section.hero-section,section.we-hero,#how-it-works .hs-inner,#benefits.benefits-section:not(.bn-live) .bn-inner')].map(e=>({id:e.id||e.className,bottom:getComputedStyle(e).paddingBottom,top:getComputedStyle(e).paddingTop,hero:e.matches('.hero,.hero-section,.we-hero')}));
    const faq=[...document.querySelectorAll('.faq-item summary,.faq-item button.faq-q,.faq-item button.faq-toggle')].map(e=>getComputedStyle(e).padding);
    return {footer:!!footer,footerLinks:[...footer.querySelectorAll('nav:not(.we-footer-legal-column) a')].map(e=>e.getAttribute('href')),marker,sections,special,faq,scrollWidth:document.documentElement.scrollWidth,width:innerWidth};
  });
  assert.ok(state.footer,route+': common footer');
  if(route==='/'){
    assert.equal(await page.locator('#enquire .eq-l > .bar').count(),0,'no yellow enquiry heading marker');
    assert.equal(await page.locator('.ap-bt').count(),0,'unfinished app download controls removed');
    assert.equal(await page.locator('#dpCta').count(),1,'Day Pass CTA retained');
    assert.equal(await page.locator('#dpCta').getAttribute('href'),'https://hub.workspacebyemlen.com/book','Day Pass uses Hub booking');
  }
  assert.equal(state.footerLinks.length,14,route+': selected workspace solution links without Enterprise & GCC');
  assert.ok(state.footerLinks.includes('/managed-office/one-person-office/'));
  assert.equal(state.marker.length,route==='/'?0:4,route+': correct quadrant marker count');
  for(const m of state.marker){assert.equal(m.bg,'none',route+': legacy plus removed');}
  for(const s of state.sections){
    const property=route==='/workspaces/';
    const top=property&&s.id==='photos'?'15px':property&&s.id==='property-about'?'28px':property&&['property-brochure','testimonials'].includes(s.id)?'18px':'45px';
    const bottom=property&&s.id==='photos'?'0px':property&&['solutions','property-brochure'].includes(s.id)?'18px':'45px';
    assert.equal(s.top,top,route+': spacing '+s.id);
    assert.equal(s.bottom,bottom,route+': section bottom '+s.id);
  }
  for(const s of state.special){assert.equal(s.bottom,'45px',route+': section end '+s.id);if(!s.hero)assert.equal(s.top,'45px',route+': section start '+s.id);}
  for(const f of state.faq)assert.equal(f,mobile?'12px 16px':'12px 20px',route+': common FAQ padding');
  assert.ok(state.scrollWidth<=state.width+2,route+': no horizontal overflow');
  if(route.includes('/managed-office/')){
    const panel=page.locator('#office-checklist .consult-card,#consultation .lm-banner');
    const v=await panel.evaluate(e=>({bg:getComputedStyle(e).backgroundImage,border:getComputedStyle(e).borderTopWidth,shadow:getComputedStyle(e).boxShadow,blur:getComputedStyle(e).backdropFilter}));
    assert.deepEqual(v,{bg:'none',border:'0px',shadow:'none',blur:'none'},route+': common flat consultation');
  }
}

/* Actual form controls must share the approved visual system; never submit personal data. */
async function checkSharedForm(page,route,mobile){
  const form=page.locator('.we-form-main');
  assert.equal(await form.count(),1,route+': one main enquiry form');
  const panel=page.locator('.we-form-panel:not(#speak-dialog *)');
  assert.equal(await panel.count(),1,route+': one glass enclosure');
  const box=await panel.evaluate(el=>{const s=getComputedStyle(el);return {blur:s.backdropFilter,radius:s.borderRadius,title:getComputedStyle(el.querySelector('h2,h3')).fontSize};});
  const glassMatch=await panel.evaluate(el=>{const a=getComputedStyle(el),b=getComputedStyle(document.querySelector('.em-nav'));return {surface:a.backgroundImage===b.backgroundImage,blur:a.backdropFilter===b.backdropFilter,shadow:a.boxShadow===b.boxShadow,edge:a.borderTopColor===b.borderTopColor}});
  assert.ok(Object.values(glassMatch).every(Boolean),route+': exact navigation glass material '+JSON.stringify(glassMatch));
  assert.ok(box.blur.includes('blur(26px)'),route+': common glass blur');
  assert.equal(box.radius,mobile?'25px':'30px',route+': common enclosure radius');
  assert.equal(box.title,'21px',route+': common form heading');
  const fields=await form.locator('.we-field:not([hidden])').evaluateAll(els=>els.map(el=>{
    const c=el.querySelector('input,select,textarea'),label=el.querySelector('label,span');
    return {id:c.id,kind:c.tagName, height:getComputedStyle(c).height,radius:getComputedStyle(c).borderRadius,
      label:getComputedStyle(label).position,placeholder:c.getAttribute('placeholder'),marker:getComputedStyle(el,'::after').display,backgroundImage:getComputedStyle(c).backgroundImage};
  }));
  assert.ok(fields.length>=5,route+': existing form fields preserved');
  for(const f of fields){
    assert.equal(f.radius,'13px',route+': '+f.id+' common field radius');
    assert.equal(f.height,f.kind==='TEXTAREA'?'108px':'54px',route+': '+f.id+' common field height');
    assert.equal(f.label,'absolute',route+': '+f.id+' internal label');
    assert.equal(f.marker,'none',route+': '+f.id+' no wrapper disclosure arrow');
    assert.equal(f.backgroundImage!=='none',f.kind==='SELECT',route+': '+f.id+' disclosure indicator only on select');
    if(f.kind!=='SELECT')assert.equal(f.placeholder,' ',route+': '+f.id+' no conflicting placeholder');
  }
  const first=await form.locator('input[autocomplete=given-name]').count();
  const last=await form.locator('input[autocomplete=family-name]').count();
  const email=await form.locator('input[type=email]').count();
  assert.equal(first,1,route+': first name');assert.equal(last,1,route+': optional last name');assert.equal(email,1,route+': mandatory email');
  assert.equal(await form.locator('input[autocomplete=family-name]').getAttribute('required'),null);
  assert.ok(await form.locator('input[type=email]').evaluate(e=>e.required&&!e.checkValidity()),route+': missing email is invalid');
  assert.equal(await form.locator('input[type=email]').evaluate(e=>e.labels[0].textContent.trim()),'Email');
  assert.equal(await form.locator('input[type=tel]').evaluate(e=>e.labels[0].textContent.trim()),'WhatsApp number');
  assert.ok(await form.locator('input[required],select[required],textarea[required]').evaluateAll(els=>els.every(e=>e.labels?.[0]&&getComputedStyle(e.labels[0],'::after').content.includes('*'))),route+': required fields visibly marked');
  await form.locator('button[type=submit] svg.we-action-chevron').waitFor({state:'attached'});
  assert.equal(await form.locator('button[type=submit] svg.we-action-chevron path').getAttribute('d'),'M9 5l7 7-7 7');
  if(route==='/workspaces/'){
    await page.waitForFunction(()=>Math.abs(Number(document.querySelector('#top.hp-b').dataset.visibleNavGap)-80)<=1);
  }
  if(route==='/managed-office/one-person-office/'){
    assert.equal(await page.locator('#consultation #open-speak').innerText(),'Talk with us');
    assert.equal(await page.locator('#customise').count(),0,'calculator replaced by consultation');
    assert.ok(await page.locator('#consultation').evaluate(e=>!!(e.compareDocumentPosition(document.getElementById('benefits'))&Node.DOCUMENT_POSITION_FOLLOWING)),'consultation precedes benefits');
    assert.equal(await page.locator('#speak-dialog').count(),1);
    assert.equal(await page.locator('#speak-form .we-field').count(),3);
    assert.equal(await page.locator('#speak-dialog').getAttribute('data-ready'),'true','independent consultation handler initialised');
    const consultationTrigger=page.locator('#open-speak');
    const dialog=page.locator('#speak-dialog');
    await consultationTrigger.scrollIntoViewIfNeeded();
    await consultationTrigger.click();
    const activation=await dialog.evaluate(e=>({open:e.open,activation:e.dataset.activation,ready:e.dataset.ready,active:document.activeElement?.id}));
    assert.ok(activation.open,'consultation native modal opened '+JSON.stringify(activation));
    await page.locator('#speak-dialog').waitFor({state:'visible'});
    assert.ok(await page.locator('#speak-dialog').evaluate(e=>e.scrollHeight<=e.clientHeight+1),'consultation fits viewport');
    await page.locator('#speak-close').click();
    await page.locator('#speak-dialog').waitFor({state:'hidden'});
    await page.waitForFunction(()=>Math.abs(Number(document.querySelector('#home.hero-section').dataset.visibleNavGap)-80)<=1);
    const materials=await page.locator('#home .hero-panel,#options .sol-glass,#locations .location-label,#why-us #enquiry.we-form-panel').evaluateAll(els=>{
      const nav=document.querySelector('.em-nav'),s=getComputedStyle(nav),r=getComputedStyle(nav,'::before'),b=getComputedStyle(nav,'::after');
      return els.map(el=>{
        const p=getComputedStyle(el),pr=getComputedStyle(el,'::before'),pb=getComputedStyle(el,'::after');
        return {cls:el.className,clean:p.borderTopColor==='rgba(0, 0, 0, 0)'&&pr.display==='none'&&pb.display==='none',surface:p.backgroundImage===s.backgroundImage&&p.backdropFilter===s.backdropFilter,match:['backgroundImage','backgroundColor','borderTopColor','borderTopWidth','boxShadow','backdropFilter'].every(k=>p[k]===s[k]),reflection:pr.backgroundImage===r.backgroundImage&&pr.zIndex===r.zIndex,rim:['borderTopColor','borderBottomColor','borderTopWidth','borderBottomWidth','opacity','zIndex'].every(k=>pb[k]===b[k]),radius:p.borderRadius};
      });
    });
    assert.equal(materials.length,10,'hero, four options, four locations, form');
    assert.ok(materials.every(m=>m.match&&m.reflection&&m.rim),'One Person Office exact glass '+JSON.stringify(materials));
    assert.ok(materials.filter(m=>m.cls==='location-label').every(m=>m.radius===materials.find(x=>x.cls.includes('sol-glass')).radius),'location glass radius matches solution');
    const locPills=page.locator('#locations .location-label');
    assert.equal(await locPills.locator('.we-office-shine').count(),4);
    assert.ok(await locPills.evaluateAll(els=>els.every(e=>{const p=e.closest('.location-card').getBoundingClientRect(),r=e.getBoundingClientRect(),h=e.querySelector('h3'),a=e.querySelector('.round-arrow').getBoundingClientRect();return Math.abs(p.bottom-r.bottom-(innerWidth<=600?9:13))<=2&&h.getBoundingClientRect().right<=a.left+1&&h.scrollHeight<=h.clientHeight+1&&r.height<=100&&a.height===36;})),'compact bottom-aligned location labels');
    assert.equal(await page.locator('#options .sol-glass>.we-office-shine').count(),4);
    assert.equal(await locPills.first().locator('.round-arrow').evaluate(e=>getComputedStyle(e).borderRadius),'10px');
    assert.equal(await locPills.first().locator('.round-arrow').evaluate(e=>getComputedStyle(e).backgroundColor),'rgb(22, 22, 22)');
    if(!mobile){
      await page.emulateMedia({reducedMotion:'no-preference'});
      await locPills.first().hover();
      const shine=locPills.first().locator('.we-office-shine');
      assert.equal(await shine.evaluate(e=>getComputedStyle(e).animationName),'we-service-pill-shine');
      await page.mouse.move(0,0);
      await page.emulateMedia({reducedMotion:'reduce'});
    }

    assert.equal(await page.locator('#how-it-works .hs-cta-line').count(),0,'remove process CTA caption');
    assert.equal((await page.locator('#how-it-works .hs-cta a').innerText()).trim(),'Talk with us');
    assert.ok((await page.locator('#how-it-works .hs-cta a').getAttribute('href')).startsWith('tel:'),'preserve call action');
    for(const [id,label] of [['benefits-title','A workspace that works around you.'],['stepsTitle','Your office space, made simple.']]){
      const h=page.locator('#'+id);
      assert.equal((await h.textContent()).replace(/\s+/g,' ').trim(),label);
      if(!mobile){
        const m=await h.evaluate(el=>{const s=getComputedStyle(el),r=el.getBoundingClientRect(),range=document.createRange();range.selectNodeContents(el);const boxes=[...range.getClientRects()];return {height:r.height,line:parseFloat(s.lineHeight),fits:boxes.every(b=>b.left>=r.left-1&&b.right<=r.right+2),width:r.width}});
        assert.ok(m.height<=m.line+2&&m.fits,'single-line heading '+id+' '+JSON.stringify(m));
      }
    }
    const benefits=await page.locator('#benefits').evaluate(e=>({dash:getComputedStyle(e.querySelector('.eyebrow'),'::before').display,insets:[...e.querySelectorAll('.bn-row[data-side="left"] .bn-row-text')].map(t=>getComputedStyle(t).paddingLeft)}));
    assert.equal(benefits.dash,'none');if(!mobile)assert.deepEqual(benefits.insets,['22px','22px']);
    if(!mobile){
      const sticky=await page.locator('#why-us .glass-area').evaluate(e=>{const r=e.getBoundingClientRect(),g=e.closest('.why-layout').getBoundingClientRect();return {position:getComputedStyle(e).position,height:r.height,travel:g.height-r.height}});
      assert.equal(await page.locator('#why-us .glass-area').evaluate(e=>getComputedStyle(e).overflowY),'visible','no internal enquiry scrollbar');assert.equal(sticky.position,'sticky');assert.ok(sticky.travel>=8,'one-person form has sticky travel '+JSON.stringify(sticky));
      const compact=await panel.evaluate(e=>{const g=e.closest('.why-layout'),r=g.getBoundingClientRect(),l=g.querySelector('.why-left').getBoundingClientRect();return {top:r.top+scrollY,leftTop:l.top+scrollY,height:e.getBoundingClientRect().height,position:getComputedStyle(g.querySelector('.glass-area')).position,stickyTop:parseFloat(getComputedStyle(g.querySelector('.glass-area')).top),travel:g.getBoundingClientRect().height-g.querySelector('.glass-area').getBoundingClientRect().height};});
      assert.ok(Math.abs(compact.top-compact.leftTop)<=1,'left starts at grid top');
      assert.ok(compact.height<640,'compact form '+JSON.stringify(compact));
      await page.evaluate(y=>scrollTo({top:y,behavior:'instant'}),compact.top-compact.stickyTop+compact.travel/2);
      await page.waitForFunction(()=>{const e=document.querySelector('#why-us .glass-area');return Math.abs(e.getBoundingClientRect().top-parseFloat(getComputedStyle(e).top))<=2});
      await page.evaluate(()=>scrollTo({top:0,behavior:'instant'}));
      const names=await form.locator('input[autocomplete=given-name],input[autocomplete=family-name]').evaluateAll(els=>els.map(e=>e.getBoundingClientRect().toJSON()));
      assert.ok(Math.abs(names[0].top-names[1].top)<=1&&names[1].left>names[0].left,'two-column names');
    }
  }
  const submit=await form.locator('button[type=submit]').evaluate(el=>{const s=getComputedStyle(el);return {size:s.fontSize,weight:s.fontWeight,radius:s.borderRadius};});
  assert.deepEqual(submit,{size:'13px',weight:'600',radius:'13px'},route+': common CTA typography');
}

async function checkHomeHero(page,mobile){
  await page.evaluate(()=>{document.activeElement?.blur();scrollTo({top:0,behavior:'instant'});});
  const hero=page.locator('section.hero').first();
  assert.equal(await hero.locator('h1').innerText().then(t=>t.replace(/\s+/g,' ').trim()),'Office spaces, built for business.');
  assert.equal(await hero.locator('.hero-tag').count(),8);
  assert.equal(await hero.locator('.home-panorama').count(),0,'architectural panorama removed');
  assert.equal(await hero.locator('.cl-cap').textContent(),'Trusted by companies');
  assert.equal(await hero.locator('.cl-logo-cell').count(),12,'twelve static logos');
  assert.equal(await hero.locator('.cl-track,.cl-logo-strip').count(),0,'no scrolling strip');
  await page.waitForFunction(()=>Array.from(document.querySelectorAll('.cl-logo-cell img')).every(img=>img.complete&&img.naturalWidth===1440&&img.naturalHeight===60));
  assert.equal(new Set(await hero.locator('.cl-logo-cell img').evaluateAll(imgs=>imgs.map(i=>i.alt))).size,12);
  assert.ok(await hero.locator('.cl-logo-cell').evaluateAll(cells=>cells.every(c=>getComputedStyle(c).animationName==='none'&&c.getBoundingClientRect().width>0)));
  assert.equal(await hero.locator('.cl-logo-grid').evaluate(e=>getComputedStyle(e).gridTemplateColumns.split(' ').length),mobile?3:6);

  assert.equal(await hero.locator('.hero-amenity:visible').count(),8);
  assert.equal(await hero.locator('a.hero-amenity').count(),0,'amenities are informative, not fake links');
  assert.deepEqual(await hero.locator('.hero-amenity .hero-tag__label').allTextContents(),["Printer & scanner","Meeting & conference rooms","High-speed Wi-Fi","Power backup","Air conditioning & heating","Reception & waiting area","Unlimited tea & coffee","Parking facilities"]);
  const descriptions=await hero.locator('.hero-amenity .hero-tag__desc').allTextContents();
  assert.equal(descriptions[0],'Printing and scanning facilities for your office needs.');
  assert.equal(descriptions[4],'Comfortable offices with air conditioning and heating.');
  assert.equal(descriptions[7],'Most of our workspace locations provide parking.');
  assert.ok(descriptions.every(d=>d.length<=75),'concise amenity descriptions');
  const spacing=await hero.evaluate(e=>{const c=e.querySelector('.cl').getBoundingClientRect();return [...e.querySelectorAll('.hero-amenity')].every(p=>{const r=p.getBoundingClientRect();return r.left>=0&&r.right<=innerWidth+1&&r.bottom<=c.top+1})});
  assert.ok(spacing,'all amenity pills fit above the clientele rail');
  if(mobile){
    const original=page.viewportSize();
    await page.emulateMedia({reducedMotion:'reduce'});
    for(const width of [320,390,430]){
      await page.setViewportSize({width,height:original.height});
      await page.evaluate(()=>document.fonts.ready);
      const layout=await hero.locator('.hero-amenity').evaluateAll(items=>items.map(e=>{
        const card=e.querySelector('.hero-tag__card'),r=card.getBoundingClientRect(),label=e.querySelector('.hero-tag__short-label');
        return {left:r.left,right:r.right,top:r.top,bottom:r.bottom,width:r.width,height:r.height,within:card.scrollWidth<=card.clientWidth+2,clip:label.scrollWidth>label.clientWidth+2,labelHeight:label.clientHeight,lineHeight:parseFloat(getComputedStyle(label).lineHeight)};
      }));
      assert.equal(layout.length,8);
      assert.ok(layout.every(r=>r.left>=-1&&r.right<=width+1&&r.height>=43&&r.within&&!r.clip&&r.labelHeight<=r.lineHeight+2),'phone pills fit with single-line labels '+width+' '+JSON.stringify(layout));
      assert.ok(new Set(layout.map(r=>Math.round(r.width/5))).size>=4,'varied intrinsic widths');
      assert.ok(new Set(layout.map(r=>Math.round(r.left/5))).size>=4,'distributed horizontal positions');
      for(let i=0;i<layout.length;i++)for(let j=i+1;j<layout.length;j++){
        const a=layout[i],b=layout[j];assert.ok(a.right<=b.left+1||b.right<=a.left+1||a.bottom<=b.top+1||b.bottom<=a.top+1,'no pill overlap at '+width);
      }
    }
    await page.setViewportSize(original);
    await page.emulateMedia({reducedMotion:'no-preference'});
    const motion=await hero.locator('.hero-amenity').evaluateAll(items=>items.map(e=>{
      const a=e.getAnimations().find(a=>a.animationName?.startsWith('wePhoneDrift'));
      if(!a)return null;
      const d=a.effect.getTiming().duration,prior=a.currentTime;a.pause();
      a.currentTime=0;const start=getComputedStyle(e).transform;
      a.currentTime=d/2;const middle=getComputedStyle(e).transform;
      a.currentTime=prior;a.play();
      return {name:a.animationName,changed:start!==middle};
    }));
    assert.ok(motion.every(m=>m&&m.changed),'every phone amenity has real floating movement');
    assert.ok(new Set(motion.map(m=>m.name)).size>=2,'independent floating directions');
  }
  assert.equal(await hero.locator('button.hero-amenity[aria-expanded=false]').count(),8);
  // The ambient floating animation intentionally never settles. Use the real
  // reduced-motion preference for deterministic pointer/keyboard interaction tests,
  // after separately checking the normal marquee animation above.
  await page.emulateMedia({reducedMotion:'reduce'});
  await page.waitForFunction(()=>[...document.querySelectorAll('.hero-amenity')].every(el=>getComputedStyle(el).animationName==='none'));
  const tag=hero.locator('button.hero-amenity').first();
  if(mobile){
    await tag.tap();
  }else{
    await tag.hover();
  }
  await page.waitForFunction(el=>el.getAttribute('aria-expanded')==='true'&&getComputedStyle(el.querySelector('.hero-tag__desc')).opacity==='1',await tag.elementHandle()).catch(async error=>{throw new Error('Amenity expansion '+(mobile?'touch':'mouse')+' failed: '+JSON.stringify(await tag.evaluate(el=>({expanded:el.getAttribute('aria-expanded'),opacity:getComputedStyle(el.querySelector('.hero-tag__desc')).opacity,rect:el.getBoundingClientRect().toJSON(),scrollY:window.scrollY,focus:document.activeElement===el})))+'; '+error.message);});
  assert.ok(await tag.locator('.hero-tag__desc').isVisible(),'amenity detail unfolds');
  if(mobile){await tag.tap();}else{await page.mouse.move(0,0);}
  await page.waitForFunction(el=>el.getAttribute('aria-expanded')==='false',await tag.elementHandle());
  if(!mobile){
    await page.keyboard.press('Tab');
    await tag.focus();
    await page.waitForFunction(el=>el.getAttribute('aria-expanded')==='true',await tag.elementHandle());
    await page.keyboard.press('Escape');
    assert.equal(await tag.getAttribute('aria-expanded'),'false');
    await tag.blur();
  }
  await page.emulateMedia({reducedMotion:'no-preference'});


}
async function checkHomePhotoSolutions(page,mobile){
  const section=page.locator('#why.home-photo-solutions');
  const groupTileCounts=[4,4,4,4,4,4];
  const totalTiles=groupTileCounts.reduce((a,b)=>a+b,0);
  assert.equal(await section.locator('.home-solution-group').count(),groupTileCounts.length,'every nav category has its own homepage tile group');
  assert.equal(await section.locator('.home-solution-tile').count(),totalTiles,'every named solution has its own homepage tile');
  assert.equal(await section.locator('.home-solution-tile img').count(),0);
  assert.equal(await section.locator('.home-solution-icon').count(),0,'text-only homepage solution cards');
  assert.equal(await section.locator('.home-solution-arrow').count(),totalTiles);
  const categoryLinks=section.locator('.home-solution-category-link');
  assert.equal(await categoryLinks.count(),groupTileCounts.length);
  assert.deepEqual(await categoryLinks.evaluateAll(links=>links.map(a=>a.getAttribute('href'))),[
    '/managed-office/south-bangalore/','/solutions/#coworking-spaces','/solutions/#meeting-events',
    '/solutions/#additional-solutions','/solutions/#flexible-offices','/solutions/#managed-enterprise'
  ]);
  assert.ok(await categoryLinks.evaluateAll(links=>links.every(a=>a.getBoundingClientRect().bottom<=a.closest('.home-solution-group').querySelector('.home-solution-tiles').getBoundingClientRect().top+1&&a.querySelector('svg')&&getComputedStyle(a).color==='rgb(255, 255, 255)')),'visible category destinations above product cards');
  assert.ok(await categoryLinks.evaluateAll(links=>links.every(a=>a.querySelector('svg path')?.getAttribute('d')==='m9 5 7 7-7 7')),'original right-chevron category arrows are restored');
  assert.deepEqual(await section.locator('.home-solution-group > h3').allTextContents(),[
    "Managed Office Solutions","Coworking Solutions","Meeting & Event Spaces",
    "Virtual Office Solutions","On Demand Workspace Access","Enterprises & GCC Solutions"
  ]);
  const groups=await section.locator('.home-solution-group').all();
  for(let i=0;i<groups.length;i++)assert.equal(await groups[i].locator('.home-solution-tile').count(),groupTileCounts[i]);
  // Historical layout: each of six categories is a compact 2x2 matrix.
  const geometry=await section.locator('.home-solution-group').evaluateAll(groups=>groups.map(g=>({
    tiles:[...g.querySelectorAll('.home-solution-tile')].map(t=>({
      height:t.getBoundingClientRect().height,
      width:t.getBoundingClientRect().width
    })),
    columns:getComputedStyle(g.querySelector('.home-solution-tiles')).gridTemplateColumns.split(' ').length
  })));
  assert.ok(geometry.every(g=>g.tiles.length===4&&g.columns===2&&g.tiles.every(t=>t.height>=110&&t.height<=220&&t.width>70)),
    'all six categories are four equally-sized visible cards '+JSON.stringify(geometry));
  assert.equal(await section.locator('.home-solution-tile[href="/enquiry/"]').count(),10,
    'enquiry-only options use a live enquiry route, not a missing product route');
  const styles=await section.evaluate(e=>({columns:getComputedStyle(e.querySelector('.home-solutions-groups')).gridTemplateColumns.split(' ').length,links:[...e.querySelectorAll('.home-solution-tile')].every(a=>a.getAttribute('href').startsWith('/')),glass:getComputedStyle(e.querySelector('.home-solution-tile')).backdropFilter,overflow:e.scrollWidth>e.clientWidth+2}));
  assert.equal(styles.columns,mobile?1:2);assert.ok(styles.links&&styles.glass.includes('blur(')&&!styles.overflow);
  assert.equal(await section.locator('.home-solution-tile:visible').count(),totalTiles,'every solution tile stays visible without filters or carousels');
  assert.ok(await section.locator('.home-solution-group').evaluateAll(groups=>groups.every(g=>getComputedStyle(g).backgroundColor==='rgb(237, 32, 36)')),'solid red category cards');
  assert.ok(await section.locator('.home-solution-tile').evaluateAll(tiles=>tiles.every(t=>getComputedStyle(t).backgroundColor==='rgb(255, 255, 255)'&&getComputedStyle(t).backgroundImage==='none')),'individual tiles remain white');
  assert.ok(await section.locator('.home-solution-tile').evaluateAll(tiles=>tiles.every(t=>getComputedStyle(t).animationName==='none')),'static solution cards');
}
async function checkHomeFit(page,mobile){
  const brochure=page.locator('#find-fit.we-brochure-section');
  assert.equal(await brochure.count(),1,'homepage brochure replaces calculator');
  assert.equal(await page.locator('#find-fit .qb,#mform').count(),0,'calculator and its modal removed');
  const link=brochure.locator('#weBrochureOpen');
  assert.equal(await link.innerText(),'Download brochure');
  const href=await page.locator('#weBrochureTemplate').evaluate(t=>t.content.querySelector('a[download]').getAttribute('href'));
  assert.equal(href,'/assets/files/workspace-by-emlen-brochure.pdf');
  const pdf=await page.request.get(new URL(href,page.url()).href);
  assert.ok(pdf.ok(),'brochure download serves successfully');
  assert.equal((await pdf.body()).subarray(0,5).toString(),'%PDF-','real PDF document');
  assert.equal(await brochure.locator('img,.we-brochure-art,.we-brochure-back').count(),0,'no decorative brochure illustration');
  assert.equal(await brochure.locator('.we-brochure-copy small').count(),0,'no PDF label below CTA');
  assert.equal(await brochure.locator('.we-brochure-wrap').evaluate(e=>getComputedStyle(e,'::before').display),'none');
  const geometry=await brochure.evaluate(e=>{const w=e.querySelector('.we-brochure-wrap').getBoundingClientRect(),a=e.querySelector('.we-brochure-copy').getBoundingClientRect(),b=e.querySelector('.we-brochure-action').getBoundingClientRect();return {side:a.right<=b.left+1,stack:a.bottom<=b.top+1,fit:w.left>=-1&&w.right<=innerWidth+1&&e.querySelector('.we-brochure-wrap').scrollWidth<=e.querySelector('.we-brochure-wrap').clientWidth+1,height:w.height,stacked:innerWidth<=900}});
  assert.ok(geometry.fit&&(geometry.stacked?geometry.stack:geometry.side),'responsive brochure layout '+JSON.stringify(geometry));
  assert.deepEqual(await brochure.locator('.we-brochure-benefits li').allTextContents(),["Avoid unexpected deposits and setup costs","Plan your move-in and save setup time","Understand what your monthly rent includes","Choose flexible terms that suit your team"]);
  assert.ok(geometry.height<=(geometry.stacked?580:340),'compact benefit-led brochure banner '+JSON.stringify(geometry));
  assert.equal(await brochure.locator('h2').innerText(),'Before signing up for an office, check these first.');
  assert.equal(await brochure.locator('.we-brochure-kicker,.we-brochure-action-kicker,.we-brochure-copy p,.we-brochure-action p').count(),0,'remove redundant guide labels and paragraphs');
  assert.equal(await brochure.locator('.we-brochure-copy .we-brochure-benefits').count(),0,'checklist moved out of headline column');
  assert.equal(await brochure.locator('.we-brochure-copy #weBrochureOpen').count(),1,'CTA in headline column');
  assert.equal(await brochure.locator('.we-brochure-action .we-brochure-benefits').count(),1);
  assert.equal(await brochure.locator('.we-brochure-wrap').evaluate(e=>getComputedStyle(e).backgroundColor),'rgb(255, 255, 255)');
  assert.equal(await brochure.locator('.we-brochure-action').evaluate(e=>getComputedStyle(e).backgroundColor),'rgb(255, 255, 255)');
  await link.focus();
  assert.ok(await link.evaluate(e=>getComputedStyle(e).outlineStyle!=='none'),'keyboard-visible download action');
  await link.click();
  const modal=page.locator('#weBrochureDialog');
  await modal.waitFor({state:'visible'});
  await page.waitForFunction(()=>{const d=document.getElementById('weBrochureDialog');return d&&d.classList.contains('is-visible');});
  const fit=await modal.evaluate(d=>({scroll:d.scrollHeight,client:d.clientHeight,submit:d.querySelector('button[type=submit]').getBoundingClientRect().bottom,bottom:d.getBoundingClientRect().bottom}));
  assert.ok(fit.scroll<=fit.client+1&&fit.submit<=fit.bottom+1,'complete brochure form fits without scrolling '+JSON.stringify(fit));
  assert.deepEqual(await modal.locator('form .we-field :is(input,select,textarea)').evaluateAll(els=>els.map(e=>[e.name,e.required])),[['name',true],['phone',true],['email',true]]);
  assert.equal(await modal.locator('input[type=email]').evaluate(e=>e.checkValidity()),false);
  await modal.locator('.we-brochure-close').click();
  await modal.waitFor({state:'detached'});
  assert.ok(await link.evaluate(e=>document.activeElement===e));
  await link.click();await modal.waitFor({state:'visible'});await page.keyboard.press('Escape');await modal.waitFor({state:'detached'});
  await link.evaluate(e=>e.blur());
  await brochure.screenshot({path:path.join(SHOTS,'workspace-guide-'+(mobile?'mobile':'desktop')+'.png'),animations:'disabled'});
}
 
async function checkHomeDiscovery(page,mobile){
  const section=page.locator('#locations.lc');
  const rail=section.locator('#lcTr');
  assert.equal(await section.locator('.we-country-links').count(),0,'no country shortcut tags on homepage');
  assert.equal(await rail.locator('.lk').count(),5,'four existing cards and Birmingham');
  assert.equal(await section.locator('.lk-e').count(),0,'no CTA eyebrow');
  assert.equal(await page.locator('#stories .tm-hd .bar').count(),0,'remove yellow testimonial marker');
  assert.equal(await section.locator('.lc-hd p').innerText(),'Explore our flexible workspace locations and find the right space for your business.');
  assert.deepEqual(await rail.locator('.lk-a').allTextContents(),['Jayanagar 3rd Block, Bangalore','JP Nagar, Bangalore','Bannerghatta Road, Bangalore','Arekere, Bangalore','Birmingham, United Kingdom']);
  assert.equal(await rail.locator('#location-birmingham .lc-photo-placeholder').count(),1,'no invented property photography');

  assert.deepEqual(await rail.locator('.lk h3').allTextContents(),['WE 1001','WE 1002','WE 1003','WE 1004','WE - 1111']);
  assert.deepEqual(await rail.locator('.lk-c').allTextContents(),Array(5).fill('Explore this workspace'));
  assert.equal(await rail.locator('a.lk-c[href="/workspaces/"]').count(),1,'Jayanagar retains original property page');
  assert.equal(await rail.locator('a.lk-c[href^="/properties/"]').count(),4,'four other properties have distinct destinations');
  const layout=await section.evaluate(e=>{const h=e.querySelector('.lc-hd').getBoundingClientRect(),r=e.querySelector('.lc-rail').getBoundingClientRect(),card=e.querySelector('.lk'),pic=card.querySelector('img').getBoundingClientRect(),copy=card.querySelector('.lk-g').getBoundingClientRect();return {left:h.right<=r.left+1,above:h.bottom<=r.top+1,stack:pic.bottom<=copy.top+1,glass:getComputedStyle(card.querySelector('.lk-g')).backdropFilter}});
  assert.ok(mobile?layout.above:layout.left,'responsive split layout');
  assert.ok(layout.stack&&layout.glass==='none','image above clean text content');
  await section.scrollIntoViewIfNeeded();
  await page.waitForFunction(()=>!document.getElementById('lcNext').disabled);
  await section.locator('#lcNext').click();
  await page.waitForFunction(()=>document.getElementById('lcTr').scrollLeft>20);
  assert.deepEqual(await section.locator('#lcLocation option').allTextContents(),['All locations','Jayanagar, Bangalore','JP Nagar, Bangalore','Bannerghatta Road, Bangalore','Arekere, Bangalore','Birmingham, United Kingdom']);
  await section.locator('#lcLocation').selectOption('location-birmingham');
  await page.waitForFunction(()=>document.getElementById('lcNext').disabled);
  await section.locator('#lcLocation').selectOption('');
  await page.waitForFunction(()=>document.getElementById('lcPrev').disabled);
  assert.ok(await rail.locator('a.lk-c').evaluateAll(links=>new Set(links.map(a=>a.getAttribute('href'))).size===5));
  await page.evaluate(()=>scrollTo({top:0,behavior:'instant'}));
}

(async () => {
  const browser = await chromium.launch({ executablePath: process.env.EMLEN_CHROMIUM_PATH || undefined, headless: true });
  try {
    for (let i = 0; i < routes.length; i++) {
      const route = routes[i];
      const desktop = await browser.newPage({ viewport: { width: 1440, height: 900 } });
      await desktop.goto(BASE + route, { waitUntil: 'domcontentloaded', timeout: 45000 });
      await desktop.locator('.em-nav').waitFor({ timeout: 15000 });
      await checkPageBackground(desktop,route);
      await checkTypography(desktop,route,false);
      if(route==='/managed-office/one-person-office/'){
        const title=desktop.locator('#heroTitle');
        assert.equal(await title.innerText(),'One Person Office');
        assert.equal(await title.locator('span.red').innerText(),'One Person');
        assert.equal(await title.locator('span.red').evaluate(e=>getComputedStyle(e).color),'rgb(237, 32, 36)');
      }
      await checkTypographyCoverage(desktop,route,false);
      await checkSharedForm(desktop,route,false);
      await checkButtons(desktop,route,false);
      await checkCardFamilies(desktop,route,false);
      await checkSectionPanels(desktop,route,false);
      await checkFaqIndicators(desktop,route);
      await checkFinalConsistency(desktop,route,false);
      if(route==='/'){await checkHomeHero(desktop,false);await checkHomePhotoSolutions(desktop,false);await checkHomeFit(desktop,false);await checkHomeDiscovery(desktop,false);}
      const state = await desktop.evaluate(() => {
        const nav = document.querySelector('.em-nav');
        const box = nav.getBoundingClientRect();
        const old = document.querySelector('.em-nav-replaced');
        return {
          routes: [...nav.querySelectorAll('.em-nav__trigger')].map(a => a.textContent.trim()),
          selected: [...nav.querySelectorAll('.em-nav__links [aria-current="page"]')].map(a => a.getAttribute('href')),
          originalHidden: !!old && old.hasAttribute('inert') && old.getAttribute('aria-hidden') === 'true',
          withinViewport: box.left >= 0 && box.right <= window.innerWidth + 2,
          callHref: nav.querySelector('.em-nav__call')?.getAttribute('href'),
          callText: nav.querySelector('.em-nav__call')?.textContent.trim(),
          enquireHref: nav.querySelector('.em-nav__cta')?.getAttribute('href'),
          oldSectionsRemoved: !nav.querySelector('.em-nav__sections'),
          glassBackdrop: getComputedStyle(nav).backdropFilter || getComputedStyle(nav).webkitBackdropFilter,
          translucentSurface: getComputedStyle(nav).backgroundImage,
          navFont: getComputedStyle(nav.querySelector('.em-nav__link')).fontFamily
        };
      });
      assert.deepEqual(state.routes, ['Locations','Workspace solutions'], route + ': two mega menu triggers');
      assert.ok(state.originalHidden, route + ': inaccessible duplicate header');
      assert.ok(state.withinViewport, route + ': header fits viewport');
      assert.ok(await desktop.locator('.em-nav').evaluate(e=>{const n=e.getBoundingClientRect(),m=e.querySelector('.em-nav__links').getBoundingClientRect();return Math.abs((n.left+n.width/2)-(m.left+m.width/2))<=2}),route+': navigation group is centred');
      assert.equal(state.callHref, 'https://hub.workspacebyemlen.com/book', route + ': day pass Hub booking URL');
      assert.equal(state.callText, 'Book Day Pass', route + ': Day Pass visible');
      assert.equal(state.enquireHref, '/locations/', route + ': Find Office opens locations');
      assert.equal(await desktop.locator('.em-nav__cta').innerText(),'Find Office');
      assert.ok(await desktop.locator('.em-nav__call').isEnabled());
      assert.deepEqual(await desktop.locator('.em-nav__call').evaluate(e=>{const s=getComputedStyle(e);return [s.borderTopColor,s.color,s.borderTopWidth]}),['rgb(237, 32, 36)','rgb(237, 32, 36)','1px'],'Login retains red outline');
      await desktop.locator('.em-nav__cta').focus();
      assert.equal(await desktop.locator('.em-nav__cta').evaluate(e=>getComputedStyle(e).backgroundColor),'rgb(237, 32, 36)','Find Office remains red on focus');
      await desktop.locator('.em-nav__cta').blur();
      const findOffice=desktop.locator('.em-nav__cta'), login=desktop.locator('.em-nav__call');
      await findOffice.hover();
      await desktop.waitForFunction(()=>{const s=getComputedStyle(document.querySelector('.em-nav__cta'));return s.backgroundSize==='100% 100%'&&s.color==='rgb(237, 32, 36)'});
      await login.hover();
      await desktop.waitForFunction(()=>{const s=getComputedStyle(document.querySelector('.em-nav__cta'));return s.backgroundSize==='0% 100%'&&s.color==='rgb(255, 255, 255)'});
      assert.ok(await login.evaluate(e=>{const s=getComputedStyle(e);return e.getBoundingClientRect().width>=111&&parseFloat(s.paddingLeft)>=24&&s.borderTopColor==='rgb(237, 32, 36)'}),'Login has adequate padding and red outline');
      assert.ok(await login.evaluate(e=>Math.abs(e.getBoundingClientRect().height-document.querySelector('.em-nav__cta').getBoundingClientRect().height)<1),'header CTAs equal height');
      assert.ok(await findOffice.evaluate(e=>{const s=getComputedStyle(e);return e.getBoundingClientRect().width>=145&&parseFloat(s.paddingLeft)>=24}),'primary CTA comfortable width and padding');
      await desktop.mouse.move(0,0);

      assert.ok(state.oldSectionsRemoved, route + ': obsolete On this page dropdown removed');
      assert.ok(state.glassBackdrop.includes('blur('), route + ': liquid glass blur enabled');
      assert.ok(state.translucentSurface.includes('linear-gradient('), route + ': translucent glass surface');
      assert.ok(state.navFont.includes('Poppins'), route + ': original navigation typography');
      const artwork=desktop.locator('.em-nav__brand img');
      assert.equal(await artwork.getAttribute('src'),'/assets/img/workspace-by-emlen-d50fe795.png');
      await artwork.evaluate(img=>img.decode());
      for(const width of [1440,1264,1181]){
        await desktop.setViewportSize({width,height:900});
        await desktop.evaluate(()=>document.fonts.ready);
        const metrics=await desktop.locator('.em-nav').evaluate(nav=>{
          const links=[...nav.querySelectorAll('.em-nav__link')],brand=nav.querySelector('.em-nav__brand').getBoundingClientRect(),actions=nav.querySelector('.em-nav__actions').getBoundingClientRect();
          return {types:links.map(a=>{const s=getComputedStyle(a);return [s.fontSize,s.fontWeight]}),fit:links[0].getBoundingClientRect().left>=brand.right-1&&links.at(-1).getBoundingClientRect().right<=actions.left+1};
        });
        assert.deepEqual(metrics.types,Array(2).fill(['14px','500']),route+': navigation font '+width);
        assert.ok(metrics.fit,route+': navigation labels fit '+width);
        const ctaSizes=await desktop.locator('.em-nav__actions').evaluate(e=>({primary:e.querySelector('.em-nav__cta').getBoundingClientRect().width,secondary:e.querySelector('.em-nav__call').getBoundingClientRect().width, gap:parseFloat(getComputedStyle(e).gap)}));
        assert.ok(ctaSizes.primary>=(width<=1280?135:145)&&ctaSizes.secondary>=(width<=1280?103:111)&&ctaSizes.gap>=10,route+': comfortable CTA widths '+width);
      }
      await desktop.setViewportSize({width:1440,height:900});

      for(const label of ['locations','solutions']){
        const trigger=desktop.locator('.em-nav__trigger[data-mega="'+label+'"]');
        await trigger.hover();
        const mega=desktop.locator('#em-mega-'+label);
        assert.ok(await mega.isVisible(),route+': '+label+' mega panel visible');
        assert.ok(await mega.locator('a').count()>=3,route+': populated links');
        assert.ok(await mega.locator('.em-mega__intro').isVisible(), 'four-column introduction visible');
        assert.equal(await mega.locator('.em-mega__title svg').count(),0,'no heading arrow or artwork');
        const titleStyle=await mega.locator('.em-mega__title').evaluate(el=>{const s=getComputedStyle(el);return {size:s.fontSize,weight:s.fontWeight,family:s.fontFamily}});
        assert.equal(titleStyle.size,'14px','mega heading matches navbar size');
        assert.equal(titleStyle.weight,'500','mega heading matches navbar weight');
        assert.ok(titleStyle.family.includes('Poppins'),'mega heading uses navbar face');
        assert.equal(await mega.locator('.em-mega__magnet').count(),1);
        assert.equal(await mega.locator('.em-mega__thought').count(),1,'second lead magnet');
        assert.equal(await mega.locator('.em-mega__thought-kicker').count(),0,'no featured property label');
        assert.equal(await mega.locator('.em-mega__thought-link').getAttribute('href'),'/workspaces/');
        assert.equal(await mega.locator('.em-mega__thought-title').innerText(),'Jayanagar');
        assert.ok(await mega.locator('.em-mega__thought').evaluate(e=>{const s=getComputedStyle(e);return s.backgroundImage.includes('jayanagar-workspace-8305969a.jpg')&&s.backgroundImage.includes('rgba(255, 255, 255, 0.1)')&&s.backgroundImage.includes('55%')&&s.backdropFilter.includes('blur(')}),'light glass spotlight');
        assert.equal(await mega.locator('.em-mega__thought-link').evaluate(e=>getComputedStyle(e).backgroundColor),'rgb(22, 22, 22)','both lead magnets use black CTA');
        assert.equal(await mega.locator('.em-mega__all-products').innerText(),label==='locations'?'Explore all locations':label==='solutions'?'Explore all solutions':'Explore solutions');
        assert.ok(await mega.locator('.em-mega__item svg path').evaluateAll(paths=>paths.every(p=>p.getAttribute('d')==='M4 12h15m-6-6 6 6-6 6')),'page links use a directional arrow');
        assert.ok(await mega.locator('.em-mega__magnets').evaluate(e=>{const [a,b]=[...e.children].map(c=>c.getBoundingClientRect());return a.right<=b.left+1&&Math.abs(a.top-b.top)<2&&a.height>=189&&b.height>=189&&a.height<220&&b.height<220&&Math.abs(a.height-b.height)<2&&Math.abs(a.width-b.width)<2}),'two equal-sized side-by-side cards');

        const groupStyle=await mega.locator('.em-mega__label').first().evaluate(el=>{const s=getComputedStyle(el);return {size:s.fontSize,weight:s.fontWeight,family:s.fontFamily}});
        assert.deepEqual(titleStyle,groupStyle,'all heading typography matches');
        assert.equal(await mega.locator('.em-mega__offer-top svg').count(),0,'no tag icon');
        assert.equal(await mega.locator('.em-mega__offer-top').innerText(),'Save up to');
        assert.match(await mega.locator('.em-mega__discount').innerText(),/30%\s*OFF/);
        assert.equal(await mega.locator('.em-mega__copy').innerText(),'on your next workspace.');
        assert.equal(await mega.locator('.em-mega__talk').evaluate(el=>getComputedStyle(el).backgroundColor),'rgb(22, 22, 22)','all offers use black CTA');
        assert.equal(await mega.locator('.em-mega__ticket,.em-mega__perforation,.em-mega__note').count(),0,'single promotional card without inner wrapper, dashed line or note');
        assert.equal(await mega.locator('.em-mega__magnet').evaluate(el=>getComputedStyle(el).alignSelf),'start','lead magnet aligned to top');
        assert.ok(await mega.locator('.em-mega__magnet').evaluate(el=>getComputedStyle(el).backdropFilter.includes('blur(')),'frosted yellow surface');
        assert.ok(!(await mega.locator('.em-mega__magnet').innerText()).includes('Selected plans'));

        assert.equal(await mega.locator('.mega-foot,.em-mega__foot,.location-art').count(),0);
        const panelStyle=await mega.locator('.em-mega__magnet').evaluate(el=>getComputedStyle(el).backgroundImage);
        assert.ok(panelStyle.includes('gradient')&&!panelStyle.includes('237, 32, 36')&&!panelStyle.includes('247, 176, 172'));
        assert.equal(await mega.locator('.em-mega__talk').getAttribute('href'),'/enquiry/');
        if(label==='solutions'){
          assert.equal(await mega.locator('.em-mega__all-products').getAttribute('href'),'/solutions/');
          assert.equal(await mega.locator('.em-mega__category').count(),6,'every nav category is a push-live target, not just Managed Office');
          assert.equal(await mega.locator('.em-mega__category small').count(),0,'no category subheadings');
          assert.deepEqual(await mega.locator('.em-mega__category .em-mega__label').allTextContents(),["Managed Office Solutions","Coworking Solutions","Meeting & Event Spaces","Virtual Office Solutions","On Demand Workspace Access","Enterprises & GCC Solutions"]);
          const managedCategory = mega.locator('[data-solution-group="managed-office"]');
          assert.equal(await managedCategory.getAttribute('href'), '/categories/managed-office/',
            'Managed Office category label links to its own category landing page');
          assert.equal((await desktop.request.get(BASE + '/categories/managed-office/')).status(), 200,
            'Managed Office category page is generated and reachable');
          await managedCategory.hover();
          assert.equal(await mega.locator('.em-mega__products:visible .em-mega__item').count(),5,'five managed-office detail links are visible; category page lives on the left');
          assert.ok(await mega.locator('.em-mega__products:visible a[href="/managed-office/one-person-office/"]').isVisible());
          // Every category and named sub-solution must lead to its actual
          // compiled standalone landing page, including aliases such as
          // Conference Rooms -> Meeting Rooms and Business Address -> VO.
          const definitions=JSON.parse(fs.readFileSync(path.join(__dirname,'../source/database/navigation.json'),'utf8')).nav_category_groups;
          const products=JSON.parse(fs.readFileSync(path.join(__dirname,'../source/database/solutions.json'),'utf8'))
            .flatMap(group=>group.products);
          const byName=new Map(products.map(product=>[product.name,product.href]));
          const checked=new Set();
          for(const [groupId,title,entries] of definitions){
            const control=mega.locator('[data-solution-group="'+groupId+'"]');
            await control.hover();
            const visible=mega.locator('#em-sol-'+groupId+' a.em-mega__item');
            const expectedEntries=groupId==='managed-office'?entries.filter(e=>e[1]!=='Managed Offices'):entries;
            assert.deepEqual(await visible.locator('strong').allTextContents(),expectedEntries.map(e=>e[0]),title+': every named detail sub-solution is visible');
            const hrefs=await visible.evaluateAll(nodes=>nodes.map(node=>node.getAttribute('href')));
            assert.deepEqual(hrefs,expectedEntries.map(e=>byName.get(e[1])),title+': every sub-solution points to its canonical page');
            for(const href of hrefs){
              if(checked.has(href))continue;
              checked.add(href);
              const response=await desktop.request.get(BASE+href);
              assert.equal(response.status(),200,href+': linked solution route must exist');
            }
          }
          assert.equal(checked.size,15,'six nav categories cover all canonical product destinations');
          await mega.locator('[data-solution-group="managed-office"]').hover();
          assert.ok(await mega.evaluate(e=>e.scrollHeight<=e.clientHeight+2),'compact menu does not require vertical scrolling');
        }
        if(label==='locations'){
          assert.deepEqual(await mega.locator('.em-mega__label').allTextContents(),['India','United Kingdom']);
          assert.equal(await mega.locator('.em-mega__country-link').count(),0);
          await mega.locator('[data-solution-group="india-locations"]').hover();
          assert.deepEqual(await mega.locator('.em-mega__products:visible .em-mega__item strong').allTextContents(),['Bangalore']);
          assert.equal(await mega.locator('.em-mega__all-products').getAttribute('href'),'/locations/');
          assert.equal(await mega.locator('[data-solution-group="india-locations"]').getAttribute('href'),'/locations/india/');
          await mega.locator('[data-solution-group="uk-locations"]').hover();
          assert.equal(await mega.locator('[data-solution-group="uk-locations"]').getAttribute('href'),'/locations/united-kingdom/');
          assert.deepEqual(await mega.locator('.em-mega__products:visible .em-mega__item strong').allTextContents(),['Birmingham']);
          assert.equal(await mega.locator('.em-mega__products:visible .em-mega__item').getAttribute('href'),'/locations/?location=birmingham');
          assert.match(await mega.locator('.em-mega__discount').innerText(),/30%/);
        }
        await desktop.keyboard.press('Escape');
        assert.equal(await mega.isVisible(),false,route+': Escape closes panel');
      }
      assert.equal(await desktop.locator('.em-nav__call').getAttribute('href'),'https://hub.workspacebyemlen.com/book');
      assert.equal(await desktop.locator('.em-nav__call').getAttribute('target'),'_blank');
      assert.equal(await desktop.locator('.em-nav__call').getAttribute('rel'),'noopener noreferrer');
      assert.equal(await desktop.locator('#em-mega-locations .em-mega__country-link').count(),0);
      await desktop.mouse.move(2,130);
      assert.equal(await desktop.locator('footer a[href="/legal/"]').count(),1);
      if(route==='/'){
        const legal=await browser.newPage({viewport:{width:1440,height:900},reducedMotion:'reduce'});
        try{
          await legal.goto(new URL('/legal/',desktop.url()).href,{waitUntil:'domcontentloaded'});
          const expected=["privacy-policy","terms-of-use","payment-policy","house-rules","meeting-policy","internet-access-tos"];
          assert.equal(await legal.locator('.legal-directory a').count(),expected.length);
          assert.equal(await legal.locator('.we-legal-tile-icon').count(),expected.length);
          assert.equal(await legal.locator('.we-legal-tile-copy>span').count(),expected.length);
          assert.equal(await legal.locator('.legal-directory a[href="/legal/equal-opportunity-statement/"]').count(),0);
          assert.equal(await legal.locator('.legal-directory details').count(),0,'no accordion in legal directory');
          for(const slug of expected){
            assert.equal(await legal.locator('.legal-directory a[href="/legal/'+slug+'/"]').count(),1);
          }
          await legal.locator('.legal-directory a[href="/legal/privacy-policy/"]').click();
          await legal.waitForURL('**/legal/privacy-policy/');
          assert.equal(await legal.locator('.legal-article .we-policy-section').count(),18,'all original numbered clauses');
          assert.ok(await legal.locator('.we-policy-preamble > p').first().isVisible(),'original introduction visible without expanding');
          assert.equal(await legal.locator('.we-policy-preamble details').count(),0);
          assert.match(await legal.locator('.legal-article').textContent(),/20\/09\/2024/);
          assert.equal(await legal.locator('.legal-article details').count(),18,'only policy headings are expandable');
          await legal.locator('.legal-article details summary').first().click();
          assert.ok(await legal.locator('.legal-article details').first().evaluate(e=>e.open));
          await legal.locator('.legal-back').click();
          await legal.waitForURL('**/legal/');
          for(const slug of expected.slice(1)){
            await legal.locator('.legal-directory a[href="/legal/'+slug+'/"]').click();
            await legal.waitForURL('**/legal/'+slug+'/');
            if(slug==='equal-opportunity-statement'){
              assert.equal(await legal.locator('.legal-article .legal-source-link').count(),1);
            }else{
              assert.equal(await legal.locator('.legal-article .legal-source-link').count(),0);
              assert.ok((await legal.locator('.legal-article').textContent()).length>1000,slug+' has full supplied content');
              const expectedCounts={"terms-of-use":[7,0],"payment-policy":[8,18],"house-rules":[2,49],"meeting-policy":[1,16],"internet-access-tos":[5,16]};
              const [heads,items]=expectedCounts[slug];
              assert.equal(await legal.locator('.legal-article .we-policy-section').count(),heads,slug+' heading count');
              assert.equal(await legal.locator('.legal-article li').count(),items,slug+' bullet count');
            }
            await legal.locator('.legal-back').click();
            await legal.waitForURL('**/legal/');
          }
          await legal.goto(new URL('/legal/equal-opportunity-statement/',desktop.url()).href,{waitUntil:'domcontentloaded'});
          assert.equal(await legal.locator('.legal-article .legal-source-link').count(),1,'direct policy route retained');
          // Verify the shared header actually renders on every legal route, not just the directory.
          for(const size of [{width:1440,height:900},{width:390,height:844}]){
            await legal.setViewportSize(size);
            for(const slug of ['',...expected,'equal-opportunity-statement']){
              await legal.goto(new URL('/legal/'+(slug?slug+'/':''),desktop.url()).href,{waitUntil:'domcontentloaded'});
              const header=legal.locator('#we-global-nav');
              await header.waitFor({state:'visible'});
              await checkSharedFooter(legal);
              assert.equal(await header.count(),1);
              assert.equal(await header.locator('.em-nav__brand').getAttribute('href'),'/');
              assert.equal(await header.locator('.em-nav__cta').getAttribute('href'),'/locations/');
              await legal.waitForFunction(()=>Math.abs(Number(document.querySelector('.legal-main').dataset.visibleNavGap)-80)<=1);
              assert.ok(await legal.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+2),'legal route has no horizontal overflow');
              if(slug){
                assert.ok(await legal.locator('.we-policy-article').evaluate(e=>{const a=e.getBoundingClientRect(),m=e.closest('main').getBoundingClientRect();return Math.abs(a.left-m.left)<=2&&Math.abs(a.right-m.right)<=2;}),'full width aligned policy content');
                const back=legal.locator('.legal-back');
                assert.equal(await back.getAttribute('href'),'/legal/');
                assert.equal(await back.innerText(),'All policies');
                assert.equal(await back.locator('svg path').getAttribute('d'),'M19 12H5m7-7-7 7 7 7');
                const style=await back.evaluate(e=>{const s=getComputedStyle(e);return {display:s.display,decoration:s.textDecorationLine,radius:s.borderRadius,size:s.fontSize,height:e.getBoundingClientRect().height};});
                assert.equal(style.display,'flex','back link is a flex item in the legal heading stack');
                assert.equal(style.decoration,'none');
                assert.equal(style.radius,'13px');
                assert.equal(style.size,'13px');
                assert.ok(style.height>=44);
                const placement=await back.evaluate(e=>{const h=e.parentElement.querySelector('h1');return {before:!!(e.compareDocumentPosition(h)&Node.DOCUMENT_POSITION_FOLLOWING),gap:h.getBoundingClientRect().top-e.getBoundingClientRect().bottom};});
                assert.ok(placement.before,'back button precedes policy heading');
                assert.ok(placement.gap>=23&&placement.gap<=25,'consistent spacing between button and title '+JSON.stringify(placement));
                await back.click();
                await legal.waitForURL('**/legal/');
              }
              if(size.width<760){
                const toggle=header.locator('.em-nav__toggle');
                await toggle.click();
                assert.ok(await header.locator('.em-nav__mobile').isVisible(),'legal mobile navigation opens');
                await legal.keyboard.press('Escape');
                assert.equal(await header.locator('.em-nav__mobile').isVisible(),false);
              }else{
                assert.ok(await header.locator('.em-nav__links').isVisible());
                assert.ok(await header.locator('.em-nav__call').isVisible());
              }
            }
          }
        }finally{await legal.close();}
      }
      if (route === '/') {
        await desktop.screenshot({ path: path.join(SHOTS, 'home-desktop.png'), animations: 'disabled' });
      }
      if (route === '/managed-office/south-bangalore/') {
        await desktop.screenshot({ path: path.join(SHOTS, 'managed-office-desktop.png'), animations: 'disabled' });
      }

      // Find Office stays a location discovery link; enquiry CTAs use the dedicated page.
      const enquire = desktop.locator('.em-nav__cta');
      assert.equal(await enquire.getAttribute('href'),'/locations/');

      await desktop.close();

      const mobile = await browser.newPage({
        viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true
      });
      await mobile.goto(BASE + route, { waitUntil: 'domcontentloaded', timeout: 45000 });
      await checkPageBackground(mobile,route);
      const toggle = mobile.locator('.em-nav__toggle');
      await toggle.waitFor({ state: 'visible', timeout: 15000 });
      await checkTypography(mobile,route,true);
      await checkTypographyCoverage(mobile,route,true);
      await checkSharedForm(mobile,route,true);
      await checkButtons(mobile,route,true);
      await checkCardFamilies(mobile,route,true);
      await checkSectionPanels(mobile,route,true);
      await checkFaqIndicators(mobile,route);
      await checkFinalConsistency(mobile,route,true);
      if(route==='/'){await checkHomeHero(mobile,true);await checkHomePhotoSolutions(mobile,true);await checkHomeFit(mobile,true);await checkHomeDiscovery(mobile,true);}
      await toggle.click();
      assert.equal(await toggle.getAttribute('aria-expanded'), 'true', route + ': hamburger opens');
      assert.equal(await mobile.locator('.em-nav__mobile').isVisible(), true, route + ': mobile panel visible');
      assert.equal(await mobile.locator('.em-nav__mobile-call').innerText(), 'Book Day Pass');
      assert.equal(await mobile.locator('.em-nav__mobile-call').getAttribute('href'),'https://hub.workspacebyemlen.com/book');
      assert.ok(await mobile.locator('.em-nav__mobile-call').isEnabled());
      assert.deepEqual(await mobile.locator('.em-nav__mobile-call').evaluate(e=>{const s=getComputedStyle(e);return [s.borderTopColor,s.color]}),['rgb(237, 32, 36)','rgb(237, 32, 36)']);
      assert.equal(await mobile.locator('.em-nav__mobile-cta').evaluate(e=>getComputedStyle(e).backgroundColor),'rgb(237, 32, 36)');
      assert.equal(await mobile.locator('.em-nav__mobile-cta').getAttribute('href'),
        '/locations/', route + ': mobile Find Office link');
      assert.equal(await mobile.locator('.em-nav__mobile-cta').innerText(),'Find Office');

      if (route === '/managed-office/south-bangalore/') {
        await mobile.screenshot({ path: path.join(SHOTS, 'managed-office-mobile-menu.png'), animations: 'disabled' });
      }
      const locationMenu=mobile.locator('.em-nav__mobile-pages > .em-mega-mobile').first();
      await locationMenu.locator(':scope > summary').click();
      const india=locationMenu.locator('.em-mega-mobile-category').first();
      assert.equal(await india.getByRole('link',{name:'India',exact:true}).getAttribute('href'),'/locations/india/');
      await india.locator('.em-mobile-country-chevron').click();
      assert.ok(await india.getByRole('link',{name:'Bangalore',exact:true}).isVisible());
      assert.equal(await india.getByRole('link',{name:'Bangalore',exact:true}).getAttribute('href'),'/locations/bangalore/');
      await locationMenu.locator(':scope > summary').click();
      assert.equal(await mobile.locator('.em-nav__mobile-pages > .em-mega-mobile').count(),2);
      const mobileMenu=mobile.locator('.em-nav__mobile-pages > .em-mega-mobile').nth(1);
      await mobileMenu.locator(':scope > summary').click();
      const mobileManaged = mobileMenu.locator('.em-mega-mobile-category').first();
      assert.equal(await mobileManaged.locator('summary a').getAttribute('href'),
        '/categories/managed-office/', route+': mobile category label links to category page');
      await mobileManaged.locator('.em-mobile-country-chevron').click();
      assert.ok(await mobileMenu.locator('.em-nav__mobile-link').first().isVisible(),route+': mobile solutions expands');
      const mobileFonts=await mobile.locator('.em-nav__mobile-link:not(.em-mega__all-products)').evaluateAll(links=>links.map(a=>{const s=getComputedStyle(a);return [s.fontSize,s.fontWeight]}));
      assert.ok(mobileFonts.length>=2&&mobileFonts.every(f=>f[0]==='14px'&&f[1]==='500'),route+': mobile navigation typography');
      const destination='/managed-office/one-person-office/';
      await mobileMenu.getByRole('link',{name:'One-Person Office',exact:true}).click();
      await mobile.waitForURL('**'+destination,{timeout:15000});
      assert.equal(new URL(mobile.url()).pathname,destination,route+': mobile solutions link works');
      await mobile.close();
      console.log('BROWSER NAVIGATION OK: ' + route);
    }

    // Direct country navigation is now on the country name, not an extra row.
    for(const [width,slug,group] of [[1440,'india','india-locations'],[1440,'united-kingdom','uk-locations'],[390,'india','india-locations'],[390,'united-kingdom','uk-locations']]){
      const check=await browser.newPage({viewport:{width,height:900},reducedMotion:'reduce'});
      await check.goto(BASE+'/locations/',{waitUntil:'domcontentloaded'});
      const header=check.locator('#we-global-nav');
      let link;
      if(width>1180){
        await header.locator('[data-mega="locations"]').hover();
        link=header.locator('#em-mega-locations [data-solution-group="'+group+'"]');
      }else{
        await header.locator('.em-nav__toggle').click();
        await header.locator('.em-nav__mobile-pages > .em-mega-mobile').first().locator(':scope > summary').click();
        link=header.locator('.em-mobile-country-name[href="/locations/'+slug+'/"]');
      }
      await Promise.all([check.waitForURL('**/locations/'+slug+'/'),link.click()]);
      assert.ok(await check.locator('#we-city-main.we-country-main').isVisible());
      await check.close();
    }
    // Short laptop windows and browser zoom must not hide the approved floating amenities.
    for(const [width,height] of [[1536,720],[1440,650],[1280,640],[1200,680],[1024,650]]){
      const laptop=await browser.newPage({viewport:{width,height},reducedMotion:'reduce'});
      await laptop.goto(BASE+'/',{waitUntil:'domcontentloaded'});
      await laptop.locator('.em-nav').waitFor();
      await laptop.evaluate(()=>document.fonts.ready);
      const tags=laptop.locator('section.hero .hero-tag');
      assert.equal(await laptop.locator('section.hero .hero-tag:visible').count(),8,'all eight amenities visible at '+width+'x'+height);
      const geometry=await tags.evaluateAll(els=>els.map(el=>({width:el.getBoundingClientRect().width,height:el.getBoundingClientRect().height,opacity:Number(getComputedStyle(el).opacity)})));
      assert.ok(geometry.every(r=>r.width>20&&r.height>15&&r.opacity>=.75),'visible, readable pills '+JSON.stringify(geometry));
      const positions=await laptop.locator('section.hero').evaluate(hero=>{
        const heading=hero.querySelector('h1').getBoundingClientRect(),desc=hero.querySelector('.desc').getBoundingClientRect(),clientele=hero.querySelector('.cl').getBoundingClientRect();
        const overlap=(a,b)=>Math.min(a.right,b.right)-Math.max(a.left,b.left)>4&&Math.min(a.bottom,b.bottom)-Math.max(a.top,b.top)>4;
        return [...hero.querySelectorAll('.hero-tag')].map(el=>{const r=el.getBoundingClientRect();return {label:el.querySelector('.hero-tag__label').textContent,clear:!overlap(r,heading)&&!overlap(r,desc),above:r.bottom<=clientele.top+2}});
      });
      assert.ok(positions.every(p=>p.clear&&p.above),'pills clear of hero text and clientele '+JSON.stringify(positions));
      const clearance=await laptop.locator('section.hero').evaluate(hero=>{const c=hero.querySelector('.cl').getBoundingClientRect();return c.top-Math.max(...[...hero.querySelectorAll('.hero-amenity')].map(e=>e.getBoundingClientRect().bottom))});
      assert.ok(clearance>=24,'clientele lowered beneath amenity pills');
      await laptop.close();
    }

    // Grouped directory: existing products, glass tiles, approved typography and links.
    for(const width of [1440,768,390]){
      const catalogue=await browser.newPage({viewport:{width,height:900}});
      await catalogue.goto(BASE+'/solutions/',{waitUntil:'domcontentloaded'});
      await catalogue.locator('.em-nav').waitFor();
      assert.equal(await catalogue.locator('.catalogue-category').count(),6);
      assert.equal(await catalogue.locator('.catalogue-tile').count(),15);
      assert.equal(await catalogue.locator('.catalogue-group-link').count(),6);
      await checkSharedFooter(catalogue);
      assert.equal(await catalogue.locator('.catalogue-tile img').count(),0,'no repetitive photo cards');
      assert.equal(await catalogue.locator('.catalogue-tile svg').count(),15);
      const layout=await catalogue.locator('.catalogue-groups').evaluate(grid=>{
        const tiles=[...grid.querySelectorAll('.catalogue-tile')], title=grid.querySelector('.catalogue-group-link'), ts=getComputedStyle(title), tile=getComputedStyle(tiles[0]);
        return {columns:getComputedStyle(grid).gridTemplateColumns.split(' ').length,glass:tile.backdropFilter,copySize:tile.fontSize,titleSize:ts.fontSize,titleWeight:ts.fontWeight,titleFamily:ts.fontFamily,overflow:document.documentElement.scrollWidth>innerWidth+2,labels:tiles.map(t=>t.textContent.trim()),allLinks:tiles.every(t=>t.getAttribute('href')?.startsWith('/')),headingsBelow:[...grid.querySelectorAll('.catalogue-category')].every(g=>g.querySelector('.catalogue-cards').getBoundingClientRect().bottom<=g.querySelector('h2').getBoundingClientRect().top)};
      });
      assert.equal(layout.columns,width===1440?2:1);assert.ok(layout.glass.includes('blur('));assert.equal(layout.copySize,'14px');
      assert.equal(layout.titleWeight,'600');assert.ok(layout.titleFamily.includes('Bricolage Grotesque'));
      assert.equal(layout.titleSize,'21px','category heading matches homepage category scale');
      assert.ok(!layout.overflow&&layout.allLinks&&layout.headingsBelow);
      assert.equal(new Set(layout.labels).size,15,'no duplicate canonical products');
      const one=catalogue.locator('.catalogue-tile').filter({hasText:'One-Person Office'});
      assert.equal(await one.getAttribute('href'),'/managed-office/one-person-office/');
      await catalogue.screenshot({path:path.join(SHOTS,'solutions-catalogue-'+width+'.png'),fullPage:true});
      if(width===1440){await one.click();await catalogue.waitForURL('**/managed-office/one-person-office/');}
      await catalogue.close();
    }

    // Location directory: navigate from the shared header, test filters and card destinations.
    for(const width of [1440,768,390]){
      const locations=await browser.newPage({viewport:{width,height:900},reducedMotion:'reduce'});
      await locations.goto(BASE+'/',{waitUntil:'domcontentloaded'});
      await locations.locator('.em-nav').waitFor();
      if(width>1180){
        await locations.locator('[data-mega="locations"]').click();
        await locations.locator('#em-mega-locations .em-mega__all-products').click();
      }else{
        await locations.locator('.em-nav__toggle').click();
        const menu=locations.locator('.em-nav__mobile-pages > .em-mega-mobile').first();
        await menu.locator(':scope > summary').click();
        await menu.locator('.em-mega__all-products').click();
      }
      await locations.waitForURL('**/locations/');
      await locations.locator('#workspace-locations-directory').waitFor();
      await checkSharedFooter(locations);
      // Navigate with the primary CTA, then verify its visited/destination state.
      await locations.locator('.em-nav__cta').waitFor({state:'attached'});
      assert.equal(await locations.locator('.em-nav__cta').evaluate(e=>getComputedStyle(e).backgroundColor),'rgb(237, 32, 36)','Find Office stays red on destination');
      assert.equal(await locations.locator('.em-nav__cta').getAttribute('aria-current'),'page');
      assert.equal(await locations.locator('.em-nav__cta').evaluate(e=>getComputedStyle(e).backgroundSize),'0% 100%','destination remains solid red');
      if(width>1180){
        await locations.locator('.em-nav__cta').click();
        await locations.waitForURL('**/locations/');
        await locations.locator('.em-nav__cta').waitFor();
        assert.equal(await locations.locator('.em-nav__cta').evaluate(e=>getComputedStyle(e).backgroundColor),'rgb(237, 32, 36)','Find Office retains red after click');
      }
      assert.deepEqual(await locations.locator('.we-location-grid .lk h2').allTextContents(),['WE 1001','WE 1002','WE 1003','WE 1004','WE - 1111']);
      assert.deepEqual(await locations.locator('.we-location-grid .lk-property-name').allTextContents(),['WE 1001','WE 1002','WE 1003','WE 1004','WE - 1111']);
      assert.equal(await locations.locator('.we-location-help').count(),1);
      assert.ok(await locations.locator('.we-location-grid .lk').first().evaluate(e=>{const a=e.querySelector('img').getBoundingClientRect(),b=e.querySelector('.lk-g').getBoundingClientRect();return innerWidth<=600?a.bottom<=b.top+1:a.right<=b.left+1;}),'individual horizontal desktop listing cards');
      await locations.locator('.we-location-help-cta').click();
      await locations.locator('#weBrochureDialog').waitFor({state:'visible'});
      assert.deepEqual(await locations.locator('#weBrochureDialog input').evaluateAll(els=>els.map(el=>el.name)),['name','phone','email']);
      await locations.locator('#weBrochureDialog .we-brochure-close').click();
      await locations.locator('#weBrochureDialog').waitFor({state:'detached'});
      assert.equal(await locations.locator('.we-location-grid img').count(),5);
      assert.equal(await locations.locator('.lc-photo-placeholder').count(),0);
       assert.equal(await locations.locator('#location-birmingham .lk-image-caption').count(),0,'visible illustrative badge removed from directory listing');
       assert.ok((await locations.locator('#location-birmingham img').getAttribute('alt')).toLowerCase().includes('illustrative'),'accessible alt text still discloses illustrative photo');
      assert.equal(await locations.locator('#location-jayanagar a.lk-c').getAttribute('href'),'/workspaces/');
       assert.ok(await locations.locator('.we-location-grid .lk').evaluateAll(cards=>cards.every(card=>card.querySelectorAll('.lk-tags li').length===6)),'six solution options displayed consistently');
       assert.ok(await locations.locator('#location-jayanagar .lk-tags').evaluate(el=>!el.textContent.includes('Enterprise Solutions')&&el.querySelector('li').textContent==='Virtual Office'),'Enterprise removed, Virtual Office first');
       assert.equal(await locations.locator('.we-location-grid .lk-tags-context').count(),0,'repetitive availability descriptions removed');
      assert.equal(await locations.locator('a.lk-c[href="/workspaces/"]').count(),1);
      assert.equal(await locations.locator('a.lk-c[href^="/properties/"]').count(),4);
      assert.deepEqual(await locations.locator('.we-location-grid .lk-c').allTextContents(),Array(5).fill('View details'));
      assert.ok(await locations.locator('.we-location-grid .lk-c').evaluateAll(buttons=>buttons.every(b=>Math.abs(b.getBoundingClientRect().left-(b.closest('.lk-g').getBoundingClientRect().left+parseFloat(getComputedStyle(b.closest('.lk-g')).paddingLeft)))<=4)),'View details left aligned');
      assert.ok(await locations.locator('.we-location-grid .lk>img').evaluateAll(imgs=>imgs.every(img=>{const i=img.getBoundingClientRect(),c=img.closest('.lk').getBoundingClientRect();return i.left>=c.left-1&&i.right<=c.right+1&&i.top>=c.top-1&&i.bottom<=c.bottom+1&&getComputedStyle(img).objectFit==='cover'})),'property image fits within each card');
      assert.equal(await locations.locator('.we-location-country h2:not(.lk-property-name)').count(),0,'no visible city group headings other than the property names');
      assert.deepEqual(await locations.locator('.we-location-country').evaluateAll(els=>els.map(e=>e.getAttribute('aria-label'))),['Bangalore, India','Birmingham, United Kingdom']);
      assert.equal(await locations.locator('.we-country-links').count(),0,'no duplicate country shortcuts in directory');
      await locations.goto(BASE+'/locations/?location=birmingham',{waitUntil:'domcontentloaded'});
      await locations.waitForFunction(()=>document.getElementById('directoryLocation')?.value==='uk',null,{timeout:10000})
        .catch(async error=>{
          const state=await locations.evaluate(()=>({
            url:location.href,
            country:document.getElementById('directoryCountry')?.value,
            city:document.getElementById('directoryLocation')?.value,
            countryOptions:[...document.getElementById('directoryCountry')?.options||[]].map(o=>o.value),
            cityOptions:[...document.getElementById('directoryLocation')?.options||[]].map(o=>o.value),
            scripts:[...document.scripts].map(s=>s.src).filter(Boolean),
          }));
          throw new Error('Birmingham deep-link filter initialization failed: '+JSON.stringify(state),{cause:error});
        });
      assert.equal(await locations.locator('.we-location-grid .lk:visible').count(),1);
      assert.equal(await locations.locator('#directoryCount').count(),0);
      assert.ok(await locations.evaluate(()=>scrollY<10),'direct city filter does not jump to section');
      await locations.goto(BASE+'/locations/?location=bangalore',{waitUntil:'domcontentloaded'});
      await locations.waitForFunction(()=>document.getElementById('directoryLocation').value==='india');
      assert.equal(await locations.locator('.we-location-grid .lk:visible').count(),4);
      const filter=locations.locator('#directoryLocation');
      assert.deepEqual(await filter.locator('option').allTextContents(),['All cities','Bangalore']);
      assert.equal(await locations.locator('#directoryCountry').inputValue(),'india');
      const country=locations.locator('#directoryCountry');
      assert.deepEqual(await country.locator('option').allTextContents(),['All countries','India','United Kingdom']);
      await country.selectOption('uk');
      assert.equal(await locations.locator('.we-location-grid .lk:visible').count(),1);
      assert.equal(await locations.locator('#directoryCount').count(),0);
      await locations.reload({waitUntil:'domcontentloaded'});
      await locations.waitForFunction(()=>document.getElementById('directoryCountry').value==='uk');
      assert.equal(await locations.locator('.we-location-grid .lk:visible').count(),1);
      await country.selectOption('');
      assert.ok(await filter.isDisabled(),'city requires country');
      assert.equal(await locations.locator('.we-location-grid .lk:visible').count(),5);
      await country.selectOption('uk');
      assert.ok(await filter.isEnabled());
      assert.deepEqual(await filter.locator('option').allTextContents(),['All cities','Birmingham']);
      await filter.selectOption('uk');
      assert.equal(await locations.locator('.we-location-grid .lk:visible').count(),1);
      await country.selectOption('india');
      assert.deepEqual(await filter.locator('option').allTextContents(),['All cities','Bangalore']);
      await filter.selectOption('india');
      assert.equal(await locations.locator('.we-location-grid .lk:visible').count(),4);
      await country.selectOption('');
      const services=locations.locator('#directorySolution');
      const labels=(await services.locator('option').allTextContents()).slice(1);
      assert.deepEqual(labels,['Coworking Solutions','Day Pass','Enterprise Solutions','Managed Office','Meeting Room','Private Office','Virtual Office']);
      const triggers=locations.locator('.we-filter-trigger');
      assert.equal(await triggers.count(),3);
      await triggers.nth(2).click();
      const options=locations.locator('#directorySolutionOptions');
      assert.ok(await options.isVisible());
      assert.equal(await options.getByRole('option').count(),8);
      assert.equal(await locations.locator('.we-filter-icon').count(),0,'decorative filter icons removed');
      assert.ok(await options.evaluate(e=>getComputedStyle(e).overflowY==='visible'&&e.scrollHeight<=e.clientHeight+1),'all categories fit without internal scrolling');
      assert.ok(await locations.locator('.we-location-filters').evaluate(e=>{const a=e.getBoundingClientRect(),b=e.parentElement.getBoundingClientRect();return Math.abs(a.width-b.width)<=2&&getComputedStyle(e).borderTopWidth==='0px'&&[...e.querySelectorAll('.we-filter-trigger')].every(x=>x.getBoundingClientRect().height>=58); }),'full-width bar and larger filter targets');
      await options.getByRole('option',{name:'Coworking Solutions',exact:true}).click();
      assert.equal(await services.inputValue(),'coworking-solutions');
       for(const value of ['day-pass','managed-office','meeting-room','private-office','virtual-office']){await services.selectOption(value);assert.equal(await locations.locator('.we-location-grid .lk:visible').count(),1,'verified inventory for '+value);assert.ok(await locations.locator('#location-jayanagar').isVisible());}
       await services.selectOption('enterprise-solutions');
       assert.equal(await locations.locator('.we-location-grid .lk:visible').count(),0,'Enterprise no longer confirmed on location listings');
       await services.selectOption('coworking-solutions');
      assert.equal(await locations.locator('.we-location-grid .lk:visible').count(),1);
      assert.ok(await locations.locator('#location-jayanagar').isVisible());
      await country.selectOption('uk');
      assert.ok(await locations.locator('#directoryEmpty').isVisible(),'unconfirmed availability is not invented');
      await country.selectOption('');
      await triggers.nth(2).focus();
      await locations.keyboard.press('ArrowDown');
      assert.ok(await options.isVisible());
      await locations.keyboard.press('Escape');
      assert.ok(!(await options.isVisible()),'keyboard dismissal');
      assert.equal(await triggers.nth(2).getAttribute('aria-expanded'),'false');
      await services.selectOption('');
      assert.equal(await locations.locator('.we-location-grid .lk:visible').count(),5);
      assert.equal(await locations.locator('#directoryCount').count(),0);
      assert.ok(await locations.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+2),'locations directory fits viewport');
      await locations.screenshot({path:path.join(SHOTS,'locations-'+width+'.png'),fullPage:true});
      await locations.close();
    }
    console.log('BROWSER NAVIGATION OK: All Locations directory and filters');

    // The category's One-Person Office card must open the page, not the enquiry form.
    for(const route of ['/','/workspaces/','/managed-office/south-bangalore/','/managed-office/one-person-office/']){
      const check=await browser.newPage({viewport:{width:1440,height:900},reducedMotion:'reduce'});
      await check.goto(BASE+route,{waitUntil:'domcontentloaded'});
      const selectors={'/':'#dpCta','/workspaces/':'#em-mega-locations .em-mega__talk','/managed-office/south-bangalore/':'.hero .actions a[href^="/enquiry/"]','/managed-office/one-person-office/':'#unlock-offer'};
      if(route==='/workspaces/')await check.locator('[data-mega="locations"]').hover();
      const cta=check.locator(selectors[route]).first();
      await cta.waitFor({state:'visible'});
      if(route==='/'){
        assert.equal(await cta.getAttribute('href'),'https://hub.workspacebyemlen.com/book','home Day Pass booking destination');
        await check.close();continue;
      }
      if(route==='/managed-office/one-person-office/'){
        assert.equal(await check.locator('#speak-dialog').getAttribute('data-ready'),'true','offer handler initialised');
        await cta.click();
        const activation=await check.locator('#speak-dialog').evaluate(e=>({open:e.open,activation:e.dataset.activation,ready:e.dataset.ready,active:document.activeElement?.id}));
        assert.ok(activation.open,'offer native modal opened '+JSON.stringify(activation));
        await check.locator('#speak-dialog').waitFor({state:'visible'});
        assert.equal(await check.locator('#speak-title').innerText(),'Unlock your office offer');
        assert.equal(await check.locator('#speak-form .we-field').count(),3);
        await check.close();continue;
      }
      assert.ok((await cta.getAttribute('href')).startsWith('/enquiry/'),route+' central enquiry href');
      await Promise.all([check.waitForURL(u=>u.pathname==='/enquiry/',{waitUntil:'domcontentloaded'}),cta.click()]);
      console.log('ENQUIRY CTA OK: '+route);
      assert.ok(await check.locator('#weDedicatedEnquiry').isVisible(),route+' enquiry CTA opens dedicated form');
      await check.close();
    }
    for(const width of [1440,390]){
      const enquiry=await browser.newPage({viewport:{width,height:900},reducedMotion:'reduce'});
      await enquiry.goto(BASE+'/enquiry/?solution=day-pass&city=Bangalore',{waitUntil:'domcontentloaded'});
      const form=enquiry.locator('#weDedicatedEnquiry'),trust=enquiry.locator('.we-dedicated-trust');
      assert.equal(await form.count(),1);
      assert.equal(await form.locator('input[type=email]').evaluate(e=>e.required&&!e.checkValidity()),true);
      assert.equal(await form.locator('input[type=tel]').evaluate(e=>e.labels[0].textContent),'WhatsApp number');
      assert.equal(await trust.locator('a[href^="tel:"]').count(),0);
      assert.equal(await trust.locator('a[href="https://wa.me/919814953954"]').count(),1);
      assert.equal(await trust.locator('.we-quick-chat').innerText(),'Prefer a quick chat?');
      assert.equal(await trust.locator('.we-quick-chat svg').count(),1);
      assert.equal(await trust.locator('.we-founder-note').evaluate(e=>getComputedStyle(e,'::before').content),'none','no yellow founder accent');
      assert.equal(await trust.evaluate(e=>getComputedStyle(e).position),width>900?'sticky':'static');
      assert.ok(await form.locator('input[required],select[required]').evaluateAll(els=>els.every(e=>getComputedStyle(e.labels[0],'::after').content.includes('*'))),'dedicated required labels');
      assert.equal(await form.locator('#dedicatedLast').evaluate(e=>getComputedStyle(e.labels[0],'::after').content),'none');
      assert.equal(await form.locator('#dedicatedFirst').evaluate(e=>getComputedStyle(e).height),'48px');
      assert.equal(await form.locator('[name=workspaceType]').inputValue(),'Day pass');
      assert.equal(await form.locator('[name=location]').inputValue(),'Bangalore');
      assert.equal(await enquiry.locator('#enquiry-clientele .cl-logo-cell').count(),12);
      assert.equal(await enquiry.locator('#locations .lk').count(),5);
      assert.equal(await enquiry.locator('#faqs details').count(),5);
      await enquiry.locator('#faqs summary').first().click();
      assert.ok(await enquiry.locator('#faqs details').first().evaluate(e=>e.open));
      const layout=await enquiry.evaluate(()=>{const r=s=>document.querySelector(s).getBoundingClientRect(),f=r('#weDedicatedEnquiry'),t=r('.we-dedicated-trust'),c=r('#enquiry-clientele'),a=r('#enquiry-about'),l=r('#locations'),q=r('#faqs');return {left:f.right<=t.left+1,above:f.bottom<=t.top+1,order:c.top>=Math.max(f.bottom,t.bottom)-1&&a.top>=c.bottom-1&&l.top>=a.bottom-1&&q.top>=l.bottom-1,fit:document.documentElement.scrollWidth<=innerWidth+1}});
      assert.ok(layout.order&&layout.fit&&(width>900?layout.left:layout.above),'enquiry page layout '+JSON.stringify(layout));
      await enquiry.screenshot({path:path.join(SHOTS,'enquiry-'+width+'.png'),fullPage:true,animations:'disabled'});
      await enquiry.close();
    }
    for(const width of [1440,390]){
      const city=await browser.newPage({viewport:{width,height:900},reducedMotion:'reduce'});
      await city.route('https://maps.google.com/**',route=>route.fulfill({contentType:'text/html',body:'<html><body>Map embed test</body></html>'}));
      await city.goto(BASE+'/locations/bangalore/',{waitUntil:'domcontentloaded'});
      assert.equal(await city.locator('h1').innerText(),'Workspaces in Bangalore.');
      assert.equal(await city.locator('.em-nav').count(),1);
      assert.equal(await city.locator('#managedHl[data-card-variant=quadrant] .we-hl__card').count(),4);
      assert.equal(await city.locator('#managedHl .we-quadrant-plus').count(),4);
      assert.ok(await city.locator('#city-clientele .cl-logo-cell').count()>=12);
      assert.equal(await city.locator('#city-clientele').evaluate(e=>e.tagName),'SECTION');
      assert.deepEqual(await city.locator('#city-services .office-tile .office-glass > strong').allTextContents(),['Managed Office','Coworking','Meeting Room','Virtual Office']);
      assert.equal(await city.locator('.we-city-property').count(),4);
      assert.equal(await city.locator('.we-city-property:visible').count(),1);
      const tabs=city.locator('[data-city-location]');
      await tabs.nth(3).click();
      assert.equal(await city.locator('#city-map-label').innerText(),'Arekere');
      assert.ok((await city.locator('#city-map-frame').getAttribute('src')).includes('Arekere'));
      assert.equal(await city.locator('.we-city-property:visible h3').innerText(),'Arekere');
      assert.equal(await city.locator('#city-guide #weBrochureOpen').count(),1);
       await city.locator('#city-guide #weBrochureOpen').click();
       await city.locator('#weBrochureDialog').waitFor({state:'visible'});
       assert.equal(await city.locator('#weBrochureDialog .we-field').count(),3);
       await city.locator('#weBrochureDialog .we-brochure-close').click();
       await city.locator('#weBrochureDialog').waitFor({state:'detached'});
      assert.equal(await city.locator('#weDedicatedEnquiry [name=location]').inputValue(),'Bangalore');
      assert.ok(await city.locator('#weDedicatedEnquiry input[type=email]').evaluate(e=>e.required&&!e.checkValidity()));
      assert.equal(await city.locator('#city-enquiry .tq').count(),0);
      assert.ok(await city.locator('#stories .tq:not([aria-hidden])').count()>=4);
      assert.equal(await city.locator('#city-hero #city-highlights').count(),1);
      assert.ok(await city.locator('.we-hl__card > .we-hl__art').evaluateAll(els=>els.length===4&&els.every(e=>getComputedStyle(e).borderRadius===getComputedStyle(e.parentElement).borderRadius)),'city matched highlight corners');
      assert.equal(await city.locator('#city-hero.we-landing-hero.we-split-hero').count(),1);
      assert.equal(await city.locator('#city-hero .hero-art').count(),0);
      assert.equal(await city.locator('.we-collage-pill').count(),4,'four solution pills');
      assert.deepEqual(await city.locator('.we-collage-pill').allTextContents(),['Private Office','Coworking','Meeting Room','Virtual Office']);
      assert.ok(await city.locator('.we-collage-pill').evaluateAll(els=>{const r=els.map(e=>e.getBoundingClientRect());return r.every(x=>Math.abs(x.top-r[0].top)<1);}),'all four pills sit on one line');
      assert.equal(await city.locator('.we-collage-pill.is-active').count(),1,'exactly one active pill at a time');
      assert.ok(await city.locator('.we-collage-pill-indicator').evaluate(e=>parseFloat(getComputedStyle(e).width)>0),'glass pill indicator sized behind the active pill');
      assert.equal(await city.locator('.we-hero-collage-img').count(),4,'four overlapping solution cards');
      assert.deepEqual(await city.locator('.we-hero-collage-img .we-collage-card-label').allTextContents(),['Private Office','Coworking','Meeting Room','Virtual Office'],'solution name visible on each card');
      assert.ok(await city.locator('.we-hero-collage-img').evaluateAll(els=>{const s=els.map(e=>{const c=getComputedStyle(e);return {w:parseFloat(c.width),h:parseFloat(c.height)};});return s.every(x=>Math.abs(x.w-s[0].w)<1&&Math.abs(x.h-s[0].h)<1);}),'all four cards share the same base size (the active one is scaled up via transform, not resized)');
      assert.ok(await city.locator('.we-hero-collage-img img').evaluateAll(async imgs=>{await Promise.all(imgs.map(i=>i.decode()));return imgs.every(i=>i.naturalWidth>0);}));
      assert.equal(await city.locator('.we-hero-collage-img.is-active .we-collage-card-points').count(),1,'exactly one active sub-option list');
      assert.deepEqual(await city.locator('.we-hero-collage-img.is-active .we-collage-card-points li').allTextContents(),['One-Person Office','Small Team Office','Large Team Office','Full Floor Office'],'private office sub-options listed');
      const heroGeometry=await city.locator('#city-hero').evaluate(e=>{const copy=e.querySelector('.we-landing-hero-copy'),a=copy.getBoundingClientRect(),collage=e.querySelector('.we-hero-collage').getBoundingClientRect(),row=e.querySelector('.we-split-hero-row').getBoundingClientRect(),cta=e.querySelector('.we-city-actions').getBoundingClientRect(),h=e.querySelector('#city-highlights').getBoundingClientRect();return {left:getComputedStyle(copy).textAlign==='left',split:innerWidth>860?a.right<=collage.left+1:true,below:h.top>=Math.max(collage.bottom,cta.bottom)-1,fit:e.getBoundingClientRect().right<=innerWidth+1,copyShare:innerWidth>860?a.width/row.width:0.6};});
      assert.ok(heroGeometry.left&&heroGeometry.split&&heroGeometry.below&&heroGeometry.fit,'split hero: copy left, overlapping cards right, highlights below '+JSON.stringify(heroGeometry));
      if(width>=1440){assert.ok(heroGeometry.copyShare>=0.5&&heroGeometry.copyShare<=0.68,'copy column is roughly 60% '+heroGeometry.copyShare);}
      await city.locator('.we-collage-pill').nth(2).click();
      assert.equal(await city.locator('.we-collage-pill').nth(2).getAttribute('aria-selected'),'true','clicking a pill makes it the active one');
      assert.equal(await city.locator('.we-hero-collage-img[data-stack-pos="0"] .we-collage-card-label').innerText(),'Meeting Room','clicked pill brings its card to the front');
      assert.deepEqual(await city.locator('.we-hero-collage-img.is-active .we-collage-card-points li').allTextContents(),['Meeting Rooms','Training Rooms','Event Space'],'clicking a pill swaps in its own sub-options');
      assert.equal(await city.locator('#city-services .office-special').count(),0,'enterprise/GCC solution retired along with its page');
      assert.ok(await city.locator('#city-services .office-tile').evaluateAll(els=>{const heights=els.map(e=>e.getBoundingClientRect().height);return Math.max(...heights)-Math.min(...heights)<=2;}),'remaining service card');
      assert.equal(await city.locator('.we-motion-toggle').count(),0);
      assert.ok(await city.locator('#stories .tq:not([aria-hidden])').evaluateAll(els=>els.every(e=>{const r=e.getBoundingClientRect();return r.width<=341&&r.height<=300&&parseFloat(getComputedStyle(e).borderRadius)>=20;})),'compact rounded reviews');
      assert.equal(await city.locator('#city-clientele .we-logo-track').count(),0);
      assert.equal(await city.locator('#weDedicatedEnquiry .we-field').count(),7);
      assert.equal(await city.locator('#weDedicatedEnquiry [name=location]').getAttribute('type'),'hidden');
      assert.equal(await city.locator('#city-faq details.faq-item').count(),6);
      await city.locator('#city-faq summary').first().click();
      assert.ok(await city.locator('#city-faq details').first().evaluate(e=>e.open));
      const layout=await city.evaluate(()=>{const a=document.querySelector('.we-city-location-cards').getBoundingClientRect(),b=document.querySelector('.we-city-map').getBoundingClientRect();return {fit:document.documentElement.scrollWidth<=innerWidth+2,side:a.right<=b.left+1,stack:a.bottom<=b.top+1,ratio:b.width/a.width}});
      assert.ok(layout.fit&&(width>760?layout.side&&layout.ratio>=2.9:layout.stack),'city responsive map layout '+JSON.stringify(layout));
      await city.screenshot({path:path.join(SHOTS,'bangalore-'+width+'.png'),fullPage:true,animations:'disabled'});
      await city.close();
    }
    for(const [slug,name,locality,target] of [['india','India','Bangalore','/locations/bangalore/'],['united-kingdom','the United Kingdom','Birmingham','/locations/?location=birmingham']]){
      for(const width of [1440,390]){
        const country=await browser.newPage({viewport:{width,height:900},reducedMotion:'reduce'});
        await country.goto(BASE+'/locations/'+slug+'/',{waitUntil:'domcontentloaded'});
        assert.equal(await country.locator('h1').innerText(),'Flexible workspaces in '+name+'.');
        assert.equal(await country.locator('.em-nav').count(),1);
        assert.equal(await country.locator('#managedHl[data-card-variant=quadrant] .we-hl__card').count(),4);
        assert.deepEqual(await country.locator('#city-services .office-tile .office-glass > strong').allTextContents(),['Managed Office','Coworking','Meeting Room','Virtual Office']);
        assert.equal(await country.locator('#city-locations .office-tile').getAttribute('href'),target);
        assert.equal(await country.locator('#city-locations .office-tile .office-glass > strong').innerText(),locality);
        assert.equal(await country.locator('#city-guide #weBrochureOpen').count(),1);
       await country.locator('#city-guide #weBrochureOpen').click();
       await country.locator('#weBrochureDialog').waitFor({state:'visible'});
       assert.equal(await country.locator('#weBrochureDialog .we-field').count(),3);
       await country.locator('#weBrochureDialog .we-brochure-close').click();
       await country.locator('#weBrochureDialog').waitFor({state:'detached'});
        assert.equal(await country.locator('#benefits .bn-card').count(),4);
        assert.equal(await country.locator('#benefits .bn-card .bn-points li').count(),16);
        assert.ok(await country.locator('#city-clientele .cl-logo-cell').count()>=12);
        assert.equal(await country.locator('#weDedicatedEnquiry [name=location]').inputValue(),locality);
        assert.equal(await country.locator('#weDedicatedEnquiry .we-field').count(),7);
        assert.equal(await country.locator('#city-enquiry .tq').count(),0);
        assert.ok(await country.locator('#stories .tq:not([aria-hidden])').count()>=4);
        assert.equal(await country.locator('#city-hero #city-highlights').count(),1);
      assert.ok(await country.locator('.we-hl__card > .we-hl__art').evaluateAll(els=>els.length===4&&els.every(e=>getComputedStyle(e).borderRadius===getComputedStyle(e.parentElement).borderRadius)),'country matched highlight corners');
        assert.equal(await country.locator('.we-collage-pill').count(),4,'four solution pills');
        assert.deepEqual(await country.locator('.we-collage-pill').allTextContents(),['Private Office','Coworking','Meeting Room','Virtual Office']);
        assert.ok(await country.locator('.we-collage-pill').evaluateAll(els=>{const r=els.map(e=>e.getBoundingClientRect());return r.every(x=>Math.abs(x.top-r[0].top)<1);}),'all four pills sit on one line');
        assert.equal(await country.locator('.we-hero-collage-img').count(),4,'four overlapping solution cards');
        assert.deepEqual(await country.locator('.we-hero-collage-img .we-collage-card-label').allTextContents(),['Private Office','Coworking','Meeting Room','Virtual Office'],'solution name visible on each card');
        assert.deepEqual(await country.locator('.we-hero-collage-img.is-active .we-collage-card-points li').allTextContents(),['One-Person Office','Small Team Office','Large Team Office','Full Floor Office'],'private office sub-options listed');
        assert.equal(await country.locator('#city-services .office-special').count(),0,'enterprise/GCC solution retired along with its page');
        assert.ok(await country.locator('#city-services .office-tile').evaluateAll(els=>{const heights=els.map(e=>e.getBoundingClientRect().height);return Math.max(...heights)-Math.min(...heights)<=2;}),'remaining service card');
      assert.equal(await country.locator('.we-motion-toggle').count(),0);
      assert.ok(await country.locator('#stories .tq:not([aria-hidden])').evaluateAll(els=>els.every(e=>{const r=e.getBoundingClientRect();return r.width<=341&&r.height<=300&&parseFloat(getComputedStyle(e).borderRadius)>=20;})),'compact rounded reviews');
        assert.equal(await country.locator('#city-clientele .we-logo-track > .cl-logo-grid').count(),2);
        assert.equal(await country.locator('#city-faq details.faq-item').count(),6);
        assert.deepEqual(await country.locator('#we-city-main > section,#we-city-main > #city-guide').evaluateAll(els=>els.map(e=>e.id)),['city-hero','city-services','city-locations','city-guide','benefits','city-clientele','city-enquiry','stories','city-faq']);
        if(slug==='united-kingdom'){
          assert.equal(await country.locator('#city-locations .office-tile img').count(),1);
          assert.equal(await country.locator('#city-locations .office-illustrative-label').innerText(),'Illustrative image');
          assert.ok(await country.locator('#city-services .office-tile').evaluateAll(els=>els.every(e=>e.getAttribute('href').startsWith('/enquiry/?city=Birmingham'))));
        }
        assert.ok(await country.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+2),'country has no horizontal overflow');
        await country.emulateMedia({reducedMotion:'no-preference'});
        assert.equal(await country.locator('.we-logo-track').evaluate(e=>getComputedStyle(e).animationName),'weCountryLogos');
        await country.locator('.we-logo-viewport').focus();
        assert.equal(await country.locator('.we-logo-track').evaluate(e=>getComputedStyle(e).animationPlayState),'paused');
        const presence=await country.locator('#city-locations').evaluate(e=>{const a=e.querySelector('.we-city-section-head').getBoundingClientRect(),b=e.querySelector('.office-grid').getBoundingClientRect();return {side:a.right<=b.left+2,stack:a.bottom<=b.top+2};});
        assert.ok(width>760?presence.side:presence.stack,'responsive city presence');
        await country.close();
      }
    }
    const category = await browser.newPage({ viewport: { width: 1440, height: 900 } });
    await category.goto(BASE + '/managed-office/south-bangalore/', { waitUntil: 'domcontentloaded' });
    const card = category.locator('#one-person-office');
    assert.equal(await card.getAttribute('href'), '/managed-office/one-person-office/');
    await card.click({ timeout: 20000 });
    await category.waitForURL('**/managed-office/one-person-office/', { timeout: 20000 });
    console.log('BROWSER NAVIGATION OK: One-Person Office card opens detail page');
    await category.close();
  } finally {
    await browser.close();
  }
})().catch(error => { console.error(error); process.exit(1); });
