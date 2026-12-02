import { dbToGain } from "@200eq/core";
import { expect, it } from "vitest";

it("resolves the shared core package from the web app", () => {
  expect(dbToGain(-20)).toBeCloseTo(0.1, 10);
});
