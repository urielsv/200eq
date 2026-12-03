import { describe, expect, it } from "vitest";
import { answerEntry, createEngineClient, EngineError } from "./client";

const pair = {
  kind: "comparison",
  a: { bassDb: 1, presenceDb: 0, presenceHz: 3000, trebleDb: 0, balanceDb: 0 },
  b: { bassDb: -2, presenceDb: 1, presenceHz: 2500, trebleDb: 1, balanceDb: 0.5 },
  repeatOf: null,
};

function fakeFetch(status: number, body: unknown, calls: Request[] = []): typeof fetch {
  return async (input, init) => {
    calls.push(new Request(input, init));
    const type = status >= 400 ? "application/problem+json" : "application/json";
    return new Response(JSON.stringify(body), { status, headers: { "content-type": type } });
  };
}

describe("engine client", () => {
  it("posts the pinned engine version and history to /v1/next", async () => {
    const calls: Request[] = [];
    const engine = createEngineClient("https://engine.test/", fakeFetch(200, pair, calls));
    const next = await engine.next("0.1.0", [{ a: pair.a, b: pair.b, answer: "a" }]);
    expect(next).toEqual(pair);
    const req = calls[0];
    expect(req?.url).toBe("https://engine.test/v1/next");
    expect(req?.method).toBe("POST");
    expect(await req?.json()).toEqual({
      engineVersion: "0.1.0",
      history: [{ a: pair.a, b: pair.b, answer: "a" }],
    });
  });

  it("reads the engine version from /healthz", async () => {
    const engine = createEngineClient(
      "https://engine.test",
      fakeFetch(200, { status: "ok", engineVersion: "0.1.0" }),
    );
    expect(await engine.health()).toEqual({ status: "ok", engineVersion: "0.1.0" });
  });

  it("surfaces problem+json errors, flagging a version mismatch", async () => {
    const problem = { type: "/problems/engine-version-mismatch", title: "x", status: 409 };
    const engine = createEngineClient("https://engine.test", fakeFetch(409, problem));
    const err = await engine.next("old", []).catch((e: unknown) => e);
    expect(err).toBeInstanceOf(EngineError);
    expect((err as EngineError).status).toBe(409);
    expect((err as EngineError).versionMismatch).toBe(true);
  });

  it("wraps network failures as a retryable EngineError", async () => {
    const engine = createEngineClient("https://engine.test", async () => {
      throw new TypeError("Failed to fetch");
    });
    const err = await engine.next("0.1.0", []).catch((e: unknown) => e);
    expect(err).toBeInstanceOf(EngineError);
    expect((err as EngineError).status).toBe(0);
  });

  it("treats a non-JSON success response as an engine error", async () => {
    const engine = createEngineClient(
      "https://engine.test",
      async () => new Response("<html>captive portal</html>", { status: 200 }),
    );
    const err = await engine.health().catch((e: unknown) => e);
    expect(err).toBeInstanceOf(EngineError);
    expect((err as EngineError).status).toBe(200);
  });
});

describe("answerEntry", () => {
  it("records the pair and answer", () => {
    expect(answerEntry({ ...pair, kind: "comparison" }, "b")).toEqual({
      a: pair.a,
      b: pair.b,
      answer: "b",
    });
  });

  it("echoes the engine's diagnostics so the stateless engine can apply its stopping rule", () => {
    const withDiagnostics = {
      ...pair,
      kind: "comparison" as const,
      incumbent: pair.a,
      expectedImprovement: 0.12,
    };
    expect(answerEntry(withDiagnostics, "inaudible")).toEqual({
      a: pair.a,
      b: pair.b,
      answer: "inaudible",
      incumbent: pair.a,
      expectedImprovement: 0.12,
    });
  });
});
