import { test } from "node:test";
import assert from "node:assert/strict";
import { chromium } from "playwright";
import { AxeBuilder } from "@axe-core/playwright";
import { pathToFileURL } from "node:url";
import { resolve } from "node:path";

const url =
  process.env.EXPLORER_URL ||
  pathToFileURL(resolve("../../docs/index.html")).href;
for (const [width, scheme] of [
  [1280, "light"],
  [820, "dark"],
  [390, "dark"],
  [320, "light"],
]) {
  test(`explorer at ${width}px`, async () => {
    const browser = await chromium.launch({
      executablePath: process.env.BROWSER,
    });
    try {
      const context = await browser.newContext({
        viewport: { width, height: 820 },
        colorScheme: scheme,
        hasTouch: width < 768,
        isMobile: width < 768,
      });
      const page = await context.newPage();
      const errors = [];
      page.on("pageerror", (err) => errors.push(err.message));
      page.setDefaultTimeout(10000);
      await page.goto(url + "#lipid-panel");
      const get = (selector) => page.locator(selector);
      const query = get("#query");
      const category = get("#category");
      const scenario = get("#scenario");
      const count = get("#count");
      await query.waitFor();
      assert.equal(
        await get("header .website").getAttribute("href"),
        "https://biomathkit.com/",
      );
      assert.equal(await query.getAttribute("data-slot"), "input");
      assert.equal(await category.getAttribute("data-slot"), "select-trigger");
      assert.equal(await scenario.getAttribute("data-slot"), "select-trigger");
      assert.equal(await count.textContent(), "74 / 74");
      const overflow = async () =>
        assert.equal(
          await page.evaluate(
            () => document.documentElement.scrollWidth > innerWidth,
          ),
          false,
        );
      await overflow();
      if (width === 390 || width === 1280) {
        const audit = await new AxeBuilder({ page })
          .withTags(["wcag2a", "wcag2aa", "wcag21a", "wcag21aa"])
          .analyze();
        assert.deepEqual(
          audit.violations.map((v) => [v.id, v.nodes.map((n) => n.target)]),
          [],
        );
      }
      const before = await category.boundingBox();
      if (width < 768) await category.tap();
      else await category.click();
      const list = page.getByRole("listbox");
      await list.waitFor();
      const after = await category.boundingBox();
      assert.equal(before.x, after.x);
      assert.equal(before.width, after.width);
      const box = await list.boundingBox();
      assert(box.x >= 0 && box.x + box.width <= width + 1);
      await page.getByRole("option", { name: "Food", exact: true }).click();
      await get("#count").getByText("12 / 74", { exact: true }).waitFor();
      await query.fill("nutrient-density");
      await get("#count").getByText("1 / 74", { exact: true }).waitFor();
      await query.press("Enter");
      await page.waitForURL((uri) => uri.hash === "#nutrient-density");
      await get("#scenario").waitFor({ state: "detached" });
      await query.fill("nothing-matches-this");
      await page.getByRole("button", { name: "Clear filters" }).click();
      assert.equal(await query.inputValue(), "");
      assert.equal(await count.textContent(), "74 / 74");
      await get('#tour a[href="#lipid-panel"]').click();
      await scenario.focus();
      await page.keyboard.press("Enter");
      await list.waitFor();
      await get("[role=option]:focus").getByText("Friedewald").waitFor();
      await page.keyboard.press("ArrowDown");
      await get("[role=option]:focus").getByText("Sampson–NIH").waitFor();
      await page.keyboard.press("Enter");
      await get("#reading")
        .getByText(/154\.18/)
        .waitFor();
      await scenario.click();
      await page.getByRole("option", { name: "Martin–Hopkins" }).click();
      await get("#reading")
        .getByText(/163\.85/)
        .waitFor();
      await get('#tour a[href="#meal-nutrients"]').click();
      await get("#reading")
        .getByText(/Total unknown/)
        .waitFor();
      await scenario.click();
      await page
        .getByRole("option", { name: "Fiber reported as zero" })
        .click();
      await get("#reading")
        .getByText(/6 g total/)
        .waitFor();
      await scenario.click();
      await page.keyboard.press("Escape");
      await list.waitFor({ state: "hidden" });
      await get('#tour a[href="#sleep-variability"]').click();
      await scenario.waitFor({ state: "detached" });
      await overflow();
      if (width < 768) {
        await get("#browse").click();
        assert.equal(await get("#index a").count(), 74);
        await get("#browse").click();
        assert.equal(await get("#index").isVisible(), false);
      }
      assert.deepEqual(errors, []);
    } finally {
      await browser.close();
    }
  });
}
