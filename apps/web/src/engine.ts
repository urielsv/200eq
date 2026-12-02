import { createEngineClient } from "@200eq/core";

export const engine = createEngineClient(
  import.meta.env.VITE_ENGINE_URL ?? "http://localhost:8000",
);
