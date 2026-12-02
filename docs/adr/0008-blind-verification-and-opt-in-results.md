# Every Session ends with a blind Verification; results are collected anonymously, opt-in

A Session ends when the engine converges (expected improvement from another Comparison falls below a threshold) or at a hard cap of 30 Comparisons. It then runs a Verification: 3–4 blind Comparisons of the Profile against the Base EQ alone. This is the project's evidence that it works ("listeners preferred their Profile N% of the time"), which is what audiophiles will ask for.

With explicit opt-in, the Session (headphone model, Comparisons, Profile, Verification outcome) is stored anonymously, under a random Session id and with no personal data or audio. This also seeds the future population prior. Storage is Postgres (Neon free tier), chosen over Firestore because the data is analytical (per-headphone aggregates, prior fitting) and SQL keeps it portable. The engine itself stays stateless (ADR-0002); persistence is a separate write at the end of the Session.
