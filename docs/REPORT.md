# Ukiyo Wave: research report

Procedural ocean waves inspired by the water of Hokusai, Hiroshige, Kōrin,
Sekka, Hasui and Konen. This report covers the problem analysis, the three
prototyped approaches, the system I chose, how I evaluated it, its
performance, and an honest account of what still does not work.

All images referenced here are in `docs/img/` and are reproducible with the
commands in the README.

---

## 1. The problem as an artistic problem

Before writing any code I listed what makes print-water read as *water* rather
than as an ornament. These observations guided every later decision:

1. **The silhouette carries the mass.** In Hokusai's large breakers the lip is
   thick at the root and keeps its thickness far out over the hollow before
   it disintegrates. A lip that tapers evenly reads as a horn; a lip of
   constant thickness reads as a tube.
2. **Curls are never circles.** The curvature of a breaking lip *increases*
   along its length: a long, almost straight reach, then an elbow, then a
   hook. That profile (curvature ramping with arc length) is an Euler-spiral
   family, not an arc.
3. **The hollow is negative space with its own shape.** The face under the
   lip is concave and drops steeply before sweeping into the trough. The roof
   of the hollow is a smooth arch.
4. **Foam is carved, not sprinkled.** The white crest is one connected mass
   riding the lip. Its edge toward the water is defined by *flow-aligned
   grooves*: blue channels running along the lip toward its tip, so that the
   foam between them becomes fingers pointing back into the water. Off the
   leading edge grow talons, fingers that curl the same way as the lip,
   branch from their convex side, and sometimes fork.
5. **Internal lines describe flow, not texture.** Engraved lines run parallel
   to the surface on the back, sweep up into the lip and converge at its tip.
   A second family runs up the face. Spacing, length and taper vary; the
   lines end.
6. **The sea is a field of rows.** Hiroshige builds distance from overlapping
   swell bands, each darkest at its crest line and fading downward (bokashi),
   compressing toward the horizon.
7. **Composition is the first decision.** Monumental, turbulent, ornamental
   and atmospheric images have different spatial logics. They are different
   programs, not different parameter values.

## 2. Approaches considered

| approach | geometry | silhouettes | internal structure | foam | verdict |
|---|---|---|---|---|---|
| **A. Spine & lip** (prototyped, chosen) | explicit curves: back Bezier, lip = generalised Euler spiral with gravity droop, underside = variable-thickness offset, face = arc + Bezier | designed directly; full control of reach, hook, hollow, asymmetry | two stroke families laid out in a (arc-length, depth) frame of the surface and face | band + flow-aligned grooves + recursive talons + ballistic spray, all in the lip's frame | strongest sculptural waves; needs constraint solving to stay valid |
| **B. Implicit field / level sets** (prototyped) | scalar field `y − h(x)` in a domain rotated around "twirl" centres | zero level set; curls from twirls | other iso-levels of the same field, automatically coherent | thresholded fBm noise in a band near the surface | coherent contours, but blobby "inflated tube" silhouettes and noise foam |
| **C. Vortex-advected material lines** (prototyped, used for ornamental) | stacked horizontal lines transported by Lamb–Oseen vortices + shear (RK2, adaptive refinement) | Kelvin–Helmholtz-like roll-up of the top line | the advected lines themselves; bands between them never cross (flow map is a diffeomorphism) | foam must be added separately | gorgeous decorative spirals (Kōrin / suminagashi), but scrolls, not heavy water |
| D. Physical simulation (SPH / boundary-integral overturning wave) | particles or a vortex sheet | physically correct plunging jets | none intrinsic | splash particles | not prototyped: the hard part is *stylisation*, which a simulation does not give; correct jets look thin and glassy, not Hokusai |
| E. 3D surface + non-photorealistic rendering | displaced mesh, silhouette/crease extraction | from projection | hatching along principal curvature | particles | not prototyped: heavy machinery whose output is dominated by the projection, not by the designed 2D silhouette that defines the style |
| F. Space colonisation / DLA / reaction–diffusion foam | growth processes | n/a | n/a | branching growth | considered for foam only; they produce isotropic coral/lichen textures, the "uniform fractal" look the brief warns against, unless steered by a flow frame, which the claw system already provides more directly |

### 2.1 Approach A: spine & lip (chosen core)

