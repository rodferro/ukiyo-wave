# Turbulent: design note (Phase 1, 2026-12-11, branch `turbulent`)

Status: **proposal, no generator code.** Nothing in `ukiyo/` changes in this
phase. Decisions requested in §9.

## 0. Why now

Monumental has had four rounds since the v2 promotion: chart water, layouts,
the planned sea (`sea=v2`) and the slab fix. Turbulent got only what it
inherited: chart bands, the trough section and no back rise. It is now the
weakest of the four compositions. It is also the composition that shows
ASSESSMENT F8 in every seed.

## 1. The current state (evidence)

### 1.1 What the code does (`compose.turbulent`, 60 lines)

- **Horizon:** at a uniform 0.6–0.76 of the height (portrait 0.7–0.82).
  Above it are a sky gradient, 1–2 mist bands and, in 45% of
  `energy > 0.5` seeds, uniform rain.
- **Breakers:** `n = 3 + 2.2·A + 5·density`, 9 at 1.6 with the defaults.
  - **Spacing:** one per x slot, with jitter inside the slot.
  - **Depth:** stratified, `d ∈ [0, 0.85]`.
  - **Size:** `s = (0.05 + 0.34(1−d)^1.8)·…·U(0.7, 1.25)`, so size follows
    depth with only ±25% noise.
  - **Kind:** plunge 60%, spill 25%, swell 15%. Plunge and spill both come
    from `sample_breaker`, so both have a hooked lip.
- **Sea:** `sea=v1` rows (`sea.swell_row`), 9–17 rows. The breakers are
  interleaved by depth through the row callback.
- **Streams:** one shared `("tur", "geometry")` stream for every wave, in
  plan order. A wave's geometry and its foam (`emit_wave` is passed the same
  generator) draw from it in sequence. Any change to one wave's foam
  therefore reshapes every later wave. Under AGENTS.md this is a defect,
  and it is also why any change here is a seed break.
- **Aerial fade:** breakers fade at `0.7·d·aerial`, while the v1 rows fade
  at `d·aerial`. A distant breaker is therefore crisper and more saturated
  than the water around it.

### 1.2 Measurements

From `experiments/turbulent/tools/stats.py`, seeds 1–30, at the default
parameters:

| aspect | breakers (median) | in frame | largest / 2nd (median, min–max) | seeds with largest / 2nd < 1.25 | largest / 3rd | x spacing CV |
|---|---|---|---|---|---|---|
| 1.6 | 9 | 8 | 1.13 (1.00–1.84) | 19 / 30 | 1.47 | 0.31 |
| 2.4 | 10 | 10 | 1.21 (1.00–1.70) | 18 / 30 | 1.46 | 0.32 |
| 0.625 | 6 | 5 | 1.52 (1.00–2.87) | 10 / 30 | 1.88 | 0.29 |

- **Spacing:** a spacing CV of 0.3 is close to even. Random positions would
  give about 1.0, and clusters with gaps more than that.
- **Focal breaker:** in landscape, two seeds in three have no breaker
  clearly larger than the next one.
- **Build time:** 1.04 s mean, 1.22 s max (seeds 1–10 at 1.6, this machine,
  arm64, the repo `.venv`; monumental is 1.86 s on the same run).

### 1.3 Images

Sheets, seeds 1–30, finished:
- `experiments/turbulent/r0/sheet_1.6.jpg`
- `experiments/turbulent/r0/sheet_0.625.jpg`

Observations, by inspection:
- **Landscape:** the 30 landscape thumbnails are nearly interchangeable.
  Each has the same horizon band, the same scallop field and 5–8 hooked
  breakers of similar size in the lower half.
- **Portrait:** portrait reads better. The narrow frame crops the plan to
  fewer breakers, so one near breaker often dominates by accident (largest /
  2nd 1.52). That is a hint about what landscape lacks.

Curated 06 (s8), 07 (s3) and 08 (s11), annotated:

![curated 06 annotated](img/turbulent/annot_06_turbulent_s8.jpg)
![curated 07 annotated](img/turbulent/annot_07_turbulent_s3.jpg)
![curated 08 annotated](img/turbulent/annot_08_turbulent_s11.jpg)

| # | problem | where |
|---|---|---|
| 1 | **Lattice (F8).** The far rows are the same scallop repeated to the horizon, at an even pitch. | every seed |
| 2 | **Crest strips** lie on the water (§5). | every seed |
| 3 | **Same template.** Every breaker is a hooked plunger at a similar size and spacing. No breaker leads. | every landscape seed; most portrait |
| 4 | **Flat sky band.** The sky takes 18–40% of the frame (horizon range), and nothing happens in it except uniform rain. | most seeds |
| 5 | **Far breakers look near.** They have near-level detail and less fade than their rows. | common |
| 6 | **Tent swells.** The `swell` kind is a smooth striped tent; it reads as a hill. | about 1 seed in 3 |
| 7 | **Fused foam (F9).** Strips and breaker foam fuse into long white tangles. | occasional, mostly near |

## 2. What turbulent should look like

**A storm sea seen from inside it.** The eye goes first to one breaker, or
a pair that reads as one event. It then crosses a crowd of smaller waves at
different stages, and ends in a chopped, hazy distance where the waves
become texture. The chaos comes from *variety and overlap*. The order comes
from *hierarchy and grouping*.

Concretely:
1. **A focal event.** One dominant breaker, or a dominant one with a smaller
   companion leaning the same way. It is clearly the largest: at least
   1.4× the next. It is placed off-centre (thirds, not the middle), near or
   in the middle ground, never at the far rows.
2. **A crowd in groups.** 3–7 mid-size waves in 1–3 clusters. Members of a
   cluster overlap (occlusion, not tangency), and gaps open between
   clusters.
3. **Open troughs.** At least one wide, dark, empty trough in the near or
   middle ground. This is the negative space of a storm picture: the eye
   rests there, and it gives the breakers their height. Monumental has its
   sky; turbulent should have its troughs.
4. **Chop in the distance.** The far third of the sea has no full breakers.
   It has short steep rows with broken white crests that shrink and fade
   into mist. This replaces the far scallops.
5. **Atmosphere as a layer.** Rain, mist and spray lines run in one wind
   direction, the same direction the breakers lean. A low horizon haze, and
   a sky that can darken toward the horizon. Weather density varies by seed
   (clear, squall, driving rain) instead of rain in 45% of seeds at one
   density.

**What makes it chaotic but composed:**
- One wind direction shared by lean, spray, rain and streaks.
- Sizes from a skewed distribution, not a narrow band.
- Clustered positions with gaps.
- The depth hierarchy (§7) doing the sorting.

**How it differs from monumental:**
- Monumental is one hero and an environment.
- Turbulent is a population with a leader.
- The focal breaker is smaller relative to the frame than monumental's
  hero: about 0.35–0.55 of the frame height at its crest.
- The horizon is higher, so the sea, not the sky, is the field.

## 3. Breaker variety

**Problem:** every breaker is `sample_breaker` at a size tied to depth,
evenly spaced, 80% leaning one way.

Proposed `storm` plan (keyed, fixed draws, §8):

**Sizes.** Rank-based:
- the focal size `S0` is set by the aspect and frame;
- the companion is 0.5–0.75·S0;
- the crowd is a decreasing series `S0·U(0.18, 0.45)` with a long tail, so
  there are many small waves and few large ones;
- depth is then chosen to fit the size, instead of size following depth.

Fitting depth to size breaks the "near = big, far = small" stripe, which is
what makes the current field read as rows of the same wave.

**Stages.** This is the main source of variety. Each wave gets a stage with
its own silhouette and foam:

| stage | geometry | foam | machinery |
|---|---|---|---|
| building | steep peaked swell, no lip, slight forward lean | thin lit crest, a few flecks | `sample_swell` with sharper peak and `face_lean`; the sea=v2 swell marks (`seamarks.swell_marks`) |
| cresting | short lip (`lip_len` 0.3–0.5), low `turn` | crest fringe, spilling | `sample_breaker` with spill overrides (exists as `kind="spill"`) |
| plunging | full lip | carved crown, spray | `sample_breaker` (exists) |
| collapsed | low hump, no lip, broad | a foam mass on and in front of the crest, trailing streaks behind | **new**: a low swell carrying a crown-style foam mass from `foam.crest_cap` / impact foam; no hook |

Target mix: plunging ≤ 40% of the crowd. The focal breaker is plunging or
cresting; the companion is any stage.

**Lean and orientation:**
- Most waves lean with the wind; 10–20% lean against it (cross-sea), and
  only in the crowd.
- `face_lean` and `lip_len` vary by stage, not independently.

**Positions:**
- the focal breaker on a third;
- 1–3 cluster centres from a keyed stream, with members placed around each
  centre with overlap;
- a minimum gap between clusters, so open troughs exist (§2.3);
- target x-spacing CV ≥ 0.6, against 0.31 today.

**Overlaps:**
- Cluster members are drawn back to front and occlude each other.
- F9 (fused foam across waves) needs a cross-wave rule. The cheap version:
  a wave's foam is clipped by the bodies of waves in front, which it
  already is by draw order, and foam within a set distance of another
  wave's foam is thinned. A union across waves is out of scope.

**Existing vs new:**
- Existing: breaker and swell samplers, spill overrides, carved foam, LOD,
  chart bands, swell marks.
- New:
  - the plan itself (sizes, clusters, stages);
  - the collapsed stage;
  - per-wave keyed streams;
  - the cross-wave foam thinning.

## 4. Agitated sea: `sea=v2` with an agitation setting

The forced comparison (SEA.md §10.6,
`experiments/sea/r1/pairs/forced_turbulent.jpg`) showed that v2 removes the
lattice but also removes the agitation. Rather than write a third sea, add
`agitation ∈ [0, 1]` to `seafield.sea_field`. At 0 the code path is
byte-identical to today (monumental never passes it). Turbulent passes
about 0.6–0.9, scaled by `energy`.

**Keep, from v2:**
- swell groups with dominant rows;
- the depth-scaled mark families and the no-marks-beyond-`FAR_D` rule;
- envelope variation along each row (1–3 broad maxima), which prevents the
  lattice;
- patches and horizon mist;
- private generators per mark family;
- breaker registration and dips, which turbulent needs too.

**Change, with agitation:**

| quantity | today (v2) | agitated |
|---|---|---|
| sharpness | `U(sharp)·(1 − 0.6d)` | higher and less reduced with depth: steep peaked crests |
| wavelength | `lam_scale` 1 | shorter, about 0.6–0.75, with more chirp: choppier rows |
| amplitude | role factor ×(0.4–2.2) | higher floor, so more rows carry weight |
| envelope | 1–3 maxima, floor 0.15–0.35 | 2–4 maxima, lower floor: crests break up along the row |
| crest treatment | ≤ 1 fringe cluster, ≤ 2 flecks per dominant row | whitecaps on a share of humps (§5), rising with agitation and falling with depth |
| new mark: foam streaks | none | long thin pale streaks on the back slopes, in the wind direction, broken, near and middle only |
| new mark: spray lines | none | short rows of droplets blown off a few near crests, in the wind direction |

**Groups.** These still exist, but shorter (2–4 rows). In a storm the
groups are what keep the field from being uniform noise.

**Far rows.** Far rows under agitation are chop, not scallops. They get
shorter wavelength and flatter amplitude as they recede, keep the irregular
envelope, and get broken white flecks that fade out by `FAR_D`.

## 5. Crest strips: diagnosis and replacement

### 5.1 What draws them

The row crest caps in `sea.swell_row` (`ukiyo/sea.py:133–188`, v1 rows).
`experiments/turbulent/tools/strips.py` renders curated 07 (s3, 2400×1500)
three ways:
- as is;
- row caps off (`swell_row` with `foam=0`, which uses a private generator,
  so no geometry moves);
- breaker foam off.

**Every strip disappears with the row caps off, and none with the breaker
foam off.**

![crest strips](img/turbulent/strips_s3.jpg)

Why they read as torn paper lying on the water:

1. **They follow the row line, not the crest.** A cap is a one-sided ribbon
   along the row outline over a span of `am·U(1.5, 4)·(0.6 + foam)`, which
   is up to about 6 local amplitudes. That is often longer than the hump,
   so the strip drapes over the crest and down into the trough. That is
   where the U-shaped strips come from.
