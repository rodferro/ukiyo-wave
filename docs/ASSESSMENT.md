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
| sweeps (14 controls) | `python tools/gallery.py sweeps` | `docs/img/sweeps/` |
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
