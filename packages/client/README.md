# @biomathkit/client

Use BioMathKit from a Node.js server with autocomplete for each calculator’s inputs and results. The SDK calls your [BioMathKit HTTP service](https://github.com/tar1na/biomathkit/blob/main/deploy/README.md). Python runs the methods and controls the reference data. The npm package has no runtime dependencies.

SDK 1.0 targets the 117 standard calculators in BioMathKit 3.1.0. It uses the service’s `/v2` routes. SDK and engine versions are independent.

## Install

```sh
npm install @biomathkit/client
```

Use Node.js 22.14 or newer. Set `BIOMATHKIT_URL` to the service root, including any reverse proxy prefix, without `/v2`. Set `BIOMATHKIT_API_KEY` to a client bearer key. Keep these settings on the server. In Next.js, import the client in a server module and keep the key out of `NEXT_PUBLIC_*` variables.

For a local test with [uv](https://docs.astral.sh/uv/), run the API in a separate terminal.

```sh
uvx --python 3.13 --from 'biomathkit[api]==3.1.0' biomathkit serve --host 127.0.0.1 --port 8000
```

Set `BIOMATHKIT_URL=http://127.0.0.1:8000` for this example. An unauthenticated loopback server can omit the key. Some calculators require [additional reference files](https://github.com/tar1na/biomathkit/blob/main/docs/usage.md) on the server.

## Calculate

Create one client per service and reuse it across requests. All examples use synthetic data.

```ts
import { BioMathKit, API_VERSION } from "@biomathkit/client";

const baseUrl = process.env.BIOMATHKIT_URL;
if (!baseUrl) throw new Error("Set BIOMATHKIT_URL");
const bio = new BioMathKit({ baseUrl, apiKey: process.env.BIOMATHKIT_API_KEY });

const service = await bio.health();
console.log(service.version, API_VERSION); // Running engine and SDK reference version
const inputs = { age_years: 35, height_cm: 175, weight_kg: 70 };
const answer = await bio.calculate("bmi", inputs);
console.log(answer.result.bmi_kg_m2.toFixed(2)); // 22.86
```

Keep `method`, `method_version`, `evidence`, `quality`, `warnings` and `notes` with the result. Inspect `quality.complete`, missing inputs and estimated inputs before using an estimate. Preserve the unrounded result and original units for reproducibility.

## Discover methods and verify a value

```ts
const methods = await bio.discover({ query: "body mass", age_years: 35 });
const detail = await bio.describe("bmi");
console.log(detail.inputs, detail.result_units, detail.limitations);

const check = await bio.verify({
  calculator: "bmi", inputs, field: "bmi_kg_m2",
  reported_value: 22.86, reported_unit: "kg/m²", decimals: 2,
});
console.log(check.result.matches, check.result.unit_checked); // true true
```

Discovery filters the standard catalog locally. The SDK exports `CALCULATORS`, `isCalculatorId`, `CalculatorId`, `Inputs<"bmi">`, `Result<"bmi">` and `Output<"bmi">`. The API validates values and method-specific constraints. Verification replays a reported result against the same engine. It cannot establish independent scientific validity or replay an optimizer.

## Batch calculations

```ts
const [mass, water] = await bio.batch([
  { calculator: "bmi", inputs },
  { calculator: "efsa-water", inputs: { age_years: 35, sex: "female", stage: "standard" } },
]);
if ("result" in mass) console.log(mass.result.bmi_kg_m2);
if ("error" in water) console.warn(water.error.code);
else console.log(water.result.total_water_ml_day);
```

Each entry returns its own result or `{ error: { code } }` in input order. The client deduplicates identical JSON jobs within one call, splits at 100 jobs or 1 MiB per request, and serializes optimizations on the same client. Ordinary calls can proceed while an optimizer runs. Use `batchRaw` for dynamically assembled jobs if you validate the individual result fields yourself. It checks the response envelope and calculator ID, while `batch` also checks required top-level result fields and their JSON types.

## Operations

- Single calls throw `BioMathKitError`. Check `code` and the optional HTTP `status`. Examples include `http_401`, `http_429`, `invalid_response`, `too_large` and `unavailable`. Remote error text is discarded. Batch entries can also report `invalid_inputs`, `unknown_calculator`, `dataset_unavailable` and `solver_unavailable`.
- Set `timeoutMs` from 1 to 60000 on the client. The default 5000 ms covers the entire operation, including queued jobs and split batches. Pass `{ signal }` as the last argument to cancel. A timeout or abort produces `unavailable`. There are no automatic retries.
- Use HTTPS outside loopback. For an isolated Docker network, a fixed `trustedHttpOrigin` such as `"http://biomathkit:8000"` can explicitly permit one HTTP origin. Set it independently of the supplied URL. HTTP sends data in cleartext.
- The client sends the bearer key only on POST, rejects redirects, limits decoded responses to 4 MiB and caches public descriptions for one hour. It never caches measurements or results between calls. An optional `onBatch` callback receives counts and elapsed milliseconds. Send only required inputs and keep sensitive data out of your logs.

[API reference](https://github.com/tar1na/biomathkit/blob/main/docs/api.md) · [Methods and limitations](https://github.com/tar1na/biomathkit/blob/main/docs/usage.md) · [Source and issues](https://github.com/tar1na/biomathkit)

The SDK and its generated TypeScript declarations are MIT licensed. The BioMathKit engine and server are AGPL-3.0-only. Reference files retain their own terms. BioMathKit is research software without independent clinical validation.