2. **Their thickness is nearly constant.** It is `0.08–0.2·am` with a sine
   profile, so the strip has no mass at the front and no taper into the
   water.
3. **Both edges are keyed,** with an ink rim on the outline. They read as a
   separate object lying on the water, not as water turning white.
4. **Lengthwise grooves:** 2–5 per cap, parallel to the strip. They give
   the torn, layered edge.
5. **Small fingers point back and up** from the front edge. At sheet scale
   they read as birds or hooks.

Frequency: probability `foam·clip((0.75 − d)/0.4)` per crest, with
`foam = 0.4 + 0.6·energy·foam` (about 0.6 at the defaults). That is a cap on
most near and middle crests of every seed.

### 5.2 Replacement (inside agitated v2, not in v1)

From the existing vocabulary, combined as one *whitecap*:
- **The white mass:** `seamarks.fringe` seated on the crest. Its extent is
  limited to the hump: at most about the half-wavelength around the crest
  index, never past the neighbouring trough. Most of the mass sits on the
  front (wind side), and it tapers to nothing at both ends.
- **Where the white meets the water:** an unkeyed lower edge, with a
  `seamarks.lit_edge` on the front slope just below it, so the white grows
  out of a lit face instead of sitting on a dark one.
- **Behind it, sometimes:** 1–3 foam streaks trailing down the back slope
  (§4), so a whitecap has a wake.

**Limits:**
- Whitecaps never run along the row line.
- Count per row is capped, and size falls with depth.
- No backward fingers.

