# Export targets and mobile EQ landscape

Research for issue #4. Researched 2026-12-02. Primary sources only: official docs and manuals, the apps' own sites and store listings, and source code (AutoEQ, RootlessJamesDSP, JDSP4Linux, eqMac). Anything that could not be confirmed from a primary source is marked **UNVERIFIED**.

Vocabulary follows `GLOSSARY.md`. A Profile is Base EQ (AutoEQ parametric filters) + Personal Layer (bass low shelf ~105 Hz, presence peak 2-5 kHz, treble high shelf ~8-10 kHz, L/R balance) + preamp (ADR 0003).

## Answer

**There is one lingua franca: the Equalizer APO parametric text format.** It looks like this:

```
Preamp: -6.2 dB
Filter 1: ON LSC Fc 105 Hz Gain 5.5 dB Q 0.70
Filter 2: ON PK Fc 3200 Hz Gain -2.0 dB Q 1.40
```

AutoEQ writes this as `ParametricEQ.txt`. Equalizer APO and Peace load it natively, and SoundSource (macOS) and RootlessJamesDSP's new parametric EQ import it with small dialect differences. The second file format worth shipping is `GraphicEQ.txt`. It is the only way into Wavelet, the main system-wide Android EQ, and Wavelet only accepts AutoEQ's exact 127-point frequency grid. Every other target is either manual entry (Neutron, Roon, eqMac, Qudelix) or a convolution WAV (JamesDSP, Viper, Roon, foobar2000).

**iOS listener today:** iOS has **no system-wide custom EQ path.** The only system-level options are Music-app EQ presets, which cover the Music app only, and Headphone Accommodations, a fixed tone/audiogram tuning for Apple and Beats headphones. Neither accepts a parametric Profile. A third-party app can only equalize its own playback. Realistically, an iOS listener can:
1. Enter filters by hand into **Neutron Music Player**. It has a 4-130 band parametric EQ and AutoEQ is the documented route for it, but it only works on local files. No documented file import exists (UNVERIFIED).
2. Use a **DAC/dongle with on-device PEQ** (e.g. Qudelix-5K, which AutoEQ supports). The EQ is entered through the vendor's app, then applies to all iOS audio. This is the only true system-wide iOS route.
3. Use the 8/16-band graphic EQ in an app like **Boom**. That only approximates the Profile, inside that app's own player.

There is no verified iOS app that imports `ParametricEQ.txt` (UNVERIFIED negative). For iOS, the deliverable is therefore a **readable filter table plus instructions**, not a file.

**Android listener today:** Android listeners have good options:
- **Wavelet** (5M+ installs, system-wide): imports `GraphicEQ.txt` only. L/R balance is a separate in-app control.
- **Poweramp** (50M+ installs, player only) and **Poweramp Equalizer** (5M+, system-wide): up to 64 parametric bands, ±15 dB, Q 0.1-12, and per-band L+R / L / R. AutoEQ txt import is reported only on the vendor's forum (partially verified).
- **RootlessJamesDSP** (100K+, system-wide, no root): the GraphicEQ "arbitrary response equalizer" and the convolver ship today. A parametric EQ that imports APO text exists on `master` but is **not in a tagged release** yet.
- **Neutron** (player only): manual parametric entry.

**Recommended v1 export set**, ranked by audience reach ÷ effort:

