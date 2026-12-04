# Composition variety for monumental: layout archetypes

Design note, 2026-12-04, branch `composition`. Status: **proposal, no generator
code yet.** Scope: `compose.monumental` only. Water geometry, foam, bands,
palettes, the finish and the other three compositions are out of scope.

## 1. Problem

Every monumental seed draws the same picture with different numbers
(`compose.monumental`, main @ cf3c390):

| decision | current rule (landscape / portrait) | stream |
|---|---|---|
| direction | coin flip | `mon/layout` |
| horizon `yh` | 0.22–0.34 / 0.30–0.42 (always low) | `mon/layout` |
| hero base `y0` | −0.10…0.02 (always just below the frame bottom) | `mon/layout` |
| hero size `S` | ≈ frame height, capped at 0.62·A / 0.95·A | — |
| hero x | 56–72 % of the width toward the travel side (60–72 % if A ≥ 2.2); 72–82 % in portrait | `mon/layout` |
| accent | sun 55 % and island 70 %, both centred on the open space in front of the lip | `mon/accent` |
| planes | 1 + 3·density·A far breakers on the far rows; optional twin behind; 0–2 foreground waves (echo under the lip) or solo swell / foot_cover | `mon/waves` |

So the hero is always one size, always rooted at the frame bottom, always
fully in frame, always in the same third, with the same low horizon and the
accent in the leftover space. The curated 01–05 montage
(`experiments/lipjoin/curated_mon_after.jpg`) shows five near-identical
arrangements. ASSESSMENT §6 rank 2 and BACKLOG W02 name this as the main
remaining gap now that v2 water is solid.

## 2. Principle

A seed chooses one **archetype**: a small set of layout rules for horizon,
hero scale/placement/cropping, depth planes and focal accent. Water geometry
is still built by the same `breaker`/`Wave` path with the v2 rules; an
archetype only changes *where and how large* things are and which planes
exist. Archetypes are original arrangements built from general principles
(off-centre mass, overlap in depth, a second focal point, strong cropping),
not copies of any specific print's layout. In particular I propose **not**
placing a mountain inside the curl, since that is the signature of one
famous print.

## 3. Proposed archetypes

Four, with `classic` kept as one of them. For Phase 2 I suggest prototyping
**close**, **framed** and **far** (§5).

### 3.0 `classic`: the current layout

Unchanged code path. `layout=classic` must reproduce current v2 byte for
byte (checked against `tests/fixtures/v2_digests.json`).

### 3.1 `close`: close-up wall

The hero is so near that the frame cuts it. Only the curl, the lip and part
of the face are in frame; the back and the foot run off the edge or the
bottom. The sky is a wedge beyond the lip, and spray and foam carry the
picture.

* **Existing pieces:** hero via `breaker(hero=True)`, foam, spray, sea rows
  (only a strip of them shows), `_sun_off_hero`.
* **New pieces:**
  * A **crop rule**: choose the scale `S` (about 1.4–2.2× classic) and the
    position so that the lip tip and the whole curl stay inside the frame
    with a margin. The frame may cut only the back and the face. This is a
    deterministic search on deep-copied streams, the same pattern as
    `_foot_cover` (build, measure the tip/curl bbox, adjust).
  * `back_max` must not shorten the back to fit the frame here, since the
    back is meant to leave the frame. Pass a large `back_max` for this
    archetype only.
* **v2 rules:**
  * `tip_view`: easy to satisfy, because the waterline is off-frame and the
    tip sits high. Keep it.
  * `foot_cover`: the foot is off-frame, so the exposure check finds nothing
    and adds nothing. No change needed.
  * `sun_hero`: the open sky is small, so the sun is often moved or dropped.
    Prefer no sun (accent probability low), or a sun placed deliberately
    beyond the tip (see 3.4).
  * Trough: hidden below the frame. Irrelevant.
