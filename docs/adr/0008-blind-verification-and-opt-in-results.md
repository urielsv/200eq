---

## status: accepted (stopping rule made concrete 2026-12-02 by "Preference engine design", #6)

# Every Session ends with a blind Verification; results are collected anonymously, opt-in

**Convergence.** Let g be the best challenger's expected improvement over the incumbent (the posterior-mean argmax), i.e. EUBO against the incumbent maximised over one point. A Session converges when **all** of these hold:

- at least 10 Comparisons have been answered;
- g < ε on 2 consecutive steps (ε starts at 0.1 and is tuned on synthetic listeners);
- the incumbent moved less than 0.5 JND per parameter over the last 3 Comparisons.

Otherwise the Session stops at the cap of 30 Comparisons.

**Verification.** After either stop, the Session runs 4 blind Comparisons of the Profile against the Base EQ alone. This is the project's evidence that it works ("listeners preferred their Profile N% of the time"), which is what audiophiles will ask for.

**Stored data.** With explicit opt-in (unchecked by default), the Session is stored anonymously under a random server-generated id:

- the headphone model;
- the Comparisons;
- the Profile;
- the Verification outcome.

We never store IP addresses (Cloud Run request logs are excluded), user agents, audio, or the listener's file names, and nothing links two Sessions. Because rows are unlinkable, they can't be deleted on request, and the consent copy says so.

**Storage choice.** Storage is Postgres (Neon free tier), chosen over Firestore because the data is analytical (per-headphone aggregates, prior fitting) and SQL keeps it portable. The engine itself stays stateless (ADR-0002): persistence is a separate, opt-in write at the end of the Session.
