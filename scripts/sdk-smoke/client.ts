import assert from "node:assert/strict";
import createClient from "openapi-fetch";
import type { paths } from "./schema.d.ts";

const baseUrl = process.env.BIOMATHKIT_URL ?? "http://127.0.0.1:8000";
const client = createClient<paths>({ baseUrl });
const { data: catalog } = await client.GET("/v1/calculators");
assert.ok(catalog?.some((entry) => entry.id === "bmi"));
const { data: answer } = await client.POST("/v1/calculate/bmi", {
  body: { age_years: 35, height_cm: 175, weight_kg: 70 },
});
assert.equal(answer?.result.category, "normal");
assert.ok(Math.abs((answer?.result.bmi_kg_m2 ?? 0) - 70 / 1.75 ** 2) < 1e-10);
const { data: batch } = await client.POST("/v1/batch", {
  body: [{ calculator: "bmi", inputs: {} }],
});
assert.ok(batch && "error" in batch[0] && batch[0].error.code === "invalid_inputs");
