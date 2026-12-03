# Foam study: geometry-driven crest foam

This follows on from §3.2, §5.1 and limitations 2 and 4 of [REPORT.md](REPORT.md).
It covers only the foam on breaking lips. Wave geometry, composition, palette
and the print finish are unchanged: silhouette proofs are pixel-identical
before and after, and so is every other foam model (checked on monumental
5/12, turbulent 8 and ornamental 5).

All images are in `docs/img/foam/` and can be regenerated with the commands
at the end.

Part I (§1–7) is the first round, which produced the `crown` model. Part II
(§8–15) refines it into `carved`, now the default. `crown` remains selectable
with `--set foam_model=crown` and renders pixel-identically to before.

---

## 1. Baseline diagnosis

I built two diagnostic tools first:

* `tools/foamlab.py` renders single waves (hero and ordinary breakers) framed
  on the lip, with no sea, sky or paper texture. In `sil` mode the body is
  flat blue and every foam piece is pure white with no key lines or spray, so
  you see the foam's silhouette and nothing else. `flat` adds two-tone fills
  and rims, with spray optional (`--nospray`).
* `tools/foamcompare.py` renders full compositions side by side for any list
  of foam models, in flat or finished mode, with an optional crop.

Problems with the previous model (`v1`: band + grooves + fronds + talons),
seen in `lab_sil_v1.jpg`, `lab_flat_v1.jpg` and the left columns of the
`compare_*` sheets:

| problem | cause in the code |
|---|---|
| hanging shapes read as petals or cauliflower | `frond` lobes have a short stalk and a big belly; at the default `fringe` 0.7 most claw sites become fronds, *including on the rising crest*, where they stand up into the sky |
| fabric-like fringe at the tip | terminal-burst talons are long, thin and evenly tapered, and hang straight |
| cap and claws look disconnected | claws are rooted at a fixed offset from the lip line, not inside the band; the band is thin, so a key line separates the two |
| parallel wobbling line bundles in the cap | grooves are drawn as blue channels with rims at random depth fractions; on long lips they bunch into parallel strands |
| faceted pale panels at print resolution | the two-tone highlight polygon overshoots the finger and ramps across its full width at the root |
| weak hierarchy | claw and frond sizes come from one envelope with lognormal jitter; nothing guarantees a few dominant forms |
| spray scattered everywhere | the dot field covers a box around the crest (hollow and body included); droplet chains start at random lip points |

## 2. Approaches tested

All the approaches share a new **lip frame** (`lip_frame`). Along the top curve
it computes the tangent heading (unwrapped), the normal, the smoothed
curvature, the lip thickness `D`, and a **breaking activity** `a(s)`:

```
a = 0.25·(turn since crest / 1.6) + 0.55·(turn past horizontal / 1.1) + 0.2·(|κ|·thick / 1.2)
```

It is zero on the back, tapered at the very tip, and smoothed. It is high
exactly where the lip has turned over and is throwing water forward. Every
placement and size decision below reads it.

| id | idea | result |
|---|---|---|
| **G1 free** (`foam_model=free`) | talons rooted inside the cap at activity-gated sites; random outward lean (0.35–0.8 rad) and hook (2.6–3.6 rad) | the first version where the claws clearly grow out of the cap; bold negative space. But some long majors splay out like antlers, unrelated to the lip's curvature (`lab_sil_free.jpg`) |
| **P peel** (`foam_model=peel`) | each finger continues the lip: launched almost along the tangent, inheriting the local curvature `κ·L`, then hooking harder | very coherent with the water, but the fingers hug the lip, so it reads as a ragged thick lip: no claws, no gaps (`lab_sil_peel.jpg`) |
| **H crown** (default, `foam_model=crown`) | hybrid: curvature inherited from the lip as in P, plus a lean that depends on rank (major 0.3–0.5, medium 0.12–0.3, minor 0–0.15 rad on top of `0.1 + 0.35·a`) | majors break out of the mass and minors stay folded into it, which gives hierarchy and coherence together (`lab_sil_crown.jpg`) |

Cap variants I tried along the way:

| variant | result |
|---|---|
| trailing tongues (white ribbons dragged back along σ, sinking as they go) | read as horns and daggers lying across the body; their rims re-created the line clutter. Removed |
| sharp sawtooth inner edge (slow rise, steep drop) | a torn-paper or mountain-skyline edge. Rejected |
| rounded lobes combined with `max()` | round white lobes but **sharp blue cusps** between them, the reverse of print logic (pointed white, rounded blue). Rejected |
| **summed smooth scallops** (kept) | calm, gently scalloped edge with rounded valleys. The cap's inner edge sits inside the body and is not silhouette, so I left the detail to the talons |

## 3. The crown model (final)

`lip_crown` in `ukiyo/foam.py`:

1. **Cap** (`crest_cap`): one polygon from a point behind the crest to the
   tip. Its depth is `(0.2 + 0.12·foam + 0.2·a)·D` on the lip, ramping in on
   the back. The inner edge is low-frequency noise times summed skewed
   scallops (fewer, shallower toward the tip). It keeps a few slender blue
   windows. The grooves are gone.
2. **Site walk**: from 12–22 % of the lip to 93 %, skipping where `a < 0.22`,
   so nothing grows on the rising crest. Each site is ranked:
   major with probability `clip(1.4·(a − 0.3), 0, 0.7)`, never two majors in a
   row; otherwise medium or minor. Root width comes from the **lip
   thickness**, not the cap depth (major ≈ 0.42–0.55·D, medium ≈ 0.3·D,
   minor ≈ 0.18·D). That makes majors large enough to set the big scale of
   the crest. Length is 2.2–4.4 root widths, scaled by activity and capped at
   3.6 widths (talons, not hairs). The gap after a site is 0.15–0.6 widths
   (1.5–2.1 after a major), which leaves negative space between the claws.
3. **Talon** (`talon`): a generalised Euler spiral, nearly straight at the
   root, with curvature ramping (`u^2–3.4`) into a pointed hook. It has a
   rounded, sunken root. Its ink rim starts *narrower* than the body inside
   the cap, so the finger merges with the cap without a seam. Two-tone means
   white over the whole finger except a thin pale crescent along the concave
   edge. This replaces the old offset highlight, which produced the panels.
4. **Comb**: secondary talons on the convex edge, from 20–32 % to 85 % of the
   parent, at 0.55–0.75 of the local width, 2.7–3.8 widths long, largest in
   the middle. Large secondaries carry tertiary talons in turn. Comb density
   is `fringe × clip(0.3 + a)`, so quiet parts of the crest carry plain hooks
   and active parts carry the full branching.
5. **Draw order**: tip first, back toward the crest. Each finger's hook lies
   over the root of the finger in front of it, which gives nested, overlapping
   forms.
6. **Terminal**: the lip end continues as 2–3 diminishing talons along the
   lip's own heading. There is no fan.
7. **Spray**: every major site, and active medium sites, launches a ray
   halfway between the finger heading and the lip tangent, clamped so it can
   only rise slightly. Each ray gets 1–2 droplet chains. The print-style dot
   field (`spray_streams`) is drawn only near these ballistic rays, spreading
   with distance along them, instead of filling a box around the crest.
   Detached fragments (elongated drops with a light rim) are shed beyond
   major and tip fingers only where `a > 0.45`.

Existing controls keep their meaning: `foam` (cap depth, number of scallops,
talon scale, fragment probability), `intricacy` (recursion depth 1–2+),
`fringe` (comb density and two-tone; at 0 you get plain hooks), `energy`
(talon scale and cap extent), `style` (hook tightness), `dots`. The new
parameter `foam_model` (`crown` | `peel` | `free` | `v1`) is passed through
`compose.style_dict`. Foam still draws only from its private generator.

## 4. Visual comparison

| sheet | what it shows |
|---|---|
| `lab_sil_{v1,free,peel,crown}.jpg` | pure foam silhouettes, 6 hero and 6 ordinary breakers per approach |
| `lab_flat_{v1,crown}.jpg` | close-up foam proofs, heroes 1/3/5 |
| `compare_flat.jpg` | monumental 5/12/7 and turbulent 8/3, v1 against crown, flat colour |
| `compare_finished_thumb.jpg` | monumental 1/9 and turbulent 11, finished prints at thumbnail size |

What changed:

* **Silhouette.** At thumbnail size the crown reads as a set of hooked
  fingers following the curl, with paper or sky showing between them. v1
  reads as a fuzzy white blob along the lip.
* **Connection.** The cap and the fingers are one white mass. Rims only start
  where a finger leaves the mass.
* **Hierarchy.** 1–3 dominant claws per hero lip, then mediums and minors,
  then combs and tertiary hooks. In v1, sizes were statistically uniform.
* **Print resolution** (native 5760 px crops of monumental 12): the
  faceted pale panels, groove bundles and petal lobes are gone. Fingers have
  clean tapering contours, a pointed hook and a shadow crescent.
* **Spray** follows the throw of the lip, forward and down from the claws. It
  no longer covers the hollow and the body.
* **Turbulent seas** gain the most. Mid-size breakers get clean caps with a
  few hooks instead of scribble.

## 5. Trade-offs

* **Less mass on some heroes.** v1's fronds made very big, cloud-like crests
  (monumental 9 is the clearest case). The crown is more coherent but can
  look leaner and more "drawn". `foam=1` and `fringe=1` bring back a lot of
  volume without the petal shapes.
* **Smoother cap edge.** I chose a calm inner edge over a busy one. Hokusai's
  crests have more trailing structure inside the white than this.
* **The hybrid lean is a designed rule**, not a physical one. It sits between
  the free and peel extremes, and those two are kept as `foam_model` options
  in case a composition wants either look.
* **Generation cost** is unchanged (about 0.3 s geometry for a monumental
  scene); the crown has slightly fewer polygons than v1.

## 6. Remaining limitations (after round 1; see §14 for the current list)

1. **Impact foam is unchanged.** The cumulus where the lip lands still reads
   as a lumpy mass with spikes, and it is now the weakest foam element next
   to the crown.
2. **Talons are placed one by one along the lip** and do not know about each
   other beyond spacing. Occasionally two hooks cross awkwardly, or a medium
   finger is hidden completely behind a major.
3. **The upper crest** (moderate activity) can still show a short row of
   similar small hooks, a faint echo of the "paws" problem.
4. **Faint antialiasing seams** inside the white where many fingers overlap
   are visible only at full print resolution, and only on close inspection.
5. **Small and distant breakers** get a scaled-down crown, which holds up,
   but there is still no level-of-detail rule that swaps in bolder 3–5-finger
   crowns.
