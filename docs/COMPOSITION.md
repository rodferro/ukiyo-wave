# Composition variety for monumental: layout archetypes

Design note, 2026-12-04, branch `composition`. Status at writing: **proposal,
no generator code yet.** (Superseded: prototyped in §8–§9 and promoted to the
default, `layout=auto` in water=v2, on 2026-12-04; see §10.) Scope: `compose.monumental` only. Water geometry, foam, bands,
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

## 9. Round 2 (2026-12-04, branch `composition`)

### 9.1 Requests from the Phase 2 review

These came from the user.

* **`close`, arch.** About a third of landscape seeds (2, 6, 13, 18, 21, 24,
  27, 28) form a closed horseshoe of sky between body, lip and sea line. Keep
  the tip higher, or let the frame cut the face low enough that no closed
  horseshoe forms. Report the count.
* **`close`, crest tangency.** The crest outline must be clearly inside the
  frame with a margin, or clearly cut by the top edge, never skimming it.
  Report the count.
* **`framed` redesign.** The near swell read as a symmetric hill the hero
  stands on, and the archetype looked too much like `far`. Make the near
  water feel close:
  * cut it off by the bottom edge and one side edge, rising diagonally
    toward a corner;
  * make it darker and banded, with no pale road-like crest line;
  * place the hero larger (around classic's scale) and lower behind it, so
    the swell overlaps part of the face, as the near breaker did in seeds
    10, 17 and 21;
  * keep the foam on the near swell minimal.
* **`far`.** `foot_cover` off; otherwise unchanged until the sea-row rework
  (W04).
* **`auto` weights.** Provisional: `far` 0, `close` 0 in portrait; propose
  the rest.

### 9.2 What changed

All of it is behind `layout`; `classic` and the default path are untouched.

* **`close` fit (`layouts.monumental`).**
  * The hero's marks (body and foam) are now emitted on a scratch scene
    during the fit (`_replay(..., emit=...)`, a copy of the geometry
    stream). The fit therefore sees the real crest outline, including the
    foam crown, and the lowest hanging claw.
  * **Crest mode,** drawn from its own stream
    `("mon", "archetype", "close", "crop")`. It also draws the margin and
    the cut depth:
    * `margin`: the crest outline 0.08–0.12 below the frame top;
    * `cut`: the base on its waterline and the crest outline 0.06–0.14
      above the top edge, which needs a larger hero. This is tried on 50 %
      of seeds and kept only where the curl still fits the width and the
      hero stays within 1.25× its requested scale; otherwise `margin`.
  * **Pocket.** Openness is the height of the lowest hero mark within
    0.25 S of the lip tip above the sea line, divided by the height of the
    visible sky pocket under the curl. It must be at least 0.35
    (`CLOSE_OPEN`). If it is not:
    * the tip minimum is raised in steps (0.5, 0.55, 0.6, 0.65 local; 0.65
      is the solver cap) through the existing `view_min`;
    * if the pocket is still closed at the cap, the frame cuts the face low:
      the horizon drops (at most twice, floor −0.04, which is below the
      frame), and the solo swell and foreground waves are dropped because
      the foot is out of frame and they would close the pocket from below.
  * The crop rule now checks the lip, the claws and the pocket apex (the
    top of the inner curve + 0.05). The crest is governed by its own mode.
  * The sky is drawn after the fit, because `close` may lower the horizon.
    No op is emitted before that point and the sky has its own stream, so
    this changes nothing for `framed` or `far`.
* **`framed`.**
  * The hero is 0.85–1.0× classic scale. Its waterline is 0.06–0.12
    (portrait 0.10–0.17), and it stands on its row at the depth that puts
    the row there.
  * A small fit keeps the claws and the crest inside the width: shift
    first, shrink only if the curl is wider than the frame. This matters in
    portrait. The twin follows the hero.
  * **The near element is now a corner swell** (`_corner_swell`, stream
    `("mon", "near")`). It is a large swell whose crest sits near or just
    beyond the side edge on the hero's lip side, so its visible slope rises
    toward that corner. Its slope comes down across the hero's face. It is
    fitted by a search over swell scale, crest offset and face cover,
    preferred draws first, under these rules:
    * it hides `f_ov` of the hero's height at the face foot (0.18–0.3,
      relaxed to 0.14 if nothing fits);
    * it stays at least 0.05 below the lip tip;
    * it covers the front half of the foot window (`foot_cover` handles the
      rest);
    * its crest is no higher than the horizon + 0.04 (`CORNER_PEAK`), so it
      does not stand against the sky as a dark mountain;
    * the first pass also requires a wedge, i.e. the slope runs out under
      the bottom edge before the opposite side; the second pass drops that.
  * If nothing fits, the round-1 swell is drawn on stream
    `("mon", "near", "fallback")`.
  * **Look:** dark body (`flat_body`) and dark bands. A new `swell_bands=3`
    mode in `waveart.emit_wave` uses deep and ink-deep bands, 4–6 of them,
    and no pale crest line. Foam is 0.04.
  * The near breaker (15 %) is unchanged.
* **`far`.** No `foot` plan entry, so `foot_cover` never runs.
* **`auto` weights** (classic, close, framed, far):
  * portrait (0.55, 0, 0.45, 0);
  * landscape (0.4, 0.3, 0.3, 0);
  * ultrawide (0.5, 0, 0.5, 0).

  `close` is 0 in ultrawide only because round 2 was not evaluated at 2.4.