v1 rows are not changed: `storm=v1` (today's turbulent) keeps them.

## 6. Composition: archetypes or one better layout?

**Recommendation:** one storm layout with seeded internal structure, not
archetypes.

Reasons:
- **What fails is internal.** Turbulent's problem is not that it always has
  the same framing. It is that the field inside the frame has no hierarchy.
  Archetypes would give four framings of the same undifferentiated field.
- **Cost.** Monumental's archetypes cost three rounds and 700 lines
  (`layouts.py`), with per-archetype tuning, fixtures and known issues.
  That effort is better spent on the plan (§3) and the sea (§4).
- **Variety from the plan.** One plan with a few keyed choices already
  gives distinct pictures:
  - focal side (left or right third);
  - focal depth (near, cut by the frame edge, or middle ground, seen whole);
  - number of clusters (1–3);
  - where the open trough falls;
  - horizon height (0.65–0.85);
  - weather (clear, squall, driving rain).

**Possible later archetype.** A trough view: the viewer in a trough, a wall
of water filling the upper frame, little or no horizon. It is the one
picture the plan cannot produce. I would treat it as a separate, later
experiment, after the storm layout is accepted.

**Aspect behaviour:**
- **Count:** the number of waves scales with frame width, as today.
- **Focal size:** set by frame height.
- **Clusters:** landscape gets 2–3 clusters, portrait 1–2, with the focal
  breaker low and near. Ultrawide gets a second smaller focus on the other
  third, as a secondary group, not a twin.
- **Ratio vs pixels:** composition depends on the ratio only, never the
  pixel size.

## 7. Depth

**Near, d < 0.3:**
- coarse and large marks: wider key lines, chart bands at full strength;
- more foam (carved crown, impact, spray);
- the whitecaps at full size;
- streaks and spray lines.

**Middle, 0.3–0.6:**
- simplified bands (fewer, wider);
- foam LOD (`lod_detail`) at the coarser levels;
- short strokes on rows;
- fewer whitecaps, and smaller.

**Far, > 0.6:**
- no full breakers: chop only;
- no bands;
- flat body tone;
- crests as broken flecks;
- key lines thinned and faded.

**Aerial perspective.** Breakers and rows fade by the same function of
depth, using v2's `fade_of`. This removes the 0.7× mismatch (§1.1). Mist is
thicker toward the horizon under squall weather.

Rule of thumb, to be measured: the visible detail per wave (ops, foam area
per wave area) should fall monotonically with depth. Today it does not
(§1.3, #5).

## 8. Constraints

- **Flag.** `storm=v2` is new and off by default. `storm=v1` is today's
  `compose.turbulent`, byte-identical; a fixture is taken at the branch
  base. If accepted, a later step adds `storm="v2"` to the `water=v2`
  preset with the usual reproduce note (`--set storm=v1`). `water=v1` is
  unchanged.
- **Keyed streams under `storm=v2`:**
  - `("tur", "plan")` for the plan (sizes, clusters, stages, positions;
    fixed draws);
  - `("tur", "wave", <plan id>)` for each wave's geometry, with its foam
    keyed as a child of it;
  - `("tur", "sea", …)` through `sea_field`'s own `stream` (rows already
    keyed per row);
  - `("tur", "weather")` for rain, mist and spray lines.

  Removing or restyling one wave must not move any other wave (tested as
  for monumental).
- **Monumental untouched.**
  - `sea_field(agitation=0)` follows today's code path. Existing fixtures
    (`v2_digests.json`, the sea/slab/layout fixtures) must stay
    byte-identical.
  - Ornamental and atmospheric are not touched.
- **No new dependencies.**
- **Aspect:** see §6. Checked at 0.625, 1.0, 1.6 and 2.4.
- **Build time.** Today 1.04 s mean at 1.6. Expected under `storm=v2`:
  - the v2 rows cost about the same as the v1 rows;
  - whitecaps go through the foam union (the costly part);
  - fewer full breakers, with the small ones cheaper under LOD.

  Estimate 0.9–1.6 s. Proposed budget: ≤ 1.6 s mean, ≤ 2.5 s max at 1.6,
  same machine.

### Validation plan (Phase 2 and later)

- **Metrics:** largest / 2nd ≥ 1.4 in ≥ 80% of seeds; x spacing CV ≥ 0.6;
  at least one open trough (an empty sea area ≥ a set share of the sea) in
  ≥ 80% of seeds; detail falling with depth; no crest cap longer than its
  hump.
- **Sheets:** 30-seed sheets at 1.6, 0.625 and 2.4, before and after, plus
  native crops of the focal breaker, a cluster, a whitecap and the far
  chop.
- **Robustness:** the 120-case protocol (30 seeds per intention) before any
  promotion; byte-identity tests for `storm=v1` and monumental.

### Proposed phasing

Each phase is behind the flag and stops for review.

1. **Phase 2: plan and streams.** Hierarchy, clusters, stages (without the
   new collapsed stage) and per-wave keyed streams, on the v1 rows. This
   tests the composition on its own.
2. **Phase 3: agitated v2 sea.** `sea_field(agitation)` and the whitecap
   replacement for crest strips. Turbulent moves to v2 rows under
   `storm=v2`.
3. **Phase 4: depth, atmosphere and the collapsed stage.** Fade
   unification, weather variants, streaks and spray lines, cross-wave foam
   thinning.

Alternative order: the sea first (Phase 3 before 2). It fixes F8 and the
strips sooner, but every sea judgement would then be made over the old
breaker field.

## 9. Decisions for you

1. **Picture.** Is §2 the turbulent you want? In particular: one focal
   event plus a crowd in groups, open troughs as the negative space, chop
   instead of far breakers, and a higher horizon.
2. **Layout.** One storm layout with internal variety (my recommendation),
   or monumental-style archetypes. And is the trough view (§6) worth a
   later experiment?
3. **Sea.** Extend `sea_field` with `agitation` (my recommendation), with
   the keep/change split in §4?
4. **Crest strips.** Replace them with whitecaps (fringe + lit edge +
   optional streaks) in the agitated v2 sea, and leave v1 as it is?
5. **Collapsed stage.** Build it (new machinery, Phase 4), or limit stages
   to building, cresting and plunging?
6. **Flag and reproducibility.** `storm=v2`, off by default, with
   `storm=v1` byte-identical; promotion later into `water=v2` with
   `--set storm=v1`. OK?
7. **Phasing.** Plan first (Phase 2), then sea (Phase 3), or sea first?
8. **Budget.** ≤ 1.6 s mean and ≤ 2.5 s max per build at 1.6?
9. **Curated 06–08.** After promotion, regenerate them in place (tagging
   the old gallery as `gallery-pre-storm`), or pick new turbulent seeds for
   the curated set?

## 10. Files and commands (Phase 1)

Evidence (git-ignored), in `experiments/turbulent/`:
- `r0/sheet_1.6.jpg`, `r0/sheet_0.625.jpg`
- `r0/stats_{1.6,0.625,2.4}.json`
- `r0/strips_s3.jpg`
- `r0/annot_*.jpg`
- tools in `tools/`

Previews (committed): `docs/img/turbulent/`.

```bash
python experiments/turbulent/tools/sheet.py experiments/turbulent/r0/sheet_1.6.jpg 1.6
python experiments/turbulent/tools/sheet.py experiments/turbulent/r0/sheet_0.625.jpg 0.625
python experiments/turbulent/tools/stats.py 1.6      # also 0.625, 2.4
python experiments/turbulent/tools/strips.py experiments/turbulent/r0/strips_s3.jpg 3 2400 1500 400,850,1800,1350
python experiments/turbulent/tools/annotate.py
```

## 11. Decisions on the note (2026-12-11)

Approved, with these decisions:
- **Picture:** as proposed, with the focal capped at about 0.5 frame heights
  in landscape, so turbulent stays a crowd with a leader and does not become
  a small monumental.
- **Layout:** one storm layout with seeded variety. The trough view is a
  later experiment.
- **Sea:** extend `sea=v2` with agitation; agitation off reproduces today's
  output exactly.
- **Crest strips:** replaced by whitecaps limited to the hump, under
  `storm=v2` only. The old rows are untouched.
- **Stages:** three for now. In the sea phase, spent waves are approximated
  with a foam patch and streaks from the agitation vocabulary. Real
  collapsed geometry is decided later.
- **Flag:** `storm=v2`, off by default. Per-wave streams exist only under
  it, so current turbulent stays byte-identical.
- **Budget:** approved.
- **Curated 06–08:** regenerated in place at promotion. Seed swaps are
  proposed only where one is clearly weak.
- **Phases renumbered:** Phase 1 is now streams and the composition plan on
  the old rows (§8's "Phase 2"). The agitated sea comes next.

## 12. Phase 1: streams and composition plan (`storm=v2`, experimental)

### 12.1 What changed

**`ukiyo/storm.py` (new): the plan.** It is pure: one keyed stream
`(seed, "tur", "plan")` with a fixed number of draws (tested).
- **Focal.** On a third, left or right. Its depth is near (0.03–0.12, cut by
  the frame bottom) or middle (0.18–0.32); portrait is never near (§12.4).
  Its visible height above its own row is drawn from 0.28–0.42 frame
  heights in landscape and 0.26–0.38 in portrait. 70% plunging, otherwise
  cresting.
- **Companion.** In 55% of seeds: 0.5–0.68 of the focal's scale, beside it,
  slightly behind, leaning the same way.
- **Crowd.** `round((1.5 + 2A)·(0.6 + 0.8·density))` waves (5 at 1.6 with
  the defaults) in 1–3 clusters:
  - cluster count: portrait 1–2, landscape 2–3, ultrawide 3;
  - cluster centres at least 0.2·A from the focal and 0.24·A from each
    other;
  - depths from just behind the focal to 0.66 at most; the far rows carry no
    full breakers;
  - sizes from a skewed distribution (0.3–0.85, power 1.6) times
    perspective, `(1 − d)^1.35`, relative to the focal;
  - stages: building 30%, cresting 32%, plunging 38%; 15% lean against the
    wind;
  - each crowd wave is capped at the focal scale / 1.45.
- **Horizon** (unless set): 0.66–0.84 landscape, 0.72–0.86 portrait.

**`compose.turbulent`.**
- `storm=v1`: the original code, moved unchanged into `_tur_v1_cb`.
- `storm=v2`: `_storm_cb` builds every wave in local units from its own
  stream `(seed, "tur", "wave", id)`. It then sizes the focal from its
  visible height, capped at `0.4·A` of the frame width (portrait), and
  scales the others from it. Waves are drawn back to front between the
  rows. Marks and foam come from `(seed, "tur", "wave", id, "marks")`.
- **Stage geometry:**
  - **building:** `sample_swell`, made asymmetric (front length 0.4–0.6 of
    the back), squashed vertically (`vy` 0.5–0.7, as monumental's solo
    swell), with a plain body (no bands) and light crest foam;
  - **cresting:** the old `spill` overrides;
  - **plunging:** `sample_breaker`.
- **Back length:** the focal and the companion have their back length capped
  at 1.3.
- **Unchanged, and still sea=v1:** sky, mist, rows, rain, aerial fade.

`sc.meta["storm"]` records the plan and every wave (id, stage, x, depth,
scale, waterline, crest top).

### 12.2 Measurements

Seeds 1–30, default parameters (`experiments/turbulent/tools/stats.py`).
Size is the visible height of a wave: its crest top minus its waterline, or
minus the frame bottom when the waterline is below it, in frame heights.
§1.2 used the wave scale instead, so its v1 ratios differ slightly (1.13 at
1.6 there, 1.17 here).

| aspect | model | waves (in frame) | focal height, median / max | largest / 2nd, median (min) | seeds ≥ 1.4 | largest / 3rd | x spacing CV, median | seeds CV ≥ 0.6 |
|---|---|---|---|---|---|---|---|---|
| 1.6 | v1 | 9 (7.5) | 0.22 / 0.28 | 1.17 (1.01) | 4 / 30 | 1.40 | 0.31 | 0 / 30 |
| 1.6 | v2 | 7 (6) | 0.33 / 0.41 | 1.69 (1.27) | 25 / 30 | 2.40 | 0.98 | 29 / 30 |
| 2.4 | v1 | 10 (9) | 0.25 / 0.31 | 1.22 (1.00) | 7 / 30 | 1.52 | 0.33 | 0 / 30 |
| 2.4 | v2 | 8 (7) | 0.33 / 0.41 | 1.68 (1.27) | 25 / 30 | 2.24 | 0.93 | 30 / 30 |
| 0.625 | v1 | 6 (4) | 0.22 / 0.32 | 1.43 (1.00) | 17 / 30 | 1.99 | 0.28 | 0 / 30 |
| 0.625 | v2 | 5 (4) | 0.18 / 0.20 | 1.89 (1.44) | 30 / 30 | 3.46 | 0.60 | 15 / 30 |

Seeds below 1.4:
- 1.6 and 2.4: s3 (1.35), s8 (1.38), s9 (1.27), s10 (1.33), s12 (1.33).
- In four of them the runner-up is the companion, smaller by 1.5–1.6× in
  scale but only by 1.27–1.38× in visible height. Its own crest is
  relatively taller, and a near focal loses part of its height below the
  frame bottom.
- In s8 it is a crowd wave at the scale cap.
- Possible fix: cap on visible height instead of scale.

**Timing** (`experiments/turbulent/tools/timing.py`): build time, seeds
1–10, sequential, same machine (arm64, the repo `.venv`).

| aspect | v1 mean / max (s) | v2 mean / max (s) |
|---|---|---|
| 1.6 | 0.84 / 1.10 | 0.66 / 0.75 |
| 0.625 | 0.53 / 0.63 | 0.40 / 0.46 |

v2 is faster because it draws fewer, smaller waves. The budget (≤ 1.6 s
mean) leaves room for the sea phase.

### 12.3 Images

In `experiments/turbulent/r1/`:
- sheets, seeds 1–30: `sheet_1.6_v1.jpg` / `sheet_1.6_v2.jpg`,
  `sheet_0.625_v1.jpg` / `sheet_0.625_v2.jpg`;
- matched pairs: `pairs_1.6.jpg` (s3, s8, s9) and `pairs_0.625.jpg` (s11,
  s10, s25);
- `build_s22.jpg`, `build_after.jpg` (building-stage iterations);
- `s25p_block.jpg` (a failure, §12.4).

Observations, by inspection:
- **Landscape sheet.** Every seed now has a leader. The near-identical look
  of the v1 sheet is gone: the focal changes side, depth and stage, and the
  crowd forms groups with open water between them.
- **Landscape pairs.**
  - s3: the focal and its companion on the left, a group on the right, open
    sea between.
  - s8: a leader with two groups instead of five equal breakers.
  - s9: the focal is near and cut by the frame bottom.
- **Portrait sheet.** Every seed has a leader, but the waves sit in the
  lower 40% of the frame. The upper half is the v1 scallop lattice, which
  the sea phase addresses.

### 12.4 Failures and open issues

1. **Portrait focal is smaller than in v1** (median 0.18 against 0.22 frame
   heights). The width cap that keeps it from becoming a small monumental
   also makes it modest.
   - s11 (curated 08) is weaker under v2. v1's two large near breakers carry
     the tall frame; v2's smaller focal with one companion and a small
     group reads calmer.
   - Candidate fixes: a taller portrait height range, or allow a near
     *companion* in portrait. Not done here.
2. **Near focal in portrait removed.** With the width cap, a near focal
   showed only its crest above the frame bottom (s10 and s25 before the
   fix: the frame read as empty sea). Portrait now always uses the middle
   depth. Landscape keeps near focals (s9), and they read.
3. **Slab under small crowd waves.** In s25 portrait
   (`s25p_block.jpg`), a cresting crowd wave's body below its waterline
   shows as a rectangle between two rows. This is the same mechanism as
   the monumental slab (SEA.md §13): turbulent v1 places waves the same
   way, 0.3·S below the row. `slab_fix` lives in `sea=v2`, so it should
   come with the sea phase. Frequency not measured.
4. **Companion overlap.** In some seeds the companion's lip lies against
   the focal's back (s8 left pair). It reads as one event, but the two
   crests can stack.
5. **Hierarchy misses.** 5 of 30 landscape seeds are below 1.4, mostly
   through the companion (§12.2).
6. **Building stage.** The plain squashed swell no longer reads as a tent,
   but it is quiet. The pinch-mark version (`swell_bands=4`) made chevrons
   (`build_s22.jpg`) and was rejected.
7. **Not addressed in Phase 1, by plan:** lattice and crest strips (sea
   phase), aerial-fade mismatch and depth detail (later phase), F9 foam
   fusion.

### 12.5 Tests (`tests/test_storm.py`, 24)

- **`storm=v1` is `main`.** Default and `storm=v1` are byte-identical to
  `tests/fixtures/v2_pre_storm_digests.json`, made at `d4f0d5a`: turbulent
  at 1.6 (seeds 1, 3, 8, 11, 17, 22), 0.625 (2, 11) and 2.4 (5), plus
  monumental 5 and 27, ornamental 3 and atmospheric 1.
- **Other compositions ignore `storm`.**
- **Unknown model raises.**
- **Hierarchy and cap.** For seeds 1–8 at three aspects: the focal is the
  tallest visible wave and at most 0.5 frame heights; no wave is deeper than
  0.66.
- **Plan draws are fixed** across aspect and density.
- **Per-wave streams.** Dropping one crowd wave leaves every other wave's
  ops byte-identical.
- **Foam and engraving controls** change no wave size, position or body.
- **Determinism.**

### 12.6 Commands

```bash
python experiments/turbulent/tools/sheet.py experiments/turbulent/r1/sheet_1.6_v2.jpg 1.6 finished '{"storm":"v2"}'
python experiments/turbulent/tools/sheet.py experiments/turbulent/r1/sheet_0.625_v2.jpg 0.625 finished '{"storm":"v2"}'
python experiments/turbulent/tools/stats.py 1.6 '{"storm":"v2"}' v2       # and '{}' v1; 0.625, 2.4
python experiments/turbulent/tools/pairs.py experiments/turbulent/r1/pairs_1.6.jpg 1.6 3,8,9
python experiments/turbulent/tools/pairs.py experiments/turbulent/r1/pairs_0.625.jpg 0.625 11,10,25
python experiments/turbulent/tools/timing.py
python -m ukiyo.cli --comp turbulent --seed 8 --set storm=v2 -W 2400 -H 1500 -o tur8_storm.png
```

## 13. Round 2: depth, free lips, lead on visible height (`storm=v2`, 2026-12-11)

Still experimental and off by default. `storm=v1` and the default stay
byte-identical to `d4f0d5a` (fixture tests). Phase 1 plan values are
unchanged: the new draws come last in the plan stream.

### 13.1 What changed

- **Middle ground** (`storm.py`, `MID_*`).
  - **Count and depth:** 2–4 waves (2: 8 seeds, 3: 12, 4: 10) at depth
    0.66–0.80, between the crowd (≤ 0.66) and the horizon.
  - **Size:** 0.5–0.9 of the focal, times perspective, so they shrink with
    distance.
  - **Placement:** x at least 0.14·A apart when possible; 15% lean against
    the wind.
  - **Stage:** always *cresting* (short spilling lip, white crest). Building
    swells were tried there first and read as whale backs or islands, so
    they were rejected.
  - The rows beyond 0.80 carry no waves; nothing plunging lies past 0.66
    (tested).
- **Free lip for the focal** (`compose._storm_wave`). The focal now takes
  monumental's hero rules via `section_over(..., hero=True, view_min=0.62)`:
  tip clearance above the sea plane, trough section, and the tip held at
  ≥ 0.62 local height (monumental's `tip_view` caps at 0.65). The back
  length cap (1.3) from Phase 1 stays. Others keep `hero=False`, each under
  its own key `("storm", id)`.
- **Lead on visible height.** After scaling, any wave whose visible height
  (crest minus its waterline, or minus the frame bottom when lower) exceeds
  the focal's / `STORM_LEAD` (1.45) is shrunk to that cap. This covers the
  companion, which Phase 1 capped only by scale.
- **Portrait leader:**
  - the width cap now applies to the footprint above the waterline
    (`STORM_FOOT = 0.85·A`) instead of Phase 1's cap on the wave scale (≤ 0.4·A).
    That cap, not the height range, was what kept the Phase 1 leader small.
    The drawn height range was lowered to 0.22–0.30 (was 0.26–0.38) to stop
    the overshoot below;
  - median focal scale is 0.36 (0.31–0.41); v1's s11 reference is 0.29,
    with an 85%-wide footprint;
  - a first try at 0.30–0.42 overshot (median scale 0.44, the focal filling
    the frame).
- **Lip inside the frame.** The focal (and the companion with it) is shifted
  so its lip end stays within 6% of the frame edges. Its back may still be
  cut.
- **Companion gap.** A companion on the focal's back side starts at least
  0.12 focal scales past the focal's footprint (`STORM_GAP`).
- **Meta and tests.** `sc.meta["storm"]["waves"]` now also records each
  wave's footprint span.

### 13.2 Measurements

**Arches.** Tool: `experiments/turbulent/tools/arch.py`. The metric is the
focal's lip tip height above its waterline, as a share of its visible
height; 0 means the tip sits on the water (a bridge). It is stricter than
the eye: Phase 1 lips that look free still score about 0.3.

| aspect | model | median | min | seeds < 0.35 | seeds < 0.25 |
|---|---|---|---|---|---|
| 1.6 | Phase 1 | 0.30 | 0.06 | 29 / 30 | 10 / 30 (s3, 7, 9, 10, 12, 15, 19, 21, 25, 26) |
| 1.6 | round 2 | 0.54 | 0.39 | 0 / 30 | 0 / 30 |
| 0.625 | Phase 1 | 0.32 | 0.28 | 29 / 30 | 0 / 30 |
| 0.625 | round 2 | 0.56 | 0.49 | 0 / 30 | 0 / 30 |

There were no solver failures in either set.

By eye (`r2/arches_before.jpg`, `r2/arches_after.jpg`), the bridges the
review named (s5, s9, s24, partly s14) now hang free. s24's crest is still
somewhat ∩-rounded.

**Hierarchy and spacing.** Tool: `stats.py`, seeds 1–30, default
parameters; size is visible height, as in §12.2. The Phase 1 rows are
copied from §12.2.

| aspect | model | waves (in frame) | focal height, median / max | largest / 2nd, median (min) | seeds ≥ 1.4 | largest / 3rd | x spacing CV, median | seeds CV ≥ 0.6 |
|---|---|---|---|---|---|---|---|---|
| 1.6 | v1 | 9 (7.5) | 0.22 / 0.28 | 1.17 (1.01) | 4 / 30 | 1.40 | 0.31 | 0 / 30 |
| 1.6 | Phase 1 | 7 (6) | 0.33 / 0.41 | 1.69 (1.27) | 25 / 30 | 2.40 | 0.98 | 29 / 30 |
| 1.6 | round 2 | 10 (9) | 0.33 / 0.41 | 1.68 (1.45) | 30 / 30 | 2.45 | 0.93 | 30 / 30 |
| 2.4 | v1 | 10 (9) | 0.25 / 0.31 | 1.22 (1.00) | 7 / 30 | 1.52 | 0.33 | 0 / 30 |
| 2.4 | Phase 1 | 8 (7) | 0.33 / 0.41 | 1.68 (1.27) | 25 / 30 | 2.24 | 0.93 | 30 / 30 |
| 2.4 | round 2 | 11 (10.5) | 0.33 / 0.41 | 1.66 (1.45) | 30 / 30 | 2.21 | 0.98 | 30 / 30 |
| 0.625 | v1 | 6 (4) | 0.22 / 0.32 | 1.43 (1.00) | 17 / 30 | 1.99 | 0.28 | 0 / 30 |
| 0.625 | Phase 1 | 5 (4) | 0.18 / 0.20 | 1.89 (1.44) | 30 / 30 | 3.46 | 0.60 | 15 / 30 |
| 0.625 | round 2 | 8 (7) | 0.26 / 0.30 | 2.44 (1.54) | 30 / 30 | 3.57 | 0.74 | 23 / 30 |

- **Lead.** Every seed now leads by ≥ 1.45 on visible height. The cap is
  binding (some wave exactly at it) in 6 of 30 seeds at 1.6 and 1 of 30 at
  0.625.
- **Portrait.** The focal is taller than both Phase 1 and v1 (median 0.26
  against 0.18 and 0.22).
- **Wave count.** It rises by the 2–4 middle-ground waves.
- **Companion gap** at 1.6 and 0.625:
  - 11 of 30 seeds have a companion on the focal's back side (s2, 5, 6, 7,
    8, 9, 10, 14, 23, 27, 28);
  - in all 11 the companion overlapped the focal's footprint and was pushed
    out, so each ends exactly at the minimum gap (0.12 focal scales);
  - the plan's drawn offset therefore never matters on that side (§13.4).

**Timing.** Tool: `timing.py`, build only, seeds 1–10, sequential, same
machine (arm64, repo `.venv`). Output: `r2/timing.json`.

| aspect | v1 mean / max (s) | round 2 mean / max (s) | Phase 1 mean / max (s) |
|---|---|---|---|
| 1.6 | 0.82 / 1.04 | 0.80 / 0.94 | 0.66 / 0.75 |
| 0.625 | 0.50 / 0.57 | 0.65 / 1.01 | 0.40 / 0.46 |

The middle-ground waves and the larger portrait focal cost about 0.15–0.25 s
per build. That is still under the 1.6 s budget.

### 13.3 Images

In `experiments/turbulent/r2/`:
- **Sheets, seeds 1–30:** `sheet_1.6_v2.jpg` and `sheet_0.625_v2.jpg`
  (round 2). The v1 and Phase 1 sheets are in `r1/`.
- **Matched pairs, three columns** (storm=v1 | Phase 1 | round 2):
  - `pairs_1.6.jpg`: s3, s5, s8, s9, s24;
  - `pairs_0.625.jpg`: s10, s11, s25;
  - sources in `pairs_src/`.
- **Arches:** `arches_before.jpg`, `arches_after.jpg`.

Observations, by inspection (judgements):
- **Depth.** Small white crests now sit between the crowd and the horizon
  in most seeds (s3, s8, s24 pairs; the 1.6 sheet), and the eye steps back
  through them. The far rows themselves are still the v1 scallop lattice.
- **Lips.** s5, s9 and s24 now hang free over a trough instead of bridging
  to the next wave. s24's focal and companion still meet crest to crest:
  read as one event, but close.
- **Portrait.** The leader carries the frame better than Phase 1 (s10,
  s11). s11 is still not as strong as v1's pair of near breakers.

### 13.4 Failures and open issues

1. **Middle ground at distance.** At thumbnail size the middle-ground crests
   are small white marks. Some look pasted on the lattice rows: no
   agitated sea or aerial fade yet ties them in. This is expected to
   improve with the sea phase. It is not measured.
2. **Companion gap is binding in all 11 back-side seeds.** Every back-side
   companion sits at exactly 0.12 focal scales. The plan's `dx` range is
   effectively too small on that side. A follow-up could draw the gap
   itself, e.g. 0.12–0.4.
3. **Arch metric versus the eye.** The metric measures height, not
   openness. A tip that is high but close to the focal's own face (a
   closed ring) would still pass. No such case was seen in the 60 seeds,
   but none was searched for either.
4. **Portrait leaders that read as tents** (s19, s20 on the sheet): the
   larger scale makes the symmetric plunging silhouettes more visible.
5. **Still open from Phase 1:** slab under small crowd waves (§12.4.3),
   lattice and crest strips, building stage quiet. These belong to the
   next phase (agitated sea, crest whitecaps, slab_fix for storm).

**Decisions made without guidance:**
- the middle ground is always cresting;
- a footprint-based width cap (`STORM_FOOT`) replaced the body-width cap;
- the companion is shifted together with the focal when the lip is kept
  inside the frame;
- the visible-height cap shrinks waves rather than moving them back.

### 13.5 Tests (`tests/test_storm.py`, 32)

New since Phase 1:
- **Lead on visible height.** Every other wave's visible height is at most
  the focal's / 1.45, for seeds 1–12 at 1.6, 0.625 and 2.4.
- **Middle ground.** 2–4 waves, depth within `MID_D`, all cresting, each
  smaller than the focal; nothing plunging beyond the crowd.
- **Companion gap.** Back-side companions keep ≥ 0.12 focal scales from the
  focal's footprint (30 seeds × 2 aspects; at least 3 cases seen).
- **Free lip.** For s3, 5, 9, 10, 14, 24 and 25 at 1.6 and 0.625, the focal
  tip is ≥ 0.35 of its visible height above its waterline.

The depth test now allows `MID_D[1]` for middle-ground waves. The `storm=v1`
fixture tests and the per-wave stream test pass unchanged.

### 13.6 Commands

```bash
python experiments/turbulent/tools/sheet.py experiments/turbulent/r2/sheet_1.6_v2.jpg 1.6 finished '{"storm":"v2"}'
python experiments/turbulent/tools/sheet.py experiments/turbulent/r2/sheet_0.625_v2.jpg 0.625 finished '{"storm":"v2"}'
OUT=experiments/turbulent/r2 python experiments/turbulent/tools/stats.py 1.6 '{"storm":"v2"}' r2   # and 0.625, 2.4
python experiments/turbulent/tools/arch.py 1.6 '{"storm":"v2"}' after   # 'before' run at fa86401; and 0.625
python experiments/turbulent/tools/render_set.py . experiments/turbulent/r2/pairs_src r2   # 'p1' from a fa86401 checkout renders v1 and Phase 1
OUT=experiments/turbulent/r2 python experiments/turbulent/tools/timing.py
python -m pytest tests/test_storm.py -q
```

## 14. Sea phase: agitated sea, whitecaps, breakers in their rows (`storm=v2`, 2026-12-11)

Still experimental and off by default. These stay byte-identical:
- `storm=v1` and the default, to `d4f0d5a`;
- monumental, ornamental and atmospheric (fixture tests);
- `storm=v2 storm_sea=v1`, to round 2 at `f24d8f2` (new fixture
  `tests/fixtures/storm_r2_digests.json`, 9 cases).

### 14.1 What changed

- **Agitated sea** (`seafield.sea_field(..., agitation, wind)`).
  `agitation = 0`, which monumental uses, runs the same code and draws as
  before. With `agitation > 0`:
  - wavelength × (1 − 0.5·ag);
  - chirp 1.5× stronger and 1 + 2.5·ag times faster along the row;
  - crest sharpness reduced less with depth, plus 0.1·ag;
  - crest heights jittered crest to crest (factor range 0.6−0.35·ag to
    1.4+0.05·ag, frequency × (1 + ag));
  - non-dominant rows' role factor raised toward 1 (more rows carry
    weight); dominant rows' lowered toward 1;
  - amplitude capped at (1.6 − 0.9·ag) row spacings, so a peak standing
    over its neighbours does not read as a hill;
  - envelope: 2–4 maxima, 40% narrower, floor × (1 − 0.5·ag); far rows
    flattened half as much;
  - groups of 2–4 rows.

  Storm passes `agitation = 0.55 + 0.35·energy` (0.76 at the defaults;
  `--set agitation=…` overrides), amplitude scale `0.025 + 0.045·energy`,
  sharpness 0.45–0.75, 9 + 8·density rows, and its own streams
  `(seed, "tur", "sea", …)`.
