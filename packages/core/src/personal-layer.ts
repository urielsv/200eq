import type { Filter } from "./dsp/biquad";
import type { Candidate } from "./engine/client";

/** Fixed shape of the Personal Layer (ADR-0003); only gains, presence centre and balance move. */
export const PERSONAL_LAYER = { bassHz: 105, trebleHz: 9000, presenceQ: 1 } as const;

export interface ChannelChain {
  filters: Filter[];
  gainDb: number;
}

/** Per-channel filters and gain for a Candidate. Balance is right minus left, split evenly. */
export function channelFilters(c: Candidate): { left: ChannelChain; right: ChannelChain } {
  const filters: Filter[] = [
    { type: "lowshelf", frequency: PERSONAL_LAYER.bassHz, gainDb: c.bassDb, q: Math.SQRT1_2 },
    { type: "peaking", frequency: c.presenceHz, gainDb: c.presenceDb, q: PERSONAL_LAYER.presenceQ },
    { type: "highshelf", frequency: PERSONAL_LAYER.trebleHz, gainDb: c.trebleDb, q: Math.SQRT1_2 },
  ];
  return {
    left: { filters, gainDb: -c.balanceDb / 2 },
    right: { filters, gainDb: c.balanceDb / 2 },
  };
}