6. **Swell-row caps and the ornamental curls** still use the old `claw`
   (outside this study's scope).

## 7. Recommended next steps (after round 1)

Items 1, 2, 3 and 5 were done in round 2 (Part II).

1. **Rework impact foam in the same vocabulary**: a churned base whose top
   edge sprouts talons that hook back toward the wave, sized by the lip's
   landing speed (tip height and heading).
2. **Union-then-carve rendering**: union the cap and all talons into one
   polygon (shapely), draw a single rim around it, then draw interior cuts
   only where a finger overlaps another. This removes overlap seams and gives
   the "one carved block" look.
3. **Collision-aware placement**: after the site walk, nudge leans and
   lengths so each hook overlaps the next finger's root but never its hook.
4. **Trailing structure inside the cap**: a few long, blue, flow-aligned
   cuts (not white tongues) that start at talon roots and run back along σ.
   Tying them to talon positions would make the inside of the white explain
   where the fingers come from.
5. **Level of detail by on-canvas size**: choose `maxlevel`, comb density and
   minimum widths from the wave's canvas scale `S` rather than from
   `intricacy` alone.
6. **Port the crown to swell caps and ornamental curls** once 1–2 are
   settled.
7. **Regenerate the documentation images** (`tools/gallery.py proofs curated
   hires`, then `tools/crops.py`). The images in `docs/img/{proofs,curated,
   hires,crops,sweeps,contact}` were rendered with the v1 foam. They were left
   as they are so that they can still be compared.

---

# Part II: the carved model

The second round builds on `crown`. It works on four problems: landing
foam, the seam between cap and claws, crossing hooks, and small or distant
waves. Each fix is a separate feature flag, so it can be tested on its own
against the unchanged baseline:

| flag | what it does | code |
|---|---|---|
| `+merge` | cap and attached fingers carved as one mass | `ukiyo/carve.py`, sink in `talon` |
| `+impact` | lobed landing splash derived from the lip and the trough | `foam.impact_splash`, `foam._landing` |
| `+collide` | hook-overlap resolution between neighbouring fingers | `foam._resolve_hooks` |
| `+cluster` | clustered hierarchy with open bays | `lip_crown` site walk |
| `+lod` | scale-aware simplification from the canvas scale `S` | `foam.lod_detail`, `lip_crown` |

`carved` is `crown` with all five. Flags combine freely, for example
`--set foam_model=crown+merge+lod`.

Method: each flag was first compared with `crown` on the same seeds in the
foam lab (isolated hero and ordinary breakers, `flat` and `sil` modes). The
combination was then compared on full compositions (monumental 1/3/5/12,
turbulent 3/8/11, ornamental 5/8, atmospheric 3/9), on thumbnails, and on
5760 px print crops. The low-energy ("restrained") variants were monumental 3
and turbulent 11 at `energy` 0.3–0.35. Composition, wave geometry and every
random stream outside the foam are untouched. Each new feature draws from
its own private generator, so `crown` without flags consumes exactly the
same random numbers as before.

## 8. Cap and claws as one shape (`+merge`)

**Problem.** Every piece had its own ink rim, drawn one after another. Where
a finger left the cap there was a seam. Where fingers overlapped, outlines
stacked into heavy dark knots. At print size, hairline antialiasing seams
showed between fills of the same colour.

**Approach.** With `+merge`, `talon` does not draw. It records each finger
(body ring, centreline, widths, side normals, its tapered ink ring and its
pale crescent) into a list in draw order. `carve_group` then builds:

* **outer contour**: the union of every piece's own *tapered* ink rim, so
  hook tips still thin to a point. A uniform `buffer(rim)` of the union was
  tried first and rejected: it gave a constant-width outline that looked
  mechanical and blunted the tips.
* **fill**: the union of all bodies, drawn once.
* **pale crescents**: each finger's concave-side strip, minus every piece
  drawn above it, so hidden crescents do not show through.
* **cuts**: ink only where a finger's side edge lies over a piece below it,
  outside the finger's own root zone (`u > 0.16`, or `0.32` for
  sub-fingers), and not covered by a piece above. These are the intentional
  carved lines, where one hook lies over its neighbour. Each cut tapers at
  both ends and thins toward the tip like the rim.
* **holes**: enclosed negative spaces in the union are sorted by thickness
  (2·area/perimeter). Slivers and specks, where two pieces nearly touch,
  are filled. Real spaces, where a finger arches back over the cap, are
  kept and get an ink lining all round. Without the lining, a hole bounded
  by the cap's inner edge showed sky with an unlined, straight edge; this
  was found on the 5760 px crop of monumental 12.

![merge](img/foam/r2_merge.jpg)

**Result.** No seams, no stacked outlines, and the claw gaps stay open.
Engraving and pale crescents are preserved. Outline weight on any single
edge is unchanged (3.0–3.2 px per column along the cap in both models at
1800 px). The mass reads lighter only because the doubled outlines are
gone. A monumental scene also needs fewer draw operations (2810 → 1565 for
monumental 12).

## 9. Landing foam (`+impact`)

**Problem.** `impact_foam` was a lumpy cumulus with spikes, the weakest
element next to the crown, and it had no visual link to the lip above it.

**Approach.** `_landing` casts a ray from the lip tip along half its tangent
and half straight down, and intersects it with the water surface in front
of the wave. If it lands on the steep face, it slides down toward level
water (at most 0.22 arc length; more pushed it behind the foreground
wave). The splash is then built from what arrives there:

* **height** from the fall distance and the lip's thickness, scaled by
  energy and the `foam` control.
* **a low mound** with a scalloped underside (a straight underside read as
  a slab).
* **3–12 lobes** fanning out from vertical-ish to forward. These are
  talons, so they share the crown's vocabulary: tapered rims, pale
  crescents, hooks. They are shorter, broader and fewer than the crown's
  fingers, with roots spread along the surface so the splash opens outward
  instead of standing as a tuft. Outer lobes are drawn first.
* **torn ribbons**: dashed sheets running away along the surface, mostly
  forward, sometimes back, with gaps that grow away from the impact.
