# Demo Clip sourcing and licensing

Research for issue #2: which well-produced tracks can 200eq legally redistribute as **Demo Clips** (excerpted, looped, possibly re-encoded, shipped in a public, free web app) for prog metal, death metal, metalcore, rock, electronic and acoustic/vocal?

Researched 2026-12-02. This is not legal advice. Every license below was read from the licensor's or platform's own page. Production quality was **not** auditioned. Each candidate needs a listening pass and a spectral check before it becomes a Demo Clip.

## Answer

1. **Only ship tracks under CC BY, CC BY-SA or CC0, or under a written grant from the rights holder.** These licenses allow excerpting and re-encoding with no commercial restriction. Under BY-SA, only the excerpted clip files have to be re-released under BY-SA. The app around them does not, because a collection does not have to take the SA license (see §1).
2. **Never use ND tracks.** **Avoid NC tracks** unless we commit to never monetizing the app, including ads, paid tiers and sponsorships. A free, ad-free app is a plausible NonCommercial use, but CC says NC is about intent and purpose, and NC would block any later monetization.
3. **Research datasets are out.** MUSDB18/HQ, DSD100, MedleyDB, MTG-Jamendo and the FMA dataset are restricted to research or education, or are NC, so we can't redistribute them in a public app. The Cambridge-MT "Mixing Secrets" library is **not CC**. Its terms cover educational use only. It is still the best pool of well-produced, lossless metal, and its listings link to each contributor, so it is our best place to ask for permission.
4. **Coverage today:**
   - Rock, electronic and acoustic/vocal: covered by CC BY or BY-SA material from Josh Woodward, Brad Sucks, Revolution Void, Komiku and Starve.
   - Prog/heavy metal: thinly covered (Soularflair, AORTA, Order of Týr).
   - **Death metal and metalcore: no usable CC BY/BY-SA/CC0 material found.** The one well-known CC death metal album is BY-NC-ND.
5. **Fallbacks for the gaps, in order:**
   1. Ask Cambridge-MT contributors in those genres for a written, non-exclusive grant to ship 10–30 s excerpts.
   2. Ask Bandcamp metal artists for the same grant, or ask them to switch a track to CC BY.
   3. Commission a short multi-genre clip pack with an explicit redistribution grant.
