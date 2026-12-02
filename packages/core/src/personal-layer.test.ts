import { describe, expect, it } from "vitest";
import { channelFilters, PERSONAL_LAYER } from "./personal-layer";

const candidate = { bassDb: 3, presenceDb: -2, presenceHz: 3200, trebleDb: 1.5, balanceDb: 1 };

describe("channelFilters", () => {
  it("builds the Personal Layer chain (bass shelf, presence peak, treble shelf)", () => {
    const { left } = channelFilters(candidate);
    expect(left.filters).toEqual([
      { type: "lowshelf", frequency: PERSONAL_LAYER.bassHz, gainDb: 3, q: Math.SQRT1_2 },
      { type: "peaking", frequency: 3200, gainDb: -2, q: PERSONAL_LAYER.presenceQ },
      { type: "highshelf", frequency: PERSONAL_LAYER.trebleHz, gainDb: 1.5, q: Math.SQRT1_2 },
    ]);
  });

  it("splits balance (right minus left) evenly across the two channels", () => {
    const { left, right } = channelFilters(candidate);
    expect(left.gainDb).toBe(-0.5);
    expect(right.gainDb).toBe(0.5);
    expect(right.gainDb - left.gainDb).toBe(candidate.balanceDb);
    expect(right.filters).toEqual(left.filters);
  });
});