- **Whitecaps instead of the crest strips** (`seafield._whitecaps`, private
  generator per row). On the near and middle rows:
  - **Selection:** the humps that actually stand up, ranked by real crest
    height and taller than 0.35 of the row amplitude. Share
    `ag × (0.75 dominant | 0.5 other) × foam`, falling with depth; at most
    4 per near row and 3 per middle row.
  - **Each whitecap** is the existing crest fringe (`seamarks.fringe`,
    finger width 0.45·h), one-sided: from the crest down the wind side
    only, within 0.32 of the local wavelength (never past the trough). The
    lit edge (`seamarks.lit_edge`) sits on the front slope below it.
  - **Foam streaks:** in 55% of whitecaps, 1–3 broken pale streaks trail
    down the back slope, upwind.
  - **Spray:** on near rows, a short row of 5–9 droplets blown downwind off
    the crest, at most 2 per row.
  - **Far rows** (0.6–0.85): broken flecks fading out by `FAR_D`.
  - **Removed under agitation:** the old fringe/fleck accents, and the
    dark key-line crest treatment, which becomes the lit edge (a dark line
    on a lone peak reads as a hill outline).
- **One wind.** Waves travel toward −`dirn` on the canvas: with `dirn = 1`
  the lip lies at −x. The rain already fell that way. Whitecaps, streaks
  and spray now use `wind = −dirn`.
  - Pre-existing, not changed: sea=v2's fringe accent and middle strokes
    (monumental) take +`dirn` from `dir_bias`, so they spill against the
    hero's travel. v1's crest caps do the same (§5.1, "fingers point back
    and up").
- **Breakers sit in the water.** Every storm wave is registered with the
  rows (`compose._sea_reg`, which now takes the wave's `vy`):
  - the focal as `main` (trough in front of its face, no raise in its
    span);
  - the companion as `twin`;
  - crowd and middle ground as `far`: shoulder, and with `slab_fix` (on in
    `water=v2`) `trim_breaker` fades and tapers their lower body into the
    row behind, and `slab_rise` applies when a skirt stands over another
    wave.
- **Aerial fade.** Breakers fade with their rows (`seafield.fade_of(d)`,
  now a module function), not at 0.7× of it. Building swells fade at 0.6×
  of it: their lit plain body faded fully reads paler than the rows, as a
  pale hill (s9).
- **Companion gap drawn.** The plan draws 0.12–0.4 focal scales (`COMP_GAP`;
  one draw appended last, so every earlier plan value is unchanged). A
  companion on the focal's back side is placed at exactly that gap.
- **Portrait leader.** It takes monumental's hero back from its own stream
  `(seed, "tur", "wave", "focal", "lean")`, so its geometry stream is
  consumed as before:
  - `back_flat` 0.55–0.75, `shoulder` 0.55–0.8, `ramp_pow` 3–5;
  - `face_lean` −0.35–0.05;
  - lift at least 0.3–0.55.

  The result is a flat back rising concave into a high shoulder, leaning
  forward, instead of a straight back mirroring the face (the tent).
- **Switch:** `storm_sea=v2` (default under `storm=v2`) | `v1` (round 2's
  rows, fade, minimum gap and portrait back; byte-identical, tested).

### 14.2 Iterations (what was tried and rejected)

1. **Steeper crests (+0.25·ag sharpness) on the plain envelope.** Far rows
   became evenly spaced spikes: a sawtooth lattice. Fixed with crest-height
   jitter, a faster chirp and less added sharpness.
2. **Whitecaps ranked by envelope.** Most sat on flat stretches or behind
   the focal, and read as flags lying on the water. Now ranked by real
   crest height.
3. **First size (h = 0.18–0.28 of the local amplitude).** 3–5 px at 1.6;
   invisible.
4. **Dark key line on lone chop peaks:** read as hill outlines. Replaced by
   the lit edge under agitation.
5. **A white mass.** I tried a crescent offset along the normal, then
   vertically, with a scalloped lower edge. On peaked chop it read as a
   white sail, then as snow caps on mountains. It was also more than the
   brief's "existing pieces". Rejected.
6. **The plain fringe over both flanks:** a white Λ, read as a gull.
   Rejected for the one-sided fringe with smaller fingers (final).

### 14.3 Measurements

**Hierarchy and arches** (`stats.py`, `arch.py`, seeds 1–30). Unchanged
from round 2 apart from small shifts:

| aspect | focal height median | largest / 2nd median (min) | seeds ≥ 1.4 | arch median (min), seeds < 0.35 |
|---|---|---|---|---|
| 1.6 | 0.33 | 1.68 (1.45) | 30 / 30 | 0.54 (0.39), 0 |
| 0.625 | 0.26 | 2.46 (1.60) | 30 / 30 | 0.53 (0.49), 0 |
| 2.4 | 0.33 | 1.66 (1.45) | 30 / 30 | — |

The portrait focal's visible height is unchanged (median 0.26). With the
hero back it is broader and leans, so it reads larger on the sheet.

**Sea marks** (`seastats.py`, seeds 1–30, min / median / max per seed):

| aspect | ops | whitecaps | streaks | spray rows | far flecks | dips | shoulders |
|---|---|---|---|---|---|---|---|
| 1.6 | 1735 / 2305 / 3015 | 2 / 7.5 / 17 | 0 / 7.5 / 16 | 0 / 1 / 4 | 0 / 3 / 6 | 15 / 24 / 30 | 7 / 8 / 9 |
| 0.625 | 1152 / 1476 / 1827 | 1 / 4 / 13 | 0 / 3 / 15 | 0 / 1 / 2 | 0 / 3 / 6 | 17 / 20.5 / 27 | 5 / 6 / 7 |

Many whitecaps are hidden behind breakers drawn later; the counts are
drawn marks, not visible ones. Ops per seed fall by about 25% against
round 2 (sheet labels: 2.5–3.8k before at 1.6), mostly from the v1 crest
caps.

**Timing** (`timing.py`, build only, seeds 1–10, sequential, same machine,
arm64, repo `.venv`; `r3/timing.json`):

| aspect | storm=v1 mean / max (s) | round 2 (`storm_sea=v1`) | this round |
|---|---|---|---|
| 1.6 | 0.80 / 1.04 | 0.93 / 1.11 | 1.14 / 1.70 |
| 0.625 | 0.57 / 0.64 | 0.71 / 0.84 | 0.77 / 0.94 |

- The mean is within the 1.6 s budget; the slowest seed at 1.6 (1.70 s) is
  over it.
- Round 2 timed 0.80 s at 1.6 in §13 and 0.93 s here, so same-machine
  noise is about ±15%.
- The extra cost is the shapely work of slab_fix, registration and the
  fringe foam.

### 14.4 Images

In `experiments/turbulent/r3/`:
- **Sheets, seeds 1–30:** `sheet_1.6_v2.jpg`, `sheet_0.625_v2.jpg`.
- **Matched pairs** (storm=v1 | round 2 | this round): `pairs_1.6.jpg`
  (s3, s8, s9, s24) and `pairs_0.625.jpg` (s10, s11, s25); sources in
  `pairs_src/`, with v1 and round 2 from `r2/pairs_src/`.
- **Native crops, round 2 | this round** (2400×1500 and 1000×1600 renders
  in `crops/`):
  - `crop_middle_s8.jpg`, `crop_middle_s3.jpg`: middle-ground breakers in
    their rows;
  - `crop_slab_s25.jpg`: the slab case.
- **Baseline portrait leaders** (s19, s20, s25 at round 2):
  `base/portrait_19_20_25.jpg`.

Observations, by inspection (judgements):
- **Upper field.** No longer scallops or crest strips, at either aspect: a
  hazy chop of uneven peaks whose height and spacing vary along each row.
- **s25 slab.** Fixed: the crowd wave rises out of its row; the rectangle
  under it is gone (`crop_slab_s25.jpg`).
- **Middle-ground breakers** now sit in their rows (the row in front
  covers their base) but recede strongly. At the row's fade their body
  nearly matches the misty rows, so they read by their key line and lip,
  close to a ghost (`crop_middle_s8.jpg`). On the sheet several are hard to
  find (s3, s9).
- **Whitecaps** read at native size as foam spilling down the front of a
  crest. At sheet size they are small accents, which is restrained, as
  asked.
- **Portrait leaders** s19 and s20 no longer read as tents. s29 and s3 at
  0.625 still have a fairly straight back.

### 14.5 Failures and open issues

1. **Middle ground recedes too far.** This is the trade-off of fading with
   the rows; the key line stays dark (key block), so they read as
   outlines. Options: a slightly darker body for breakers at depth
   (another fade law), a lighter key line with depth, or larger middle
   waves. Not done; it changes what was asked ("not at 0.7× the rate").
2. **Whitecaps can look alike.** Neighbouring whitecaps on one row can look
   alike (s14: three similar marks), and at sheet size many are too small
   to count.
3. **Mountains in the middle field.** Some middle rows still show broad
   isolated peaks that read as distant mountains (s9, s22 portrait).
4. **Pale swell (s9 left).** The crowd swell is softer than before but
   still a pale mass.
5. **Timing:** the slowest seed is over 1.6 s (mean within budget).
6. **One wind, not quite:** 15% of the crowd still leans against the wind
   (`AGAINST`, Phase 1). Their own spray follows their lip, so it goes
   against the rain. Kept, as an approved plan feature; flagged.
7. **Not done:** spent waves as a foam patch with streaks (§11), aerial
   detail ramps (§7), and monumental's reversed fringe direction (14.1,
   pre-existing).

**Decisions made without guidance:**
- whitecaps are fringe-based and one-sided, with no added white mass;
- the dark crest key line becomes the lit edge under agitation;
- building swells fade at 0.6× the row rate;
- `storm_sea` switch and `agitation` parameter added (`--set` only; no
  studio control yet);
- the agitation default is 0.55 + 0.35·energy.

### 14.6 Tests (`tests/test_storm.py`, 47)

New since round 2:
- `storm_sea=v1` equals round 2 (9 cases);
- an unknown `storm_sea` raises;
- the agitated sea is in use, with wind = −`dirn` and whitecaps instead of
  the fringe accent;
- `agitation=0` gives the plain sea;
- breakers fade as their rows (building at 0.6×);
- crowd and middle ground are trimmed into their rows (s25 portrait; none
  with `slab_fix=0`), and trough dips are present;
- the companion gap lies within `COMP_GAP` and varies;
- the foam test now also checks that the sea rows' fills do not move.

### 14.7 Commands

```bash
python experiments/turbulent/tools/sheet.py experiments/turbulent/r3/sheet_1.6_v2.jpg 1.6 finished '{"storm":"v2"}'
python experiments/turbulent/tools/sheet.py experiments/turbulent/r3/sheet_0.625_v2.jpg 0.625 finished '{"storm":"v2"}'
python experiments/turbulent/tools/render_set.py . experiments/turbulent/r3/pairs_src r3
python experiments/turbulent/tools/one.py experiments/turbulent/r3/crops/1.6_s8_r3.png 1.6 8 2400 1500   # '_r2' from f24d8f2
OUT=experiments/turbulent/r3 python experiments/turbulent/tools/stats.py 1.6 '{"storm":"v2"}' r3     # and 0.625, 2.4
python experiments/turbulent/tools/arch.py 1.6 '{"storm":"v2"}' r3
python experiments/turbulent/tools/seastats.py 1.6                                                  # and 0.625
OUT=experiments/turbulent/r3 python experiments/turbulent/tools/timing.py
python -m ukiyo.cli --comp turbulent --seed 8 --set storm=v2 -W 2400 -H 1500 -o tur8_storm.png
python -m ukiyo.cli --comp turbulent --seed 8 --set storm=v2 --set storm_sea=v1 -o tur8_round2.png
```

## 15. Tuning round: contrast, rounder crests, more white (`storm=v2`, 2026-12-12)

The brief, after the sea-phase review:
- the storm read quieter than round 2 (hills in mist, s3 and s9);
- less haze on the near and middle rows;
- no mountain-range peaks; surface marks on near rows;
- much more white: whitecaps on most near and many middle crests, plus the
  spent-wave stand-in;
- middle-ground breakers fade at about 0.75 of the row rate, with their
  key line and bands;
- no spray against the wind.

All changes are under `storm=v2` with `storm_sea=v2` (the agitated sea,
`ag > 0`). `storm=v1`, `storm_sea=v1` (round 2) and monumental stay
byte-identical: the fixtures pass (§15.5).

### 15.1 What changed

**Haze** (`seafield.fade_of(d, aer, ag)`):
- Under agitation, the row fade is scaled by `HAZE_NEAR = 0.35` up to
  depth 0.45, then ramps back to the full fade by 0.85 (smoothstep), so
  only the far rows keep the full haze.
- With `ag = 0` the function is unchanged.
- The storm sea call uses `sharp=(0.0, 0.15)` (was 0.45–0.75).
- Light bokashi patches lose up to 75% of their alpha under agitation.
  The s9 "pale hill" was such a patch (confirmed by rendering with patches
  off), not the swell.

**Rounder, irregular rows:**
- Agitated rows are capped in steepness: amplitude ≤ `AG_STEEP = 0.18` ×
  wavelength. Profiling showed the triangles came from steepness
  (amp/λ ≈ 0.4), not from the sharpness term.
- The wavelength shortening is 0.35·ag (was 0.5·ag).
- The `+0.1·ag` sharpness bonus is removed.
- Under agitation, near rows also get the fine surface-line family
  (lines following the surface) that the middle rows had.
- The dark key crest stays replaced by the lit edge (sea phase).

**Whitecaps** (`_whitecaps`):
- Larger and more frequent:
  - per-row caps (10, 7), was (4, 3);
  - share of humps (1.0, 0.85), was (0.75, 0.5);
  - a hump qualifies at 0.1 of the row amplitude (was 0.35).
- Size now comes from the wavelength, not the capped amplitude:
  `h = clip(L·(0.14 + 0.1·E·u), 0.01, 0.06)·(1 − 0.55d)`.
  Fingers are 0.7·h wide, ×(1.4 − 0.7·d/MID_D): larger near, smaller far.
- Streaks are wider (stripe × (0.9 − 0.5d)).
- Far flecks are slightly larger and more frequent.
- **No whitecap on a breaker's hump** (`onwave`): a row's crest is masked
  where a registered breaker's body stands above it *and* the breaker's
  foot lies within `OW_K = 1` row amplitude above the crest. Otherwise
  the white sits on the wave body as a second lip.
  - The first version had no foot test. It masked up to 75% of the near
    rows (behind the focal), cutting visible whitecap area by a factor of
    3 (§15.2).

**Spent-wave stand-in** (`_spent`, new):
- On the first row drawn in front of each registered crowd, middle or
  companion breaker that has a lip (probability `SPENT_P = 0.75`), behind
  its back foot:
  - 2–4 low fringe lumps (`seamarks.fringe`) lying in the trough;
  - 2–4 broken streaks trailing upwind.
- Only existing vocabulary.
- Private stream `default_rng([mseed, 8, i])`: no other draws move.

**Fade of breakers** (`compose`):
- `STORM_FADE = (0.75, 0.6)`: breakers fade at 0.75× the agitated row
  rate, building swells at 0.6×.
- After `emit_wave`, the wave's key-layer ops (key line, band edges,
  foam key) are scaled in alpha by `1 − fade`. The key block prints in
  one ink using op alpha only, so this is the only way a key line fades.