| Rank | Export | Covers | Effort |
|---|---|---|---|
| 1 | **APO ParametricEQ.txt** (AutoEQ dialect: `LSC`/`HSC`/`PK`, `Preamp:` first line) | Equalizer APO, Peace, Poweramp (import, partially verified), RootlessJamesDSP PEQ (unreleased), EasyEffects; also the human-readable source for manual entry | Trivial: a string template |
| 2 | **GraphicEQ.txt** (AutoEQ's exact 127-point grid, normalized to -0.2 dB max) | Wavelet, JamesDSP/RootlessJamesDSP, Equalizer APO | Low: evaluate the Profile's response at 127 fixed frequencies |
| 3 | **On-screen filter table + per-app instructions** (Fc / Gain / Q / type, preamp, balance) | iOS (Neutron, DAC apps), Roon, eqMac Expert, Qudelix, anything manual | Low: UI only |
| 4 | **SoundSource variant** (`LS`/`HS` instead of `LSC`/`HSC`, ≤32 filters) | SoundSource on macOS | Trivial: but small audience |
| Later | Convolution WAV (stereo FIR) | JamesDSP, Viper4Android, Roon, foobar2000; the only format besides APO `Channel:` that carries true per-ear EQ | Medium: FIR design, sample-rate variants |

**L/R balance in v1.** Balance is not expressible in GraphicEQ, SoundSource, or a single-curve ParametricEQ.txt.
- For APO/Peace, emit a `Channel: L` / `Channel: R` preamp block (natively supported).
- For Poweramp, it can be a per-channel band, but this is not verified via import.
- Everywhere else, show balance as an instruction such as "set balance to L -0.8 dB" in the app's own balance control (Wavelet, Neutron).

**Filter budget.** AutoEQ's default Base EQ is 10 filters: LSC 105 Hz Q 0.7, HSC 10 kHz Q 0.7, and 8 PK. The Personal Layer adds at most 3 more, for 13 total. That fits every parametric target (Poweramp 64, SoundSource 32, Neutron 130, APO/eqMac unlimited). Two caveats:
- Some manual-entry targets have smaller fixed configs in AutoEQ (Neutron/Poweramp/Qudelix use 10).
- AutoEQ's shelves sit at exactly the same Fc/Q as our bass shelf, so folding the Personal Layer into AutoEQ's own shelves would keep 10-11 filters. RBJ shelves are not exactly additive in dB, though, so the error must be checked before doing that.

## Comparison table

| Target | Platform / scope | Format & syntax | Filter types | Max filters | Gain / Q ranges | Preamp | Separate L/R |
|---|---|---|---|---|---|---|---|
| Equalizer APO | Windows, system-wide | Text config: `Preamp: <x> dB`, `Filter <n>: ON <Type> Fc <f> Hz Gain <g> dB Q <q>` (or `BW Oct`), `GraphicEQ: f g; f g; ...`, `Include:` [1] | PK/Modal/PEQ, LP/LPQ, HP/HPQ, BP, LS/LSC/HS/HSC (Q optional since 1.2.1; LSC/HSC also take `x dB` slope), `LS 6dB`/`12dB` corner variants, NO, AP [1] | No limit stated [1] | No limits stated [1] | `Preamp:` line [1] | Yes, `Channel: L` / `Channel: R` sections [1] |
| Peace | Windows GUI over APO | Uses APO config; AutoEQ webapp says "import it to Peace by clicking Import" with APO ParametricEq file [2][3] | peak, low/high pass & shelf, band, notch, all pass [3] | "up to 31 ... sliders per channel/speaker (or unlimited)" [3] | not stated | "pre amplifying dB values ... (per channel/speaker)" [3] | Yes, per speaker (9 speakers) [3] |
| AutoEQ `ParametricEQ.txt` | file | CLI: `Preamp: {-max_gain:.1f} dB` then `Filter i: ON {PK\|LSC\|HSC} Fc {fc:.0f} Hz Gain {g:.1f} dB Q {q:.2f}` [4]. Webapp: same with preamp `.2f`, Fc `.1f` [5] | PK, LSC, HSC [4] | Default config 10 (LSC 105 Hz Q0.7, HSC 10 kHz Q0.7, 8 PK) [6] | Peaking Q 0.18-6, gain ±20, Fc 20-10k; shelf Q 0.4-0.7 [6] | First line, = -max boost [4] | No |
| AutoEQ `GraphicEQ.txt` | file | One line `GraphicEQ: 20 g; 21 g; ...; 19871 g`, gains `.1f`, 127 points at 20·1.0563^k (int), normalized so max = -0.2 dB, first point clamped ≤ 0 [7][8] | n/a (arbitrary response) | 127 points | n/a | Baked into the curve (normalized) [7] | No |
| Wavelet | Android, system-wide (uses DynamicsProcessing; Android 9+) | Import `GraphicEQ.txt` in **exactly** AutoEQ's format; "Adding, changing or removing frequency points will make the file incompatible"; file name becomes label [9] | GraphicEQ only; built-in 9-band graphic EQ [10] | 127 points (fixed grid) [9] | Imported files are normalized for loudness [9] | Auto/manual attenuator stage, not from file [10] | Balance is a separate in-app control, not in file [10] |
| Poweramp (player) / Poweramp Equalizer (system-wide) | Android | Parametric presets; app saves presets as JSON. AutoEQ "graphic and parametric formats supported" for import per vendor release notes (forum, **partially verified**: forum returned 403, seen only via search snippet) [11][12] | Low Pass, High Pass, Band Pass, Peaking, Low Shelf, High Shelf [11] | Parametric up to 64 bands; graphic 5-32 [11] | Band gain ±15 dB, Q 0.1-12, 20 Hz-24 kHz [11] | Preamp ±24 dB [11] | Yes: each band "on L+R, L or R" [11] |
| RootlessJamesDSP | Android, system-wide via internal audio capture, no root (DRM-blocking apps like Spotify need a patch) [13] | (a) "Arbitrary response equalizer" = APO GraphicEQ string [14][15]; (b) Convolver (WAV IR) [14]; (c) **Parametric EQ** importing APO text: regex `Filter N: ON <type> Fc <f> Hz Gain <g> dB Q <q>` + `Preamp:`, on `master` since 2026-02-24, **after** last tag v1.6.14 (2025-04-29) [16][17] | PEQ: PK, LSC/LS, HSC/HS; other types skipped [16] | not limited in model code [16] | not stated | PEQ: imported `Preamp:` applied [17] | Convolver: stereo IR; GraphicEQ/PEQ: no |
| JamesDSP (root / Linux) | Android root, Linux | Same engine: "Arbitrary response equalizer (also known as GraphicEQ from EqualizerAPO)", AutoEQ DB integration, convolver [15] | GraphicEQ / FIR / convolution | — | — | — | Convolver only |
| foobar2000 | Windows/macOS player | Built-in 18-band graphic EQ (SuperEQ) [18]; built-in Convolver DSP [19] | Graphic only (no built-in parametric) [18] | 18 bands | not stated (UNVERIFIED) | EQ preamp slider (UNVERIFIED) | Per-channel only with 3rd-party `foo_dsp_eqsplit` [20] |
| Roon (MUSE) | Win/Mac/Linux core, player only | Parametric EQ (manual entry, Mac/Windows UI only); Procedural EQ applies PEQ to selected channels; Convolution accepts zip of .wav/.flac/... IRs or `.cfg` [21][22] | "many of the most commonly discussed filter types" (types not listed in text: UNVERIFIED) [21] | not stated | not stated | Headroom Management filter [21] | Yes via Procedural EQ or multichannel IR [21][22] |
| eqMac | macOS, system-wide | Advanced EQ = fixed 10 bands (free); Expert EQ = "Unlimited bands, fully customizable (Filter Type, Frequency, Gain, Bandwidth)" (Pro); AutoEQ integration [23]. AutoEQ webapp: manual entry on Expert tab, no download [5] | Expert: configurable types (list not documented) | Unlimited (Expert) [23] | not stated | not stated | **No**: "Separate L/R Channel EQ" is on the roadmap; volume balance exists [23] |
| SoundSource | macOS, system-wide | Headphone EQ custom profile `.txt`: Preamp first line, then "up to 32 parametric filter settings"; load via "Add Other Profile…"; file name = profile name [24] | HP, LP, PK, **LS, HS** (not LSC/HSC) [24] | 32 [24] | not stated | `Preamp:` first line [24] | No (not documented) |
| Neutron Music Player | Android + iOS, player only | Parametric EQ, 4-130 bands; "Frequency Response Correction (5,000+ AutoEq presets ... fully user-definable)"; channel balance [25]. File import format **UNVERIFIED** (not documented); AutoEQ webapp offers manual entry only [5] | Low-shelf, Peak EQ, High-shelf (per AutoEQ webapp labels) [5] | 130 [25] | AutoEQ config: gain ±12, Q 0.1-5 [6] | yes (AutoEQ webapp lists Preamp) [5] | Balance only [25] |
| Boom | iOS (+Android), player only | 8 or 16-band custom graphic EQ, presets [26] | Graphic | 16 | not stated | not stated | No |
| iOS system | iOS | Music app EQ: choose a preset under Settings › Apps › Music › EQ, affects "the way music sounds in the Music app" [27]. Headphone Accommodations: Balanced Tone / Vocal Range / Brightness / Audiogram, Apple & Beats headphones only [28] | Presets / tone profiles | — | — | — | Audiogram fitting averages or uses better ear [28] |

## Details

### Equalizer APO and Peace (Windows)

- APO's configuration reference documents the full syntax, quoted in the table [1]. Filter number `n` is not interpreted and may be omitted [1]. No limit on filter count, gain or Q is documented.
- **L/R:** a `Channel: L` line scopes the following commands to the left channel, and `Channel: R` to the right [1]. A Profile can therefore carry L/R balance exactly:
  ```
  Preamp: -6.2 dB
  Filter 1: ON LSC Fc 105 Hz Gain 5.5 dB Q 0.70
  ...
  Channel: L
  Preamp: -0.8 dB
  Channel: all
  ```
  `Channel: all` resets the scope. Its exact keyword should be checked against [1] at implementation time.
- **Preamp:** a negative `Preamp:` line [1]. AutoEQ sets it to minus the compound filter max gain [4]. The README wording recommends an extra 0.1 dB [29].
- **Peace** is a GUI over APO. Its project page claims up to 31 sliders per channel/speaker, "unlimited if you will", a wide set of filter types, 9-speaker support, per-speaker preamp, and an AutoEQ interface [3]. The AutoEQ webapp exports the plain APO ParametricEq file for Peace and tells users to use Peace's Import button [5].

### AutoEQ formats and how autoeq.app exports

Sources: AutoEQ CLI source [4][6][7] and the webapp source in `webapp/ui/src/equalizers.js` [5].

- **ParametricEQ.txt (CLI)** comes from `write_eqapo_parametric_eq` [4]:
  - `Preamp: {-compound.max_gain:.1f} dB`
  - then `Filter {i}: ON {PK|LSC|HSC} Fc {fc:.0f} Hz Gain {gain:.1f} dB Q {q:.2f}`
- **ParametricEq.txt (webapp)** comes from `equalizerApoParametricEqString` in `utils.js` [8]. It is the same shape with preamp `.2f`, Fc `.1f`, Gain `.1f`, Q `.2f`. The download file name is `"<headphone> ParametricEq.txt"` [5][30].
- **GraphicEQ.txt** comes from `eqapo_graphic_eq` [7]:
  - Frequencies are `int(20·1.0563^k)`, giving 127 unique points from 20 to 19871 Hz. We recomputed this: 127 points.
  - Gains are shifted so the max is -0.2 dB (`PREAMP_HEADROOM = 0.2`), and the first point is clamped to ≤ 0.
  - Gains are written as `{f} {a:.1f}` joined by `; `.
- **Default parametric config** `8_PEAKING_WITH_SHELVES` [6]:
  - LOW_SHELF at Fc 105 Hz, Q 0.7 and HIGH_SHELF at Fc 10 kHz, Q 0.7.
  - 8 PEAKING filters with Fc 20-10 kHz, Q 0.18248-6, gain ±20 dB.
  - Shelf Q is constrained to 0.4-0.7.
- **Per-app configs** [6]:

  | Config | Layout | Gain | Peaking Q |
  |---|---|---|---|
  | Poweramp | 2 shelves + 8 PK | ±15 dB | 0.1-12 |
  | Neutron | 2 shelves + 8 PK | ±12 dB | 0.1-5 |
  | Qudelix-5K | 2 shelves + 8 PK | ±12 dB | 0.1-7 |
  | USB Audio Player PRO | 2 shelves + 8 PK | ±20 dB | 0.1-10 |
  | Moondrop Free DSP | 9 PK | -12/+3 dB | — |
  | Spotify | 6 fixed PK | — | — |
  | 10-band / 31-band graphic | fixed bands | ±12 dB | — |

- **Webapp target list and export mode** [5]:

  | Export mode | Targets |
  |---|---|
  | Download APO text | EqualizerAPO ParametricEq, Peace, EasyEffects ("APO" import), Custom Parametric Eq |
  | Download GraphicEq text | EqualizerAPO GraphicEq, Wavelet |
  | Download custom format | SoundSource (`LS`/`HS` type codes), Rockbox (`.cfg`), Voicemeeter (`.xml`), Ears (`.json`) |
  | Convolution WAV | Convolution Eq, JamesDSP, RootlessJamesDSP, Viper4Android |
  | Manual entry only (no download) | Poweramp Equalizer, Neutron Music Player, eqMac Expert, Qudelix-5K, USB Audio Player PRO, MiniDSP, Moondrop, AUNBandEq |
  | Fixed-band slider values | eqMac Advanced, iTunes, Spotify, 10/31-band graphic |

  The convolution WAV is a 2-channel `AudioBuffer`, 16-bit or 32-bit float, named `"<headphone> <phase> phase <fs> Hz.wav"` [31].
- **Conclusion on AutoEQ.** AutoEQ has no Android parametric file export and no iOS export at all. For iOS it offers manual entry (Neutron) only. Our users will expect the same picture.

### Wavelet (Android)

- System-wide headphone EQ built on Android's DynamicsProcessing.
- Features [10]:
  - AutoEQ database.
  - "Import allows loading custom generated AutoEq data".
  - A 9-band graphic EQ.
  - Channel balance ("control the left and right channel output volumes separately").
  - An attenuator stage (auto or manual) and a limiter.
- Import rules [9]:
  - The file must be a GraphicEQ file in the exact AutoEQ format; the example is the 127-point grid at 0 dB.
  - "Adding, changing or removing frequency points will make the file incompatible."
  - Imported files are normalized for loudness.
  - The file name (without extension) becomes the display name.
- **No parametric import is documented**, and no Wavelet document mentions it.
- **Implication for us:**
  - Our GraphicEQ exporter must reproduce AutoEQ's frequency list byte-for-byte: integers, no duplicates, 127 points.
  - Preamp in the file is irrelevant because Wavelet normalizes.
  - L/R balance must be an instruction for Wavelet's balance control.
- Install base: 5M+ downloads on Google Play [32].

### Poweramp and Poweramp Equalizer (Android)

- Official specs [11]:
  - "Parametric: up to 64 bands, preamp ±24 dB"; "Graphic: 5-32 bands".
  - Filters: "Low Pass, High Pass, Band Pass, Peaking, Low Shelf, High Shelf".
  - "Band gain ±15 dB, Q 0.1-12, 20 Hz-24 kHz, on L+R, L or R".
  - "20,500+ built-in AutoEq presets"; "Every model as a parametric and a graphic preset".
  - The FAQ says EQ presets can be exported and imported.
- Poweramp Equalizer is the separate system-wide app. Its store listing has an "advanced parametric equalizer mode with separately configured bands" and AutoEQ presets [12]. It has 5M+ downloads; the Poweramp player has 50M+ [32].
- **Import format: partially verified.**
  - The vendor's forum release notes (seen via search snippet; the forum returns HTTP 403 to fetches) say "AutoEQ graphic and parametric formats supported and imported to the graphic or parametric presets appropriately".
  - A moderator notes the EQ mode must match the preset type, or the imported preset is not visible.
  - Saved presets are JSON.
  - Treat Poweramp's acceptance of our exact `ParametricEQ.txt` as **to be tested on device**.
- Poweramp is the only mobile target with documented per-band L/R. Whether import can set L/R per band is UNVERIFIED.

### JamesDSP / RootlessJamesDSP (Android)

- RootlessJamesDSP is "System-wide JamesDSP implementation for non-rooted Android devices" [13].
  - It uses internal audio capture, so apps that block capture (e.g. Spotify) need patching.
  - It cannot coexist with DynamicsProcessing apps such as Wavelet [13].
  - It has 100K+ downloads [32].
- EQ surfaces in the shipped app [14]:
  - "Multimodal equalizer": a fixed-band FIR/IIR EQ.
  - "Arbitrary response equalizer": GraphicEQ strings, i.e. "GraphicEQ from EqualizerAPO" [15].
  - "Convolver" with impulse-response files, including per-sample-rate IRs.
  - It also has AutoEQ database integration [15].
- The GraphicEQ parser strips `GraphicEQ:` and accepts any `freq gain;` list. Unlike Wavelet, it does not require a fixed grid [33].
- **New parametric EQ (unreleased).**
  - Commit "Added Parametric EQ" landed on `master` on 2026-02-24 [16].
  - The latest tag, v1.6.14 (2025-04-29), is 16 commits behind `master` [17], so this is not in a tagged release.
  - It imports APO text with the regex `Filter\s+\d+:\s+ON\s+(\S+)\s+Fc\s+([\d.]+)\s+Hz\s+Gain\s+([-\d.]+)\s+dB\s+Q\s+([\d.]+)` plus `Preamp:\s*([-\d.]+)\s*dB`.
  - Types PK, LSC/LS and HSC/HS are accepted; other types are skipped and counted [16].
  - It exports the same format.
  - Note: the Fc and Q patterns accept no exponent notation, and the Gain field requires the `dB` suffix. Our exporter's output format already satisfies this.

### foobar2000

- The built-in equalizer is the 18-band SuperEQ graphic EQ [18].
- The DSP manager lists a built-in Convolver [19].
- No built-in parametric EQ was found.
- Per-channel EQ requires the third-party `foo_dsp_eqsplit` meta-DSP [20].
- Realistic path: a convolution WAV (later), or 18-band slider values (lossy approximation).

### Roon (MUSE)

- MUSE includes a Parametric Equalizer per zone. Editing requires a Mac or Windows device, not the mobile apps [21].
- The Procedural Equalizer can apply PEQ to a subset of channels, which gives L/R.
- The help text does not list the band types or ranges (UNVERIFIED).
- Convolution accepts .wav/.flac/.aiff/.m4a(ALAC)/.pcm/.dbl IRs and convolver `.cfg` files, zipped. Roon resamples or picks the closest-rate IR [22].
- No EQ text import is documented. Roon is manual entry or convolution.

### macOS: eqMac and SoundSource

- **eqMac** [23]:
  - Advanced EQ has a fixed 10 bands (free). Expert EQ is "Unlimited bands, fully customizable (Filter Type, Frequency, Gain, Bandwidth)" (Pro).
  - It has AutoEQ integration and volume balance.
  - "Separate L/R Channel EQ" is listed under **Roadmap**, not current.
  - No text-import feature is documented. AutoEQ's webapp tells users to enter Expert filters manually [5].
- **SoundSource** [24]:
  - Custom Headphone EQ profiles are `.txt` files with a Preamp value on the first line, then "up to 32 parametric filter settings". The KB example is `Filter 1: ON PK Fc 210 Hz Gain -4.9 dB Q 0.46`.
  - Supported types are HP, LP, PK, LS, HS.
  - Profiles are loaded via "Add Other Profile…", and the file name becomes the profile name.
  - It uses `LS`/`HS` where AutoEQ uses `LSC`/`HSC`. That is why autoeq.app has a dedicated SoundSource formatter [5]. Whether SoundSource also accepts `LSC`/`HSC` is UNVERIFIED, so emit `LS`/`HS`.

### iOS

- **System:**
  - The Music app EQ is a preset choice under Settings › Apps › Music › EQ. It changes "the way music sounds in the Music app" [27].
  - Headphone Accommodations offers Balanced Tone / Vocal Range / Brightness / Audiogram tuning, set through a listening test or an imported audiogram, for AirPods/EarPods/Beats [28].
  - Neither accepts custom parametric filters.
  - No public iOS API lets a third-party app process other apps' audio. This is consistent with ADR 0001, but it is a negative that no Apple doc states explicitly (UNVERIFIED as a documented fact).
- **Neutron Music Player** (iOS 8+ and Android) [25]:
  - "Parametric Equalizer (4–130 bands, fully customizable: type, frequency, Q, gain)", "Frequency Response Correction (5,000+ AutoEq presets ... fully user-definable)", and channel balance.
  - It works on Neutron's own playback of local and network files.
  - No file-import format is documented (UNVERIFIED). AutoEQ's webapp offers Neutron as manual entry with shelves + 8 PK, Q 0.1-5, ±12 dB [5][6].
- **Boom:** the App Store listing describes an 8- or 16-band custom graphic EQ and presets for its own playback and streaming integrations [26]. It is a graphic approximation only.
- **Hardware DSP:** the AutoEQ webapp supports manual entry for Qudelix-5K (shelves + 8 PK, Q 0.1-7, ±12 dB), MiniDSP IL-DSP and Moondrop Free DSP [5][6]. Such devices apply EQ to all iOS audio. This is the only system-wide iOS route, but it requires hardware.
- **Conclusion:** for iOS, v1 should present the Profile as a copyable filter table with per-app instructions (Neutron, Qudelix). Optionally it can also show 10-band graphic slider values for Boom-style apps. No file export is needed.

## Implications for 200eq v1

1. **Emit APO ParametricEQ.txt in AutoEQ's dialect.**
   - Use `LSC`/`HSC`/`PK` with `Preamp:` on the first line.
   - Format numbers like the webapp: preamp `.2f`, Fc `.1f`, Gain `.1f`, Q `.2f`.
   - One file then serves APO, Peace, EasyEffects, RootlessJamesDSP PEQ (once released), probably Poweramp, and manual entry everywhere.
2. **Emit GraphicEQ.txt on AutoEQ's exact 127-point grid.**
   - Normalize to -0.2 dB max and clamp the first point.
   - It serves Wavelet (strict) and JamesDSP/APO (lenient).
3. **Emit a SoundSource variant** (`LS`/`HS`, ≤ 32 filters) if macOS matters. The cost is a few lines.
4. **Handle L/R balance per target:**
   - APO/Peace: `Channel: L|R` preamp block.
   - Poweramp: possible per-band channel, untested.
   - Everyone else: an instruction for the app's balance slider.
   - GraphicEQ and SoundSource cannot carry it.
5. **Defer convolution WAV.** It is the only universal per-ear format (JamesDSP, Viper, Roon, foobar2000), but it needs FIR design and sample-rate variants. Per-ear tuning is itself post-v1 (ADR 0003).
6. **Keep the filter count ≤ 13.**
   - Base EQ is 10 (AutoEQ default); Personal Layer adds ≤ 3.
   - This is within every parametric target's limit.
   - If a manual-entry target's AutoEQ config has 10 slots (Neutron, Poweramp, Qudelix), folding our 105 Hz Q 0.7 bass shelf into AutoEQ's identical LSC is possible. Shelf gains are not exactly additive, so quantify the error first.

## Open questions / to test on device

- Does Poweramp (player and Equalizer) import our `ParametricEQ.txt` directly, and can it express L/R balance on import?
- Does SoundSource accept `LSC`/`HSC`?
- Does Neutron (iOS) import any EQ/FRC file format?
- When will RootlessJamesDSP's parametric EQ ship in a release?
- What filter types, band count and ranges does Roon's PEQ have? Roon documents these only in screenshots.

## Sources

1. Equalizer APO Configuration reference: https://sourceforge.net/p/equalizerapo/wiki/Configuration%20reference/
2. AutoEQ webapp `equalizers.js` ("Peace" entry): https://github.com/jaakkopasanen/AutoEq/blob/master/webapp/ui/src/equalizers.js
3. Peace project page: https://sourceforge.net/projects/peace-equalizer-apo-extension/
4. AutoEQ `frequency_response.py` (`write_eqapo_parametric_eq`): https://github.com/jaakkopasanen/AutoEq/blob/master/autoeq/frequency_response.py
5. AutoEQ webapp `equalizers.js`: https://github.com/jaakkopasanen/AutoEq/blob/master/webapp/ui/src/equalizers.js
6. AutoEQ `constants.py` (`PEQ_CONFIGS`, filter defaults): https://github.com/jaakkopasanen/AutoEq/blob/master/autoeq/constants.py
7. AutoEQ `frequency_response.py` (`eqapo_graphic_eq`, `PREAMP_HEADROOM`): https://github.com/jaakkopasanen/AutoEq/blob/master/autoeq/frequency_response.py
8. AutoEQ webapp `utils.js` (`equalizerApoParametricEqString`): https://github.com/jaakkopasanen/AutoEq/blob/master/webapp/ui/src/utils.js
9. Wavelet Import docs: https://pittvandewitt.github.io/Wavelet/Import
10. Wavelet Features docs: https://pittvandewitt.github.io/Wavelet/Features
11. Poweramp official site (spec list, FAQ): https://powerampapp.com/?p=966
12. Poweramp Equalizer on Google Play: https://play.google.com/store/apps/details?id=com.maxmpz.equalizer
13. RootlessJamesDSP README: https://github.com/ThePBone/RootlessJamesDSP
14. RootlessJamesDSP `strings.xml`: https://github.com/ThePBone/RootlessJamesDSP/blob/master/app/src/main/res/values/strings.xml
15. JDSP4Linux README (feature list): https://github.com/Audio4Linux/JDSP4Linux
16. RootlessJamesDSP `ParametricEqBand.kt` / `ParametricEqBandList.kt`: https://github.com/ThePBone/RootlessJamesDSP/tree/master/app/src/main/java/me/timschneeberger/rootlessjamesdsp/model
17. RootlessJamesDSP compare v1.6.14...master and `ParametricEqualizerFragment.kt`: https://github.com/ThePBone/RootlessJamesDSP/compare/v1.6.14...master
18. foobar2000 Equalizer / SuperEQ: https://www.foobar2000.org/equalizer
19. Hydrogenaudio wiki, foobar2000 DSP Manager: https://wiki.hydrogenaudio.org/index.php?title=Foobar2000:Preferences:Playback:DSP_Manager
20. foo_dsp_eqsplit component: https://www.foobar2000.org/components/view/foo_dsp_eqsplit
21. Roon MUSE Parametric Equalizer: https://help.roonlabs.com/portal/en/kb/articles/dsp-engine-parametric-equalizer
22. Roon MUSE Convolution: https://help.roonlabs.com/portal/en/kb/articles/dsp-engine-convolution
23. eqMac README: https://github.com/bitgapp/eqMac
24. Rogue Amoeba KB, "Custom profiles for Headphone EQ": https://rogueamoeba.com/support/knowledgebase/?showArticle=SoundSource-Custom-HPEQ&product=SoundSource
25. Neutron Music Player product page: https://neutroncode.com/apps/player
26. Boom on the App Store: https://apps.apple.com/us/app/id1065511007
27. Apple, "Adjust the sound quality in Music on iPhone": https://support.apple.com/guide/iphone/adjust-the-sound-quality-iph5643d2c85/ios
28. Apple, "Customize headphone audio levels on your iPhone or iPad": https://support.apple.com/en-us/102663
29. AutoEQ `frequency_response.py` (`write_readme`): https://github.com/jaakkopasanen/AutoEq/blob/master/autoeq/frequency_response.py
30. AutoEQ webapp `EqAppParametricEq.js`: https://github.com/jaakkopasanen/AutoEq/blob/master/webapp/ui/src/EqAppParametricEq.js
31. AutoEQ webapp `EqAppConvolutionEq.js`: https://github.com/jaakkopasanen/AutoEq/blob/master/webapp/ui/src/EqAppConvolutionEq.js
32. Google Play listings (download counts as of 2026-12-02): Wavelet https://play.google.com/store/apps/details?id=com.pittvandewitt.wavelet · Poweramp https://play.google.com/store/apps/details?id=com.maxmpz.audioplayer · Poweramp Equalizer https://play.google.com/store/apps/details?id=com.maxmpz.equalizer · RootlessJamesDSP https://play.google.com/store/apps/details?id=me.timschneeberger.rootlessjamesdsp · Neutron https://play.google.com/store/apps/details?id=com.neutroncode.mp
33. RootlessJamesDSP `GraphicEqNodeList.kt`: https://github.com/ThePBone/RootlessJamesDSP/blob/master/app/src/main/java/me/timschneeberger/rootlessjamesdsp/model/GraphicEqNodeList.kt
