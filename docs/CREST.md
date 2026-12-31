# Crest study · W06 / W07

## Status: parked (2026-12-31)

Building foam along the lip limits the crest to a fringe on the same arch.
The strongest change was to let dark water rise into the foam as branching
fingers. That separated the falling groups on seeds 7 and 27.

| Probe | Why it stopped |
|---|---|
| A | Parallel channels made a comb. The boundary metric rewarded the repetition. |
| B | Long, even-width limbs made the canopy look like a hand. |
| C | Shorter clusters merged into one white cloud above the water. |
| D | The water branched convincingly, but the fingers ended in blunt paddles. |
| E | The pale backing and 201–228 small hooks looked like wool over antlers. Building E was about 27× slower than `carved`. |

**One untried next step** would pair D’s fingers with rounded tips and
about **60–100 large, bold, outlined claws**, with no underlayer.

The probe code and full evidence live on `cascade` at `f829d20`. Nothing
was promoted. The [outside review](CREST_REVIEW.md) prompted the study.
The phase notes below preserve the decisions at the time, newest first.
All reproduction commands and references to archived files apply to that
branch. This record keeps the [Met scan](img/reference/DP130155.jpg) and
one flat thumbnail sheet and one Edo proof per phase.

## Phase 4 · Claw field (E)

![D, E and the Met impression at thumbnail size, flat](img/crest/p4/thumbs.jpg)

31 December 2026 · `cascade` · D at `c4e69bd`. Each row freezes one
monumental wave, its framing and its direction. The right column repeats
Hokusai's *Under the Wave off Kanagawa*, The Met,
[JP1847](img/reference/DP130155.jpg), public
domain. The print keeps its original colours and direction throughout.

![D and E in Edo alongside JP1847 at 850 by 580 per tile](img/crest/p4/edo.jpg)

### What survives reduction?

**Keep the hooks that grow out of the tips. Rework the field between
them before considering promotion.** In Edo there is a clear transition
from dark water into white points. On the flat thumbnails the smooth
uprights can still look like prongs. The print carries more of its weight
in fewer, larger turns that interlock. E has over twice as many individual
hooks, yet the recesses often read as a scatter of commas.

- **5** has a distinct fork above the hollow. The uppermost marks form
  a loose arc under an unusually smooth roof.
- **7** keeps two separate falls. The central pair of upright branches
  still has broad shoulders, especially in black and white.
- **12** comes closest to the active-fringe target. Its longest fall
  loses weight at thumbnail size where the fine outlines thin out.
- **27** keeps the forward thrust and the gap under the leading finger.
  The small curls break up the end of the dark stroke. The rear branches
  remain conspicuously upright.

### Counting visible hooks

I count **about 80** distinguishable curled ends across the main Met
crest. On the numbered copy archived on `cascade`, I put one tag near
each bend. Both edges of one claw count once. I excluded spray, dots,
unturned scallops and the lower break. A few partial turns, especially
where foam crosses a dark band, are ambiguous. The tags
are a manual audit, independent of generation. E counts every accepted
outlined ribbon once over the whole crest, including the tip claws.
Its count is exact for construction. Some disappear into one another
at 255 × 174.

| Seed | All claws | At the ten tips | Per tip | Active fringe / dark | Water pockets |
|---|---:|---:|---:|---:|---:|
| 5 | 217 | 31 | 2–4 | 1.50 | 5 |
| 7 | 202 | 25 | 2–3 | 1.42 | 4 |
| 12 | 228 | 24 | 2–3 | 1.67 | 6 |
| 27 | 201 | 28 | 2–4 | 1.48 | 5 |

Each native pair on `cascade` has two 1,601 × 1,058 pixel crops.
The right side starts at (772, 143) in the [original](img/reference/DP130155.jpg).
The 1,000 px span in the 2,700 px overview corresponds to 1,429 px in
the 3,859 px scan. For each E I divided that span by the backing width
in wave units and rendered at the nearest integer pixels per wave height.
Neither half was resized. The recipes on `cascade`
record those scales, crop origins, geometry hashes and all ten tip counts.

**Active fringe / dark water** is the primary comparison. The target is
1.73. The old 2.53 includes the filled shoulder.
For E I rasterized the known water, pale backing, white rim, claw keys
and white interiors before finish at 1,000 px across the backing. As in
Phase 3, require at least 22% shadow or ink in a 45 × 45 neighbourhood,
then include pale and white pixels within 20 px of those dense regions.
Divide by exposed water pixels in the same upper 1,000 × 440 box. The
scan estimates membership from colour. E's continuous pale plate can
qualify even where the claws are sparse, so this is an approximation.
The CSV on `cascade` keeps the old polygon ratio and contour measures for D and E
before the individual keys, separately from E's active estimate.

### How E works

- Geometry starts from D's seven chart
  paths and three forks. Shorten and taper the sweeps, add a rounded
  end with a smaller off-axis knuckle, then place the first hooks across
  the water edge. Each white root must overlap both the dark tip and
  the foam. A tip with fewer than two or more than five fails the run.
- Smooth C's envelope into a pale plate with two cuts open to the sky.
  The proof mixes Edo foam 34% toward
  the light pigment. Reserve a solid white strip and a continuous key
  along the roof. Elsewhere the individual hooks carry the ink. Flat
  collapses both foam colours to paper.