*Representation.* Each wave is built in a local frame (crest height 1, crest
at (0, 1), travelling to −x) and only transformed into the canvas when it is
drawn, so all orientation reasoning stays local.

* **Back:** cubic Bezier from the base to the crest, tangent-continuous with
  the lip launch, plus low-frequency normal folds (secondary swells).
* **Lip:** integrated from a curvature profile
  `κ(u) ∝ ε + e·exp(−((u−u_e)/0.17)²) + u^p`: a base term, an *elbow* and a
  ramp toward the tip, scaled to a total turn. Gravity droop and a forward
  reach then bend the result.
* **Lip thickness:** `w(u) = w0 · (1 − u^2.2)^q`, clamped by a windowed
  maximum of curvature so that the underside offset can never form a
  swallowtail.
* **Face:** joins the underside at its apex (highest point), so the hollow
  has a smooth arched roof. A short clockwise arc turns it downward, and a
  Bezier then drops steeply and sweeps into a trough placed beyond the lip
  tip.
* **Tip-position solver:** nested bisection on (total turn, lip length) so the
  lip tip lands at a target point in front of the crest and above the trough.
  The curvature *profile* stays free, so each wave keeps its character, but
  the overhang is guaranteed to hang in the air in front of the face. This
  took the first-try validity rate from at most ~11% to 100% (see §5).
* A **validity loop** (shapely) is the last safety net.

*Internal structure.* Family 1 lies in a (σ, depth) frame of the top surface:
`P(σ) + D(σ)·f(σ)·n(σ)`, where the depth budget `D` is the body thickness on
the back and the lip thickness `w` in the lip. Lines therefore converge
naturally into the lip tip and thin as they go. Family 2 follows the face.
Each line has its own depth fraction, noise, start and end, taper and width,
and roughly a quarter are cut as ink lines rather than light pigment. All
strokes are clipped to the body polygon.

*Foam.* See §3.2.

*Strengths:* sculptural, asymmetric, controllable silhouettes, and foam that
is structurally attached. *Limitations:* the lip/face topology is hand-built,
so exotic topologies (double lips, sections collapsing) need new constructors.

### 2.2 Approach B: implicit field (prototype only)

`prototypes/approach_b_field.py`. The surface is the zero set of
`φ = y − h(x)` evaluated in a domain rotated around 2–3 twirl centres by an
angle that decays with distance.

* **Strength:** internal contours are just other iso-levels of the same field,
  so they follow the curl perfectly. This was the best "volume" read per line
  of code.
* **Failure:** twirls produce uniform-thickness, rounded curls: exactly the
  "inflated tube" silhouette the brief names. Thinning the lip asymmetrically
  requires fighting the field. Foam from noise thresholds is speckle with no
  relationship to the flow.

Rejected for the core, but its lesson (lines as iso-levels of a depth
coordinate) carried into A's (σ, depth) layout.

### 2.3 Approach C: vortex-advected material lines

`ukiyo/marbling.py`. Horizontal material lines are advected through
Lamb–Oseen vortices plus a tanh shear for time T, with adaptive point
insertion. The area between consecutive lines is always a valid band, filled
alternately. Vortices just under the free surface roll it into
Kelvin–Helmholtz curls.

* **Strength:** organic, rhythmic, never self-intersecting, and immediately
  decorative. It is the closest procedural analogue to Kōrin's
  *Waves at Matsushima* line-work and to suminagashi marbling.
* **Failure:** asked to make a monumental breaker (`approachC_*`), it makes a
  scroll. There is no thick lip, no hollow and no weight, because the flow
  model has no notion of a thin overturning jet.

C therefore became the engine of the **ornamental** intention, where its
character is the point.

### 2.4 Evidence

* `docs/img/approaches/approaches_seed1.jpg`, `approaches_seed2.jpg`: A, B, C
  given the same brief (one dominant wave), as silhouette and flat proofs.
* `docs/img/approaches/curvature_experiment.png`: top row, constant-curvature
  lips (circular arcs); bottom row, ramped-curvature lips with an elbow.
  Arcs read as hooks or symbols; the ramped spirals read as water reaching
  and falling.

## 3. The system

### 3.1 Pipeline

```
params + seed ──► composition program ──► Scene (resolution-free ops with semantic tags)
                     │   uses: wave.py (A), marbling.py (C), sea.py, foam.py
                     ▼
                 render.py ──► silhouette | foam | flat | finished (woodblock pass)
```