- Building swells under the agitated sea:
  - get `flat_body` (the row tone, not a lit body);
  - are not trimmed: trimmed, a squashed swell takes the paler colour of
    the row behind, the s9 pale hill.

**Wind:**
- Crowd and middle waves leaning against the wind keep their lean.
- They are emitted with `spray = dots = 0`.
- Their remaining splash droplets (`tag == "spray"` dots, launched along
  the lean and falling from the lip) are filtered out of their ops after
  emission. This draws nothing.

**Labelling and cost:**
- Sea marks carry `op["mark"]` (whitecap, streak, spray, patch, fleck),
  used only by the visible-area measurement.
- Each breaker's top outline is cached per sea build (it was recomputed
  for every row). Digests are identical with and without the cache (8
  cases checked).

### 15.2 Iterations (what was tried and rejected)

- **Lower sharpness only:** rows stayed triangular; the cause was
  steepness (see above).
- **Amplitude-sized whitecaps:** after the steepness cap they shrank to
  specks. Changed to wavelength-sized.
- **Shorter near wavelengths** (more, smaller near humps): visible
  whitecap area fell from 2.0% to 0.68% and the near rows went flat.
  Reverted.
- **Colour-threshold coverage:** counted hazy far rows as white (the mist
  is close to the foam colour in edo and hiroshige). Replaced by the tag
  occlusion mask (§15.3).