* **`waveart.py`.** `swell_bands=3` is reachable only through that value.
  `solo_bands=1|2` and every existing output are unchanged; the v1/v2
  digest tests and `stability_check` pass.

### 9.3 Evidence

All under `experiments/composition/` (git-ignored). Round 1 was preserved
in `r1/` before any change; `r1/sheets` is a copy of `sheets/`.

* **Sheets (30 seeds, 450 px high, finished):**
  * `r2/sheets/sheet_close_a1.6.jpg` (also `r2/sheet_close_a1.6_final.jpg`);
  * `r2/sheets/sheet_framed_a1.6.jpg`, `_a0.625.jpg` and `_a2.4.jpg`.
* **Matched comparisons (classic | round 1 | round 2, the same seeds):**
  * `r2/matched_close_landscape_final.jpg` (seeds 2, 6, 13, 18, 21, 24, 27,
    28, 9, 15);
  * `r2/matched_framed_landscape.jpg` and `r2/matched_framed_portrait.jpg`
    (seeds 1, 2, 6, 9, 10, 13, 19, 27);
  * `r2/matched_framed_ultrawide.jpg` (seeds 1, 5, 12, 20, 24, 30).
* **Metrics:**
  * `r2/metrics_<layout>_a<A>.json` and `r2/m_*.txt` (§8.4 measures);
  * `r1/close_metrics_a1.6.json` and `r2/close_metrics_a1.6.json` (pocket and
    crest measures, `tools/closemetrics.py`). The round-1 file was computed
    on the committed round-1 code, in a worktree at `073b954`.
* **`auto` counts:** `r2/auto_counts.json`.
* **Timing:** `r2/timing.txt`.
* **Commands:**

  ```bash
  sh experiments/composition/tools/run_r2.sh            # first full pass
  sh experiments/composition/tools/run_r2_framed.sh     # framed, final code
  sh experiments/composition/tools/run_r2_close.sh      # close, final code
  python experiments/composition/tools/closemetrics.py 1.6 out.json
  python experiments/composition/tools/matched2.py 1.6 2,6,13 out.jpg classic=r1/sheets/tiles:classic round1=r1/sheets/tiles:close round2=r2/sheets/tiles:close
  python experiments/composition/tools/timing.py
  ```

### 9.4 Measurements

**`close`, landscape, 30 seeds** (`closemetrics.py`, final scenes):

| | round 1 | round 2 |
|---|---|---|
| openness < 0.35 (closed pocket) | 30 | 2 (18: 0.346, 27: 0.328) |
| claws touching a foreground wave | 8 | 0 |
| openness, median | 0.07 | 0.39 |
| crest within 3.5 % of the edge (skim, strict) | 1 | 0 |
| crest between 0.92 and 1.04 (skim, wide) | 7 | 0 |
| crest mode margin / cut | 30 / 0 | 20 / 10 |
| curl in frame | 30 | 30 |

* **The openness measure does not reproduce the reviewer's list.** In round
  1 every seed is below 0.35, including those the reviewer did not flag
  (1, 4, 5 …). It is a strict proxy, not a perceptual one. §9.5 gives the
  visual count.
* **Round-2 tip steps:** 2 seeds at 0.5, 8 at 0.55, 5 at 0.6 and 15 at 0.65.
  No seed kept its original tip.
* **Horizon lowered** on 7 seeds: 3, 4, 6, 9, 17, 18 and 27. On 9, 18 and 27
  it is below the frame, so there is no sea in the picture. 18 and 27 stay
  just under 0.35 at the floor.
* **Cut crests:** seeds 1, 2, 5, 7, 10, 12, 13, 14, 16 and 21. Their crest
  outline is 1.067–1.13. Margin crests are at most 0.919.
* **§8.4 measures:** 30/30 finite, valid and tip in frame. Hero visibility
  median 0.98, minimum 0.69. S median 1.12 (round 1: 1.03).

**`framed`, 30 seeds:**

| A | tip in frame | foot exp | hero vis (median / min) | S median | near: corner / breaker / fallback | wedge |
|---|---|---|---|---|---|---|
| 1.6 | 30 | 0 | 0.91 / 0.81 | 0.63 | 27 / 3 / 0 | 23 |
| 0.625 | 30 | 0 | 0.88 / 0.77 | 0.52 | 27 / 3 / 0 | 0 |
| 2.4 | 30 | 0 | 0.89 / 0.69 | 0.63 | 25 / 3 / 2 (24, 30) | 25 |

* Round 1: S median 0.47 / 0.40 / 0.47 and hero visibility 0.73 / 0.66 /
  0.72.
* The hero is now larger, and the swell hides only 0.18–0.3 of its height
  at the face foot, so the visible fraction went up.
* Before the width fit, portrait had the tip off-frame on 4/30 seeds (12,
  13, 25, 26).
* The tip is above the horizon on 2 / 0 / 1 seeds: the curl still reads
  against the sea.

**`far`:** unchanged except `foot_cover`. The foot rule still flags 29/30.

**Build time** (sequential, seeds 1–10 at 1.6, arm64, Python 3.12.16,
NumPy 2.5.5):

| layout | mean | max | round 1 mean |
|---|---|---|---|
| classic | 0.82 s | 1.02 s | 0.85 s |
| close | 3.82 s | 5.43 s | 1.08 s |
| framed | 0.76 s | 1.03 s | 0.61 s |
| far | 0.53 s | 0.59 s | 1.68 s |

