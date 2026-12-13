# Non-breaking water: sea rows, solo swell, near swell (W04)

Design note, 2026-12-05, branch `sea-rows`. Status: **proposal, no generator
code.** Scope: the sea rows (`ukiyo/sea.py`), the solo / foot-cover swell
(`compose._solo_swell`, `_foot_cover`) and the `framed` near swells
(`layouts._corner_swell`, `_near_swell`), behind a flag `sea=v2`. Breaking
waves, foam models, palettes, the print finish and the other compositions'
programmes are out of scope (§7.3 says what happens to turbulent and
atmospheric, which share the row code).

## 1. Problem, as it stands on `main` (320a0f2)

The breaking waves now have a cross-section, chart bands that converge, a
trough, a free lip and a foam vocabulary. The water that does not break has
none of these. Since `layout=auto`, it also fills more of the frame:
`framed` has a large near swell and a higher horizon, and `far` (parked) is
mostly rows.

Baseline renders for this note: `experiments/sea/baseline/` (git-ignored).
- `mon_s9_sq_framed.jpg`: curated 05, the benchmark;
- `mon_s12_far.jpg`;
- `mon_s1_classic.jpg`;
- `mon_s6_solo.jpg`: classic solo swell;
- `tur_s3.jpg`, `atm_s1.jpg`;
- `crops.jpg`: native crops of the near rows (far 12) and of the corner swell (curated 05).

The observations below are visual judgments on those renders. They confirm
COMPOSITION §8.5 and add what the swells do.

### 1.1 Rows (`sea_rows` → `swell_row` → `crest_line`)

**What the code does.**
* Rows are placed from the horizon to y_end with `t^1.35` spacing.
* Amplitude and wavelength grow with nearness. Each row is a trochoid with
  noise on its phase and amplitude (`crest_line`).
* The fill is a vertical gradient: deep at the crest, then mid, then mid/light.
* About 3–9 rows of short pale dashes (ripples) follow the crest shape.
* The key line is an ink ribbon whose width follows the crest height.
* Near rows can get crest caps with grooves and small claws.
  (`foam = 0.3 · energy · foam` in monumental, faded out beyond depth 0.75.)

**What it looks like.**
1. **Lattice.**
   * Every row has one wavelength across the full width, and its amplitude
     noise is mild (×0.25–1.6 on a slow noise), so humps look alike.
   * Every row has the same tone ramp, and each row covers the one behind
     with the same dark edge.
   * There are no groups (a few big swells among small ones), no light
     patches and no dark troughs.
2. **Crests are one mark.** A thin dark line everywhere. The pale dashes are
   equally spaced, equally long and equally faint at every depth. Caps
   rarely appear in monumental, because `foam` is scaled by 0.3·energy.
3. **Rows ignore the waves.**
   * The row in front of the hero is straight, so it cuts the hero's face like
     a fence (crop: left half).
   * No row dips into a trough in front of a breaker. ASSESSMENT §8 already
     noted that the trough, built in `section=trough`, is "mostly invisible"
     because of this.
   * `foot_cover` (v2) exists only to hide that cut with an extra swell.
4. **Slabs.** A distant breaker's body tails stick out beyond the row in front
   as flat, paler rectangles (far 12, right).
5. **No near plane.** Near rows are larger, but drawn with the same marks: the
   same dash length, the same number of dashes per unit length, the same line
   weight curve. The bottom of the frame is as busy as the middle.
6. **Aerial perspective is a tone ramp only.** The far rows keep their key
   line and dashes (thinner), so the horizon is a band of fine hatching, not
   haze.

### 1.2 Swells (`emit_wave` on a non-breaking `W.Wave`, `swell_bands` 2 / 3)

* **Solo / foot-cover swell** (`solo_bands=2`): 2–3 low-contrast bands at
  alpha 0.6 and a pale crest line. Quiet, which is what it was asked to be,
  but at thumbnail size it is a smooth lens with no water marks.
* **`framed` corner swell** (`swell_bands=3`): 4–6 dark bands.
  `swell_bands` builds each band as a *vertical offset of the top curve*. The
  band edges are therefore parallel to the silhouette, all along the slope, at
  near-constant spacing. Crest foam is 0.04, and there is no crest line or light.
* **Why it reads as terrain** (curated 05; crop, right half):
  1. bands parallel to the outline, like strata or furrows;
  2. one dark value from crest to bottom edge;
  3. a clean untextured edge against the sea;
  4. nothing on its surface that only water has: no lit crest, no combed
     lines that converge, no small waves riding on it, no flecks.

## 2. Principle

Rows, the solo swell and the near swell are **one family drawn at different
distances**. A near swell is a sea row seen up close; a far row is a swell
seen from far away. They share:
* a profile (crest, front, back, trough);
* a tone structure: darkest just below a lit crest, fading downward (bokashi),
  as in Hiroshige's swell bands (REPORT §1, item 6);
* a crest vocabulary (§3.3);
* lines that follow the surface and converge toward the crest.

What changes with distance is **how much** of the vocabulary is drawn and at
what size, not which vocabulary.

The breakers stay the focus. The new water must stay quieter than the hero:
less contrast and less white. Calm scenes stay calm.

## 3. Proposal

### 3.1 Groups: a plan for the field before any row is drawn

A *sea plan*, from its own keyed stream, decides the large structure first.
Rows then only realise it.

* **Groups in depth.** Rows are organised in swell groups of 3–5 rows.
  * In each group one row is **dominant**: amplitude ×1.6–2.2, longer
    wavelength, the full crest treatment, a darker back.
  * The others are **minor**: amplitude ×0.4–0.8, short, little or no crest mark.
  * Group lengths and the position of the dominant row vary. The nearest
    group is always dominant-led, so the bottom of the frame has one or two
    big near swells and not five equal ones.
* **Groups along x.**
  * Each row gets an amplitude envelope with 1–3 broad maxima (width
    0.4–1.2 canvas units, set in canvas units so that ultrawide gets more
    groups than portrait, not stretched ones).
  * Between maxima the row flattens nearly to a line.
  * Wavelength varies along the row (a slow chirp, ×0.6–1.6), so humps are not
    equal. The envelope phase drifts between adjacent rows, so maxima don't
    stack into columns.
* **Light patches.**
  * A low-frequency light field L(x, depth): 1–3 soft blobs, plus an optional
    column under a low sun or moon.
  * Rows crossing a patch: the crest tone moves toward `light`, the dashes thin
    out, the key line breaks.
  * Rows crossing a dark trough region: deeper tone, no dashes.
  * This gives the field large value shapes that read at thumbnail size,
    independent of row detail.
* **Tone per row.** Same palette entries as today (deep / mid / light / mist).
  * The ramp's contrast scales with the row's role: dominant rows deep → light,
    minor rows mid → mid-light.
  * The aerial fade is kept and applied on top (§3.2).

### 3.2 Scale with depth: marks drawn at their distance

Everything below is a function of depth d (0 near, 1 horizon) and of the
on-screen size of the row, not of the row index.

| | near (d < 0.25) | middle | far (d > 0.6) | horizon band |
|---|---|---|---|---|
| rows | 2–3, large (spacing exponent ~1.7 instead of 1.35) | groups as §3.1 | many, low | merged into haze |
| lines under the crest | 3–6 long combed lines that follow the surface and converge toward the crest (the chart idea, §3.4), tapered, unevenly spaced | 2–4 shorter broken lines | 0–1 dash | none |
| key line | heavier, broken into lengths with gaps; ends where a lit edge takes over | thinner, more gaps | short fragments on dominant crests only, ink mixed toward mist | none |
| crest treatment (§3.3) | full vocabulary | lit edge and fringe on dominant rows | lit edge only | none |
| tone | full contrast | reduced | reduced and lifted toward mist | one mist bokashi band 0.02–0.05 tall over the horizon line, covering the last rows |

The rule: **fewer, larger, more varied marks near the viewer, and fewer and
fainter marks far away.** The far field loses detail, not just colour. The
number of marks per unit length must decrease toward the horizon, which is
the opposite of what a constant-size mark gives in perspective today.

### 3.3 Crests: a woodblock vocabulary, chosen per crest segment

Each row's crest is split into segments, one per hump or a few humps. Each
segment draws one treatment, weighted by depth, the row's role (dominant or
minor), `energy`, and the light field:

1. **Lit edge.** A pale (`pale` / `light`) ribbon just under the crest on the
   lit side, tapered, sometimes broken. This is the default for dominant rows.