Every element draws from its own keyed random stream
(`rng.stream(seed, "mon", "waves")`), so changing one part of a composition
does not reshuffle the rest, and results are deterministic.

### 3.2 Foam

Each foam piece is drawn twice: first enlarged in ink, then in foam colour.
The key line is therefore a rim that thins with the shape. The band and
islands are drawn as bulk (ink first, then all foam, so they merge). Claws are
drawn *sequentially*, each with its own rim, so overlapping talons keep their
carved outlines.

| element | construction | relation to the wave |
|---|---|---|
| band | strip under the outer lip; depth = fraction of lip thickness, taking over near the tip; low-frequency inner edge | rides the lip; grows from a ramp on the back of the crest |
| grooves | tapered blue channels at random depth fractions, running along σ toward the tip | flow-aligned: they create foam fingers pointing back into the water |
| openings | slender windows elongated along the tangent | follow flow |
| islands | elongated fragments just behind the band edge, shrinking with depth | foam trails left behind the crest |
| claws | generalised Euler spirals with tapered, slightly bulging widths and a rounded root; rim fades in from the root; children from the convex side; occasional forked talons; length capped at ~3.5× base width | curl in the same sense as the lip; spaced by local width; largest around the plunge |
| fronds (`fringe`) | a short stalk carrying a regular row of hooked fingers on its convex side, which carry smaller fingers in turn; fingers 2–3 widths long, hooking 150–240° so a pocket of the colour beneath shows inside each curl; two-tone, with a pale-blue base and a white highlight on the convex edge and tip; bold rims | hang only from the falling part of the lip; `fringe` is the probability that a claw site grows a frond instead of a talon |
| terminal burst | 2–6 claws or fronds fanning around the tip heading | the lip end dissolves |
| spray | droplet chains on ballistic paths from claw tips and lip points, radius decaying along each path | launched along the local flow, falling under gravity |
| impact foam | cumulus of many small lobes under the lip tip, crowned with short claws | where the plunging lip meets the trough |
| crest caps (swell rows) | thin cap on each sharp crest spilling to the travel side, with grooves and hanging fingers | Hiroshige-style rough sea |

> **Update:** breaking-lip foam has since been rebuilt as the geometry-driven *crown* model (continuous cap, activity-ranked hooked talons with combs, directional spray). The table above describes the previous model, still available as `foam_model=v1`. See [FOAM.md](FOAM.md).

### 3.3 Composition programs

* **Monumental:** the hero wave is decided first (a dedicated sampler with a
  thick lip, concave back and deep hollow), and the rest is organised around
  it. Low horizon. The negative space beyond the lip gets a sun disk and/or a
  distant island for scale. Foreground echoes travel in the same direction;
  riders sit on the back (now opt-in, `riders=1`); occasionally there is a twin echo in the open
  space, or a solo wave. In portrait the back runs off-frame so the wave can
  stay tall.
* **Turbulent:** a high horizon and many breakers at stratified depths, each
  one a plunger, spiller or swell. They are interleaved *between* rough
  swell rows by depth (a callback inside the row loop), so occlusion is
  correct. Sometimes Hiroshige-style rain.
* **Ornamental (approach C):** a flat gold or ivory ground with outlined cloud
  bands. A rhythmic but uneven vortex train under the surface (one dominant
  vortex), plus deep whorls. Alternating bands, cream line-work, carved claws
  on curl crests, gofun foam dots strung along lines, and sometimes one
  flat-bodied stylised breaker.
* **Atmospheric:** four structural variants: *moon path*, *sea mist* (mist
  over water, layered land, no sun), *long swells* (2–3 broad low swells with
  lace) and *high sea* (horizon at ~0.75, ripple field dominant). Engraved
  ripple dashes come in patches of glitter and quiet; there is a reflection
  column under the sun or moon.

Aspect ratio enters every program: horizon height, hero scale and offset,
breaker counts (∝ aspect), vortex count (∝ aspect) and accent placement all
depend on it. See `docs/img/contact/aspects_*.jpg`.

### 3.4 Rendering and the woodblock pass

Geometry is rasterised with cairo (anti-aliased, vector, any resolution). The
finished mode composites, in numpy:

* **Plate misregistration:** the colour plate is shifted ~0.07% of the height
  against the key block.