* `close` now pays for scratch emission of the hero's marks: 2–5 fits ×
  1–5 iterations. It is the slowest archetype by about 4.6×.
* Switching `foot_cover` off took about 1.1 s off `far`.

**`auto` choices** for seeds 1–30 with the provisional weights:

| aspect | classic | close | framed | far |
|---|---|---|---|---|
| portrait | 15 | 0 | 15 | 0 |
| landscape | 13 | 7 | 10 | 0 |
| ultrawide | 14 | 0 | 16 | 0 |

### 9.5 Visual judgement and failures

The judgements here come from the sheets and matched comparisons; they are
not measurements.

* **`close`, pocket.**
  * The pocket opens on most of the reviewer's seeds: 2, 6, 13, 21 and 27
    in the matched sheet.
  * 9 and 18 become close-ups of the wave against open sky. They read as
    deliberate, but they have no sea or horizon, which is a new kind of
    picture.
  * **Still an arch to my eye:** seeds 24 and 28. Their lip curls back in
    and hangs to about a third of the pocket height, although their
    openness passes (0.47, 0.37). About 2–3/30 by visual count, against
    about 8–10/30 in round 1.
* **`close`, side effect.** Raising the tip on every seed makes the lips
  shorter and higher, and the close-ups less varied than round 1. A smaller
  `CLOSE_OPEN` would keep more of the original tips.
* **`close` crest.** Cut crests (10/30) read as intended: the wave is too
  big for the frame. Margin crests have a clear gap.
* **`framed`, landscape and ultrawide.**
  * The swell rises toward the lip-side corner and covers the lower face,
    and the hero is near classic scale. In most seeds the picture reads as
    a hero behind near water, with no symmetric hill.
  * **Remaining problems:**
    * the dark band is smooth and the bands are regular parallel stripes,
      so in the dark palettes (sumi seeds 9, 19, 27) it can still read as a
      hillside;
    * in 4/27 corner seeds the swell spans the whole bottom instead of
      forming a wedge;
    * with a near-classic hero, `framed` now sits closer to `classic` than
      to `far`. What distinguishes it is the dark diagonal foreground, the
      higher horizon and the absence of foreground breakers.
* **`framed`, portrait.**
  * The hero fills the width, and the swell is a dark band rising gently
    toward one side. There is never a wedge (0/30).
  * It frames the hero's base without the pale road line, but the diagonal
    is weak.
* **`framed`, ultrawide fallbacks** (24, 30): the round-1 lighter swell with
  its crest line.
* **`framed` land:** still faint; it was not touched in this round.
* **Not done:** `close` at 2.4 and in portrait, the studio control, and the
  accent relations of §3.4.

### 9.6 Status

* 26 layout tests; the full suite passes (155 tests).
* `stability_check` finds 0 differing pixels in all 20 cases.
* `classic` is byte-identical to the v2 fixture.
* Defaults are unchanged. Nothing is promoted.
* The `auto` weights are provisional, for the user to set.

## 10. Promotion (2026-12-04, branch `composition`, merged into `main`)

### 10.1 Requests from the round-2 review

* Round 2 accepted.
* Test `close` at ultrawide (2.4) on 30 seeds. If it holds up, set the
  ultrawide weights to 0.4 / 0.2 / 0.4 / 0, otherwise keep 0.5 / 0 / 0.5 / 0.
  Keep landscape 0.4 / 0.3 / 0.3 / 0 and portrait 0.55 / 0 / 0.45 / 0.
* Make `layout=auto` the monumental default. `layout=classic` reproduces the
  earlier output; document the seed break.
* Update fixtures, run the tests and `stability_check`, regenerate the
  curated set, proofs, contact sheets and hires previews (with JSON). Keep the
  pre-layout curated set as `docs/img/curated_classic/` (since 2026-12-11
  the git tag `gallery-classic`; README, Earlier galleries).
* Record the known issues (§10.4). Merge without squashing.

### 10.2 `close` at ultrawide (2.4, 30 seeds)

Same tools and robustness parameters as §9 (`params_for("monumental", s)`).

| measure | landscape 1.6 (§9) | ultrawide 2.4 |
|---|---|---|
| openness < 0.35 | 2 (18, 27) | 1 (27, horizon at the floor, no sea) |
| claws touching a foreground wave | 0 | 0 |
| crest margin / cut / skim | 20 / 10 / 0 | 19 / 11 / 0 |
| curl and tip in frame | 30 / 30 | 30 / 30 |
| foot exposed > 0.05 | 0 | 2 (11: 0.29, 8: 0.07) |
| horizon lowered | 7 | 7 (9, 11, 15, 22, 26, 27, 28) |
| S median | 1.12 | 1.12 |
| build, mean of 30 | 3.4 s | 4.6 s |

Visual judgement (sheet and matched comparison against `classic`): it holds
up about as well as landscape. The hero fills about half the width and the
rest is sky with the sun, which reads as intended negative space in this
ratio. Seed 24, an arch to my eye at 1.6, reads open here. The failures are
the landscape ones: seed 27 has no sea, so the wave hangs in the sky; in the
dark palettes the smooth back of seeds 11 and 15 reads close to a hillside,
and seed 11 shows its foot on the sea line. Decision: ultrawide weights
0.4 / 0.2 / 0.4 / 0.

Evidence (`experiments/composition/r3/`, git-ignored): `sheets/sheet_close_a2.4.jpg`,
`sheets/sheet_classic_a2.4.jpg`, `matched_close_ultrawide.jpg` (seeds 8, 11,
13, 15, 19, 24, 27, 28), `close_metrics_a2.4.json`, `metrics_close_a2.4.json`,
`m_close_2.4.txt`.