2. **Key line.** An ink ribbon with variable width and gaps. Never the whole
   width of the frame.
3. **Fringe.** A short run of small hooked fingers along the crest, on
   dominant rows in the near and middle field, rarer at low `energy`.
   * It uses the existing cap and claw code (`F.claw` in `swell_row`), at a
     smaller size and in clusters along the group envelope, instead of the
     current independent per-hump coin flip.
   * It echoes the hero's foam at a much smaller scale.
4. **Fleck.** A few small white specks or a tiny cap where a crest is
   steepest. Rare.
5. **Quiet.** No mark: the crest is defined only by the tone change. Common on
   minor rows and in light patches.

Constraints:
* no segment treatment may run across the full width;
* adjacent rows avoid the same treatment at the same x (a light check against
  the row behind);
* the total white area of row crests stays well below the hero's foam area (a
  measured proxy, §6).

### 3.4 Interaction with the waves

The row loop already interleaves waves by depth (`callback(depth)`). Under
`sea=v2`, the callback also **registers** each wave it draws: placement, base
line, the hero's face foot and lip tip, all from placement data, with no draws.
Each row then reacts to the waves *behind* it (already drawn). Waves in front
of it are drawn later and cover it as they do now.

* **Trough in front of a breaker.**
  * Rows within a depth window in front of a wave dip under it: the crest is
    lowered by a smooth bump centred under the face. Depth of the dip is about
    0.1–0.2 of the wave's scale, width about the face-to-lip span. The rows
    nearest the wave dip most.
  * Behind the wave (the back side), rows rise slightly.
  * The visible effect: the face continues down into a hollow, and the row
    in front of it is a curve that bends down under the face instead of a
    straight fence.
  * Same rule for the hero, the twin, and the turbulent-scale breakers if
    §7.3 extends it.
* **Never a straight edge across the hero's face.** Within the hero's face
  span, the row's crest must:
  * curve, with its slope above a minimum;
  * pass below the face foot;
  * or stop: the key line and lit edge end before the face, so the meeting
    reads as water against water.
* **`foot_cover`** stays in the preset. With trough rows, I expect it to
  trigger less often; this is measured, not assumed (§6). The solo swell
  becomes a member of the family (§3.5).
* **Distant breakers sit in the rows, not on slabs.**
  * The row just in front of each distant breaker gets a local shoulder: a
    raised crest along the breaker's base span, wide enough to cover its body
    tails.
  * The breaker therefore appears to rise out of a swell.
  * The breaker's geometry is unchanged.
  * The tails stay drawn; they are covered, as the hero's foot is.

### 3.5 Swells: the solo swell and the near swell, from the same vocabulary

A new band mode for non-breaking `Wave`s, `swell_bands=4`, replaces the
vertical-offset bands.

* **Converging bands (the chart idea applied to a swell).**
  * A swell's top is a graph y(x). Each band boundary is
    y_top(x) − v_k(x), where the band widths w_k(x) grow with distance from
    the crest:
    w_k ∝ (0.3 + 0.7·|x − x_c| / L)^γ · noise.
  * Bands are therefore thin near the crest and wide down the slope. They
    converge toward the crest as the chart bands converge toward the lip, and
    they are not parallel to the outline.
  * A few **pinch points** per swell, where a light band narrows to zero, so
    the dark neighbours merge. Some bands end partway, as `band_ends` does
    for breakers.
* **Tone.** Darkest just under the lit crest, lighter down the slope. The
  current dark block is turned the other way round:
  * the lower slope gets the lighter tones;
  * in dark palettes it stays dark but carries the pale crest and combed lines.
* **Crest edge with texture.**
  * The §3.3 vocabulary at near scale: a broken lit edge, a key line with
    gaps, and on the near swell a few flecks.
  * Foam on the near swell stays minimal (round 2 decision).
* **Small swells riding on it** (near and corner swells only).
  * 1–3 minor crests on the back slope, as low bumps in the top curve, with
    their own lit edges.
  * They break the single clean diagonal, and water has them where a hill
    does not.
  * This changes the swell's silhouette but not the hero's. `_corner_swell`'s
    fit uses the smooth curve, and the bumps are added after the fit, below
    its tolerances.
* **Combed lines.** 3–6 long lines on the swell's surface, following its band
  boundaries and converging toward the crest (the near-row treatment of
  §3.2).

The solo and foot-cover swells take the same mode at a lower contrast. They
read as the nearest sea row, which is what they stand for.

## 4. Implementation outline (for Phase 2)

* **`ukiyo/seamarks.py` (new).** The mark vocabulary: crest segments,
  lit edge, broken key line, fringe cluster (wrapping `F.claw` and
  `_emit_foam`), flecks, combed lines. Used by rows and by swells. Pure
  functions; each takes its own generator.
* **`ukiyo/seafield.py` (new).** `sea_plan(...)` (groups, envelopes, light
  field) and `sea_field(...)`, with the same call signature as `sea_rows` plus
  a wave registry. `sea.py` (v1) is not edited.
* **`waveart.emit_wave`.** A `swell_bands == 4` branch that calls the
  converging-band builder and `seamarks`. Modes 1–3 stay byte-identical.
* **`compose.monumental` and `layouts.monumental`.** If `p["sea"] == "v2"`:
  call `sea_field` instead of `sea_rows`, register waves in the callback, and
  pass `swell_bands=4` to the solo, foot-cover, near and corner swells.
* **Flag.** `sea` with values `v1` (default) or `v2`. It is not part of
  `water=v2` until review. `--set sea=v2` on the CLI. The studio has no
  control (as for `layout`).

## 5. Constraints

### 5.1 Random streams

* **Keys.** The rows draw from new keys:
  * `(comp, "sea", "plan")`: groups, envelopes, light field;
  * `(comp, "sea", "row", k)`: per row; k counts from the horizon and depends
    only on the row count, a function of `density`;
  * `(comp, "sea", "crest", k)`: crest treatments.
* **Swell marks.** They use a generator derived from the swell's existing
  private seed with a new tag, as modes 1–3 already do, so the swell's
  geometry draws do not move.
* **Unused stream.** `sea=v2` does not consume `(comp, "rows")`. Nothing else
  reads that stream, so nothing moves.
* **Trough.** Trough, shoulder and registry are deterministic from
  placements: no draws.
* **Waves unchanged.** Waves draw from the geometry stream in plan order. The
  callback fires at different row depths under v2, but the plan order and
  hence every wave's draws are unchanged. Tested by recording every
  `emit_wave` (wave, placement) under v1 and v2 and requiring them equal (the
  `test_lip_join` recorder).
* **Mark controls.** Marks (`engraving`, `foam`, `fringe`, `dots`,
  `line_weight`) must not change row or swell geometry. The draw counts per
  row are fixed whatever the mark settings, as `swell_row` already does with
  its private generator. `stability_check` plus a `sea=v2` variant of the
  silhouette test.

### 5.2 No change to breakers

* No edit to `wave.py`, `foam.py` or `carve.py`.
* `waveart` changes only in the new swell mode.
* Breakers keep their geometry and marks. Only the rows in front of them
  change, so more or less of a breaker can be visible: that is the point of
  the trough.
* What can change in a breaker's appearance: how much of its face and tails
  shows. This is reported per layout.

### 5.3 Layouts and aspect ratios

* **classic.** Trough under the hero; groups behind; the solo swell in the new
  mode.
* **close.** The rows are a narrow band under a large face, so the trough
  matters most here.
  * The `close` fit measures openness with the horizon line, not the rows, so
    the fit is unchanged.
  * The trough lowers the pocket's visible bottom (more open).
  * Raises (back-side rise, distant-breaker shoulders) are suppressed
    within the hero's face-to-lip span, so they cannot close the pocket.
  * Checked with `closemetrics.py` under `sea=v2`.
* **framed.** Converging-band corner swell with lit crest and riders. The rows
  behind it become visible water instead of hatching.
* **far.** The main beneficiary.
  * Re-enabling `far` in `auto` is a separate decision after the Phase 2
    evidence. Weights stay 0.
* **Aspect ratios.**
  * Envelopes, light patches and group widths are set in canvas units, so
    portrait gets fewer groups per row and ultrawide more, instead of
    stretched ones.
  * Row count stays a function of height and `density`.
  * Tested at 0.625, 1.6 and 2.4.

### 5.4 Build time

Today the rows cost about 0.03 s of a monumental build: 12 rows, 1–6% of
0.5–0.8 s (seeds 1–6, `layout` classic, far, framed). Atmospheric is the
exception: rows are about 88% of its 0.11 s.

