const { chromium } = require("playwright");
const { pathToFileURL } = require("node:url");
const { join } = require("node:path");
const assert = require("node:assert/strict");
(async () => {
  const browser = await chromium.launch();
  try {
    for (const width of [1440, 375]) {
      const page = await browser.newPage({ viewport: { width, height: 900 } });
      page.setDefaultTimeout(3000);
      const errors = [];
      page.on("pageerror", (e) => {
        console.log(e);
        errors.push(e);
      });
      page.on("console", (e) => {
        if (e.type() === "error") errors.push(e.text());
      });
      await page.goto(
        width === 375 && process.argv[2]
          ? process.argv[2]
          : pathToFileURL(join(__dirname, "index.html")).href,
      );
      const act = async (a) =>
        page
          .locator('[data-act="' + a + '"]')
          .first()
          .click();
      const set = async (k, v) =>
        page
          .locator('[data-set="' + k + '"]')
          .first()
          .selectOption(v);
      const check = async () => {
        if (
          await page.evaluate(
            () => document.documentElement.scrollWidth > innerWidth,
          )
        )
          throw Error("overflow " + width);
      };
      await check();
      await page.locator("summary").first().click();
      await check();
      await act("focusHead:1:3:2");
      await act("theme");
      await act("map");
      await check();

      await act("detail");
      await act("head:Head 2");
      await act("phase");
      await act("sub:Trace");
      await act("phase");
      await act("mode:Live model");
      await act("view:Train");
      await check();
      await set("size", "4");
      await act("batch");
      await act("sample:2");
      await act("view:Explore");
      await act("view:Train");
      await act("back");
      await check();
      await act("update");
      assert.equal(await page.evaluate(() => m.t), 1);
      await act("view:Generate");
      await act("append");
      await act("append");
      await act("cache");
      await act("append");
      await check();
      await act("view:Lab");
      await check();
      await act("spotlight");
      await page.locator("#modal input").first().fill("1.5");
      await act("close");
      await act("type:Both");
      await act("settings");
      await set("width", "4");
      await set("layers", "1");
      await act("apply");
      await page.evaluate(() => {
        for (let i = 0; i < graph.stages.length; i++) {
          action("step:" + i);
          action("phase");
          action("phase");
        }
      });
      await act("view:Train");
      await set("size", "1");
      await act("train");
      await page.waitForFunction(() => !training, null, { timeout: 30000 });
      assert.equal(await page.evaluate(() => m.t), 100);
      await act("view:Explore");
      await act("start");
      await set("speed", "4×");
      await act("play");
      await page.waitForFunction(() => view === "Train", null, {
        timeout: 40000,
      });
      await act("update");
      assert.equal(await page.evaluate(() => m.t), 101);
      await act("view:Explore");
      await act("new");
      await act("swap");
      await act("edit");
      await act("ticket");
      await act("settings");
      await act("save");
      await act("settings");
      await act("restore");
      await check();
      assert.deepEqual(errors, []);
      console.log(width, "passed");
      await page.close();
    }
  } finally {
    await browser.close();
  }
})();