* **Pigment as transmittance over paper**, so the paper texture shows through
  every colour.
* **Paper:** low-frequency mottling plus procedural fibres (thousands of short
  curved strokes).
* **Uneven inking:** soft large-scale variation of pigment load.
* **Wood grain:** strongly anisotropic noise, visible only where there is
  pigment.
* **Granulation:** fine noise scaled by pigment load (Prussian blue settles
  into the paper tooth).
* **Dry-brush starvation** of the key block.

The key block is rendered as a separate mask *with correct occlusion*: colour
fills are drawn with `OPERATOR_CLEAR`, so nearer shapes erase farther lines.
That lets the key block be misregistered and textured independently.

The pass is deliberately subtle. The flat proofs are complete artworks on
their own (compare the `flat` and `finished` tiles in `docs/img/proofs/`).

## 4. Artistic parameters

All are 0..1 unless noted. Sweeps of each parameter on the same seed are in
`docs/img/sweeps/sweep_<name>.jpg`. They were regenerated under `water=v2` on
2026-12-13 (monumental s5, which `layout=auto` composes as `close`). There is
no `scale` sweep any more: in that layout the hero's size does not depend on
`scale`. The sweeps this report cites as evidence (`sweep_fringe`,
`sweep_bands`, `sweep_dots`) showed the v1 model; they are kept at the tag
`gallery-v1`.

| parameter | effect | notes on independence |
|---|---|---|
| `energy` | calm → turbulent: swell amplitude, crest-cap frequency, spray amount, claw scale, impact foam, rain probability | the main mood control |
| `scale` | delicate → monumental: size of dominant forms (hero height, breaker sizes) | independent of energy |
| `style` | naturalistic → ornamental: tighter curls, steeper curvature ramps, less wobble and droop, stronger claw curl | correlates with `curl` by design |
| `intricacy` | claw recursion depth (1–3), number of engraved lines, islands and grooves | the "detail budget" |
| `chaos` | orderly → chaotic: noise amplitudes, spacing jitter, vortex placement jitter | subtle at low values |
| `density` | open → dense: number of rows, breakers, riders, vortices and mist bands; lower values allow solo waves | controls negative space |
| `curl` | how far lips turn (shifts the tip target backward) and how hooked they are | |
| `crest` | crest prominence: lip length and overhang (tip reach) | |
| `dots` | print-style spray: an even, Poisson-disk scatter of white dots around the falling lip and in the hollow (default 0.6) | foam stream, so it never changes geometry |
| `bands` | smooth bokashi body → broad flat stripes of two blues following the flow (default 0.8) | ignored by the ornamental intention, which has its own marbled bands |
| `fringe` | long talon claws → lobes of short hooked two-tone fingers (default 0.7) | foam has its own random stream, so this never changes geometry |
| `foam` | foam complexity: band depth, groove/opening/island counts, claw size | |
| `engraving` | density of internal contour lines and ripples | |
| `line_weight` (0.4–2) | key-block and foam-rim weight | |
| `aerial` | how strongly distant water fades into the atmosphere | |
| `horizon` | −1 = automatic, else 0..1 | |
| `direction` | 0 auto, 1 left, −1 right | |
| `sun` | −1 auto, 0 off, 1 on | |
| `riders` | 0 off (default), 1 on: small breakers riding the hero's back (monumental) | off because they read as misplaced (ASSESSMENT.md §2.4) |
| `palette` | `auto` or one of edo, hiroshige, storm, korin, sekka, hasui, night, sumi | |
| `finish.*` (0–2) | paper, grain, uneven, woodgrain, misreg, drybrush | rendering only, so geometry is unchanged |

The sweeps showed some parameters to be weak within a single composition:
`chaos` changes detail rather than structure, and `density` mainly affects
the number of supporting elements. They are still useful but are not
headline controls. The most expressive are `energy`, `scale`, `curl`,
`crest`, `foam` and `engraving`.

## 5. Evaluation process (summary of iterations)

The proofs drove the design. Key iterations, with the evidence that forced
each one:

1. **Face integrator → Bezier face.** The first face (curvature integration)
   overshot its stop heading and produced slabs of water.
2. **Lips curling into the face.** Over-rotated lips (≈300°) came back
   through the face. I added a validity loop.