```bash
P=.venv/bin/python; O=experiments/composition/r3/sheets
$P experiments/composition/tools/sheet.py $O close 2.4 450
$P experiments/composition/tools/closemetrics.py 2.4 experiments/composition/r3/close_metrics_a2.4.json
$P experiments/composition/tools/metrics.py close 2.4
```

### 10.3 What changed

* **Default.** The water=v2 preset gains `layout="auto"` (`ukiyo/compose.py`).
  `water=v1` has no `layout`, so it stays classic and reproduces `436a4cf` as
  before. Parameter JSON saved earlier with `"water": "v2"` and no `layout`
  now picks up `auto`.
* **Weights** (`layouts.WEIGHTS`, classic / close / framed / far): portrait
  0.55 / 0 / 0.45 / 0, landscape 0.4 / 0.3 / 0.3 / 0, ultrawide
  0.4 / 0.2 / 0.4 / 0. Picks for seeds 1–30 (1–300): portrait 15 / 0 / 15 / 0
  (163 / 0 / 137 / 0), landscape 13 / 7 / 10 / 0 (115 / 93 / 92 / 0),
  ultrawide 13 / 5 / 12 / 0 (115 / 66 / 119 / 0).
* **Seed break.** Every monumental v2 seed whose pick is not `classic`
  changes. `--set layout=classic` reproduces the earlier v2 byte for byte:
  `tests/fixtures/v2_pre_layout_digests.json` (made at `43c17e8`: the eight
  v2 fixture cases plus monumental 5 and 12 at 0.625, 21 at 2.4 and 9 at 1.0)
  is checked with `layout=classic`. `v2_digests.json` was regenerated; of its
  cases only monumental 5 changed (it is now `close`).
* **Bug found by `stability_check` and fixed.** On monumental seed 5 (now
  `close`), `fringe` and `foam` changed the silhouette proof (2.5% and 2.1% of
  pixels): the `close` fit measured the hero's real marks, so mark controls
  moved the frame. The fit now emits its scratch hero with `foam`, `fringe`,
  `dots`, `bands`, `engraving` and `line_weight` at their defaults
  (`layouts.FIT_MARKS`); the final marks still use the requested values. At
  default parameters nothing changes. With the robustness parameters, close
  seeds 18 and 24 at 1.6 and 18, 19, 24 at 2.4 moved; the counts above are
  unchanged (1.6: openness < 0.35 on 18, 27; 0 skim). New test:
  `test_mark_controls_never_move_the_silhouette` (close 1.6 / 2.4, framed
  1.6 / 0.625, far).
* **Tests adjusted.** Tests about the classic hero (sun clearance, lip-join
  fixtures and corner) now pass `layout=classic`. The lip-joint smoothness
  limit (6°, measured on classic) stays for classic; under `auto` the new test
  uses 7°: framed seed 9 at 1.6 measures 6.3°, every other seed and aspect
  stays under 6°.
* **Gallery.** `tools/gallery.py` records the pick as `layout_resolved` in
  the curated, proof, contact and hires JSON. Regenerated: curated (monumental
  01 s5 → close, 03 s7 → framed, 05 s9 → framed; 02 s1 and 04 s12 stay
  classic), proofs, contact sheets, hires previews. Every JSON changed (the
  resolved params now include `layout`). Three non-monumental contact images
  (`contact_turbulent`, `contact_ornamental`, `aspects_turbulent`) also
  changed slightly (0.003% of pixels by more than 30 levels in
  `contact_turbulent`): they had not been regenerated since `d4d84c5`, before
  the v2-fixes foam-hole change, so this is a pending refresh, not a layout
  effect (the other compositions ignore `layout`, tested).
  `docs/img/curated_classic/` holds the curated set as it was at `43c17e8`
  (folder replaced on 2026-12-11 by the git tag `gallery-classic`).

### 10.4 Known issues

* **`framed` swell reads as terrain in dark palettes.** The dark banded
  corner swell is smooth with regular parallel bands; in sumi seeds (9, 19,
  27 at 1.6; curated 05, seed 9 at 1.0) it reads as a hillside. To be
  addressed with the sea-row rework (BACKLOG W04).
* **`close` seeds 18, 24, 28** (landscape). 18 stays below the openness
  threshold even with the horizon at its floor (0.29 after the fit fix); 24
  and 28 pass the measure but still read as an arch (§9.5).
* **`close` build time.** 3.8 s mean at 1.6 (max 5.4 s), 4.6 s at 2.4,
  against 0.8 s for `classic` (§9.4 timing): the fit replays and emits the
  hero several times.
* Also open, from §9.5: shorter, less varied lips in `close`; weak portrait
  diagonal and occasional full-width swell in `framed`; faint land; `far`
  disabled in `auto`; no studio layout control.

### 10.5 Status and commands

* Full suite: 174 tests pass (`pytest -q`, 616 s). `stability_check`: 0
  differing pixels in all 20 cases after the fit fix
  (`experiments/composition/r3/stability_check.txt` is the run before it).
* `layout=classic` byte-identical to `43c17e8` (12 digest cases).
* Hires (7680×4800 monumental s5, now `close`): 3.2 s geometry, 23.1 s
  finished raster (`docs/img/hires/timing.md`; arm64, Python 3.12).
* Promoted: `layout=auto` is the monumental default in water=v2.

