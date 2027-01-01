/* Section 7 One-Person Office: opacity is half of the former 0.30,
 * and the SVG path reveal/step cards remain unchanged. */
const {chromium}=require('playwright');
const assert=require('node:assert/strict');
const path=require('node:path');
const fs=require('node:fs');
const BASE=process.argv[2]||'http://127.0.0.1:8802';
const SHOTS=process.env.EMLEN_NAV_SCREENSHOTS||'/tmp/we-navigation-screenshots';
fs.mkdirSync(SHOTS,{recursive:true});
(async()=>{
 const browser=await chromium.launch({ executablePath: process.env.EMLEN_CHROMIUM_PATH || undefined,headless:true});
 try {
   for(const viewport of [{width:1440,height:900},{width:390,height:844}]){
     const page=await browser.newPage({viewport,reducedMotion:'reduce'});
     await page.goto(BASE+'/managed-office/one-person-office/',{waitUntil:'domcontentloaded',timeout:45000});
     const offer=page.locator('#home .hero-ticket');
     assert.equal(await offer.locator('.ticket-body').evaluate(e=>getComputedStyle(e).maskImage),'none','offer has no perforated cutouts');
     assert.equal(await offer.locator('.ticket-perf').evaluate(e=>getComputedStyle(e).display),'none','offer divider removed');
     const label=await offer.locator('.ticket-kicker').evaluate(e=>{const s=getComputedStyle(e);return {text:e.textContent.trim(),background:s.backgroundColor,padding:s.padding,radius:s.borderRadius};});
     assert.deepEqual(label,{text:'Special offer',background:'rgba(0, 0, 0, 0)',padding:'0px',radius:'0px'},'plain offer label');
     assert.equal(await offer.locator('#unlock-offer').count(),1,'offer action retained');
     assert.ok(await offer.locator('.ticket-title').evaluate(e=>e.getBoundingClientRect().bottom<=e.parentElement.querySelector('.ticket-small').getBoundingClientRect().top+1),'offer headline above terms');
     const stage=page.locator('#how-it-works .hs-stage');
     await stage.waitFor({state:'attached'});
     const props=await stage.evaluate(el=>({
       opacity:getComputedStyle(el).opacity,
       mask:getComputedStyle(el).maskImage,
       pathCount:el.querySelectorAll('svg .hs-draw').length,
       hasScene:!!el.querySelector('svg.hs-scene')
     }));
     assert.equal(props.opacity,'0.15','the office illustration should be half of its former 30% opacity');
     assert.ok(props.hasScene&&props.pathCount>30,'the original animated vector illustration is retained');
     assert.ok(props.mask.includes('gradient'),'original illustrator fade mask remains');
     assert.equal(await page.locator('#how-it-works .hs-step').count(),3,'all three steps retained');
     await stage.scrollIntoViewIfNeeded();
     await page.screenshot({path:path.join(SHOTS,'one-person-how-it-works-'+viewport.width+'.png'),animations:'disabled'});
     await page.close();
     console.log('ONE-PERSON ILLUSTRATION OK: '+viewport.width);
   }
 }finally{await browser.close();}
})().catch(e=>{console.error(e);process.exit(1)});
