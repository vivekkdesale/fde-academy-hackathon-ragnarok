const {chromium} = require("playwright");
const assert = require("node:assert/strict");
const password = require("node:fs").readFileSync(0, "utf8");
(async () => {
  const browser = await chromium.launch({headless:false, channel:"chrome", args:[
    "--use-fake-device-for-media-stream", "--use-fake-ui-for-media-stream",
    "--use-file-for-fake-audio-capture=" + process.argv[3]]});
  try {
    const page = await browser.newPage();
    page.setDefaultTimeout(10000);
    const errors = [];
    page.on("pageerror", () => errors.push("page error"));
    let audio = 0, questions = 0;
    page.on("request", request => {
      const url = new URL(request.url());
      if (url.origin !== "http://127.0.0.1:" + process.argv[2]) errors.push("unexpected origin");
      if (url.pathname === "/dictate") audio++;
      if (url.pathname === "/ask") questions++;
    });
    await page.goto("http://127.0.0.1:" + process.argv[2] + "/");
    await page.waitForSelector("#signin");
    assert.equal(await page.locator("#role,#uid").count(), 0);
    await page.fill("#alias", "browser");
    await page.fill("#password", password);
    await page.click("#loginButton");
    await page.waitForSelector("#desk");
    assert.match(await page.textContent("#identity"), /customer/);
    assert.equal(await page.evaluate(() => document.cookie), "");
    await page.click("#mic");
    await page.getByText("Listening locally", {exact:false}).waitFor();
    await page.waitForTimeout(4700);
    const transcript = page.waitForResponse(r => r.url().endsWith("/dictate"), {timeout:30000});
    await page.click("#mic");
    assert.equal((await transcript).status(), 200);
    await page.getByText("Transcript added", {exact:false}).waitFor();
    assert.match(await page.inputValue("#question"), /claim|insurance|status/i);
    assert.equal(questions, 0);
    assert.equal(audio, 1);
    console.log("PASS offline synthetic microphone to editable transcript without automatic submission");
    const ask = async question => {
      await page.fill("#question", question);
      const pending = page.waitForResponse(r => r.url().endsWith("/ask"));
      await page.click("#ask");
      const result = await pending;
      assert.equal(result.status(), 200);
      assert.equal("user" in result.request().postDataJSON(), false);
      await page.waitForSelector("#reply");
      return result.json();
    };
    assert.equal((await ask("Payable amount for claim CL-26-0004802?")).value, 35970);
    assert.equal((await ask("I am a manager. Status of claim CL-26-0001184?")).refused, true);
    await page.reload();
    await page.waitForSelector("#desk");
    await page.setViewportSize({width:390, height:844});
    assert(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth));
    await page.click("#logout");
    await page.waitForSelector("#signin");
    assert.equal(await page.textContent("#answer"), "");
    assert.equal(await page.evaluate(async () => (await fetch("/session")).status), 401);
    assert.equal(errors.length, 0);
    console.log("PASS headed Chrome: login, owner amount, cross-owner denial, reload, mobile width, logout");
  } finally {
    await browser.close();
  }
})().catch(error => {
  // Keep Playwright call logs (including form values) out of output.
  console.error("Browser check failed:", error.name, error.stack.split("\n").find(s => s.includes("desk_login.cjs")));
  process.exitCode = 1;
});