* **Aspect ratio:**
  * Portrait suits it best (a tall wall, the curl at the top).
  * Landscape: the wall fills about 60 % of the width, with a sky wedge
    beside it.
  * Ultrawide (≥ 2.2): the wall stays at roughly frame-height scale (no
    taller) and the remaining width becomes open sea with distant breakers
    and land. Without that, the picture becomes one huge empty wedge.
* **Risks:**
  * At 2× scale the foam LOD and spray density are seen larger than they
    were tuned for. The claws may look coarse, and the engraving may look
    sparse on a body that now fills the frame.
  * This is the archetype most likely to expose texture-scale weaknesses.

### 3.2 `framed`: hero framed by a nearer wave

Three planes:
* a large **near wave** at one side, partly cut by the frame;
* the **hero** in the middle distance, smaller than classic and placed in
  the space the near wave opens;
* the far rows behind them.

This is the strongest frame type the brief cites from Nami (I have not seen
Nami's output; this follows the description in the brief). It is also the
clearest way to show depth.

* **Existing pieces:** `breaker` for both waves (the near wave sampled as a
  hero for its mass, with its own section key), `section_over` (both waves
  get a trough), `_unpeek`-style occlusion test, `_echo_x` logic (the near
  wave hides the hero's foot).
* **New pieces:**
  * A **near-wave plan kind** (`frame`, depth about 0.03, drawn last) with
    its own stream key.
  * A **relation check** between the two silhouettes:
    * the hero stays at least about 70 % visible;
    * no tangency, so the two outlines either overlap clearly or keep a gap
      of at least a lip thickness;
    * the near wave's crest never touches the hero's lip tip.
    The placement search (x shift, then scale) works on copied streams, the
    same pattern as `_unpeek` and `_foot_cover`.
  * The near wave should travel the same way as the hero, or opposite for a
    converging pair. The direction comes from the archetype stream.
* **v2 rules:**
  * `tip_view`: applies to the hero as now, measured at its deeper sea
    level, so its tip is higher relative to its own height. The near wave
    is exempt.
  * `foot_cover`: usually unnecessary, since the near wave covers the foot.
    Keep the check as a fallback.
  * `sun_hero`: extend the avoided silhouettes to include the near wave
    (add its depth to `hero_depths` in this path only), so the sun is placed
    in the gap between the two waves.
  * Trough: the near wave's trough is in frame and partly visible. This is
    the first archetype that can actually show a trough, which ASSESSMENT §9
    lists as still open.
* **Aspect ratio:**
  * Landscape: the near wave in one lower corner, the hero toward the
    opposite third.
  * Portrait: stack them vertically. The near wave fills the bottom about
    40 %, cut by both side edges, and the hero sits above it against a
    higher horizon.
  * Ultrawide: near wave at one end, hero at centre-left, land at the far
    end.
* **Risks:**
  * Two big foamed waves compete for attention. The near wave may need
    lower foam intricacy (it is cut by the frame anyway) so the hero keeps
    the focus.
  * Overlap tests on the real silhouettes cost one more hero build, about
    0.3–0.5 s per seed.

### 3.3 `far`: small hero against a large sea

A **high horizon** (0.55–0.72, sea-dominant, in the manner of Hiroshige's
seascapes). The hero is seen from farther away: depth 0.30–0.45, height
0.25–0.45 of the frame, standing on its own sea row with near rows in front.
Distant land or a headland on the horizon is the secondary focus.

* **Existing pieces:** `sea_rows` with `callback` (the hero is inserted
  between rows at its depth, so rows in front cover its foot naturally),
  `_row_y`, `_mon_base`, `SEA.land`, far breakers, the twin.
* **New pieces:**
  * Base the hero on its row (the `_mon_base` rule for far/twin) instead of
    `y0`.
  * A near-row treatment: one or two broad foreground swells (the existing
    solo-swell builder at a larger scale) so the bottom of the frame is not
    a flat field of rows.
* **v2 rules:**
  * `tip_view`: as written, the tip must reach 0.8 of the way from its
    waterline to the horizon. With a high horizon and a small hero, that
    distance is several hero heights. The cap (0.65 local) then always
    binds and the rule stops meaning "toward the horizon". The rule exists
    because the claws read as landing on the rows behind. Here the rows
    behind are the intended backdrop. Proposal: in this archetype, measure
    the rule against the hero's own height (keep the cap and drop the
    horizon term). This is a per-archetype setting, not a change to
    `tip_view` itself.
  * `foot_cover`: rows in front cover the foot. Keep the check.
  * `sun_hero`: plenty of room in a smaller sky. Unchanged.
  * Trough: partly visible between rows. Same as classic.
* **Aspect ratio:**
  * Portrait: the strongest case (a tall sea field, small hero in the
    middle third).
  * Landscape: works.
  * Ultrawide: the hero gets lost, so raise its scale toward 0.45, add the
    twin with higher probability and put land at the opposite end.
* **Risks:**
  * **Biggest dependency.** The sea rows become the main area of the
    picture, and their regularity (BACKLOG W04, "scallop lattice") will
    show. If the rows read as a lattice, `far` should wait for W04 rather
    than be promoted on weak rows.

### 3.4 Not proposed as separate archetypes

These work better as **options inside an archetype**:

* **Hero placement (left, centre-left, right):** classic already mirrors by
  direction. Archetypes widen the range; for example `close` uses an edge
  position and `far` uses a centre-left anchor.
* **A focal accent placed in relation to the hero:** for every archetype,
  choose the sun/moon position from a small set of relations instead of
  "the centre of the leftover space":
  * on the line continuing the lip;
  * diagonally opposite the tip across the open space;
  * low over the horizon behind the far rows.

  Then let `sun_hero` fix collisions as now. Land similarly: on the side
  opposite the hero, not below the lip.
* **Diagonal recession:** hero near, twin and far breakers stepping away to
  a headland. This fits as a variant of `classic` (a twin plus land placed
  on one diagonal) and could be a fourth archetype later.
* **Boats and figures** (scale markers, ASSESSMENT §6): a new mark type with
  its own geometry and keyed stream. Valuable, but a separate task.
  Proposed for after the archetypes are accepted.

## 4. How a seed picks an archetype

* **New parameter `layout`:** `classic | close | framed | far | auto`. It
  is not part of the `water` preset, so the water revision and the layout
  stay independent.
* **Default:** `layout=classic` until review. `auto` is opt-in. When
  promoted, a change of default would be a documented seed break, recorded
  in the README the way `water=v2` was.
* **`auto` choice:** drawn from a **new keyed stream**
  `R.stream(seed, "mon", "archetype")`. One draw against weights that
  depend on the aspect ratio, which is a composition input (AGENTS.md).
  Starting weights:

  | aspect | classic | close | framed | far |
  |---|---|---|---|---|
  | portrait (A < 0.95) | 0.25 | 0.25 | 0.25 | 0.25 |
  | landscape | 0.35 | 0.20 | 0.30 | 0.15 |
  | ultrawide (A ≥ 2.2) | 0.35 | 0.10 | 0.30 | 0.25 |

  Because ratio is an input, the same seed can choose a different archetype
  in portrait than in landscape. That is intended. Rendering the same ratio
  at different pixel sizes keeps the same archetype.
* **Stream discipline:**
  * `classic` draws nothing from the new stream. The draw happens only when
    `layout=auto`.
  * Archetype-specific parameters come from the archetype's own sub-stream:
    `R.stream(seed, "mon", "archetype", name)`.
  * Existing streams (`mon/layout`, `accent`, `waves`, `geometry`, `rows`,
    `sky`, `solo`) keep their draw counts and order. An archetype **remaps**
    the same uniform draws into its own ranges; for example the horizon
    draw `u` becomes `0.55 + 0.17u` in `far`. So a seed keeps its
    direction, wave identities and row noise across archetypes, and only
    the arrangement changes. Draws an archetype does not use are still
    consumed and discarded.
* **Section keys:** today `section_over` is keyed by `(kind, plan index)`.
  That is traversal order, which AGENTS.md warns against. In the archetype
  path, new plan kinds get semantic keys (`("frame", 0)`), and the existing
  kinds keep theirs, so classic is not disturbed.

## 5. Phase 2 plan (after approval)

* **Prototype `close`, `framed`, `far`** behind `layout`, with `classic` as
  the default and as the byte-identical baseline.
* **Evidence:**
  * 30-seed sheets per archetype (forced) in landscape (1.6) and portrait
    (0.625), plus `auto` sheets.
  * Matched seed comparisons against `classic`.
  * A count of archetype choices under `auto` for seeds 1–30 per aspect.
  * Native crops of the risk areas: close-up foam scale, the frame/hero
    overlap, and the far rows.
  * A spot check at 2.4.
* **Measures:**
  * Validity and finiteness.
  * The crop rule: lip tip in frame.
  * Overlap and tangency for `framed`.
  * `sun_hero` outcomes.
  * Build time per seed against classic.
* **Tests:**
  * `layout=classic` equals the v2 fixture.
  * `auto` is deterministic.
  * The archetype stream does not perturb the other streams.
  * Non-monumental compositions are untouched.
* **Honest failure list** at review.

## 6. Decisions I would like from you

1. Are the three archetypes for Phase 2 right (close, framed, far), or
   should diagonal recession replace one?
2. `far` depends on the sea-row quality (W04). Should it be prototyped now
   and judged with that caveat, or deferred?
3. Should `tip_view` be adapted per archetype (§3.3), or kept as is, with
   `far` accepting shorter tips?
4. Are the `auto` weights in §4 acceptable as a starting point?

---

## 7. Decisions on the note (2026-12-04)

These decisions came from the user.

* **Phase 2 scope:** `close`, `framed` and `far`. Diagonal recession is a
  later candidate.
* **`far` timing:** prototyped now, and judged with the sea-row caveat. The
  report must say what the rows do wrong when they fill the frame (§8.5).
* **`tip_view` in `far`:** measured against the hero's own height. The tip
  must be at least `tip_view` × (crest − waterline) above its waterline. The
  existing 0.65 cap still applies.
* **`auto` weights:** a start only. Each archetype is evaluated forced on all
  30 seeds, in landscape and portrait, plus ultrawide for `framed` and `far`,
  next to `classic`. The user sets the weights after review.
* **Correction to `framed`:** the near element defaults to a large dark
  foreground swell with little foam that hides the hero's base, plus distant
  land for scale. A foamed near breaker is a rare option.

## 8. Phase 2 prototype (2026-12-04, branch `composition`)

### 8.1 What was built

* **Code:** `ukiyo/layouts.py` (new). One hook at the top of
  `compose.monumental`:
  * `layout` absent or `classic`: the existing code runs unchanged.
  * `layout=close|framed|far`: forces an archetype.
  * `layout=auto`: draws one from `R.stream(seed, "mon", "archetype")` with
    the weights of §4.
* **Defaults unchanged.** `layout` is not in `DEFAULTS` or the `water`
  preset, and is not exposed in the studio yet. Use
  `--set layout=<name>` on the CLI.
* **Recorded per build:** the chosen archetype and its resolved placement
  are stored in `sc.meta["layout_info"]`.
* **Streams:**
  * The archetype path draws the same values in the same order from
    `mon/layout`, `mon/accent` and `mon/waves`, and remaps them into its own
    ranges. Unused values are still drawn and discarded.
  * Archetype-only choices come from `("mon", "archetype", <name>)`.
  * The near element has its own stream, `("mon", "near")`.
  * The near breaker's section key is `("near", 0)`.
* **`close`:**
  * The hero is 1.4–1.9× the classic scale, the horizon 0.10–0.20 (portrait
    0.16–0.26).
  * **Crop rule,** fitted on replays of the geometry stream (the same
    pattern as `_unpeek`). The box from 0.3 local units ahead of the lip's
    forward-most point to 0.15 behind the crest, up to the foam crown, must
    fit inside the frame. The scale is reduced until it does, and the tip
    needs 0.25 of face below it in frame.
  * The base is never above the waterline.
  * The back runs off the frame, because `back_max` is not applied to this
    hero.
  * Foreground waves and the solo swell keep the classic hero's scale.
* **`framed`:**
  * The hero is 0.6–0.78× classic scale and stands on its own sea row in
    the middle distance.
  * A near swell hides the hero's base. It is 1.3–1.9 hero units wide, with
    its crest offset toward one side of the hero's foot. Its height is set
    so that its surface is at least `hc` over the hero's foot window: `hc` is
    0.11–0.19 in landscape and 0.16–0.26 in portrait. The crest is capped at
    `hc` + 0.10 (portrait + 0.14).
  * The near swell is drawn with little foam and no bands.
  * About 15 % of seeds get a foamed near breaker instead, whose back covers
    the foot.
  * Land is forced and 1.6× the classic size. The horizon is 0.34–0.46
    (portrait 0.44–0.56) and at least `hc` + 0.14.
* **`far`:**
  * The horizon is 0.55–0.68 (portrait 0.60–0.72).
  * The hero is 0.28–0.40 of the frame height (×1.15 in ultrawide; at most
    0.5·A wide) and stands on its row at depth 0.30–0.45. Far breakers are
    1.3× larger and kept behind the hero.
  * 70 % of seeds get a low near swell.
  * Land shows on 90 % of seeds, at 1.6× size.
  * The `tip_view` rule follows the decision in §7.

### 8.2 Invariants and tests

* **`layout=classic` reproduces current v2 byte for byte.** The classic code
  path is untouched. The existing v2 fixture tests pass, and so does
  `tests/test_layouts.py::test_explicit_classic_is_the_default`.
* **`auto` is deterministic.** A seed where `auto` picks `classic` is
  byte-identical to `classic`.
* **Other compositions:** turbulent, ornamental and atmospheric ignore
  `layout` (identical digests).
* **Validity:** every archetype builds finite geometry in landscape,
  portrait and 2.4. The lip tip is in frame, and `close` keeps its curl in
  frame.
* **`framed`:** the near element is a swell by default.
* **`far`:** the tip minimum is 0.65 with `tip_view=0.8` and lower with
  `tip_view=0`.
* **Totals:** 20 new tests; the full suite passes (149 tests).
* **`stability_check`:** 0 differing pixels in all 20 cases.

### 8.3 Evidence

All under `experiments/composition/` (git-ignored):

* **Sheets:** `sheets/sheet_<layout>_a<A>.jpg`, 30 seeds each with the
  robustness parameters (`tools/robustness.params_for`), finished, 450 px
  high:
  * `classic`, `close`, `framed` and `far` at 1.6 and 0.625;
  * `classic`, `framed` and `far` at 2.4.
* **Tiles and per-seed data:** tiles in `sheets/tiles/`; the per-seed
  `layout_info` is in `sheets/info_*.json`.
* **Matched comparisons:** `matched_landscape.jpg` and `matched_portrait.jpg`
  (seeds 1, 5, 8, 12, 20, 27 × classic/close/framed/far) and
  `matched_ultrawide.jpg` (seeds 1, 5, 12, 20 × classic/framed/far).
* **Metrics:** `metrics_<layout>_a<A>.json` and `metrics_summary.txt`.
* **`auto` counts:** `auto_counts.json`.
* **Timing:** `timing.txt`.
* **Native `far` renders for the row study:** `far_s3_2400.jpg` and
  `far_s20_2400.jpg`; `far_footcover_on_off.jpg` compares seeds 3, 12 and 27
  with `foot_cover` on and off.
* **Commands:**

  ```bash
  python experiments/composition/tools/sheet.py experiments/composition/sheets <layout> <aspect> 450
  python experiments/composition/tools/metrics.py <layout> <aspect>
  python experiments/composition/tools/matched.py 1.6 1,5,8,12,20,27 classic,close,framed,far out.jpg
  python -m ukiyo.cli --comp monumental --seed 5 -W 1600 -H 1000 --set layout=framed -o framed.png
  ```

### 8.4 Measurements (30 seeds each)

Automated measures. `hero vis` is the fraction of the hero above its
waterline and inside the frame that is not covered by later-drawn fills.
`foot exp` counts seeds where the v2 foot rule still finds an exposed foot
wider than 0.05.

| layout | A | finite / valid | tip in frame | tip above horizon | foot exp | hero vis (median / min) | S median | sun kept / moved / dropped |
|---|---|---|---|---|---|---|---|---|
| classic | 1.6 | 30 / 30 | 30 | 30 | 6 | 0.90 / 0.70 | 0.69 | 14 / 3 / 0 |
| close | 1.6 | 30 / 30 | 30 | 30 | 0 | 0.97 / 0.73 | 1.03 | 12 / 0 / 0 |
| framed | 1.6 | 30 / 30 | 30 | 0 | 0 | 0.73 / 0.60 | 0.47 | 17 / 0 / 0 |
| far | 1.6 | 30 / 30 | 30 | 0 | 29 | 1.00 / 0.99 | 0.32 | 17 / 0 / 0 |
| classic | 0.625 | 30 / 30 | 30 | 0 | 3 | 0.94 / 0.86 | 0.59 | 9 / 8 / 0 |
| close | 0.625 | 30 / 30 | 30 | 26 | 2 | 0.92 / 0.84 | 0.49 | 2 / 10 / 0 |
| framed | 0.625 | 30 / 30 | 30 | 0 | 1 | 0.66 / 0.50 | 0.40 | 17 / 0 / 0 |
| far | 0.625 | 30 / 30 | 30 | 0 | 30 | 1.00 / 1.00 | 0.31 | 17 / 0 / 0 |
| classic | 2.4 | 30 / 30 | 30 | 30 | 5 | 0.88 / 0.72 | 0.69 | 17 / 0 / 0 |
| framed | 2.4 | 30 / 30 | 30 | 0 | 0 | 0.72 / 0.58 | 0.47 | 17 / 0 / 0 |
| far | 2.4 | 30 / 30 | 30 | 0 | 30 | 1.00 / 0.99 | 0.36 | 17 / 0 / 0 |

* **`close` crop rule:** satisfied on 30/30 in both aspects.
  * Portrait is width-limited on 30/30: the curl cannot fit at more than
    about 0.5 scale.
  * Landscape is width-limited on 0/30; the vertical limit sets the scale.
* **`framed` near element:** a swell on 27/30 and a breaker on 3/30 (seeds
  10, 17, 21), the same seeds in every aspect.
* **`far` near swell:** present on 22/30.
* **Build time** (geometry only; arm64 Mac, NumPy 2.5.5; seeds 1–10 at 1.6,
  sequential):

  | layout | mean | max |
  |---|---|---|
  | classic | 0.85 s | 1.27 s |
  | close | 1.08 s | 1.32 s |
  | framed | 0.61 s | 0.86 s |
  | far | 1.68 s | 2.04 s |

  * `close` pays for 2–4 hero replays.
  * Most of `far`'s extra cost is `foot_cover`, which runs its full search
    and fails (§8.6).
* **`auto` choices** for seeds 1–30, with the provisional weights:

  | aspect | classic | close | framed | far |
  |---|---|---|---|---|
  | portrait | 7 | 7 | 9 | 7 |
  | landscape | 11 | 4 | 12 | 3 |
  | ultrawide | 11 | 3 | 9 | 7 |

  * The same uniform draw is used for every aspect, so choices correlate
    across ratios. That is intended.

### 8.5 What the sea rows do wrong when they fill the frame (input for W04)

Observed in the `far` sheets and the native 2400 px renders. These are visual
judgments.

1. **They read as stacked shingles.**
   * Every row is the same hump repeated at one wavelength across the full
     width.
   * Adjacent rows have nearly the same mid-blue tone, with a darker lower
     edge.
   * Spacing grows smoothly with depth, so the perspective is legible. But
     the field has no larger structure: no swell groups, no light patches, no
     darker troughs. It reads as an even texture or lattice.
2. **There is no crest structure.** Crests are a single dark outline with a
   few short white ticks. No row carries a white fringe or a break, so
   nothing in the field rhymes with the hero's foam.
3. **The rows ignore the waves.**
   * No row dips into a trough in front of the hero, or rises behind it.
   * The hero's face is cut off by a near-straight row edge, so it stands
     behind the row like a fence.
   * The v2 foot rule flags this on 29–30/30 `far` seeds, and `foot_cover`
     cannot fix it, because the cut is the row line itself.
   * The lip's impact foam then sits on that row line as a white blob
     (seeds 12, 27).
4. **Distant breakers sit on slabs.** Their body tails show as flat lighter
   rectangles extending beyond their row. This is barely visible at classic
   scale; with `far`'s 1.3× size it reads as pasted-on (seeds 12, 27; native
   crops).
