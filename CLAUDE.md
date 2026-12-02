# 200eq

Personalized EQ for IEMs and headphones, learned by ear. The user answers quick A/B comparisons on real music; a Bayesian preference engine converges on a personal EQ layer on top of the AutoEQ correction, and the result is exported to the EQ apps the community already uses. The app calibrates and exports; it never processes the user's audio permanently.

## Project rules

- **English only**: code, comments, docs, commits, issues, UI copy.
- **Conventional Commits** for every commit (`feat:`, `fix:`, `docs:`, `chore:`, `refactor:`, `test:`, `perf:`, `build:`, `ci:`), with a scope when it helps (`feat(engine): ...`).
- **Branch names** mirror the commit type: `<type>/<kebab-slug>` (`feat/engine-pairwise-gp`, `fix/ab-crossfade-click`, `docs/project-foundation`, `chore/ci-setup`). Two extra throwaway prefixes are never merged: `research/<slug>` (wayfinder research findings) and `prototype/<slug>` (prototype code). Everything else reaches `main` through a PR.
- **Spec-driven**: no implementation starts until its spec and tickets exist. Flow: `/grill-with-docs` → `/wayfinder` (map) → `/to-spec` → `/to-tickets` → `/implement` (drives `/tdd`) → `/code-review`.
- **UX is a first-class requirement.** UI work is explored with `/prototype` before it is specced.
- **The preference engine is the core of the product**: it must be numerically correct and tested against synthetic users before it is exposed to people.
- Use the vocabulary in `GLOSSARY.md`; respect the decisions in `docs/adr/`.

## Agent skills

### Issue tracker

GitHub Issues on `urielsv/200eq`, via the `gh` CLI. See `docs/agents/issue-tracker.md`.

### Triage labels

Default vocabulary (`needs-triage`, `needs-info`, `ready-for-agent`, `ready-for-human`, `wontfix`). See `docs/agents/triage-labels.md`.

### Domain docs

Single-context: root `GLOSSARY.md` + `docs/adr/`. See `docs/agents/domain.md`.
