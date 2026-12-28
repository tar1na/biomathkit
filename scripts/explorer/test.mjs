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
      assert.equal(await count.textContent(), "117 / 117");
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
      await get("#count").getByText("12 / 117", { exact: true }).waitFor();
      await query.fill("nutrient-density");
      await get("#count").getByText("1 / 117", { exact: true }).waitFor();
      await query.press("Enter");
      await page.waitForURL((uri) => uri.hash === "#nutrient-density");
      await get("#scenario").waitFor({ state: "detached" });
      await query.fill("nothing-matches-this");
      await page.getByRole("button", { name: "Clear filters" }).click();
      assert.equal(await query.inputValue(), "");
      assert.equal(await count.textContent(), "117 / 117");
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
        assert.equal(await get("#index a").count(), 117);
        await get("#browse").click();
        assert.equal(await get("#index").isVisible(), false);
      }
      for (const [term, slug, field, expected] of [
        ["Katch–McArdle", "resting-energy-ffm", "kcal_day", 1925.2],
        ["vascular age", "framingham-heart-age", "heart_age_years", 37],
        ["EFSA total water", "efsa-water", "total_water_ml_day", 2000],
      ]) {
        await query.fill(term);
        await get("#count").getByText("1 / 117", { exact: true }).waitFor();
        await get(`#index a[href="#${slug}"]`).click();
        await page.waitForURL((uri) => uri.hash === "#" + slug);
        await get("#path code").getByText("/v2/calculate/" + slug, { exact: true }).waitFor();
        const response = JSON.parse(await get("#output").textContent());
        assert.equal(response.result[field], expected);
        await overflow();
      }
      assert.deepEqual(errors, []);
    } finally {
      await browser.close();
    }
  });
}

const benchmark =
  process.env.BENCHMARK_URL ||
  pathToFileURL(resolve("../../docs/benchmark-explorer.html")).href;
for (const [width, colorScheme] of [
  [1280, "light"],
  [820, "dark"],
  [390, "dark"],
  [320, "light"],
]) {
  test(`benchmark filters at ${width}px`, async () => {
    const browser = await chromium.launch({
      executablePath: process.env.BROWSER,
    });
    try {
      const context = await browser.newContext({
        viewport: { width, height: 812 },
        colorScheme,
        hasTouch: width < 768,
        isMobile: width < 768,
      });
      const page = await context.newPage();
      const errors = [];
      page.on("pageerror", (e) => errors.push(e.message));
      page.setDefaultTimeout(5000);
      await page.goto(benchmark);
      const get = (selector) => page.locator(selector);
      const category = page.getByRole("combobox", { name: "Question type" });
      await category.waitFor();
      assert.equal(await get('[data-slot="select-trigger"]').count(), 4);
      assert.equal(
        await page.getByRole("searchbox").getAttribute("data-slot"),
        "input",
      );
      assert.equal(await get("select").count(), 0);
      const noOverflow = async () =>
        assert(
          await page.evaluate(
            () => document.documentElement.scrollWidth <= innerWidth + 1,
          ),
        );
      await noOverflow();
      const original = await category.boundingBox();
      if (width < 768) await category.tap();
      else await category.press("Enter");
      const list = page.getByRole("listbox");
      await list.waitFor();
      const box = await list.boundingBox();
      assert(box.x >= 0 && box.x + box.width <= width + 1);
      const after = await get("#group").boundingBox();
      assert.equal(after.x, original.x);
      assert.equal(after.width, original.width);
      await page
        .getByRole("option", { name: "Unit conversions", exact: true })
        .click();
      await get("#count")
        .filter({ hasText: /39 shared/ })
        .waitFor();
      await get("#basis").press("Enter");
      await list.waitFor();
      await get('[role="option"]:focus')
        .filter({ hasText: "Shared by all models" })
        .waitFor();
      await page.keyboard.press("ArrowDown");
      await get('[role="option"]:focus')
        .filter({ hasText: "All paired per model" })
        .waitFor();
      await page.keyboard.press("Enter");
      await get("#count")
        .filter({ hasText: /Paired questions per model/ })
        .waitFor();
      await get("#overview button").first().click();
      await get("#model").getByText("GPT-6.2 Sol").waitFor();
      await get("#model").click();
      await page.getByRole("option", { name: "Claude Opus 5.5" }).click();
      assert.match(await get("#overview tr.chosen th").innerText(), /Claude/);
      await get("#filter").click();
      await page.getByRole("option", { name: "Invalid model output" }).click();
      await get("#filter").click();
      await page.getByRole("option", { name: "All replies" }).click();
      await get("#search").fill("L007");
      await get("#hits")
        .filter({ hasText: /^1 question/ })
        .waitFor();
      await get("#items summary").first().click();
      await get("#items .question").waitFor();
      await noOverflow();
      if (width === 390 || width === 1280) {
        const audit = await new AxeBuilder({ page })
          .withTags(["wcag2a", "wcag2aa", "wcag21a", "wcag21aa"])
          .analyze();
        assert.deepEqual(
          audit.violations.map((v) => [v.id, v.nodes.map((n) => n.target)]),
          [],
        );
      }
      await page.goto(benchmark + "#L010");
      await get("#items details[open] .question")
        .filter({ hasText: /vitamin/i })
        .waitFor();
      assert.equal(await get("#search").inputValue(), "L010");
      assert.deepEqual(errors, []);
    } finally {
      await browser.close();
    }
  });
}
