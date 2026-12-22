# Ornamental water · F7

**Phase 1 · 22 December 2026 · Design for review**

Branch `ornamental` from `main` at `274d321`. All images below show the existing generator or its drawing layers. No model or default has changed.

**Recommendation — let the largest open scroll break.** Follow one blue band from the foot of the picture up a broad shoulder, around a blunt fold and back into the spiral. A sliver of paper inside the turn and two short pale lines should be enough to read the crest. Where the field already carries the picture, leave it alone.

## 1. How often the foreground wave appears

I built seeds 1–30 twice, changing only aspect. Both sets use defaults, automatic palette, `water=v2`, `carved`, `scale=0.7` and no `safe_area`. I counted calls to `compose.breaker`, checked each against a single in-frame gradient body at depth zero and inspected both finished sheets. Body coverage is the polygon area inside the frame divided by frame area, excluding foam and spray. Medians are over hits only.

| Finished sheet | Breakers | Seeds | Median body coverage |
|---|---:|---|---:|
| [Landscape · 1.6 · 768 × 480](img/ornamental/f7-landscape.jpg) | **14/30 (46.7%)** | 4, 5, 6, 7, 11, 12, 13, 14, 15, 16, 20, 27, 28, 29 | 7.5% |
| [Portrait · 0.625 · 480 × 768](img/ornamental/f7-portrait.jpg) | **12/30 (40%)** | 4, 5, 8, 11, 14, 15, 17, 19, 23, 24, 26, 30 | 13.9% |

**The preview's 4, 5, 8 and 11 match portrait exactly.** The [1.6 contact sheet](img/contact/contact_ornamental.jpg) agrees with the six landscape hits in the first twelve. Only 4, 5, 11, 14 and 15 break at both ratios. The [older robustness sheet](img/assessment/seeds_ornamental_carved.jpg) varies controls after seed 15, including `scale=0.3` on 20. The [new measurements](img/ornamental/f7.csv) hold controls fixed.

### Two different sources of white marks

