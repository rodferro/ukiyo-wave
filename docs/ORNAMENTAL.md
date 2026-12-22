# Ornamental water · F7

**[Promoted into `water=v2`](#promotion) · 22 December 2026**

[Phase 2 review](#6-phase-2--open-scrolls) · [Nose guard](img/ornamental/promotion/s25.jpg) · [Curated before and after](img/ornamental/promotion/curated.jpg)

**Phase 1 · Approved design · `a5578da`**

Branch `ornamental` from `main` at `274d321`. Sections 1–5 record the original generator and the design for the opt-in trial. Use `gallery-pre-ornament` for the original contact sheets and gallery, or `--set ornament=v1` on current code.

**Recommendation — let the largest open scroll break.** Follow one blue band from the foot of the picture up a broad shoulder, around a blunt fold and back into the spiral. A sliver of paper inside the turn and two short pale lines should be enough to read the crest. Where the field already carries the picture, leave it alone.

## 1. How often the foreground wave appears

I built seeds 1–30 twice, changing only aspect. Both sets use defaults, automatic palette, `water=v2`, `carved`, `scale=0.7` and no `safe_area`. I counted calls to `compose.breaker`, checked each against a single in-frame gradient body at depth zero and inspected both finished sheets. Body coverage is the polygon area inside the frame divided by frame area, excluding foam and spray. Medians are over hits only.

| Finished sheet | Breakers | Seeds | Median body coverage |
|---|---:|---|---:|
| [Landscape · 1.6 · 768 × 480](img/ornamental/f7-landscape.jpg) | **14/30 (46.7%)** | 4, 5, 6, 7, 11, 12, 13, 14, 15, 16, 20, 27, 28, 29 | 7.5% |
| [Portrait · 0.625 · 480 × 768](img/ornamental/f7-portrait.jpg) | **12/30 (40%)** | 4, 5, 8, 11, 14, 15, 17, 19, 23, 24, 26, 30 | 13.9% |

**The preview's 4, 5, 8 and 11 match portrait exactly.** The 1.6 contact sheet at `gallery-pre-ornament` agrees with the six landscape hits in the first twelve. Only 4, 5, 11, 14 and 15 break at both ratios. The [older robustness sheet](img/assessment/seeds_ornamental_carved.jpg) varies controls after seed 15, including `scale=0.3` on 20. The [new measurements](img/ornamental/f7.csv) hold controls fixed.

### Two different sources of white marks

1. [`compose.ornamental`](../ukiyo/compose.py#L1498) finishes the marbled field first. It inks the free surface, calls the older [`foam.claw`](../ukiyo/foam.py#L59) at curved, elevated sites, then strings jittered dots along some of the first five interior lines. All 60 fields emitted foam ink. Both these dots and the foreground droplets carry the `spray` tag, so counting that tag would misidentify the breaker.
2. **Zero or one foreground wave.** The final test is `scale > 0.35` and a draw below 0.5 from `orn/layout`. The draw follows the vortex plan. At default density, landscape has four surface vortices and portrait two, so the stream reaches the test at different positions. The 50% chance applies to eligible scenes. On landscape 5 the wave disappears at 0.35 and returns at 0.351.
3. [`compose.breaker`](../ukiyo/compose.py#L212) uses `orn/breaker` and [`sample_breaker`](../ukiyo/wave.py#L661) for a separate spine and lip. The crest sits near one quarter or three quarters of the width, with base −0.08 and height scale 0.42 by default. [`emit_wave`](../ukiyo/waveart.py#L301-L353) uses the same palette, but `flat_body=True` gives a mostly deep gradient and skips both pigment-band paths. Chart engraving can still run. **Every hit had zero foreground band fills and two body key lines**, along the top and inside the hollow. [Lip and impact foam](../ukiyo/waveart.py#L512-L529) use the shared [carved model](FOAM.md#part-ii-the-carved-model). Droplet chains and [spray along the throw](../ukiyo/foam.py#L788-L793) cross the field's lines.

### What the marks cover

The first two figures pair native flat crops. Each right panel stops the **same scene** just before its gradient body. That isolates the foreground without changing scale, foam, seed or framing.

![Seed 5. Spray cuts across the rising lines, the cap has hooked tips and the dark back stops the field. The same bands run uninterrupted at right.](img/ornamental/f7-s05.png)

**5 · Gold ground.** The diagonal bands seen through the hollow end against the back. The few strokes inside the arch follow a different curve. Removing the foreground restores the sweep, but leaves a long, almost ruled lower right.

![Seed 26. The inked lip cuts across the teal water. Removing the foreground reveals a small spiral at lower right.](img/ornamental/f7-s26.png)

**26 · Pale ground.** The lower curl already answers the large roll above. The blue body covers its centre. In **7 of 26** breaker scenes the body covers a deep vortex centre (landscape 13, 27, 29 and portrait 8, 14, 26, 30). This point-in-polygon check uses the same anchor as `safe_area`. Parts of the curl can remain visible.

![Curated 09 detail. Dots lie along the flow, teal bands turn into the spiral, and small outlined claws still sit on the surface.](img/ornamental/f7-s03.jpg)

**3 · Field alone.** The teal band narrows as it turns, with a clean paper channel inside. The dot chain reinforces that turn. The small pointed tufts come from the field itself, even here. Dropping the last wave alone would leave them in place.

## 2. Which shape should carry the picture?

The references here are the original plates in the left column of the [gallery pairs](img/ornamental/promotion/curated.jpg).

| Option | What the prints suggest | Cost to the picture |
|---|---|---|
| Remove the foreground entirely | 09 · s3 balances a descending series of curls with a deep turn. 11 · s10 holds a square with two unequal rolls and open gold. Use this as the control. | In 5 the quieter base loses its strongest diagonal counterweight. |
| Keep the current breaker rare | 10 · s5 gains a forceful dark corner. In 12 · s4 the white cap draws the eye away from the diminishing scrolls even across a very wide print. | Rarity reduces the count. Every surviving example still interrupts the lines, especially in portrait. Keep this treatment available in v1. |
| **Make the largest surface spiral the breaker** | The upper roll of portrait 26 already reaches over a pocket of paper. Landscape 1 shows how a broad shoulder can lead into a tighter turn. The low bands can run through both. | Forcing a large round centre onto every seed would make a new repeating pattern. Leave thin, crowded or already balanced cases quiet. |

The test is whether the fold reads at thumbnail size **before** foam. In the project's [Kōrin comparison](img/assessment/reference_comparison.jpg) the broad ends grow out of the same strokes as the water. That continuity is the useful cue from [ASSESSMENT §3.1](ASSESSMENT.md), especially where a spiral could turn into a detached ornament.

## 3. Proposed construction for `ornament=v2`

**Reuse the field.** [Approach C](REPORT.md#23-approach-c-vortex-advected-material-lines) already has a preferred surface vortex, `big`, with 1.45× circulation and 1.4× core radius. [`marbling.marble`](../ukiyo/marbling.py) carries stacked lines through vortices and shear in 110 midpoint steps here, inserting points as they stretch. At defaults there are 31 lines. The first bounds the deep fill. Alternating pairs enclose mid-blue or mixed bands. The interior ribbons follow those same paths. Keep that single pass.

### What would change

Keep selection and mark placement in `compose.ornamental`. Any new deformation belongs in `marbling.py`.

1. **Find the roll.** After placement and advection, follow the free surface around each surface centre. Compare the spans of continuous outer turns that have an open paper channel and room for at least two interior bands to follow. Prefer the widest readable turn, using `big` to break ties. Its boost alone cannot guarantee visible size. Protect the deep whorls as secondary turns.
2. **Shape the shoulder.** Keep an existing broad fold. If a turn needs emphasis, lift its incoming flank and lean it a little along the flow while the nose stays round. Apply one smooth displacement to **every** material line in that neighbourhood before filling or stroking. Fade to zero at the core, neighbouring centres and outer boundary. A long rise, a short blunt return and a gap of gold or ivory give the scroll direction. Back off the displacement if it pinches the gap, crosses a neighbour or cuts the frame. With no room, keep the plain field. No extra body polygon or second vortex pass.
3. **Use the chart principle.** [Chart bands](../ukiyo/waveart.py#L129) put pigment and fine marks in a shared coordinate system. Here material-line identity gives depth and arc length along the line gives position. Adaptive curves have different sample counts, so equal vertex indices on two lines need not correspond. Follow each path directly. Reusing `Wave.chart()` would require a separate lip and face.
4. **Let the crest stay flat.** Pick out two short, unequal arcs on neighbouring lines in the palette's `foam` white or the gold ground's `paper`, stopping before the tight core. Use the field's ribbon widths and `line_weight`. Keep its single continuous surface key. Omit the additional rim, carved cap, impact, claws and airborne spray. Replace the field's small claws too. Compare lines alone first. For a second proof replace jittered dots with five equal circles at fixed arc-length intervals on a roomy inside line. Omit the group where it would bunch. Let `foam` govern length and `dots` govern groups, independently of geometry.

### Compatibility, placement and cost

- **Switch.** Missing or explicit `ornament=v1` must replay this baseline, including both sources of foam. `ornament=v2` would be opt-in, independent of `water`. Record the choice in ornamental recipes. Keep monumental, turbulent and atmospheric byte-identical with either setting, including their saved defaults. Leave shared wave, foam, palette and finish code alone.
- **Streams.** Preserve the existing layout, palette, cloud and line draws. Give any new choices separate [keyed streams](../ukiyo/rng.py) under `orn/v2` for shoulder, crest lines and dots, keyed by original surface slot and material layer. A moved slot keeps its identity. No draws during fitting, refinement or fallback. In particular, retiring the old claws must never shift dot placement through the shared v1 `orn/foam` stream.
- **Safe area.** Keep [`_safe_orn`](../ukiyo/compose.py#L1360) before advection. Fit **every** centre at 1.5 core radii against `avoid` and `inside`. Retain its movement limits, fixed manual horizon, least-intrusion fallback, warning and `safe_area_report`. Anchor the fold to the fitted roll. A clear centre does not guarantee a clear outer arc ([COMPOSITION §12](COMPOSITION.md)). Leave the centre fixed and soften the fold if the accent would sit under the clock.
- **Aspect.** At 0.625 preserve the raised automatic surface (+0.08 below aspect 0.95) and one open bay between two rolls. At 1.6 or 21:9 give one roll room among the smaller ones. Limit the shoulder by actual neighbour and edge distances in canvas units, independent of pixel size. Compare the four framings of seed 4 at that revision with the [promoted sheet](img/contact/aspects_ornamental.jpg).

| Median milliseconds | Build | Within build, marbling | Within build, breaker on hits | Flat raster | Finished raster |
|---|---:|---:|---:|---:|---:|
| Landscape | 943 | 891 | 86 | 38 | 247 |
| Portrait | 483 | 417 | 87 | 25 | 214 |

One warm-up, one timed build per case, same sheet sizes and machine. Apple M5, macOS 27.2.1 arm64, Python 3.12.16, NumPy 2.5.5, Shapely 2.2.0, Pycairo 1.29.2 and Cairo 1.18.6. **Estimate only.** One field pass plus local line work should stay near current build times. On hits the removed call frees about 0.09 s. On misses all new checks are overhead. Repeated full advection would dominate that budget.

## 4. Other visible priorities, in order

1. **Spiral spacing.** Portrait 12 and 21 crowd two cores into one pocket. Portrait 18 strands a fine thread opposite a heavy coil. Keep enough band width in the neck for the smaller roll to belong.
2. **Repetition.** Landscape 8 and 18 march across the same narrow strip. The long lower runs in 19 barely change direction. Preserve the uneven scale and low answering turn of 09.
3. **Gold clouds.** Two strips merge just above the crest in landscape 11. In 23 the top pair nearly touch. The quieter gap above the two rolls in curated 11 works better.
4. **Pale paper.** In portrait 3 and 20 the mist almost disappears at sheet size. The ivory openings and teal silhouettes still read clearly. Keep that restraint and check the white accents against paper at print size.

## 5. Evidence and checks

The 60 scenes had finite drawing coordinates and all 26 breaker bodies were valid. Shapely found **6 self-intersecting field strips out of 900** raw alternating fill polygons, one each on landscape 2, 26, 27 and portrait 21, two on portrait 12. The 60 base polygons passed. The reported intersections lie inside the frame. I could not distinguish all of them by eye. These are baseline geometry findings, separate from F7. As [W08](BACKLOG.md#w08--ornamental-water-in-its-own-idiom-p2-medium-ur) warns, a smooth continuous flow alone cannot certify the sampled bands.

I compared silhouette, foam, flat and finished layers on 5 and 26. Saved-parameter rebuilds matched scene digests and both flat and finished pixels on landscape 2, 3, 5, 26, 27 and portrait 8, 12, 21, 26. The CLI matched both larger flat sources. Seven relevant tests passed.

These commands reproduce the sheet tiles and crop sources in a fresh directory. Run from the repository root at `274d321` with the project environment active.

```bash
out=$(mktemp -d)
for size in 768x480 480x768; do
  for seed in {1..30}; do
    python -m ukiyo.cli --comp ornamental --seed "$seed" -W "${size%x*}" -H "${size#*x}" \
      -o "$out/${size}_$seed.png" --save-params "$out/${size}_$seed.json"
  done
done
python -m ukiyo.cli --comp ornamental --seed 5  -W 1536 -H 960  --mode flat -o "$out/s05.png"
python -m ukiyo.cli --comp ornamental --seed 26 -W 960  -H 1536 --mode flat -o "$out/s26.png"
python -m pytest -q tests/test_wallpaper.py tests/test_chart.py tests/test_polish.py -k 'ornamental or report_and_clearance'
```

The sheet labels and numbered callouts are documentation overlays. Crop windows in top-left pixels `(x, y, width, height)` are 5 `(650,538,820,422)`, 26 `(140,950,820,586)` and 09 `(0,300,1658,620)`. For the right panels, rasterise only the operations preceding the first `grad` tagged `body`. Local proofs, resolved JSON and one-off diagnostics are in `experiments/ornamental/f7/` (ignored).

**Phase 2 plan.** Compare v1, the field alone and the proposed scroll on these same seeds, plus the square and wide curated frames. Inspect flat silhouettes first, then foam, finished prints and native crops. Check for new crossings, repeatable pixels, same-ratio exports, mark isolation, ample and impossible safe areas, recipe round trips, timings and byte equality outside ornamental. Run the varied 120-case protocol before any promotion. This phase measures today's defaults only.

### Original questions · answered in §6

1. Should v2 stop at the field alone, keep a rare separate breaker, or **let the largest open scroll break**?
2. Should the fold be **conditional on an open turn with room for the bands**, or should every composition have a dominant crest?
3. Should v2 **retire the small field claws everywhere**, or only on the leading scroll?
4. For the first crest proof, do you prefer **two pale lines alone** or lines plus a fixed five-dot group?

## 6. Phase 2 · Open scrolls

**22 December 2026 · Reviewed opt-in proof on `ornamental` · Before the nose guard.** The agreed test was to let the widest open roll break, preserve complete fields, retire both the foreground wave and the small field claws, and keep the dot chains. The hypothesis was that the opening under the roll would still read after a local lift, before any white marks. The risk was trading the separate breaker for a repeated, squared-off crest.

### Read the silhouette first

Each group reads **v1 | field alone | v2**. The centre stops the same v1 scene before its first gradient body. It keeps the small field claws. The right panel removes those everywhere, even on a quiet field. The label “fold” means the geometry changed. Everything in a row shares seed, palette, aspect and framing.

![Six portrait triptychs in silhouette. The lower curl in 26 reappears and the last two fields keep their shape.](img/ornamental/p2/targets-silhouette.jpg)

[Flat colour](img/ornamental/p2/targets-flat.jpg) · [Foam only](img/ornamental/p2/targets-foam.jpg) · [Finished portraits](img/ornamental/p2/targets-finished.jpg) · [Curated silhouettes](img/ornamental/p2/curated-silhouette.jpg) · [Curated finishes](img/ornamental/p2/curated-finished.jpg)

| Aspect at defaults | v1 foreground | v2 folded fields | Seeds with a fold |
|---|---:|---:|---|
| Portrait · 0.625 | 12/30 | **11/30** | 2, 5, 9, 11, 12, 20, 21, 25, 26, 28, 30 |
| Landscape · 1.6 | 14/30 | **3/30** | 7, 14, 21 |

**What I see.** In portraits 20 and 21 the bent shoulder carries the eye over the opening to the two smaller turns. The first trial lifted too high and flattened the top. Halving that lift and keeping it above the return gives a rounder edge. In 25 the white lines describe a sharper turn, almost a chevron. That is the closest this set comes to an imposed motif. In 26 the biggest gain comes from taking the breaker away. The small answering curl at lower right is already in the middle panel. The 210 × 168 flat crop starting at (270, 600) in the 480 × 768 render is identical in the middle and right panels. The fold only touches the upper roll. Neither 1 nor 3 folds at either ratio.

**Curated 09–12.** No fold qualifies in these four frames. In 09 the narrow bridge between the left rolls is easier to follow without the tufts. The square 11 keeps its two unequal turns and its open gold. In 12 the gaps between the diminishing rolls now carry the full width. In 10 the bottom right loses a useful dark counterweight. Its long, nearly parallel bands are exposed. I would leave that weakness visible for this review.

### The two crest proofs

![Native flat crops of 20, 21, 25 and 26. At right a group of five equally spaced dots continues one of the two white lines.](img/ornamental/p2/crest.jpg)

**I prefer the two lines alone.** They make the change of direction legible on 25 and 26. The extra five are clearest on 21 where they lead into the shorter line. On 20 and 26 they make another row next to the existing chains. At thumbnail size the main difference is the cleaner silhouette. The line choice is easier to judge in these 1:1 crops from 960 × 1536.

### What the switch does

- **Selection.** [Marbling](../ukiyo/marbling.py) pairs each exposed high point with the first reversal in the flow direction. It ranks by horizontal run, with the preferred surface vortex breaking ties. Require at least 0.25 run, 0.12 rise and 0.025 side clearance in canvas heights. Four cuts across the front must share 0.05 of open paper. Four farther back must leave at least 0.0025 between the first five paths and the return. Separating the two tests lets the inner bands turn back sooner, as they do in 26.
- **Bend.** After the original advection, lean the shoulder forward by at most 10% of its run and lift it by at most 8% of its rise. The multiplier inside an ellipse is `(1 − r²)²`, zero outside. Shrink the ellipse and the movement together to clear frame edges and all vortex centres. Reject a cramped fit, a lost opening or intersecting sampled paths in the bent region. The same map moves every band boundary. The lower field, line-width noise coordinates and single surface key retain their original sources.
- **Marks.** [Composition](../ukiyo/compose.py) follows the last two neighbouring paths that reach the shoulder among layers 1–7. Two unequal tapered ribbons use the field stripe width, `line_weight` and palette foam colour. `foam` sets the length, with zero suppressing both accents. `ornament_dots=1` with positive `dots` adds one group of five circles of radius 0.0028 at 0.012 arc-length intervals. Try each end of the shorter line and omit the group if crowded. All four targets fit it. Portrait 28 omits it.
- **Randomness.** The fold and accents need no draws. The layout, clouds, line widths and palette keep their keyed streams. The old recursive claw walk still consumes its original part of `orn/foam` on the unbent field. Its geometry is discarded in v2. This costs a little build time but preserves the exact start of every dot chain. Existing dots still follow v1 controls, including `foam`. Only the optional group listens to `dots` here.
- **Placement.** Keep `_safe_orn` and its report for spiral centres before advection. Skip the fold if the bounding box of its displacement overlaps a reserved zone beyond the existing tolerance. This is conservative near a corner. Check the actual accent shapes too. No retries, centre moves or new draws during the fold. Recompute eligibility at the composition ratio, independently of pixel size.
- **Recipes during the trial.** Omitting `ornament` kept the original gallery recipe until §7. Explicit `ornament=v1` and `ornament=v2` are recorded for ornamental and work independently of `water`. The other intentions discard both experimental settings. These are CLI and renderer proofs. The studio has no selector and its form does not preserve experimental keys.

### Measurements

[Matched measurements by seed](img/ornamental/p2/measurements.csv) · [Regression checks](../tests/test_ornament.py) · [Proof tool](../tools/ornamentlab.py)

- **Field geometry.** All 60 v2 scenes had finite drawing coordinates. All base polygons and all 28 new crest ribbons were valid. The same six of 900 alternating strips failed in both models. I also compared non-simple material paths by index and the intersections of adjacent paths before and after bending. Neither changed in the sample. The six failures remain open as [W09](BACKLOG.md#w09--self-intersections-in-sampled-ornamental-bands-baseline-bug-open--2026-12-22). Outside the default sample, portrait 20 at `energy=1 curl=1` had two invalid strips in both versions.
- **Dot isolation.** Across all 60 fields, all 51,505 existing dots including off-frame samples retained their radii and order. Exactly 728 centres moved with the bend. Every centre matched the same map applied to the original v1 field dots. The 46 unbent scenes matched the field drawing digests after excluding claws. With the same advected paths, enabling the second proof added five equal dots to 13 of 14 folds and changed no earlier operation.
- **Replay.** All 60 unflagged scene digests, flat pixels and finished pixels matched Phase 1. All 60 v2 JSON round trips matched their own scene digests and both rasters. For 26 the CLI repeated the flat PNG byte for byte and saved identical settings at 480 × 768 and 960 × 1536. Resizing the export keeps the geometry. Fine raster texture is resolution-dependent.
- **Other intentions.** Monumental, turbulent and atmospheric, seeds 3 and 5 at both ratios, matched pre-edit resolved parameters, drawing digests and raw pixel bytes in all four modes at height 320. Checked with the switch absent, set to v1 and set to v2, including the extra dot flag on both explicit runs.
- **Placement and limits.** Portrait 20 kept its fold with a clear top strip. A clock over just the shoulder suppressed the fold without moving a centre. A whole-frame exclusion reported fallback. Square 3 moved its centres for the central 75% and cleared it. The reports matched v1 on moved and impossible placements. In a separate 17-case check including control extremes, a fixed horizon and other ratios, 20 folded at 1320:2868 and stayed quiet at 2.4. The same invalid strip indices occurred in each v1/v2 pair. These are sampled checks.

| Median time in ms, v1 → v2 | Build | Flat raster | Finished raster | Median paired build change on old hits / misses |
|---|---:|---:|---:|---:|
| Portrait | 466 → 393 | 26 → 20 | 207 → 196 | −84 / <1 |
| Landscape | 955 → 950 | 39 → 32 | 247 → 237 | −74 / +8 |

Same machine, backend and sizes as §3. One warm-up, then one timed v1 and v2 build per seed, with raster timed separately. The foreground call accounts for most of the saving on old hits. Misses show the cost and run-to-run noise together. Landscape 28 took 378 ms longer in v2 despite having no fold. Small median changes are weak evidence at this sample depth.

### Repeat the review

From the repository root on the Phase 2 working tree, using the project environment. The first command writes the six targets and curated 09–12 plus all 60 matched scenes in silhouette, flat, foam and finished modes. Omit `--full` for the small review set. Curated 09 and 10 are also in the landscape sample. Curated 11 is square and 12 is 7:3. The local sheets are in `experiments/ornamental/p2/proofs/` and the varied 120-case set is in `experiments/ornamental/p2/robustness/`. The gallery was unchanged during this trial. Running these commands after promotion includes the guard on portrait 25. The images above preserve the reviewed version.

```bash
out=$(mktemp -d)
python tools/ornamentlab.py "$out/proofs" --full
python -m ukiyo.cli --comp ornamental --seed 26 -W 960 -H 1536 --mode flat \
  --set ornament=v2 -o "$out/lines.png" --save-params "$out/lines.json"
python -m ukiyo.cli --params "$out/lines.json" -W 960 -H 1536 --mode flat \
  --set ornament_dots=1 -o "$out/five.png"
python -m pytest -q tests/test_ornament.py tests/test_site.py tests/test_wallpaper.py tests/test_chart.py tests/test_polish.py
python prototypes/stability_check.py
python tools/robustness.py --set ornament=v2 --out "$out/robustness"
```

The five test files passed in the targeted run (105 checks). The final ornamental file passed separately with two added checks for a crowded group and moved centres (14 checks, 107 distinct tests across both runs). The existing stability diagnostic printed zero differences for all 20 comparisons outside ornamental. The varied protocol rendered all 120 tiles at 720 × 450. It varies controls after seed 15, so its counts are separate from the matched defaults above. In the varied ornamental sheet the wider stripes on 22 remain legible, while 29's dark cloud against light paper still competes with the water.

**Review decision.** Keep the conditional fold with two lines. Leave five dots off by default. Protect tight turns before promotion and reassess curated 10 on the finished print.

<a id="promotion"></a>

## 7. Promotion · 22 December 2026

**`water=v2` now selects `ornament=v2`.** A qualifying fold takes two pale lines by default. The five-dot group remains available through `--set ornament_dots=1`. A field without a fold gets neither accent. The original dot chains remain in both cases. The annotated tag `gallery-pre-ornament` preserves the generator and gallery on `main` at `274d321`.

### Portrait 25

![Portrait 25 before and after the guard, first in silhouette and then in flat colour. The two bright strokes are gone and the inner bands take a smoother turn.](img/ornamental/promotion/s25.jpg)

The original nose is already tight. The lift steepened the approach and the two pale lines turned the inside bands into a chevron. **Skip the fold here.** This keeps the round end of the original key and all its neighbouring bands. Reducing the lift alone would still draw the chevron. The crops show the reviewed v2 on the left and the guarded v2 on the right at native size, 656 × 500 from (240, 302) in a 960 × 1536 render.

[`_nose_curvature`](../ukiyo/marbling.py) samples the same twice-smoothed surface as the ink line. Around the first reversal, it takes 17 samples at intervals of 0.002 canvas heights along the curve. Discarding two samples at either end leaves the peak absolute curvature within ±0.012 of the reversal. Reject the candidate above **333⅓ per canvas height**, a radius below 0.003 of the height, about one stripe. This is a visual threshold in canvas units. There are no additional random draws.

| Portrait | Peak curvature | Result |
|---|---:|---|
| 20 | 53.56 | Keep the overhang and pale lines |
| 21 | 8.83 | Keep the broad return |
| 25 | 376.27 | Original field, no fold or crest marks |
| 26 | 263.90 | Keep the upper fold and the exposed lower curl |

[Four finished portraits](img/ornamental/promotion/portraits.jpg) · [All 60 measurements](img/ornamental/promotion/guard.csv)

| Default seeds 1–30 | Reviewed folds | Promoted folds | Folded seeds |
|---|---:|---:|---|
| 0.625 · 480 × 768 | 11 | **10** | 2, 5, 9, 11, 12, 20, 21, 26, 28, 30 |
| 1.6 · 768 × 480 | 3 | **3** | 7, 14, 21 |

Only portrait 25 changed from §6. All 59 other scene digests and both their flat and finished pixel buffers matched the review. Repeating the count without an explicit `ornament` key after promotion matched all 60 guarded digests. These counts refer to the default controls at each aspect. The varied protocol below samples a different set of parameters.

### Gallery

![Curated 09–12 before promotion at left and after at right, from the finished gallery files.](img/ornamental/promotion/curated.jpg)

The four recipes retain their seeds, palettes and dimensions. None qualifies for a fold. On **09** and **11** removing the tufts makes the narrow bands around the curls easier to follow. On **12** removing the foreground wave lets the diminishing rolls carry the width. **10 is weaker.** Its four turns now sit above a long stretch of nearly parallel lines at lower right. I kept **s5**. [Candidate s14](img/ornamental/promotion/candidate.jpg) has the same gold ground and 16:10 frame. Its central fold, low answering curl and long open pocket of gold would give the set an example of the new crest. Its clouds are busier.

The [twelve seeds](img/contact/contact_ornamental.jpg) and [four frames](img/contact/aspects_ornamental.jpg) on the site use v2. The site shows the ornament setting only on ornamental plates. Earlier proof and print-resolution studies remain historical.

### Cost

| Median milliseconds | Build | Flat raster | Finished raster |
|---|---:|---:|---:|
| Portrait · 480 × 768 | 408 | 20 | 201 |
| Landscape · 768 × 480 | 899 | 30 | 227 |

Same environment as §3. One warm-up, then one timed build per seed with the guard active, before running the suite. The v1 medians for build in §6 were 466 and 955 ms. These are separate runs on the same backend. The differences include ordinary timing variation and removing the foreground wave. The curated rebuild logged build plus finished raster in seconds as 0.8 + 1.6 for 09, 0.8 + 1.5 for 10, 0.4 + 1.8 for 11 and 1.3 + 2.0 for 12.

### Replay and checks

- Use `--set ornament=v1` with the current water preset for the preceding gallery, including older v2 JSON files without an ornament key. `water=v1` still selects its own earlier defaults. Explicit ornament settings override the preset. The CLI and parameter files support both switches. The studio has no dedicated selector.
- Checked both legacy paths against the tagged generator for the four curated recipes and portraits 25 and 26. The 12 scene digests and flat and finished buffers at height 384 matched. Re-encoding at the gallery's quality 92 reproduced each of the eight before and after JPEGs byte for byte at original size.
- Only `ornamental:3` changed in the eight-case current digest fixture. Historical comparisons explicitly select v1. The 12 non-ornamental cases described in §6 matched the original parameters, digests and four raster modes again under all three switch settings. `stability_check` reported 0.0000 differing pixels for all 20 comparisons.
- All 60 explicit v1 builds matched the §1 digests and both rasters. All 60 new default recipes survived a JSON round trip. The 51,505 field dots kept their order and radii. Exactly 687 moved with the fold. The 41 that moved on s25 in §6 now stay put. All 26 new crest ribbons were valid. The adjacent path intersections and the six failing strips in [W09](BACKLOG.md#w09--self-intersections-in-sampled-ornamental-bands-baseline-bug-open--2026-12-22) remained unchanged.
- The varied 120-case rerun at 720 × 450 reproduced all four §6 JPEG sheets byte for byte. The site build produced 17 plates, eight sheets and 13 sweeps. All 76 thumbnail and large images decoded and all 17 recipes were linked.
- The full suite passed in one run, **394 passed in 1,230.42 seconds** (20 min 30 s), including digest fixtures and gallery recipe checks. The refreshed 17 proof sheets are in `experiments/ornamental/p3/proofs/`. The curated and landscape sheets match §6 byte for byte across all four modes.

### Repeat the promotion checks

Run from the repository root with the project environment active. The gallery commands below rewrite just the four curated pairs of image and recipe and the two ornamental contact sheets. The earlier gallery can be read directly from the tag.

```bash
out=$(mktemp -d)
git show gallery-pre-ornament:docs/img/curated/10_ornamental_s5.jpg > "$out/10-original.jpg"
python -m ukiyo.cli --comp ornamental --seed 14 -W 2400 -H 1500 -o "$out/s14.png"
python tools/ornamentlab.py "$out/proofs" --full
python tools/robustness.py --out "$out/robustness"
python prototypes/stability_check.py
python tools/gallery.py curated 9,10,11,12
python tools/gallery.py contact ornamental
python tools/site.py
python -m pytest -q tests --durations=8
```

For the exact s25 comparison, temporarily bypass the one curvature test in the diagnostic process. The four crops match the raster sources used above. Local diagnostics and timings are in `experiments/ornamental/p3/` (ignored).

```bash
python - "$out" <<'PY'
from pathlib import Path
import sys
from unittest.mock import patch
from tools.ornamentlab import compose, raster
from ukiyo import marbling

p = dict(composition="ornamental", seed=25, aspect=.625)
with patch.object(marbling, "_nose_curvature", return_value=0):
    review = compose.build(p)
for label, scene in [("review", review), ("guarded", compose.build(p))]:
    for mode in ("silhouette", "flat"):
        image = raster(scene, (960, 1536), mode)
        image.crop((240, 302, 896, 802)).save(Path(sys.argv[1]) / f"{label}-{mode}.png")
for aspect in (.625, 1.6):
    folds = [s for s in range(1, 31)
             if compose.build(dict(p, seed=s, aspect=aspect)).meta["ornament_fold"]]
    print(aspect, len(folds), folds)
PY
```
