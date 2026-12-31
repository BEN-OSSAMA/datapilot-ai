const { chromium } = require("playwright");
const assert = require("node:assert/strict");
const fs = require("node:fs");
async function smoke() {
  const browser = await chromium.launch({ executablePath: process.env.CHROMIUM_PATH });
  try {
    const page = await browser.newPage();
    await page.route("http://localhost:8000/api/**", (route) =>
      route.continue({
        url: route.request().url().replace("localhost:8000", "localhost:8107"),
      }),
    );
    const errors = [];
    page.on("crash", () => console.error("Page crashed"));
    page.on("response", (r) => {
      if (r.url().includes("/api/")) console.log(r.url(), r.status());
    });
    page.on("pageerror", (err) => {
      errors.push(err.message);
      console.error(err.message);
    });
    page.on("console", (msg) => {
      if (msg.type() === "error") console.error(msg.text().slice(0, 200));
    });
    page.setDefaultTimeout(10000);
    await page.goto("http://localhost:3107");
    const click = (text) =>
      page.getByText(text, { exact: true }).first().click();
    try {
      await click("Explore synthetic orders");
      await page.getByText("Measures", { exact: true }).waitFor();
      await click("Data explorer");
      await page.getByText("Column profile").waitFor();
      await click("Forecast");
      await click("Run backtest");
      await page.getByText("Final 10 one-step forecasts").waitFor();
      await click("AI analyst");
      await page.getByLabel("Question").fill("Total?");
      await click("Ask analyst");
      await page.getByText(/SAP AI Core is disabled/).waitFor();
      await click("Decision center");
      await page.getByLabel("Decision", { exact: true }).fill("Review orders");
      await click("Save report");
      await page.getByText(/^Saved 20/).waitFor();
      await page.getByLabel("Decision", { exact: true }).fill("Unstored");
      await click("Load latest report");
      await page.getByText(/^Loaded 20/).waitFor();
      assert.equal(await page.getByLabel("Decision", { exact: true }).inputValue(), "Review orders");
      const download = page.waitForEvent("download");
      await click("Download evidence report");
      const report = JSON.parse(fs.readFileSync(await (await download).path()));
      assert.equal(report.evidence.rows, 70);
      assert.equal(report.forecast.holdout.length, 3);
      assert.equal(report.decision, "Review orders");
      assert(!("preview" in report.evidence));
      await page.setViewportSize({ width: 390, height: 840 });
      await page
        .locator("input[type=file]")
        .setInputFiles("apps/web/public/sample.csv");
      await page.getByText("Measures", { exact: true }).waitFor();
      assert(
        await page.evaluate(
          () => document.documentElement.scrollWidth <= innerWidth,
        ),
      );
      assert.deepEqual(errors, []);
      console.log("PASS browser");
    } catch (err) {
      console.error(String(err));
      console.error((await page.locator("body").innerText()).slice(0, 500));
      throw err;
    }
  } finally {
    await browser.close();
  }
}
smoke().catch((e) => {
  console.error(e);
  process.exitCode = 1;
});
