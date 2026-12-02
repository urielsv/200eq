import { describe, expect, it } from "vitest";
import { canAnswer, newComparison, select, toggle } from "./comparison";

describe("Comparison listening state", () => {
  it("starts on A, with only A heard and answers locked", () => {
    const s = newComparison();
    expect(s.playing).toBe("a");
    expect(s.heard).toEqual({ a: true, b: false });
    expect(canAnswer(s)).toBe(false);
  });

  it("unlocks answers once both Candidates have been heard", () => {
    const s = toggle(newComparison());
    expect(s.playing).toBe("b");
    expect(canAnswer(s)).toBe(true);
    expect(toggle(s).playing).toBe("a");
  });

  it("selecting the Candidate already playing changes nothing", () => {
    const s = newComparison();
    expect(select(s, "a")).toBe(s);
    expect(canAnswer(select(s, "b"))).toBe(true);
  });
});
