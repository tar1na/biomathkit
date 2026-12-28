import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { BioMathKit, API_VERSION, CALCULATORS } from "@biomathkit/client";

const { baseUrl, apiKey, version, examples } = JSON.parse(readFileSync(0, "utf8"));
assert.equal(new URL(baseUrl).hostname, "127.0.0.1");
const client = new BioMathKit({ baseUrl, apiKey, timeoutMs: 30000 });
assert.equal(API_VERSION, version);
assert.deepEqual(await client.health(), { status: "ready", version });
const catalog = await client.discover();
assert.deepEqual(catalog.map(row => row.id).sort(), CALCULATORS);
assert.deepEqual((await client.discover("Katch–McArdle")).map(row => row.id), ["resting-energy-ffm"]);
assert.equal((await client.discover({ query: "vascular age", age_years: 29 })).length, 0);
const first = examples[0];
await assert.rejects(new BioMathKit({ baseUrl }).calculate(first.calculator, first.inputs), { status: 401 });
for (const { calculator, inputs, expected } of examples) {
  const detail = await client.describe(calculator);
  assert.equal(detail.id, calculator);
  assert.equal(detail.method, expected.method);
  assert.deepEqual(detail.references, expected.evidence.references);
  assert.deepEqual(await client.calculate(calculator, inputs), expected, calculator);
}
const rows = examples.map(({ calculator, inputs }) => ({ calculator, inputs }));
const replies = await client.batch([...rows, { calculator: "bmi", inputs: {} }, rows[0]]);
assert.deepEqual(replies.slice(0, rows.length), examples.map(row => row.expected));
assert.deepEqual(replies.at(-2), { error: { code: "invalid_inputs" } });
assert.deepEqual(replies.at(-1), first.expected);
const claim = { calculator: "bmi", inputs: { age_years: 35, height_cm: 175, weight_kg: 70 },
  field: "bmi_kg_m2", reported_unit: "kg/m²", decimals: 2, reported_value: 22.86 };
const answer = await client.verify(claim);
assert.equal(answer.result.matches, true);
assert.equal(answer.result.unit_checked, true);
assert.equal((await client.verify({ ...claim, reported_value: 23 })).result.matches, false);
console.log(CALCULATORS.length, "standard calculators,", examples.length,
  "reference cases through single and batch calls, plus discovery, verification and authentication passed.");
