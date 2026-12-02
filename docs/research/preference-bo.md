# Preference BO: acquisition, pairs, ties and stopping

Research for issue #5. Researched 2026-12-02.

- **BoTorch version.** `botorch` 0.18.1, the latest release (tagged 2026-06-08), with
  `gpytorch` 1.15.2 and `torch` 2.15.0. The installed wheel is byte-identical to the tag for
  `pairwise_gp.py` and `preference.py`. In this document `@v0.18.1/` means
  `https://github.com/meta-pytorch/botorch/blob/v0.18.1/`.
- **Papers.** I read the arXiv full texts, apart from Nielsen et al. 2015 (see below).
- **Benchmarks.** Measured on an Apple M5 (10 cores, 24 GB), Python 3.14. The scripts are
  described in [§7](#7-latency).

Terms follow `GLOSSARY.md`. The decisions referred to are ADR-0002 (stateless BoTorch engine,
speculative prefetch), ADR-0003 (Tuning Parameters), ADR-0005 (Inaudible) and ADR-0008
(Convergence or a cap of 30, then Verification).

## Answer

1. **Model.** Use `PairwiseGP` with the default probit likelihood, fitted with
   `PairwiseLaplaceMarginalLogLikelihood` and `fit_gpytorch_mll`. Keep the default
   `ScaleKernel(RBF, ARD)` and its priors: lengthscale Gamma(2.4, 2.7), outputscale
   SmoothedBox(0.01, 100). This is the model the BoTorch tutorial and the EUBO/qEUBO papers use
   ([§2](#2-pairwisegp-kernel-priors-likelihood-numerics)).
   - Map inputs to [0, 1] with `Normalize(d, bounds=FIXED_BOUNDS)`. The bounds are the ADR-0003
     ranges, and must not be learned from the data.
   - Express the presence centre frequency in octaves (log2 Hz).
   - Use `float64`.
   - Seed `numpy` and `torch` from a hash of the history. `PairwiseGP` warm-starts its Laplace
     solver with `np.random` noise, so without a seed the same history can return different
     Comparisons.
2. **Acquisition.** Use analytic EUBO, `AnalyticExpectedUtilityOfBestOption`, over **both points
   of the pair** (q = 2).
   - EUBO is one-step Bayes-optimal for noise-free answers, and stays within an additive constant
     of optimal for noisy answers. With q = 2, qEUBO is the same quantity estimated by Monte Carlo,
     so the analytic form is faster and deterministic.
   - Do not use qEI or qNEI. qEI can fail to converge, and qNEI found worse solutions than qEUBO
     in its benchmarks; the paper's Table 1 ranks qNEI the second-slowest overall.
   - Do not use the soft-Copeland acquisitions from González et al. 2017. They integrate over the
     whole domain.
   - BALD (`PairwiseBayesianActiveLearningByDisagreement`) is a reasonable second choice. It
     targets learning the whole utility function rather than finding its optimum.
   - Sources are in [§1](#1-acquisition-functions).
3. **Pair strategy.**
   - Start with a **warm-up of about d = 4 space-filling pairs**. The qEUBO paper used 4d random
     queries. That is too many for our budget, but with no warm-up EUBO did clearly worse in our
     simulation.
   - Then use free-pair EUBO.
   - Keep **incumbent-vs-challenger** as a switch: `previous_winner` is set to the posterior-mean
     best Candidate heard so far. This is Nielsen et al.'s hearing-aid design, and for q = 2 it is
     a constrained case of EUBO.
   - In both modes, **require the two Candidates to be at least 1 JND apart**, in the metric
     `Σ((a−b)/JND)² ≥ 1`. That way the engine does not spend Comparisons on pairs the listener
     cannot tell apart.
   - Sources are in [§3](#3-pair-generation-and-perceptual-step-sizes).
4. **Inaudible (ADR-0005).**
   - **What the literature confirms.** It supports the reading of ADR-0005. In Thurstone and Luce
     threshold models, and in their tie extensions (Glenn & David 1960, Rao & Kupper 1967,
     Davidson 1970, Nguyen et al. 2021), "no difference" is the event that the latent difference
     falls below a threshold, which is exactly a JND.
   - **What the literature challenges.** ADR-0005 leaves Inaudible answers out of the model. The
     same literature shows they carry information, and that ignoring them "reduces the query
     efficiency" (Nguyen et al. 2021).
   - **Recommendation.** Keep the ADR-0005 step-size and retirement logic. Also feed each Inaudible
     answer to `PairwiseGP` as **two opposite comparisons** (a≻b and b≻a). Their joint probit
     likelihood Φ(z)Φ(−z) peaks at equal utility, which makes it a stock-BoTorch stand-in for a
     threshold tie model.
   - Write a proper tie likelihood (Glenn–David) only if the synthetic-listener tests show a gain.
     Core BoTorch 0.18.1 has no tie likelihood. The only proposal is an open community PR.
   - Sources are in [§4](#4-inaudible--ties).
5. **Stopping (ADR-0008).**
   - The convergence statistic is **g = expected improvement of the best challenger over the
     incumbent**. This is `AnalyticExpectedUtilityOfBestOption(previous_winner=incumbent)`
     maximised over q = 1. In BoTorch that value is exactly E[max(f(x) − f(inc), 0)]. Nielsen et
     al. used the same quantity (their "bivariate EI") as the convergence measure in their
     hearing-aid studies.
   - **Stop** when all three hold: at least 10 Comparisons, g < ε on 2 consecutive steps, and the
     posterior-mean argmax has moved less than 0.5 JND per parameter over the last 3 Comparisons.
     Otherwise stop at 30.
   - A suggested starting ε is 0.1 probit units, which equals about a 53 % chance of winning.
     Calibrate it on synthetic listeners, as `CLAUDE.md` requires.
   - Sources are in [§5](#5-stopping--convergence).
6. **Expected budget.** Interactive GP preference systems for audio with 2 to 5 parameters
   report **10 to 30 Comparisons**:
   - Nielsen et al.: "ten to twenty pairwise user assessments" for up to 4 hearing-aid parameters,
     with sessions capped at 30.
   - Widex SoundSense Learn: "Only 20 iterations".
   - Sonarworks SoundID: about 16 comparisons per person.

   Our 30 cap is consistent with these. Expect some listeners not to converge, as Nielsen et al.
   observed ([§6](#6-prior-work-in-audio--hearing-aids)).
7. **Latency is fine.**
   - At n = 40 Comparisons, d = 5, on one CPU thread, fit plus free-pair EUBO takes **about 0.3
     to 0.4 s median and ≤ 0.54 s max**. Incumbent EUBO takes **about 0.1 s**.
   - Three speculative requests in parallel (1 thread each) take **about 0.2 s wall-clock**. Run
     back to back in one process they take **about 0.35 s**, which is incumbent mode. Free-pair
     mode should be about 3 × 0.3 to 0.4 s, but I did not measure it.
   - All of this fits the 1 to 2 s budget, even if a Cloud Run vCPU is several times slower than an
     M5 core. I did not measure Cloud Run.
   - Details are in [§7](#7-latency).

**Proposed ADR follow-ups.**

- Amend ADR-0005: Inaudible answers also enter the model, as a tie approximation.
- Make ADR-0008 concrete: the "expected improvement" in ADR-0008 means the EUBO-vs-incumbent
  statistic g above, combined with argmax stability.

---

## 1. Acquisition functions

| Method | Source | What it selects | BoTorch 0.18.1 class |
|---|---|---|---|
| EUBO | Lin et al. 2022 (BOPE), AISTATS | pair maximising E[max(f(x₁), f(x₂))] | `AnalyticExpectedUtilityOfBestOption` ([`@v0.18.1/botorch/acquisition/preference.py#L51-L131`](https://github.com/meta-pytorch/botorch/blob/v0.18.1/botorch/acquisition/preference.py#L51-L131)) |
| qEUBO | Astudillo et al. 2023, AISTATS | q points maximising E[max f], estimated by MC | `qExpectedUtilityOfBestOption` ([`#L134-L203`](https://github.com/meta-pytorch/botorch/blob/v0.18.1/botorch/acquisition/preference.py#L134-L203)) |
| BALD | Houlsby et al. 2011 | pair maximising the mutual information between the answer and f | `PairwiseBayesianActiveLearningByDisagreement` ([`#L206-L276`](https://github.com/meta-pytorch/botorch/blob/v0.18.1/botorch/acquisition/preference.py#L206-L276)) |
| qEI / qNEI | Siivola et al. 2021; Balandat et al. 2020 | batch improvement over the best posterior mean | generic `qExpectedImprovement` / `qLogNoisyExpectedImprovement`; nothing preference-specific |
| qTS / KernelSelfSparring | Siivola et al. 2021; Sui et al. 2017 | argmaxes of independent posterior samples | assemble from `MaxPosteriorSampling` / `PathwiseThompsonSampling`; no preference class |
| PBO: pure exploration, Copeland EI, dueling-TS | González et al. 2017 | soft-Copeland score, integrated over X | none |
| MPES | Nguyen et al. 2021 | information gain about the maximiser | none |

**EUBO (Lin et al. 2022, arXiv:2203.11382).**

- The paper defines `EUBO(y₁, y₂) = E_m[max{g(y₁), g(y₂)}]`.
- Its Theorem 1: with noise-free answers, the maximisers of EUBO are maximisers of the one-step
  Bayes-optimal value of information V.
- Its Theorem 2: with comparison noise λ, maximising EUBO loses at most λ·e^{−1/2}/√2 against the
  optimum (§4.1).
- Under the Laplace approximation's Gaussian posterior, EUBO has a closed form (§4.1, SM B.2.1).
- In the BoTorch code, the closed form is σ(φ(u) + uΦ(u)) on the utility difference. When
  `previous_winner` is set, the function returns exactly that expected-improvement term and does
  **not** add the incumbent's mean
  ([`preference.py#L113-L130`](https://github.com/meta-pytorch/botorch/blob/v0.18.1/botorch/acquisition/preference.py#L113-L130)).
  That is why the stopping statistic in the Answer is available for free.
- On BALD, the paper concludes: "BALD-f̃ is a strong and fast baseline" (§6).

**qEUBO (Astudillo et al. 2023, arXiv:2303.15746).**

- With noise-free answers, qEUBO "is one-step Bayes optimal and thus equivalent to the popular
  knowledge gradient". With noisy answers it "enjoys an additive constant approximation
  guarantee" (abstract).
- Bayesian simple regret is o(1/n) under qEUBO (Theorem 3). qEI "is not asymptotically
  consistent" (Theorem 4, §4.3).
- The mechanism is in §4.2. When the incumbent has low variance, qEI "will become increasingly
  reluctant to include it", but "in PBO, there is great value in comparing an incumbent alternative
  to another alternative that might be better".
- Experiments used 4 to 7 dimensions, Gumbel (logistic) noise and an RBF GP. qEUBO "outperforms
  all other AFs in all problems except Carcab for q = 2" (§5).
- Mean acquisition times per iteration were 7 to 12 s for qEUBO and 7 to 11 s for qNEI (Table 1).
  These times were for a variational GP over 150 queries and are not comparable with ours.
- The paper suggests exactly our prefetch: "begin optimizing qEUBO … while the user is
  considering the current query … by initiating qEUBO for all possible user responses" (§5).
- With q = 2, the analytic EUBO and the MC qEUBO estimate the same expectation, so we take the
  analytic one.

**BALD (Houlsby et al. 2011, arXiv:1112.5745).**

- BALD expresses information gain "in terms of predictive entropies". It reduces preference
  learning to GP classification with a preference kernel (§3.2).
- BoTorch's version is a Monte Carlo approximation of their Eq. 3 and 4. It adds
  `std_noise=0` by default and assumes the probit noise is fixed at 1
  ([`#L230-L276`](https://github.com/meta-pytorch/botorch/blob/v0.18.1/botorch/acquisition/preference.py#L230-L276)).
- BALD targets global model accuracy rather than the argmax. That is useful for the Session
  Report's per-parameter confidence, but it is not what ends a Session.

**PBO and dueling bandits.**

- **González et al. 2017** (arXiv:1704.03651; ICML 2017):
  - The GP is placed on the duel space X×X, and the best point is the soft-Condorcet winner. All
    three of its acquisitions (pure exploration, Copeland EI, dueling-Thompson) need Monte Carlo
    integration over X to compute the soft-Copeland score (§3).
  - Dueling-TS picks one point "with high chances of being the optimum" and pairs it with "a point
    whose result of the duel is uncertain" (§3.3). This is an incumbent-vs-challenger heuristic.
  - Astudillo et al. note that this integration makes these methods "intractable even for problems
    of moderate dimension" (§2).
  - Nguyen et al. 2021 add that modelling f directly "requires only half the dimension of the
    input" compared with modelling the duel space (§2.2).
- **KernelSelfSparring** (Sui et al. 2017, arXiv:1705.00253, UAI 2017) reduces multi-dueling to
  Thompson sampling with a GP over arms. In GP-preference terms, it is batch Thompson sampling.
- None of these has a maintained BoTorch class, and none beats qEUBO in the qEUBO benchmarks
  (qTS: §5, Figs 2 and 3).

**Simulation (our own, indicative only).** Script: `sim.py`, see [§7](#7-latency).

- **Setup.**
  - The listener is synthetic, with 4 Tuning Parameters in the ADR-0003 ranges and a quadratic
    utility whose optimum is drawn at random.
  - Answers are probit-noisy (σ = 1 on PairwiseGP's scale).
  - A pair is Inaudible when Σ((a−b)/JND)² < 1, with JNDs of 1, 1, 1.5 and 0.5 dB.
  - The metric is the median, over 24 seeds, of the true-utility regret of the posterior-mean
    argmax after k Comparisons.
- **Results.**

| Strategy | k = 10 | k = 20 | k = 30 | max param error @30 |
|---|---|---|---|---|
| random pairs | 1.83 | 1.26 | 0.82 | 1.14 dB |
| EUBO, 1 random warm-up pair | 3.36 | 1.09 | 0.67 | 1.06 dB |
| EUBO incumbent, 1 warm-up | 2.78 | 1.39 | 0.96 | 1.35 dB |
| BALD, 1 warm-up | 1.97 | 1.08 | 0.75 | 1.21 dB |
| **EUBO, 4 random warm-up pairs** | 2.12 | **0.74** | **0.54** | **0.87 dB** |
| EUBO incumbent, 4 warm-up | 2.07 | 1.04 | 0.72 | 0.99 dB |
| BALD, 4 warm-up | 2.07 | 1.57 | 0.92 | 1.37 dB |

- **Reading the results.** The differences at k = 30 are of the same order as the spread across
  seeds. In 4-D with 30 noisy answers, even random pairs come close. Two effects are robust:
  - The warm-up pairs help EUBO.
  - Free-pair EUBO is at least as good as the incumbent variant.

  This is a toy, not evidence. Repeat the comparison in the project's synthetic-listener harness
  before choosing for good.

## 2. PairwiseGP: kernel, priors, likelihood, numerics

**Model.**

- `PairwiseGP` is a "Probit GP for preference learning with Laplace approximation", based on Chu &
  Ghahramani 2005.
- The probit noise σ is fixed at 1, and `ScaleKernel` scales the function. So **the outputscale
  plays the role of inverse comparison noise**
  ([`@v0.18.1/botorch/models/pairwise_gp.py#L122-L136`](https://github.com/meta-pytorch/botorch/blob/v0.18.1/botorch/models/pairwise_gp.py#L122-L136)).
- PR #1460 explains why this prior was widened. The old outputscale prior was "significantly
  restrictive" and could not accommodate comparison errors
  ([meta-pytorch/botorch#1460](https://github.com/meta-pytorch/botorch/pull/1460)).

**Default kernel and priors**
([`pairwise_gp.py#L262-L288`](https://github.com/meta-pytorch/botorch/blob/v0.18.1/botorch/models/pairwise_gp.py#L262-L288)):

- `ScaleKernel(RBFKernel(ard_num_dims=d))`.
- Lengthscale prior `GammaPrior(2.4, 2.7)`, with a mode of about 0.52 in normalised units and a
  lower bound of 1e-4.
- Outputscale prior `SmoothedBoxPrior(0.01, 100)`, constrained to [0.005, 200].
- A constant mean that is not trained.
- **The model must use a `ScaleKernel`**, or it raises `UnsupportedError`.

**Choosing the kernel and priors.**

- The qEUBO and BOPE experiments both use "a constant mean function and RBF covariance"
  (Astudillo et al. §5).
- The BoTorch tutorial uses the default kernel with `Normalize`, d = 4 and 30 EUBO queries
  ([`tutorials/preference_bo/preference_bo.ipynb`](https://github.com/meta-pytorch/botorch/blob/v0.18.1/tutorials/preference_bo/preference_bo.ipynb)).
- The dimension-scaled LogNormal lengthscale prior of Hvarfner et al. 2024 (ICML) is now the
  `SingleTaskGP` default
  ([`models/utils/gpytorch_modules.py#L100-L122`](https://github.com/meta-pytorch/botorch/blob/v0.18.1/botorch/models/utils/gpytorch_modules.py#L100-L122)),
  but **not** the `PairwiseGP` default. At d = 4 it has no tested advantage for us, so keep the
  default.
- Once Verification data exist, ADR-0008's population prior is the natural place to fit
  headphone-level priors.

**Input scaling.**

- Use `Normalize` with **explicit bounds**. Otherwise the bounds come from the history, and the
  stateless engine's geometry then changes from one request to the next.
- The bounds are the ADR-0003 ranges: bass ±6 dB, presence ±4 dB, treble ±4 dB, balance ±2 dB,
  and log2 of 2 to 5 kHz.

**Likelihood.**

- Two likelihoods exist: `PairwiseProbitLikelihood`, which is the default, and
  `PairwiseLogitLikelihood`
  ([`models/likelihoods/pairwise.py#L102-L182`](https://github.com/meta-pytorch/botorch/blob/v0.18.1/botorch/models/likelihoods/pairwise.py#L102-L182)).
- Probit clamps z at ±3 and logit at ±8, for stability.
- qEUBO's theory uses logistic noise, but EUBO only needs the Gaussian posterior that Laplace
  gives. Keep probit. It is the default, it is the most exercised path, and the logit path has an
  open shape bug (below).

**Known numerical issues.**

- **Fit is a Laplace mode solved with `scipy.optimize.fsolve`**, with `xtol=1e-6` and
  `maxfev=100` ([`#L510-L599`](https://github.com/meta-pytorch/botorch/blob/v0.18.1/botorch/models/pairwise_gp.py#L510-L599)).
  The initial guess is "winning count with perturbation", using
  **`0.05 * np.random.standard_normal`**
  ([`#L540-L550`](https://github.com/meta-pytorch/botorch/blob/v0.18.1/botorch/models/pairwise_gp.py#L540-L550)).
  Seed `np.random` per request so that answers are deterministic.
- **PSD guarding.** Jitter is added in 10× steps until the Cholesky factorisation succeeds
  ([`#L87-L114`](https://github.com/meta-pytorch/botorch/blob/v0.18.1/botorch/models/pairwise_gp.py#L87-L114)).
  PR #1755 added this for stability
  ([#1755](https://github.com/meta-pytorch/botorch/pull/1755)).
- **Duplicates are consolidated** at `atol=1e-4` in raw input units
  ([`#L175-L176`](https://github.com/meta-pytorch/botorch/blob/v0.18.1/botorch/models/pairwise_gp.py#L175-L176)).
  PR #1754 says this exists because "we would need to repetitively compare points to the
  incumbent"
  ([#1754](https://github.com/meta-pytorch/botorch/pull/1754)).
- **Open bug [#3458](https://github.com/meta-pytorch/botorch/pull/3458).** A comparison between
  two points that consolidate to one becomes `[i, i]`. With probit, that wrongly pushes the point's
  utility down. With logit, it raises an error. **Never send a comparison between Candidates
  closer than 1e-4.** The 1-JND minimum distance guarantees this.
- **Open PR [#3568](https://github.com/meta-pytorch/botorch/pull/3568).**
  - It reports a logit overflow and a probit `log_p` underflow, and prior-only
    `PairwiseGP(None, None)` breaking analytic EUBO.
  - It proposes a community `DualPairwiseGP` with ties.
  - It is not merged. Do not build the cold start on the prior-only model; use the warm-up pairs.

## 3. Pair generation and perceptual step sizes

**Free pairs versus incumbent-vs-challenger.**

- The incumbent strategy has a long history. Astudillo et al. (§2) summarise it. Brochu et al.
  select "the point that maximizes the posterior mean" and pair it with an EI point. Nielsen et
  al. 2014 use "the point preferred by the user in the previous query" with an EI point. Astudillo
  et al. then note: "For
  q = 2, qEUBO recovers this AF if we force the first alternative to be equal to the point
  preferred by the user in the previous query."
- So incumbent-vs-challenger is EUBO with one point fixed. In BoTorch that is `previous_winner`
  with q = 1, which optimises over d dimensions instead of 2d. It is a constrained version of the
  one-step-optimal free pair.
- **In practice:**
  - Free-pair EUBO matched or beat the incumbent variant in our simulation.
  - It costs about 0.25 s more per request (§7).
  - The incumbent variant gives the listener a stable reference, and attributes an Inaudible
    answer to a single reference point.

  Keep both behind a flag and decide in the synthetic-listener harness and `/prototype`.

**Warm-up.**

- The qEUBO experiments start with "4d queries chosen uniformly at random" (§5). For d = 4 that
  is 16 queries, too many for 30.
- The BoTorch tutorial starts with a single random pair.
- In our simulation, 4 warm-up pairs instead of 1 cut EUBO's median regret at k = 20 from 1.09
  to 0.74.
- Make the warm-up structured rather than random: one large step per Tuning Parameter around the
  Base EQ. These double as the first JND probes under ADR-0005.

**Perceptual step sizes and JND.**

- None of the BO papers above models a perceptual floor. EUBO happily proposes near-identical
  pairs late in a Session, when both points sit near the posterior argmax.
- Benavoli & Azzimonti's tutorial (arXiv:2403.11782, §3.3) formalises the "limit of
  discernibility" with Luce's model: x ≻ y iff u(x) > u(y) + δ, where δ is "the just noticeable
  difference".
- Two ways to keep proposals above the floor:
  1. Express every parameter in JND units before `Normalize`, so one unit is one current JND
     estimate.
  2. Constrain the pair to `Σ((x₁ − x₂)/JND)² ≥ 1`. `optimize_acqf` accepts
     `nonlinear_inequality_constraints`. I have not tested this here. Filtering the raw samples
     and the restart points is the simpler fallback.
- When a parameter's JND estimate grows (ADR-0005), the constraint grows with it.
- A retired parameter is removed from the search space: its bound is fixed at the Base EQ value.

**Lessons from Nielsen.** Nielsen's systems compared a "new setting x̂*ₗ and the current best
setting x̂ₘₐₓ". They introduced the bivariate EI because the univariate one "is often maximized by
points arbitrarily close to the maximum" (thesis, §3.2). This is the same near-duplicate problem
the JND constraint addresses.

## 4. Inaudible / ties

**What exists in the literature.**

- **Thurstone (1927, *Psychol. Rev.* 34:273).** The law of comparative judgment: a probit model on
  latent differences. This is what `PairwiseProbitLikelihood` implements (Chu & Ghahramani 2005,
  ICML).
- **Glenn & David (1960, *Biometrics* 16:86), "Ties … using a modified Thurstone–Mosteller
  model".** A tie is the event |Δ + ε| ≤ τ. With probit that gives
  P(tie) = Φ((τ − Δ)/√2) − Φ((−τ − Δ)/√2). It is the direct tie extension of our likelihood.
- **Rao & Kupper (1967, *JASA* 62:194) and Davidson (1970, *JASA* 65:317).** The Bradley–Terry
  (logit) analogues. Rao–Kupper uses a threshold, and Davidson ties have probability proportional
  to √(πᵢπⱼ).
- **Luce's JND model**, as GP Model 2 in Benavoli & Azzimonti (arXiv:2403.11782 v6, §3.3).
  Strict preferences are u(x) − u(y) > δ, and "no noticeable difference" is |u(x) − u(y)| ≤ δ.
  They note this relation "is not an indifference relation" because it is not transitive. That is
  close to ADR-0005's "not a tie" wording.
- **Nguyen et al. 2021 (Top-k Ranking BO, AAAI; arXiv:2012.10688).**
  - x ≻ x′ iff u_x − u_x′ ≥ δ, and the threshold δ "enables the possibility of a tie". δ is
    learned by variational inference (§2.2).
  - They say ignoring ties "reduces the query efficiency of the BO algorithm" (§2.2).
- **Nielsen et al. (hearing aids).**
  - They let listeners say "no preference" by leaving a slider at the centre (y = 0.5). They used
    a Beta likelihood on the degree of preference (thesis §2 and Paper A; Paper D, Fig. 1).
  - One subject "was unable to hear any differences" and left the slider at the centre, and their
    model never converged for that subject (Paper D, §4). A second subject "was clearly unable to
    distinguish between different settings" and was excluded from the 4-D study (Paper H, §4.2).
- **BoTorch 0.18.1** has only probit and logit pairwise likelihoods. The tie support in #3568 is
  an open community PR.

**Verdict on ADR-0005.**

- **Confirmed.** An Inaudible answer is a sub-threshold event, not "equally liked". Every threshold
  model above treats it as |Δ| ≤ δ, and Luce's δ is literally a JND. Nielsen's data show that
  listeners who cannot discriminate should be detected and handled rather than modelled as
  preferring something. That supports ADR-0005's step-size growth and parameter retirement.
- **Challenged.** Dropping the answer from the GP throws away the information that the two
  Candidates' utilities are close.
- **Stock-BoTorch approximation.** Append both `[a, b]` and `[b, a]`.
  - Under probit, the pair's likelihood Φ(z)Φ(−z) is maximised at z = 0 and has curvature like a
    tie likelihood with a small τ. It counts as 2 observations, which slightly over-weights it.
  - In our simulation it ran without numerical problems.
  - It reduced EUBO's re-proposals of inaudible pairs, from 0.7 to 0.3 per Session, and left
    regret unchanged (k = 30: 0.60 against 0.67). On our toy problem, Inaudible answers were rare
    because the search box is much larger than the JND.
- **Attributing an Inaudible answer to a Tuning Parameter.** With multi-parameter pairs, attribute
  it to the parameter with the largest JND-normalised difference. Retire a parameter only when it
  was the dominant difference in Inaudible answers at large steps.

## 5. Stopping / convergence

Candidate rules, in order of how much they fit our model and budget:

1. **Expected improvement over the incumbent (EUBO with `previous_winner`).**
   - The statistic is `g = max_x E[max(f(x) − f(x_inc), 0)]`.
   - Nielsen et al. used the average of the same bivariate EI as their convergence measure:
     "when the average EI is zero or close to zero, no further improvement is to be expected"
     (thesis, Paper H, §2.2). They found it "somewhat conservative" (Paper H, §3.4), and in 4-D
     they had to estimate it along gradient paths with a "4-block running average" because it was
     noisy (§4.1).
   - It is the natural meaning of ADR-0008's "expected improvement … below a threshold".
2. **Argmax stability.** Nielsen et al. 2013 (Paper D, Fig. 4) plot "the cumulative euclidean
   change in the location of the maximum point". In our case, measure it in JND units per
   parameter.
3. **Probability the incumbent beats the best challenger**, P(f(x_inc) ≥ f(x*)), computed from the
   same posterior. It is easy to explain in the Session Report.
4. **Regret-bound stopping rules for BO.** Makarova et al. 2022 (arXiv:2104.08166), Ishibashi et
   al. 2023 (AISTATS) and Wilson 2024 (NeurIPS; arXiv:2402.16811).
   - They are principled, but were developed for regression BO with observed values.
   - Adapting them to a Laplace-approximated preference GP is research, not v1.

**Recommendation.**

- Combine rules 1 and 2, with a minimum of 10 Comparisons, and keep the cap at 30.
- In Nielsen's 4-parameter study, two runs "are seen not to have converged by the 30th
  iteration" (Paper H, §4.3). That is a reminder that the cap will bind for some
  listeners, and the Session Report should say so.
- ε needs calibration. On PairwiseGP's scale, a utility gap of 0.1 means a win probability of
  Φ(0.1/√2) ≈ 0.53, so ε = 0.1 is a sensible first guess.

## 6. Prior work in audio / hearing aids

- **Nielsen, Nielsen & Larsen 2015, "Perception-based personalization of hearing aids using
  Gaussian processes and active learning", IEEE/ACM TASLP 23(1), doi:10.1109/TASLP.2014.2377581.**
  The abstract, via OpenAlex, says: "ten hearing-impaired subjects … ten to twenty pairwise user
  assessments between different settings — equivalent to 5–10 min — is sufficient for
  personalization of up to four hearing-aid parameters". It also says the found setting "was
  significantly preferred … over the initial fitting".

  The full text is Paper H of J. B. Nielsen's DTU PhD thesis
  ([orbit.dtu.dk](https://backend.orbit.dtu.dk/ws/portalfiles/portal/108304925/phd325_Nielsen_JB.pdf)):
  - Each test was "30 iterations/comparisons", with an incumbent-vs-bEI-challenger design.
  - 10 practice comparisons were "used only to give the subjects an opportunity to learn".
  - Verification used 20 forced-choice trials against baseline, with a binomial test. **This is
    essentially our Verification design.**
  - In the 4-D study, "nine of ten subjects obtained a setting that was significantly preferred
    over the baseline".
- **Nielsen et al. 2013, "Efficient individualization of hearing aid processed sound", ICASSP,
  doi:10.1109/ICASSP.2013.6637677** (thesis Paper D).
  - 5 users, 2 parameters, 30 comparisons, slider answers with a "no preference" centre.
  - The system "discovers such preferences before the subjects have performed twenty comparisons
    in a worst case scenario".
- **Nielsen, Jensen, Hansen & Larsen 2013, "Personalized Audio Systems — A Bayesian Approach"**
  (AES Convention; thesis Paper F). A **five-band EQ** personalised with absolute MUSHRA-like
  ratings, not pairs. The thesis summary reports "a significant benefit of the active
  learning/sequential design approach".
- **Widex SoundSense Learn** (Townend, Nielsen & Balslev, *Hearing Review* 25(6):28–31, 2018).
  - This is the commercial descendant of the system above, and the article is a trade publication
    written by the vendor.
  - "Only 20 iterations are needed to reach an optimal setting."
  - 19 participants, of whom "89% … preferred the HA parameter settings" from SSL over No Active
    Classifier. There is no "no difference" option.
- **Ni, Lobarinas & Kehtarnavaz 2024** (arXiv:2406.09634). Multi-band Bayesian personalisation from
  paired comparisons. 8 hearing-impaired subjects found the personalised gains "six times more
  preferred" than the prescriptive ones. The abstract gives no comparison count.
- **Sonarworks SoundID** (vendor blog, not peer-reviewed): "over 150'000 people tested 520 unique
  sound profiles and 2.4M sound comparisons", which is about 16 per person, with a better profile
  "in just 90 seconds". The selection method is not published.
- **Not found.** I found no peer-reviewed paper that applies EUBO/qEUBO specifically to headphone
  EQ. The closest are the hearing-aid works above.

## 7. Latency

The scripts are in the session scratchpad and are not committed:

- `bench.py` runs the latency benchmark.
- `sim.py` runs §1's simulation.

Both run with `uv venv` + `uv pip install botorch`. The search space is d = 5 (4 gains plus the
presence frequency in Hz, normalised with fixed bounds), and the histories are synthetic
probit-noisy. Each cell is the median of 5 histories. The machine is an Apple M5 with
`torch.set_num_threads(1)`. `optimize_acqf` used `num_restarts=4, raw_samples=256`. The tutorial
uses 3 and 512.

| n comparisons | fit | free-pair EUBO acq | total (max) | incumbent EUBO total (max) | qEUBO total | BALD total |
|---|---|---|---|---|---|---|
| 10 | 24 ms | 317 ms | 346 ms (414) | 58 ms (92) | 253 ms | 35 ms |
| 20 | 39 ms | 286 ms | 319 ms (531) | 76 ms (160) | 291 ms | 55 ms |
| 30 | 56 ms | 256 ms | 300 ms (536) | 110 ms (229) | 345 ms | 78 ms |
| 40 | 59 ms | 270 ms | 367 ms (509) | 125 ms (145) | 329 ms | 80 ms |

**Notes.**

- **BALD's very short acquisition time is suspicious.** It is probably an early L-BFGS stop on the
  MC objective. Do not read it as a quality-equivalent result.
- **Speculative prefetch (ADR-0002).** These runs used incumbent EUBO.
  - Three requests in 3 parallel processes (1 thread each) took **214 ms median wall-clock at
    n = 30 and 163 ms at n = 40**, with a maximum of 230 ms.
  - The same 3 back to back in one process took 336 ms and 364 ms median, with a maximum of
    465 ms.
  - With free-pair EUBO, sequential would be about 1 to 1.1 s on this CPU.
- **Feasibility.** Both modes fit in 1 to 2 s with headroom.
- **Cloud Run.** Its vCPUs are slower than an M5 core. I did not measure them. Two settings help:
  - At least 2 vCPU, or `concurrency=1`, so the three speculative requests fan out to separate
    CPUs rather than queue.
  - `torch.set_num_threads(1)`, because the matrices are tiny (≤ 80×80).
- **Fit cost** grows only mildly up to n = 40, about 60 ms, because the Laplace system is tiny.
  Acquisition optimisation dominates, and `num_restarts` and `raw_samples` are the tuning knobs.

## References

- Astudillo, Lin, Bakshy, Frazier. qEUBO: A Decision-Theoretic Acquisition Function for
  Preferential Bayesian Optimization. AISTATS 2023. arXiv:2303.15746.
- Lin, Astudillo, Frazier, Bakshy. Preference Exploration for Efficient Bayesian Optimization with
  Multiple Outcomes. AISTATS 2022. arXiv:2203.11382.
- Houlsby, Huszár, Ghahramani, Lengyel. Bayesian Active Learning for Classification and Preference
  Learning. arXiv:1112.5745, 2011.
- González, Dai, Damianou, Lawrence. Preferential Bayesian Optimization. ICML 2017.
  arXiv:1704.03651.
- Sui, Zhuang, Burdick, Yue. Multi-dueling Bandits with Dependent Arms. UAI 2017.
  arXiv:1705.00253.
- Siivola, Dhaka, Andersen, González, Moreno, Vehtari. Preferential Batch Bayesian Optimization.
  MLSP 2021. arXiv:2003.11435.
- Nguyen, Tay, Low, Jaillet. Top-k Ranking Bayesian Optimization. AAAI 2021. arXiv:2012.10688.
- Benavoli, Azzimonti. A tutorial on learning from preferences and choices with Gaussian
  Processes. arXiv:2403.11782 (v6, 2026).
- Chu, Ghahramani. Preference learning with Gaussian processes. ICML 2005.
  doi:10.1145/1102351.1102369.
- Brochu, de Freitas, Ghosh. Active Preference Learning with Discrete Choice Data. NeurIPS 2007.
- Thurstone. A law of comparative judgment. *Psychological Review* 34(4):273–286, 1927.
- Glenn, David. Ties in Paired-Comparison Experiments Using a Modified Thurstone–Mosteller Model.
  *Biometrics* 16(1):86, 1960.
- Rao, Kupper. Ties in Paired-Comparison Experiments: A Generalization of the Bradley–Terry Model.
  *JASA* 62(317):194–204, 1967.
- Davidson. On Extending the Bradley–Terry Model to Accommodate Ties in Paired Comparison
  Experiments. *JASA* 65(329):317–328, 1970.
- Hvarfner, Hellsten, Nardi. Vanilla Bayesian Optimization Performs Great in High Dimensions.
  ICML 2024. arXiv:2402.02229.
- Makarova et al. Automatic Termination for Hyperparameter Optimization. arXiv:2104.08166.
- Ishibashi, Karasuyama, Takeuchi, Hino. A stopping criterion for Bayesian optimization by the
  gap of expected minimum simple regrets. AISTATS 2023.
- Wilson. Stopping Bayesian Optimization with Probabilistic Regret Bounds. NeurIPS 2024.
  arXiv:2402.16811.
- Nielsen, Nielsen, Larsen. Perception-based Personalization of Hearing Aids using Gaussian
  Processes and Active Learning. IEEE/ACM TASLP 23(1), 2015. doi:10.1109/TASLP.2014.2377581.
- Nielsen, J. B. *Systems for Personalization of Hearing Instruments — A Machine Learning
  Approach*. PhD thesis, DTU Compute PHD-2014 No. 325, published 2015. Contains Papers A, D, F, G and H.
- Nielsen, Nielsen, Larsen et al. Efficient individualization of hearing aid processed sound.
  ICASSP 2013. doi:10.1109/ICASSP.2013.6637677.
- Townend, Nielsen, Balslev. SoundSense Learn — Listening Intention and Machine Learning.
  *Hearing Review* 25(6):28–31, 2018.
- Ni, Lobarinas, Kehtarnavaz. Efficient Personalization of Amplification in Hearing Aids via
  Multi-band Bayesian Machine Learning. arXiv:2406.09634, 2024.
- BoTorch v0.18.1:
  [`models/pairwise_gp.py`](https://github.com/meta-pytorch/botorch/blob/v0.18.1/botorch/models/pairwise_gp.py),
  [`models/likelihoods/pairwise.py`](https://github.com/meta-pytorch/botorch/blob/v0.18.1/botorch/models/likelihoods/pairwise.py),
  [`acquisition/preference.py`](https://github.com/meta-pytorch/botorch/blob/v0.18.1/botorch/acquisition/preference.py),
  [`tutorials/preference_bo`](https://github.com/meta-pytorch/botorch/blob/v0.18.1/tutorials/preference_bo/preference_bo.ipynb);
  PRs [#1460](https://github.com/meta-pytorch/botorch/pull/1460),
  [#1754](https://github.com/meta-pytorch/botorch/pull/1754),
  [#1755](https://github.com/meta-pytorch/botorch/pull/1755),
  [#3458](https://github.com/meta-pytorch/botorch/pull/3458),
  [#3568](https://github.com/meta-pytorch/botorch/pull/3568).