```bash
python tests/make_fixtures.py v2
python -m pytest -q
python prototypes/stability_check.py
python tools/gallery.py curated && python tools/gallery.py proofs
python tools/gallery.py contact && python tools/gallery.py hires
```

## 11. `far` re-enabled in `auto` (2026-12-11)

`far` was held at 0 until the sea-row rework (BACKLOG W04). That rework is
now part of `water=v2` (`sea=v2`, docs/SEA.md §12).

**Weights** (classic / close / framed / far):

| aspect | weights |
|---|---|
| portrait | 0.55 / 0 / 0.45 / 0 (unchanged) |
| landscape | 0.3 / 0.3 / 0.3 / 0.1 |
| ultrawide | 0.25 / 0.2 / 0.4 / 0.15 |

`layouts.PICK_ORDER` puts far's interval at the top of classic's old one.
Only classic picks move to far: 29 of 300 landscape seeds and 46 of 300
ultrawide. Close and framed picks are unchanged. Seeds 1–30 pick far at
landscape for seeds 1, 8, 19 and 30.

The §10.4 issue "`framed` swell reads as terrain in dark palettes" was
addressed by the sea=v2 swell bands (SEA.md §11.4 and §12.1).

## 12. `safe_area` and the wallpaper tool (2026-12-21, branch `wallpaper`)

**Problem.** As wallpapers, the prints sit under system UI: a lock-screen
clock, a dock, a fingerprint area. A square iPad image is also cropped
differently in each orientation. The hero's lip or a sun under the clock spoils
the image. The aim: keep the focal elements out of those areas by placement
alone, as `sun_hero` already does for the sun, without new random draws and
with nothing changed when the option is off.

**Input.** `safe_area` (off by default): `[[x0, y0, x1, y1], ...]` in frame
fractions, origin top-left, or `{"avoid": [...], "inside": [...]}`. Module
`ukiyo/safearea.py` (zones, focal shapes, search, report).

