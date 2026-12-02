import { describe, expect, it } from "vitest";
import { dbToGain, gainToDb } from "./index";

describe("gain conversion", () => {
  it("maps 0 dB to unity gain", () => {
    expect(dbToGain(0)).toBe(1);
  });

  it("maps -6.0206 dB to half amplitude", () => {
    expect(dbToGain(-6.0206)).toBeCloseTo(0.5, 4);
  });

  it("maps a gain of 10 to +20 dB", () => {
    expect(gainToDb(10)).toBeCloseTo(20, 10);
  });
});