5. **The near rows are as fine as the far ones.** They get larger in amplitude
   but not in drawing detail, so the bottom of the frame looks as busy as the
   middle and gives no near plane. The optional low near swell helps a little;
   at thumbnail size it shows as a faint lens.
6. **Aerial perspective is only a tone ramp.** There is no haze band, no
   change of line weight, and no loss of detail toward the horizon.

### 8.6 Failures and what is still wrong

* **Portrait `close` does not work.**
  * Under the crop rule the curl cannot fit a 0.625 frame at more than about
    0.5 scale. The hero comes out smaller than classic (median 0.49 against
    0.59), with a low horizon, so the picture is a small wave under a large
    sky: the opposite of a close-up.
  * Classic portrait already lets the lip foam run off the frame edge.
  * A portrait close-up would need a different rule, for example letting the
    frame cut the lip. That would break the crop rule.
  * Recommendation: weight 0 for `close` in portrait until that is decided.
* **Landscape `close` arches.**
  * About 10/30 read as an arch or bridge: seeds 2, 6, 8, 13, 18, 20, 21,
    24, 27, 28 (visual count). The back fills one side, and the lip, scaled
    up, reaches down toward the foreground waves on the other, closing the
    frame.
  * In about 8 seeds the crest outline runs along the frame top, because
    the crop puts the foam crown 0.03 below the edge.