6. **Prefer lossless masters.**
   - Bandcamp offers FLAC/WAV for downloadable releases. Jamendo's API offers FLAC.
   - FMA serves MP3, and Josh Woodward's FLACs come in a paid bundle. Paying for a format doesn't change the CC license.
   - Lossy sources may be low-passed (MUSDB18's AAC tops out at 16 kHz), which would make treble Tuning Parameters useless on those Clips.
   - Run the offline spectral analysis on every Demo Clip candidate before accepting it.

## 1. What the licenses allow for our use

Our use: cut a 10–30 s excerpt, loop it, re-encode it (e.g. to Opus/AAC), EQ it live in the browser, and serve it from a public, free web app.

| Question | Answer (CC 4.0 legal code) | Source |
|---|---|---|
| Is re-encoding an adaptation? | No. "Technical modifications necessary to exercise the Licensed Rights in other media and formats" never produce Adapted Material (§2(a)(4)). The FAQ adds that licensees "may use the same work in any other format or medium". | [legal code](https://creativecommons.org/licenses/by-nc-sa/4.0/legalcode.en), [FAQ](https://creativecommons.org/faq/#when-i-release-my-work-under-a-cc-license-in-one-format-e.g.-.pdf-can-i-restrict-licensees-from-changing-it-to-or-using-it-in-other-formats) |
| Is excerpting an adaptation? | It can be. An unaltered excerpt is an adaptation only when the new work "can be said to be built upon and derived from the work". "if a portion of a song was used as part of a new song, that may rise to the level of creating an adaptation". For safety, we treat it as an adaptation, which excludes ND. | [FAQ: when is my use an adaptation](https://creativecommons.org/faq/#when-is-my-use-considered-an-adaptation) |
| Music adaptation definition | Adapted Material is material "translated, altered, arranged, transformed, or otherwise modified". Syncing music to moving images is always an adaptation (§1(a)). | [legal code](https://creativecommons.org/licenses/by-nc-sa/4.0/legalcode.en) |
| NonCommercial | NC means "not primarily intended for or directed towards commercial advantage or monetary compensation" (§1). Nonprofit status alone doesn't make a use NC. | [legal code](https://creativecommons.org/licenses/by-nc-sa/4.0/legalcode.en), [FAQ: NC](https://creativecommons.org/faq/#does-my-use-violate-the-noncommercial-clause-of-the-licenses) |
| ShareAlike reach | SA binds adaptations we share (§3(b)), which here means the clip files. Collections: "CC licenses do not require the collection or the compilation itself to be made available under an SA license." | [legal code](https://creativecommons.org/licenses/by-nc-sa/4.0/legalcode.en), [FAQ](https://creativecommons.org/faq/#if-i-derive-or-adapt-material-offered-under-a-creative-commons-license-which-cc-licenses-can-i-use) |
| Attribution | Keep the creator ID and copyright notice, give a link to the material, indicate any modification, and link the license (§3(a)(1)). This "may [be] satisf[ied] ... in any reasonable manner based on the medium, means, and context", and a link to a page holding the credits can be enough (§3(a)(2)). CC versions before 4.0 also require the title. | [legal code](https://creativecommons.org/licenses/by-nc-sa/4.0/legalcode.en), [FAQ: attribution](https://creativecommons.org/faq/#how-do-i-properly-attribute-material-offered-under-a-creative-commons-license) |

**Implication for the app:**
- Each Demo Clip needs a credits record: title, artist, source URL, license and URL, and "excerpted and re-encoded".
- The record is shown in the player or on a linked credits page.
- This fits the per-Clip metadata the glossary already gives Demo Clips (genre, spectral tags).

## 2. Sources assessed

### Free Music Archive (FMA)

- **License:** set per track and shown on the track page ("On the left side of the track page, you will see the specific Creative Commons license"). The FMA-Limited license "allows ONLY for personal downloading, listening, and streaming", so it is unusable for us. [FMA FAQ](https://freemusicarchive.org/faq)
- **Commercial and attribution:** FMA's own guidance says to use only commercial-use CC licenses for monetized projects, and to credit title, artist, FMA as the source, and the license. [FMA FAQ](https://freemusicarchive.org/faq)
- **Quality:** MP3. One artist writes, "While all tracks on FMA are MP3 format". [Soularflair track page](https://freemusicarchive.org/music/Soularflair/cc-by-free-to-use-for-anything-1/the-department-of-just-us-metal-progressive-instrumental/) Lossless has to be requested from the artist.
- **Track pages flag "AI generated? Yes/No".** Filter on "No". An AI-generated track's copyright status is shaky.
- **Verdict:** a usable source if we filter to BY / BY-SA / CC0. We found MP3 only, so ask artists for WAV.

### Jamendo

- **License:** CC per track. Every Jamendo CC license includes BY, and Jamendo does not support CC0. [Jamendo help: Creative Commons](https://help-music.jamendo.com/hc/en-us/articles/115005052929-Creative-Commons-License-conditions), [artist help](https://help-artists.jamendo.com/hc/en-us/articles/360010038577-Creative-Commons)
- **Quality:**
  - The API offers `audiodlformat` values "mp31 (96kbs), mp32 (VBR, good quality), ogg and flac".
  - `audiodownload_allowed` says whether a track may be offered for download.
  - [Jamendo API: tracks](https://developer.jamendo.com/v3.0/tracks)
- **Caveat:**
  - Jamendo sells separate commercial licenses ([Jamendo Licensing terms](https://licensing.jamendo.com/en/legal/termsofuse)).
  - Its terms reportedly describe free downloads as "for personal purposes", and they bar commercial text/data mining. **Not verified first-hand**: the terms page rendered empty for our fetcher ([Terms of Use](https://www.jamendo.com/legal/terms-of-use)).
  - Read them before relying on Jamendo. The CC license on the track should govern, but confirm.
- An API `client_id` is required to search. Register one; don't borrow one.
- **Verdict:** potentially the best catalogue for metal on CC BY-SA, with FLAC. Do a manual pass with a registered API key.

### ccMixter

- **License:** CC license per upload: "Depending on which Creative Commons license the artist has designated". CC BY can be "used free commercially". CC BY-NC is for "personal use".
- **Attribution:** credit the artist, link back, and name and link the license. [ccMixter: how to attribute](https://ccmixter.org/how-to-attribute-ccmixter-tracks)
- **Content:** mostly remixes, a cappellas and electronic. Useful for electronic and vocal material, not metal.
- Remixes inherit their samples' licenses, so check the whole sample chain.

### Bandcamp CC releases

- **License:** artists choose from six licenses, from "all rights reserved" (the default) to "attribution". The choice shows in the track or album footer. [Bandcamp help](https://get.bandcamp.help/en/articles/15263459-how-do-i-change-the-license-on-my-music)
- **Quality:** downloads come in "MP3 V0, MP3 320, FLAC, AAC, Ogg Vorbis, ALAC, WAV, and AIFF". [Bandcamp help: formats](https://get.bandcamp.help/en/articles/15263234-in-which-formats-can-i-download-my-purchases) This makes Bandcamp **the best lossless CC source**.
- "Free / name your price" is not a license. Only the footer license counts.

### Cambridge Music Technology "Mixing Secrets" multitrack library

The live site is behind a bot challenge, so we read the FAQ through the Wayback Machine ([snapshot 2025-07-15](http://web.archive.org/web/20250715004213/https://www.cambridge-mt.com/ms/mtk-faq/); live URL https://cambridge-mt.com/ms/mtk-faq).

- **Not a CC library.** Use is governed by "the terms I agreed with the library contributors", which cover "educational purposes".
- Monetized tutorials, commercial teaching products and commercial competitions need the contributor's permission.
- Even research use "hasn't been specifically agreed with contributors ... please contact the relevant contributors directly".
- "There are contact URLs alongside almost all the library listings. Where no contact URL is provided, it's because the contributor ... has chosen not to invite further contact".
- **Verdict:** we can't ship it as-is. It is still the best route to ask for permission, because the tracks are professionally recorded multitracks with a contact link per artist. Mike Senior expects most contributors would be "more than happy to give permission".

### Research datasets (MUSDB18, MedleyDB, DSD100, MTG-Jamendo, FMA dataset)

| Dataset | Terms | Format | Verdict |
|---|---|---|---|
| MUSDB18 / MUSDB18-HQ | "the tracks can only be used for academic purposes". 100 tracks come from DSD100 (Mixing Secrets terms), 46 from MedleyDB (BY-NC-SA 4.0), 2 from Native Instruments (no license given) and 2 from The Easton Ellises (BY-NC-SA 3.0). [sigsep MUSDB18](https://sigsep.github.io/datasets/musdb.html) | MUSDB18: AAC 256 kbps stems, band-limited to 16 kHz. HQ: uncompressed WAV. | Not redistributable. Some individual tracks can be sourced directly under their own CC license (e.g. The Easton Ellises on FMA, BY-NC-SA 4.0). |
| DSD100 | Refers rights questions to the Mixing Secrets library. [sigsep DSD100](https://sigsep.github.io/datasets/dsd100.html) | WAV | Same as Cambridge-MT. |
| MedleyDB | "offered free of charge for non-commercial research use only under the terms of the Creative Commons Attribution Noncommercial License" (links to BY-NC-SA 4.0). Files restricted, access by request. [Zenodo](https://zenodo.org/record/1649325), [MedleyDB](https://medleydb.weebly.com/) | WAV 44.1 kHz/16-bit | Excluded: the grant is limited to research. |
| MTG-Jamendo | "made available solely for non-commercial research and academic use". Audio is under per-track CC licenses. [MTG-Jamendo](https://mtg.github.io/mtg-jamendo-dataset/) | 320 kbps MP3 | Excluded as a dataset. Go to Jamendo per track instead. |
| FMA dataset | "We do not hold the copyright on the audio and distribute it under the license chosen by the artist ... meant for research purposes." [mdeff/fma](https://github.com/mdeff/fma) | MP3 | Use FMA directly per track. |

### Other sources

- **Pixabay Music.**
  - No attribution needed.
  - "You cannot sell or distribute Content ... on a Standalone basis", where standalone means "no creative effort has been applied".
  - Embedding excerpts in an EQ app is arguably not standalone, but the line is vague, and the license is not CC.
  - [Pixabay license summary](https://pixabay.com/service/license-summary/)
  - Secondary option only.
- **Artists' own CC releases.**
  - Nine Inch Nails, *The Slip*: "Creative Commons Attribution-Noncommercial-Share Alike 3.0 United States". Offered as "mp3, lossless FLAC, m4a, and ... 24-bit, 96kHz .wav". *Ghosts I–IV* carries the same license. [CC case study](http://wiki.creativecommons.org/Nine_Inch_Nails_The_Slip)
  - These are excellent productions, usable **only if we accept NC + SA**.
- **Metal-Libre** (Spanish CC-metal directory, posts from 2010–2013) lists CC BY metal releases. It is useful for discovery, but re-check every license at the host. [metal-libre CC BY](https://metal-libre.org/category/licencia/cc-by)

## 3. Candidate tracks by genre

All licenses below were checked on the hosting page on 2026-12-02. Re-check each one when a clip is ingested.

### Prog metal: thin, needs an audition pass

| Candidate | License | Quality | Notes |
|---|---|---|---|
| Soularflair – "The Department of Just Us (Metal Progressive Instrumental)" ([FMA](https://freemusicarchive.org/music/Soularflair/cc-by-free-to-use-for-anything-1/the-department-of-just-us-metal-progressive-instrumental/)) | CC BY 4.0 | MP3 on FMA. The artist records at 48 kHz/24-bit (newer) or 44.1/16 (older) and sells WAVs "for a small fee". | Artist says all non-collab tracks are CC BY ("FREE TO USE FOR ANYTHING"). Avoid the collabs, which are BY-NC-ND. |
| AORTA – *Chromatic Dreams* (e.g. "Amorph", "Testing to Destruction") ([FMA](https://freemusicarchive.org/music/aorta/chromatic-dreams/amorph/)) | CC BY 4.0 | MP3 | Tagged Progressive/Experimental/Improv, marked not AI-generated. May not be metal enough. |
| Order of Týr ([Bandcamp](https://orderoftyr.bandcamp.com/)) | CC BY 4.0 (page footer) | Bandcamp lossless | Power/symphonic metal (per [Metal-Libre](https://metal-libre.org/category/licencia/cc-by)), not prog. Good for dense, bright guitars. |
| Thornwill – *Implosion* | Listed as CC BY by [Metal-Libre](https://metal-libre.org/category/licencia/cc-by) | Unknown (Jamendo) | "Heavy/Power/Progressive". **License not yet verified at host.** |

### Death metal: gap

- Mental Killing Spree, *Vae Victis*, is CC BY-NC-ND 3.0 ([FrostClick, 2009](https://www.frostclick.com/wp/index.php/2009/11/16/vae-victis-by-mental-killing-spree-free-death-metal-album-under-creative-commons/)). It is **unusable**, because ND excludes excerpting.
- The FMA "Metal" and "Death-Metal" listings gave no CC BY tracks clearly in the genre. The CC-BY metal tracks there were tagged generic or instrumental metal, e.g. Echo Fury "Broken Minds" ([FMA](https://freemusicarchive.org/music/j87/single/broken-minds/), CC BY 4.0, Metal/Rock/Instrumental).
- **Fallback needed** (see §4).

### Metalcore: gap

- FMA has no Metalcore genre page (404), and no CC BY/BY-SA metalcore release turned up in search. **Fallback needed.**

### Rock: covered

| Candidate | License | Quality |
|---|---|---|
| Brad Sucks – *Out Of It* (e.g. "Bad Sign", "Total Breakdown") ([FMA](https://freemusicarchive.org/music/Brad_Sucks/Out_Of_It/Bad_Sign/)) | CC BY-SA 3.0 | MP3 on FMA |
| Starve – *Wasteland* (sludge/stoner, heavy guitars) ([Bandcamp](https://starve.bandcamp.com/album/wasteland)) | CC BY 4.0 | Bandcamp lossless |
| Josh Woodward – rock-leaning catalogue tracks ([FAQ](http://www.joshwoodward.com/faq/)) | CC BY 4.0, commercial use OK | MP3 free; FLAC plus instrumentals and stems in the paid "Epic Bundle" |
| NIN – *The Slip* (only if NC is accepted) | CC BY-NC-SA 3.0 US | FLAC, 24/96 WAV |

### Electronic: covered

| Candidate | License | Quality |
|---|---|---|
| Revolution Void – *The Politics of Desire* ([FMA](https://freemusicarchive.org/music/Revolution_Void/The_Politics_of_Desire/revolution_void_-_08_-_the_simulation_hypothesis/)) | CC BY 3.0 | MP3 |
| Komiku – *Helice Awesome Dance Adventure* ([FMA](https://freemusicarchive.org/music/Komiku/Helice_Awesome_Dance_Adventure_/cliff-road-chill/)) | CC0 1.0 | MP3 |
| NIN – *Ghosts I–IV* (only if NC is accepted) | CC BY-NC-SA 3.0 US | Lossless |

Note: Broke For Free tracks on FMA turned out to be BY-NC-SA or BY-NC-ND, not BY ([FMA](https://freemusicarchive.org/music/Broke_For_Free/Petal/Broke_For_Free_-_Petal_-_02_Summer_Spliffs/)).

### Acoustic / vocal: covered

| Candidate | License | Quality |
|---|---|---|
| Josh Woodward – acoustic/vocal songs; "NoVox" instrumental versions also on FMA ([FMA](https://freemusicarchive.org/music/Josh_Woodward/Addressed_to_the_Stars_1995/JoshWoodward-TheNest-NoVox_1264/), [FAQ](http://www.joshwoodward.com/faq/)) | CC BY 4.0. Preferred credit: `Music - "TITLE" by Josh Woodward. Free download: https://www.joshwoodward.com/` | MP3 free; FLAC in the paid bundle |
| The Easton Ellises – *Black Love* (only if NC is accepted) ([FMA](https://freemusicarchive.org/music/The_Easton_Ellises/Black_Love/01_the_easton_ellises_-_black_love/)) | CC BY-NC-SA 4.0 | MP3 on FMA (WAV stems in MUSDB18, research-only) |
| ccMixter a cappellas and vocal tracks under CC BY | Per upload | Varies |

## 4. Fallbacks for the gaps (death metal, metalcore, stronger prog metal)

1. **Ask Cambridge-MT contributors.**
   - Their listings link to each artist, the material is professionally tracked and lossless, and the curator expects most artists to agree (see §2).
   - Ask for a written, non-exclusive, worldwide, royalty-free grant to distribute 10–30 s excerpts, re-encoded, inside 200eq, with attribution.
   - Ask that it allow future monetization of the app.
2. **Ask Bandcamp artists directly.** Ask for the same grant, or ask them to switch one track to CC BY 4.0, which is a one-click change for them.
3. **Commission** a short clip pack: 30–60 s per genre, mixed for the genre's spectral signature, with a work-for-hire or explicit redistribution grant. This is the most control for the cost.
4. **Decide on NC policy** as a product choice. Accepting BY-NC-SA would add NIN, The Easton Ellises and much of FMA and Jamendo, but it rules out ads and paid tiers later.

## 5. Ingestion checklist (per Demo Clip)

- License URL captured from the host page, with an archive snapshot. Reject ND, FMA-Limited and "AI generated? Yes".
- License is BY, BY-SA or CC0, or a written grant is on file.
- Lossless source where possible. Spectral check that content extends past ~16 kHz before the Clip is tagged for treble Tuning Parameters.
- Credits record: title, artist, source URL, license and URL, "excerpted/re-encoded" note, and title (required for CC versions before 4.0).
- BY-SA clips are published under BY-SA, e.g. the clip files are downloadable with their license.