Expected under v2:
* The plan and trough are numpy-cheap.
* Combed lines and broken key lines are a few more ribbons per row.
* Fringe clusters go through the foam union and are the costly part.

Estimate: **rows +0.05–0.2 s per monumental build**, and about +0.02–0.05 s
per swell. The budget I propose is ≤ +0.3 s mean at 1.6, measured
same-machine. `close`'s 4 s is fit time and is not affected.

## 6. Phase 2 evidence and measures

Evidence, as requested:
* matched sheets `sea=v1 | sea=v2` for classic, close, framed and far, in
  landscape (1.6) and portrait (0.625);
* the 30-seed monumental sheet with `layout=auto`;
* curated 05 before and after;
* native crops of the near rows and of the near swell;
* the failure list.

Proxies, each reported against v1:

| proxy | measures | for |
|---|---|---|
| straight-edge-across-face | length of row crest within the hero's face span with \|slope\| < threshold and above the face foot | §3.4 fence |
| foot-cover triggers | count over 30 seeds, v1 vs v2 | §3.4 |
| slab area | visible area of distant-breaker body beyond its row cover | §3.4 slabs |
| crest-height spread | per row, ratio of 90th to 10th percentile hump height; per field, share of dominant rows | §3.1 lattice |
| marks per unit length by depth | count of key, lit-edge and dash marks per canvas unit, binned by depth | §3.2 |
| row white area / hero foam area | | §3.3, quietness |
| build time | mean / max over 10 seeds, same machine | §5.4 |

Invariant tests:
* `sea=v1` byte-identical (all existing fixtures);
* waves identical under v1 and v2 (recorder);
* mark controls never move row or swell silhouettes;
* rows finite and valid at three aspects;
* other compositions unchanged unless opted in.

## 7. Decisions I would like from you

1. **Scope of Phase 2.** I propose monumental only (all four layouts,
   including the swells).
2. **Turbulent and atmospheric** call the same row function.
   * Under my proposal they keep v1 unless `sea=v2` is passed to them
     explicitly.
   * Phase 2 would render a matched turbulent / atmospheric check with
     `sea=v2` forced and report whether it is neutral, better or worse, without
     making it their default.
   * Turbulent rows are storm-scale and dense. Atmospheric rows are its
     character (88% of its build), so I would not change them silently.
   * Alternative: extend v2 to turbulent in Phase 2 as well.
3. **Riders on the near swell.** They change the corner swell's silhouette
   slightly. That is acceptable to me as part of the swell, not the breakers,
   but you asked for a minimal foam swell in round 2; riders add lit crests,
   not foam. OK?
4. **`foot_cover` under `sea=v2`.** Keep as is and measure (my default), or
   switch it off with `sea=v2` if the trough rows make it unnecessary.
5. **Hero's visible area.** Trough rows show more of the face and hollow,
   which changes how much of the hero is visible in the same seed. Is that
   acceptable as the intended change, with the before/after reported?

## 8. Not proposed here

* New foam models.
* Reflections or boats.
* A new horizon or land treatment beyond the mist band in §3.2. The faint land
  in `framed` stays on the list from §9.5.
* Animation.
* Re-enabling `far` in `auto` (separate decision).

## 9. Decisions on the note (2026-12-05)

* Approved. Phase 2 is monumental only: all four layouts and both swells
  (the solo / foot-cover swell and the `framed` / `far` near swells).
* Turbulent and atmospheric stay on the v1 rows. The report includes a
  forced `sea=v2` comparison for both (experiment-only, §10.6).
* Small waves on the near swell: yes, few and small, lit crests without foam,
  never reading as competing breakers.
* Keep `foot_cover`; report how often it still triggers under `sea=v2`.
* More of the hero showing (trough): yes, intended.

Added constraints:

* **Crest restraint.** Most of each row's crest length is plain or carries one
  quiet treatment. Fringes and flecks are accents with a cap per row. No
  confetti.
* **Light patches** are flat printed gradients (bokashi), not airbrushed glows.
* **Near rows** use the pinching band mode, not long lines parallel to the
  surface, so they don't recreate the strata look.
* **Mist band:** check sun/mist overlap (monumental 7 and 10).
* **Cost:** a check that the build cost stays under +0.3 s per build.

## 10. Phase 2 record (2026-12-05): `sea=v2` behind a flag

**Hypothesis.** A planned sea, drawn after the breakers, makes the water
around the monumental hero read as one coherent body. The plan uses swell
groups, depth-scaled marks, a restrained crest vocabulary, a trough at the
hero, shoulders over distant breakers, and pinching bands on the swells. The
v1 lattice and strata should go, without touching any breaker.

**Status.** It is retained behind `sea=v2` and the default stays `sea=v1`.
Promotion waits for review. No existing image changes: every v1 path is
untouched, which the tests check.

### 10.1 What was built

| file | content |
|---|---|
| `ukiyo/seafield.py` (new) | `sea_field`: the plan (roles, patches, mist band), one profile per row, trough, shoulders, row fills and mark dispatch; records `sc.meta["sea_v2"]` |
| `ukiyo/seamarks.py` (new) | pinching bands, band colours, lit edge, key segments, flecks, fringe, small riders, `swell_marks` |
| `ukiyo/compose.py` | `sea` style key (`v1` default; unknown values raise); `_mon_rows` dispatch; `_sea_reg` wave registry; `_solo_swell` marks; v2-only `foot_cover` search speed-ups |
| `ukiyo/layouts.py` | wave registrations; near and corner swells use the v2 marks (`swell_bands` 5) and riders |
| `ukiyo/waveart.py` | `swell_bands` 4 (quiet) and 5 (strong) call `seamarks.swell_marks`; modes 1–3 are unchanged |
| `tests/test_sea.py` (new) | default is v1; unknown value raises; breakers and the near-swell fit are identical under v2; mark controls never move the silhouette; geometry is finite, valid and deterministic; other compositions ignore `sea`; accent caps hold; the trough exists |

**Streams.** Every v2 stream is a new key, so v1 streams draw exactly as
before:

- `("mon","sea","plan")` draws the plan.
- `("mon","sea","row",k)` draws the geometry of row k.
- Each mark family gets its own generator, seeded `[mseed, j]`:
  1. near bands
  2. middle strokes
  3. crest treatment
  4. fringe
  5. flecks

  Changing a mark control therefore never moves the geometry (tested).
- Riders on a near swell take one draw from that swell's stream, after the
  swell is emitted.

**Main constants** (`seafield.py`):

- `T_EXP=1.3`
- `NEAR_D/MID_D/FAR_D=0.3/0.6/0.85`
- trough `DIP=0.15·s`, falloff `(1, .55, .25)` over the first three rows
  after the wave
- `PATCH_MAX=3`, `FRINGE_CAP=1`, `FLECK_CAP=2` per row

**Added constraints (§9), as implemented:**

- **Crest restraint.** A crest treatment covers a run of humps with gaps
  (p=0.2). The fringe appears on dominant rows only, nearer than depth 0.6,
  at most 1 per row. Flecks are capped at 2 per row.
- **Bokashi patches.** Each patch is one polygon with one flat 4-stop
  gradient (a trapezoid). The first version was three abutting pieces, which
  left antialiasing seams; that was fixed before the final renders.
- **Near rows** use pinching bands that converge on the crest, not lines
  parallel to the surface.
- **Trough.** It is one-sided: no dip behind the face foot, a smoothstep rise
  toward the lip, and an ease-out beyond the tip. A centred trough first
  produced a flat basin across the face, and doubled the `foot_cover`
  triggers in `classic`.

### 10.2 Evidence (git-ignored, `experiments/sea/r1/`)

Commands are in `experiments/sea/run_r1.sh`; the tools are in
`experiments/sea/tools/`.

| what | path |
|---|---|
| matched pairs v1 \| v2, seeds 2, 9, 12, 27, at 1200×750 and 600×960 | `pairs/pairs_{classic,close,framed,far}_{1.6,0.625}.jpg` |
| 30-seed monumental sheet, `layout=auto`, 1.6 | `sheets/v1/`, `sheets/v2/sheet_auto_a1.6.jpg` |
| curated 05 (seed 9, 2000²) before / after | `crops/curated05_v1.jpg`, `crops/curated05_v2.jpg` |
| native crops: near rows (far s27) and near swell (curated 05) | `crops/nearrows_far27_v*.jpg`, `crops/nearswell_c05_v*.jpg` |
| forced v2 on turbulent (3, 8, 11) and atmospheric (1, 2, 6), experiment-only | `pairs/forced_turbulent.jpg`, `pairs/forced_atmospheric.jpg` |
| sun / mist check, auto seeds 7 and 10 | `pairs/pairs_sunmist_auto_1.6.jpg` |
| metrics, 30 seeds per layout and aspect | `metrics/m_*.json` (`seametrics.py`) |
| close-layout openness under v2 | `metrics/close_open_v2.json` |
| timing | `timing_1.6.json`, `timing_0.625.json` |

