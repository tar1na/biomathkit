import type { ClientOptions, RequestOptions } from "./types.js";

export const maxRequestBytes = 1_048_576;
const maxResponseBytes = 4 * maxRequestBytes;
const encoder = new TextEncoder();
export const byteLength = (text: string): number => encoder.encode(text).byteLength;

/** Only safe codes are exposed. URLs, remote error bodies and request data stay private. */
export class BioMathKitError extends Error {
  constructor(readonly code: string, readonly status?: number) {
    super(`BioMathKit: ${code}`);
    this.name = "BioMathKitError";
  }
}

export function asError(error: unknown): BioMathKitError {
  return error instanceof BioMathKitError ? error : new BioMathKitError("unavailable");
}

export function encode(value: unknown): string {
  try {
    return JSON.stringify(value, function (key, v) {
      if ((typeof v === "number" && !Number.isFinite(v)) ||
          typeof v === "function" || typeof v === "symbol" ||
          (v === undefined && (Array.isArray(this) || key === ""))) {
        throw new BioMathKitError("invalid_inputs");
      }
      return v;
    });
  } catch {
    throw new BioMathKitError("invalid_inputs");
  }
}

async function decode(response: Response): Promise<unknown> {
  const reader = response.body?.getReader();
  if (!reader) throw new BioMathKitError("invalid_response");
  const decoder = new TextDecoder();
  let json = "";
  let size = 0;
  try {
    for (;;) {
      const part = await reader.read();
      if (part.done) break;
      size += part.value.byteLength;
      if (size > maxResponseBytes) {
        await reader.cancel();
        throw new BioMathKitError("invalid_response");
      }
      json += decoder.decode(part.value, { stream: true });
    }
    return JSON.parse(json + decoder.decode());
  } catch (error) {
    if (error instanceof SyntaxError) throw new BioMathKitError("invalid_response");
    throw asError(error);
  } finally {
    reader.releaseLock();
  }
}

function endpoint(options: ClientOptions) {
  let url: URL;
  try { url = new URL(options.baseUrl); }
  catch { throw new BioMathKitError("invalid_configuration"); }
  const local = ["127.0.0.1", "localhost", "[::1]"].includes(url.hostname);
  const privateNetwork = options.trustedHttpOrigin === url.origin;
  if (options.apiKey !== undefined && typeof options.apiKey !== "string") {
    throw new BioMathKitError("invalid_configuration");
  }
  const key = options.apiKey?.trim();
  if (url.username || url.password || url.href.includes("?") || url.href.includes("#") ||
      (url.protocol !== "https:" && !(url.protocol === "http:" && (local || privateNetwork))) ||
      (!key && !local) || (key && /[^\x21-\x7e]/.test(key))) {
    throw new BioMathKitError("invalid_configuration");
  }
  return { base: url.href.replace(/\/+$/, ""), key };
}

export class Transport {
  #base: string;
  #key: string | undefined;
  #fetch: typeof globalThis.fetch;
  #timeout: number;
  #solver = Promise.resolve();

  constructor(options: ClientOptions) {
    const { base, key } = endpoint(options);
    this.#base = base;
    this.#key = key;
    this.#fetch = options.fetch ?? ((url, init) => globalThis.fetch(url, init));
    this.#timeout = options.timeoutMs ?? 5000;
    if (!Number.isSafeInteger(this.#timeout) || this.#timeout < 1 || this.#timeout > 60_000) {
      throw new BioMathKitError("invalid_configuration");
    }
  }

  deadline(options?: RequestOptions): AbortSignal {
    const limit = AbortSignal.timeout(this.#timeout);
    return options?.signal ? AbortSignal.any([options.signal, limit]) : limit;
  }

  /** Serialize optimizer work on this client while letting unrelated requests proceed. */
  async request(path: string, signal: AbortSignal, body?: string, optimizer = false): Promise<unknown> {
    const send = async () => {
      if (signal.aborted) throw new BioMathKitError("unavailable");
      const headers: Record<string, string> = {};
      if (body !== undefined) {
        if (byteLength(body) > maxRequestBytes) throw new BioMathKitError("too_large");
        headers["Content-Type"] = "application/json";
        if (this.#key) headers.Authorization = "Bearer " + this.#key;
      }
      try {
        const response = await this.#fetch(this.#base + path, {
          method: body === undefined ? "GET" : "POST", headers, signal,
          ...(body !== undefined && { body }), redirect: "error", cache: "no-store",
        });
        if (!response.ok) {
          await response.body?.cancel().catch(() => undefined);
          throw new BioMathKitError("http_" + response.status, response.status);
        }
        return await decode(response);
      } catch (error) {
        throw asError(error);
      }
    };
    if (signal.aborted) throw new BioMathKitError("unavailable");
    const work = optimizer ? this.#solver.then(send) : send();
    if (optimizer) this.#solver = work.then(() => undefined, () => undefined);
    // A caller can cancel while another solver request is still in flight.
    let abort: () => void;
    const stopped = new Promise<never>((_, reject) => {
      abort = () => reject(new BioMathKitError("unavailable"));
      signal.addEventListener("abort", abort, { once: true });
      if (signal.aborted) abort();
    });
    try { return await Promise.race([work, stopped]); }
    finally { signal.removeEventListener("abort", abort!); }
  }
}
