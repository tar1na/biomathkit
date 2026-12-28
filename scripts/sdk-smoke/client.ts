import assert from "node:assert/strict";
import createClient from "openapi-fetch";
import type { paths } from "./schema.d.ts";

const baseUrl = process.env.BIOMATHKIT_URL ?? "http://127.0.0.1:8000";
const client = createClient<paths>({ baseUrl });
const { data: catalog } = await client.GET("/v2/calculators");
assert.ok(catalog?.some((entry) => entry.id === "bmi"));
const { data: answer } = await client.POST("/v2/calculate/bmi", {
  body: { age_years: 35, height_cm: 175, weight_kg: 70 },
});
assert.equal(answer?.result.category, "normal");
assert.ok(Math.abs((answer?.result.bmi_kg_m2 ?? 0) - 70 / 1.75 ** 2) < 1e-10);
const { data: batch } = await client.POST("/v2/batch", {
  body: [{ calculator: "bmi", inputs: {} }],
});
assert.ok(batch && "error" in batch[0] && batch[0].error.code === "invalid_inputs");

assert.equal(answer?.quality.complete, true);
const { data: meal } = await client.POST("/v2/calculate/meal-nutrients", {
  body: {items:[
    {id:"a",weight_g:150,basis:"per_100g",nutrients:{energy_kcal:160,fiber_g:4}},
    {id:"b",weight_g:50,basis:"consumed",nutrients:{energy_kcal:60}},
  ]}
});
assert.equal(meal?.result.amounts.energy_kcal, 300);
assert.equal(meal?.result.amounts.fiber_g, null);
assert.equal(meal?.quality.complete, false);

const { data: lab } = await client.POST("/v2/calculate/lab-conversion", {
  body: { analyte: "creatinine", unit: "mg/dL", target: "si", value: 1.1 },
});
assert.equal(lab?.result.observation.value, 97.24);
assert.equal(lab?.result.observation.unit, "µmol/L");

const { data: energy } = await client.POST("/v2/calculate/resting-energy-ffm", {
  body: { age_years: 48, weight_kg: 80, body_fat_percent: 10 },
});
assert.equal(energy?.result.fat_free_mass_kg, 72);
assert.equal(energy?.result.kcal_day, 1925.2);
const { data: water } = await client.POST("/v2/calculate/efsa-water", {
  body: { age_years: 35, sex: "female", stage: "standard" },
});
assert.equal(water?.result.total_water_ml_day, 2000);
const { data: heart } = await client.POST("/v2/calculate/framingham-heart-age", {
  body: {
    age_years: 45, sex: "male", systolic_mmhg: 110, total_cholesterol_mg_dl: 160, hdl_mg_dl: 58,
    bp_treatment: false, smoker: false, diabetes: false, prior_cvd: false,
  },
});
assert.equal(heart?.result.heart_age_years, 37);
assert.equal(heart.result.ten_year_percent.toFixed(1), "3.1");