**Focal shapes** (generous, in a wave's local units, so they scale with it):
the lip polyline + 0.05, the lip tip + 0.12 (the claws hang ahead of it), the
crest (body within 0.15 of its top) + 0.08, a disk x 1.3, a spiral centre
(vortex core x 1.5). An element is clear when less than 1e-5 of its area (canvas
units) lies in an avoid zone or, for its part within the frame, outside the
keep-inside region.

**Placement** (all within the archetype's own ranges; positions only):

| composition | focal | levers |
|---|---|---|
| monumental classic | hero lip, tip, crest | side (its range), base y0 (-0.1..0.02), scale (down to 0); twin and foreground follow by similarity |
| monumental close | same | x over the crop fit's forward-edge range, base up to 0.12 lower, scale down to 1.4 Sc |
| monumental framed / far | same | x over the side range, scale down to the archetype's smallest (0.85 Sc / smallest far hero) |
| monumental sun | disk | moved after `sun_hero` by the nearest shift into the open sky, off the hero (as `sun_hero`), clear of the zones |
| turbulent (storm=v2) | leader lip, tip, crest | x over its third (then the other third), visible height down to its range minimum, row depth within its range and in front of every other wave; laid out by the storm arrangement itself (lip-side and companion rules still hold) |
| ornamental | every vortex centre | each surface vortex within its own jitter range and offset; deep whorls anywhere in their band; the surface level within its range |
| atmospheric | disk | x over its side range (then the other side), height over its range, the horizon over its variant's range (automatic horizon only); the reflection follows |

Monumental candidates are ranked on the current hero's shapes moved to each
placement, and the best 8 are checked on a replay of the hero (on a copy of
the geometry stream) at that placement. The others are exact. If nothing is
clear, the least-intruding placement checked is used and a warning logged
(`placement: fallback`). turbulent `storm=v1` reports `unsupported`.

**Draw order.** Two blocks moved, with the same draws in the same order: the
classic accent (after the plan, which emits no ops) and atmospheric's accent
values (before the sky, drawn after it as before).

### 12.1 Checks

- **Off is unchanged:** scene digests of 168 scenes (4 compositions x seeds
  1, 2, 3, 5, 7, 12 x 7 aspects: 1, iPhone and Galaxy portrait and their
  inverses, 16:9, 3440x1440) identical to `main` 01d59b3. `stability_check`
  output identical to `main`. `test_wallpaper.py::test_off_is_unchanged`.
- **No new draws** (`test_safe_area_adds_no_draws`, 9 cases over every
  archetype and composition, each with a move): every keyed stream is
  created as often as before and ends in the same state, except
  - section streams, which the search's replays re-create and re-read;
  - two streams whose consumption follows the geometry drawn:
    - ornamental claws along the surface (`orn/foam`): moved spirals read
      the same stream for more or fewer claws;
    - monumental `foot_cover` (`mon/solo`): a moved hero can expose its
      foot, which switches the rule on.
  Nothing new is drawn.
- **Mark controls** (dots, bands, fringe, engraving, foam) leave the
  silhouette unchanged with `safe_area` on (iPad preset; monumental 12 and 2,
  turbulent 11, ornamental 3, atmospheric 2: 0 differing pixels).

### 12.2 Counts (seeds 1-30, default parameters)

Columns: kept = clear with no change; moved = cleared by a placement change;
fallback = no clear placement in range.

| device | composition | all clear | kept | moved | fallback |
|---|---|---|---|---|---|
| ipad-pro-13 | monumental | 18 | 3 | 15 | 12 (close 7/7, classic 5/9) |
| ipad-pro-13 | turbulent | 16 | 9 | 7 | 14 (lip and tip) |
| ipad-pro-13 | ornamental | 30 | 0 | 30 | 0 |
| ipad-pro-13 | atmospheric | 30 | 12 | 18 | 0 |
| iphone-pro-max | monumental | 30 | 17 | 13 | 0 |
| iphone-pro-max | turbulent | 30 | 30 | 0 | 0 |
| iphone-pro-max | ornamental | 30 | 12 | 18 | 0 |
| iphone-pro-max | atmospheric | 22 | 11 | 11 | 8 (all `highsea`) |

Spot checks, 12 seeds: galaxy-s25 like iPhone (atmospheric 7/12, the rest
12/12). mac-5k monumental 5/12 and turbulent 6/12: the tall landscape crests
meet the large top-centre lock clock.

**Why the fallbacks.**
- iPad monumental `close`: a hero enlarged 1.4-1.9x cannot fit its curl and
  crest in the central square that both orientations show.
- iPad classic: the largest heroes stay in the clock zones even at the
  smallest scale and farthest side in range.
- iPad turbulent: a *near* leader stands on the nearest rows. Its lip hangs
  in the bottom quarter, where the landscape dock lands after the crop, and
  its depth can only go back as far as the crowd behind it.
- iPhone `highsea`: the horizon itself (0.72-0.82) is inside the clock band.

Widening any of these means leaving the archetype's ranges. That is a
decision, not a fix.

**Zone revision during the round.** The first iPad zones also covered the
lock-screen widget column (landscape) and the status bars. That left room
for 2/30 monumental and 0/30 ornamental. Widgets are optional and the
status bars lie outside the keep-inside square, so the zones now cover the
clock and date, the portrait widget row and the dock.

**Images.** `docs/img/wallpaper/ipad_picks_before_after.jpg` shows ten iPad
picks without and with `safe_area`, zones overlaid. Full size in
`wallpapers/ipad-picks/{before,after}/` (not versioned):

```bash
P=monumental:5,monumental:7,monumental:12,turbulent:1,turbulent:11,ornamental:3,ornamental:6,ornamental:10,atmospheric:2,atmospheric:6
python tools/wallpaper.py --device ipad-pro-13 --pick $P --no-safe-area --out wallpapers/ipad-picks/before
python tools/wallpaper.py --device ipad-pro-13 --pick $P --out wallpapers/ipad-picks/after
```

8 of 10 end clear. Monumental 5 and 7 (`close`) fall back and change
little. In s5 the sun moves to the upper right, which I judge slightly
weaker than before.

**Timing** (this Mac, 10 processes): 48 iPad previews (420 px) in 11-12 s; 10
finals at 2752x2752 in about 15 s. A safe-area build adds about 0.1-1.5 s
per scene (monumental replays; close is the slowest).

**Open.**
- The studio has no `safe_area` control; params JSON with the key loads.
- Device zones are approximate. Lock screens are customisable (iOS 26
  stretched clock, One UI 8 adaptive clock).
- The spiral shape is the vortex centre, not the advected curl.

### 12.3 Review round (2026-12-21): archetype retry, sheet marks, desktop zones

Decisions at review: the archetype ranges stay as they are; the
atmospheric horizon search and the narrower iPad zones stay.

- **Archetype retry.** With `safe_area` and `layout=auto`, a monumental seed
  whose focal elements are not all clear is rebuilt once with the next
  archetype in a fixed order (`LAYOUT_RETRY`: close -> classic -> framed;
  framed and far are not retried). The first that clears is kept, else the
  original. The kept scene is exactly the forced layout's scene (digest
  test), so nothing beyond that layout's own draws is used. The params keep
  `layout=auto` and rebuild the same scene. `layout_resolved` names the
  archetype drawn, and `safe_area_report.layout_retry` records
  `{auto, tried, cleared}`.
- **Contact sheets.** A tile that did not clear is labelled "not clear" and
  gets a small red corner. A kept retry shows in the label (`s17
  classic>framed`). `--only-clear` leaves the uncleared seeds out.
- **Desktop zones** (mac-5k, 4k, ultrawide): the menu bar and the dock or
  taskbar only. The lock-screen clock and login field zones were removed.

**iPad Pro 13, monumental, seeds 1-30:** all clear 25 (was 18). 12 seeds
were retried:
- classic -> framed cleared s17, 22, 23, 24, 29;
- close -> classic cleared s10, 27;
- close -> classic did not clear s5, 7, 13, 14, 20, which stay `close`
  (not clear).

The other compositions are unchanged (turbulent 16, ornamental 30,
atmospheric 30).

**Mac 5K spot check, seeds 1-12:** monumental 12/12 (was 5), turbulent 10/12
(was 6; s7, 12: the leader's tip in the dock strip), ornamental 12/12,
atmospheric 12/12.

Sheet: `python tools/wallpaper.py --device ipad-pro-13 --comp monumental --seeds 1-24 --overlay`.

## 13. `close` build time (2026-12-22, branch `close-speed`)

**Problem.** `layout=close` built in about 4-5 s per scene against about 1 s for
`classic`, since round 2's fit (§9). The fit raises the lip tip until the sky
pocket opens and lowers the horizon if needed. Speed only: the output must
stay byte-identical.

### 13.1 Profile (seeds 1-10, aspect 1.6, before)

Total 3.91 s per scene (timers; cProfile 5.06 s).
- **Fit replays: 3.2 s.** `fit_close` ran 4.3 times per seed (one per tip
  step, plus the horizon drops) and made 16 replays per seed. Each replay
  rebuilds every far breaker and the hero on a fresh copy of the geometry
  stream, and emits the hero's full marks (bands, engraving, tone, key
  lines, foam) on a scratch scene. The fit reads only the body + foam mass.
- **Top three costs:**
  1. Fit emissions: 14.3 per seed, 2.0 s. 24% repeat an identical wave,
     placement and stream state (the converged iteration and the pocket
     check).
  2. Wave construction in replays: 71 per seed, 1.3 s. 78% are exact
     duplicates: far breakers rebuilt on every replay, and repeated heroes.
  3. The build itself (sea field, waves, foam): 0.6-0.7 s, as in `classic`.
- **Iterations:** final tip steps 0.5-0.65; 4 of 10 seeds lowered the horizon.
  The sea plan is not rebuilt by the fit.

The guess in the brief was close, with one correction: the fit rebuilds the
whole wave and all its marks, foam included, on every attempt. But a
silhouette-only fit cannot give the same answer, because the foam is part of
the mass the fit reads (§13.4).

### 13.2 Changes (all exact)

1. **Replay memo** (`wave.replay_wave`, open for one `compose.build`). A
   replay wave built from the same generator state and parameters is a
   pristine copy of the first. The generator is set to the post-construction
   state. Used only by the replay helpers (`layouts._replay`, `compose._unpeek`,
   `compose._replay_hero`); real builds never use it.
2. **Mass memo** in the close fit. An emission with the same wave, placement
   and stream state reuses the body + foam mass already computed.
3. **Mass-only emission** (`st["_mass_only"]`, close fit only). Everything
   that draws random numbers or annotates the wave still runs: chart bands
   (they set the band layout and iso slots the engraving reads), both
   engraving families and their per-stroke draws, the face foam trails, and
   the foam. Pure outputs are skipped: band and tone fills, face bokashi,
   engraving and contour fills, and the key lines (after the trails;
   nothing later reads that stream).

The search itself is unchanged (the same tip steps, iterations and horizon
drops). Replacing it with bisection or a seed-independent start would
change where the fixed-point iteration lands, so it stays exact.

### 13.3 Checks

- **Digests:** 270 scenes (close, classic and auto x seeds 1-30 x aspects
  0.625, 1.6, 2.4) identical to `main` (ddece69).
- **Masses:** every fit emission over 90 close scenes (1,070 emissions) gives
  a byte-identical mass (WKB) under full and mass-only emission.
- **Tests and tools:** v2 fixture tests pass (`test_chart`, `test_layouts`,
  `test_sea`: 131); `stability_check` output identical to `main`. New
  `tests/test_close_speed.py`: memo hit = construction, mass-only = full,
  close digests from `main` (fixture `close_digests.json`, 12 scenes).
- **No draws move:** memo hits set the replay generator to the state
  construction leaves. Mass-only stops drawing only after the last draw the
  mass depends on, on a replay copy that is discarded after the hero.
  `test_safe_area_adds_no_draws` now compares final generator states rather
  than call logs, because a memo hit restores a state without making the
  calls.
- **Full suite:** 379 tests pass (`pytest -q`, 1,298 s).

### 13.4 Timings

Apple M5, macOS 27.2.1, Python 3.12. One process, numeric libraries pinned
to one thread, idle machine. Best of three per seed, seeds 1-30; mean / max
in seconds. Before = `main` ddece69 in a worktree, after = branch; run
back to back.

| layout | aspect | before | after |
|---|---|---|---|
| close | 0.625 | 3.96 / 6.00 | 2.04 / 2.78 |
| close | 1.6 | 5.00 / 7.99 | 2.33 / 2.98 |
| close | 2.4 | 4.97 / 7.46 | 2.39 / 3.35 |
| classic | 0.625 | 0.73 / 1.07 | 0.74 / 1.08 |
| classic | 1.6 | 0.99 / 1.36 | 1.03 / 1.39 |
| classic | 2.4 | 1.18 / 1.59 | 1.26 / 1.67 |
| auto | 0.625 | 0.65 / 1.01 | 0.65 / 1.07 |
| auto | 1.6 | 1.67 / 5.56 | 1.25 / 3.04 |
| auto | 2.4 | 1.64 / 4.87 | 1.35 / 2.65 |

`tools/wallpaper.py --device ipad-pro-13 --comp monumental,ornamental --seeds 1-24`
(48 previews, 10 processes): 32.5 and 34.3 s before, 27.9 and 29.2 s after.

**Results.**
- `close` is about 2x faster (mean 2.0-2.4 s). The 1.5 s target is not
  reached; it was waived at review in favour of exactness.
- `classic` is 1-7% slower: the memo's keys (pickled generator state and
  parameters) and copies cost more than the few duplicates they save there.
  This is within noise at 0.625; at 2.4 it is a small real cost.

