# Base EQ comes from AutoEq's precomputed results, with a source allowlist

We ingest AutoEq's precomputed `ParametricEQ.txt` (10 filters + preamp) at a pinned commit, instead of recomputing from raw measurements with the `autoeq` package. That package was last released in 2023, needs an old numpy and scipy, and crinacle's data exists only precomputed.

**Consequences:**

- The Target Curve is AutoEq's target for each rig: Harman over-ear 2018 for over-ears, AutoEq's own in-ear curve for IEMs. The UI names the target; it never calls the IEM target "Harman".
- Raw measurements never ship to the client.
- Rtings is excluded because its Terms of Use forbid derivative databases.
- The allowlist is one config file, so any source can be dropped in one line.

## Considered Options

- **Recomputing every Base EQ ourselves toward Harman in-ear 2019.** Rejected. Sources would be inconsistent (crinacle), the dependency chain is stale, and the redistribution risk of raw curves is higher.

## Consequences

Explicit permission from AutoEq's author and crinacle is a launch task. A filter budget of 10 (Base EQ) + 3 (Personal Layer) fits every v1 export target.