* **links**: droplets from the three largest lobes, and a few drops on the
  line from the lip tip to the landing point, so the eye reads fall then
  impact.

Rejected along the way:

* the mound tilted along the wave face;
* thin grass-like lobes;
* blue slit "windows" inside the splash, which read as eyes and smiles;
* arched comma-shaped ribbons, which looked scratchy at print size.

![impact](img/foam/r2_impact.jpg)

The flat horizontal bar under the splash in monumental 12 also appears with
`crown`. It belongs to the scene, not the foam.

## 10. Hook intersections (`+collide`, `+cluster`)

**Diagnosis.** `tools/hookstats.py` measures, over hero and breaker seeds
1–20 at S = 0.6, how often the hook halves (`u > 0.45`) of two primary
fingers overlap by more than 12 % of the smaller hook. The causes:

* each finger was placed blind to its neighbours;
* a strong lean plus a long major meant the hook swept into the next
  finger's hook rather than its root;
* the shared random stream meant that changing one finger shifted every
  later one, so local fixes were not possible.

**Approach.**

1. Every site gets a private generator (`+_subrng` alone shows that this
   barely changes the statistics).
2. `_resolve_hooks` previews each finger's exact geometry and tries up to
   8 small variants: turn ±15 %, tilt ±0.15 rad, length −15 %, and two
   mixed variants. It keeps the variant with the least hook overlap against
   the last 6 placed fingers, with a small penalty for straying from the
   original, and stops early when the original is already clean. Overlap
   with roots and bodies is allowed and still happens. Only hook-on-hook
   tangles are avoided.
3. `+cluster` replaces the hard rule "no two consecutive majors" with a slow
   noise that groups majors into clusters. A third major in a row is only
   damped. Gaps widen and narrow with the cluster field, and occasionally
   (12 %) an open bay is left between clusters.

| model | tangled pairs/wave | waves with tangles | worst overlap | foam time/wave |
|---|---|---|---|---|
| crown | 0.82 | 57 % | 0.26 | 8 ms |
| crown+_subrng | 0.78 | 60 % | | 7 ms |
| crown+collide | 0.03 | 2 % | | 10 ms |
| crown+cluster | 0.88 | 65 % | | 7 ms |
| crown+cluster+collide | 0.03 | 2 % | | 10 ms |
| carved | 0.03 | 2 % | 0.00 | 33 ms |

Primaries per wave stay at about 12, so the fix does not come from thinning
the foam. Visually the resolution is subtle: hooks keep their lean and
clustering, and they no longer cut across each other.

![hooks](img/foam/r2_hooks.jpg)

## 11. Scale-aware foam (`+lod`)

**Problem.** Real compositions place breakers from S ≈ 0.7 (hero) down to
S ≈ 0.02 (horizon). A scaled-down crown turned into grey scribble: rims of
constant width swallowed small fingers, and sub-fingers fell under a pixel.

**Approach.** A detail value `det = clip((S − 0.04) / 0.36, 0, 1)` drives
simplification, not plain scaling:

* **Legibility floor**: no finger narrower than about 3.5 px per 1000 px of
  frame height.
* **Fewer fingers**: branching depth falls to 1 below det 0.6 and to 0 below
  0.22. Minor sites are dropped below 0.55 and medium ones below 0.35.
  Terminal fingers are capped at 2 below 0.4.
* **Bolder survivors**: the remaining fingers are widened (up to ×1.7),
  lengthened and curled more, so a distant crest becomes one or two strong
  hooks.
* **Lighter decoration**: rims thin with scale, two-tone and cap windows
  switch off, fragments and nubs drop out, and dots are reduced.

![lod](img/foam/r2_lod.jpg)

Hero waves (S ≥ 0.4) are unaffected.

## 12. Combined: carved vs crown

![compositions](img/foam/r2_compare_finished.jpg)

![thumbnails](img/foam/r2_thumbs.png)

![print crops](img/foam/r2_hires.jpg)

Carved gives cleaner single masses, a landing splash that answers the lip,
and bolder, simpler distant breakers. At thumbnail size the crests keep a
clear white silhouette. On restrained scenes (low energy) the difference is
smaller, as it should be. Atmospheric scenes have no breaking foam and are
identical.

