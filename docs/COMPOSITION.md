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
