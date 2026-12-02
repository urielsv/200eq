# AutoEQ data: license, format and coverage

Research for issue #3. Researched 2026-12-02 against `jaakkopasanen/AutoEq` at commit
[`7ae0f56`](https://github.com/jaakkopasanen/AutoEq/tree/7ae0f56d53074872b028649617a22bbb4232feb7)
(HEAD of `master`, committed 2025-07-20). In this document `@SHA` means
`https://github.com/jaakkopasanen/AutoEq/blob/7ae0f56d53074872b028649617a22bbb4232feb7/`.

## Answer

- **License.** Only the code is MIT. The measurement data, result files and targets carry no license.
  The author says the MIT license "was intended to cover only the code, and not the data", and that
  he does not own the measurement data and "cannot technically give permission to distribute it".
  The upstream sources differ. Rtings' Terms of Use forbid systematic downloading to build a
  database, derivative works and commercial use without written consent. oratory1990's preset list
  reportedly says "Unlicensed commercial use is prohibited", but I could not verify that firsthand.
  I found no public terms for crinacle, and crinacle's raw data is kept out of the repo on purpose.
  **Treat the data as "attribution required, permission unclear". Make each source something the
  pipeline can switch off.**
- **Which files give a Base EQ.** Each result lives in
  `results/<source>/<rig + form>/<model>/`. In that folder, `<model> ParametricEQ.txt` holds the
  preamp and 10 filters (LSC/PK/HSC with Fc, gain and Q). `<model>.csv` holds the full curves:
  `raw`, `target`, `error`, `equalization`, `parametric_eq` and others. **The precomputed results
  do not all use Harman.** Over-ears use *Harman over-ear 2018 without bass* plus a 6 dB shelf at
  105 Hz (or the version adapted to each rig). Most in-ears use AutoEq's own *AutoEq in-ear*
  target plus an 8 dB shelf, **not Harman in-ear 2019**.
- **Coverage.** The recommended index lists 6,033 models: 3,860 in-ear, 2,062 over-ear and 111
  earbud. These come from 8,850 result folders across 23 sources. 1,531 models were measured by
  more than one source. Data updates are now rare: 4 data commits in 2024, 4 in 2025, and none
  since 2025-07-20. The PyPI package was last released as `autoeq` 4.1.2 on 2023-12-11.
- **Computing our own Base EQ.** Yes. `autoeq` 4.1.2 provides
  `FrequencyResponse.process(...)` and `optimize_parametric_eq(...)`, and lets us choose the target,
  bass shelf, filter count and types, and Fc/Q/gain limits. This is how we get a true Harman target
  for IEMs and a filter budget that leaves room for the Personal Layer. It also gives the Session
  Report the exact Target Curve and error curves. Two catches:
  1. The package needs Python `<3.12` with numpy 1.24 and scipy 1.10.
  2. **crinacle's numeric data is not in the repo.** For 1,513 recommended models (1,314 of them
     IEMs) crinacle is the preferred source, and only its precomputed `ParametricEQ.txt` exists.
- **Recommendation.**
  1. Pin an AutoEq commit and walk `results/` the way AutoEq's own indexer does.
  2. Recompute the Base EQ ourselves from each result CSV's `raw` column. Use the rig-matched
     Harman target, and take the filter budget from shared config (ADR-0003).
  3. Keep every source for a model, ranked with AutoEq's priority list. The highest-ranked one is
     the default.
  4. Emit a small index JSON plus one JSON shard per model.
  5. Bump the pinned commit by hand, emit a diff report, and keep model IDs stable.
  6. Before launch, decide what to do about crinacle, Rtings and oratory1990.

## 1. Licensing

### 1.1 AutoEq code, data, results and targets