1. [`compose.ornamental`](../ukiyo/compose.py#L1443-L1543) finishes the marbled field first. It inks the free surface, calls the older [`foam.claw`](../ukiyo/foam.py#L59) at curved, elevated sites, then strings jittered dots along some of the first five interior lines. All 60 fields emitted foam ink. Both these dots and the foreground droplets carry the `spray` tag, so counting that tag would misidentify the breaker.
2. **Zero or one foreground wave.** The final test is `scale > 0.35` and a draw below 0.5 from `orn/layout`. The draw follows the vortex plan. At default density, landscape has four surface vortices and portrait two, so the stream reaches the test at different positions. The 50% chance applies to eligible scenes. On landscape 5 the wave disappears at 0.35 and returns at 0.351.
3. [`compose.breaker`](../ukiyo/compose.py#L201-L212) uses `orn/breaker` and [`sample_breaker`](../ukiyo/wave.py#L661) for a separate spine and lip. The crest sits near one quarter or three quarters of the width, with base −0.08 and height scale 0.42 by default. [`emit_wave`](../ukiyo/waveart.py#L301-L353) uses the same palette, but `flat_body=True` gives a mostly deep gradient and skips both pigment-band paths. Chart engraving can still run. **Every hit had zero foreground band fills and two body key lines**, along the top and inside the hollow. [Lip and impact foam](../ukiyo/waveart.py#L512-L529) use the shared [carved model](FOAM.md#part-ii-the-carved-model). Droplet chains and [spray along the throw](../ukiyo/foam.py#L788-L793) cross the field's lines.

### What the marks cover

The first two figures pair native flat crops. Each right panel stops the **same scene** just before its gradient body. That isolates the foreground without changing scale, foam, seed or framing.

![Seed 5. Spray cuts across the rising lines, the cap has hooked tips and the dark back stops the field. The same bands run uninterrupted at right.](img/ornamental/f7-s05.png)

**5 · Gold ground.** The diagonal bands seen through the hollow end against the back. The few strokes inside the arch follow a different curve. Removing the foreground restores the sweep, but leaves a long, almost ruled lower right.

![Seed 26. The inked lip cuts across the teal water. Removing the foreground reveals a small spiral at lower right.](img/ornamental/f7-s26.png)

**26 · Pale ground.** The lower curl already answers the large roll above. The blue body covers its centre. In **7 of 26** breaker scenes the body covers a deep vortex centre (landscape 13, 27, 29 and portrait 8, 14, 26, 30). This point-in-polygon check uses the same anchor as `safe_area`. Parts of the curl can remain visible.

![Curated 09 detail. Dots lie along the flow, teal bands turn into the spiral, and small outlined claws still sit on the surface.](img/ornamental/f7-s03.jpg)

**3 · Field alone.** The teal band narrows as it turns, with a clean paper channel inside. The dot chain reinforces that turn. The small pointed tufts come from the field itself, even here. Dropping the last wave alone would leave them in place.

## 2. Which shape should carry the picture?

| Option | What the prints suggest | Cost to the picture |
|---|---|---|
| Remove the foreground entirely | [09 · s3](img/curated/09_ornamental_s3.jpg) balances a descending series of curls with a deep turn. [11 · s10](img/curated/11_ornamental_s10.jpg) holds a square with two unequal rolls and open gold. Use this as the control. | In 5 the quieter base loses its strongest diagonal counterweight. |
| Keep the current breaker rare | [10 · s5](img/curated/10_ornamental_s5.jpg) gains a forceful dark corner. In [12 · s4](img/curated/12_ornamental_s4.jpg) the white cap draws the eye away from the diminishing scrolls even across a very wide print. | Rarity reduces the count. Every surviving example still interrupts the lines, especially in portrait. Keep this treatment available in v1. |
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
- **Safe area.** Keep [`_safe_orn`](../ukiyo/compose.py#L1349-L1406) before advection. Fit **every** centre at 1.5 core radii against `avoid` and `inside`. Retain its movement limits, fixed manual horizon, least-intrusion fallback, warning and `safe_area_report`. Anchor the fold to the fitted roll. A clear centre does not guarantee a clear outer arc ([COMPOSITION §12](COMPOSITION.md)). Leave the centre fixed and soften the fold if the accent would sit under the clock.
- **Aspect.** At 0.625 preserve the raised automatic surface (+0.08 below aspect 0.95) and one open bay between two rolls. At 1.6 or 21:9 give one roll room among the smaller ones. Limit the shoulder by actual neighbour and edge distances in canvas units, independent of pixel size. Compare the [four framings of seed 4](img/contact/aspects_ornamental.jpg).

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

The sheet labels and numbered callouts are documentation overlays. Crop windows in top-left pixels `(x, y, width, height)` are 5 `(650,538,820,422)`, 26 `(140,950,820,586)` and [09](img/curated/09_ornamental_s3.jpg) `(0,300,1658,620)`. For the right panels, rasterise only the operations preceding the first `grad` tagged `body`. Local proofs, resolved JSON and one-off diagnostics are in `experiments/ornamental/f7/` (ignored).

**If approved**, compare v1, the field alone and the proposed scroll on these same seeds, plus the square and wide curated frames. Inspect flat silhouettes first, then foam, finished prints and native crops. Check for new crossings, repeatable pixels, same-ratio exports, mark isolation, ample and impossible safe areas, recipe round trips, timings and byte equality outside ornamental. Run the varied 120-case protocol before any promotion. This phase measures today's defaults only.

## Decisions for you

1. Should v2 stop at the field alone, keep a rare separate breaker, or **let the largest open scroll break**?
2. Should the fold be **conditional on an open turn with room for the bands**, or should every composition have a dominant crest?
3. Should v2 **retire the small field claws everywhere**, or only on the leading scroll?
4. For the first crest proof, do you prefer **two pale lines alone** or lines plus a fixed five-dot group?