3. **Foam v1 failed every warning in the brief:** potato-like impact blobs,
   scalloped lobes, hair-thin claws, uniform spray circles. Rebuilt around
   flow-aligned grooves, broad talons and cumulus impact foam.
4. **Merged foam masses lost structure** when drawn as a single union.
   Switched to sequential drawing with fading rims.
5. **Kinks in contours** came from a depth-function discontinuity at the
   crest; fixed with smoothing plus a blended taper.
6. **Swell-row foam looked like seagulls** (isolated flower-like clusters).
   Replaced with caps attached to crests.
7. **Ripple offsets looped** (swallowtails of trochoid offsets). Switched to
   vertical, flattened offsets.
8. **Hero waves as ramps or arches.** I measured first-try validity at 1/60,
   and still only 9/80 after reducing the turn ranges; most proposals ran to
   the retry limit. Diagnosis showed
   tips either too low or curled back behind the face, so I replaced the
   retry loop with the **tip-position solver**. Result: 80/80 valid on the
   first attempt. A follow-up fix moved the face junction to the underside
   apex to remove a fang-like knob in the hollow roof.
9. **Atmospheric seeds all looked alike.** Added four structural variants.

### 5.1 Study of print references (second round)

After the first full delivery I compared the output with reference prints in
the Hokusai manner: a full wave image, a close-up of its crest, and a
modern pastiche. The study was about principles only; no reference image is
read or traced by the code, and the composition (a giant wave framing a
mountain, boats) was deliberately not adopted. What the references have
that the generator lacked:

1. **Foam is a cascade of short hooked fingers**, not a few long talons. The
   crest breaks into lobes, and every lobe ends in a row of fingers that
   hook tightly enough to close a dark pocket inside the curl. Fingers repeat
   at roughly equal spacing and recur at two or three scales.
2. **Foam is two-tone.** White on the outer edges and tips, a pale blue on
   the inner side of each curl, with a bold Prussian rim.
3. **The body is banded**, with broad alternating stripes of dark and lighter
   blue and unprinted paper, rather than a smooth gradient with hairlines.
4. **Spray falls as an even scatter of white dots**, including over the
   dark body.
5. **Small human-scale elements** (boats) give the wave its size.

Points 1 and 2 were implemented as the `frond` construction (§3.2) and the
`fringe` control, default 0.7. At 0.7 most claw sites become fronds and a few
stay as long talons, which keeps variety. Side by side on the same seeds
(`docs/img/sweeps/sweep_fringe.jpg`) the falling lip now reads as churning
water rather than as a few combed strands, and in turbulent seas each
breaker becomes legible from a distance.

The same study exposed a reproducibility flaw: foam drew from the wave's
random stream, so changing a foam control shifted every later random draw
and therefore the geometry of later waves. Foam now uses its own generator,
seeded by exactly one draw from the wave stream. Silhouette proofs are
pixel-identical across `fringe` values. This changes the foam (not the
geometry) of outputs made before the fix; all documentation images were
regenerated.

Point 3 was done next, as the `bands` control (default 0.8), and then point 4,
as the `dots` control (default 0.6). Both are described below. Point 5 is not
done; see §8.

**Banded bodies (`bands`).** Broad flat stripes are laid out in the same
(σ, depth) frame as the engraved lines, so they run parallel to the back,
sweep up into the lip and converge at its tip. Each band has a noisy width
profile. About half the light bands pinch to zero over part of their length,
so their two dark neighbours merge, the way carved stripes run together.
Tones form two blocks. Even bands are deep blue, drifting slightly toward
mid with depth. Odd bands are mid blue near the surface and reach the light
tone only deep in the body. A third of the light bands get a thin key line
on one edge. Bands stop at about twice the local depth budget, so the lower
body keeps the smooth gradient and lightens toward the trough as in the
prints. With bands on, the hairline engraving is reduced by up to 70%.

Two problems came up while building it:
* **Folding offsets.** Under the crest the surface curves more tightly than
  the deeper offsets, which folded into a pale stepped patch. Each band's
  depth is now clamped to 0.8 of the local radius of curvature (windowed
  maximum, as for the lip underside). Because a windowed maximum is a step
  function, the first version cut bands square wherever the limit jumped,
  which showed at print size as faint translucent rectangles. The limit is
  now smoothed, and bands taper to nothing as they approach it. A few band
  ends are still slightly angled rather than pointed.
