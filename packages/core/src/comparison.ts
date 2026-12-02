/** Listening state of one Comparison: which Candidate plays and which have been heard. */

export type Side = "a" | "b";

export interface ComparisonState {
  playing: Side;
  heard: Record<Side, boolean>;
}

export function newComparison(): ComparisonState {
  return { playing: "a", heard: { a: true, b: false } };
}

export function select(s: ComparisonState, side: Side): ComparisonState {
  if (s.playing === side) return s;
  return { playing: side, heard: { ...s.heard, [side]: true } };
}

export function toggle(s: ComparisonState): ComparisonState {
  return select(s, s.playing === "a" ? "b" : "a");
}

/** Answers unlock only after both Candidates were heard (no hints otherwise, ADR-0009). */
export function canAnswer(s: ComparisonState): boolean {
  return s.heard.a && s.heard.b;
}

/** Calibration never runs past this many Comparisons (ADR-0008). */
export const COMPARISON_CAP = 30;

export function reachedCap(answered: number): boolean {
  return answered >= COMPARISON_CAP;
}