- **`onwave` on the full body profile:** the body's flat tails along its
  base blanked whole near rows. Restricted to the hump.
- **`onwave` without a foot test:** masked 58–76% of the near rows on s8.
  Whitecap visible area on s3, 8 and 9 at 600 px:
  - 0.0071 (median) with the mask as it was;
  - 0.0241 with the mask off;
  - 0.0173 with the foot test (`OW_K = 1`; 0.5 and 2.0 gave similar masks
    on s8). Kept.

### 15.3 Measurements

**Visible white** (`coverage.py`, seeds 1–30, 600 px wide):
- Method: an occlusion mask. Ops counted as white are drawn white, every
  other op black, alpha kept, so marks hidden by later ops do not count.
  - "Foam" counts ops tagged foam or spray, plus labelled sea marks.
  - Each band's share is of that band's sea area: near d < 0.3, middle
    0.3–0.6, far > 0.6.
- Versions compared:
  - **v1:** `storm=v1`;
  - **r2:** `storm_sea=v1`, i.e. round 2;
  - **sea phase:** the worktree at 51ab39b;
  - **this round.**

Medians:

| aspect | version | foam | near | middle | far | whitecap marks |
|---|---|---|---|---|---|---|
| 1.6 | v1 | 0.058 | 0.086 | 0.075 | 0.013 | — |
| 1.6 | round 2 | 0.056 | 0.069 | 0.082 | 0.014 | — |
| 1.6 | sea phase | 0.036 | 0.021 | 0.065 | 0.010 | — |
| 1.6 | **this round** | **0.067** | **0.083** | **0.100** | 0.012 | 0.029 |
| 0.625 | v1 | 0.063 | 0.102 | 0.079 | 0.016 | — |
| 0.625 | round 2 | 0.061 | 0.053 | 0.102 | 0.018 | — |
| 0.625 | sea phase | 0.045 | 0.015 | 0.089 | 0.013 | — |
| 0.625 | **this round** | **0.076** | **0.074** | **0.123** | 0.015 | 0.031 |

This round's sea marks, as a share of the sea area (median, 1.6 /
0.625):

| mark | 1.6 | 0.625 |
|---|---|---|
| whitecap | 0.029 | 0.031 |
| spent patch | 0.0016 | 0.0014 |
| spray rows | 0.0018 | 0.0012 |
| streaks | 0.00002 | 0.00005 |
| far flecks | ≈ 0 | ≈ 0 |

What this shows:
- Visible white is now above round 2 at both aspects (+19% and +25%).
- Near rows are 4× the sea phase. At 1.6 they are above round 2; at 0.625
  they are above round 2 but below v1.
- Streaks and flecks are visible but small marks: hairline at 600 px.

**Hierarchy and arches** (`stats.py`, `arch.py`, seeds 1–30): unchanged
from §14.

| aspect | lead median (min) | seeds ≥ 1.4 | arch median, seeds < 0.35 |
|---|---|---|---|
| 1.6 | 1.68 (1.45) | 30 / 30 | 0.544, none |
| 0.625 | 2.46 (1.60) | 30 / 30 | 0.531, none |

**Timing** (build only, seeds 1–10, same machine, arm64, repo `.venv`).
**Not measured on a quiet machine:** another project's job held about 3
cores (load average 5–8) throughout.
- Absolute times are inflated: v1 at 1.6 read 0.81–1.97 s mean, against
  0.80 s in §14.
- `timing.py`, repeated: `r4/timing1/`, `r4/timing2/`.
- `cputime.py` (process time and wall time, configs interleaved per
  seed, two runs; `r4/cputime.json`):

| aspect | run | v1 mean / max (cpu s) | round 2 | this round |
|---|---|---|---|---|
| 1.6 | 1 | 1.19 / 1.46 | 1.32 / 1.66 | 1.72 / 2.38 |
| 1.6 | 2 | 1.31 / 1.73 | 1.31 / 1.82 | 1.66 / 2.62 |
| 0.625 | 1 | 0.89 / 1.55 | 1.04 / 1.38 | 1.29 / 2.14 |
| 0.625 | 2 | 0.85 / 1.19 | 1.00 / 1.37 | 1.18 / 2.17 |

- The same-run ratio of this round to v1 at 1.6 is 1.27–1.45× (mean),
  against 1.43× in §14, so the round did not add measurable cost after
  the profile cache.
- Scaling the loaded maxima by the v1 load factor (about 0.64) gives
  roughly 1.5–1.7 s for the slowest seed at 1.6.
- **The budget (max ≤ 1.6 s on a repeat run) is not verified.** It needs
  a re-run on a quiet machine.
- Remaining cost is the sea phase's shapely work: `trim_breaker` /
  `_clamp_poly`, `slab_rise` (`make_valid`) and the foam unions.

### 15.4 Images

In `experiments/turbulent/r4/`:
- **Sheets, seeds 1–30:** `sheet_1.6_v2.jpg`, `sheet_0.625_v2.jpg`.
- **Pairs** (round 2 | sea phase | this round): `pairs_1.6.jpg` (s3, s5,
  s8, s9, s24) and `pairs_0.625.jpg` (s10, s11, s25). Sources are in
  `pairs_src/` (`_r3` = sea phase, `_r4` = this round) and
  `r2/pairs_src/` (`_r2`).
- **Native crops**, 2400×1500 renders in `crops/`, three-way:
  - `crop_middle_s8.jpg`, box (600, 330, 1800, 930);
  - `crop_s9.jpg`, box (0, 700, 1200, 1300), lower left.

Observations, by inspection (judgements):
- **Contrast.** The near and middle field keeps deep tone; the haze sits
  on the last rows only. The "hills in mist" reading of s3 and s9 is
  gone on the sheet.
- **Crest shape.** Rows read as rounded, irregular chop, not stacked
  triangular peaks. Near rows carry surface lines. The s9 lower-left
  field shows rolling rows with lines, no flat dark ridges and no pale
  hill.
- **White.** Visible across the near and middle rows on every sheet
  tile; the sea reads busier than round 2 at sheet size.
- **Middle-ground breakers** (s8 crop) keep body tone and their key line
  is light with the body: no outline over a ghost.
- **Spent patches** read at native size as low foam with short streaks
  behind breakers; at sheet size they merge with the whitecaps.

### 15.5 Failures and open issues

1. **Whitecaps as separate white shapes.** Many near whitecaps read as
   isolated white crescents ("clouds", "fish") sitting on the row, not as
   a crest breaking (s8 crop; s10, s11 portrait lower right). They are
   one-sided fringes on a rounded hump; the crest line itself does not
   turn white. Possible next steps:
   - seat the white lower on the front slope with a lit run along the
     crest;
   - vary their shape;
   - fewer, larger, more ragged marks near.
2. **Similar repeats.** Same-size whitecaps on one row still look alike.
3. **s9 dark patch.** The middle swell at the left of the crowd wave
   shows a dark wedge with dots above it (`crop_s9.jpg`). It was already
   present in the sea phase; not investigated.
4. **Timing not verified** on a quiet machine (§15.3).
5. **Streaks and flecks** are below sheet-size visibility (as measured).
6. **The `onwave` foot test** (`OW_K`) is a heuristic. A whitecap can
   still sit near a breaker's foot when that breaker stands more than one
   row amplitude behind.
7. **Against-wind waves lose all droplets**, including those falling from
   their own lip.

**Decisions made without guidance:**
- `HAZE_NEAR = 0.35` and the 0.45–0.85 ramp;
- the steepness cap 0.18;
- building swells: `flat_body`, untrimmed, faded at 0.6×;
- the `onwave` mask with its foot test;
- spent patches on 75% of lipped crowd, middle and companion breakers;
- all droplets dropped for against-wind waves.

### 15.6 Tests (`tests/test_storm.py`, 51)

Changed:
- breakers fade at `STORM_FADE` × the agitated row fade;
- the trim test excludes building swells.

New:
- the haze applies to the far rows only;
- the key line fades with the body (s3, s8, s9);
- no spray dots on against-wind waves (seeds 1–12, at least one such
  wave);
- spent patches, whitecaps and streaks are drawn (seeds 1–8).

Runs:
- full suite: `r4/pytest_full.log`, 304 passed (before the profile cache
  was added);
- `test_storm.py` after it: `r4/pytest_storm_after_cache.log`.

### 15.7 Commands

```bash
python experiments/turbulent/tools/sheet.py experiments/turbulent/r4/sheet_1.6_v2.jpg 1.6 finished '{"storm":"v2"}'
python experiments/turbulent/tools/sheet.py experiments/turbulent/r4/sheet_0.625_v2.jpg 0.625 finished '{"storm":"v2"}'
python experiments/turbulent/tools/render_set.py . experiments/turbulent/r4/pairs_src r4      # _r3 from the 51ab39b worktree
python experiments/turbulent/tools/pairs3.py experiments/turbulent/r4/pairs_1.6.jpg 1.6 3,5,8,9,24
python experiments/turbulent/tools/pairs3.py experiments/turbulent/r4/pairs_0.625.jpg 0.625 10,11,25
python experiments/turbulent/tools/one.py experiments/turbulent/r4/crops/1.6_s8_r4.png 1.6 8 2400 1500 '{"storm":"v2"}'
python experiments/turbulent/tools/coverage.py 1.6 '{"storm":"v2"}' r4 "" 600              # v1: '{"storm":"v1"}'; r2: storm_sea=v1
OUT=experiments/turbulent/r4 python experiments/turbulent/tools/stats.py 1.6 '{"storm":"v2"}' r4
OUT=experiments/turbulent/r4 python experiments/turbulent/tools/arch.py 1.6 '{"storm":"v2"}' r4
OUT=experiments/turbulent/r4/timing1 python experiments/turbulent/tools/timing.py
python experiments/turbulent/tools/cputime.py 2
python -m ukiyo.cli --comp turbulent --seed 8 --set storm=v2 -W 2400 -H 1500 -o tur8.png
```

## 16. Whitecaps as breaking crests (`storm=v2`, 2026-12-12)

The brief, after the tuning-round review: whitecaps read as separate white
objects (clouds, sheep, fish) lying on the rows (s15, s25–28 landscape;
s10, s11 portrait). Asked for:
- **shape:** white that is part of the crest, elongated along the crest
  line, with the row's line running into it;
- **edges:** ink on the leading (lower) edge only; the trailing edge tears
  into short streaks or spray; no closed outline;
- **holes:** no enclosed dark spots;
- **variety:** short breaks, longer runs and fragments, with the largest
  near ones capped;
- **coverage:** visible white within ±20% of the tuning round.

All changes are under `storm=v2` with the agitated sea. `storm=v1`,
`storm_sea=v1` and monumental stay byte-identical (fixtures, §16.5).

### 16.1 Diagnosis

