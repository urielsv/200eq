import { describe, expect, it } from "vitest";
import { type Biquad, biquadCoefs, magnitudeDb } from "./biquad";

const FS = 48_000;

/**
 * Independent reference: the RBJ Audio EQ Cookbook written with the shelf-slope form
 * (S = 1, which is what Web Audio's lowshelf/highshelf use) and un-normalised coefficients.
 */
function referenceShelf(kind: "low" | "high", f0: number, gainDb: number): Biquad {
  const A = 10 ** (gainDb / 40);
  const w0 = (2 * Math.PI * f0) / FS;
  const S = 1;
  const alpha = (Math.sin(w0) / 2) * Math.sqrt((A + 1 / A) * (1 / S - 1) + 2);
  const c = Math.cos(w0);
  const k = 2 * Math.sqrt(A) * alpha;
  const sign = kind === "low" ? 1 : -1;
  const b0 = A * (A + 1 - sign * (A - 1) * c + k);
  const b1 = sign * 2 * A * (A - 1 - sign * (A + 1) * c);
  const b2 = A * (A + 1 - sign * (A - 1) * c - k);
  const a0 = A + 1 + sign * (A - 1) * c + k;
  const a1 = -sign * 2 * (A - 1 + sign * (A + 1) * c);
  const a2 = A + 1 + sign * (A - 1) * c - k;
  return { b0: b0 / a0, b1: b1 / a0, b2: b2 / a0, a1: a1 / a0, a2: a2 / a0 };
}

function referencePeak(f0: number, gainDb: number, q: number): Biquad {
  const A = 10 ** (gainDb / 40);
  const w0 = (2 * Math.PI * f0) / FS;
  const alpha = Math.sin(w0) / (2 * q);
  const a0 = 1 + alpha / A;
  return {
    b0: (1 + alpha * A) / a0,
    b1: (-2 * Math.cos(w0)) / a0,
    b2: (1 - alpha * A) / a0,
    a1: (-2 * Math.cos(w0)) / a0,
    a2: (1 - alpha / A) / a0,
  };
}

function expectCoefsClose(actual: Biquad, expected: Biquad): void {
  for (const key of ["b0", "b1", "b2", "a1", "a2"] as const) {
    expect(actual[key]).toBeCloseTo(expected[key], 12);
  }
}

describe("biquadCoefs matches the RBJ cookbook", () => {
  it.each([
    [105, 6],
    [105, -6],
    [250, 2.5],
  ])("low shelf %d Hz %d dB", (f, g) => {
    const ours = biquadCoefs({ type: "lowshelf", frequency: f, gainDb: g, q: Math.SQRT1_2 }, FS);
    expectCoefsClose(ours, referenceShelf("low", f, g));
  });

  it.each([
    [9000, 4],
    [9000, -4],
  ])("high shelf %d Hz %d dB", (f, g) => {
    const ours = biquadCoefs({ type: "highshelf", frequency: f, gainDb: g, q: Math.SQRT1_2 }, FS);
    expectCoefsClose(ours, referenceShelf("high", f, g));
  });

  it.each([
    [2000, 4, 1],
    [3500, -3, 1],
    [5000, 2, 2.5],
  ])("peak %d Hz %d dB Q %d", (f, g, q) => {
    const ours = biquadCoefs({ type: "peaking", frequency: f, gainDb: g, q }, FS);
    expectCoefsClose(ours, referencePeak(f, g, q));
  });
});

describe("magnitudeDb", () => {
  it("puts a peak's full gain at its centre", () => {
    const c = biquadCoefs({ type: "peaking", frequency: 3000, gainDb: 4, q: 1 }, FS);
    expect(magnitudeDb(c, 3000, FS)).toBeCloseTo(4, 9);
  });

  it("puts half a shelf's gain at its corner and the full gain far below it", () => {
    const c = biquadCoefs({ type: "lowshelf", frequency: 105, gainDb: 6, q: Math.SQRT1_2 }, FS);
    expect(magnitudeDb(c, 105, FS)).toBeCloseTo(3, 9);
    expect(magnitudeDb(c, 5, FS)).toBeCloseTo(6, 1);
    expect(magnitudeDb(c, 20_000, FS)).toBeCloseTo(0, 2);
  });
});