* **Reproducibility, fixed properly.** The first version drew its random
  numbers only when bands were on. Worse, thinning the hairlines changed how
  many random numbers the engraving used. Either way, later geometry moved
  with an artistic control, the same class of bug as the foam one. Patching
  features one by one was not enough. Each wave now takes exactly three
  draws from the shared stream on entry, and bands, engraving/key lines and
  foam get private generators from them. Each sea row takes one draw after
  its crest line, for its ripples and caps. `prototypes/stability_check.py`
  renders silhouette proofs for four scenes with `bands`, `fringe`,
  `engraving` and `foam` at both ends of their range. All 16 pairs are
  pixel-identical. Band fills also got their own tag, so the silhouette
  proof shows water shapes only.

Comparison: `docs/img/sweeps/sweep_bands.jpg`.

**Spray dots (`dots`).** The prints show spray as an even scatter of gofun
dots, not as chains. `spray_field` draws candidate points in a box around
the crest and accepts each with a density that decays exponentially with
distance from the lip. The decay scale grows with `energy`. The density is
strongest in front of and below the crest, where spray falls, with extra
weight in the hollow under the lip, and fades out toward the sea surface.
Away from the falling side only 6% of the density remains. A Poisson-disk
rule (minimum spacing about 2.6 times the summed radii, on a hash grid)
makes the scatter even rather than clumped. Radii come in three sizes
weighted 60/30/10 toward small, scaled to the key-line rim so they read the
same at every resolution. Dots print over sky and body alike. The first
version had a 35% density floor everywhere, which sent dots over the sun,
high into the sky and down the back of the wave; cutting the floor and
shortening the decay fixed it. Dots draw from the foam's private generator,
so the stability check (now 20 pairs, including `dots`) stays
pixel-identical. Comparison: `docs/img/sweeps/sweep_dots.jpg`.
The ballistic droplet chains are kept, but they now play a supporting role. Remaining weakness: on long,
straight backs the bands read as ruled diagonal stripes, and in the grey
`sumi` palette they look like stacked planks. Bending the stripes along a
slow flow field on the back (approach C's advection, i.e. the hybrid A+C in
§8) is the natural fix.

## 6. Performance and scalability

Measured on the session's cloud container (single process, CPU only).

**Scaling by output size** (`python tools/gallery.py timing`):

| composition | size | geometry s | flat raster s | finished raster s | ops | vertices |
|---|---|---|---|---|---|---|
| monumental | 1200x750 | 0.40 | 0.07 | 0.48 | 1625 | 360990 |
| monumental | 2400x1500 | 0.36 | 0.11 | 1.54 | 1625 | 360990 |
| monumental | 3840x2400 | 0.36 | 0.17 | 3.71 | 1625 | 360990 |
| turbulent | 1200x750 | 0.54 | 0.10 | 0.53 | 2850 | 546374 |
| turbulent | 2400x1500 | 0.56 | 0.14 | 1.58 | 2850 | 546374 |
| turbulent | 3840x2400 | 0.54 | 0.21 | 3.76 | 2850 | 546374 |
| ornamental | 1200x750 | 0.96 | 0.05 | 0.46 | 444 | 192084 |
| ornamental | 2400x1500 | 0.97 | 0.09 | 1.52 | 444 | 192084 |
| ornamental | 3840x2400 | 0.96 | 0.15 | 3.65 | 444 | 192084 |
| atmospheric | 1200x750 | 0.14 | 0.05 | 0.44 | 3294 | 229848 |
| atmospheric | 2400x1500 | 0.13 | 0.08 | 1.48 | 3294 | 229848 |
| atmospheric | 3840x2400 | 0.13 | 0.14 | 4.16 | 3294 | 229848 |

These numbers were regenerated with the `carved` foam default on a different machine from the first table; only the op and vertex counts are comparable with earlier figures (monumental 3537 → 1625 ops, turbulent 5376 → 2850).

**Print-resolution renders** (`python tools/gallery.py hires`):

| file | size | geometry s | finished raster s |
|---|---|---|---|
| hires_monumental_s5_7680x4800 | 7680x4800 | 0.5 | 21.7 |
| hires_ornamental_s3_7200x3086 | 7200x3086 | 1.7 | 14.2 |
| hires_turbulent_s8_5760x3600 | 5760x3600 | 1.1 | 13.6 |
| hires_atmospheric_s1_4800x7200 | 4800x7200 | 0.1 | 20.3 |