- Vary the turn, orientation and width of each small Euler spiral and
  tapered ribbon, using the same primitives as `foam.talon`. Grow along
  the banks first, then jitter positions in rows offset from each branch.
  Shrink lengths toward the perimeter, revisit the gaps with smaller
  hooks and turn the last rows along the falling edges. New draws use
  `mon/main/cascade/field`, keyed by tip, bank, row or edge. No body dots,
  hollow texture or secondary fold enter this probe.
- Checks retain D's mirrored-normal
  test for every pair within 0.123 wave heights or 4.5 summed radii,
  whichever is larger. Reject reflections within 38°. The smaller hooks
  use actual ink clearance of 0.0016 heights in place of D's large fixed
  centre clearance. Reject runs of four in a row with spacing CV below
  0.12 or axial spread below 10°. Keep the whole-crest and local checks
  on the primary axes and measured water pockets. Cross-row patterns
  can still catch the eye.
- Check the chart, `cap_windows=0`, `hole_edge` and `curl_clip`. All
  ten axes must remain in one exposed body after subtracting the hooks.
  Check the backing and the full inked silhouette for enclosed windows.
  An early version let a hook cross the edge twice, trapping a sliver of
  sky. Reject hooks with disconnected contact and test the union again.

### Cost and reproduction

The median of the four seed medians was **3.25 s for E and 118 ms
for `carved`** (27.5×). One warm-up each, then three wall-clock samples per
seed and model, alternating order on the same captured hero. The control
includes its impact prelude and lip. E pays for all of C, the reshaped
water, candidate rejection and final claw geometry. Capture, validation,
rendering and file writes are outside these times. The experiment does
extra work building detail from C that it later discards.

| Seed | `carved` ms | E ms | E / `carved` |
|---|---:|---:|---:|
| 5 | 125.8 | 3115.0 | 24.8× |
| 7 | 102.3 | 3100.0 | 30.3× |
| 12 | 197.0 | 3783.0 | 19.2× |
| 27 | 110.5 | 3379.7 | 30.6× |

From the repository root, using the Phase 1 environment on macOS arm64,
Python 3.12.16 and Shapely 2.2.0. The runner prints the timing samples.
It compares independent builds of E pixel for pixel at both proof sizes
in both modes. D must match the archived lossless Phase 3 tiles.

```bash
.venv/bin/python -m experiments.crest.phase4 --out experiments/crest/p4-replay
diff -rq docs/img/crest/p4 experiments/crest/p4-replay
.venv/bin/python -m pytest -q tests -k 'matches_main_fixture or matches_v2_fixture or close_digests or reproduces or flag_off_is_main or main_before_the_promotion or storm_sea_v1_is_round_2 or other_compositions_ignore_storm or previously_clear_previews'
.venv/bin/python prototypes/stability_check.py
git diff --exit-code 9a4e964 -- ukiyo tests
```

The digest selection passed 121 tests with 305 deselected. All 20 stability
pairs reported 0.0000 differing pixels. Production and fixtures are unchanged.
Only these four study waves were checked. There was no promotion or broad
robustness sweep.

---

## Phase 3 · Dark fingers and white fringes (D)

![C and D in flat black and white beside JP1847 at thumbnail size](img/crest/p3/thumbs.jpg)

31 December 2026 · `cascade` · control C at `364fb4c`. Rows are monumental
5, 7, 12 and 27. Both sizes use the same local framing and frozen hero per
row. The right column repeats the unmirrored crop of Hokusai's *Under the
Wave off Kanagawa*, The Met, [JP1847](img/reference/DP130155.jpg)
(public domain). Only C and D change proof mode.

**D separates the falls on 7 and 27. It also takes too much white out of
the middle.** In C the blue stops at the base of a cloud. In D you can follow
it out to different falling tips, even in black and white. Several upright
fingers end like clubs, especially on 27. The print has a broader white
canopy and more room for white claws to turn back over the blue. Keep D as
a probe. My next test would shorten the upright fingers and let the white
fringe widen where they divide, retaining the water paths into the falls.

![Edo at 850 by 580 per hero](img/crest/p3/edo.jpg)

### First measurement · what counts as foam on the print?

I remeasured the [Met scan](img/reference/DP130155.jpg) before building D.
The old **2.53** reproduces exactly. For the ratio of **pale material to
connected dark water** I now get **2.20**. If foam means only pale material
near the drawn claws and their blue shadows, my estimate is **1.73**.
The dark water branches deep into the crest even though it occupies less
area than the light parts in this box.

| Definition in the same 1,000 × 440 box | Foam px | Water px | Foam / water |
|---|---:|---:|---:|
| Phase 1 filled silhouette | 222,889 | 87,962 | 2.534 |
| Light material including the unmarked shoulder | 190,274 | 86,467 | 2.201 |
| Active fringe within 20 px of dense marks | 149,174 | 86,467 | 1.725 |

- **Registration.** Use the Phase 1 overview at 2700 × 1816, crop at
  (540, 100) to 1120 × 740, then take the box starting at (61, 56) down
  0.44 of its width. Keeping the original outer mask as a limit on the
  light pixels excludes the bright sky on the right. The lower break is
  outside the box.
- **Water.** Select pixels with red below 145 and blue minus red above 25.
  Open five iterations to shed thin key lines, keep the largest connected
  body, close four iterations and fill stipple holes. Segment before cropping
  to the box so that the bands remain connected below it.
