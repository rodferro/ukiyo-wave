# Visual assessment after the `carved` foam model (new baseline)

This is an assessment, not a development round: **no algorithm was changed**.
It establishes the new visual baseline after `carved` became the default foam
model ([FOAM.md](FOAM.md) Part II), checks it across many seeds, compares it
with real prints, ranks where the next development effort should go, and
compares our generative strategy with related projects (§5).

Images are in `docs/img/assessment/`. Every documentation image set was
regenerated with the new default (§1).

---

## 1. Regenerated gallery

Regenerated with the same seeds, parameters, compositions and resolutions as
before:

| set | command | files |
|---|---|---|
| curated artworks (16, with params JSON) | `python tools/gallery.py curated` | `docs/img/curated/` |
| proofs (silhouette / foam / flat / finished) | `python tools/gallery.py proofs` | `docs/img/proofs/` |
| sweeps (13 controls; regenerated under `water=v2` on 2026-12-13, `scale` dropped; the v1 sweeps cited in older sections are at the tag `gallery-v1`) | `python tools/gallery.py sweeps` | `docs/img/sweeps/` |
| contact sheets + aspect studies | `python tools/gallery.py contact` | `docs/img/contact/` |
| print-resolution renders (up to 7680 px) | `python tools/gallery.py hires` | previews in `docs/img/hires/` |
| native crops (no resampling) | `python tools/crops.py` | `docs/img/crops/` |
| timing table | `python tools/gallery.py timing` | `docs/timing.md` |

The full-size hires PNGs (25–34 MB each) are not kept in `docs/`, as before.
Only the previews are; `gallery.py hires` re-creates the PNGs in about a
minute.

`docs/img/approaches/` was left alone. It documents the three prototype
approaches, which do not use the foam models.

**Before/after evidence**

* `curated_before_after_a.jpg`, `_b.jpg`: all 16 curated artworks, the
  previous gallery (v1 foam) next to the regenerated one (carved).
* `crops_before_after.jpg`: six native-resolution print crops, before and
  after.
* `models_representative.jpg`: v1 / crown / carved on the same seeds
  (monumental 5, 1, 9, 20; turbulent 8, 17).
* `models_problem_cases.jpg`: the same three models on the seeds where carved
  looked weakest.

**Performance.** Draw operations per scene dropped from 3537 to 1625 for
monumental and from 5376 to 2850 for turbulent. Ornamental and atmospheric
are unchanged at 444 and 3294. The wall-clock times in `docs/timing.md` are
lower across the board, atmospheric included, even though its scene did not
change. They were measured on a different machine from the previous table,
so only the operation counts are comparable.

## 2. Robustness across 120 seeds

`python tools/robustness.py` renders 30 seeds for each of the four
compositions as finished prints (`seeds_<composition>_carved.jpg`):

* **Seeds 1–15** use the defaults, with automatic palette choice.
* **Seeds 16–30** each apply one variation from a fixed table: energy 0.25 or
  0.95, foam 0.2 or 1.0, scale 0.3 or 1.0, intricacy 0.2 or 1.0, fringe 0.1,
  chaos 0.9, curl and crest 0.9, and the palettes sumi, storm, night and
  sekka.

Every tile is labelled, so any case can be reproduced.

![monumental seeds](img/assessment/seeds_monumental_carved.jpg)

The full set of sheets: [monumental](img/assessment/seeds_monumental_carved.jpg),
[turbulent](img/assessment/seeds_turbulent_carved.jpg),
[ornamental](img/assessment/seeds_ornamental_carved.jpg),
[atmospheric](img/assessment/seeds_atmospheric_carved.jpg).

### 2.1 What holds up

* **No broken foam geometry** in 120 seeds: no self-intersecting fills,
  seams, stacked outlines or stray polygons at contact-sheet scale.
* **Print crops are clearly better than v1** (`crops_before_after.jpg`). v1's
  parallel wobbling groove bundles and dark knots are gone, and every foam
  mass reads as one carved shape.
* **Distant breakers** in turbulent seas read as bold one- or two-hook crests,
  not scribble.
* **Palettes** (sumi, storm, night, sekka) do not break the foam: rims,
  crescents and spray stay legible in all of them.

### 2.2 Representative failures

![failures](img/assessment/failures.jpg)

| # | problem | frequency (by inspection) | foam? |
|---|---|---|---|
| F1 | **Arch silhouette.** The hero's lip comes down to the same flat sea as its back, so the wave stands on two "feet" and frames a pocket of sky like a bridge. | most monumental seeds | no, wave geometry |
| F2 | **Landing splash invisible.** The splash lands behind a foreground breaker, or falls far below a lip that ends high in the air. | splash clearly visible in about 10 of 30 monumental seeds (5, 6, 9, 11, 12, 19, 20, 23, 26, 29) | partly |
| F3 | **Sun tangent to or behind the crest**, and spray dots printed over the sun. | about 3 in 30 | composition and draw order |
| F4 | **Cap windows read as eyes.** The small dark ovals on the cap read as eyes or slits, most visibly at mid size. | common on heroes | yes |
| F5 | **Sparse, stringy lip.** A few long hooks with little white mass; v1 and crown look fuller on the same seed. | about 4 in 30 heroes (13, 9, 27, 16) | yes |
| F6 | **Dark "mouth"** inside a foreground breaker's curl, sometimes with a face-like reading. | occasional | no, wave geometry |
| F7 | **Ornamental breaker style clash.** A Hokusai-type breaker with claw foam is pasted onto Rimpa marbled water; its body and foam do not share the marbling's line language. | every ornamental seed with a breaker (about half) | partly |
| F8 | **Turbulent sea pattern.** The sea is a lattice of identical scalloped rows, and every breaker uses the same hooked template. | every turbulent seed | no |
| F9 | **Overlapping breakers.** The foam of a wave and the one in front fuses into a single tangle (merging works per wave, not across waves). | occasional in turbulent | yes, across waves |
| F10 | **Atmospheric sameness.** The same sea texture and bow chevron appear across seeds; the variety is in palette and sky only. | every atmospheric seed | no foam involved |

Also found:

* **Lined holes with straight edges** on the cap (FOAM.md §14.1). Only visible
  in print crops.
* **Weak parameter response.** On monumental 5, `intricacy` 0.1 → 1.0 makes
  almost no visible difference, and `fringe` only a small one
  (`docs/img/sweeps/sweep_intricacy.jpg`, `sweep_fringe.jpg`). With carved,
  LOD and site rules now set much of the finger budget, so these controls
  have little range left.
* **Spray dots over the sun** (F3). The previous gallery did not show this.
  It appears on some seeds because carved moves the droplets. The
  underlying cause is old: spray is drawn above the sun with no exclusion
  zone (REPORT.md §5.1 notes the earlier density fix).

**Excess regularity.** Within the foam there is none of the "row of paws"
problem. The regularity that remains is at composition level (F1, F8, F10),
and it is far more visible than anything in the foam.

**Density and scale.** Foam density is about right relative to the wave at
thumbnail size. Finger *scale* is the main divergence from the prints (§3).

### 2.3 Where older models are more convincing

* **v1** gives a denser, more "boiling" white mass at the lip. At thumbnail
  size it reads closer to the Great Wave on monumental 9, 13 and 16
  (`models_problem_cases.jpg`). At print size v1 is clearly worse: stacked
  grooves, dark knots and traced-looking outlines.
* **crown** is never clearly better than carved, but on monumental 13 and 28
  its lip is slightly fuller. Its landing cumulus is more visible than the
  splash on a few seeds, though as a shape it is worse (a lumpy cloud).
* Carved's clean single masses are a gain at every size. Its sparser,
  larger fingers are the trade-off.

### 2.4 Fixed after the assessment: small-wave placement (monumental)

Two placement bugs, both reported from use. Neither touches foam or the
hero's geometry. The images in §1 predate these fixes.

* **Rider slab.** The small breakers riding the hero's back (`_riders`) were
  upright waves with a horizontal back about 1.2× their height. On a steep
  hero back, that back and the body below it stuck out past the hero's
  outline as a striped block in the sky. Measured over seeds 1–60, every
  rider had 13–50% of its body outside the hero. Now the part of the rider
  behind its crest is sheared down onto the hero's slope (`Placement(shear=…)`,
  slope measured over the rider's own length). The crest, lip and face stay
  upright. Outside share is now 5–13%, which is the rider's own crest bump.
  `riders_before_after.jpg` shows monumental 10, 52 and 24, before on the
  left and after on the right.
* **Peeking distant breakers.** Distant breakers are drawn before the hero
  at random x, and 16 of 120 seeds had one mostly hidden behind the hero,
  with only a sliver of curl showing at its silhouette. `_unpeek` replays
  the geometry stream on a copy (x consumes no random numbers, so the replay
  rebuilds the hero exactly; checked on all 120 seeds). It then moves each
  such breaker by the smallest shift that leaves it clearly visible or
  fully hidden. 1–2 seeds per 120 keep a sliver of at most 2%. Cost: about
  +50 ms per monumental build.

* **Riders off by default.** Even sheared onto the slope, a rider reads as
  a small wave stuck halfway up the big one rather than part of it. They
  are now opt-in (`riders=1`). When off, the rider's random draws are still
  consumed, so every other wave is unchanged (checked on 40 seeds: only the
  rider ops disappear). A proper version would grow them out of the back
  curve as folds (REPORT.md §7, limitation 3).

Every other wave keeps its exact geometry. `stability_check` still reports
0.0000 for all 20 pairs, and builds are deterministic.

## 3. Stylistic fidelity: comparison with prints

References (public-domain scans from Wikimedia Commons, viewed for
comparison only; nothing is read by the code):

* Hokusai, *Under the Wave off Kanagawa* (c.1830–32);
* Hokusai, *Oshiokuri hato tsūsen no zu* (c.1805);
* Hokusai, *Chōshi in Shimōsa*, from *One Thousand Pictures of the Ocean*
  (c.1833);
* Hiroshige, *The Sea off Satta, Suruga* (1858);
* Hiroshige, *Naruto Whirlpools, Awa* (1855);
* Ogata Kōrin, *Rough Waves*, screen (c.1704–09).

![reference comparison](img/assessment/reference_comparison.jpg)

### 3.1 Observations from the references

These are things that can be checked in the images.

