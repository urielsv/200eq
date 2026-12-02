# 200eq

Personalized per-ear EQ for IEMs and headphones. Learns your sound preference through quick A/B tests using Bayesian optimization, then exports to AutoEQ, Equalizer APO and Wavelet.

## Develop

Requirements: Node 24 (pnpm via `corepack enable pnpm`) and [uv](https://docs.astral.sh/uv/).

```sh
pnpm install              # JS deps + git hooks (Lefthook + commitlint)
uv sync --all-packages    # Python deps for the engine and pipeline
pnpm check                # lint, typecheck and tests for everything
pnpm fix                  # auto-fix formatting and lint
pnpm --filter @200eq/web dev   # web app on :5173
uv run uvicorn engine:create_app --factory --port 8000   # engine
PW_CHANNEL=chrome pnpm --filter @200eq/web e2e   # Playwright, starts both servers
pnpm gen:api              # regenerate TS types after changing engine models
```

Layout: `apps/web` (React + Vite), `packages/core` (browser domain core), `services/engine` (FastAPI preference engine), `pipeline/` (offline jobs). Decisions live in `docs/adr/`, vocabulary in `GLOSSARY.md`.
