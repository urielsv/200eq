# Stateless Python preference engine (BoTorch) on Cloud Run; static frontend on Vercel

The preference engine is the core of the product, so it runs on the best-tested implementation available: BoTorch's `PairwiseGP` with Laplace inference and a preference acquisition function (EUBO family), served by FastAPI. The frontend (TypeScript, Web Audio) is a static app on Vercel.

## Considered Options

- **Vercel Python functions**: rejected — the 250 MB function size limit cannot hold PyTorch + BoTorch.
- **Hand-written GP in TypeScript, in the browser**: rejected — would trade the reference implementation for our own, on the part of the product that must be correct.
- **Hugging Face Spaces**: rejected — free CPU tier availability for new accounts was unclear in 2026.
- **Modal**: kept for later GPU work (Demucs); its $30/month credit is better spent there.

## Consequences

- The engine is **stateless**: each request carries the Session's full Comparison history (≤ ~40 rows) and returns the next Comparison; any instance can serve any request. Opt-in result storage is a separate concern (ADR-0008).
- To hide fit latency, the client requests the next Comparison **speculatively for each possible answer** (A / B / Inaudible) while the listener is still listening, so answering feels instant.
- Cold starts are hidden by warming the service when the listener lands on headphone selection.
- Cloud Run needs a billing account; a budget alert must be configured. The free tier covers on the order of a thousand Sessions per month.