Native crops of the tuning round (`r5/crops/*_r4.png`) show the causes:
- Each whitecap was a `seamarks.fringe`: a closed, ink-rimmed mound
  seated *above* the row line, plus 2–4 hooked claws.
- The claws' curls read as fish and sheep, and the space inside each curl
  is the enclosed dark spot (s10, s11).
- The closed rim makes each mark an object on the row, not part of it.

### 16.2 What changed

**New mark `seamarks.crest_break`.** The white lies along one crest
stretch, from just behind the crest down the wind side:
- **Body:** one simple polygon.
  - Its top edge is the row line itself, crowned slightly toward the
    front (up to 0.24 h), so the line runs into the white.
  - Its lower edge spills down the front face in 2–5 uneven tongues
    (|sin|^1.5 plus a small ripple), sheared forward by 0.4 of the local
    depth, so the foam slides downwind on a moving face.
  - Depth profile: a thin start at the crest, the mass toward the front, a
    short rounded end.
- **Ink:** one one-sided stroke under the lower edge only, tapering at
  both ends. There is no ink on the top or the ends, so there is no
  closed outline.
- **Torn trailing edge:** the upwind end tears into 2–4 short dashes
  trailing down the back slope, lower and thinner the further they go.
  Near crests get 0–3 droplets downwind off the front.
- No claws, cuts or even-odd paths, so no holes.

**In `_whitecaps`:**
- The fringe is replaced by `crest_break`; the lit front slope stays.
- **Variety** (`WC_KIND = (0.4, 0.7)`): short break (40%, length
  0.5–0.65 L), long run (30%, 0.8–1.1 L, 0.75 depth), or fragments (30%,
  2–3 pieces with gaps, shrinking downwind, only the last one torn).
  L is the local half-wavelength.
- **Placement:** back ≤ 0.1·length (≤ 0.08 L), front ≤ 0.9·length
  (≤ 0.95 L). Long runs carry the foam down the front into the trough,
  along the row line.
- **Size:** band depth `h = clip(L·(0.08 + 0.05·E·u), 0.004,
  WC_HMAX = 0.032)·(1 − 0.5d)`, and **long and thin:** h ≤ length /
  `WC_ASP` (7), fragments ≤ piece length / 6. This proportion cap is what
  keeps the largest near ones from reading as objects. The old fringe's
  claws were up to about 0.06 wide, at about 3:1.
- The back-slope streaks and the near spray rows are kept. Spray rows
  keep their previous size, computed as in the tuning round, not from
  the thinner band.

**Spent-wave patches** (`_spent`):
- They used the same claw fringe and showed the same defects, so their
  lumps are now flat, untorn `crest_break`s (lift 0.3, depth 0.8·h).
- This goes slightly beyond "whitecaps only". **Decision made without
  guidance**; trivially revertible.

The non-agitated sea's fringe accent (`seamarks.fringe`) is unchanged.

### 16.3 Iterations

1. **Band on the crest** (top edge the line, symmetric over the peak):
   read as snow caps at native size.
2. **Front-weighted band with vertical tongues:** better, but the tongues
   hung like icicles.
3. **Front lifted off the line by 0.3 h:** made a pointed white blade, an
   object again. Reduced to 0.12 h.
4. **Proportion:** bands at about 3–4:1 still read as blobs (s15, s11).
   Thin bands (≥ 7–8:1) read as the crest line breaking. Coverage then
   fell (foam −30% on 6 seeds). Recovered with longer runs into the
   trough and a slightly deeper cap, not by thickening.
5. **Proportion cap 8 → 7, spray rows back to their old size:** this
   brought portrait from −22% to −19%.

### 16.4 Measurements

**Visible white** (`coverage.py`, seeds 1–30, 600 px; occlusion mask as
in §15.3). Values are min / median / max:

| aspect | | foam | near | middle | far | whitecap marks |
|---|---|---|---|---|---|---|
| 1.6 | tuning round | 0.041 / 0.067 / 0.105 | 0.083 | 0.100 | 0.012 | 0.029 |
| 1.6 | **this round** | 0.034 / **0.057** / 0.087 | 0.064 | 0.093 | 0.011 | 0.019 |
| 0.625 | tuning round | 0.049 / 0.077 / 0.120 | 0.074 | 0.124 | 0.015 | 0.031 |
| 0.625 | **this round** | 0.038 / **0.062** / 0.097 | 0.041 | 0.119 | 0.014 | 0.017 |

Median visible foam is −15% at 1.6 and −19% at 0.625: inside ±20%, both
at the low side. The loss is in the near rows (−23%, −45%). The thin
bands carry less white than the claws did, and portrait near rows have
few humps. Middle and far rows hold.

**Timing** (build only, seeds 1–10, arm64, repo `.venv`). The other
project's job was idle; load average about 3–4 from the desktop:

| aspect | `timing.py` run 1 v1 / v2 mean, max (s) | run 2 | best of 3 per seed (`timing_best3.json`) |
|---|---|---|---|
| 1.6 | 0.83 / 0.98, max 1.25 | 0.99 / 1.06, max 1.30 | v1 0.94 / v2 1.19, max 1.42 (s1) |
| 0.625 | 0.51 / 0.73, max 0.93 | 0.58 / 0.78, max 0.97 | v1 0.54 / v2 0.78, max 0.96 |

- The maximum is ≤ 1.6 s on the repeat run (1.30 s) and in the best of 3
  (1.42 s).
- `cputime.py` (configs interleaved, `r5/cputime.json`) gave higher
  maxima (1.78 / 2.06 s at 1.6) while load fluctuated. v1 moved with it
  (0.92 → 1.28 s mean), so these are load, not the generator.
- Load rose to 6.6 at the end of the best-of-3 run.

### 16.5 Images

In `experiments/turbulent/r5/`:
- **Sheets, seeds 1–30:** `sheet_1.6_v2.jpg`, `sheet_0.625_v2.jpg`. The
  tuning round's are in `r4/`.
- **Portrait pairs** (tuning round | this round): `pairs_0.625.jpg` (s10,
  s11, s25). Sources are in `r5/pairs_src/` and `r4/pairs_src/`.
- **Native crops of near whitecaps, before | after:**
  - `crop_1.6_s15.jpg`, `crop_1.6_s26.jpg`, `crop_1.6_s27.jpg` (2400×1500
    renders);
  - `crop_0.625_s10.jpg`, `crop_0.625_s11.jpg` (1000×1600).
  - The renders are in `crops/` (`_r4` before, `_r5` after).

Observations, by inspection (judgements):
- The white now lies along the crest lines and the row lines run into it.
  At sheet size, it reads as crests breaking across the near and middle
  field. No claws, sheep or fish; no enclosed dark spots in the named
  cases (s10 lower left, s11 lower right).
- Ink sits only under the white.
- The torn dashes are small; at sheet size the trailing ends read as the
  band thinning out.
- Variety reads as a mix of short breaks, long runs and broken pieces.

### 16.6 Failures and open issues

1. **Uniform ribbons.** Some long runs read as even white ribbons along a
   row (s11 middle row, s26 crop right). Possible fixes: break long runs
   more often, or vary their depth more along the length.
2. **Near rows carry less white** than the tuning round (portrait
   −45%). The total is inside ±20% only because the middle rows hold.
3. **Twisting strokes.** A few ink strokes (2 of 91 in three scenes) and
   the lit slope band (pre-existing) self-intersect slightly at sharp
   turns. They are filled non-zero, so the twist opens no hole, but they
   are not valid polygons.
4. **Torn dashes and droplets** are below sheet-size visibility.
5. **Spent patches changed** with the whitecaps (§16.2): a decision made
   without guidance.

### 16.7 Tests (`tests/test_storm.py`)

New:
- `crest_break` on a synthetic crest, both winds:
  - the white is one valid polygon without holes;
  - its top edge is the row line, within 0.3 h;
  - there is exactly one ink stroke, all of it below the row line;
  - torn dashes or drops exist;
- an untorn `crest_break` draws two ops;
- in real scenes (s10, s11 at 0.625; s15 at 1.6), every whitecap op is a
  plain fill and every white polygon is valid.

Full suite: `r5/pytest_full.log`, 308 passed (20 min), after the last code change.

### 16.8 Commands

```bash
python experiments/turbulent/tools/sheet.py experiments/turbulent/r5/sheet_1.6_v2.jpg 1.6 finished '{"storm":"v2"}'
python experiments/turbulent/tools/sheet.py experiments/turbulent/r5/sheet_0.625_v2.jpg 0.625 finished '{"storm":"v2"}'
OUT=experiments/turbulent/r5 python experiments/turbulent/tools/coverage.py 1.6 '{"storm":"v2"}' r5 "" 600     # and 0.625
python experiments/turbulent/tools/one.py experiments/turbulent/r5/crops/1.6_s26_r5.png 1.6 26 2400 1500 '{"storm":"v2"}'
python experiments/turbulent/tools/one.py experiments/turbulent/r5/crops/0.625_s11_r5.png 0.625 11 1000 1600 '{"storm":"v2"}'
OUT=experiments/turbulent/r5/timing1 python experiments/turbulent/tools/timing.py                          # twice
OUT=experiments/turbulent/r5 python experiments/turbulent/tools/cputime.py 2
python -m ukiyo.cli --comp turbulent --seed 26 --set storm=v2 -W 2400 -H 1500 -o tur26.png
```

## 17. Ribbon tweak and promotion (2026-12-12)

### 17.1 Ribbon tweak (396a821)

The brief: long whitecap runs read as even ribbons (s11 portrait middle
row, right of the s26 crop). Changes:
- **Run profile:** the band depth varies along the run, through
  `crest_break(wmul=...)`. It is heaviest at the break (a Gaussian bump at
  0.2–0.4 of the run from upwind) and thins to `RUN_W = (0.3, 1.05)`
  × h at the ends.
- **Gaps:** 0–2 per run, weighted toward 1, each 4–8% of the run long.
  Each piece is its own `crest_break`; only the upwind piece tears.
- **Run length:** capped at 0.75–0.95 L (was 0.8–1.1).
- **Short breaks:** get the same profile, milder (`BREAK_W = (0.5, 1.1)`).
- **Whitecaps stop short of each other on a row**, with a gap of at
  least 0.12 L.
  - The s11 ribbon was in fact two whitecaps on neighbouring crests
    touching (x 0.25–0.415 and 0.373–0.595 at depth 0.55). A clipped run
    becomes a break.
- **Self-crossing bodies:** a white body whose sheared lower edge crosses
  itself on a tight curve is repaired to the outline of its largest valid
  piece (`seamarks._simple`), so no white carries a hole. Found by the
  hole test on s10.

Evidence in `experiments/turbulent/r6/` (native, before 69fb253 | after):
`crop_0.625_s11.jpg`, `crop_1.6_s26.jpg`. Coverage, seeds 1–30
(`r6/coverage_r6_*.json`), median foam:
- 1.6: 0.0564, against 0.0565 in §16;
- 0.625: 0.0601, against 0.0622 (−3%).

By inspection (judgement): s11 now shows two separate whitecaps of varying
depth with a gap; s26 runs vary in depth and break into pieces.

Tests:
- the depth profile scales the band;
- whitecaps on one row do not overlap (s11 portrait);
- the hole test passes again after the repair.

### 17.2 Promotion

- **Preset:** `storm="v2"` is added to the water=v2 preset
  (`compose.WATER`). Turbulent v2 now draws the storm over the agitated
  sea by default.
- **Reproduction:** `storm=v1` reproduces the earlier turbulent v2
  (`d4f0d5a`). Those digests equal the turbulent entries of the slab
  promotion fixture, so the turbulent generator did not change between
  them. `water=v1` keeps `storm=v1`; other compositions ignore `storm`.
- **Seed break:** this changes every turbulent v2 seed. It is documented
  in the README (seed-break notes and Earlier galleries).

Fixtures and tests:
- `v2_digests.json` is regenerated (`tests/make_fixtures.py v2`). Only
  `turbulent:3` and `turbulent:8` change; the revision is recorded as
  "storm promotion (396a821 + storm=v2 in water=v2)".