- **Light.** Phase 1 treated everything inside the outline except the water
  core as foam. That counted dark linework. Keep non-water pixels with red
  at least 155 and smoothed red minus blue below 36 (Gaussian σ 2 px).
  This retains pale shadow. Thresholds 32–40 give 2.196–2.201. The drop
  from 2.53 comes mostly from removing ink from the numerator. The new
  water mask is actually a little smaller.
- **Fringe.** For a second reading, find 45 × 45 neighbourhoods where at
  least 22% of pixels are non-water ink or cool shadow. Ink has red below
  155. Cool shadow has red below 239 and smoothed red minus blue below 6.
  Count light pixels within 20 px of those neighbourhood centres. This
  drops the broad blank reserve across the upper left. Margins of 10 and
  30 px give 1.60 and 1.82. This is a proxy for where the claws are drawn.
  Bare paper and pale foam can share the same colour. The mask cannot
  establish a unique boundary there.

### What changes at thumbnail size

| Seed | Reading of D against C | Flat judgement |
|---|---|---|
| 5 | The forward throw branches above the hollow. A conspicuously straight white wedge separates two of the blue ends. | Weight and fall read, edge still stiff |
| 7 | The long blue sweep and the lower drop have separate white tips. The shoulder has several upright stubs competing with the throw. | Clearer fall, borderline overall |
| 12 | Strongest downward movement. Water bends into two distinct falls. The narrow horizontal shoot looks rigid against the hooked one above it. | Strongest pass |
| 27 | The paper between the top two groups opens up. The long forward blue branch now separates from the lower return. The dark shoulder still suggests a hand. | Separation improves, overall fail |

To check the two low waves, measure the length of open sky along the same
three segments between C's cluster centres in both versions. Values are in
thumbnail pixels before the ink rim, rounded to one decimal. The first two
cross the tips. The third crosses nearer the roots of the lower pair.

| Seed | Upper tips, spout–reach | Lower tips, spill–end | Lower roots, reach–drop |
|---|---:|---:|---:|
| 7 · C → D | 5.6 → 11.7 | 13.5 → 16.6 | 13.0 → 11.1 |
| 27 · C → D | 0.0 → 8.6 | 14.9 → 17.4 | 11.4 → 10.7 |

The tips separate more while the lower roots crowd closer. D changes both
the water and two openings to the sky, so this comparison cannot assign
the improvement to dark pigment alone. In Edo, the light strokes along the
blue fingers help show where the water is travelling, but the dark wash
also obscures some of the original band endings.

### Construction and checks

- C supplies the envelope, hanging sites and shadow crescents. Seven curved
  water fingers start on the existing band chart and leave along its local
  tangent. Three fork again. Each sweep varies in width, bends towards a
  cluster and flares asymmetrically. D extends the water inside the canopy
  beyond the solved lip. The original wave and its chart stay fixed.
- Two curved cuts enter from outside. The shell widens locally to carry a
  branch through a pinch. A protected strip along each centreline prevents
  white claws from severing it. Knuckles, ball-ended curls and small forks
  return from the sides and tip of each finger. White can stay broad along
  the roof and at the hanging ends. The new keyed streams live under
  `mon/main/cascade/fingers`. Only the experimental proof renderer adds the
  extension, Edo wash and tapered blue strokes.
- Each branch must retain white fringe after the joins. Each primary root
  must start in the body and each fork on its parent. All ten centrelines
  must stay in one exposed water polygon clear of the heavy proof key.
  The runner checks the rendered extension against that water mask,
  rejects interior rings and split water with either key width, and
  retains C's outermost sites. It repeats the chart, `cap_windows=0`,
  `hole_edge` and `curl_clip` checks. Early versions lost a branch on 27
  or a hanging end on 12. Neither can silently disappear in the final run.
- D replaces C's internal ink with 15–16 individual tapered arcs per hero.
  Each candidate varies its position, size, sweep and orientation. Reject
  a pair closer than the larger of 0.067 wave heights and 2.8 times the sum
  of radii. Within the larger of 0.123 heights and 4.5 times that sum,
  reflect one arc's outward normal across the perpendicular bisector.
  Reject matches within 38°. Recheck every emitted pair and exercise a
  synthetic mirror pair, an unrelated orientation, a close pair and a distant
  pair. A face may still be perceived outside these limits.
