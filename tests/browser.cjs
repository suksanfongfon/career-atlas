const { chromium }=require('playwright');
const assert=require('node:assert/strict');
(async()=>{
const browser=await chromium.launch({headless:true,executablePath:process.env.CHROMIUM_PATH||chromium.executablePath(),args:['--no-sandbox']});
try{
const page=await browser.newPage({viewport:{width:1440,height:1000}});
const errors=[]; page.on('pageerror',e=>errors.push(e.message));
await page.goto('http://127.0.0.1:8765/');
await page.waitForSelector('.career-card');
assert.equal(await page.locator('#total').textContent(),'1,016');
assert.equal(await page.locator('.career-card').count(),18);
await page.locator('#next').click();assert.match(await page.locator('#page').textContent(),/^2 /);
await page.locator('#prev').click();assert.match(await page.locator('#page').textContent(),/^1 /);
await page.locator('#search').fill('นักวิทยาศาสตร์ข้อมูล');
assert.equal(await page.locator('.career-card').count(),1);
assert.match(await page.locator('.career-card').textContent(),/Data Scientists/);
await page.locator('.career-card button').click();assert.equal(await page.locator('#comparison .panel').count(),1);
await page.locator('#reset').click();
await page.locator('#group').selectOption('17'); assert.equal(await page.locator('.career-card').count(),18);
await page.locator('#zone').selectOption('4');assert.ok(await page.locator('.career-card').count()>0);
await page.locator('.career-card button').nth(0).click();await page.locator('.career-card button').nth(1).click();
assert.equal(await page.locator('#comparison .panel').count(),3);
await page.locator('.career-card button').nth(2).click();assert.equal(await page.locator('#comparison .panel').count(),3);
await page.locator('#clearCompare').click();assert.match(await page.locator('#comparison').textContent(),/ยังไม่ได้เลือก/);
await page.locator('#reset').click(); await page.locator('#search').fill('zzzznotanoccupation');assert.equal(await page.locator('.career-card').count(),0);
await page.locator('#reset').click();await page.locator('#lang').click();assert.equal(await page.locator('html').getAttribute('lang'),'en');
await page.locator('#search').fill('15-2051.00');assert.equal(await page.locator('.career-card').count(),1);
await page.locator('.career-card a').click();assert.match(await page.locator('h1').textContent(),/Data Scientists/);
await page.goto('http://127.0.0.1:8765/privacy.html');assert.match(await page.locator('h1').textContent(),/Privacy/);
await page.goto('http://127.0.0.1:8765/sources.html');assert.match(await page.locator('h1').textContent(),/Sources/);
await page.goto('http://127.0.0.1:8765/terms.html');assert.match(await page.locator('h1').textContent(),/Terms/);
await page.goto('http://127.0.0.1:8765/');await page.waitForSelector('.career-card');
await page.screenshot({path:'/tmp/career-desktop.png'});
await page.setViewportSize({width:390,height:844});await page.screenshot({path:'/tmp/career-mobile.png'});
assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth>innerWidth),false);
assert.deepEqual(errors,[]);
console.log('PASS: dashboard, pagination, Thai/English search, category/zone filters, reset, compare limit/clear, no results, language toggle, detail pages, policies, responsive overflow and JavaScript errors');
}finally{await browser.close()}
})().catch(e=>{console.error(e);process.exit(1)});