1. **Foam is many small claws on a continuous white band.** In the Great
   Wave, Oshiokuri and Satta the crest is a white band running along the
   whole top of the wave, edged by dozens of small, similar, branching claws.
   Each claw unit is roughly 1/25–1/40 of the wave height. Repetition at
   near-equal spacing is normal. Carved has about 12 primary fingers at
   about 1/6–1/10 of wave height. **Its fingers are fewer and larger than in
   any of the woodblock references.**
2. **White foam patterns carry into the body.** In the Great Wave and Chōshi
   the white band breaks into blue tongues and white flecks across the back
   of the wave. Our cap is a smooth white field with a few windows (F4).
3. **The water body is combed.** Chōshi, Satta, Naruto and Kōrin all build
   the body from many fine parallel lines (tens per wave) that follow the
   flow and curl into the lip. Ours uses 4–8 broad flat bands, mostly
   vertical like curtain folds (closest to Oshiokuri's streaks), plus sparse
   white hairlines.
4. **Waves sit in troughs and interact.** In every reference the breaking lip
   hangs over a trough lower than the wave's base. Waves overlap in depth,
   and a foreground wave often echoes the hero. Ours stands on a flat plane
   (F1), with small breakers at the corners.
5. **Compositions are asymmetric and multi-plane.** Foreground waves,
   middle-ground water, then a distant shore, rocks or a cliff, with boats or
   birds for scale. Ours: a centred hero over an empty horizon, every seed.
6. **Background sea.** Either near-empty bokashi (Great Wave) or receding
   swells, each with its own white crest fringe (Oshiokuri, Satta). Our
   turbulent sea is a regular lattice of scallops with tiny white ticks.
7. **Spray.** White dots over sky and body (Great Wave) and detached clusters
   of small claws drifting off a crest (Satta). Our dots match the first; the
   second is absent.
8. **Kōrin's crests** are fleshy, blunt lobes painted in the same stroke
   language as the body lines. Our ornamental spiral programme fits the
   Rimpa idiom reasonably, but its Hokusai-type breaker does not (F7).

### 3.2 Aesthetic judgements

These are my opinion, not checkable facts.

* Carved foam integrates with the key lines and palette better than v1. The
  foam now looks *cut* rather than drawn, which suits the woodblock pass.
* At full composition scale, foam is no longer the weakest element. The eye
  goes first to the repeated centred arch (F1), the curtain-stripe body and
  the empty, uniform background. Further foam refinement will be hard to see
  until those change.
* The ornamental programme is the most convincing as a complete artwork. The
  atmospheric programme is pleasant but interchangeable across seeds.
* The paper, grain and misregistration finish holds up well at print size.

## 4. Next development direction

### 4.1 Foam: diminishing returns in its current direction

Algorithmic sophistication in the current direction (collision, clustering,
variety) has reached diminishing returns. Hook tangles are down to 0.03 per
wave, seams are gone, and no new geometric failures appeared in 120 seeds.

The remaining foam gap with the prints is a **stylistic choice of scale and
density** (§3.1, points 1, 2 and 7), not a defect the current approach can
polish away. If foam is revisited, the next step should be a
reference-density option: many small claws along a continuous band, white
patterns carried into the body, and drifting claw clusters. More
sophistication of the same kind would not close the gap.

Cheap foam-adjacent fixes worth doing alongside other work:

* remove or redesign the cap windows (F4);
* keep spray off the sun (F3);
* test landing visibility and skip, move or enlarge the splash (F2);
* merge foam across overlapping waves (F9).

### 4.2 Ranked by expected visual impact and complexity

| rank | area | visual impact | complexity | why |
|---|---|---|---|---|
| 1 | **Wave silhouette: trough and overhang** (fix the arch, F1) | very high | medium | Visible in most monumental seeds at every size. The lip must hang over a trough below the base line, and the front face must continue into that trough instead of planting a second foot. This touches the wave solver and placement, not rendering. |
| 2 | **Compositional diversity and spatial depth** | very high | high | Every monumental seed has the same structure (REPORT.md §7.1, still true). Needed: an off-centre hero, a foreground echo wave, overlapping waves in troughs, middle-ground and distant planes (shore, rocks), and human-scale elements (boats; REPORT.md §8). These must be generic, not copies of a specific print's layout. |
| 3 | **Internal banding and engraving** | high | medium | Combed, flow-following line work is the most universal trait of the references, and our biggest stylistic gap after composition. The hybrid A+C idea (advected material lines as internal contours, REPORT.md §8) fits exactly. |
| 4 | **Background ocean structure** | medium-high | medium | Replace the scallop lattice with irregular receding swells, each with a white crest fringe, varied spacing and perspective diminution. This lifts turbulent and atmospheric together (F8, F10). |
| 5 | **Print authenticity** (bokashi wiping, block-aware gradients, sun halo rings, margins/border) | medium | low–medium | The finish is already good. Wiped bokashi and a printed border would add authenticity cheaply (REPORT.md §7.8–9). |
| 6 | **Foam reference-density option** (§4.1) | medium | medium | Moves the hero crest toward the Great Wave and Satta crest structure. Best done after 1–3, since it is judged against them. |
| 7 | **Ornamental breaker in Rimpa idiom** (F7) | medium (ornamental only) | medium | The breaker's body and crest should come from the same marbled line field, with blunt lobed crests. |

**Recommendation:** start with rank 1. It has the highest impact for its
cost and changes the reading of every monumental and turbulent image. It also
fixes part of F2, since a lip over a trough lands in visible water. Rank 2
builds on it. Foam work should pause apart from the cheap fixes in §4.1.

## 5. Related work: other generative approaches

A search of public code, papers and talks (December 2026) found **no
procedural generator comparable in scope**: none produces varied, complete
woodblock-style seascapes from a seed. The two closest are single-wave
homages to the Great Wave. Several other projects solve one part of the
problem, and three of those parts match ranks 1–3 in §4.2.

### 5.1 Comparison

| project | generative strategy | compared with ours |
|---|---|---|
| **roboteight/GreatWave** (TypeScript, Canvas 2D, animated) | One hand-placed wave outline, smoothed and perturbed per seed. Foam is a recursive branching function (8–12 roots, 2–3 children, depth 3). Seeded generator with derived sub-seeds; a rise → break → dissolve animation cycle. | Foam in the same family as our talon recursion, but placed uniformly: nothing ties it to the wave's geometry, prevents hook crossings or merges outlines. One composition, one palette, no print finish. The animation cycle is the one idea we lack. |
| **akaiyol/the-great-wave-of-kanagawa** (JavaScript, SVG, built by an AI-agent workflow) | One coordinate template reshaped per seed by four values (height, slope, lean, hollow bulge), with a no-fold check. Each foam cluster is drawn as one shared outline; field contours by marching squares. A "painted" mode tiles raster water images. | Seeds barely differ; foam is a few blobby fingers; its README says visual acceptance is not established. Two things it does better: internal bands follow the curl into the lip, and the front face sweeps down into the base, avoiding our arch (F1). It reached our "carve the foam as one shape" idea independently. |
| **LingDong's *Shan, Shui\**** (endless Chinese landscape, SVG) | A planner places objects at noise peaks with spacing rules; each object is built as geometry → contours → strokes. | Same build order as ours. The difference is composition: a planner placing many objects, against our four fixed programs. Its single shared random stream means changing one element shifts everything after it, which our private streams avoid. |
| **Dadfar & Welling, *Japanese-Style Toon-Based Water Shader*** (CMU 2019; 3D WebGL) | A height field of cosine bursts that spread over time; colour from cutting height into 4 flat bands; foam where the surface is flat and high, plus white trails behind moving waves. | A height field cannot overhang, so there is no curl. The authors note it misses the drifting lines inside Hokusai's waves, and that striped textures broke where the wave turned: the same gap as our vertical curtain bands (rank 3). |
| **Byun & Stomakhin, *Moana: Crashing Waves*** (Disney, SIGGRAPH 2017 talk) | Artists draw a series of cross-section curves for the wave's life cycle and sweep them along path curves with time offsets, so a wave breaks unevenly along its length. Whitewater is emitted from the peak region. | Closest in spirit to our spine-and-lip solver. Its key point is that the whole cross-section, trough included, is designed as one curve, which addresses F1 directly (rank 1). Time-offset sweeps suggest a way to make turbulent rows less identical. |
| **Fan 2009** (Bournemouth MSc thesis) | NURBS cross-sections that morph between shapes and are lofted into a 3D surface. | Same profile-curve idea, aimed at photoreal 3D; no stylisation to compare. |
| **Lu, Jaffer et al., *Mathematical Marbling*** (IEEE CG&A 2012) | Each comb stroke is a closed-form, invertible deformation; strokes are chained and filled ring boundaries are pushed through the chain. | Same family as our ornamental vortex advection, but exact and cheap. Could speed up the ornamental programme (slowest geometry, about 1 s) and give the uneven roll-ups our spirals lack (F7). |
| **Okada, Mizuno & Toriwaki 2002**, virtual woodblock printing | Physical simulation of the printing process, applied to ukiyo-e. | Only the abstract was readable. Relevant to block-aware gradients in the finish pass (rank 5). |

### 5.2 What this means for the ranking

* **Where ours is ahead.** Of everything found, ours is the only generator
  with several composition programs, a woodblock finish, resolution
  independence, outputs that stay stable when artistic controls change, and a
  documented evaluation. Its geometry-driven foam is more developed than
  either Great Wave homage.
* **Supporting rank 1 (silhouette).** Moana and akaiyol both design the
  cross-section so the lip falls into a trough.
* **Supporting rank 2 (composition).** LingDong's planner is a working model
  for compositional variety built from placed elements.
* **Supporting rank 3 (engraving).** akaiyol's curl-following bands and the
  CMU paper's admitted failure both point at flow-following internal lines.
* **Not worth borrowing.** Height-field shaders (they cannot curl) and AI
  image generators (not procedural; many search results were these and were
  excluded).

### 5.3 Limits of this survey

* Not readable (rate-limited or blocked): the fxhash/raster.art pages for
  Pizza Punk's *Ukiyo* and ykxotkx's ukiyo-e seascape, the Waveblocks
  write-up, and an MDPI paper on rendering 3D scenes in ukiyo-e style. Only
  their one-line descriptions are known.
* akaiyol: source read and committed gallery images viewed. roboteight: only
  a summary of its renderer code was available; its output was not viewed.
  No third-party code was run.

### 5.4 Sources

* [roboteight/GreatWave](https://github.com/roboteight/GreatWave)
* [akaiyol/the-great-wave-of-kanagawa](https://github.com/akaiyol/the-great-wave-of-kanagawa)
* [LingDong-/shan-shui-inf](https://github.com/LingDong-/shan-shui-inf)
* [ToshY/seigaiha](https://github.com/ToshY/seigaiha) (a seigaiha pattern generator; not comparable)
* [Dadfar & Welling, Japanese-Style Toon-Based Water Shader (PDF)](https://cardadfar.github.io/japanese_water_shader/images/paper.pdf)
* [Byun & Stomakhin, Moana: Crashing Waves (PDF)](https://history.siggraph.org/wp-content/uploads/2022/09/2017-Talks-Byun_Moana-Crashing-Waves.pdf)
* [Fan, Procedural Modelling and Animation of Breaking Waves](https://nccastaff.bournemouth.ac.uk/jmacey/MastersProject/MSc09/Fan)
* [Jaffer, Marbling mathematics](https://people.csail.mit.edu/jaffer/Marbling/Mathematics)
* [Lu et al., Mathematical Marbling (IEEE)](https://ieeexplore.ieee.org/document/5887299/figures)
* [Okada, Mizuno & Toriwaki, Virtual Woodblock Printing (J-STAGE)](https://www.jstage.jst.go.jp/article/artsci/1/2/1_2_74/_article/-char/en)
* [Ukiyo by Pizza Punk (listing, unread)](https://www.raster.art/artwork/ukiyo-by-pizza-punk/about)
* [Ukiyo-e seascape by ykxotkx (listing, unread)](https://www.raster.art/artwork/ukiyo-e-seascape-in-bloom-by-ykxotkx/about)

## 6. Reproduce

```bash
python tools/gallery.py contact; python tools/gallery.py proofs; python tools/gallery.py curated
python tools/gallery.py sweeps;  python tools/gallery.py hires;  python tools/crops.py
python tools/gallery.py timing
python tools/robustness.py                                    # 4 x 30-seed sheets
python tools/robustness.py --cases monumental:5,monumental:1,monumental:9,monumental:20,turbulent:8,turbulent:17 --name models_representative
python tools/robustness.py --cases monumental:13,monumental:28,monumental:16,turbulent:2,ornamental:5,ornamental:14 --name models_problem_cases
```

The before/after sheets, failure sheet and reference sheet were assembled
with one-off scripts from the previous gallery (kept outside the repository)
and the downloaded reference scans. The reference scans are not stored in the
repository except as reduced copies inside `reference_comparison.jpg`.

---

## 7. Experiment 2026-12-03: cross-section chart for bands (`bands_model=chart`, Step 1)

Branch `chart-sections`, baseline `main` @ 436a4cf. **Not promoted; the default is still `offset`.**

**Hypothesis.** The curtain bands (§3.1 point 3, rank 3) come from `body_bands`, which offsets
`wv.top` along its normals and so knows nothing about the face. If bands are drawn between iso-`v`
lines of one shared chart spanning the outer and inner curves, they will run up the back, over the
crest into the lip and down the face, and read as one body of water.

**What changed**

* `Wave.chart()` → `Chart` (`ukiyo/wave.py`). This is a ruled surface `O(u) + v'(I(u) − O(u))`
  with a small bulge, `v' = v + 0.1·sin πu·sin πv`. `u` is the normalised arc length of `top`. The
  inner curve is paired piecewise between anchors: the tail ends, back base ↔ trough, the back
  point at cavity-foot height ↔ the cavity foot, the underside apex ↔ its lip point, and tip ↔ tip.
  Pairing is by height on the face and tails, and by arc length through the cavity and lip. The
  chart is built on demand, consumes no random numbers, and needed no change to the wave
  construction.
* Valid domain `u ≥ u0`, which starts at 5% of the base-to-cavity height. Below that, and on the
  tails, the rulings run parallel to the flat sea and the base, and the chart folds. That flat base
  is the F1 geometry itself.
* `waveart.chart_bands`: a normalised partition of `v` with two-tone parity, irregular widths,
  pinching light bands, convergence at the tip, a depth cap of 0.8 local units from both surfaces
  (the deep body stays plain bokashi) and a fade-in at `u0`. It draws a fixed 2 + 24·11 values.
* The top engraving family is placed in the chart (`v = f`) through a new `place` hook on
  `stroke_family`, which makes no random draws. `chart_engraving=0` turns this off. The face family
  stays on offsets because it also emits the face foam trails.
* `compose.style_dict` passes `bands_model` and `chart_engraving` through. Usage:
  `--set bands_model=chart`.

**Earlier attempts in this round (measured, discarded).** (1) Pure arc-length pairing with a
crest ↔ cavity-foot anchor: folds in 335 of 400 breakers, because the crest sits directly above the
cavity foot and the rulings ran along the face. (2) Height pairing including tails: 101 folding
breakers, all at the base and tails. (3) The current domain: 0.

**Commands**

```bash
python tools/chartlab.py proofs experiments/chart/baseline                       # before editing
python tools/chartlab.py proofs experiments/chart/step1 --set bands_model=chart
python tools/chartlab.py sheet experiments/chart/baseline experiments/chart/step1 --mode flat --out experiments/chart/sheets/step1_flat.jpg
python tools/chartlab.py crop experiments/chart/crops/mon5_chart_finished_3840.png --case monumental:5 --set bands_model=chart --cw 1600 --ch 1100
python tools/chartlab.py folds --n 30 --comps monumental,turbulent
python tools/robustness.py --comps monumental,turbulent --set bands_model=chart --tag _chart --out experiments/chart/robustness
python -m pytest -q tests
```

**Proofs** (git-ignored, `experiments/chart/`): `baseline/` and `step1/` (10 cases × silhouette,
flat and finished at 1200×750, plus params JSON and timing), `sheets/step1_{silhouette,flat,finished,crops}.jpg`,
`crops/mon{1,5}_{offset,chart}_finished_3840.png`, `robustness/seeds_{monumental,turbulent}_carved_{offset,chart}.jpg`.

**Tests and measurements** (all actually run)

* `pytest`: 26 passed. Covers determinism; the default path equal to digests recorded at 436a4cf;
  chart changes only `band`/`contour` ops (identical silhouette pixels); a fixed draw count; valid
  and finite polygons; no fold over 30 monumental seeds.
* Matched proofs: all 10 silhouettes are pixel-identical. Every non-band, non-contour op in seven
  scenes across the four intentions is identical. Ornamental and atmospheric are unchanged.
* `prototypes/stability_check.py`: 0.0000 for all pairs.
* 400 breakers (30 monumental + 30 turbulent scenes): 0 folded Jacobian cells (min J/median
  0.0046), 0 invalid bodies, 0 invalid raw band polygons out of 7,609, 0 non-finite coordinates,
  0 band area clipped by the body, and every wave valid on its first attempt.
* Timing (Apple M5, macOS, NumPy 2.5.5, 1200×750, median of 3, offset → chart, mean over the
  10 cases): build 0.447 → 0.433 s, flat raster 0.071 → 0.064 s, finished 0.472 → 0.458 s,
  ops 1959 → 1713.

**What looks better** (judgement, from sheets and the two native crops). Bands run unbroken from the
back over the crest, curl around the cavity roof into the lip, and continue as their own bands down
the face. The offset model's pale stepped wedge and cut key line under the hollow (mon 1, 9, 5) are
gone. Engraving now shares the bands' direction, so there is far less criss-crossing. The best case
is mon 12; 13, 20 and 27 are also clearly better.

**What regressed or is still wrong**

* Steep, nearly straight backs still read as near-vertical stripes (mon 1, 5, 7, 10, 16). They now
  converge into the lip, but the curtain reading is reduced, not removed.
* Tone rises with `v`, so on some seeds the face half becomes a large pale area (mon 1, 5).
* The heroes look more alike: every seed has the same fan of stripes.
* Near the crest the chart-placed hairlines run as long diagonals across the dark back bands, which
  is a little busy (mon 5 crop).
* 81 sub-6 px² specks at pinch and cap ends across 244 large waves (at most 3 per wave).
* No bands below `u0` or on the tails. This is invisible for heroes (below the canvas) but leaves a
  plain base on some turbulent breakers.
* Turbulent breakers get fewer, wider, higher-contrast bands than offset.

**Open.** The face engraving family is still on offsets. Non-breaking swells keep offset bands
(their Λ chevrons predate this change). Riders (off by default) are untested. Only contact sheets
and two native crops were inspected, not every tile at native resolution. Step 2 (`section=trough`)
is not started: it waits for review of these proofs.

---

## 8. Experiment 2026-12-03: trough, free lip and back rise (`section=trough`, Step 2)

Branch `chart-sections`, on top of Step 1 (accepted as a flagged model). **Not promoted; the default
is still `section=flat`.** All proofs are judged with `bands_model=chart` on.

**Hypothesis.** The arch (F1) comes from the face planting a second foot on the same plane as the
back's foot, and from the lip ending close to that plane. Three changes should let the lip hang free
and make the face read as water continuing into a hollow, not as a leg: a trough below the base line
with the sea recovering in front of it, a minimum clearance under the tip, and an echo wave that
hides the foot.

**What changed** (`ukiyo/wave.py`, `ukiyo/compose.py`; Wave consumes no new random numbers)

* **Trough.** The face is built exactly as in the flat model. Then its lower part is carried down
  *and forward* by `(−1.2·td, −td)·g`, where `g` is a smoothstep blend below 0.45 of the
  cavity-foot height. The upper face and cavity are unchanged and the foot keeps a level tangent.
  The front tail rises smoothly from the trough toward sea level, then drops away as before.
* **Back rise** (`back_rise` 0..1) shortens the flat run (`back_flat × (1 − 0.8r)`) and lengthens
  the back (`back_len × (1 + 0.6r)`), so the back climbs diagonally into the crest. The tangent at
  the foot stays level.
* **Lip clearance.** The tip must end `plane_clear` (0.15) above the sea surface at the wave's own
  depth. Compose passes this as `sea_level`, and the rule is folded into `min_tip` so the tip
  solver aims there. The tip must also end `lip_clear` (0.35) above the face, trough or front tail
  directly below it (`Wave.tip_gap`). A gap failure retries inside the existing 12-attempt loop
  (trough +0.04, turn × 0.95, overshoot +0.05). `Wave.fail` records anything left unresolved.
* **Randomness.** `section_over` draws a fixed 4 values per wave from
  `stream(seed, comp, "section", kind, plan index)`: trough depth (heroes 0.15–0.40, others
  0.08–0.28) and back rise (35% keep the wall; the `back_rise` control scales it and 0 disables
  it). Monumental base heights moved into `_mon_base`, so the build and the `_unpeek` replay use
  identical overrides (replay = built hero on 30/30 seeds).
* **Echo.** With `section=trough`, the first foreground wave is placed where the hero's face meets
  the visible sea. Only its position changes; its draws are consumed as before.
* Not affected: ornamental (its deliberate arch), atmospheric, swells and riders.

**Rejected along the way**

1. Moving the trough endpoint down and scaling the face controls to the deeper drop. The visible
   face became *more vertical*, a column, because the forward sweep moved below the sea line
   (mon 12 lost its sweep; mon 5 and 20 turned into posts).
2. `plane_clear = 0.3`. Turbulent breakers sit 0.3 local units below their row line, so `min_tip`
   rose to about 0.6 and the curls became short fins. 0.15 keeps the curls (compared on tur 3, tur 8
   and mon 5).

**Measurements** (30 seeds each, aspect 1.6, unless stated otherwise)

| | flat | trough |
|---|---|---|
| hero foot hidden by a nearer wave (≥60% of the face's lowest 0.12 canvas) | 1/30 | **20/30** (3 partial; 7 seeds have no foreground wave) |
| hero tip gap to the surface below, median / min (local units) | 0.40 / 0.21 | 0.46 / 0.35 |
| turbulent tip gap, median / min | 0.42 / 0.20 | 0.55 / 0.39 |
| hero tip height, median | 0.45 | 0.48 |
| monumental breakers needing retries | 0/167 | 13/167 (max 9 attempts) |
| turbulent breakers needing retries | 0/233 | 0/233 |
| unresolved failures / invalid bodies | 0 / 0 | 0 / 0 |
| chart folds (default 5% cut) | 0/400 | 0/400 |

Portrait (0.625) and ultrawide (2.4), 15 seeds × 2 intentions each: no invalid bodies, no
unresolved failures, clearance met by all 486 breakers, no chart folds, at most 9 attempts.

Timing (Apple M5, 1200×750, median of 3, chart + flat → chart + trough, mean of 10 cases): build
0.437 → 0.448 s, flat raster 0.064 → 0.067 s, finished 0.464 → 0.467 s, ops 1713 → 1724.

**Can the chart's 5% lower cutoff go?** No. It can drop to 2% in both models (0/400 folds), but
not to 0: flat folds in 101/400 breakers, and trough is *worse* at 306/400. With the trough, the
face near its bottom runs level back toward the wave under a ruling that now slopes down to it, so
the face side of the chart folds. Removing the cutoff would need different base pairing, for example
pairing the trough bottom with the back tail. The default stays at 5%.

**Tests.** `pytest`: 47 passed (21 new in `tests/test_section.py`). They cover: shared-stream
parameters identical to flat for every wave; ornamental, atmospheric and sky unchanged; valid finite
bodies that meet both clearance rules with no unresolved failure (seeds 1–10, both intentions); no
chart fold over 30 monumental scenes; replay = built hero; determinism; the `back_rise` switch. The
default path still equals the `main` digests. `prototypes/stability_check.py` reports 0.0000 on all
20 pairs.

**Commands**

```bash
python tools/chartlab.py proofs experiments/chart/step2 --set bands_model=chart --set section=trough
python tools/chartlab.py proofs experiments/chart/step2_norise --set bands_model=chart --set section=trough --set back_rise=0 --modes silhouette,flat
python tools/chartlab.py crop experiments/chart/crops/mon5_trough_finished_3840.png --case monumental:5 --set bands_model=chart --set section=trough --cw 1600 --ch 1100
python tools/robustness.py --comps monumental,turbulent --set bands_model=chart --set section=trough --tag _chart_trough --out experiments/chart/robustness
python -m pytest -q tests
```

**Proofs** (git-ignored, `experiments/chart/`): `sheets/step2_silhouette.jpg` (main | flat |
trough with `back_rise=0` | trough), `sheets/step2_{flat,finished}.jpg` (main offset | chart flat |
chart trough), `sheets/step2_crops.jpg`, `crops/mon{1,5}_trough_finished_3840.png`,
`robustness/seeds_{monumental,turbulent}_carved_chart_trough.jpg`, portrait
`step2_aspect/`, and timings in `timing_step2.txt`.

**What looks better** (judgement). Where an echo exists, the face no longer plants a foot: it sweeps
down and forward and disappears behind a nearer wave (mon 1, 3, 5, 9, 12, 16). The pocket under the
lip opens into a C instead of the narrow slot that closed the bridge (mon 1, 9). Diagonal backs give
the heroes weight and a climbing mass, and the chart bands follow those backs cleanly into the curl
(mon 5 crop; 13, 27). The portrait proof (mon 12) reads as a free-hanging lip over open water.

**What regressed or is still wrong**

* **Solo compositions** (7/30 with no foreground wave: 6, 8, 18, 20, 21, 26, 27) still plant the
  face on open sea, so the arch persists there. 4, 23 and 25 are only partly covered.
* **The trough itself is mostly invisible.** The sea rows drawn in front do not dip, so the hollow
  hides behind them for heroes and for most turbulent breakers. The visible gains come from the
  forward carry, the clearer tip and the echo. A visible trough needs rows that respond to the waves
  (composition level, not done).
* **Heroes are wider.** With back rise, some backs reach the frame corner (mon 5, 16), which reduces
  negative space on the back side.
* **Turbulent:** long diagonal backs read as wide striped ramps and add overlap (tur 1, 2, 10, 16).
* The trough heroes' lip parameters differ from flat (the tip solver targets the clearance), so
  old seeds do not reproduce their flat lips under `section=trough`. Flat is unchanged.

**Open / not evaluated.** Landing splash visibility (F2) with the new receiving surface; foam is
geometry-driven, so its ops change with the geometry but were not separately judged. Riders with
the trough (they are off by default). The 120-case protocol was run only for monumental and
turbulent (the two affected intentions).

## 9. Round 3 behind flags: curved back, solo swell, cap windows, sun clearance (2026-12-03)

**Hypothesis.** Four small fixes to the Step 2 problems leave everything else in place:

1. A curved, length-capped back rise keeps the climbing mass but gives back the negative space
   behind the hero.
2. No back rise in turbulent removes the striped foreground ramps.
3. A low swell over the hero's foot in solo seeds removes the planted arch.
4. Deleting the eye-like cap windows and keeping spray out of the sun cleans up F3/F4.

Defaults are unchanged. The bands are not touched (they are the next round).

**Changes**

* **Back rise** (`section=trough`):
  * `back_bend` defaults to 0.3 under trough (0.8 was the Step 2 straight ramp). The lengthened back
    keeps part of its flat run, so it stays concave and steepens into the crest.
  * Frame cap: compose passes `back_max`, the local distance from the crest to the frame edge behind
    the wave. Where the back crosses that edge, it may stand no higher than the unrisen back does
    there (or `sea_level + 0.15`). The largest rise that fits is found by bisection, with no random
    draws.
  * A first version capped the *base position*. It disabled the rise on every hero, because hero
    bases already lie beyond the frame in the flat model. It was replaced before any evidence was
    rendered.
  * Result: 17/30 monumental heroes draw a rise above 0.1, and 8 keep one after the cap. Turbulent
    passes `rise=0`.
* **Solo swell** (`solo_swell`, default 1 under trough): when a monumental seed has no foreground
  wave, a non-breaking `sample_swell` is placed at depth 0.045 over the hero's foot. It draws from its
  own stream `R.stream(seed, "mon", "solo")`. It has foam and engraving but no pigment bands, because
  offset bands fold at a squashed swell's crest.
* **`cap_windows=0`**: removes the `holes` of the impact and lip foam masses before emission. This
  deletes the windows rather than redesigning them. The foam stream is unchanged.
* **`sun_clear=1`**: `sea.disk()` records disks in `sc.meta["disks"]`. Spray dots within
  `r·1.25 + dot_r` of a disk are dropped after the scene is built (filter only, no draws).
* **Bug fixed:** `Wave._valid` returned on an invalid body before it set `_gap_ok`, so the trough
  retry raised `AttributeError`. Concave backs make this reachable (monumental 21 portrait). The fix
  has a regression test.

**Measurements** (Apple M5, Python 3.12, NumPy 2.5.5)

* **Foot coverage** (hero's lowest face more than 60% covered by nearer water):
  * flat: 1/30
  * Step 2: 20/30
  * round 3: 27/30, with no seeds lacking a foreground wave
  * Still partial: 4 (0.45), 23 (0.36), 25 (0.56). In all three the echo exists but is too small.
* **Sun**: 17/30 monumental seeds have a disk at both aspects.

  | | spray dots touching a disk |
  |---|---|
  | landscape, before | 28 |
  | landscape, `sun_clear=1` | 0 |
  | portrait, before | 13 |
  | portrait, `sun_clear=1` | 0 |

* **Cap windows**:
  * Monumental 5 landscape: window fills go from 3 to 1. The remaining fill is a sea-row groove at
    depth 0, not a wave cap.
  * Monumental 12 portrait: 1 to 0. That seed has no sun, so F3 is untestable there.
* **Timing** (`timing_round3.txt`, 1200×750, 10 cases):

  | | build | flat | finished |
  |---|---|---|---|
  | trough (current code) | 0.457 s | 0.068 s | 0.486 s |
  | round 3 flags | 0.455 s | 0.067 s | 0.483 s |

  Both runs use the same machine and backend. The difference is within noise.
* **Tests**:
  * `python -m pytest -q tests`: 57 passed. New tests cover cap windows, sun clearance, solo-swell
    isolation, no turbulent rise, the risen back staying low at the frame edge, and the retry
    regression.
  * `prototypes/stability_check.py`: 0 differing pixels.

**Commands**

```bash
R3="--set bands_model=chart --set section=trough --set cap_windows=0 --set sun_clear=1"
python tools/chartlab.py proofs experiments/chart/round3 $R3
python tools/chartlab.py sheet experiments/chart/baseline experiments/chart/step2 experiments/chart/round3 --mode flat --labels "offset flat,step2 trough,round3" --out experiments/chart/sheets/round3_flat.jpg   # also silhouette, finished
python tools/robustness.py --comps monumental,turbulent $R3 --tag _round3 --out experiments/chart/robustness
```

**Proofs** (git-ignored, `experiments/chart/`):

* `sheets/round3_{silhouette,flat,finished}.jpg` (offset flat | Step 2 trough | round 3)
* `robustness/seeds_{monumental,turbulent}_carved_round3.jpg`
* `sheets/round3_turbulent_9_13_14.jpg` (Step 2 above, round 3 below)
* `sheets/round3_f3f4_mon5_landscape.jpg`, `sheets/round3_f3f4_mon12_portrait.jpg`
* `sheets/round3_solo_flat.jpg`, plus `round3_solo/` and `round3_nosolo/`

Note: `step2/` was rendered with the Step 2 code, but the "trough" column of `timing_round3.txt`
uses the current code.

**What looks better** (judgement)

* Negative space behind the hero is back on 13, 20 and 27, which were the widest Step 2 backs.
* Heroes that keep a rise (e.g. 4, 10, 21, 26) climb in a concave curve rather than a ramp.
* In turbulent seeds 9, 13 and 14, the long ramps added in Step 2 are gone. The remaining backs match
  the offset/flat baseline tile for tile.
* Solo seeds read as a hero rising behind a nearer band of water instead of standing on the sea.
* On mon 5 the eye windows and the dots over the sun are gone.

**What regressed or is still wrong**

* **The solo swell is plain.** Without bands it is a flat dark mound with a smooth edge (20, 27). It
  needs chart or tone treatment in the band round.
* **The cap compares against the flat back.** Where the flat back already leaves the frame high
  (mon 21, 26, 28 on the left edge), the corner stays filled. Fixing that would mean capping below
  the flat model, which changes the composition.
* **Most drawn rises are cancelled.** 9 of 17 drawn rises are removed by the cap, so the per-seed
  rise variety is narrower than in Step 2.
* Foot coverage is still partial on 4, 23 and 25, where the echo is too small. The echo was not
  enlarged.

**Open.** The trough itself is still mostly hidden by the sea rows (composition level). The
5% chart cutoff stays.

## 10. Band round behind flags: smooth junction, solo swell bands, tone, iso engraving, band ends (2026-12-03)

**Hypothesis.** Five changes inside the water can make the bands describe one body of water. They
leave silhouettes, key lines, foam masses, sea and sky unchanged:

1. A continuous chart across the lip-underside/cavity junction.
2. Pigment bands on the solo swell.
3. Tone along u.
4. Engraving that stays inside the bands.
5. Bands that start or end partway.

All are new flags. Defaults are off and the Step 1/round 3 outputs are unchanged.

**Baseline**: round 3 flags (`bands_model=chart section=trough cap_windows=0 sun_clear=1`).

**Changes** (each its own flag)

1. **`chart_join=σ`** (0.04 tested).
   * **Problem.** The inner curve has a corner where the underside meets the cavity arc, and a ruled
     surface carries a share v of it into every iso-v line. The pairing's slope also jumps at the
     anchors. Together these made the stepped corner.
   * **Fix.** The pairing (inner arc length as a function of outer arc length) is Gaussian-smoothed
     from the face anchor to the tip, with scale 4σ. The inner target is blended from a σ-smoothed
     copy of the inner curve to the true curve, `I_eff = Is + v⁴(I − Is)`, so v = 0 and v = 1 stay
     exactly on the top and inner curves.
   * **Fold guard.** Strong smoothing can fold the chart right at a sharp notch (v ≥ 0.94).
     `Wave.chart` therefore backs off deterministically (σ × 1, 0.75, 0.5, 0.25, 0) to the first
     chart with no fold.
   * **Measured** over 177 breaking waves (30 monumental landscape seeds and 3 portrait):
     * 150 keep the full σ, 15 use 0.03, 10 use 0.02 and 2 use 0.01. No chart folds.
     * Max turning of iso-v lines over a 0.04 window (mean over waves):

       | v | before | after |
       |---|---|---|
       | 0.5 | 29.2° | 18.6° |
       | 0.7 | 37.7° | 25.4° |
       | 0.85 | 42.5° | 33.4° |

     * The innermost bands still trace the notch, which is part of the silhouette.
2. **`solo_bands=1`**.
   * The solo swell gets 4–6 bands that are *vertical* offsets of its top curve. The top is a graph
     y(x), so these cannot fold; normal offsets fold at the squashed crest.
   * Each band reaches its own distance behind and ahead of the crest, then tapers out.
   * A pale crest line is drawn just under the surface.
   * They use their own generator `default_rng([band seed, 13])`.
3. **`band_tone=1`**: nested translucent level sets of a tone field in chart coordinates. Because the
   regions are nested, there are no seams between steps.
   * Dark field: `A(u)(0.25 + 0.75 v^1.5)`. A ramps from 0 on the back to 1 at the cavity foot and
     stays at 1 to the tip. Up to about 50% of `mix(deep, ink, 0.35)`.
   * Light field on the back: `(1 − A)(1 − v)`, up to about 30% of `light`.
   * No random draws.
4. **`chart_iso=1`**: both engraving families are placed on iso-lines of the *band coordinate*
   (linear in band index between the band edges).
   * Each stroke stays in the middle 30–70% of one band, so it never crosses a band edge.
   * Successive strokes in a band take fixed slots (0.5, 0.3, 0.7, …), so they do not bundle.
   * The face family is mapped into the chart through the pairing `T`.
   * Widths thin out near the crest (0.2× at the crest, full beyond ±0.07 u) and end with a band
     that ends.
   * Same random draws as before.
5. **`band_ends=1`**: about 56% of bands (never the rim band) start or end partway, from their own
   generator `default_rng([band seed, 17])`.
   * **First version (rejected).** It ramped the band's width in the v partition. Every other band
     then shifted sideways, and short ramps made visible kinks in all bands (`bands_crop_mon1.jpg`
     iterations).
   * **Kept version.** The partition is unchanged. An ending band is eaten from its rim side by its
     neighbour's tone over a smooth ramp (0.1–0.25 u), so it tapers against the next band while the
     neighbour widens.

**Tests.** `python -m pytest -q tests`: 75 passed.
* New `tests/test_bands.py` (18 tests):
  * only marks inside the water change
  * each flag is inert when off
  * the joined chart is fold-free over 30 seeds and keeps its boundary curves
  * the corner is reduced on 12 portrait and 5
  * `band_ends` draws only from its own stream and keeps the partition
  * iso strokes stay inside their band
  * tone ops are band-only
  * solo bands touch only the swell
* `prototypes/stability_check.py`: 0 differing pixels.

**Timing** (`timing_bands.txt`, 1200×750, 10 cases, same run). Build 0.80 → 1.15 s (+43%), flat
raster 0.117 → 0.151 s, finished 0.85 → 0.88 s, ops 1741 → 1907. The cost comes from the fold
checks of the σ backoff and per-point band lookups. Absolute times in this run are about 1.75× the
round 3 run, so the machine load differed; compare within the run only.

**Commands**

```bash
R3="--set bands_model=chart --set section=trough --set cap_windows=0 --set sun_clear=1"
B="--set chart_join=0.04 --set solo_bands=1 --set band_tone=1 --set chart_iso=1 --set band_ends=1"
python tools/chartlab.py proofs experiments/chart/bands $R3 $B
python tools/chartlab.py sheet experiments/chart/round3 experiments/chart/bands --mode finished --labels "round3,band round" --out experiments/chart/sheets/bands_finished.jpg   # also flat, silhouette
python tools/chartlab.py crop experiments/chart/band_after/mon12p_finished.png --case monumental:12 $R3 $B -W 1500 -H 2400 --cw 900 --ch 1100 --at 280,522
python tools/chartlab.py crop experiments/chart/band_after/mon5_finished.png --case monumental:5 $R3 $B --cw 1600 --ch 1100   # also mon 1
python tools/chartlab.py crop experiments/chart/band_join/mon5_hollow.png --case monumental:5 $R3 --set chart_join=0.04 --cw 1600 --ch 1100 --at 1750,450
python tools/robustness.py --comps monumental,turbulent $R3 $B --tag _bands --out experiments/chart/robustness
```

**Proofs** (git-ignored, `experiments/chart/`):

* `sheets/bands_{silhouette,flat,finished}.jpg`: round 3 | band round, 10 cases. The silhouettes
  are identical.
* `sheets/band_join_mon12p.jpg`, `sheets/band_join_mon5.jpg`: native crops before | after,
  `chart_join` only. Mon 5 is cropped at the top of the hollow.
* `sheets/bands_crop_{mon12p,mon5,mon1}.jpg`: native crops, round 3 | all band flags.
* `sheets/band_solo_finished.jpg`: seeds 6, 12, 20, 27, round 3 | `solo_bands=1`.
* `robustness/seeds_{monumental,turbulent}_carved_bands.jpg`
* Raw crops in `band_before/`, `band_join/`, `band_after/`, and timings in `timing_bands.txt`.

**What looks better** (judgement)

* **Junction.** Bands now curve through the junction on 12 portrait and 5. Only the innermost band
  follows the notch.
* **Tone.** Water is darker under the lip and at the top of the hollow and lighter on the back, which
  gives the curl more weight.
* **Engraving.** Lines run with the bands instead of across them. They are sparser at the crest and
  end where their band ends.
* **Band ends.** Merged and ending bands break the uniform full-length fan into broader blocks
  (mon 1, 5, 9).
* **Solo swell.** It reads as banded water rather than a dark hill (6, 8, 18, 20, 21, 26, 27).

**What regressed or is uncertain**

* **Heroes are darker overall.** On darker palettes the two-tone contrast drops (mon 7, 22, 28 in the
  30-seed sheet). The tone strength (50% dark, 30% light) was not tuned per palette.
* **Engraving is more regular.** Lines on iso-lines lose the hand-drawn wander of the old strokes.
  At thumbnail size the engraving is much less visible.
* **Ink lines can still sit close together** in a wide band (mon 1, centre).
* **The solo crest line** is mostly hidden by the swell's crest foam. The swell bands are simple
  wavy stripes.
* **Seed 12 is not a solo seed** (it has a foreground wave), so `solo_bands` does not change it.
* **Turbulent changes little** at thumbnail size.
* **Build cost rises** by about 40%.
* `chart_join` is not applied to Step 1 charts unless the flag is set.

## 11. Band adjustments and the `water=v2` preset (2026-12-03)

**Requests.**
* Light bands flat and crisp, with gentler darkening on dark bands only.
* Fewer, softer solo-swell bands.
* Evenly spaced, slightly heavier iso engraving.
* A single preset for the accepted flags.

**Changes.** The accepted band-round versions stay selectable as value 1 of each flag; the
adjustments are value 2. Defaults are unchanged.

* **`band_tone=2`**: only the dark level sets of the tone field, about 25% in total (half of
  `band_tone=1`), intersected (shapely) with the dark, even-tone band pieces. The light bands and the
  light back layer are not touched.
* **`solo_bands=2`**: 2–3 bands instead of 4–6. It still draws one value, so the draw count is
  unchanged. Colours are taken from the sea rows' own ramp: dark `mix(deep, mid, 0.5)`, light
  `mix(mid, light, 0.3)`, at alpha 0.6.
* **`chart_iso=2`**:
  * Each engraving family runs twice. A counting pass runs on a deep copy of the generator and
    tallies the strokes per band. The real pass places the j-th of n strokes in a band at
    `(j + ½)/n` across its middle 76%.
  * The real stream is consumed exactly as in one pass (tested).
  * Widths are ×1.4.
* **`water=v2`** (`compose.WATER`, applied in `resolve`) sets `bands_model=chart`, `section=trough`,
  `cap_windows=0`, `sun_clear=1`, `chart_join=0.04`, `solo_bands=2`, `band_tone=2`, `chart_iso=2`
  and `band_ends=1`.
  * Explicit parameters override the preset.
  * `water=v1` or no `water` is the current default.
  * Unknown values raise an error.
  * The saved parameter JSON records the expanded flags.
  * It works through `--set water=v2` in the CLI, chartlab and robustness. It is not exposed in the
    studio UI.

**Tests.** `python -m pytest -q tests`: 83 passed. 8 new tests:
* the preset equals its flags, and overrides win
* `water=v1` leaves the default untouched
* tone v2 lies inside the dark bands at 25%
* tone v2 only adds band ops
* solo v2 uses 2 colours at alpha 0.6 and is isolated
* the two-pass engraving consumes the stream like one pass

`prototypes/stability_check.py`: 0 differing pixels.

**Timing** (`timing_v2.txt`, same run, 1200×750, 10 cases):

| | build | flat | finished | ops |
|---|---|---|---|---|
| round 3 flags | 0.61 s | 0.087 s | 0.62 s | 1741 |
| `water=v2` | 0.92 s | 0.131 s | 0.65 s | 2081 |

The counting pass and the dark-band intersections add to the band round's cost.

**Commands**

```bash
python tools/chartlab.py proofs experiments/chart/v2 --set water=v2
python tools/chartlab.py sheet experiments/chart/baseline experiments/chart/round3 experiments/chart/bands experiments/chart/v2 --mode finished --labels "main offset,round3,band round,water=v2" --out experiments/chart/sheets/v2_finished.jpg   # also flat, silhouette
python tools/robustness.py --comps monumental,turbulent --set water=v2 --tag _v2 --out experiments/chart/robustness
python -m ukiyo.cli --comp monumental --seed 5 --set water=v2 -o proof.png
```

**Proofs** (git-ignored, `experiments/chart/`):

* `sheets/v2_{silhouette,flat,finished}.jpg`: main offset | round 3 | band round | `water=v2`, 10 cases
* `robustness/seeds_{monumental,turbulent}_carved_v2.jpg`
* `sheets/v2_adjust_finished.jpg`: monumental 1, 7, 22, 28 (tone) and 6, 20, 27 (solo), round 3 | band round | v2
* `sheets/v2_crop_{mon12p,mon5,mon1}.jpg`: native crops, round 3 | band round | v2

**Observed** (judgement)

* **Tone.** On mon 7, 22 and 28 the light bands are back to round 3's flat lightness. The two-tone
  contrast is clearly better than in the band round, and the dark bands still deepen toward the lip
  and hollow.
* **Solo swell.** On 6, 20 and 27 it is now a quiet banded swell close to the sea rows. It no longer
  competes with the hero. At thumbnail size its bands are barely visible.
* **Engraving.** At native size the lines are evenly spread (three lines at sixths in the wide light
  band of mon 1) and heavier.

**Uncertain or still weak**

* At thumbnail size the engraving is still faint compared with round 3's wandering strokes. ×1.4 is
  "slightly heavier", as asked, not a large change.
* Turbulent proofs change little at thumbnail size.
* The cost increase (build about +50% over round 3) is not optimized.
* Not run: portrait or unusual aspects with v2 beyond the 12-portrait crop, and the ornamental and
  atmospheric intentions. Those don't use breakers, but they also weren't rendered with v2.

## 12. Sun clearance, aspect check and promotion of `water=v2` (2026-12-03)

> **Seed break.** Since this entry `water=v2` is the default for all compositions. Seeds and
> parameter files made earlier render differently. `water=v1` reproduces them: it is digest-tested
> against `436a4cf` (`tests/test_chart.py::test_water_v1_matches_main_fixture`), and
> `docs/img/curated_v1/01_monumental_s5.json` (now `git show gallery-v1:docs/img/curated/01_monumental_s5.json`)
> with `water=v1` matches that digest. Monumental,
> turbulent and ornamental scenes with breakers change. Atmospheric scenes without breakers or
> spray over a disk are pixel-identical (curated 13–16 and the atmospheric contact sheet did not
> change).

**Sun clearance (`sun_hero=1`, part of v2).** The sun or moon may not overlap or touch the union of
the hero's body, bands, key lines and foam (main wave and twin), with a gap of at least 0.5 × its
radius.
* If it would, the disk ops are translated by the smallest shift that fits. Candidates are rings of
  centres around the original position, nearest first. A position fits inside the frame, above the
  horizon by 1.2 r and below the top by 1.5 r.
* If no position fits, the disk is removed.
* It is a post-build translation of finished ops: no random draws. The spray clearance (`sun_clear`)
  runs afterwards on the new position.
* Applies to monumental only, the composition with a hero.
* The 30 robustness seeds (13 have no sun at any aspect):

  | aspect | moved | removed | kept |
  |---|---|---|---|
  | 1.6 | 2 (22, 28) | 0 | 15 |
  | 0.62 | 7 (5, 7, 8, 15, 21, 22, 23) | 0 | 10 |
  | 2.4 | 0 | 0 | 17 |

* `sheets/v2_sun_hero.jpg` shows 22 and 28 before and after. Both sit in open sky beside the curl.
* Curated 03 (monumental 7, 1600×2400) moved to a gap of 0.504 r. It meets the rule but reads tight.

**Aspect check** (`water=v2`, the 30-seed robustness parameters):
* Monumental at 0.62 and 2.4, turbulent at 0.62, plus 1.6 for both.
* Numeric check over 947 waves: no exceptions, no non-finite ops, no invalid bodies, no unresolved
  trough retries, no chart folds (with join smoothing), no sun within 1.5 r of the hero.
* Visual inspection of the sheets: no new failure.
* Pre-existing and unchanged from v1: a mist band can cross the sun (monumental 7, 10). Heroes fill
  most of a portrait frame.
* Sheets: `experiments/chart/robustness/seeds_{monumental,turbulent}_carved_v2_portrait.jpg` and
  `seeds_monumental_carved_v2_ultrawide.jpg` (`tools/robustness.py --aspect`, new).

**Promotion.**
* `compose.DEFAULT_WATER = "v2"`. `resolve` expands the preset first, then applies explicit
  parameters, and records `water` in the resolved parameters, so saved JSON reproduces under later
  defaults.
* The flag tests run on a `water=v1` base. A new `tests/fixtures/v2_digests.json` (generator
  `tests/make_fixtures.py`) pins the new default for 8 cases across all four intentions. The
  `main_digests.json` (`water=v1`) check is unchanged.
* Tests: `python -m pytest -q tests`: 95 passed. `prototypes/stability_check.py`: 0 differing
  pixels.
* Gallery regenerated with `water=v2`: `docs/img/curated` (with params JSON), `proofs`, `contact`,
  and the `hires` previews and `timing.md`. Params JSON was added next to proofs, contact sheets and
  hires previews.
* The previous curated set is preserved as `docs/img/curated_v1/` (since 2026-12-11 the git tag
  `gallery-v1`; README, Earlier galleries). `sweeps/`, `assessment/`,
  `crops/`, `foam/` and `approaches/` are historical evidence and were not regenerated; they show
  v1.
* Hires timing: monumental 7680×4800 0.8 s geometry, 23.6 s raster. The full table is in
  `docs/img/hires/timing.md`.

**Judgement.**
* Monumental and turbulent curated prints read as heavier, more coherent water.
* Ornamental 5 and 4 change only in their breakers.
* The cost is about +50% build time in monumental, which is unoptimized.
* Not done: a water-model control in the studio UI. Use parameter JSON or the CLI for `water=v1`.

## 13. v2-fixes: foam slits, lip landing in portrait, exposed foot (2026-12-04)

Branch `v2-fixes`, base `abd0da9`. Three defects seen in curated 03
(monumental 7, 1600×2400, A = 0.667), each fixed by a setting that is now part
of `water=v2`. `water=v1` is unchanged (still digest-equal to `436a4cf`).

### Mechanisms found

**Slits in the cap.** The diamond slits are enclosed holes in the union of a
carved foam mass (`carve._settle_holes`). A hole was kept, with an ink lining,
whenever it was thicker than 2.5 rim widths. Gaps closed off between
neighbouring hooks pass that test and show the sky through as eyes and
diamonds; in curated 03 they measure 2.8–3.9 rim. They are not cap windows
(`cap_windows=0` removes the blue `fs.holes`, a different list). Over 30
monumental seeds the hero alone had 143 (portrait) and 184 (landscape) kept
holes; the real negative spaces under arching claws are ≥ 8 rim, the slits
< 8.

**Lip landing in portrait.** The sea-plane rule holds: the tip of curated 03
ends 0.23 wave units above the sea at the hero's depth (the rule asks 0.15).
But it measures in wave units above the hero's own waterline. In portrait the
hero is smaller (S capped at 0.95·A ≈ 0.59–0.63, against 0.61–0.78 in
landscape) and the horizon higher (0.30–0.42 against 0.22–0.34), so the tip
ends deep in the visible sea field: median 0.6 of the way from the waterline
to the horizon in portrait (all 30 below the horizon), 1.0 in landscape. The
hero's waterline under the lip is hidden by the echo wave and the near rows,
so the claws read as resting on the rows behind (in curated 03, on a distant
breaker's crest at the same screen height).

**Exposed foot.** The hero's body is cut by the top edge of the sea rows
drawn in front of it (including the row at the hero's plan depth 0.25, drawn
just after it). Where no foreground wave covers that edge it is a flat cut
under the face: the squared-off stump. The higher portrait horizon spreads the
near rows, so the cut sits higher (≈ 0.08 canvas in curated 03, ≈ 0.02–0.03 in
landscape).

### Changes (`ukiyo/carve.py`, `foam.py`, `compose.py`, `wave.py`)

| setting | default | v2 | effect |
|---|---|---|---|
| `hole_min` | 2.5 | 8 | an enclosed foam space stays open only if ≥ hole_min rim widths thick; smaller ones are filled (cut lines remain) |
| `tip_view` | 0 | 0.8 | main hero only: tip ≥ waterline + f·(horizon − waterline) on screen, as a local `min_tip` (capped at 0.65), folded into the existing solver target and retry; no random draws |
| `foot_cover` | 0 | 1 | non-solo monumental seeds: after the foreground waves, if the hero's foot (from where the face meets the sea, 0.9 wave units back) still ends on a sea row over > 0.05 canvas, add the solo swell (own keyed stream `mon/solo`) over it, layered behind the foreground waves; position (±0.30 in 0.02 steps) and scale (×1, 1.2, 1.4) are searched on copies of the stream |

Stream isolation (tested in `tests/test_v2fixes.py`): `hole_min` changes only
foam ops; `tip_view` changes only the hero, its riders and the echo wave's
position (the echo sits at the hero's face); `foot_cover` only adds ops, and
seeds that do not need it are unchanged.

### Counts: 30 monumental robustness seeds, portrait 0.625 and landscape 1.6

Proxies are computed on the scene; "visual" means my inspection of the
900 px tiles or bottom-strip sheets. Before = v2 at `abd0da9`.

| problem | measure | portrait before → after | landscape before → after |
|---|---|---|---|
| slits | seeds with an enclosed foam hole < 8 rim (any wave) | 30 (152 holes) → 2 (2 holes) | 30 (200 holes) → 1 (1 hole) |
| lip | hero tip below 0.8 of waterline→horizon | 26 → 0 | 2 → 0 |
| foot | proxy: foot on a sea row > 0.05 canvas | 29 → 3 | 29 → 6 |
| foot | visual stump (strips) | ≈ 25 → 0 | not judged (cut at the frame bottom) |

- The remaining holes are in the echo wave (6.1–6.3 rim on the canvas: they
  pass the 8-rim test in the wave's own frame but render thinner).
- The remaining foot flags are all solo seeds. They keep their round-3 solo
  swell, and `foot_cover` does not run on them. Seen in the tiles, the flagged
  part is the long back sloping into the rows, not a face stump.
- Foot swells were added on 26/30 portrait and 23/30 landscape seeds. No hero
  failed (`fail` is None in all 60 cases).

Tiles, sheets and strips: `experiments/v2fix/{before,after}/`. The count
script is `experiments/v2fix/tools/counts.py`, with results in
`experiments/v2fix/counts_{before,after}.json`.

### Curated 03 (native crops)

`experiments/v2fix/c03_before_{slits,lip,foot}.png` and
`c03_final_{slits,lip,foot}.png`:

- **Cap:** the slits are gone.
- **Lip:** the blue tip now ends at the horizon line and the claws end in
  open water, clear of the distant breaker.
- **Foot:** covered by a low swell (×1.2) between the hero and the echo wave.

### Trade-offs and open points

- In portrait the foam claws still hang 0.05–0.1 canvas below the tip, over
  the rows. The bridge reading is gone in my judgement, but the claws are
  still below the horizon.
- `tip_view` shortens the hanging part of the lip in portrait: the lip is less
  plunging and the hollow more open. f = 1.0 was tried and gives a stubby lip;
  0.8 was kept.
- `hole_min=8` also fills gaps between claw fingers that let the water show
  through (turbulent curated 07). That crest reads as a heavier mass held
  together by cut lines.
- One separate eye-like mark remains in curated 03's claws. It is a small
  foam fragment blob (an ink ring) lying over the foam mass. It comes from a
  different mechanism and is not fixed.
- Build cost (Darwin arm64, Python 3.12, scene build only): portrait 0.51 →
  0.69 s per seed, landscape 0.71 → 0.85 s, mostly from the foot search.

### Regenerated

Only the curated images whose pixels changed: 01–05 (monumental), 06 and 07
(turbulent), 10 and 12 (ornamental), with their params JSON. The other seven
are pixel-identical and untouched. Proofs, contact sheets and hires previews
were not regenerated; they still show v2 as of 2026-12-03.

Compatibility: a 2026-12-03 v2 parameter file reproduces exactly with
`hole_min=2.5 tip_view=0 foot_cover=0`. This was checked pixel-for-pixel on
curated 03. The v2 fixture `tests/fixtures/v2_digests.json` was regenerated
at 28c7210.

### Adjustment: hole threshold relative to the wave (2026-12-04, after review)

`hole_min=8` counted line widths, a fixed size on the canvas. Small turbulent
breakers have finger gaps of only 2.6–5 line widths, so it filled them: the
curated 07 crest became a solid lump. The threshold is now relative to the
wave's own size. An enclosed space stays open if it is thicker than
max(`hole_min` × rim, `hole_rel` × the wave's lip thickness `thick`); both are
in wave-local units, and `hole_min` (2.5) stays as the line-width floor. In
v2, `hole_rel=0.05` replaces `hole_min=8`.

**Choice of 0.05.** Measured against lip thickness, curated 03's remaining
hero slits are at 0.033 and 0.047, and turbulent 07's crest gaps at
0.058–0.145. The margin is narrow (0.047 against 0.058).

**Effect.** Thin holes are those under 8 line widths; hero holes are counted
inside the frame only.

| case | no fill | `hole_min=8` | `hole_rel=0.05` |
|---|---|---|---|
| monumental hero, portrait (seeds / holes) | 28 / 83 | 0 / 0 | 16 / 19 |
| monumental hero, landscape (seeds / holes) | 30 / 135 | 0 / 0 | 13 / 18 |
| turbulent, any wave, portrait (holes) | 151 | 1 | 134 |
| turbulent, any wave, landscape (holes) | 212 | 1 | 202 |

- Curated 03 is unchanged; its slits stay filled.
- Curated 07 is pixel-identical to its pre-v2-fixes render, and the finger
  gaps are back.
- The reopened hero holes are mostly gaps between fingers or medium spaces
  under arching claws (curated 01, 02, 04).
- Borderline: a small slit between claw fingers in curated 05, and a narrow
  eye-like opening at the lip in ornamental curated 12.

**Evidence** (`experiments/v2fix2/`):
- `c03_slits_cmp.png` and `c07_crest_cmp.png` (07 before v2-fixes, with
  `hole_min=8`, and with `hole_rel`)
- `seeds_turbulent_carved_v2fixes_{holemin8,holerel}.jpg`
- `reopened_hero_holes.png` and `curated_changes.png`

**Regenerated.** Curated 01, 02, 04, 05, 06, 07 and 12 changed. 03, 08–11 and
13–16 are pixel-identical and untouched.

**Compatibility.** A 2026-12-03 v2 file reproduces with
`hole_rel=0 tip_view=0 foot_cover=0`. Images made with the accepted v2-fixes
commits (28c7210, e237b2c) reproduce with `hole_min=8 hole_rel=0`.

## 14. `lip_join`: rounding the joint between the lip underside and the hollow (2026-12-04)

Branch `lip-join`, base `2dee026`. Approved and added to `water=v2` (see
"Promotion" at the end of this section).

**Where the corner came from.** `Wave._build` joins the lip underside (the
lip offset by its thickness) to the cavity arc. The join itself is
tangent-continuous, but it was then "relaxed" by 60 Laplacian passes over a
window of ±45 samples with *pinned endpoints*. The passes pull the inside of
the window toward the chord, which leaves a hard corner at each end of the
window. Curated 05 (monumental 9, square) has 78° at `jn - 46`. A second
source lies just before the window: where lip thickness × curvature nears
its 0.7 cap, the offset underside bends very tightly (≈80° over 6 samples;
landscape seeds 3, 9 and 29, for example).

**Fix** (`Wave._round_join`). With `lip_join=1` the relaxation is replaced
by a blend toward a Gaussian-smoothed copy of the inner curve:
- σ = 0.3 × the lip's nominal thickness `thick`, never more than a third of
  the window.
- The blend weight is 1 near the joint and falls to 0 with zero slope at
  1.2 × `thick` on either side; the window is capped at half the underside,
  so it never reaches the tip.
- Main hero only, and not in the `_unpeek` replay.
- The outer curve, lip skeleton, tip and every other wave are unchanged.
  There are no random draws, and the ops of every other element were checked
  identical on 30 seeds × 2 aspects.

A first version scaled by the thickness at the joint itself. That value is
often clipped by the local curvature (0.15 against a nominal 0.26–0.34), so
the rounding was too small for the bend on landscape seeds 9 and 18. On
short undersides an unbounded σ produced ripples on the face side.

**Joint turning angle.** This is the largest per-vertex exterior angle from
70 samples before the join to 30 past the end of the cavity arc; a smooth
cavity arc turns about 2–3° per vertex at this sampling. The test threshold
is 6°.

| | landscape max / median | portrait max / median |
|---|---|---|
| main | 54.6° / 20.5° | 75.8° / 8.3° |
| `lip_join=1` | 4.3° / 2.7° | 3.9° / 2.7° |

**Chart.** The chart's smoothing (`chart_join=0.04`) backs off where it would
fold.
- Over 30 seeds, the waves that keep the full amount:
  - heroes: 23/30 → 30/30 in landscape, 25/30 → 30/30 in portrait;
  - all breakers: 140/167 → 147/167 in landscape, 96/111 → 101/111 in
    portrait;
  - no folds in either case.
- Hero iso-v turning (max over a 0.04 window of u, from the crest to the
  tip, mean over seeds; landscape):

  | | v = 0.85 | v = 0.97 |
  |---|---|---|
  | main, `chart_join` 0 | 84.3° | 92.0° |
  | main, `chart_join` 0.04 | 72.4° | 88.0° |
  | `lip_join`, `chart_join` 0 | 51.5° | 54.0° |
  | `lip_join`, `chart_join` 0.04 | 47.2° | 52.9° |

- With the corner gone, `chart_join` is marginal on heroes, but harmless. It
  is kept, since it still helps the other breakers.
- The innermost band no longer traces a notch (see the crops).

**Cost.** Build time is unchanged: 0.86 s per landscape seed and 0.70 s per
portrait seed (Darwin arm64, Python 3.12).

**Evidence** (`experiments/lipjoin/`):
- `joint_crops.png`: native crops of curated 05, monumental 12 portrait and
  monumental 5 landscape;
- `seeds_monumental_carved_a{1.6,0.62}_lipjoin{0,1}.jpg`;
- `angles_{before,after}.json` and the scripts in `tools/`.

**Side finding: corrected, there was no mismatch.** The first version of
this section said the iso engraving and the bands were laid out on different
charts, because `_band_v` called `wv.chart()` with `join=0`. That was wrong.
- Every engraving placer (`_chart_place`, `_chart_place_inner`) maps its
  strokes with the chart built with `chart_join`, the same chart the bands
  use.
- `_band_v` only read the chart's `u` from its default chart, and `u` depends
  on the outer curve alone. Verified: `u` is identical for `join` 0 and 0.04,
  and scene digests are identical when the lookup uses the band chart.
- So no engraving setting was added, and a before/after crop would be
  identical.
- The one real effect was that the stray call replaced the cached band chart
  and forced a rebuild. `chart_bands` now stores the layout's `u`
  (`wv._bandU`) and `_band_v` reads it. Output is byte-identical (the
  pre-lip-join v2 fixture still matches).

### Promotion (2026-12-04)

`lip_join=1` is now in `water=v2`. It changes the hero of every monumental v2
seed and nothing else.
- **Reproducing older v2 files exactly:** add `lip_join=0`. A v2 file from
  before v2-fixes needs `hole_rel=0 tip_view=0 foot_cover=0 lip_join=0`.
- **Tests:** `tests/fixtures/v2_pre_lipjoin_digests.json` (copied from the v2
  fixture at 79afce2) pins v2 + `lip_join=0`, and the v2 fixture was
  regenerated.
- **Curated images:** only those whose pixels changed were regenerated; see
  the commit message for the list.

## 15. Polish round: `hole_round` (2026-12-12, branch `polish`) — rejected

One of four polish fixes, off by default; see TURBULENT.md §18 for the
round's overall checks.

**Decision (review, 2026-12-12): rejected; the code is removed** (it was in
`0fb8cc3`: `carve._round_hole`, with the `hole_round` setting). The
rounded holes read even more like windows. The problem is the full ink
rim around each reopened hole, not its corners. The record below is kept
as evidence.

**Known issue, deferred (2026-12-13).** Reopened holes keep their full ink
rim, which can make them read as windows. No change for now. The fix, when
taken up: ink only the lower edge of a reopened hole, or fill these holes.

The deferral assumed the issue was rare under `layout=auto` and absent from
the current gallery, since the reported cases (monumental 2 and 6,
portrait) need `layout=classic`. Checked at the cleanup:
- **It is in the gallery.** Curated 01 (monumental s5) has a fully
  ink-rimmed, angular window in the hero's cap, and curated 05 (s9) a
  similar rimmed hole between the lobes
  (`experiments/cleanup/curated_holes_01_05.png`).
- **The others read as gaps.** The holes in 02 and 04 read as gaps
  between fingers, and 17's lies under the sea
  (`experiments/cleanup/curated_holes.png`).

That meets the stated trigger for fixing it, so it is raised for a
decision; the cleanup itself changes nothing.

- **Problem.** Some foam holes reopened by `hole_rel=0.05` (§13
  adjustment) are straight-edged polygons with sharp corners. Their
  edges are where finger outlines cross. The named cases are monumental
  2 and 6, portrait, shown at 0.625 in
  `experiments/v2fix2/reopened_hero_holes.png`.
- **Those cases now need `layout=classic`.** Under today's
  `layout=auto`, both seeds pick another layout at 0.625 and have no
  in-frame hero window. With `layout=classic` the windows are still
  there. s2 at 2/3 (default layout) has a similar window.
- **Change (`hole_round=1`).** `carve._round_hole` applies a
  morphological open to each kept hole: inset, then outset by
  `HOLE_ROUND` (0.35) × the hole's thickness (2·area/perimeter). Convex
  corners round, and the result lies inside the original hole, so the
  foam grows into the corners. The ink lining follows the rounded hole.
  If the open would split the hole, erase it or leave under 30% of its
  area, the hole is kept unchanged, so hole counts cannot change. No
  draws.
- **Hole counts** (`experiments/polish/holecount.py`,
  `fix4/hole_counts.txt`).
  - Monumental and turbulent seeds 1–30 at 1.6 and 0.625: foam holes are
    identical in all 120 cases (monumental 87/87 and 74/74, turbulent
    144/144 and 115/115, off/on).
  - The `test_v2fixes.py` hole test cases: identical holes and
    `thin_holes` counts.
  - `thin_holes` (thickness < 8 rim, a test helper) is lower on 4
    monumental 0.625 seeds (7, 9, 15, 24). Rounding cuts the perimeter
    more than the area, so a hole's measured thickness rises past 8 rim.
    No test uses those seeds.
- **Images** (inspected): `experiments/polish/fix4/holes_before_after.png`
  has native crops at 2x of s2 and s6 at 0.625 (classic, 1500×2400) and s2
  at 2/3 (1600×2400).
  - The corners are rounded.
  - The windows on s2 and s6 at 0.625 become rounded slots that sit a
    little inside the pale band instead of along it.
  - **Judgement:** they read as soft gaps rather than cut polygons. Their
    smooth, closed shape is closer to a pill, so whether any reads as
    eye-like is for review.

```bash
python experiments/polish/holecrops.py holes_before_after.png
python experiments/polish/holecount.py
python -m ukiyo.cli --comp monumental --seed 2 -W 1500 -H 2400 --set layout=classic --set hole_round=1 -o proof.png
```

## 16. `hole_edge`: reopened holes inked along their lower edge only (2026-12-13, branch `hole-rim`)

- **Problem.** §15: a reopened foam hole (kept by `hole_rel`) is lined
  with a closed ink rim. It reads as a window, as in curated 01 (s5) and
  05 (s9).
- **Rule (`hole_edge=1`).** `carve._lower_edge_ink` replaces the closed
  lining.
  - All ink inside a kept hole is removed.
  - A band is added inside the hole along its lower edge only, meaning the
    side facing the viewer (local y is up). The lower edge is the arc of
    the outline between its leftmost and rightmost points with the lower
    mean height.
  - The band is 0.8 rim at its widest (the old lining's width) and tapers
    to nothing at both ends (`sin^0.8`), like the whitecap edges.
  - The holes are not filled or reshaped: the foam rings are identical.
    Only foam ink (`foamkey`) ops change, and there are no draws.
- **Images** (inspected): `experiments/holerim/c01_c05_before_after.png`
  (native crops at 3x) and `c01_c05_context_1x.png` (1x, in context).
  - Curated 01: with no ink on its upper and left sides, the hole reads as
    sky seen under the arching claw. Its lower-right edge keeps the
    straight run and corner (the hole isn't reshaped), now as a single
    tapered line.
  - Curated 05: a pale gap under the claw with a soft line below it.
  - **Judgement:** both read as gaps under the foam, not windows or eyes.
    The dark slots near 05's hole are separate foam ink shapes and are
    unchanged.
- **Counts** (`experiments/holerim/rimcount.py`, `rim_counts.txt`).
  Monumental seeds 1–30, `layout=auto`, every foam hole with its centre
  in frame (any wave, visible or not). A rim counts as closed when ink
  lies just inside at least 90% of the outline.

  | aspect | holes | closed rims before | closed rims after | lower-edge ink after | no ink after |
  |---|---|---|---|---|---|
  | 1.6 | 66 | 63 (26 seeds) | 0 | 62 | 4 |
  | 0.625 | 44 | 41 (24 seeds) | 0 | 41 | 3 |

  "No ink" holes are tiny holes whose tapered band is too thin to sample
  (at 1.6: 2 before, 4 after).
- **Hole counts.** Unchanged: holes and `thin_holes` are equal in every
  `tests/test_v2fixes.py` case with the setting on.
- **Tests.** `tests/test_holerim.py`.

### 16.1 Promotion (2026-12-13)

- **Decision.** Curated 01 and 05 read as gaps under the foam (above), so
  `hole_edge=1` is promoted into `water=v2`.
- **Scope.** Monumental, turbulent and ornamental v2 seeds with a reopened
  foam hole change. For ornamental, 12 of seeds 1–30 change at 1.6 and 9
  at 0.625 (`experiments/holerim/othercomps.txt`). Atmospheric is
  unaffected.
- **Reproduce** earlier v2 with `--set hole_edge=0`. The previous gallery
  is tagged `gallery-pre-holerim` (`66586c0`).
- **Fixture and tests.**
  - `v2_digests.json` is regenerated: monumental 1, 5, 12 and 22 and
    turbulent 3 and 8 change; ornamental 3 and atmospheric 1 are identical.
  - The tests that rebuild older states (`test_lip_join`, `test_layouts`,
    `test_sea`, `test_slab`, `test_storm`, `test_polish`) now pass
    `hole_edge=0`.

## 17. Ornamental scrolls · F7 resolved in the default model (2026-12-22)

The [review and promotion](ORNAMENTAL.md#promotion) supersede F7 for
`water=v2`. The field carries the whole print. An open turn can lift its
own bands into a crest with two pale lines. The field keeps its strings
of dots and loses the small inked claws. A curvature guard leaves
portrait 25 alone. Seeds 1–30 give 10 folds at 0.625 and 3 at 1.6.

[Curated 09–12](img/ornamental/promotion/curated.jpg) keep their seeds.
The long lower bands in 10 are the weak point. None of the four frames
takes a fold. [Seed 14](img/ornamental/promotion/candidate.jpg) would
show one on gold at 16:10. The six baseline strip intersections are still
open under [W09](BACKLOG.md#w09--self-intersections-in-sampled-ornamental-bands-baseline-bug-open--2026-12-22).

The annotated tag `gallery-pre-ornament` holds the preceding gallery and
generator at `274d321`. Use `--set ornament=v1` to replay that gallery.
`water=v1` retains its earlier defaults. Only the ornamental entry in the
current v2 digest fixture changed. The historical tests pin `ornament=v1`.