- Apply the [Phase 2 repetition checks](#what-the-gaps-measure) to both the
  seven root-to-tip axes and the measured dark pockets in the final shape.
  Neither whole-crest nor four-neighbour flags fired on D. A measured gap
  can contain more than one branch. Passing these checks still allows the
  heavy rounded ends seen on 27.

| Seed | Foam / dark C → D | D pockets | Spacing CV | Axis spread |
|---|---:|---:|---:|---:|
| 5 | 2.04 → 0.64 | 8 | 0.331 | 39.5° |
| 7 | 1.50 → 0.60 | 9 | 0.464 | 46.8° |
| 12 | 1.92 → 0.67 | 7 | 0.224 | 57.8° |
| 27 | 1.58 → 0.63 | 8 | 0.277 | 47.8° |

Generated ratios use actual foam and exposed water polygons before ink,
in each crest's own 0.44-span box. They are closer in definition to the
old silhouette estimate than to the local fringe mask. D overshoots the
change in area by a wide margin. The CSV on `cascade`
retains both perimeter and hull measurements, turn counts at three scales,
concavities and lip-band sensitivity.

### Reproduce Phase 3

From the repository root, in the existing environment. The first command
only measures the scan. The second repeats that measurement, captures
fresh heroes, renders the two sizes separately, and checks D twice at each
size and finish. The C flat tiles must match the archived Phase 2 pixels.

```bash
.venv/bin/python -m experiments.crest.scan
.venv/bin/python -m experiments.crest.phase3 --out experiments/crest/p3-replay
diff -rq docs/img/crest/p3 experiments/crest/p3-replay
.venv/bin/python -m pytest -q tests -k 'matches_main_fixture or matches_v2_fixture or close_digests or reproduces or flag_off_is_main or main_before_the_promotion or storm_sea_v1_is_round_2 or other_compositions_ignore_storm or previously_clear_previews'
.venv/bin/python prototypes/stability_check.py
git diff --exit-code 9a4e964 -- ukiyo tests
```

Two runs produced byte-identical files. On the Phase 1 machine and backend,
one run took median 337 ms to build C and another 723 ms for D. D's
850 × 580 tiles took 37 ms flat and 992 ms finished. These are wall times
with another replay running, excluding capture and checks. The digest
selection passed 121 tests, 305 deselected. Stability reported 0.0000
differing pixels on all 20 pairs. Production and the 11 digest fixtures are
unchanged. Only the four development heroes were evaluated. There was no
broad sweep, integration or promotion.

---

## Phase 2 · Fragmented canopy (C)

![B and C at thumbnail size alongside Hokusai, seeds 5, 7, 12 and 27](img/crest/p2/thumbs.jpg)

31 December 2026 · `cascade` · Phase 1 control `892b49a` · monumental, `water=v2`.
Read each row left to right. B and C share the same water, orientation, framing
and key weight. Both sizes are direct flat renders, with black water, white
foam and ground, and no sea, spray, bands, grain, paper or gradation. The right
column repeats a crop of Hokusai's *Under the Wave off Kanagawa*, The Met,
[JP1847](img/reference/DP130155.jpg), public domain.
The [scan](img/reference/DP130155.jpg) keeps its colours and orientation.
It is a visual reference and measurement input only.

### Does the crest break at 255 × 174?

**Keep the clusters for another probe. Drop A. Hold promotion.** B carries
weight forward but its fingers hang from long, smooth stems. In C, dark water
reaches up under the shoulder and the forward mass breaks into shorter bunches.
In the print the dark tongues climb farther, and the falling groups turn away
from one another more decisively. The repeating fork in C's outline is still
easy to spot across the four seeds.

| Seed | What I see in the flat thumbnail | Judgement |
|---|---|---|
| 5 | The upper tuft, forward throw and lower fall separate. The wide white bridge between them still looks stiff. | Pass |
| 7 | A clear fall replaces the raised tips in B. The upper and forward groups merge and the inner edge still has a similar downward beat across the shoulder. | Borderline, count as fail |
| 12 | The intervening sky opens the two falls and the black throat rises between white returns. The lower bunch is heavy at the end. | Strongest pass |
| 27 | The low head turns down earlier and hangs below the tip. Its two bunches still read together at a glance. | Improved, count as fail |

![C with the captured water bands and Edo finish, seed 12](img/crest/p2/edo.jpg)

On 12 the pale shapes tuck under overlaps and reach into the bays. Several
small crescents still float free of the visible edge. The finished panel is
a colour check only. I would vary the arrangement of the falling groups and
test unseen low waves next, before a secondary fold, hollow texture or a
production switch.

### How C carries the weight

The hypothesis was that B's reach could survive replacing each long sweep
with overlapping, unequal masses. C
keeps a narrow continuous attachment to the lip. Twenty named clusters sit
on and ahead of it. They use three large cores, six medium and eleven small
by nominal radius (large ≥ 0.085, small < 0.055 wave heights). Each has
independent position and size jitter, a direction, a spread, six to nine
rounded knobs and one to three terminal curls. Only those ends can fork.
The centreline length of each curl is checked against twice its root diameter.
There are zero long talons. This constrains individual strokes. Adjacent
clusters can still line up as one long shape.

The sites use the hero's chart. The ratio of forward tip reach to vertical
drop drives the hanging offsets. As the ratio rises from 1.15 to 2.25 the
fall scale grows from 0.075 to 0.157 wave heights, clamped at either end.
It also moves the outer throw forward and adjusts the angle and location of
the inner hook. This gives 7 and 27 extra drop without changing either wave.
The fixed site plan is specific to this study. It has no seed-specific branches.

Dark bays are the exposed body between cluster flanks. No channels are cut.
The join must contain every cluster in one piece before rounding. Filling
closed voids before shrinking the rounded outline prevents an ink bridge
from creating an eye, a failure seen on 5. Any water disconnected by the
overlap is filled back into the foam. C rejects holes in the final foam, ink,
proof outline and their unions with the body. Exposed water must be a single
valid polygon without holes. The runner also repeats the Phase 1 chart,
`cap_windows=0`, `hole_edge` and `curl_clip` checks. B retains its historical
sky gaps under those rules.

A crescent is the difference of two offset ellipses, clipped to the lower
half of its own mass and hidden by any nearer cluster. Only this area receives
the pale mixture of Edo foam and light blue. Ink arcs use separate geometry.
An arc that would cross another or lose a tapered end is omitted. All draws
use the new `mon/main/cascade/clusters` namespace with site names and separate
`site`, `knobs`, `tip`, `overlap` and `shadow` keys.

### What the gaps measure

| Hero | B gaps | C gaps | C spacing CV | C direction spread | C area in shadow |
|---|---:|---:|---:|---:|---:|
| 5 | 1 | 8 | 0.231 | 35.9° | 4.4% |
| 7 | 1 | 9 | 0.447 | 20.1° | 5.2% |
| 12 | 1 | 8 | 0.425 | 45.8° | 5.5% |
| 27 | 1 | 7 | 0.332 | 31.9° | 5.0% |

The same method estimates **10 gaps, CV 0.228 and 43.8°** on the print mask.
B's single gap per seed gives no spacing or direction variation estimate.
Seed 7 has the most gaps in C and the least variation in direction. Its weak
thumbnail is a reason to resist scoring crests by count or perimeter.

The detector rolls a disk of radius 6.8% of
foam width around the foam by dilation and erosion. Each separate pocket
under that envelope intersecting exposed dark water is a candidate. The
widest chord across the rolling arc defines the mouth. Its midpoint and
the point farthest from the chord define the axis. Minimum area is 0.023%
of squared width, minimum mouth 0.8% of width and minimum depth 1.8%.
Air between falling branches does not count. This scale can merge nearby
bays or miss very wide, shallow ones. The print mask adds segmentation error.

Order tips along the water boundary. Spacing CV is the population standard
deviation of successive mouth distances divided by their mean. Direction
spread is half the circular standard deviation of doubled axis angles, so
reversing one axis leaves it unchanged. For three or more gaps, flag CV below
0.20 or spread below 15°. Also flag any four consecutive gaps below 0.12
or 10° respectively. The runner tests a synthetic comb, a fan and uneven
parallel slots. It uses rejected A only as a negative control. A trips the
local rule on all four seeds, although the whole-crest rule misses every
one. Final C trips neither. The four development seeds informed the placement
and thresholds. The print itself trips four local spacing warnings despite
its varied directions. These are checks for repetition, with false positives.

#### Retained Phase 1 measures

Medians over the four heroes. The [definitions below](#definitions-and-uncertainty)
are unchanged. The CSV on `cascade` includes separate path lengths and
hulls, all three band widths and the shoulder sensitivity check.

| Treatment | Outer perimeter / hull | Outer bays | Outer L/M/S | Inner perimeter / hull | Inner bays | Inner L/M/S | Outside 9% band | Foam / dark |
|---|---:|---:|---|---:|---:|---|---:|---:|
| JP1847 estimate | 1.50 | 14 | 5 / 11 / 19 | 1.75 | 15 | 4 / 10 / 19 | 52.4% | 2.53 |
| B | 1.73 | 26 | 5.5 / 12 / 15.5 | 1.03 | 3 | 0 / 0 / 0 | 43.3% | 1.99 |
| C | 1.58 | 32 | 5.5 / 13 / 15.5 | 1.52 | 20 | 4 / 7.5 / 11 | 38.5% | 1.75 |

The inner boundary now carries large and medium turns. The trade-off is
less white outside the lip band and a lower foam-to-dark ratio, even though
median total foam area rises from 0.321 to 0.334 squared wave heights. Those
additional outer indentations can look busy beside the print's calmer back.

### Reproduce Phase 2

From the root in the existing environment. The runner
uses the Phase 1 settings and checks the captured
geometry hashes. It renders both sizes independently, compares B pixel for
pixel with the archived tiles and rebuilds B and C for deterministic flat and
shadow checks. Two independent runs produced byte-identical files. The
finished crop uses seed 12 at 1700 × 1160.

```bash
.venv/bin/python -m experiments.crest.phase2 --out experiments/crest/p2-replay
diff -rq docs/img/crest/p2 experiments/crest/p2-replay
.venv/bin/python -m pytest -q tests -k 'matches_main_fixture or matches_v2_fixture or close_digests or reproduces or flag_off_is_main or main_before_the_promotion or storm_sea_v1_is_round_2 or other_compositions_ignore_storm or previously_clear_previews'
.venv/bin/python prototypes/stability_check.py
git diff --exit-code 9a4e964 -- ukiyo tests
```

On the Phase 1 machine and backend, a single four-hero replay gave median
group build / 850 × 580 flat times of 391 / 31 ms for B and 293 / 52 ms for
C. This excludes scene capture, measurement and validation. The digest
selection passed 121 tests with 305 deselected. All 20 stability comparisons
reported 0.0000 differing pixels. Production code and all 11 fixtures are
unchanged. The four fixed heroes test a visual hypothesis only. No broad
robustness sweep, new default, studio integration or layout change.

---

## Phase 1 · Inner channels and overlapping lobes (A and B)

The Phase 2 decision above supersedes the earlier recommendation on A.
The original probes remain available to reproduce these historical plates.

31 December 2026 · branch `cascade` · baseline `main` at `9a4e964`

**Keep A as a research tool. Take B into one more isolated round.**
The dark channels make the water look torn at the shoulder, but the old arch still
carries the whole picture. Five overlapping lobes move enough white forward to
change the outline. Their weak point is the long unbroken stretch between a root
and its fingers. Neither probe clears the thumbnail test consistently enough to
ship. There is no new model switch, seed break or change to a preset.

![Matched black and white thumbnails, one row per seed](img/crest/thumbs.jpg)

Read across each row at actual size. The first two columns test how far the
current generator can go. The third changes only the inner edge. The last builds
a new mass on the same water. **A and B are independent.** The rightmost
column does not inherit A's channels.

### What survives reduction

My test was whether I could see a heavy overhang, more than one branching group
and a fall already underway in the black and white thumbnail. These are visual
judgements. A high perimeter or a valid polygon earns no pass.

| Seed and source frame | A against carved | B against carved | B verdict |
|---|---|---|---|
| 5 · 16:10 close | The eye follows the dark hooks up, then along the old arc. | A forward shelf leads two lower falls. One tip bunches into a fist. | Pass for the overall fall |
| 7 · 2:3 framed | The returns fan out from the throat. The long pinches compete with the fingers. | Clear forward weight, but the upper groups fuse into a rounded nose and one curl sticks up. | Borderline, count as fail |
| 12 · 21:9 classic | The cut at the high bend works. The lower hooks still outline a single descending ribbon. | The strongest three-way split and the best open bays. Two long stems look like limbs at larger size. | Pass at thumbnail only |
| 27 · 16:10 close | The shoulder gains teeth, the head still hovers. | The forward groups stack into a short beard. Little sense of downward travel. | Fail |

A fails the combined test on all four. B is worth pursuing because its mass and
direction survive on 5 and 12 **before** adding shadow or finish. A useful next
test is whether 7 and 27 can keep their shallow water profiles and still show
separate falling groups.

### Controls and evidence

![B in Edo, seed 12](img/crest/edo.jpg)

I used the aspect of each seed's curated plate and fixed the palette to Edo.
The harness observes the main hero at actual emission, ignoring fitting trials,
and reuses its body, lip, chart partition, orientation and local line weights.
The two close layouts would crop the study. All panels therefore show the same
local window, 1.70 × 1.16 nominal wave heights, from 0.14 to 1.30 vertically.
This tests the crest in isolation. It says nothing about fitting the new head
inside a phone display.

The controls replay the exact foam seed, including the old impact prelude.
Default foam, fringe and intricacy are each 0.7. Maximum sets all three to 1
on that frozen hero. Both use the actual merged lip group. Loose fragments,
impact, dots, spray, sea, background and other waves are excluded. The harness
uses the renderer's `flat` mode on a restricted scene of black water, white foam,
ink and white ground. It keeps overlap cuts and adds a common 0.0045-height
outer key for white against white. Normal Cairo antialiasing remains. Neither
body shading nor print finish enters the test. Each 850 × 580 tile and each
255 × 174 thumbnail is rasterised directly from the geometry. The gallery
and production CLI are unchanged.

### What the print measures

Katsushika Hokusai, *Under the Wave off Kanagawa* (*The Great Wave*), ca.
1830–32. The Metropolitan Museum of Art, H. O. Havemeyer Collection, Bequest
of Mrs. H. O. Havemeyer, 1929, JP1847.
[Open Access scan, public domain](img/reference/DP130155.jpg).

The lip and its band are estimates. The scan has no hidden construction line. The
broad white shoulder, dark inlets under it and distinct falling shelf at right
are more informative than any exact numerical target.

#### Matched-scale results

Medians over the four seeds, compared with one impression. The per-seed CSV on `cascade`
includes open lengths, hull perimeters, areas, gap counts and band sensitivity.
L/M/S count visible protrusions at three scales. A large lobe may carry several
medium fingers and a medium finger can still be detected at small scale.

| Treatment | Outer perimeter / hull | Outer bays | Outer L/M/S | Inner perimeter / hull | Inner bays | Inner L/M/S | Foam outside band | Foam / dark |
|---|---:|---:|---|---:|---:|---|---:|---:|
| JP1847 estimate | 1.50 | 14 | 5 / 11 / 19 | 1.75 | 15 | 4 / 10 / 19 | 52.4% | 2.53 |
| Carved | 1.64 | 14 | 4 / 9 / 15 | 1.02 | 1 | 0 / 0 / 0 | 13.5% | 0.55 |
| Maximum | 1.69 | 22.5 | 5 / 10 / 21 | 1.03 | 1 | 0 / 0.5 / 0 | 21.1% | 0.66 |
| A | 1.64 | 14 | 4 / 9 / 15 | 1.92 | 12 | 4 / 8 / 16.5 | 25.9% | 0.61 |
| B masses | 1.22 | 2 | 2 / 3 / 0 | 1.03 | 4 | 0 / 0 / 0 | 39.0% | 1.65 |
| B with fingers | 1.73 | 26 | 5.5 / 12 / 15.5 | 1.03 | 3 | 0 / 0 / 0 | 43.3% | 1.99 |

**Most of B's gain is already there without the fingers.** Its median measured
foam area goes from 0.267 to 0.321 square wave heights when they are added,
against 0.116 for default. Maximum carved already exceeds the print's small
outer count, yet leaves the inner boundary almost smooth. B leaves that same
problem. A actually exceeds the reference's inner perimeter ratio. Seed 7
reaches 2.06 and still looks too regular.

#### Definitions and uncertainty

- **Mask.** Only the attached primary crest enters the measurements. The
  generated masks use the merged foam polygons before ink, and body minus
  foam as water. In `measure.py` the scan
  alone is resized to 2700 × 1816 and cropped. A threshold on red extracts
  the ink outline, with an additional pale region at the broken right edge.
  Close gaps by eight pixels and fill the largest connected outline. The
  dark core uses red below 130, a four-pixel opening and closing, then filled
  dot holes. Subtract it to estimate foam, including pale shadow. The left
  cut, exclusion of the lower break, assignment of the shoulder to foam and
  small gaps bridged in the mask are judgement calls. No scan coordinates
  or colours enter mark generation.
- **Scale.** Take each crest's horizontal foam span as 1, preserve aspect and
  sample the exterior every 0.001 span. This matches the visible feature under
  study across different print and wave sizes. It also means B is measured
  against its own wider span. The proofs keep fixed wave scale. The area
  ratio divides foam by visible water within the full span down to 0.44 span
  below the top. It ignores sky and ink. This box keeps the print's lower
  breaking structure out. The high ratio is sensitive to the shoulder cut.
- **Two boundaries.** Split at the longest continuous contact with water
  after bridging up to four samples. Exclude the scan's artificial left edge
  and all interior rings. Smooth each open arc with Gaussian σ of two
  samples. Close it by its endpoint chord for the perimeter divided by its
  convex hull perimeter. The chord never contributes a turn. Sampling phase
  can change the last decimals even when two exteriors coincide.
- **Counts.** On each counterclockwise path, compare incoming and outgoing
  chords at offsets 55, 25 and 10 samples after smoothing with σ half that
  offset. Count convex peaks above 0.68 radians with prominence 0.45,
  separated by twice the offset along the arc and 2.2 times it in the plane.
  Reject chords shorter than 0.26 times the offset. Bays use negative turns
  at offset 10. These proxies count visible bends, including knuckles. They
  miss hidden branches, and the three scales cannot be added to estimate a
  tree size. Tiny ink curls inside the print are excluded.
- **Beyond the lip.** Divide foam outside a round-ended buffer of the solved
  `wave.lip` by all primary foam. The print substitutes a smooth cubic through
  the head from shoulder to throat. At radii 6 / 9 / 12% of span, the print
  gives 67 / 52 / 39%, default 35 / 13 / 6%, maximum 41 / 21 / 9% and B
  58 / 43 / 33%. Extending our curve along the whole back at 9% lowers
  default to 7.5%, maximum to 15.4% and B to 38.3%. The print's buried lip
  cannot be recovered exactly. The useful result is the ordering of the
  generated variants.

### Construction and failures

#### A · let dark water reach into white

For each of seven staggered mouths, map lip fraction to chart u and
fractional band index to v through
`waveart._band_v` and the hero's joined chart. Sweep variable-radius discs
along these paths. White runs back and deeper. Water advances towards the
rim. Three channels end bluntly, two fork and two flare under a spiral of
white that closes the tip while leaving the root open. These are construction
counts. Overlap can hide a fork. The terminal return on 7 is barely visible.

Clip the edits to the body with a 0.010-height inset, keep the main connected
components and round the Boolean joins only inside a 0.006 inset. Reconstruct
foam from the fixed silhouette minus connected water. The original outside
key and interior cuts remain. An earlier straight return produced a stronger
fan. A simple nick at a channel tip disappeared in reduction. The spiral and
rounded joins improve the close view, but the shared spacing still shows.
The dark returns on 12 approach the inherited cuts very closely.

#### B · build the load before its ends

Five overlapping sweeps grow from chart roots into a shoulder, high shelf,
forward throw and two descending groups. Each has a different launch station,
target, reach, vertical bend, sag, oscillating width and terminal fan. A thin
chart apron connects their roots. A former version placed that apron at band
index zero, which is inset from the true top. Using the sampled surface with
a small rim allowance removes the resulting black slivers.

The branches hold their width into a knuckle, narrow and swell into a small
ball as the heading turns. Some split once. The two projecting middle groups
also fork earlier along their length. There are no fine claws. The gaps come
from different endpoints and narrowing widths. The existing `carve_group`
merges the sweeps and draws selected overlap cuts. Limit ink to within 1.01
rim widths of the fill so a bridged bay cannot flood with black.

The native crop on `cascade` shows small pinches, angular junctions
and a faint line above a reopened sky gap. The two-tone panel places white
over a base mixed from 28% Edo foam and 72% light blue. Intersect shifted
copies with the mass and repeat per overlapping lobe to expose undersides.
The shadow separates the shelves but becomes a stripe on the longest forms.
Only the [finished panel](img/crest/edo.jpg) restores the captured body bands,
engraving, key and print pass. Colour cannot rescue a weak split.

### Proposed pipeline and decisions

1. **Keep carved intact.** I would decline a standalone A option for now.
   A supplies a useful way to cut B, but its repeated spacing would add a
   recognisable comb to every carved crest. Test fewer inlets chosen at
   actual lobe roots, with a minimum residual throat and unequal lengths.
2. **Approve a second experiment for monumental heroes only.** First shorten
   the bare stems and make neighbouring falls compete for space. Reserve a
   wide bay and a quieter shoulder. Test this alone, then with the selective
   channels above. Keep the body fixed for that comparison. Require the
   thumbnail test on all four and a fresh seed set before detailed claws,
   shadow refinement or a production option.
3. **Later, if that passes,** place an explicit `foam_model=cascade` dispatch
   alongside `carved` in the breaking-lip path of `waveart._emit_lip_foam`.
   Pass the joined chart and band layout after body emission. Return the
   same grouped foam representation to `_emit_foam`. Keep the three existing
   parent draws for compatibility. Dispatch before the old impact prelude,
   leave the private carved generator untouched and use separate keys for
   impact and spray. Do not extend the model to smaller waves by accident.
4. **Only then revisit W07 geometry.** Compare the same canopy over a heavier
   shoulder, more compact hollow, thinner throat and farther-forward head.
   Vary those independently and check trough and tip clearance. Next, turn
   a bounded patch of the upper face over within its own chart. Carry the
   same band edges into a short return sheet, taper its ends into the body
   and occlude only the strip under it. Give that fold an incomplete foam
   edge without a separate base, horizon or rider. Last, try sparse clustered
   stipple inside the dark wall of the hollow, masked away from open sky,
   band highlights and foam. Neither fold nor stipple was built here.

#### Integration contract for a later round

- **Randomness.** B uses `stream(seed, "mon", "main", "cascade", purpose,
  role, ...)` with purposes `mass`, `branch`, `finger` and stable role names
  and fan slots. A uses `mon/main/inner/<mouth>` over an existing carved
  group. Put future cuts under `cascade/inner/<role>/<mouth>`, with distinct
  `spray`, `impact`, `fold` and `stipple` keys. A shadow toggle needs no draw.
  Preserve the caller's wave draw count. Never seed new marks from a
  consumed carved stream or an accepted-piece index.
- **Water and validity.** Require v2 chart bands for the combined experiment.
  Reject unsupported overrides explicitly. Check the chart Jacobian, finite
  rings, root overlap, one connected foam mass, body reachability of every
  cut, open hollow, taper and hole rules. Test hook collisions, bay width,
  gap to the receiving surface and distance from the sun after placement.
  Back off reach and sag in fixed steps on the same draws. Report any
  unresolved candidate. Test `_mass_only` against full emission, control
  isolation, historical digests, native crops, the distant scale ladder and
  the 120-case protocol before considering promotion.
- **Safe area.** Today's `safearea.hero_local` pads the lip, tip and upper
  body. A forward lobe can escape all three. Include the proposed local
  canopy envelope in approximate placement, then verify the actual merged
  exterior and key on candidate replay, final reporting and sun clearance.
  Cache the mass for fitting. Preserve pinned layouts, the existing automatic
  retry chain and its original-layout warning on failure. Test phone zones
  and the iPad keep-inside square. Safe area was off for these probes.

### Validation and cost

`checks.py` runs during generation.
Across four heroes, five monochrome states and two sizes, 40 repeat
comparisons gave identical pixels. Body, top, lip, underside and band
partition fingerprints stayed fixed. All four sampled chart reports were
finite with zero negative cells. The 20 states each had one connected foam
polygon and one connected exposed body. All 28 A cuts removed some
original foam and lay in that exposed body. A preserved the body-plus-foam
silhouette and the curl opening within 10⁻¹² square wave heights.

The harness enforces `cap_windows=0` and excludes the separate window list.
It rejects enclosed blue, undersized gaps and any reopened hole whose
interior ink differs from `_lower_edge_ink` beyond tolerance. A retained
the three existing sky gaps across the four heroes. B had four. This tests
the known eye mechanisms, not every possible face-like reading. The actual
`curl_clip=1` rule concerns background turbulent marks. With no sea in these
proofs, an additional synthetic whitecap and patch in each hero opening
exercised the removal rule. All eight were dropped.

One local run, macOS 27.2.1 arm64, Python 3.12.16, NumPy 2.5.5, SciPy
1.18.1, Shapely 2.2.0, Cairo 1.18.6, Pillow 13.0.0. Median wall milliseconds
across four heroes, one timed build and one 850 × 580 flat proof per hero.
The proof column includes scene assembly and the extra outline. Composition
capture, measurements and file writes are excluded.

| Work | Geometry ms | Flat proof ms |
|---|---:|---:|
| Carved including legacy impact draws | 151 | 30 |
| Maximum | 181 | 27 |
| A incremental over existing carved group | 110 | 38 |
| B masses only | 62 | 14 |
| B including shadow geometry | 369 | 26 |

B costs about 2.4 times the isolated baseline here. Repeated unions of
variable-radius discs are a likely optimisation target. This is a small,
noisy sample, not a studio latency estimate. These are four development
seeds for one isolated intention. No layout promotion, gallery regeneration,
interactive testing or broad robustness run was attempted.

#### Reproduce

From the repository root in the existing environment. The default output
directory is `docs/img/crest/`. The command below uses a scratch destination
to preserve this evidence. Recipes include the
baseline, resolved settings, scale, orientation, chart checks and geometry
hashes. The only external image input to measurement is the committed
[Met original](img/reference/DP130155.jpg).

```bash
.venv/bin/python -m experiments.crest.study --out experiments/crest/replay
diff -u docs/img/crest/measurements.csv experiments/crest/replay/measurements.csv
.venv/bin/python -m pytest -q tests -k 'matches_main_fixture or matches_v2_fixture or close_digests or reproduces or flag_off_is_main or main_before_the_promotion or storm_sea_v1_is_round_2 or other_compositions_ignore_storm or previously_clear_previews'
.venv/bin/python prototypes/stability_check.py
git diff --exit-code 9a4e964 -- ukiyo tests/fixtures
```

The digest selection passed 121 tests, with 305 deselected. Stability
printed 0.0000 differing pixels on all 20 pairs. The full suite was
interrupted after 19 passes to run the targeted selection. All production
sources and all 11 fixture files are unchanged from the branch point.