* **`framed` in portrait** (visual judgment):
  * The near swell fills the lower half and reads as a dark hill or land in
    roughly half the seeds.
  * The swell's pale crest line (the v2 `solo_bands` treatment) reads as a
    road or contour.
  * In landscape and ultrawide the same swell reads as water and frames the
    hero, but it is still smooth and untextured.
* **The `framed` near breaker** (3/30) competes with the hero, as expected.
  It overlaps the hero's face in seeds 10, 17 and 21.
* **`framed` land** is forced and 1.6× size, but after the aerial fade it is
  barely visible at thumbnail scale, so it fails as a scale element.
* **The hero tip is below the horizon on screen** in every `framed` and `far`
  seed. This is by design in `far`. In `framed` the hero is lower and smaller
  than classic, so its curl reads against the sea rows rather than the sky.
  This is legible, but with less contrast.
* **`far`:**
  * The flat row cut at the hero's foot is described in §8.5.
  * `foot_cover` adds about 1 s per seed and no visible change (on/off
    comparison: `far_footcover_on_off.jpg`). It should be switched off in
    `far` if `far` is kept.
* **Not done:**
  * The accent relations of §3.4. The sun still uses the classic "centre of
    the open space" rule, adapted to each archetype's hero edge.
  * The studio control for `layout`.
  * A 2.4 run of `close`, which was not requested.

### 8.7 Status

The prototype is behind `layout`; the default is unchanged and waiting for
review. All 149 tests pass, `stability_check` finds 0 differing pixels, and
`classic` is byte-identical to the v2 fixture. Nothing is promoted.
