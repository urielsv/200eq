import type { components } from "./api.gen";

type Schemas = components["schemas"];
export type Candidate = Schemas["Candidate"];
export type Answer = Schemas["HistoryEntry"]["answer"];
export type HistoryEntry = Schemas["HistoryEntry"];
export type Comparison = Schemas["ComparisonResponse"];
export type Converged = Schemas["ConvergedResponse"];
export type NextResponse = Comparison | Converged;
export type ProfileInsights = Schemas["ProfileInsights"];
export type Health = Schemas["Health"];

export interface Problem {
  type?: string;
  title?: string;
  status?: number;
  [extension: string]: unknown;
}

/** An engine failure. `status` is 0 when the engine could not be reached. */
export class EngineError extends Error {
  constructor(
    readonly status: number,
    readonly problem: Problem | null,
  ) {
    super(problem?.title ?? (status === 0 ? "Engine unreachable" : `Engine error ${status}`));
    this.name = "EngineError";
  }

  get versionMismatch(): boolean {
    return this.status === 409;
  }
}

export interface EngineClient {
  health(): Promise<Health>;
  next(engineVersion: string, history: HistoryEntry[]): Promise<NextResponse>;
}

export function createEngineClient(baseUrl: string, fetchImpl: typeof fetch = fetch): EngineClient {
  const root = baseUrl.replace(/\/+$/, "");

  async function call<T>(path: string, init?: RequestInit): Promise<T> {
    let res: Response;
    try {
      res = await fetchImpl(`${root}${path}`, init);
    } catch {
      throw new EngineError(0, null);
    }
    if (!res.ok) {
      const problem = (await res.json().catch(() => null)) as Problem | null;
      throw new EngineError(res.status, problem);
    }
    try {
      return (await res.json()) as T;
    } catch {
      throw new EngineError(res.status, null);
    }
  }

  return {
    health: () => call<Health>("/healthz"),
    next: (engineVersion, history) =>
      call<NextResponse>("/v1/next", {
        method: "POST",
        headers: { "content-type": "application/json" },
        body: JSON.stringify({ engineVersion, history }),
      }),
  };
}

/** The history entry for an answered Comparison, echoing the engine's diagnostics. */
export function answerEntry(pair: Comparison, answer: Answer): HistoryEntry {
  const entry: HistoryEntry = { a: pair.a, b: pair.b, answer };
  if (pair.incumbent) entry.incumbent = pair.incumbent;
  if (pair.expectedImprovement != null) entry.expectedImprovement = pair.expectedImprovement;
  return entry;
}
