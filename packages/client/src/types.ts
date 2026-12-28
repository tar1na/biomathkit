import type { paths, components } from "./schema.js";
import type { CALCULATORS } from "./generated.js";

export type CalculatorId = (typeof CALCULATORS)[number];
type Schema = components["schemas"];
type Post<K extends CalculatorId> = paths[`/v2/calculate/${K}`]["post"];
export type Inputs<K extends CalculatorId> = Post<K>["requestBody"]["content"]["application/json"];
export type Output<K extends CalculatorId> = Post<K>["responses"][200]["content"]["application/json"] & {
  calculator: K;
};
export type Result<K extends CalculatorId> = Output<K>["result"];
export type Calculation<K extends CalculatorId = CalculatorId> =
  K extends CalculatorId ? { calculator: K; inputs: Inputs<K> } : never;
export type Failure = { error: { code: string } };
export type Answer<K extends CalculatorId> = Output<K> | Failure;
export type RawCalculation = Schema["BatchItem"];
export type RawSuccess = Schema["BatchSuccess"];
export type RawAnswer = RawSuccess | Failure;
export type Evidence = Schema["Evidence"];
export type Quality = Schema["Quality"];
export type CalculatorInfo = Schema["Record"] & { id: CalculatorId; specialist: false };
export type CalculatorDetail<K extends CalculatorId = CalculatorId> = Schema["RecordDetail"] & {
  id: K; specialist: false;
};
export type Verifiable = Exclude<CalculatorId, "verify-answer" | "diet-optimization" | "meal-plan-optimization">;
export type Claim<K extends Verifiable> =
  Omit<Inputs<"verify-answer">, "calculator" | "inputs"> & { calculator: K; inputs: Inputs<K> };
export type Filter = {
  /** Local substring search over IDs, aliases, category and method. */
  query?: string;
  category?: string;
  population?: "infant" | "child" | "adolescent" | "pediatric" | "adult" | "older_adult";
  age_years?: number;
  reference?: string;
};

export interface BatchMetrics {
  requested: number;
  unique: number;
  failed: number;
  incomplete: number;
  elapsedMs: number;
}
export interface ClientOptions {
  /** Service root, including any reverse proxy prefix, without /v2. */
  baseUrl: string | URL;
  /** A client bearer key. Optional on loopback. */
  apiKey?: string | undefined;
  /** Total deadline per operation, including queued jobs and split batches. Default 5000. */
  timeoutMs?: number;
  /** For a private container network only. Must exactly match the HTTP origin. */
  trustedHttpOrigin?: string;
  /** Optional custom fetch implementation, for example for integration tests. */
  fetch?: typeof globalThis.fetch;
  /** Aggregate counts and latency only. Never receives measurements or credentials. */
  onBatch?: (metrics: BatchMetrics) => void;
}
export type RequestOptions = { signal?: AbortSignal | undefined };