Observations: geometry time is independent of output size (constant per row). Flat rasterisation stays under 0.5 s even at 4K, so the studio's flat preview is interactive. The finished woodblock pass dominates and grows about linearly with pixel count (about 1 s at 0.9 MP, 10 s at 9.2 MP, 22–39 s at 18–37 MP). It is a single-threaded numpy pass and the obvious place to optimise (tile it, generate noise at lower resolution and upsample, or move it to the GPU).

* Geometry is resolution-independent. Generation takes 0.3–3 s per
  composition (the marbling advection dominates the ornamental programme) and
  does not depend on output size.
* Flat rasterisation scales with vertex count plus pixel area. The finished
  pass is dominated by numpy noise fields and scales linearly with pixels;
  peak memory at 7680×4800 is a few GB.
* Line widths, foam rims, droplet radii and texture scales are all specified
  in canvas units, so an image keeps its identity across resolutions.
  Sampling steps are fixed in canvas units (0.004 of the wave height for
  wave curves, 0.0035 for claws). At 8K that is about 5 px per segment on the
  largest wave, which is smooth under anti-aliasing. At still larger sizes
  the step could be tied to output resolution without touching any random
  draws.

## 7. Critical assessment: remaining weaknesses

> **Superseded by [ASSESSMENT.md](ASSESSMENT.md)** (after the `carved` foam model): 120-seed robustness sheets, a failure catalogue, comparison with real prints, and a re-ranked list of next steps. Items 2 and 4 below are largely resolved by the foam work in [FOAM.md](FOAM.md); item 1 is still the top issue.

Ranked by how much they hurt the art:

1. **Monumental compositions are formulaic across seeds.** Hero shape,
   palette, accent, echoes and twins vary, but the structure (one wave on one
   side, lip toward the open side) repeats. Seeds give different waves more
   than different pictures.
2. **Claws at small scales read as fringe**, not talons. Fronds (§5.1)
   largely fix this for the falling lip of large and mid-distance waves, but
   distant breakers still collapse to a white scribble. On distant breakers
   the talon character dissolves into a white scribble. A level-of-detail
   rule that swaps in simpler, bolder foam shapes for small waves would help.
   At native print resolution the opposite problem shows on the hero
   (`docs/img/crops/mon_claws_*`): the big claw silhouettes hold, but the
   key lines inside the foam mass are hairline and wander, and overlapping
   claw rims read as loose outlines rather than carved, confident cuts. Key
   line widths should get a floor tied to the wave scale, and interior rims
   should be culled where they overlap more than one neighbour. The crest
   crop (`mon_crest_*`) shows the same thing on the foam band: the groove
   key lines run as parallel wobbling bundles and translucent foam pieces
   show their overlaps, which looks traced rather than cut. The ornamental
   crop (`orn_spiral_*`) shows small claws reading as crumpled paper.
   By contrast, the marbled bands, droplet chains and quiet-water dashes
   (`orn_spiral_*`, `atm_quiet_*`) hold up well at native size.
3. **Riders on the hero's back are weak.** Their translucent bodies show a
   faint fade patch, and they look placed rather than grown from the back.
   A better solution would build them into the back curve itself, as folds
   that rise into their own small lips. (Their worst defect, a back that
   jutted into the sky on steep hero backs, is fixed, and they are now off
   by default: ASSESSMENT.md §2.4.)
4. **The foam band's inner edge is still somewhat regular** along long lips;
   groove placement is random rather than driven by stretching. The
   (σ, depth) frame already provides the lip's strain rate (thickness
   decreasing toward the tip), but the strain does not yet drive groove
   density.
5. **Turbulent seas lack a focal point** in some seeds, and many breakers
   share the hooked-lip type. The kind mix (plunge/spill/swell) helps but
   needs more variety (collapsing, surging, crossing waves).
6. **Atmospheric foreground swells are weak forms** (smooth mounds with a lace
   line), and the sea in that intention is a single texture without larger
   light patterns.
7. **Ornamental spirals are near-concentric** at their cores because the
   vortices are static. Self-advecting vortices (a real point-vortex system)
   would give more irregular, asymmetric roll-ups.