- The historical reproduction tests for turbulent cases now pass
  `storm=v1`, as earlier promotions added `slab_fix=0`:
  - `test_sea.py::test_sea_v1_reproduces_v2_before_the_sea_promotion`;
  - `test_layouts.py::test_layout_classic_reproduces_v2_before_layouts`;
  - `test_lip_join.py::test_v2_with_lip_join_off_reproduces_earlier_v2`.
- In `test_storm.py`:
  - `storm=v1` equals `d4f0d5a`, and the default equals it for the other
    compositions;
  - the default equals `storm=v2`, `storm_sea=v2`;
  - water=v1 resolves no storm (v1).

Validation:
- **`prototypes/stability_check.py`** (`promo/stability_check.txt`): every
  silhouette difference is 0.0000, turbulent s8 included (dots, bands,
  fringe, engraving, foam).
- **120-case robustness** (`tools/robustness.py --n 30`, 4 intentions ×
  30 seeds, seeds 16–30 with the variation table;
  `promo/robustness/`):
  - Turbulent by inspection: no broken or empty tiles across energy 0.25
    / 0.95, foam 0.2 / 1.0, scale 0.3 / 1.0, intricacy, fringe, chaos 0.9,
    curl and crest 0.9, and the sumi, storm, night and sekka palettes.
  - The other intentions are byte-identical by fixture.
- **Full suite:** `promo/pytest_full.log`, 312 passed (20 min).

### 17.3 Curated 06–08

The current seeds were rendered under the new default at their curated
sizes (`promo/curated/`). Candidates come from the 30-seed sheets at 1.6
and 2:3 (`promo/sheet_1.6.jpg`, `promo/sheet_0.667.jpg`; curated 08 is
1600×2400, 2:3, not 0.625).

Assessment by inspection (judgements):
- **06 s8** (2400×1500, edo): strong. Two leaders and a crowd with white
  across the near and middle field, three middle-ground breakers, rain.
  Keep.
- **07 s3** (2400×1500, edo): strong. Clear leader, crowd on both sides,
  rain, an open middle field with whitecaps. Keep.
- **08 s11** (1600×2400, hiroshige): the weakest of the three, not
  clearly weak. The leader is large at lower left, the crowd and middle
  ground are readable, but the middle band is fairly empty and one large
  near whitecap (lower right) comes close to a slab. Proposed: keep. If a
  swap is wanted, the portrait candidates are s19 (hiroshige, one
  monumental leader), s23 (hiroshige, leader with companion) and s26
  (hiroshige, a dense crowd).

Regeneration waits for review of these picks.

**Decision (review, 2026-12-12).** Keep 06 (s8) and 07 (s3). Swap 08 to s26,
rendered at full size first, falling back to s10 if s26 was weak:
- **s26** at 1600×2400 (`promo/curated/turbulent_s26_1600x2400_v2.jpg`),
  judged weak (judgement): the leader's back and the crowd swell behind
  it read as two dark hills, the middle third is mostly empty rows, and
  at lower right a large flat whitecap and a line of round blobs read as
  objects. Not used.
- **s10** at 1600×2400 (`promo/curated/turbulent_s10_1600x2400_v2.jpg`),
  judged strong: a leader at lower right with a companion at left, a
  crowd at depth, middle-ground breakers, rain and white across the
  field. A long white run behind the leader's lip at right is a minor
  flaw. Used: curated 08 is now `08_turbulent_s10` (1600×2400).

### 17.4 Gallery regeneration (turbulent only)

`tools/gallery.py` gains a composition filter (`contact turbulent`,
`proofs turbulent`, `hires turbulent`). A filtered `hires` run replaces
only its own rows in `hires/timing.md`.

Regenerated:
- curated 06 (s8), 07 (s3) and 08 (s10), with their params JSON. The JSON
  records `storm: "v2"`. `08_turbulent_s11` is removed; it remains at
  `gallery-pre-storm`.
- `proofs/proof_turbulent_3`;
- `contact/contact_turbulent` and `contact/aspects_turbulent`;
- `hires/hires_turbulent_s8_5760x3600` preview and JSON (the PNG is not
  tracked), and its timing row.

The other compositions' gallery files are untouched. The old set is at
the tag `gallery-pre-storm` (b3c4e49).

```bash
python tools/gallery.py curated 6,7,8
python tools/gallery.py proofs turbulent
python tools/gallery.py contact turbulent
python tools/gallery.py hires turbulent
```

## 18. Polish round: `curl_clip` (2026-12-12, branch `polish`)

Part of a four-fix polish round. Each fix has its own setting and all are off
by default: `curl_clip` (here), `fringe_root` and `patch_light` (SEA.md §14),
`hole_round` (ASSESSMENT.md §15). This section also holds the round's
overall checks.

### 18.1 Problem

In curated 08 (turbulent s10, 2/3), a long whitecap run on the row just
behind the leader shows through the opening under its curl. It reads as a
ribbon threaded through the wave.

### 18.2 Rule (`curl_clip=1`)

- **Opening.** `seafield.curl_opening(wv)` is the region under the lip in
  the breaker's local frame. It starts at the lip tip and follows
  `wv.inner` (the lip underside, then the face) until the face passes back
  under the tip's x. The vertical chord back up to the tip closes it. It
  comes only from the breaker's geometry, with no draws, and is `None`
  for a wave without an overhang.
- **Visibility.** The storm callback tags each breaker's ops with
  `brk=id`; this is metadata only, and the digest ignores it. Once the sea
  is drawn, `seafield.curl_clip` checks each whitecap or spent-wave patch
  fill on a deeper row drawn before the breaker. Its visible part is its
  area inside the opening, minus every opaque `swell`, `body` or `sea` fill
  drawn after it.
- **Drop.** If that visible area exceeds `CURL_MIN` = 4e-5 frame-heights²
  (about 90 px² at 1500 px high), the whole mark is dropped. All its ops
  go: white, ink and drops. They share a `mark_id`, which `_mark` now
  records; this is also metadata only.
- **Why drop rather than clip.** `curl_clip=2` (comparison only) cuts the
  opening out of those fills instead. On s10 that leaves two
  straight-edged stubs under the claws, at the chord
  (`experiments/polish/fix1/s10_crop_m2.png`). Rejected.
- **Out of scope.** Streaks are not in the rule (the task names whitecaps
  and patches). They are counted below for reference.

### 18.3 Counts

Turbulent seeds 1–30 (`experiments/polish/curlcount.py`,
`fix1_counts.txt`). "Before" means marks visible in some opening in
`main`'s scene; "after" means the same detector re-run on the clipped
scene.

| aspect | whitecaps before | patches before | seeds affected | after | breakers with an opening | streaks in an opening (not in the rule) |
|---|---|---|---|---|---|---|
| 1.6 | 92 | 10 | 29/30 | 0 / 0 | 248 | 25 |
| 0.625 | 49 | 4 | 27/30 | 0 / 0 | 210 | 4 |

- **Where.** Most hits are at the leader's curl: 69 of 117 (mark, breaker)
  pairs at 1.6 and 40 of 61 at 0.625, measured with the earlier 2e-6
  threshold.
- **Size.** The median visible area is about 1,500 px² at 1500 px high.
- **Threshold.** Raising `CURL_MIN` from 2e-6 to 4e-5 removed only the
  specks: 1.6 went from 98 to 92 whitecaps.

### 18.4 Cost: coverage

Visible whitecap area is the median share of the sea area, from
`coverage.py`, `OUT=experiments/polish/cov`.

| aspect | main | curl_clip=1 |
|---|---|---|
| 1.6 | 0.0184 | 0.0143 |
| 0.625 | 0.0162 | 0.0129 |

- **Loss.** Visible whitecap area falls about 20%. Total visible white
  falls from 0.0568 to 0.0525 at 1.6, and from 0.0601 to 0.0583 at 0.625.
- **Why so much.** A dropped run also loses its parts outside the opening.
  On s14 at 1.6, the sea just right of the leader's claws is emptier
  (`fix1/s14_1.6_crop_before_after.png`).
- **Possible next step.** If the loss matters, a later round could shorten
  a run to end before the opening, rather than dropping it. That would
  need new geometry in `_whitecaps`, which this round does not touch.

### 18.5 Images (inspected)

- `experiments/polish/fix1_s10_crop_before_after.png`: curated 08's leader,
  1600×2400 native crop. The run in the cavity and its drops are gone, and
  the opening shows plain sea.
- `fix1/s10_crop_m2.png`: the rejected cut variant.
- `fix1/s14_1.6_crop_before_after.png`, and `fix1/cmp_*.png` (modes 0, 1
  and 2 on s14 and s3 at 1.6, and on s14 and s8 at 0.625).
- `probe_s10.png`: the openings (red) and the marks found in them (blue),
  on the flat proof.

### 18.6 Overall checks for the round

- **Sheets** (`experiments/polish/overall/`): `{monumental,turbulent}_{1.6,0.625}_{main,on}.jpg`,
  30 seeds each. "On" is `curl_clip=1 fringe_root=1 hole_round=1
  patch_light=0`, using the patch recommendation in SEA.md §14.
  Monumental uses the default `layout=auto`.
- **Sheets viewed.** Only the turbulent 1.6 pair. At sheet size it is
  nearly identical; a few whitecaps near leaders are gone (s14, s24).
  The other three pairs were rendered but not viewed side by side.
- **Byte-identity.** `tests/test_polish.py::test_all_settings_off_is_main`
  compares against `tests/fixtures/pre_polish_digests.json`, made from a
  `main` worktree at da03628. It covers all four compositions at 1.6 and
  0.625 (16 cases) and checks both the default and the settings given
  explicitly off.
- **Isolation tests.** Each setting changes only its own ops, with no other
  op differing and no draws. `curl_clip` changes only whitecap and patch
  marks, `fringe_root` only foam, and `patch_light` only band gradients.
  `hole_round` changes only foam and keeps hole counts.
- **Timing** (`experiments/polish/timing.txt`): geometry only, best of 3,
  serial, Apple arm64, Python 3.12.

  | case | main (s/seed) | all on (s/seed) |
  |---|---|---|
  | turbulent 1.6 | 1.151 | 1.176 |
  | turbulent 0.625 | 0.840 | 0.860 |
  | monumental 1.6 | 1.314 | 1.335 |
  | monumental 0.625 | 0.494 | 0.500 |

  That is +1–2%.

```bash
python experiments/turbulent/tools/one.py out.png 0.6667 10 1600 2400 '{"curl_clip":1}'
python experiments/polish/curlcount.py
OUT=experiments/polish/cov python experiments/turbulent/tools/coverage.py 1.6 '{"curl_clip":1}' clip
python experiments/polish/sheet.py out.jpg turbulent 1.6 finished '{"curl_clip":1,"fringe_root":1,"hole_round":1,"patch_light":0}'
python -m ukiyo.cli --comp turbulent --seed 10 -W 1600 -H 2400 --set curl_clip=1 -o proof.png
```

### 18.7 Review and promotion (2026-12-12)

- **Review.** Accepted: `curl_clip=1`, `fringe_root=1` and `patch_light=0`.
  Rejected: `hole_round`; its code is removed (ASSESSMENT.md §15).
- **Preset.** `water=v2` gains `curl_clip=1 fringe_root=1 patch_light=0`.
- **Reproducing earlier v2 images.** At the promotion: `--set curl_clip=0
  --set fringe_root=0 --set patch_light=1`, checked against
  `tests/fixtures/pre_polish_digests.json` (made from `main` at `da03628`).
  **Since the 2026-12-13 cleanup** (SEA.md §14.4), `patch_light` and the
  light-patch drawing are gone. Turbulent and monumental output from before
  the polish round is reproduced from the tag `gallery-pre-polish` (a
  worktree), not by setting. `curl_clip=0` and `fringe_root=0` still turn
  those two fixes off.
- **Other reproduction tests.** `tests/test_slab.py`'s `slab_fix=0`
  reproduction now also passes these three settings. The `sea=v1` and
  `storm=v1` reproductions don't reach the new code.
- **Fixture.** `v2_digests.json` is regenerated. Monumental 1, 5 and 12 and
  turbulent 3 and 8 change. Monumental 22, ornamental 3 and atmospheric 1
  are identical.
- **Gallery.** The previous gallery is tagged `gallery-pre-polish`
  (`da03628`). Only images whose pixels change are regenerated; see the
  commit message.
