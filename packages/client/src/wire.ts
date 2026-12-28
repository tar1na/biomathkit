import { CALCULATORS, resultFields } from "./generated.js";
import { BioMathKitError, asError, byteLength, encode, maxRequestBytes } from "./transport.js";
import type { Transport } from "./transport.js";
import type {
  CalculatorId, CalculatorInfo, ClientOptions, Failure, Output, RawAnswer, RawCalculation,
  RawSuccess, RequestOptions,
} from "./types.js";

const known = new Set<string>(CALCULATORS);
const serverErrors = new Set(["unknown_calculator", "invalid_inputs", "dataset_unavailable", "solver_unavailable"]);
export function isCalculatorId(value: unknown): value is CalculatorId {
  return typeof value === "string" && known.has(value);
}
export function record(value: unknown): value is Record<string, unknown> {
  return value !== null && typeof value === "object" && !Array.isArray(value);
}
const strings = (value: unknown): value is string[] =>
  Array.isArray(value) && value.every(item => typeof item === "string");
function stringMap(value: unknown): value is Record<string, string> {
  return record(value) && Object.values(value).every(s => typeof s === "string");
}
export function isInfo(value: unknown): value is CalculatorInfo {
  return record(value) && isCalculatorId(value.id) && value.specialist === false &&
    strings(value.aliases) && strings(value.references) && strings(value.populations) &&
    strings(value.reference_files) && stringMap(value.result_units) &&
    Number.isFinite(value.min_years) && Number.isFinite(value.max_years_exclusive) &&
    ["category", "method", "method_version", "population", "primary_reference", "evidence_type",
      "formula", "limitations"].every(field => typeof value[field] === "string");
}

const fail = (code: string): Failure => ({ error: { code } });

/** Validate the shared envelope and discard unexpected root-level fields. */
export function parseSuccess(id: string, value: unknown): RawSuccess {
  if (record(value) && value.calculator === id && !("error" in value)) {
    const { method, method_version, evidence, quality, warnings, notes, result } = value;
    if (typeof method === "string" && method && typeof method_version === "string" && method_version &&
        record(result) && strings(warnings) && strings(notes) && record(evidence) && record(quality) &&
        typeof evidence.type === "string" && strings(evidence.references) && stringMap(evidence.datasets) &&
        typeof quality.complete === "boolean" && strings(quality.missing_inputs) && strings(quality.estimated_inputs)) {
      return {
        calculator: id, method, method_version, result, warnings, notes,
        evidence: { type: evidence.type, references: evidence.references, datasets: evidence.datasets },
        quality: { complete: quality.complete, missing_inputs: quality.missing_inputs, estimated_inputs: quality.estimated_inputs },
      };
    }
  }
  throw new BioMathKitError("invalid_response");
}

function hasKind(value: unknown, kind: string): boolean {
  switch (kind) {
    case "integer": return Number.isInteger(value);
    case "number": return typeof value === "number" && Number.isFinite(value);
    case "object": return record(value);
    case "array": return Array.isArray(value);
    case "null": return value === null;
    default: return typeof value === kind;
  }
}

export function matches<K extends CalculatorId>(id: K, response: RawSuccess): response is RawSuccess & Output<K> {
  return response.calculator === id && Object.entries(resultFields[id]).every(([key, kinds]) =>
    Object.hasOwn(response.result, key) && kinds.split("|").some(kind => hasKind(response.result[key], kind)));
}

function parseItem(id: string, item: unknown, typed: boolean): RawAnswer {
  if (record(item) && record(item.error) && typeof item.error.code === "string" && serverErrors.has(item.error.code)) {
    return fail(item.error.code);
  }
  try {
    const answer = parseSuccess(id, item);
    if (typed && (!isCalculatorId(id) || !matches(id, answer))) return fail("invalid_response");
    return answer;
  }
  catch { return fail("invalid_response"); }
}

export function usesSolver(id: string, inputs: Record<string, unknown>): boolean {
  const name = id === "verify-answer" ? inputs.calculator : id;
  return name === "diet-optimization" || name === "meal-plan-optimization";
}

interface Entry {
  index: number;
  id: string;
  body: string;
}
interface Chunk {
  entries: Entry[];
  size: number;
  solver: boolean;
}

export async function runBatch(
  transport: Transport, jobs: readonly RawCalculation[], options: RequestOptions | undefined,
  onBatch: ClientOptions["onBatch"], typed: boolean,
): Promise<RawAnswer[]> {
  if (!Array.isArray(jobs)) throw new BioMathKitError("invalid_inputs");
  if (!jobs.length) return [];
  const start = Date.now();
  const signal = transport.deadline(options);
  const chunks: Chunk[] = [];
  const seen = new Map<string, number>();
  const answers: RawAnswer[] = Array.from(jobs, () => fail("invalid_inputs"));
  // Serialize once. Both byte accounting and deduplication apply to the actual wire bytes.
  const positions = Array.from(jobs, (job, index) => {
    if (!record(job) || typeof job.calculator !== "string" ||
        !/^[a-z][a-z0-9-]{0,79}$/.test(job.calculator) || !record(job.inputs)) return index;
    const { calculator, inputs } = job;
    if (typed && !isCalculatorId(calculator)) {
      answers[index] = fail("unknown_calculator");
      return index;
    }
    let body: string;
    try { body = encode({ calculator, inputs }); }
    catch { return index; }
    const duplicate = seen.get(body);
    if (duplicate !== undefined) return duplicate;
    const bytes = byteLength(body);
    if (bytes + 2 > maxRequestBytes) {
      answers[index] = fail("too_large");
      return index;
    }
    const solver = usesSolver(calculator, inputs);
    let chunk = chunks.at(-1);
    if (!chunk || chunk.entries.length === 100 || chunk.size + 1 + bytes > maxRequestBytes ||
        (solver && chunk.solver)) {
      chunk = { entries: [], size: 2, solver: false };
      chunks.push(chunk);
    }
    chunk.solver ||= solver;
    chunk.size += bytes + Number(chunk.entries.length !== 0);
    chunk.entries.push({ index, id: calculator, body });
    seen.set(body, index);
    return index;
  });

  let stopped: string | undefined;
  for (const { entries, solver } of chunks) {
    try {
      if (stopped) throw new BioMathKitError(stopped);
      const body = "[" + entries.map(entry => entry.body).join(",") + "]";
      const data = await transport.request("/v2/batch", signal, body, solver);
      if (!Array.isArray(data) || data.length !== entries.length) throw new BioMathKitError("invalid_response");
      entries.forEach(({ index, id }, i) => { answers[index] = parseItem(id, data[i], typed); });
    } catch (error) {
      const { code, status } = asError(error);
      if (code === "unavailable" || status === 401 || status === 403 || status === 429 || (status && status >= 500)) {
        stopped = code;
      }
      for (const entry of entries) answers[entry.index] = fail(code);
    }
  }
  const output = positions.map((position, index) =>
    position === index ? answers[position]! : structuredClone(answers[position]!));
  if (onBatch) {
    try {
      onBatch({
        requested: jobs.length, unique: seen.size, elapsedMs: Date.now() - start,
        failed: output.filter(item => "error" in item).length,
        incomplete: output.filter(item => "quality" in item && !item.quality.complete).length,
      });
    } catch { /* Optional reporting must not change a calculation. */ }
  }
  return output;
}