## 13. Verification and performance

* `crown` is pixel-identical to the pre-round-2 reference renders
  (monumental 5/12, turbulent 3/8, ornamental 5, 800×500 flat).
* `carved` is deterministic: two builds of the same seed give identical
  pixels.
* `prototypes/stability_check.py` reports 0.0000 differing silhouette pixels
  for all 20 control/scene cases, with both `crown` and `carved`.
* Monumental 12 at 5760×3600:

  | model | geometry | raster | ops |
  |---|---|---|---|
  | crown | 0.29 s | 8.6 s | 2810 |
  | carved | 0.40 s | 8.6 s | 1565 |

  Most of the extra geometry time is the shapely union and carving (about
  25 ms per breaking wave). Rasterising is unchanged.

## 14. Remaining limitations

1. **Lined holes can show straight edges** where the cap's inner boundary
   is polygonal, since the cap was never designed to be seen from inside.
   Rounding the hole's corners, or bending the cap edge there, would help.
2. **Landing foam is hidden** when the landing point falls behind a
   foreground wave (monumental 12 in the composition sheet). The splash is
   still generated. A composition-aware check could move it or skip it.
3. **Impact on flat seeds** (low fall distance) gives a small, low splash.
   That is correct physically, but sometimes underwhelming next to a
   monumental lip.
4. **Hook resolution is greedy and local** (last 6 fingers, 8 candidates).
   It does not reconsider earlier fingers, and sub-fingers are not checked.
5. **LOD thresholds were tuned by eye** on the foamlab ladder and five
   compositions. Waves with unusual `intricacy` values may want different
   cut-offs.
6. **Swell caps, ornamental curls and the old `impact_foam` used under
   `crown`** are unchanged.
7. **Gallery regenerated.** All documentation image sets now use `carved`.
   [ASSESSMENT.md](ASSESSMENT.md) has the 120-seed review, the failure
   catalogue and the comparison with prints. Its conclusion is that the foam
   has reached diminishing returns in its current direction. The largest
   remaining gaps are wave silhouette, composition and body engraving.

## Reproduce

```bash
python tools/foamlab.py sheet docs/img/foam/lab_sil_crown.jpg --mode sil --seeds 1,2,3,4,5,6 --tw 420
python tools/foamlab.py sheet docs/img/foam/lab_sil_v1.jpg    --mode sil --seeds 1,2,3,4,5,6 --tw 420 --set foam_model=v1
python tools/foamlab.py sheet docs/img/foam/lab_sil_peel.jpg  --mode sil --seeds 1,2,3,4,5,6 --tw 420 --set foam_model=peel
python tools/foamlab.py sheet docs/img/foam/lab_sil_free.jpg  --mode sil --seeds 1,2,3,4,5,6 --tw 420 --set foam_model=free
python tools/foamlab.py sheet docs/img/foam/lab_flat_crown.jpg --mode flat --seeds 1,3,5 --kinds hero --tw 700
python tools/foamlab.py sheet docs/img/foam/lab_flat_v1.jpg    --mode flat --seeds 1,3,5 --kinds hero --tw 700 --set foam_model=v1
python tools/foamcompare.py docs/img/foam/compare_flat.jpg --items monumental:5,monumental:12,monumental:7,turbulent:8,turbulent:3 -W 1200 --tile 800
python tools/foamcompare.py docs/img/foam/compare_finished_thumb.jpg --mode finished --items monumental:1,monumental:9,turbulent:11 -W 960 --tile 480
python -m ukiyo.cli --comp monumental --seed 12 -W 5760 -H 3600 --set foam_model=v1 -o v1.png   # print-resolution comparison
python prototypes/stability_check.py   # silhouettes unchanged by foam controls
# round 2
python tools/foamdoc.py merge hooks impact lod comp thumb hires   # docs/img/foam/r2_*
python tools/hookstats.py --models crown,crown+collide,crown+cluster+collide,carved --n 20
python tools/foamlab.py ladder ladder.jpg --seeds 2,6 --set foam_model=crown+lod
python tools/foamlab.py sheet sheet.jpg --seeds 1,3,5,8 --set foam_model=crown+merge
```
