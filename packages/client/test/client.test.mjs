import test from "node:test";
import assert from "node:assert/strict";
import { inspect } from "node:util";
import { API_VERSION, BioMathKit, BioMathKitError, CALCULATORS, isCalculatorId } from "@biomathkit/client";

const bmi = { calculator: "bmi", inputs: { age_years: 35, height_cm: 175, weight_kg: 70 } };
const sample = {
  calculator: "bmi", method: "quetelet", method_version: "1.0.0",
  result: { bmi_kg_m2: 22.8571428571, category: "normal" },
  quality: { complete: true, missing_inputs: [], estimated_inputs: [] },
  evidence: { type: "published_equation", references: ["cdc-adult"], datasets: {} },
  warnings: [], notes: [],
};
const make = (fetch, options = {}) => new BioMathKit({
  baseUrl: "https://service.test/health/", apiKey: "test-key", fetch, ...options,
});

test("standard inventory, no specialist routes or server defaults", async () => {
  assert.equal(API_VERSION, "3.1.0");
  assert.equal(new Set(CALCULATORS).size, 117);
  assert.ok(Object.isFrozen(CALCULATORS));
  for (const id of ["efsa-water", "resting-energy-ffm", "framingham-heart-age"]) assert.ok(isCalculatorId(id));
  assert.ok(!isCalculatorId("fena"));
  for (const baseUrl of ["http://untrusted.test", "file:///tmp", "https://token@service.test", "https://service.test/x?a=b", "https://service.test/#key", "relative"]) {
    assert.throws(() => make(undefined, { baseUrl }), BioMathKitError);
  }
  assert.throws(() => make(undefined, { apiKey: "" }), BioMathKitError);
  for (const bad of [12, "one\ntwo", "bad\u2603"]) {
    assert.throws(() => make(undefined, { apiKey: bad }), { code: "invalid_configuration" });
  }
  for (const suffix of ["?", "#"]) {
    assert.throws(() => make(undefined, { baseUrl: "https://service.test/" + suffix }), BioMathKitError);
  }
  assert.throws(() => make(undefined, { timeoutMs: 0 }), BioMathKitError);
  assert.doesNotThrow(() => new BioMathKit({ baseUrl: "http://127.0.0.1:8000" }));
  assert.doesNotThrow(() => make(undefined, { baseUrl: "http://internal:8000", trustedHttpOrigin: "http://internal:8000" }));
  assert.throws(() => make(undefined, { baseUrl: "http://internal:8001", trustedHttpOrigin: "http://internal:8000" }));
  const c = make(() => assert.fail("should not fetch"));
  await assert.rejects(c.describe("../bmi"), { code: "unknown_calculator" });
  await assert.rejects(c.calculate("fena", {}), { code: "unknown_calculator" });
  assert.doesNotMatch(JSON.stringify(c) + inspect(c), /test-key|service\.test/);
});

test("never follows redirects or leaks server text or bearer credentials in errors", async () => {
  const c = make(async (url, init) => {
    assert.equal(url, "https://service.test/health/v2/calculate/bmi");
    assert.equal(init.redirect, "error");
    assert.equal(init.cache, "no-store");
    assert.equal(init.headers.Authorization, "Bearer test-key");
    assert.deepEqual(JSON.parse(init.body), bmi.inputs);
    return new Response("sensitive", { status: 401 });
  });
  await assert.rejects(c.calculate("bmi", bmi.inputs), e =>
    e instanceof BioMathKitError && e.status === 401 && e.code === "http_401" && !/test-key|sensitive/.test(e.message));
  const fail = make(async () => { throw new Error("sensitive"); });
  await assert.rejects(fail.calculate("bmi", bmi.inputs), { message: "BioMathKit: unavailable" });
});

test("deduplicates within one call, separates results and preserves partial results", async () => {
  let calls = 0;
  let counters;
  const c = make(async (_, { body }) => {
    calls++;
    assert.deepEqual(JSON.parse(body), [bmi, { calculator: "bmi", inputs: {} }]);
    return Response.json([sample, { error: { code: "invalid_inputs", detail: "private" } }]);
  }, { onBatch: stats => { counters = stats; } });
  const jobs = [bmi, { calculator: "bmi", inputs: {} }, bmi];
  const outputs = await c.batch(jobs);
  assert.deepEqual(outputs, [sample, { error: { code: "invalid_inputs" } }, sample]);
  outputs[0].result.category = "changed";
  assert.deepEqual(outputs[2], sample);
  await c.batch(jobs);
  assert.equal(calls, 2);
  assert.deepEqual(Object.keys(counters).sort(), ["elapsedMs", "failed", "incomplete", "requested", "unique"]);
  assert.deepEqual([counters.requested, counters.unique, counters.failed], [3, 2, 1]);
  assert.deepEqual(await c.batch([]), []);
});

