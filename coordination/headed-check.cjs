const {chromium} = require('playwright');
const assert = require('node:assert/strict');
(async () => {
  const browser = await chromium.launch({headless:false, channel:'chrome'});
  try {
    const page = await browser.newPage({viewport:{width:1440,height:970}});
    page.setDefaultTimeout(12000);
    const errors = [];
    page.on('pageerror', e=>errors.push(e.message));
    await page.goto('http://127.0.0.1:18741/');
    await page.locator('#question').waitFor();
    await page.screenshot({path:'screenshots/desk.png',fullPage:true});
    async function ask(role,id,q) {
      await page.selectOption('#role',role);
      await page.fill('#uid',id);
      await page.fill('#question',q);
      const response = page.waitForResponse(r=>r.url().endsWith('/ask'));
      await page.click('#ask');
      const result = await (await response).json();
      await page.locator('#reply').waitFor();
      assert.equal(await page.textContent('#answer'),result.answer);
      return result;
    }
    const q='Work out the payable amount on claim CL-26-0004802 under the policy terms.';
    const b=await ask('claims_executive','ST-003',q);
    assert.equal(b.value,35970);
    assert.match(await page.textContent('#sources'),/clause C8/);
    assert(await page.isEnabled('#speak'));
    console.log('B4 and citation PASS. Dictation control enabled:',await page.isEnabled('#mic'));
    await page.screenshot({path:'screenshots/payable.png',fullPage:true});
    await page.click('#clear');
    assert.equal(await page.inputValue('#question'),'');
    assert(await page.isHidden('#reply'));
    await page.setViewportSize({width:390,height:844});
    const denied=await ask('customer','CU-10967',q);
    assert.equal(denied.refused,true);
    assert.equal(denied.value,null);
    assert(!/35,?970/.test(await page.textContent('#answer')));
    assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
    await page.screenshot({path:'screenshots/refusal-mobile.png',fullPage:true});
    assert.deepEqual(errors,[]);
    console.log('Clear session, mobile fit, cross-customer refusal PASS');
  } finally {await browser.close();}
})().catch(e=>{console.error(e);process.exitCode=1});