8. **The woodblock pass treats all pigments alike.** Real bokashi is wiped on
   the block, so it has hard and soft edges and sometimes visible streaks;
   ours are perfect gradients.
9. **Sun halos show stepped rings** (stacked translucent disks).

## 8. Recommendations for further development

* **From the reference study (§5.1), not yet done:** procedural human-scale
  elements (boats, figures) to fix the scale of the hero wave.
* **Strain-driven foam:** use the lip's stretching rate (dσ along the spiral
  versus offset curves) and curvature to drive groove density, claw size and
  island shedding, so the foam's distribution is caused rather than sampled.
* **A wave grammar for monumental variety:** compound fronts (two lips
  overlapping in depth), a collapsing section, a wave seen from three-quarter
  view, a vertical-format "wall" composition. Choose between them by seed
  the way atmospheric variants are chosen.
* **Level of detail for foam:** small waves get bold 3–5-finger crowns
  instead of scaled-down recursive claws.
* **Self-advecting vortex sheets for ornamental:** discretise the free surface
  as a vortex sheet (Krasny regularisation). This gives genuine
  Kelvin–Helmholtz roll-ups with uneven spirals, and could also produce
  naturalistic plunging jets that feed approach A as initial shapes.
* **Hybrid A+C:** use advected material lines as the internal contours of A
  waves (seed lines along the face and advect them with a vortex placed in the
  hollow). This was not tried; it is the most promising untested idea.
* **Block-aware bokashi:** simulate the wiped gradient with a 1D stroke
  profile and noise, and allow a per-block "kento" registration offset.
* **SVG export:** the scene is already vector; an SVG writer would give
  infinitely scalable prints and plotter output.

### Animation (possible extension)

Approach A is parametric: all shape parameters are continuous, and the
solver keeps tips in valid positions. Animating the composition parameters
(lift, tip target, droop, face lean) along a breaking life-cycle
(swell → steepen → overhang → plunge) would give smooth geometry. Foam would
need temporal coherence: claws should be anchored to lip arc-length positions
with persistent identities rather than resampled each frame, and spray
should be integrated forward in time instead of drawn as static chains.
Approach C animates natively, since the advection *is* a time integration.
None of this was allowed to constrain the static design.

## 9. Deliverables index

| deliverable | location |
|---|---|
| research summary, approaches, assessment | this file (§1–§8) |
| generator, studio UI, CLI | `ukiyo/`, `static/index.html`, see `README.md` |
| comparative proofs of approaches A/B/C | `docs/img/approaches/` (`approaches_seed1.jpg`, `approaches_seed2.jpg`, per-approach silhouette + flat, `curvature_experiment.png`) |
| contact sheets (12 seeds × 4 intentions) | `docs/img/contact/contact_*.jpg` |
| aspect-ratio studies | `docs/img/contact/aspects_*.jpg` |
| silhouette / foam / flat / finished proofs | `docs/img/proofs/proof_*.jpg` |
| one-parameter sweeps | `docs/img/sweeps/sweep_*.jpg` |
| 16 curated finished artworks + exact params | `docs/img/curated/NN_*.jpg` + `.json` (re-render any of them at any size with `python -m ukiyo.cli --params <json> -W .. -H ..`) |
| print-resolution images (up to 7680 px) | `docs/img/hires/*_preview.jpg`; full PNGs via `python tools/gallery.py hires` |
| native-resolution detail crops (no resampling) | `docs/img/crops/*.png`; the file name gives source size and pixel offset; produced by `python tools/crops.py` |
| timings | `docs/timing.md`, `docs/img/hires/timing.md` |
| foam study (crown, carved) | `docs/FOAM.md`, `docs/img/foam/` |
| visual assessment after carved (robustness sheets, failures, reference comparison, next steps) | `docs/ASSESSMENT.md`, `docs/img/assessment/` |

Curated list: monumental s5, s1, s7, s12, s9; turbulent s8, s3, s11;
ornamental s3, s5, s10, s4; atmospheric s2, s6, s1 (portrait), s8 (ultrawide).
Formats deliberately vary (16:10, 2:3, 21:9, square) so the effect of aspect
on composition can be judged.

Unsuccessful experiments kept for reference: approach B (`prototypes/approach_b_field.py`)
and the early curvature-profile study (`prototypes/curvature_experiment.py`).
