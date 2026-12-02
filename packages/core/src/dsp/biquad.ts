/** RBJ Audio EQ Cookbook biquads, matching Web Audio's BiquadFilterNode. */

export type FilterType = "lowshelf" | "highshelf" | "peaking";

export interface Filter {
  type: FilterType;
  frequency: number;
  gainDb: number;
  /** Web Audio shelves ignore Q and use slope S = 1, which equals Q = 1/√2. */
  q: number;
}

/** Normalised coefficients (a0 = 1). */
export interface Biquad {
  b0: number;
  b1: number;
  b2: number;
  a1: number;
  a2: number;
}

export function biquadCoefs(filter: Filter, sampleRate: number): Biquad {
  const A = 10 ** (filter.gainDb / 40);
  const w0 = (2 * Math.PI * filter.frequency) / sampleRate;
  const cos = Math.cos(w0);
  const alpha = Math.sin(w0) / (2 * filter.q);

  if (filter.type === "peaking") {
    const a0 = 1 + alpha / A;
    return {
      b0: (1 + alpha * A) / a0,
      b1: (-2 * cos) / a0,
      b2: (1 - alpha * A) / a0,
      a1: (-2 * cos) / a0,
      a2: (1 - alpha / A) / a0,
    };
  }

  const k = 2 * Math.sqrt(A) * alpha;
  if (filter.type === "lowshelf") {
    const a0 = A + 1 + (A - 1) * cos + k;
    return {
      b0: (A * (A + 1 - (A - 1) * cos + k)) / a0,
      b1: (2 * A * (A - 1 - (A + 1) * cos)) / a0,
      b2: (A * (A + 1 - (A - 1) * cos - k)) / a0,
      a1: (-2 * (A - 1 + (A + 1) * cos)) / a0,
      a2: (A + 1 + (A - 1) * cos - k) / a0,
    };
  }
  const a0 = A + 1 - (A - 1) * cos + k;
  return {
    b0: (A * (A + 1 + (A - 1) * cos + k)) / a0,
    b1: (-2 * A * (A - 1 + (A + 1) * cos)) / a0,
    b2: (A * (A + 1 + (A - 1) * cos - k)) / a0,
    a1: (2 * (A - 1 - (A + 1) * cos)) / a0,
    a2: (A + 1 - (A - 1) * cos - k) / a0,
  };
}

/** Magnitude response in dB at `frequency`. */
export function magnitudeDb(c: Biquad, frequency: number, sampleRate: number): number {
  const w = (2 * Math.PI * frequency) / sampleRate;
  const [c1, s1, c2, s2] = [Math.cos(w), Math.sin(w), Math.cos(2 * w), Math.sin(2 * w)];
  const nr = c.b0 + c.b1 * c1 + c.b2 * c2;
  const ni = -(c.b1 * s1 + c.b2 * s2);
  const dr = 1 + c.a1 * c1 + c.a2 * c2;
  const di = -(c.a1 * s1 + c.a2 * s2);
  return 10 * Math.log10((nr * nr + ni * ni) / (dr * dr + di * di));
}
