const {chromium}=require('playwright');
const assert=require('node:assert/strict');
const {pathToFileURL}=require('node:url');
const path=require('node:path');
(async()=>{
const browser=await chromium.launch({headless:true,...(process.env.CHROMIUM_PATH?{executablePath:process.env.CHROMIUM_PATH}:{})});
try {
 const page=await browser.newPage({viewport:{width:1440,height:900}}), errors=[];
 page.on('pageerror',e=>errors.push(e.message));
 const url=process.env.TEST_URL||pathToFileURL(path.resolve(__dirname,'../index.html')).href;
 await page.goto(url);
 const input=page.locator('#search'),cards=page.locator('.specimen');
 const count=async(expected)=>{await page.waitForFunction(n=>document.querySelectorAll('.specimen').length===n,expected);assert.equal(await cards.count(),expected);};
 await count(273);
 assert.equal(await input.evaluate(e=>e.closest('aside').id),'filters');
 const searchRect=await input.boundingBox(),familyRect=await page.locator('#family').boundingBox();
 assert(Math.abs(searchRect.y-familyRect.y)<1,'Search/family top edges must align');
 assert(Math.abs(searchRect.height-familyRect.height)<1,'Search/family heights must match');
 await input.fill('諾基亞12點');await count(1);assert.match(await cards.first().innerText(),/Nokia DCT3/);
 assert.equal(await page.locator('#sort').inputValue(),'relevance');
 await page.locator('#search-clear').click();await count(273);assert.equal(await page.locator('#sort').inputValue(),'recommended');
 await page.locator('#sort').selectOption('recent');await input.fill('三菱');await count(3);
 await page.locator('#filter-groups input[data-group=height][value="16"]').check();await count(2);
 await page.locator('#reset-filters').click();await count(273);assert.equal(await input.inputValue(),'');assert.equal(await page.locator('#sort').inputValue(),'recent');
 await input.fill('三菱明朝');await count(1);assert.match(await cards.first().innerText(),/明朝体/);
 await page.locator('.favorite-toggle').first().click();
 await page.locator('#favorites-open').click();await count(1);assert.equal(await input.isVisible(),false);
 await page.locator('#favorites-back').click();assert.equal(await input.inputValue(),'三菱明朝');
 await input.fill('notarealfontxxx');await count(0);assert(await page.locator('#empty').isVisible());
 await page.locator('#empty-reset').click();await count(273);
 await page.setViewportSize({width:390,height:844});
 assert(await input.isVisible());assert.equal(await input.evaluate(e=>e.closest('main').id),'main');
 await input.fill('索尼 PSP');await count(1);assert.equal(await page.locator('#sort').inputValue(),'relevance');
 assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
 await page.locator('#filters-open').click();assert.equal(await page.locator('#main').evaluate(e=>e.inert),true);
 await page.keyboard.press('Escape');assert.equal(await page.locator('#main').evaluate(e=>e.inert),false);
 await page.locator('#search-clear').click();await count(273);
 // Share-link and mobile-first experience, including the URL query.
 await page.goto(url+'?q='+encodeURIComponent('Mitsubishi 16x16'));await count(2);
 assert.equal(await input.inputValue(),'Mitsubishi 16x16');
 assert.equal(await input.isVisible(),true);
 assert.deepEqual(errors,[]);
 console.log('Browser: desktop/mobile, live input, filters, reset, favorites, no results, URL and zero page errors.');
 if(process.env.SEARCH_SCREENSHOT) await page.screenshot({path:process.env.SEARCH_SCREENSHOT});
} finally {await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
