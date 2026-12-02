/** Converts a level change in decibels to a linear amplitude factor. */
export function dbToGain(db: number): number {
  return 10 ** (db / 20);
}

/** Converts a linear amplitude factor to decibels. */
export function gainToDb(gain: number): number {
  return 20 * Math.log10(gain);
}