| Item | Status | Source |
|---|---|---|
| Code (`autoeq/`, `dbtools/`, `webapp/`) | MIT, "Copyright (c) 2018-2022 Jaakko Pasanen" | [`LICENSE`](https://github.com/jaakkopasanen/AutoEq/blob/7ae0f56d53074872b028649617a22bbb4232feb7/LICENSE); [`pyproject.toml`](https://github.com/jaakkopasanen/AutoEq/blob/7ae0f56d53074872b028649617a22bbb4232feb7/pyproject.toml) classifier `License :: OSI Approved :: MIT License` |
| PyPI package `autoeq` | MIT, ships `/autoeq` only. Targets, measurements and results are excluded from the wheel | `pyproject.toml` `[tool.hatch.build] exclude = ["/targets", "/measurements", "/results", ...]` |
| `measurements/`, `results/`, `targets/` | **No license.** The author says MIT covers code only | [issue #790](https://github.com/jaakkopasanen/AutoEq/issues/790) comment by `jaakkopasanen`, 2025-03-30: "You're right in that the license was intended to cover only the code, and not the data. I'll make that more clear somehow." |
| Reuse of results in other apps | Grey area, per the author | [issue #1101](https://github.com/jaakkopasanen/AutoEq/issues/1101), `jaakkopasanen`, 2026-11-11: "The usage of data and results is a bit gray area. I don't own the measurement data and therefore cannot technically give permission to distribute it, although if it was up to me, I'd let anyone use anything for free for any use. I'm not a layer, but I do believe that the measurement data owners have no claim for the results data. [...] I know that many other apps use the results data and there has not been any problems as far as I know (yet)." |
| Commercial reuse of results and targets | Asked, **not answered** (still open) | [issue #1107](https://github.com/jaakkopasanen/AutoEq/issues/1107), opened 2026-11-22 |
| autoeq.app service | "intended for personal use but also commercial use is permitted"; "not to put unnecessary load on the service" | [`webapp/data/legal/terms-of-service.html`](https://github.com/jaakkopasanen/AutoEq/blob/7ae0f56d53074872b028649617a22bbb4232feb7/webapp/data/legal/terms-of-service.html) |

### 1.2 Upstream measurement sources

The README lists oratory1990, crinacle, Innerfidelity, Rtings and "legacy headphone.com" as the main
sources ([`README.md`](https://github.com/jaakkopasanen/AutoEq/blob/7ae0f56d53074872b028649617a22bbb4232feb7/README.md) lines 10–15).
At this commit `results/` also holds 18 community sources, mostly squig.link sites
([`dbtools/db.ipynb`](https://github.com/jaakkopasanen/AutoEq/blob/7ae0f56d53074872b028649617a22bbb4232feb7/dbtools/db.ipynb), "Squig.link" cells).

| Source | How AutoEq gets it | Terms found (primary) |
|---|---|---|
| **Rtings** | Crawls `rtings.com/headphones/1-[2,4,5,6,7,8]/graph` and downloads the raw FR JSON (`db.ipynb` cell "Rtings") | [Terms of Use](https://www.rtings.com/company/terms-of-use) (fetched 2026-12-02): material may be used "for User's personal private and non-commercial use only, provided that User does not: (a) download or print any Material in a systematic or regular manner to create a database [...] (c) modify, translate, reverse engineer, reproduce, decompile, disassemble or create derivative works of any of the Material; (d) rent, lease, sub-license, loan, copy, commercially exploit [...] without RTINGS prior written consent." **This is the most restrictive source.** |
| **oratory1990** | Parses the PDFs linked from the [r/oratory1990 preset list](https://www.reddit.com/r/oratory1990/wiki/index/list_of_presets/). The PDFs are hosted on Dropbox and listed in [`measurements/oratory1990/name_index.tsv`](https://github.com/jaakkopasanen/AutoEq/blob/7ae0f56d53074872b028649617a22bbb4232feb7/measurements/oratory1990/name_index.tsv) | **Unverified.** Reddit refused automated fetches (HTTP 403). A third party in [#1101](https://github.com/jaakkopasanen/AutoEq/issues/1101) quotes the list as saying "Unlicensed commercial use is prohibited". The sample PDF I downloaded (Sennheiser HD800) carries only the credit "by oratory1990" and no license text. Someone should read the wiki page by hand. |
| **crinacle** | Data from crinacle's Drive folder, copied into `measurements/crinacle/raw_data/` (`db.ipynb` cell "Crinacle") | No terms page found. `crinacle.com/terms/` and `/terms-of-service/` return 404, and the home, graphs and contact pages have no data-use notice. **The raw data is excluded from the repo on purpose.** [`.gitignore`](https://github.com/jaakkopasanen/AutoEq/blob/7ae0f56d53074872b028649617a22bbb4232feb7/.gitignore) ignores `measurements/crinacle/*data*/`, `measurements/crinacle/Raw measurements (Patreon)/` and `results/crinacle/*/*/*.csv`. At this commit `results/crinacle` has 2,031 `ParametricEQ.txt` files and **0** CSVs. |
| **Innerfidelity** (Stereophile) | Historical dataset (`dbtools/innerfidelity_crawler.py`) | **Unverified.** The Stereophile page returned 403 to automated fetches. |
| **Headphone.com Legacy** | Historical dataset (`dbtools/headphonecom_crawler.py`) | Not checked. The company no longer publishes these measurements (README line 15). |
| **squig.link community sites** (Super Review, ToneDeafMonk, Jaytiss, …) | `SquigCrawler` reads each site's phone book. `name_index.tsv` records the URL per source | The [squig.link](https://squig.link/) landing page has no terms. The per-site terms were not checked. |

**Practical reading (not legal advice).** Facts themselves are generally not copyrightable, but
a database can be protected by terms of use or, in the EU, by sui generis database right. Rtings
says plainly that systematic copying and commercial use need consent. AutoEq's author does not
claim to grant rights over the data. So, for 200eq:
- Credit the measurement source and rig on every Base EQ.
- Put each source behind an allowlist in the pipeline config.
- Get written permission from Rtings, oratory1990 and crinacle before any commercial use. If we
  ship raw measurement curves (the Session Report needs them), ask before any public launch.

## 2. Repository structure and file formats

### 2.1 Layout

Of the 75,797 tracked files at this commit:

- `measurements/<source>/data/<form>/[<rig>/]<model>.csv`: raw measurement, two columns
  `frequency,raw` on a log grid from 20 Hz (for example
  `measurements/oratory1990/data/over-ear/Sennheiser HD 800.csv`, 695 rows). There are 6,797 files
  (4,155 in-ear, 2,514 over-ear, 128 earbud). crinacle's are missing (§1.2).
- `measurements/<source>/name_index.tsv`: columns `url, source_name, name, form, rig`. It maps the
  source's own name to AutoEq's canonical model name, or `ignore`. **This is what unifies one model
  across sources.**
- `results/<source>/<rig + form>/<model>/`. The rig is optional; examples are
  `results/oratory1990/over-ear/…`, `results/crinacle/711 in-ear/…` and
  `results/Rtings/Bruel & Kjaer 5128 over-ear/…`. Each folder holds:
  - `<model> ParametricEQ.txt`: EqualizerAPO format, `Preamp: -6.1 dB` then
    `Filter n: ON {LSC|PK|HSC} Fc … Hz Gain … dB Q …`. It has 10 filters (see §3).
  - `<model> FixedBandEQ.txt`, `<model> GraphicEQ.txt` (EqualizerAPO GraphicEQ, 127 points) and
    `<model> minimum phase {44100,48000}Hz.wav` (convolution FIR).
  - `<model>.csv` with columns
    `frequency,raw,smoothed,error,error_smoothed,equalization,parametric_eq,fixed_band_eq,equalized_raw,equalized_smoothed,target`.
    Missing for crinacle.
  - `README.md` with markdown filter tables. It says "You can use filters 1-5 or 1-10" and gives
    the preamp for each, and it includes `<model>.png`.
- `results/README.md` (recommended list, one per model), `results/INDEX.md` (all 8,850 results),
  `results/<source>/README.md`, `results/RANKING.md` (Harman preference score) and
  `results/hesuvi.zip`. All of these are generated by
  [`dbtools/update_result_indexes.py`](https://github.com/jaakkopasanen/AutoEq/blob/7ae0f56d53074872b028649617a22bbb4232feb7/dbtools/update_result_indexes.py).
- `targets/*.csv`: the target curves, `frequency,raw`. Rig variants have a prefix (`HMS II.3 …`,
  `crinacle EARS + 711 …`, `LMG 5128 0.6 without bass`, `JM-1 with Harman treble filter`).
- `webapp/data/targets.json`: for each target, a `label`, a `bassBoost` `{fc, q, gain}` and lists
  of `compatible` and `recommended` `{source, form, rig}`. **This is the machine-readable map from
  source and rig to target.**
- **No JSON or CSV index of results is committed.** `webapp/data/entries.json` and
  `measurements.json` are generated by `update_result_indexes.py` but git-ignored (`.gitignore`
  `webapp/data/*`).
- `peq.yaml`: an example PEQ optimizer config.

### 2.2 autoeq.app API

[`webapp/main.py`](https://github.com/jaakkopasanen/AutoEq/blob/7ae0f56d53074872b028649617a22bbb4232feb7/webapp/main.py)
(FastAPI) serves these endpoints:

- `GET /entries`: `{model: [{form, rig, source}, …]}`. Sources are sorted by priority.
- `GET /targets`
- `GET /playlist`
- `POST /equalize`: runs the optimizer on the server.

On 2026-12-02 `https://autoeq.app/entries` returned 6,033 models, the same as `results/README.md`.
The API has no documentation or versioning, and the ToS asks users not to load the server. **Do not
build the pipeline on it.** It is useful only as a cross-check.

### 2.3 Coverage (at `7ae0f56`)

From `results/README.md`, which lists the best source per model, and `results/INDEX.md`:

| | Recommended (unique models) | All results |
|---|---|---|
| In-ear | 3,860 | 5,800 |
| Over-ear | 2,062 | 2,922 |
| Earbud | 111 | 128 |
| **Total** | **6,033** | **8,850** |

Recommended models per source:

| Source | Models |
|---|---|
| crinacle | 1,513 |
| Innerfidelity | 765 |
| oratory1990 | 733 |
| Super Review | 579 |
| Rtings | 562 |
| ToneDeafMonk | 256 |
| 17 others | ≤196 each |

Number of sources per model (from `/entries`):

| Sources | Models |
|---|---|
| 1 | 4,502 |
| 2 | 876 |
| 3 | 364 |
| 4 or more | 291 |

**Effect of dropping sources** (computed from `/entries`, falling back to the next source in
priority order):

| Excluded | Models left | In-ear | Over-ear |
|---|---|---|---|
| none | 6,033 | 3,860 | 2,062 |
| crinacle | 4,859 | 2,837 | 1,911 |
| crinacle + Rtings | 4,296 | 2,606 | 1,603 |
| crinacle + Rtings + oratory1990 | 3,874 | 2,506 | 1,283 |

### 2.4 Update cadence

Commits touching `results/` or `measurements/` (`git log --format=%cs -- results measurements`):

| Year | Commits |
|---|---|
| 2018 | 74 |
| 2019 | 49 |
| 2020 | 105 |
| 2021 | 29 |
| 2022 | 23 |
| 2023 | 93 |
| 2024 | 4 |
| 2025 | 4 |
| 2026 | 0 |

The last data commit is `7ae0f56` "New measurements and results" (2025-07-20). Updates are
manual. The maintainer runs the crawlers in `dbtools/db.ipynb`, and each one needs ChromeDriver,
Ghostscript and interactive name prompts. **Expect irregular, batch updates months or years apart,
not a feed.** The repository's `pushed_at` of 2026-11-30 comes from dependabot branches, not from
data.

## 3. How the precomputed Base EQ is made

The settings come from `update_results()` in `dbtools/db.ipynb` (cells 84–137):

- **PEQ:** `parametric_eq_config = [PEQ_CONFIGS['4_PEAKING_WITH_LOW_SHELF'], PEQ_CONFIGS['4_PEAKING_WITH_HIGH_SHELF']]`.
  This is 5 + 5 filters optimized one after the other:
  - First: a low shelf at 105 Hz, Q 0.7, plus 4 peaking filters, optimized up to 10 kHz.
  - Second: a high shelf at 10 kHz, Q 0.7, plus 4 more peaking filters.
  - This is why the README says "use filters 1-5 or 1-10".
  - Default limits ([`autoeq/constants.py`](https://github.com/jaakkopasanen/AutoEq/blob/7ae0f56d53074872b028649617a22bbb4232feb7/autoeq/constants.py) lines 45–57):
    - Peaking: Fc 20 Hz–10 kHz, Q 0.18248–6, gain ±20 dB.
    - Shelves: Q 0.4–0.7.
  - Equalization curve limits: max boost `DEFAULT_MAX_GAIN = 6.0` dB, max slope 18 dB/oct.
- **Preamp:** `-max(compound PEQ response)`
  (`FrequencyResponse.write_eqapo_parametric_eq`, [`autoeq/frequency_response.py`](https://github.com/jaakkopasanen/AutoEq/blob/7ae0f56d53074872b028649617a22bbb4232feb7/autoeq/frequency_response.py) lines 199–214).
- **Sample rate:** the filters are optimized at `fs[0] = 44100`.
- **Filters:** RBJ-cookbook biquads with Q-parameterized shelves (`autoeq/peq.py`).
  - The Web Audio `BiquadFilterNode` ignores Q for `lowshelf`/`highshelf`
    ([Web Audio spec](https://webaudio.github.io/web-audio-api/#BiquadFilterNode)). Its shelves have
    a fixed slope that matches Q ≈ 0.707. That is close to AutoEq's Q 0.7, but not exact, and not
    valid for other shelf Qs.
  - The web app should either fix shelf Q at 0.707 in our optimizer, or apply shelves through an
    `IIRFilterNode` with coefficients we compute.
- **Targets by (source, rig, form)**. The bass shelf gain comes from `DEFAULT_BASS_BOOST_GAINS`
  in `constants.py`:

| Results | Target | Bass shelf |
|---|---|---|
| over-ear on GRAS/KEMAR-style rigs (oratory1990, crinacle GRAS 43AG-7, most squig sites) | Harman over-ear 2018 without bass | +6 dB |
| over-ear, HMS II.3 (Innerfidelity, Rtings HMS, Headphone.com) | HMS II.3 Harman over-ear 2018 without bass | +6 dB |
| over-ear, B&K 5128 (Rtings 5128, HypetheSonics) | LMG 5128 0.6 without bass | +6 dB |
| over-ear, crinacle EARS + 711 | crinacle EARS + 711 Harman over-ear 2018 without bass | +6 dB |
| **in-ear on 711 / IEC 60318-4 couplers** (oratory1990, crinacle 711, all squig sites) | **AutoEq in-ear** | +8 dB |
| in-ear, HMS II.3 | HMS II.3 AutoEq in-ear | +8 dB |
| in-ear, B&K 4620 / 5128 (crinacle 4620, Rtings 5128, HypetheSonics 5128) | JM-1 with Harman treble filter | +6.5 dB |
| in-ear, HypetheSonics GRAS RA0045 | Harman over-ear 2018 without bass (as written in cell 112) | +6 dB |

For comparison, `Harman in-ear 2019 without bass` has a default shelf of +9.5 dB.
`targets.json` lists *Harman in-ear 2019* as `compatible` with 711-coupler sources, but its
`recommended` list is empty.

**AutoEq in-ear vs Harman in-ear 2019** (both without bass, relative to 1 kHz, from
`targets/AutoEq in-ear.csv` and `targets/Harman in-ear 2019 without bass.csv`):

| | 2 kHz | 3 kHz | 5 kHz |
|---|---|---|---|
| AutoEq in-ear | +5.0 dB | +7.8 dB | +6.3 dB |
| Harman in-ear 2019 | +5.8 dB | +9.3 dB | +7.7 dB |

The bass shelf is also 8 dB instead of 9.5 dB. In short, **AutoEq's precomputed IEM results are
not "Harman"**, and our glossary defines the Target Curve as Harman by default.

The result files do not record which target was used. It can only be worked out from the
(source, rig, form) mapping above or from `targets.json`.

## 4. Computing our own Base EQ with the `autoeq` package

**API** (from the [package README](https://github.com/jaakkopasanen/AutoEq/blob/7ae0f56d53074872b028649617a22bbb4232feb7/autoeq/README.md)
and `frequency_response.py`):

```python
from autoeq.frequency_response import FrequencyResponse
from autoeq.constants import PEQ_CONFIGS
target = FrequencyResponse.read_csv('targets/Harman in-ear 2019 without bass.csv')
fr = FrequencyResponse.read_csv('<model>.csv')          # uses the `raw` column
fr.process(target=target, bass_boost_gain=9.5, bass_boost_fc=105, bass_boost_q=0.7,
           max_gain=6.0, max_slope=18.0)                # interpolate, center, compensate, smoothen, equalize
peqs = fr.optimize_parametric_eq(my_config, fs=48000)   # my_config: dict like PEQ_CONFIGS / peq.yaml
```

A PEQ config ([`peq.yaml`](https://github.com/jaakkopasanen/AutoEq/blob/7ae0f56d53074872b028649617a22bbb4232feb7/peq.yaml),
`PEQ_CONFIGS`) sets:
- the filter list and types (`PEAKING`, `LOW_SHELF`, `HIGH_SHELF`), each with a fixed or bounded
  `fc`, `q` and `gain`;
- `filter_defaults`;
- optimizer bounds (`min_f`, `max_f`, `max_time`, `min_std`).

**What computing it ourselves buys us:**
1. **The Target Curve we promise.** We can use Harman in-ear 2019 for IEMs, or make the target a
   per-Profile setting, instead of the hidden *AutoEq in-ear*. Rig-specific variants still apply:
   HMS II.3 and 5128 data must use the compensated targets above.
2. **A filter budget shared with the Personal Layer.** For example, Base EQ = 8 PK + 2 shelves,
   with the Personal Layer's bass, presence and treble moves added as their own filters. Then the
   exported Profile still fits the target apps' slot limits. The device configs in `PEQ_CONFIGS`
   (`QUDELIX_5K`, `POWERAMP_EQUALIZER`, `MOONDROP_FREE_DSP`, …) already encode those limits.
   This belongs with ADR-0003's shared parameters.
3. **Shelves that are easy to render.** We can choose shelf Q to suit Web Audio (§3), set
   `fs = 48000`, and set our own max boost and preamp headroom (`PREAMP_HEADROOM = 0.2` exists in
   constants but is not used for `ParametricEQ.txt`).
4. **The Session Report curves for free.** The computed object holds `raw`, `target`, `error`,
   `equalization` and `parametric_eq` on one grid, which is what the report plots.
5. **No dependence on upstream re-runs** when we change the target or limits.

**Costs and limits:**
- `autoeq` 4.1.2 needs Python `>=3.8,<3.12` and pins `numpy~=1.24.4`, `scipy~=1.10.1` and
  `matplotlib~=3.7.3` (`pyproject.toml`). Run it in its own uv environment on Python 3.11 under
  `pipeline/`, separate from the engine.
- No release since 2023-12-11 (PyPI). Treat it as frozen.
- **No raw data for crinacle** (§1.2). The pipeline could recompute from the `raw` column of any
  other source's result CSV. For crinacle-preferred models it must either:
  - fall back to the next-priority source that has a CSV, or
  - use crinacle's precomputed `ParametricEQ.txt` (AutoEq in-ear target, no FR curve), or
  - drop the model.
- The `raw` column in result CSVs has been interpolated and centered, not left as the original
  measurement. That is fine as optimizer input, because `process()` interpolates and centers anyway.
  Where `measurements/<source>/data/...csv` exists it is the more original copy.

## 5. Recommended ingest approach (offline Python pipeline → JSON)

1. **Pin the input.**
   - Fetch AutoEq at a fixed commit SHA (shallow or blobless clone, or a tarball). The working
     tree is about 4.4 GB, and we only need `results/**/*.csv`, `*ParametricEQ.txt`, `targets/`,
     `webapp/data/targets.json` and `measurements/*/name_index.tsv`, so sparse-checkout keeps it
     small.
   - Record the SHA in the output manifest.
2. **Enumerate entries** the way `update_result_indexes.py` does:
   - Walk `results/*/*/*/README.md`.
   - Parse `source`, `rig` and `form` from the path (`ResultPath`).
   - Group by canonical model name. Source names are already unified through `name_index.tsv`.
   - Sort each group with `ResultPath.priorities`. Port that list verbatim into our config, with a
     note that it is a copy.
3. **Filter by source allowlist** (config, default per the §1.2 decision). Drop `form == earbud`
   or keep it, depending on the product decision.
4. **Compute the Base EQ per (model, source, rig).**
   - Pick the target: our Target Curve family (Harman over-ear 2018 or Harman in-ear 2019), in the
     rig-compensated variant from `targets.json` `compatible`.
   - Run `process()` and `optimize_parametric_eq()` with our shared PEQ config.
   - Compute the preamp from the compound response.
   - If there is no CSV (crinacle), apply the policy from §4 and set `base_eq.origin` to
     `"autoeq-precomputed"` with `target: "AutoEq in-ear"`, so the app can show it honestly.
5. **Multiple sources for one model.**
   - Keep all of them as `sources[]`, in priority order. The first is the default Base EQ.
   - Do not average across sources. Different couplers (711, 5128, HMS II.3, 4620) have different
     transfer functions and different targets.
   - Expose the source and rig in the UI ("measured by oratory1990 on GRAS") and on the exported
     Profile.
   - Store the chosen `source_id` in the Profile so that a later re-ranking does not silently swap
     a listener's Base EQ (ADR-0007: one Profile per headphone model).
6. **Output JSON.**
   - `index.json` (small, loaded at startup):
     `[{id, name, form, sources: [{source, rig}]}]`.
   - `models/<id>.json`:
     `{id, name, form, sources: [{source_id, source, rig, attribution_url, target_id, base_eq: {preamp_db, filters: [{type, fc, q, gain_db}]}, fr: {f[], raw[], target[]} }]}`.
     Put `fr` on a decimated log grid (for example 1/12 octave, about 120 points) for the Session
     Report.
   - `targets/<target_id>.json`.
   - `manifest.json`: `{autoeq_sha, built_at, counts, sources}`.
   - IDs: slug of the canonical name. `source_id` = slug of `source + rig + form`.
7. **Updates.**
   - Bump the pinned SHA by hand, perhaps in a scheduled CI job that only opens a PR when
     `master` moves.
   - The pipeline emits a diff report: models added, removed, renamed, and Base EQs whose filters
     changed by more than X dB.
   - Keep removed or renamed IDs as aliases, since AutoEq renames models (see the "Rename
     Measurements" cell in `db.ipynb`).
   - Never rewrite a published `source_id` in place.
   - Expect few updates (§2.4).
8. **Attribution.** Ship a credits page generated from `manifest.json`. It lists AutoEq (MIT, code
   and processing), each measurement source with its URL, and the rig.

## Open decisions for the map

- **Source policy.** Include Rtings (its ToU forbids it), oratory1990 ("unlicensed commercial
  use prohibited", unverified) and crinacle (no CSVs, terms unknown) in v1? Or ask them first?
  Excluding all three leaves 3,874 models (§2.3).
- **IEM Target Curve.** Harman in-ear 2019 (matches the glossary) or AutoEq in-ear (matches
  autoeq.app and community expectations)?
- **Filter budget** split between the Base EQ and the Personal Layer, per export target app.
- Whether to ship raw FR curves at all, which affects the Session Report and the licensing exposure.

## Sources

- AutoEq repo at `7ae0f56`:
  - `LICENSE`, `README.md`, `pyproject.toml`, `.gitignore`, `peq.yaml`
  - `autoeq/constants.py`, `autoeq/frequency_response.py`, `autoeq/peq.py`, `autoeq/README.md`
  - `dbtools/db.ipynb`, `dbtools/update_result_indexes.py`
  - `webapp/main.py`, `webapp/data/targets.json`, `webapp/data/legal/terms-of-service.html`
  - `results/README.md`, `results/INDEX.md`, `results/oratory1990/over-ear/Sennheiser HD 800/*`
  - `measurements/*/name_index.tsv`
  - Browse at https://github.com/jaakkopasanen/AutoEq/tree/7ae0f56d53074872b028649617a22bbb4232feb7
- AutoEq issues:
  - #790 https://github.com/jaakkopasanen/AutoEq/issues/790
  - #1101 https://github.com/jaakkopasanen/AutoEq/issues/1101
  - #1107 https://github.com/jaakkopasanen/AutoEq/issues/1107
- autoeq.app API: https://autoeq.app/entries (fetched 2026-12-02)
- PyPI: https://pypi.org/project/autoeq/ (latest 4.1.2, 2023-12-11)
- Rtings Terms of Use: https://www.rtings.com/company/terms-of-use (fetched 2026-12-02)
- oratory1990 preset list: https://www.reddit.com/r/oratory1990/wiki/index/list_of_presets/
  (not retrievable by automated client; needs manual check)
- crinacle: https://crinacle.com/ (no terms page found)
- Web Audio API, BiquadFilterNode: https://webaudio.github.io/web-audio-api/#BiquadFilterNode