### 13.5 What still forces the full foam (for a future, non-exact speedup)

Per unique fit emission (about 11 per seed at 1.6), the fit still computes:
- **The lip foam** (`F.lip_foam`: crown, claws, carving and union). Its
  outline sets the crest top (`topm`, which sizes the hero) and the lowest
  claw near the tip (the pocket test).
- **The impact foam and splash** (`F.impact_foam`, `F.impact_splash`). They
  are foam-tagged, so they enter the mass and its bounds.
- **The face foam trails.** They come from the engraving stream after both
  engraving families (each run twice by `_two_pass`). Those families place
  strokes through the band chart, which needs `chart_bands`. So bands and
  engraving have to run, without their fills, just to place the trails
  exactly.
- **The scale.** All of this is scale-aware (rim, minimum width and level of
  detail divide by the hero's scale S), so a foam built at one fit
  iteration's S cannot be reused at the next.

A faster fit would have to accept a different mass, for example:
- measure the body + lip crown only, without trails and impact;
- build the foam once at a reference scale and transform it;
- or define the crest and pocket tests on the body silhouette plus a fixed
  allowance.

Each of these changes `close` output and needs a seed break.

**Note.** A parallel harness for the mass check ran far beyond its serial
cost twice: the first run I stopped after 22 minutes; the second (8 worker
processes) was still on the 2.4 seeds after 7 hours. The same cases run serially
finish in 2-6 s each, and plain builds of those seeds terminate on `main`
and the branch. I attribute it to that pool and did not diagnose it
further. The 9 affected scenes were checked serially.

## 14. Safe-area retry chain (2026-12-22, `retry-chain`)

Section 12.3 stopped after one retry. On iPad Pro 13 the five early failures
(s5, 7, 13, 14 and 20) all cleared when forced to framed. The hypothesis was
that continuing to framed could recover these seeds without widening the
layout ranges or moving any previously clear wave.

Only a blocked monumental scene with `layout=auto` advances along **close →
classic → framed**. Start at the picked layout, stop at the first success
and keep the original scene, including its placement warning, if all fail.
Far and framed are terminal. Each attempt runs the existing forced layout
with the original inputs. Only the first build picks an archetype. The extra
cost over §12.3 is one framed build when both close and classic fail.

The saved input stays `auto`. `layout_resolved` names the kept layout.
`safe_area_report.layout_retry` keeps `auto` (initial choice), `tried` (last
attempt) and `cleared`. The new `steps` lists each retry in order. For
[iPad Pro 13 s5](img/studio/retry-cleared.jpg) it contains
`[{"layout":"classic","cleared":false},{"layout":"framed","cleared":true}]`.
The [earlier preview](img/studio/warning.jpg) kept close. The studio displays
the full path on success and failure. Wallpaper sheets show successful paths
and keep the red corner for unresolved warnings.

### 14.1 Preview comparison

Compare `27e36fd` with this branch at the wallpaper tool's default 420 px
long edge and rounded preview aspect. Count a seed when the returned
`all_clear` is true. Both columns are out of 48 per preset. The mixed column
repeats §13.4 with seeds 1–24 of each of monumental and ornamental.

| Device | Monumental 1–48, before → after | Mixed, before → after |
|---|---:|---:|
| `ipad-pro-13` | 39 → 46 | 43 → 48 |
| `ipad-pro-11` | 31 → 40 | 40 → 45 |
| `iphone-pro-max` | 47 → 47 | 48 → 48 |
| `iphone-pro` | 47 → 47 | 48 → 48 |
| `galaxy-s25` | 47 → 47 | 48 → 48 |
| `galaxy-s25-plus` | 47 → 47 | 48 → 48 |
| `mac-5k` | 48 → 48 | 48 → 48 |
| `4k` | 48 → 48 | 48 → 48 |
| `ultrawide` | 48 → 48 | 48 → 48 |

Of 18 extra framed builds, 16 cleared. Pro 13 gained s5, 7, 13, 14, 20,
43 and 48. Pro 11 gained s5, 7, 10, 14, 20, 27, 31, 47 and 48.
[Pro 11 s13](img/studio/retry-kept.jpg) and s43 failed twice and retained
close. Both iPads still flag s39 and 40. Pro 11 also flags s6, 24, 41 and
46. Every phone flags s38, already framed. Portrait auto never picks close.

To repeat the counts, run these commands at each revision with a separate
output directory per revision. Substitute any preset name for `ipad-pro-13`.

```bash
out=experiments/retry-chain/$(git rev-parse --short HEAD)
python tools/wallpaper.py --device ipad-pro-13 --comp monumental --seeds 1-48 --out "$out"
python tools/wallpaper.py --device ipad-pro-13 --comp ornamental --seeds 1-24 --out "$out"
```

The adjacent contact-sheet JSON files record `seeds[seed].safe_area.all_clear`.

### 14.2 Compatibility checks

On this arm64 Mac (Python 3.12.16, NumPy 2.5.5, Cairo 1.18.6), only the
16 newly clear previews changed. The scene digests and raw finished pixel
hashes matched in all 680 other pairs. These included all 402 previously
clear monumental previews (23 after a single retry), the 14 still blocked,
216 ornamental previews and 48 monumental controls without `safe_area`
(s1–16 at 420×420, 420×262 and 193×420). Reports now include the steps
even on single retries. Local comparison records are in
`experiments/retry-chain/{before,after}.jsonl`.

The ten earlier digest files are unchanged.
[`safe_area_digests.json`](../tests/fixtures/safe_area_digests.json) adds
six clear cases captured at `27e36fd`. The wallpaper tests also compare
s5's random stream calls and final states with the original automatic
build followed by forced classic and framed builds. They match. The studio
tests replay the PNG and response headers for both outcomes.

176 targeted tests passed across two runs, covering wallpaper, studio,
site and the digest fixtures. To repeat the retry-specific checks, run
`python -m pytest -q tests/test_wallpaper.py tests/test_studio.py`.