The earlier iteration's evidence (before the trough and `foot_cover` fixes)
is kept in `experiments/sea/r1_pre/`.

### 10.3 Metrics, seeds 1–30 (v1 → v2)

Definitions are in the `seametrics.py` docstring.

- *slab* is the visible area of distant-breaker body tails, summed over the
  seeds.
- *marks* is the key and contour operations at row depths per canvas unit of
  width.
- *foot* is the number of seeds where `foot_cover` fired.

| layout | aspect | slab | foot | fence > 0.05 | marks mid (near / far) | amp_cv |
|---|---|---|---|---|---|---|
| classic | 1.6 | 0.316 → 0.179 (−43%) | 16 → 21 | 1 → 1 | 139 → 11 (127 / 143 → 1 / 1) | 0.49 → 1.03 |
| classic | 0.625 | 0.117 → 0.073 (−38%) | 12 → 22 | 0 → 0 | 180 → 13 | 0.46 → 0.93 |
| close | 1.6 | 0.144 → 0.043 (−70%) | 6 → 0 | 0 → 0 | 140 → 11 | 0.53 → 1.33 |
| close | 0.625 | 0.059 → 0.022 (−62%) | 6 → 3 | 0 → 0 | 180 → 13 | 0.50 → 1.06 |
| framed | 1.6 | 0.398 → 0.237 (−40%) | 13 → 22 | 0 → 2 | 138 → 11 | 0.47 → 0.92 |
| framed | 0.625 | 0.149 → 0.105 (−30%) | 2 → 22 | 0 → 0 | 179 → 13 | 0.45 → 0.92 |
| far | 1.6 | 0.780 → 0.491 (−37%) | 0 → 0 | 1 → 0 | 137 → 11 | 0.44 → 0.86 |
| far | 0.625 | 0.341 → 0.273 (−20%) | 0 → 0 | 2 → 1 | 178 → 13 | 0.44 → 0.85 |

- **Close-layout openness** is unchanged: closed pockets in seeds 18 and 27,
  as under v1; crest margin/cut 20/10; no skim.
- **Row foam over hero foam** (white): the medians are unchanged (0.001–0.024
  either way).
- **Breakers:** identical under v1 and v2 (tested).

### 10.4 Build cost

Measured with `timing.py`, run alone and sequentially on the same machine
(arm64, the repo `.venv`), seeds 1–10. Δ is v2 minus v1.

| layout | Δ mean / max at 1.6 (s) | Δ mean / max at 0.625 (s) |
|---|---|---|
| classic | −0.11 / +0.22 | +0.02 / +0.20 |
| close | +0.00 / +0.42 * | −0.15 / +0.15 |
| framed | +0.11 / +0.27 | +0.03 / +0.36 ** |
| far | −0.02 / +0.03 | −0.03 / +0.02 |
| auto | −0.14 / +0.25 | +0.05 / +0.26 |

\* Close s8 is noise. In three repeats v2 was faster than v1 (3.30–3.47 s
against 3.39–3.53 s); close builds take about 3.5 s and vary by ±0.2 s.

\*\* Framed portrait s4 repeats at +0.22 to +0.24 s. That seed triggers
`foot_cover` only under v2, so it pays for the search.

**The mean cost is under +0.3 s in every layout.** In repeats, the worst
single build is about +0.24 s. Most of the v2 cost is in `foot_cover`, not
in the rows, so the change makes some seeds cheaper.

### 10.5 Sun / mist (monumental 7 and 10)

There is no overlap. In both seeds the sun sits well above the mist band, on
the cloud band, as under v1. The mist band stays within its height above the
horizon.

### 10.6 Forced v2 on turbulent and atmospheric (experiment only)

`forced_other.py` monkeypatches the rows; nothing in `ukiyo/` changes.

- **Turbulent.** v2 removes the lattice, but it also removes the agitation
  that is the point of that composition. Between the breakers it reads as
  calm, banded water. Keeping turbulent on v1 looks right.
- **Atmospheric.** The patches become large pale blocks, which suit a moonlit
  sea (s2) better than a dusk one (s1). The v1 fine rows carry the mood
  better. Keeping atmospheric on v1 looks right; any adoption would need its
  own tuning.

### 10.7 Observations and judgements

**Observed in the renders:**

- The v1 lattice is gone in every layout: middle and far marks drop by about
  12×.
- Rows vary in size (amp_cv about 2×).
- The hero shows more face over the trough.
- Near swells show bands that fan out and converge on the crest, with a lit
  edge.

**Judgement:**

- v2 reads calmer, hazier and more spatial. The sea is paler toward the
  horizon than under v1, partly because of the mist band and the patches.
- The 30-seed `auto` sheet holds together, and there is no confetti.
- `far` now looks like a hero in a hollow of a large sea.

### 10.8 Failures and open issues

1. **The fringe reads as a white sliver.** At native size it is a thin white
   crescent on the dominant near row, without visible fingers (for example
   far s27). It is capped at 1 per row, but it is not yet a convincing crest
   mark.
2. **Sumi swells are still dark masses at thumbnail size.** On framed seeds 9
   and 15 the bands are visible at full size, but in the thumbnail the swell
   is one dark diagonal. Curated 05 is the same.
3. **Slabs are reduced, not eliminated.** About 20–40% of the v1 area
   remains in `far` and `framed`.
4. **`foot_cover` fires more often under v2.**

   | layout | landscape | portrait |
   |---|---|---|
   | framed | 13 → 22 | 2 → 22 |
   | classic | 16 → 21 | 12 → 22 |
   | close | 6 → 0 | 6 → 3 |

   The breakers are unchanged, but the trough exposes more of the face foot,
   so the foot swell appears in seeds where it did not under v1.
   *Superseded (§11.5):* the cause was not the trough. The round-1 riders
   were tagged as sea rows, and the foot test counted them as rows.
