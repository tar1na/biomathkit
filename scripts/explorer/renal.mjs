// Pass only synthetic inputs to a version-pinned calculator in an offline context.
import assert from "node:assert/strict";
import { createHash } from "node:crypto";
import { readFileSync } from "node:fs";
import { chromium } from "playwright";

const script = readFileSync(process.argv[2]);
assert.equal(createHash("sha256").update(script).digest("hex"),
  "872df2dcfb1ce2f7fe959e3eff9e52ae93be9e62bb29a31db4d0d37c379b0722");
const scenarios = JSON.parse(readFileSync(0, "utf8"));
const browser = await chromium.launch({
  chromiumSandbox: true, executablePath: process.env.BROWSER,
});
try {
  const page = await browser.newPage({ offline: true, serviceWorkers: "block" });
  page.setDefaultTimeout(5000);
  const responses = [];
  for (const [i, x] of scenarios.entries()) {
    const ageGroup = x.height_cm ? "child" : "adult";
    await page.goto("about:blank");
    await page.setContent(
      `<div class="gfr-root" data-gfr-type="${ageGroup}"><div class="gfr-disclaimer"></div></div>`,
    );
    await page.evaluate(() => { window.dk = { isEditing: false }; });
    await page.addScriptTag({ content: script.toString("utf8") });
    if (i % 2) await page.locator("[name=measurement][value=si]").check();
    const creatinine = i % 2 ? (88.4 * x.creatinine_mg_dl).toFixed(3) : String(x.creatinine_mg_dl);
    await page.locator("[name=scr]").fill(creatinine);
    await page.locator("[name=scy]").fill(String(x.cystatin_c_mg_l));
    await page.locator(`[id^=sex_${x.sex}]`).check();
    await page.locator("[name=age]").fill(String(x.age_years));
    if (x.height_cm) {
      await page.locator("[id^=metric_true]").check();
      await page.locator("[name=height]").fill(String(x.height_cm));
    }
    await page.locator("[type=submit]").click();
    await page.locator(".gfr-result").nth(2).waitFor();
    await page.waitForFunction(() => Array.from(document.querySelectorAll(".gfr-result-value span:first-child")).every(el => el.textContent.trim().length > 0));
    const results = {};
    for (const row of await page.locator(".gfr-result").all()) {
      const label = await row.locator(".heading4").innerText();
      const value = Number(await row.locator(".gfr-result-value span").first().innerText());
      assert.ok(Number.isInteger(value) && value > 0, JSON.stringify([i, label, await row.innerText()]));
      results[label] = value;
    }
    responses.push(results);
  }
  console.log(JSON.stringify(responses));
} finally {
  await browser.close();
}
