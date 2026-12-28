import { BioMathKitError, encode, Transport } from "./transport.js";
import { isCalculatorId, isInfo, matches, parseSuccess, record, runBatch, usesSolver } from "./wire.js";
import type {
  Answer, CalculatorDetail, CalculatorId, CalculatorInfo, Claim, ClientOptions, Filter,
  Inputs, Output, RawAnswer, RawCalculation, RequestOptions, Verifiable,
} from "./types.js";

export type * from "./types.js";
export { API_VERSION, CALCULATORS } from "./generated.js";
export { BioMathKitError } from "./transport.js";
export { isCalculatorId } from "./wire.js";

type BatchInput<K extends readonly CalculatorId[]> = {
  [P in keyof K]: { calculator: K[P]; inputs: Inputs<K[P]> };
};
type BatchOutput<K extends readonly CalculatorId[]> = { -readonly [P in keyof K]: Answer<K[P]> };

function searchKey(value: string) {
  return value.toLowerCase().replace(/[-_‐‑–—]+/g, " ").trim();
}

/** One client per service. Only public calculator descriptions are cached. */
export class BioMathKit {
  #http: Transport;
  #metrics: ClientOptions["onBatch"];
  #details = new Map<CalculatorId, { expires: number; value: CalculatorDetail }>();

  constructor(options: ClientOptions) {
    this.#http = new Transport(options);
    this.#metrics = options.onBatch;
  }

  async health(options?: RequestOptions): Promise<{ status: "ready"; version: string }> {
    const signal = this.#http.deadline(options);
    const [ready, build] = await Promise.all([
      this.#http.request("/ready", signal), this.#http.request("/version", signal),
    ]);
    if (!record(ready) || ready.ready !== true || !record(build) ||
        typeof build.version !== "string" || !build.version) throw new BioMathKitError("unavailable");
    return { status: "ready", version: build.version };
  }

  /** Filter metadata locally. Search text and ages are never sent in URLs. */
  async discover(filter: Filter | string = {}, options?: RequestOptions): Promise<CalculatorInfo[]> {
    const f = typeof filter === "string" ? { query: filter } : filter;
    const age = f.age_years;
    if (age !== undefined && (!Number.isFinite(age) || age < 0 || age >= 125)) {
      throw new BioMathKitError("invalid_inputs");
    }
    const query = searchKey(f.query ?? "");
    const rows = await this.#http.request("/v2/calculators", this.#http.deadline(options));
    if (!Array.isArray(rows)) throw new BioMathKitError("invalid_response");
    const result: CalculatorInfo[] = [];
    for (const row of rows) {
      if (!record(row)) throw new BioMathKitError("invalid_response");
      if (row.specialist === true || !isCalculatorId(row.id)) continue;
      if (!isInfo(row)) throw new BioMathKitError("invalid_response");
      if (f.category && row.category !== f.category) continue;
      if (f.population && !row.populations.includes(f.population)) continue;
      if (f.reference && !row.references.includes(f.reference)) continue;
      if (age !== undefined && (age < row.min_years || age >= row.max_years_exclusive)) continue;
      if (query && ![row.id, ...row.aliases, row.method, row.category].some(v => searchKey(v).includes(query))) continue;
      result.push(row);
    }
    return result;
  }

  async describe<K extends CalculatorId>(calculator: K, options?: RequestOptions): Promise<CalculatorDetail<K>> {
    if (!isCalculatorId(calculator)) throw new BioMathKitError("unknown_calculator");
    if (options?.signal?.aborted) throw new BioMathKitError("unavailable");
    const cached = this.#details.get(calculator);
    if (cached && cached.expires > Date.now()) return structuredClone(cached.value) as CalculatorDetail<K>;
    const data = await this.#http.request("/v2/calculators/" + calculator, this.#http.deadline(options));
    if (!record(data) || !record(data.inputs) || !record(data.outputs) ||
        !isInfo(data) || data.id !== calculator) throw new BioMathKitError("invalid_response");
    const detail = data as CalculatorDetail<K>;
    this.#details.set(calculator, { value: structuredClone(detail), expires: Date.now() + 3600000 });
    return detail;
  }

  async calculate<K extends CalculatorId>(calculator: K, inputs: Inputs<K>, options?: RequestOptions): Promise<Output<K>> {
    if (!isCalculatorId(calculator)) throw new BioMathKitError("unknown_calculator");
    if (!record(inputs)) throw new BioMathKitError("invalid_inputs");
    const response = await this.#http.request(
      "/v2/calculate/" + calculator, this.#http.deadline(options), encode(inputs), usesSolver(calculator, inputs),
    );
    const answer = parseSuccess(calculator, response);
    if (!matches(calculator, answer)) throw new BioMathKitError("invalid_response");
    return answer;
  }

  /** Ordered results, including errors in their original positions. */
  batch<const K extends readonly CalculatorId[]>(jobs: BatchInput<K>, options?: RequestOptions): Promise<BatchOutput<K>> {
    return runBatch(this.#http, jobs, options, this.#metrics, true) as Promise<BatchOutput<K>>;
  }

  /** For server integrations with dynamically constructed jobs. The API validates their inputs. */
  batchRaw(jobs: readonly RawCalculation[], options?: RequestOptions): Promise<RawAnswer[]> {
    return runBatch(this.#http, jobs, options, this.#metrics, false);
  }

  verify<K extends Verifiable>(
    claim: Claim<K>, options?: RequestOptions,
  ): Promise<Output<"verify-answer">> {
    return this.calculate("verify-answer", claim, options);
  }
}
