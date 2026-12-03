import { defineConfig, devices } from "@playwright/test";

/** Override when the defaults are taken locally: E2E_ENGINE_PORT=8011 pnpm e2e */
const ENGINE_PORT = Number(process.env.E2E_ENGINE_PORT ?? 8000);
const WEB_PORT = Number(process.env.E2E_WEB_PORT ?? 5173);

/** Local runs can use an installed browser: PW_CHANNEL=chrome pnpm e2e */
const channel = process.env.PW_CHANNEL;

export default defineConfig({
  testDir: "e2e",
  testMatch: "*.e2e.ts",
  fullyParallel: true,
  forbidOnly: !!process.env.CI,
  retries: process.env.CI ? 1 : 0,
  reporter: process.env.CI ? "github" : "list",
  use: {
    baseURL: `http://localhost:${WEB_PORT}`,
    trace: "retain-on-failure",
    launchOptions: { args: ["--autoplay-policy=no-user-gesture-required"] },
  },
  projects: [
    {
      name: "phone",
      use: { ...devices["Pixel 7"], ...(channel ? { channel } : {}) },
    },
  ],
  webServer: [
    {
      command: `uv run uvicorn engine:create_app --factory --port ${ENGINE_PORT}`,
      cwd: "../..",
      url: `http://localhost:${ENGINE_PORT}/healthz`,
      env: { ENGINE_CORS_ORIGINS: `http://localhost:${WEB_PORT}` },
      reuseExistingServer: !process.env.CI,
    },
    {
      command: `pnpm exec vite --port ${WEB_PORT} --strictPort`,
      url: `http://localhost:${WEB_PORT}`,
      env: { VITE_ENGINE_URL: `http://localhost:${ENGINE_PORT}` },
      reuseExistingServer: !process.env.CI,
    },
  ],
});