test("validates returned method envelopes, result keys, byte limits and order", async () => {
  for (const item of [
    { ...sample, calculator: "efsa-water" }, { ...sample, warnings: null },
    { ...sample, result: {} }, { ...sample, result: { bmi_kg_m2: "22", category: "normal" } },
    { error: { code: "secret123" } }, null,
  ]) {
    const c = make(async url => Response.json(url.endsWith("/batch") ? [item] : item));
    assert.deepEqual(await c.batch([bmi]), [{ error: { code: "invalid_response" } }]);
    await assert.rejects(c.calculate("bmi", bmi.inputs), { code: "invalid_response" });
  }
  for (const broken of ["[]", "not-json", " ".repeat(4194305)]) {
    const c = make(async () => new Response(broken));
    assert.deepEqual(await c.batch([bmi]), [{ error: { code: "invalid_response" } }]);
  }
});

test("rejects malformed entries locally, enforces UTF-8 bytes and the 100-item limit", async () => {
  const sizes = [];
  const c = make(async (_, { body }) => {
    const rows = JSON.parse(body);
    sizes.push(rows.length);
    assert.ok(Buffer.byteLength(body) <= 1048576);
    return Response.json(rows.map(r => ({ ...sample, calculator: r.calculator })));
  });
  const cyclic = {};
  cyclic.loop = cyclic;
  const jobs = [null, { calculator: "bmi", inputs: cyclic }, { calculator: "bmi", inputs: { age_years: NaN } },
    { calculator: "bmi", inputs: { text: "ä".repeat(524288) } },
    ...Array.from({ length: 101 }, (_, n) => ({ calculator: "bmi", inputs: { weight_kg: n + 1 } })),
    ...["ä", "Ü"].map(letter => ({ calculator: "bmi", inputs: { text: letter.repeat(300000) } }))];
  const results = await c.batchRaw(jobs);
  assert.deepEqual(results.slice(0, 4).map(x => x.error.code), ["invalid_inputs", "invalid_inputs", "invalid_inputs", "too_large"]);
  assert.deepEqual(sizes, [100, 2, 1]);
  assert.equal(results.length, jobs.length);
});

test("honors abort signals and stops on auth, overload or rate limiting", async () => {
  const jobs = Array.from({ length: 201 }, (_, n) => ({ ...bmi, inputs: { ...bmi.inputs, weight_kg: n + 1 } }));
  for (const status of [401, 403, 429, 503]) {
    let count = 0;
    const c = make(async () => { count++; return new Response("", { status }); });
    const output = await c.batch(jobs);
    assert.equal(count, 1);
    assert.ok(output.every(r => r.error.code === "http_" + status));
    await assert.rejects(c.calculate("bmi", bmi.inputs, { signal: AbortSignal.abort() }), { code: "unavailable" });
    assert.equal(count, 1);
  }
});

test("isolates optimizers, permits ordinary calls and cancels while queued", async () => {
  const pending = Promise.withResolvers();
  const requests = [];
  const c = make(async (url, { body }) => {
    const single = !url.endsWith("/batch");
    const rows = single ? [{ calculator: url.split("/").pop() }] : JSON.parse(body);
    const ids = rows.map(r => r.calculator);
    requests.push(ids);
    assert.ok(ids.filter(id => id.endsWith("optimization")).length <= 1);
    if (ids.includes("diet-optimization")) await pending.promise;
    return Response.json(single ? sample : rows.map(row => ({ ...sample, calculator: row.calculator })));
  });
  const job = { calculator: "diet-optimization", inputs: {} };
  const solve = c.batchRaw([job, { calculator: "meal-plan-optimization", inputs: {} }]);
  const controller = new AbortController();
  const queued = c.batchRaw([job], { signal: controller.signal });
  await c.calculate("bmi", bmi.inputs);
  controller.abort();
  assert.deepEqual(await queued, [{ error: { code: "unavailable" } }]);
  assert.equal(requests.length, 2);
  pending.resolve();
  await solve;
  assert.equal(requests.length, 3);
});

test("discovery is local to public metadata, excludes specialists and protects the description cache", async () => {
  const row = { id: "bmi", aliases: ["body mass index"], specialist: false, category: "anthropometry", method: "quetelet",
    populations: ["adult"], min_years: 20, max_years_exclusive: 125, references: ["cdc-adult"], result_units: {},
    population: "adult", reference_files: [], method_version: "1.0", formula: "mass / height²",
    limitations: "", evidence_type: "published_equation", primary_reference: "cdc-adult" };
  let detailCalls = 0;
  const c = make(async (url, init) => {
    assert.equal(init.headers.Authorization, undefined);
    assert.doesNotMatch(url, /body.mass|age_years/);
    if (url.endsWith("/bmi")) {
      detailCalls++;
      return Response.json({ ...row, inputs: { age: "required" }, outputs: {} });
    }
    return Response.json([row, { ...row, id: "fena", specialist: true }]);
  });
  assert.deepEqual(await c.discover({ query: "body mass", age_years: 40, population: "adult" }), [row]);
  assert.deepEqual(await c.discover({ age_years: 19 }), []);
  assert.deepEqual(await c.discover({ reference: "unlisted" }), []);
  (await c.describe("bmi")).inputs.age = "changed";
  assert.equal((await c.describe("bmi")).inputs.age, "required");
  assert.equal(detailCalls, 1);
  const incomplete = make(async () => Response.json({ ...row, method_version: null, inputs: {}, outputs: {} }));
  await assert.rejects(incomplete.describe("bmi"), { code: "invalid_response" });
});