5. **Framed landscape fence count goes from 0 to 2** (seeds where a row crest
   runs flat across the hero's face for more than 0.05).
6. **Patches are subtle in monumental.** They are hard to see at thumbnail
   size in most seeds; in forced atmospheric they are strong.
7. **The spread metric is unreliable in portrait** (3 against 31). Narrow
   rows have too few humps for a stable p90/p10, so I do not use it as
   evidence.
8. **Riders are hard to see.** On near swells they are small, as requested.
   On some seeds they read as a thin dark stroke rather than a small lit
   crest (curated 05 near-swell crop).
9. **Not run:** the 120-case robustness protocol under v2 (the metrics cover
   240 monumental builds for validity and determinism, but not the other
   intentions' parameter variations); no hires or gallery regeneration; the
   studio has no `sea` control.

### 10.9 Decision

Retain behind `sea=v2`, defaults unchanged, pending review. Before promotion:

- fix or remove the fringe (1);
- decide whether the higher `foot_cover` rate is acceptable (4);
- revisit sumi swell contrast (2), if it is in scope.

## 11. Round 2 (2026-12-11): middle lines, fringe, riders, sumi contrast

These changes follow the Phase 2 review. Everything is still behind
`sea=v2`, and the defaults are unchanged. Evidence is in
`experiments/sea/r2/` (git-ignored); the commands are in
`experiments/sea/run_r2.sh`.

### 11.1 Middle-ground lines

**Problem.** After round 1 the middle field had only 11–13 marks per unit
width, and it read as empty flat bands (far 9 and 12).

**Change.** New mark family 6, with its own generator, so families 1–5 and
all geometry draw exactly as before. On every row with depth from 0.3 up to
0.85:

- **Count:** fine tapered lines follow the row, drawn from a Poisson
  distribution with mean
  `MID_LINES·((1-u)^1.2·0.7+0.3)·(0.7+0.6·ripple)·(A+0.1)`, where `u` runs
  0→1 from the front of the band to the back. `MID_LINES=45`.
- **Length:** 0.25–1.75 of the row wavelength, skewed short.
- **Offset:** 0.1–0.9 of the gap below the crest, flattened with the offset.
- **Colour:** three in four are light, one in four is darker.
- **Alpha:** falls with depth.

**Amount.** Judged visually at native size and at thumbnail (far 9, 12, 27;
the pairs). The middle reads as organised water, not blank. Counted with
`tools/midlines.py`, seeds 1–10:

| layout | aspect | lines drawn per frame | per unit width | mostly visible (> 50% uncovered) |
|---|---|---|---|---|
| far | 1.6 | 347 | 217 | almost all |
| classic | 1.6 | 364 | 228 | almost all |
| framed | 1.6 | 360 | 225 | almost all |
| far | 0.625 | 141 | 226 | almost all |
| classic | 0.625 | 153 | 245 | almost all |

The "visible" column also counts the rows' other contour marks, so it
slightly overstates the lines alone. The key/contour operations in the
middle-depth bin (`seametrics`, 30 seeds) went from 11–13 to 165–196 per
unit width, against 137–180 under v1. By count that is more than v1. Each
line, however, is thinner, shorter and fainter than v1's marks, and none of
them is a crest key line, so the field still reads calmer than v1 (a
judgement). Test: `test_middle_lines_are_drawn_and_denser_in_front`.

### 11.2 Crest fringe

The white sliver is replaced. `seamarks.fringe` now draws:

- a short stretch, 6–10 finger widths long, instead of up to half a
  wavelength;
- a low tapered root mound on the crest;
- 2–4 hooked fingers, made with `foam.claw` (depth 1, no children), spilling
  to the travel side. They are largest at the crest and smaller forward.

Finger width is `clip(amp·E·U(.2,.3), .004, .009)·(1-.4·depth)`. The cap of
one fringe per row is unchanged. At native size (far 3, far 27) it reads as a
small cresting foam with hooks. The mound behind the fingers can still read
as a small white wedge (a judgement).

### 11.3 Riders on near swells

Each rider is now drawn on the swell's surface, `h·(2–4.5)` below its top
edge, not on the outline. It is a lit band under a small asymmetric ridge,
thickest under the ridge crest and tapered along the flanks, with a thin
darker back above it. A rider is skipped if it would leave the frame. It uses
the same draws: the offset uses a draw that was previously unused. Close-ups
of framed 12 and 2 and far 27 show small pale crest bands. In curated 05, at
2000², one rider reads as a pale lens with a dark rim, close to the
"eye-like" shape AGENTS.md warns against (a judgement, open).

### 11.4 Sumi swell contrast

In `seamarks.band_color`, the light (odd) bands of both swell modes lift by
`0.3·dark`. `dark = clip((0.19 - lum(deep))/0.04, 0, 1)`: sumi 0.85,
storm 0.87, night 1.0, every other palette 0. In the thumbnails of
curated 05 and framed 9 and 15, both landscape and portrait, the near swell
now shows two tones; before, it read as one dark mass.

### 11.5 Correction: what drove `foot_cover` in round 1

§10 attributed the higher `foot_cover` rate to the trough. A bisection on the
round-1 commit shows the cause was the round-1 riders. They were filled with
tag `"swell"` and drawn before `foot_cover` ran, so the foot test counted
them as sea rows. Putting the round-1 riders back into the round-2 code
restores 22 of 30 triggers in framed portrait and in classic portrait.
Separately, the test counted row-depth foam (fringe and flecks) as wave
cover. Under `sea=v2` only, `compose._sea_mark_depths` now excludes it; v1
is unchanged.

With marks on and with marks off (fringe, flecks, middle lines; riders
stubbed), the decision is identical on 30 seeds each for framed and classic
at both aspects. Test: `test_sea_marks_never_move_foot_cover`.

`foot_cover` counts, of 30 seeds:

| layout | aspect | v1 | v2, round 1 | v2, round 2 |
|---|---|---|---|---|
| classic | 1.6 | 16 | 21 | 17 |
| classic | 0.625 | 12 | 22 | 12 |
| close | 1.6 | 6 | 0 | 0 |
| close | 0.625 | 6 | 3 | 3 |
| framed | 1.6 | 13 | 22 | 10 |
| framed | 0.625 | 2 | 22 | 3 |

You accepted the round-1 rate, and the rate is now close to v1.

### 11.6 Other metrics and cost

The remaining metrics are unchanged from §10.3: slab, fence counts, white
and close-layout openness.

**Cost.** Measured with `timing.py`, run alone on the same machine, seeds
1–10. Δ is v2 minus v1.

| aspect | layout | Δ mean (s) | Δ max (s) |
|---|---|---|---|
| 1.6 | classic | −0.18 | — |
| 1.6 | close | +0.13 | +0.59 * |
| 1.6 | framed | −0.01 | — |
| 1.6 | far | −0.01 | — |
| 1.6 | auto | −0.18 | — |
| 0.625 | classic | −0.07 | — |
| 0.625 | close | −0.01 | — |
| 0.625 | framed | −0.02 | — |
| 0.625 | far | −0.01 | — |
| 0.625 | auto | +0.00 | +0.24 |

\* Close s3 at 1.6 is noise. In three repeats each, v1 took 5.88–6.52 s and
v2 took 6.06–6.13 s.

**Tests.** The full suite passed after all changes: 202 passed, 888 s.

### 11.7 Evidence

| what | path |
|---|---|
| matched pairs, seeds 2, 9, 12, 15, 27 | `pairs/pairs_{far,framed}_{1.6,0.625}.jpg` |
| curated 05 at 2000², before / after | `crops/curated05_v1.jpg`, `crops/curated05_v2.jpg` |
| curated 05 thumbnail | `crops/curated05_v2_thumb.jpg` |
| native near rows (far s27) | `crops/nearrows_far27_v*.jpg` |
| middle rows (far s12) | `crops/midrows_far12_v*.jpg` |
| metrics | `metrics/m_*.json` |
| timing | `timing_*.json` |
| test log | `pytest_full.txt` |

### 11.8 Open issues

1. **Middle-line count.** The amount is a judgement. By count it is above
   v1. In far 27 the row just behind the near swell carries many long,
   nearly parallel lines, which approaches the strata look at native size.
   `MID_LINES` is the single knob.
2. **One rider reads as a lens** with a dark rim (curated 05).
3. **Framed 9 portrait:** the near swell's pinching bands meet in a sharp
   pale chevron near the bottom edge. It is visible at thumbnail size.
4. **Still open from §10.8:** slabs are reduced, not eliminated; framed
   landscape fence count 0→2; patches are subtle; the spread metric is
   unreliable in portrait.
5. **Not run:** the 120-case robustness protocol under v2; hires or gallery
   regeneration; there is no studio control.

## 12. Round 3 and promotion (2026-12-11)

### 12.1 The three pre-promotion fixes

Evidence is in `experiments/sea/r3/` (git-ignored). Files named `before_r2_*`
are the round-2 state.

**Near swell read as a road.** In far 2, 15 and 27 the swell's bands
converged to one central apex. The portrait chevron (framed 9) and the
curved lanes (framed 12, 15) had the same cause: `swell_marks` called
`pinch_bands` with a single crest, so band widths grew symmetrically with the
distance from it. The new swell mode, `pinch_bands(..., along=(va, vb, conv))`,
works as follows:

- **Convergence:** 2–3 points spread over the swell's visible span, never at
  its centre. Each band shifts them by its own jitter, so no two bands share
  an apex.
- **Smooth widths:** convergence is a gaussian dip of at most 0.35, and
  pinches are gaussian too. Ends are smoothsteps placed along the length.
  Any kink in a band's width read as a corner, chevron or wedge.
- **Fixed lanes:** a lane's centre comes from the full band widths, so a band
  that ends leaves a gap instead of shifting the bands below it. This removed
  the U-shaped snaking lane.
- **Smoothed reference:** offsets are taken from a smoothed top, sigma 0.08 of
  the visible span, so lanes follow the swell's run rather than every bend.
- **Calmer widths:** width noise is halved in swell mode.

Near rows keep the round-2 mode. Pairs: `pairs/pairs_far_1.6.jpg` and
`pairs/pairs_framed_0.625.jpg`, against `before_r2_*`. Judgement: the bands
now run along each swell with off-centre pinches, with no apex, chevron or
U-lane in far 2, 9, 12, 15, 27 or framed 2, 9, 12, 15, 27, at either aspect.

**MID_LINES 45 → 35, with more variation.**

- Lengths are heavy-tailed, from 0.15 to 1.95 of the row wavelength.
- Lines longer than 0.6 wavelength are broken into 2–3 dashes, with gaps of
  25–60%.
- Every line drifts in offset along its length by up to ±9% of the gap, so
  neighbours are never parallel.

Counts over seeds 1–10:

| layout | aspect | lines per frame | per unit width | dashes per frame |
|---|---|---|---|---|
| far | 1.6 | 295 | 184 | 472 |
| classic | 1.6 | 298 | 186 | 482 |
| classic | 0.625 | 124 | 199 | 200 |

`meta["mid_strokes"]` and `meta["mid_lines"]` record the two counts. Far 27
near rows at native size (`crops/nearrows_far27_v2.jpg`) show no long
parallel runs.

**Riders are open shapes.** The lit band tapers to a point at the steep
front. Along the long back slope it dissolves through a gradient to alpha 0,
so there is no closed outline. The dark back covers only the front up to
just past the ridge crest. Curated 05's two riders
(`crops/riders_curated05_v2.jpg`) are pale tapering marks with no dark rim,
open at the back. Test: `test_riders_are_open_shapes`.

### 12.2 Promotion

- **`sea=v2` is part of `water=v2`.** `WATER["v2"]["sea"] = "v2"`. It is
  monumental only; the other compositions ignore `sea` (tested). `water=v1`
  keeps the v1 rows.
- **`far` in `auto`.** Weights (classic, close, framed, far):

  | aspect | weights |
  |---|---|
  | portrait | 0.55, 0, 0.45, 0 (unchanged) |
  | landscape | 0.3, 0.3, 0.3, 0.1 |
  | ultrawide | 0.25, 0.2, 0.4, 0.15 |

  `layouts.PICK_ORDER = (classic, far, close, framed)` places far's interval
  at the top of classic's old one. Only seeds that picked classic can move
  to far: 29 of 300 landscape seeds and 46 of 300 ultrawide. Every close and
  framed pick is unchanged (`test_far_only_takes_seeds_from_classic`).

  Picks for seeds 1–300, as classic / close / framed / far:

  | aspect | picks |
  |---|---|
  | portrait | 163 / 0 / 137 / 0 |
  | landscape | 86 / 93 / 92 / 29 |
  | ultrawide | 69 / 66 / 119 / 46 |

- **Seed break.** Every monumental v2 seed changes, because the sea is new in
  every layout; seeds that moved to far also change layout. To reproduce a v2
  image made before the promotion, add `--set sea=v1`, and also
  `--set layout=<layout_resolved>` from its JSON. The layout is only needed if
  the seed's pick moved to far.
  `tests/fixtures/v2_pre_sea_digests.json` holds 25 cases, made at `6f3a090`:
  monumental 1–12 and 22 at 1.6; 5, 9 and 12 at 0.625; 3 and 21 at 2.4; 9 at
  1.0; and turbulent, ornamental and atmospheric. It is checked with
  `sea=v1` and the recorded layout. The older fixtures (pre-layout,
  pre-lip-join) now pin `sea=v1`. `v2_digests.json` was regenerated.

### 12.3 Validation

**Tests.** The full suite gave 227 passed and 1 failed. The failure was
`test_bands.py::test_water_v2_is_exactly_its_flags_and_overrides_win`: its
own copy of the `water=v2` flag set lacked `sea="v2"`. With that fixed,
`test_bands.py` passes 30 of 30.

**Stability.** `prototypes/stability_check.py`: 0 differing pixels in all 20
cases.

**The 120-case protocol, geometry side** (`tools/validate120.py`). It covers
30 seeds × 4 intentions with the robustness variations at 1.6, plus
monumental at 0.625 and 2.4: 180 builds in total. Each case is checked for
finite operations, valid sea and swell polygons, and an identical digest on
a second build. **0 failures.**

| monumental | picks, classic / close / framed / far | `foot_cover` fired | build mean / max (s) |
|---|---|---|---|
| 1.6 | 9 / 7 / 10 / 4 | 14 | 1.63 / 5.56 (close) |
| 0.625 | 15 / 0 / 15 / 0 | 12 | 0.65 / 1.03 |
| 2.4 | 7 / 5 / 12 / 6 | 11 | 1.52 / 5.15 (close) |

**Robustness sheets** are in `experiments/sea/promotion/robustness/`
(`tools/robustness.py --n 30`). Judgement on the monumental sheet: coherent,
no lattice; the far picks (1, 8, 19, 30) read as a small hero in a large sea.

**Gallery.** Regenerated: curated, proofs, contact sheets and hires previews,
with JSON. `docs/img/curated_pre_sea/` holds the curated set as it was before
(`6f3a090`); since 2026-12-11 it is the git tag `gallery-pre-sea` (README,
Earlier galleries).

Effects on the gallery:

- **Curated.** 02 (s1, 1.6) moved from classic to far. 01 (close),
  03 (framed), 04 (classic, 2.33) and 05 (framed) keep their layouts and get
  the new sea. Before and after: `experiments/sea/promotion/curated_before_after.jpg`.
- **Other compositions.** Every non-monumental image is byte-identical; only
  its JSON gained `"sea": "v2"`.
- **Hires.** Monumental s5 at 7680×4800: 3.6 s geometry, 26.2 s raster.

**Follow-up (2026-12-11).**

- **Curated 02** (s1) is pinned to `layout="classic"`; `auto` picks far for
  it since the promotion. Its JSON records `"layout": "classic"`. It has no
  `layout_resolved`, because a forced classic layout bypasses the layout
  module.
- **Curated 17** is new: monumental s27, `layout="far"`, 2400×1500. It is
  appended, so 01–16 keep their numbers. It was chosen from the 30-seed far
  sheet with curated (default) parameters,
  `experiments/sea/curated_far/sheet_far_defaults_a1.6.jpg`. Known
  defect: the distant breaker at the right ends in a lighter slab with a
  straight left edge (§12.4).
- **Command:** only those two entries were regenerated, with
  `python tools/gallery.py curated 2,17`.
- **Tests:** the full suite on `main` at `8418fe5` passed, 228 tests.

### 12.4 Known issues carried forward

- Slabs (distant-breaker body tails) are reduced, not eliminated (§10.8).
- Patches are subtle in monumental.
- The fringe's root mound can read as a small white wedge.
- `close` build time is unchanged at about 3.5–5.5 s.
- No studio control for `sea` or `layout`.
- `MID_LINES` is a judgement; by count it remains above v1's middle field,
  with thinner, shorter, broken marks.

## 13. Distant-breaker slab: `slab_fix` (2026-12-11, branch `breaker-slab`)

Only under `sea=v2`. Developed as an experimental flag, off by default;
in the `water=v2` preset since its promotion (§13.7).

### 13.1 Diagnosis

- **What draws the slab.** It is the distant breaker's own body polygon:
  the `grad body` op emitted by `waveart.emit_wave` for a breaker
  registered as kind `far`.
  - Below the waterline, that polygon has flat tails at about local y 0
    and vertical ends. In s27 the ends are at local x −2.69 and +3.0. It
    closes at y = −3.
  - It is filled in the body's own lighter gradient.
  - It is drawn after the row behind it and before the row in front.
  - The shoulder (§10) raises the front row by at most 0.35·s, too little
    to cover a gap of about 1.3·S (s27).
- **Candidates tested on curated 17** (crop x 1900–2400, y 620–960 of
  2400×1500; `experiments/slab/r0/diag_s27.jpg`):

  | panel | change | result |
  |---|---|---|
  | B | outlines | shows the box |
  | C | far-breaker bodies removed | slab gone |
  | D | light patches removed | no change |
  | E | shoulders off | slightly more slab |

  The row rise patch and patches are therefore not the cause.
- **Frequency** under `main`, seeds 1–30, monumental, curated parameters.
  - Tool: `experiments/slab/tools/slabcount.py`.
  - Metric, per breaker, in the breaker's own S:
    - visible body area below local y 0.02, not covered by anything drawn
      later;
    - visible straight edges below the waterline: near-vertical or
      near-horizontal segments of at least 0.2·S.
  - A breaker counts as a slab if the area exceeds 0.5·S² or the edges
    exceed 0.3·S.

  | set | kind `far` | slab | seeds with slab |
  |---|---|---|---|
  | far, 1.6 | 90 | 57 | 28/30 |
  | auto, 1.6 | 90 | 22 | 14/30 |
  | auto, 0.625 | 30 | 14 | 14/30 |

  The slab is not specific to `far`: under `sea=v2` it shows in classic and
  framed too. (The first count, in r0, used a 0.15·S² threshold and gave
  81/98, 27/92 and 18/33. That threshold is too low once a fade is legitimate;
  see §13.3.)

### 13.2 Algorithm (`seafield.trim_breaker`, `seafield.slab_rise`)

**Hump.** The hump is the run of the body's top outline above `SLAB_ON`
(0.05) that holds its peak. The cut curve is flat under the hump and rises
by a smoothstep over `SLAB_TAPER` (0.5 wave scales) beyond it, up to
`SLAB_TOP` (0.2, just above the sea line at local 0.15). Polygons are
clamped to the curve, and edges are subdivided where they cross it. Every
vertex above the curve is kept exactly.

**Body.**
- It is cut at the skirt `SLAB_SKIRT` (−0.35).
- Its gradient is re-anchored to end there and stays opaque:
  - its own colours above `SLAB_TOP`, unchanged;
  - a smoothstep blend down to `SLAB_FADE` (−0.3);
  - below that, the colour of the row behind it, the last `swell` grad drawn
    before it, at the same height.
- Over open sea the lower edge therefore disappears into the same tone. The
  tails end in a taper.
- An earlier design used an alpha fade, kept in the r1 notes. It was
  rejected: over a twin in s18 the wave behind showed through the faded
  body.

**Marks.** Bands, engraving and key lines are cut at `SLAB_MARK` (0.05).
Before the cut, each key-line ribbon narrows to zero width by a smoothstep
over `SLAB_KEY_TAPER` (0.15·S of arc length), measured along its centreline
from where that centreline meets the cut (`_taper_ribbon`). The back key
line then ends in a point instead of being sliced off. Foam, foam key and
spray are not touched. No op is added or removed.

**Overlap rise.** At the first row drawn in front of the breaker,
`slab_rise` checks whether more than 5% of the band between the skirt and
that row lies on an earlier wave body (a twin, or a farther breaker). If it
does, that row rises in a broad swell:
- up to 0.05·S above the skirt under the hump;
- each side easing out over three times its height;
- capped at 2·S;
- never in the hero's face-to-lip span (`no_raise`).

Otherwise the rows are untouched; shoulders and dips are as in `main`.

**Draws and plumbing.** No random draws. `compose._sea_reg` and the `far`
branches in `compose`/`layouts` pass the breaker's first op index.

### 13.3 Results

**Curated 17 at native resolution** (`experiments/slab/r1/s27_crop.jpg`,
`s27_zoom2x.jpg`). The slab is gone. The hump's lower body runs into the
row tone with no edge. The breaker's lip, foam and outline above the sea
line are unchanged.

What disappears is the key line that followed the tail top below the
waterline: the old upper edge of the slab. No row rises in s27.

*Key taper (follow-up after review).* In the reviewed version the back key
line ended square where it met the mark cut, which read abrupt at 2×. It now
narrows to a point over 0.15·S before the cut
(`experiments/slab/r2/s27_key_zoom2x.jpg`: main, reviewed `slab_fix`, and
`slab_fix` with the taper, each a 280×130 crop of 2400×1500 at 2060,700
shown at 2×).

**Overlap cases.**
- **s18 far** (`s18_twin.jpg`): a breaker stands in front of the twin. The
  row rises into a broad swell over the twin's foot, and the small breaker
  stands in it.
- **s22 and s25 far** (`s22.jpg`, `s25.jpg`): the same treatment applies;
  no slab remains.
- **Known: in s18 far the front breaker loses its body.** The rising row
  covers most of the small breaker's body, so its claws read as foam on a
  swell rather than as a breaker standing in front of the twin. This is
  accepted for now; a better treatment would keep more of its body above
  the row (for example a lower rise with a shorter skirt) without
  re-exposing the slab.

**Counts after the fix.** Same tool and metric; seeds 1–30. Under
`slab_fix` the area is weighted by how much of the body's own colour remains
(1 above 0.2, 0 at −0.3). Area over an earlier wave counts fully.

| set | kind | before: slab / med area / max | after: slab / med area / max | edges > 0.3·S, before → after |
|---|---|---|---|---|
| far 1.6 | far (90) | 57 / 0.96 / 10.6 | 3 / 0.16 / 1.05 | 20 → 0 |
| far 1.6 | twin (8) | 2 / 0.32 / 1.03 | 0 / 0.13 / 0.29 | 0 → 0 |
| auto 1.6 | far (90) | 22 / 0.00 / 7.8 | 0 / 0.00 / 0.31 | 5 → 0 |
| auto 0.625 | far (30) | 14 / 0.45 / 6.6 | 0 / 0.06 / 0.31 | 9 → 0 |

The 3 remaining in far are s18, s22 and s25. Each is a breaker in front of
another wave. Its lower hump (local −0.3 to 0) is counted fully because it
lies over a body, and by inspection it is the breaker's real lower body, not
a slab. Twins improve only through the rise in front of them; their own
ops are unchanged.

**Sheets.** The 30-seed sheets before and after are in
`experiments/slab/r1/sheets/`: far 1.6, auto 1.6, auto 0.625 (portrait),
with `cmp_*` halves. At sheet scale the differences are small. The hero,
near swell, sky and foam do not change.

**Not touched.** The flat dark shape at lower left in far s16 is visible
before and after, and is not a `far` breaker. The twins' own body tails
also remain, as on `main`: they are hero-like waves, out of scope here.

### 13.4 Tests (`tests/test_slab.py`)

- **Flag off is byte-identical to `main`.** Default and `slab_fix=0` are
  checked against `tests/fixtures/v2_pre_slab_digests.json`, made at
  `940cfd8`: 11 cases across far, auto landscape, auto portrait and classic
  2.4.
- **No-op under `sea=v1`.**
- **Flag on changes only distant breakers and their row:**
  - every changed op is at a far breaker's depth (never foam, foam key or
    spray) or belongs to a row listed in `slab_rises`;
  - op count, shoulders, dips, rows, `foot_cover` and layout info are
    identical.
- **Rise behaviour:** no rise in s27; a rise in s18.
- **Body checks:**
  - no body point below the skirt;
  - every original vertex above the skirt cut is kept;
  - the body is opaque;
  - colour is unchanged above `SLAB_TOP` and equals the row-behind colour
    below `SLAB_FADE`.
- **Key taper:** a ribbon crossing the cut narrows monotonically to zero
  width at the crossing and is unchanged farther than `SLAB_KEY_TAPER`.
- **Determinism.**

### 13.5 Commands

```bash
python experiments/slab/tools/diag.py experiments/slab/r0/diag_s27.jpg 27 far 2400 1500 1900,620,2400,960
python experiments/slab/tools/pair.py experiments/slab/r1/s27_crop.jpg 27 far 2400 1500 1900,620,2400,960
python experiments/slab/tools/keytaper.py experiments/slab/r2/s27_key_zoom2x.jpg 27 far 2400 1500 2060,700,2340,830
python experiments/slab/tools/slabcount.py far 1.6 OUT.json 1-30 '{"slab_fix":1}'   # and auto 1.6, auto 0.625; '{}' for before
python experiments/slab/tools/summ.py
python experiments/slab/tools/sheet.py OUT.jpg far 1.6 '{"slab_fix":1}'
python -m ukiyo.cli --comp monumental --seed 27 --set layout=far --set slab_fix=1 -W 2400 -H 1500 -o s27_fixed.png
```

### 13.6 Open

- **Promotion:** see §13.7.
- **Overlap case (known):** see §13.3, s18 far: the front breaker's body is
  mostly covered by the rising row, so its claws read as foam on a swell.
- The fade target is the row behind. Where a light patch or row marks lie
  under the faded lower body, they are covered there, as they were by the
  slab. No visible patch edge was found in the inspected crops, but this
  was not measured.
- The metric is a geometric proxy, not a visual judgement.
  - The 0.5·S² area threshold was adopted after the first after-fix run.
    The original 0.15·S² also flags the intended fade below the waterline,
    so it can't tell a fade from a slab.
  - At 0.15·S², after the fix, the kind `far` counts are 47/90 (far),
    18/90 (auto 1.6) and 13/30 (portrait), all with zero straight edges.
    The 0.15 figures before the fix are in §13.1.

### 13.7 Promotion (2026-12-11)

Approved after review, with two follow-ups: the key-line taper (§13.2,
§13.3) and the s18 overlap case recorded as known (§13.3).

- **Preset.** `water=v2` gains `slab_fix=1`.
- **Seed break.** Every monumental v2 seed with a distant breaker changes:
  all monumental curated entries (01–05, 17) and the monumental hires print
  do. To reproduce a monumental v2 image made before the promotion, add
  `--set slab_fix=0`; `tests/test_slab.py::test_flag_off_is_main` checks it
  against `tests/fixtures/v2_pre_slab_digests.json` (made at `940cfd8`).
  `sea=v1`, `water=v1` and the other compositions are unchanged.
- **Fixtures.** `v2_digests.json` regenerated: the four monumental cases
  change, turbulent, ornamental and atmospheric are identical.
- **Gallery.** Curated 01–05 and 17 regenerated (02's JSON now records
  `layout_resolved: classic`); the previous images and JSON are kept in
  `docs/img/curated_pre_slab/` (replaced the same day by the git tag
  `gallery-pre-slab`; README, Earlier galleries). Proofs, contact sheets and the monumental
  hires preview regenerated.

## 14. Polish round: `fringe_root` and `patch_light` (2026-12-12, branch `polish`)

Two of the four polish fixes, each off by default. The others are
`curl_clip` (TURBULENT.md §18, which also holds the round's overall
sheets, byte-identity tests and timing) and `hole_round` (ASSESSMENT.md
§15). Both settings reach the drawing through `sc.meta["params"]` and
use no draws.

### 14.1 Fringe root (`fringe_root=1`, §12.4 known issue)

- **Problem.** `seamarks.fringe` roots its claws in a closed lens.
  It is `0.45h·sin(πt)^0.9` thick above the crest line and 0.6 of that
  below it, all ringed with ink. At native size it reads as a solid white
  wedge under the fingers.
- **Change.** The mound is `0.3h·sin(πt)^2.5`: thinner, with its ends drawn
  out to nothing. Only 0.1 of it lies below the line. The ink rim tapers
  with it (`rim·sin(πt)^1.2`).
- **First attempt.** The first version kept the full rim, which left a
  thick ink bar with blunt ends along the crest. The tapered rim removes
  it.
- **Effect.** Only foam and foam-key ops change.
- **Cases.** Visible fringes are rare in monumental. Over seeds 1–30 at
  1.6 and 0.625, only 5 are in frame and at least 70% visible
  (`experiments/polish/fringefind.py`, `fix2/visible_fringes.txt`): 1.6 s3,
  and 0.625 s5, s10, s29 and s30. The others lie behind the hero.
- **Images** (inspected): `experiments/polish/fix2/fringe_root_before_after.png`,
  native 2400 px crops at 3x of all five. The wedge is gone and the root
  thins into the crest line.
- **Remaining.** On 0.625 s5 and s30, a small white dot behind the fringe
  now stands apart. It was inside the lens before. It is likely a crest
  fleck (a separate mark); it is unchanged.

### 14.2 Light patches (`patch_light`, §12.4 known issue)

- **Setting.** `patch_light` is a gain on the light patches only (1 = main;
  dark patches are unchanged). Alpha becomes `min(a·g, 0.9)`, and the
  colour moves toward `pale` by `0.3·(g−1)`, capped at 0.8. Each patch is
  still one flat four-stop ramped gradient per row; only band gradient ops
  change.
- **How little they show now.** Flat renders were compared at 480 px
  (1.6) and 300 px (0.625) wide, with patches off (`patch_light=0`)
  against main. The median share of pixels that change by more than 8
  levels is 0.45% at 1.6 and 3.7% at 0.625. Only s8 at 1.6 and s11 at
  0.625 pass 10%.
- **Sheets** (matched monumental, 30 seeds):
  `experiments/polish/fix3/mon_{1.6,0.625}_light{1,1.6,0}.jpg`. Between 1
  and 1.6, only 1.4% (1.6) and 3.4% (0.625) of sheet pixels change by more
  than 6 levels. The two sheets look the same at sheet size (inspected,
  1.6).
- **Seeds where they show** (inspected): `fix3/strengths.png` has 1.6 s8
  and s19, and 0.625 s11 and s29, at 0, 1, 1.6 and 2.2; a native crop of
  s8 is `fix3/s8_1.6_crop_1_vs_1.6.png`.
  - At 1.6, the s8 patch reads as a pale rectangle. Its soft vertical edge
    cuts across several rows instead of following the water.
  - At 2.2, the sun column on s19 reads as a beam, close to the
    airbrushed glow the brief rules out.
- **Recommendation: remove them** (`patch_light=0`). At strength 1 they do
  almost nothing. Where a stronger version shows, it is a block laid over
  the rows rather than light on the water.
- **Code if accepted.** The patch draws stay in `_patches` (fixed draw
  count). The cleanest removal is the gain at 0, or skipping the light
  patch ops; both are draw-neutral.

```bash
python experiments/polish/fringecrops.py before.png '{}'
python experiments/polish/fringecrops.py after.png '{"fringe_root":1}'
python experiments/polish/sheet.py out.jpg monumental 1.6 finished '{"patch_light":1.6}'
python experiments/polish/patchrow.py strengths.png
```

### 14.3 Review and promotion (2026-12-12)

- **Preset.** `fringe_root=1` and `patch_light=0` are in `water=v2`
  (together with `curl_clip=1`, TURBULENT.md §18.7). Reproduce earlier v2
  with `--set fringe_root=0 --set patch_light=1` (and `curl_clip=0`).
- **Light patches.** They are now drawn at zero alpha. `_patches` still
  makes its fixed draws, so no stream moves. Deleting the light-patch code
  is left for a later cleanup.

### 14.4 Cleanup: light-patch drawing removed (2026-12-13, branch `cleanup`)

- **What was removed.** The drawing code for light patches and the
  `patch_light` setting.
- **What stays.**
  - `_patches` still plans light patches with the same fixed draws, so no
    stream moves.
  - They still steer the crest treatment of the rows they cover
    (`in_light`), which is visible.
  - Dark patches are drawn as before.
- **Output.**
  - Pixels: every curated image and the 30-seed monumental and turbulent
    tiles at 1.6 and 0.625 (137 renders) are byte-identical before and
    after (`experiments/cleanup/curhash.py`).
  - Scene: only the zero-alpha light-patch gradients are gone. 22 cases
    built on `main` equal the new scenes once those gradients (136 ops) are
    stripped.
  - `v2_digests.json` is regenerated for that reason: its op lists change,
    and the pixels do not.
- **Reproduction.**
  - `--set patch_light=1` no longer exists. Monumental and turbulent output
    from before the polish round can't be reproduced by settings; render it
    from the tag `gallery-pre-polish` in a worktree (README, Polish note).
  - The same holds for monumental images of `gallery-pre-slab` and
    `gallery-pre-storm`, which also drew light patches.
  - The frozen fixtures are kept. The reproduction tests now cover only the
    cases that still reproduce: turbulent `storm=v1`, ornamental,
    atmospheric, and pre-slab `far:28`, which has no light patch in frame.

### 14.5 Cleanup inventory: code left dead by promoted presets (2026-12-13)

Reported only; nothing on this list is deleted. A path counts as dead when
neither `water=v1` (which reproduces old output) nor the `water=v2` preset
reaches it, and it no longer reproduces any recorded image.

**Experimental intermediate values, never promoted:**
- `band_tone=1`: `waveart.chart_tone`; v2 uses `band_tone=2`.
- `chart_iso=1`: the `_ISO_SLOTS` path in `_iso_phi` and
  `_chart_place_inner`; v2 uses 2.
- `solo_bands=1`: `swell_bands` mode 1. Mode 2 is v2's solo swell, mode 3 is
  the framed layout's near swell, and modes 4 and 5 are sea=v2.
- `chart_engraving=0`: an opt-out of the chart engraving; both v1 and v2
  use 1.

**Comparison modes:**
- `curl_clip=2`: the rejected cut variant in `seafield.curl_clip`.
- `storm_sea=v1`: the storm over the earlier sea rows (round 2). Only
  `tests/test_storm.py`'s R2 fixture uses it.

**Off switches that no longer reproduce anything.** Each now turns a fix
off on today's output but can't reproduce a recorded image, because those
images also drew light patches:
- `slab_fix=0`: the one exception is the pre-slab `far:28` case, which
  has no light patch in frame.
- `curl_clip=0` and `fringe_root=0`.

**Still live, kept:** `sea=v1`, `layout=classic`, `storm=v1`, `lip_join=0`
and the v2-fixes off values. They reproduce earlier v2 states that don't
involve the sea=v2 field, and their tests pass.
