# Ukiyo Wave — Research backlog and ideas

This is a proposed, living backlog, not a delivery commitment. It combines the current Ukiyo Wave assessment with new research suggestions and selected ideas from Nami. Keep Ukiyo Wave independent; transfer proven techniques rather than assuming the projects must converge.

**Baseline:** `carved` foam is the documented default. The 120-case assessment reports improved foam readability and no visibly broken foam at contact-sheet scale, but recurring arch silhouettes, repetitive compositions and curtain-like internal bands. Rider placement and peeking-breaker fixes are reported after that assessment; riders are off by default. Verify the checkout before starting. The latest gallery and implementation have not been independently validated for this backlog.

Priority labels: **P0** next research; **P1** high-value follow-up; **P2** secondary artistic/production work; **P3** optional longer-term extension. Effort is qualitative. All entries below are proposed unless explicitly marked as existing. IDs are stable for tracking. Source labels: **U** = Ukiyo documents; **R** = additional recommendation; **N** = adapted from Nami discussions/roadmap.

## 1. Next artistic research

### W01 — Sculptural wave cross-section and trough (P0, medium; U/R)

Fix the bridge-like silhouette (assessment F1) before more foam polishing. Design the entire cross-section as one coherent construction: back, crest, variable-thickness lip, underside, concave face, depressed trough and recovery. Keep the curvature-integrated lip and tip solver as a baseline. Compare explicit constrained curves, a cross-section grammar and a coupled surface/trough solver. Avoid forcing a second foot or closing the hollow with a flat baseline. Make landing geometry use the actual receiving surface. Preserve deliberate ornamental arches as a separate choice.

Acceptance: valid geometry, freely suspended lips, smooth joins, convincing weight and troughs in silhouette alone; compare default and extreme curl/crest/energy across at least 30 monumental seeds and representative turbulent scenes. Track first-attempt validity, retries, lip clearance, apparent arch failures and visible impacts. Inspect every flagged case. Do not trade away asymmetry for validity.

### W02 — Composition planner and spatial depth (P0, high; U/R)

Retain the four existing intentions, but introduce a grammar of arrangements within them: off-center hero, close-up wall, twin/compound fronts, foreground echo, low distant swell, shore framing, diagonal recession, asymmetric quiet space. Separate layout decisions from object geometry. Prototype anchor/constraint placement with depth planes, occlusion, scale, horizon and negative-space budgets. Use stable object IDs and seeded candidate selection. Consider saliency and tangent/overlap checks as diagnostics, not automatic artistic truth.

Acceptance: a blind contact-sheet review shows genuinely different pictures, not just palette or wave variations; intentional focal hierarchy, no accidental sun tangencies or peeking slivers; preserve same-seed reproducibility. Compare 30 seeds per affected intention and portrait/landscape. Start after W01, with a small planner experiment rather than a wholesale rewrite.

### W03 — Coherent internal material lines (P0, medium–high; U/R)

Test the untried A+C hybrid: retain A's explicit silhouette and deform ordered material lines using C-like vortex/shear fields. Compare with a boundary-conforming coordinate mesh and a scalar depth-field/streamfunction contour approach. Constrain the mapping to the back, lip, underside and face; avoid folding, unintended crossings and arbitrary clipping. Advect broad pigment bands and fine engraving through the same coordinate system. Include taper, spacing compression, line endings and paper-colored cuts. Compare 4–8 broad bands with denser combed lines and mixed treatments; neither maximum density nor broad stripes alone is the objective.

Acceptance: matched silhouette remains unchanged for engraving-only variants; bands do not cross or detach unintentionally, lines follow the curl, and the wave reads as water rather than curtains. Provide isolated field/line proofs, flat/finished comparisons and native crops on monumental and turbulent seeds. Benchmark cost and check mapping validity. Can prototype alongside W02; judge final treatment on W01 geometry.

### W04 — Background ocean and atmospheric diversity (P1, medium; U/R/N)

Replace identical scalloped rows with irregular receding swells, variable wavelengths and crest phases, perspective diminution and depth-aware engraving. Add sparse, coherent crest fringes and ripple patches rather than repeating ticks. Give atmospheric scenes larger light patterns and distinct sea structures, not just different skies. Explore horizon haze and layered distant shores. Keep calm scenes quiet; avoid uniform decorative noise.

Acceptance: improved turbulent and atmospheric contact sheets, readable depth at thumbnail scale, no repeated lattice, stable seed and ratio behavior. Compare quiet and stormy variants. Depends on W02 depth conventions.

**Status (2026-12-11):** done for monumental. The planned sea is in the water=v2 preset (`sea=v2`; docs/SEA.md §9–§12) and `far` is back in `auto`. Turbulent and atmospheric keep the v1 rows by decision (SEA.md §9). A forced comparison is in SEA.md §10.6; any adoption there needs its own tuning.

### W05 — Small foam and placement fixes (P1, low–medium; U)

Remove/redesign eye-like cap windows and straight-edged lined holes; keep spray visually separate from the sun where appropriate to the intended composition; evaluate landing visibility and skip or reposition only when consistent with the receiving surface; resolve overlapping foam across waves using depth-aware occlusion or union only where masses actually meet. Recheck rider and unpeek fixes rather than reimplementing them. Keep each fix independently testable.

Acceptance: targeted F2/F3/F4/F9 comparisons, no new seams or geometry shifts outside intended changes, preserved crown/v1 baselines. Coordinate impact changes with W01.

### W06 — Reference-density foam family (P2, medium; U/R)

**Status (2026-12-31)** — tried and parked, see [CREST.md](CREST.md).

Pause major foam research until W01–W03 have evidence. Then compare current carved masses with a continuous white band edged by many smaller claws (reference study suggests approximately 1/25–1/40 of hero height versus current 1/6–1/10). Test multiscale branching, flow-aligned blue channels, white tongues/flecks within the body, drifting claw clusters and strain-driven shedding. Restore meaningful `intricacy` and `fringe` response without reintroducing tangles. Keep scale-aware simplification and tapered union outlines. Preserve carved as a distinct aesthetic, not an obsolete model by default.

Acceptance: matched foam-only proofs, parameter sweeps, native crops and distant-breaker ladder; report hook collisions, density, readability and cost. No unrelated geometry changes.

### W07 — Breaker diversity and integrated folds (P1, medium–high; U/N)

**Status (2026-12-31)** — tried and parked, see [CREST.md](CREST.md).

Explore plunging, spilling, surging, collapsing, compound and oblique forms with distinct profiles and foam behavior. Grow small folds out of the hero back rather than placing miniature independent waves on it. Investigate cross-section sweeps with spatially varying phase for uneven breakers. Avoid random mixtures that destroy global flow direction unless a deliberately crossing sea is requested.

Acceptance: recognizable profile differences in bare silhouettes and consistent integration into the scene; no rider slabs, disconnected crests or duplicated template look. Depends on W01.

### W08 — Ornamental water in its own idiom (P2, medium; U/R)

Generate Rimpa-style blunt lobes and breaker bodies from the same marbled line field. Compare self-advecting vortices, regularized vortex sheets and invertible mathematical-marbling deformations. Investigate asymmetrical roll-ups, decorative gold grounds and rhythmic bands. Do not paste Hokusai-style claws onto ornamental fields. Maintain an explicit distinction between decorative spirals and naturalistic heavy water.

Acceptance: coherent body/crest language, varied spirals, valid bands and no unwanted crossings. Compare geometry time against existing C; do not assume a theoretical diffeomorphism guarantees a numerically valid discretization.

**2026-12-22.** [F7 promoted](ORNAMENTAL.md#promotion). The crest now
uses the widest open turn with room for the bands. The original flow
and sampled paths remain the basis of both models. Band validity is
still open under W09.

### W09 — Self-intersections in sampled ornamental bands (baseline bug, open · 2026-12-22)

Separate from F7. On `274d321`, seeds 1–30 at defaults with `safe_area` off,
Shapely reports six self-intersecting strips among 900 alternating fills.
Number the filled strips from 1 below the free surface, excluding the base.
At aspect 1.6 they are s2 strip 4, s26 strip 2 and s27 strip 1. At 0.625
they are s12 strips 1 and 2 and s21 strip 1. All reported points are in
frame. All 60 base polygons passed. See [F7 measurements](img/ornamental/f7.csv).
The [v2 comparison](img/ornamental/p2/measurements.csv) retains the same six.
Outside that sample, portrait 20 with `energy=1` and `curl=1` also fails
on strips 1 and 2 in both models.

Check the raw polygon between each pair of advected material lines before
rasterisation. Distinguish crossings within one sampled path from crossings
between neighbours. Recheck all 900 strips, the base and native crops after
any fix, with the original field reproducible. Keep this independent of the
foreground breaker and crest marks.

## 2. Additional artistic vocabulary

| ID | Priority / effort | Idea and acceptance evidence |
|---|---|---|
| A01 | P1 / medium | **Scale and narrative (U/N):** optional procedural boats, birds, distant islands, rocks and figures. Use perspective, silhouettes and composition-aware placement; compare with/without accents. Avoid copying a famous arrangement. |
| A02 | P2 / medium | **Coastal scenes (N):** fractured rock silhouettes, geological contour marks, local impact foam, crevice wash and retreat patterns. Show coherent water/rock contact rather than white decorative lines. |
| A03 | P2 / medium | **Clouds, rain and mist (N):** hierarchical asymmetric cloud forms, restrained kasumi/bokashi, directional engraved rain with depth and wind, sparse surface impacts. Compare clear, misty and stormy plates. |
| A04 | P2 / medium | **Celestial reflections (N):** fragmented horizontal or curved marks aligned with local water, varying with depth, roughness, elevation and cloud cover. Avoid uniform zigzags and glossy photographic effects. |
| A05 | P2 / medium | **Time-of-day palettes (N):** dawn, daylight, dusk, moonlight and storm variants with coordinated pigment, sky, visibility and sea state; test composition legibility across palettes. Static recipes need no clock. |
| A06 | P2 / medium | **Print authenticity (U/N):** block-aware wiped bokashi, directional streaks, per-block kento registration, pigment-specific granulation, smooth sun halos, optional margins/borders. Compare flat and finished crops; avoid excessive fake aging. |
| A07 | P2 / high | **Additional artistic families (N/R):** Rinpa gold decorative studies, sumi-e ink wash, shin-hanga atmospheric scenes and abstract seigaiha-inspired patterns. Each should have its own form and mark grammar, not merely a palette swap. |
| A08 | P2 / medium | **Surface engraving (N):** capillary ripples, foam trails, local whitecaps and curved pigment marks with depth-dependent density. Integrate with W03/W04, not as independent texture noise. |

## 3. Evaluation and engineering foundations

| ID | Priority / effort | Proposed work and completion gate |
|---|---|---|
| E01 | P0 / low–medium | **Baseline preservation (R/N):** archive current source revision, resolved JSON, representative proofs and problem seeds before major changes. Record backend and dimensions. Reproduce same-backend baseline; keep older model options. |
| E02 | P0 / medium | **Regression harness (R):** automate deterministic scene/pixel checks, finite/valid polygons, stable streams, solver bounds, aspect ratio, foam isolation and CLI/UI parameter parity. Reuse existing stability and hook diagnostics; verify available tests before adding infrastructure. |
| E03 | P1 / medium | **Visual research toolkit (U/R):** standard matched-seed sheets, silhouette/foam/flat/finished proofs, native crops, parameter sweeps, 120-case review and failure catalogue. Store manifests with seed/settings/revision and reproduce commands. Keep subjective ratings distinct from geometric metrics. |
| E04 | P1 / medium | **Random-stream audit (U/N):** independently keyed streams down to stable object IDs; test toggles, insertion/removal and traversal changes. Preserve existing unaffected output where promised. |
| E05 | P1 / medium | **Versioned recipes (N):** explicit resolved settings, generator revision, seed, intention, authored ratio, palette and finish; separate delivery size and metadata. Round-trip old JSON via documented adapters; fail explicitly on unsupported revisions. Decide retention policy before promising long-term rerendering. |
| E06 | P2 / medium | **Performance and memory (U/R):** profile geometry, Cairo and NumPy finish separately. Test tiled finishing with globally addressed noise and overlap where needed, lower-resolution noise fields and adaptive deterministic tessellation. Compare same-machine time, peak memory, tile seams and image fidelity. GPU only if evidence warrants it. |
| E07 | P2 / medium | **Reference research (U/R):** investigate documented Moana cross-section approach, Shan Shui composition planning, mathematical marbling and virtual woodblock printing. Verify primary sources and licenses before borrowing code; document inaccessible sources and negative results. |

## 4. Print Studio and production ideas adapted from Nami

Ukiyo already documents a browser studio, proof modes, eight-seed browsing, PNG export, parameter JSON and local settings. Extend those capabilities incrementally; do not assume Nami's workspaces or TypeScript infrastructure exist here.

| ID | Priority / effort | Proposed work and completion gate |
|---|---|---|
| P01 | P2 / medium | **Batch exploration:** generate 50–200 bounded, cancellable preview candidates; filter by intention/palette/format; compare, favorite and reject. Cache thumbnails by resolved recipe; render native only on demand. |
| P02 | P2 / medium | **Art-directed variations:** lock composition, geometry, foam, palette or finish and vary only unlocked components. Offer high-level controls for balance, wave prominence, negative space and detail; keep advanced inspector. Verify locks via E04. |
| P03 | P2 / medium | **Adaptive formats and wallpapers:** build on existing ratio-aware composition; add desktop 16:9, ultrawide, tablet, phone and custom formats with intentional reflow, icon/clock-safe negative space, coordinated sets and dark/light variants. Test focal hierarchy across formats, not just output dimensions. **Partly done (2026-12-21):** device presets and `safe_area` (clock/dock-safe focal placement, iPad rotation crop) in `tools/wallpaper.py`, COMPOSITION.md §12; intentional reflow, sets and dark/light variants remain open. |
| P04 | P2 / medium | **Artwork library:** stable artwork/edition IDs, titles, favorites, collections, preview and portable recipe archive. Separate catalog metadata, delivery options and editor state. Save/reopen must reproduce approved art. Local persistence first; cloud sync optional. |
| P05 | P2 / medium | **Print delivery:** native 4K/5K/8K and larger where feasible; PNG masters, optional TIFF and color-managed print proofs, physical size/PPI, margins and bleed. Test paper texture strength on actual paper; do not promise archival quality without proofs. |
| P06 | P2 / medium | **SVG/plate export (U/N):** export vector scene and semantic key/pigment plates; distinguish scalable flat artwork from raster-dependent woodblock finish. Verify occlusion, tapered strokes, holes and color fidelity. Optional plotter-specific paths. |
| P07 | P3 / medium | **Curated collections:** select 12–20 genuinely distinct prints, archive recipes and native masters, title and annotate them. Potential series: Studies of the Sea, Indigo Nights, Still Waters, The Passing Storm. Publication or wallpaper packs before complex commerce. |
| P08 | P3 / medium | **Workspace organization:** if the studio grows, use a single shell with Print Studio, Experimental Lab, Collections and optional Living/Ocean modes. Preserve existing entry points and avoid premature UI migration. |

## 5. Optional living artwork and audiovisual research

These are exploratory Nami-inspired ideas, not current Ukiyo features or requirements. Static artwork remains the reference; do not redesign the static generator around frame-rate constraints.

### L01 — Living Prints (P3, medium–high; N)

Start with one approved atmospheric or moonlit print. Keep composition, geometry and focal relationships fixed. Vary reflection brightness, local pigment/light, mist opacity and restrained rain or spray accents using slow, independent, smooth functions. Avoid obvious rhythmic pulsing or global brightness pumping. Cache static geometry and masks where possible. Add pause, reduced-motion and deterministic seeking. Compare still, still+audio, subtle effects+audio and full motion+audio when available. The first reference frame should reproduce the approved still under explicitly defined effect settings.

### L02 — Full ocean animation (P3, high; U/N)

Only if desired, prototype continuous swell → steepen → overhang → plunge → wash with persistent foam IDs anchored to material coordinates, evolving spray and wake. Compare explicit cross-section morphing, time-offset wave sweeps and vortex-driven ornamental animation. Avoid resampling per frame. Test temporal continuity, arbitrary-time sampling, exact loop closure where promised and continuous non-looping sequences. Preserve static-only generators and compare visual quality against still proofs. Nami already has an ocean animation pipeline; consider sharing research rather than duplicating it.

### L03 — Procedural environmental sound (P3, high; N)

Optional synthesized ocean surf, lapping, wind, rain, thunder, gulls/terns, insects and distant environmental events; no recordings or generated audio assets. Sparse events need not be visible. Independent sound and motion toggles, stereo spatialization, weather-dependent cues, lightning/thunder delay, no clipping, seamless loops or deterministic continuous audio. Validate with listening tests and signal metrics; never infer listening quality solely from waveform statistics. Prefer a small soundscape pilot before expanding animal synthesis.

### L04 — Weather and audiovisual production (P3, high; N)

Shared deterministic environment state for time, wind, clouds, rain, visibility, swell and acoustic events; delayed sea-state response to wind/rain. Static snapshots remain valid. If motion is pursued, support native landscape/portrait export, frame-addressed rendering, audio sync, resumable long exports and explicit loop/continuous modes. Verify frame count, timestamps, audio alignment and resource cleanup. Consider Nami's existing production pipeline before building a second one.

## 6. Suggested execution order and decision gates

1. **Baseline and geometry:** E01, targeted E02, W01. Gate: improved bare silhouettes across representative and failure seeds, not merely valid polygons.
2. **Composition and flow:** W02 and W03 prototypes, W04 as justified. Gate: distinct compositions and coherent water at thumbnail and print scale. W05 can proceed in small independent fixes.
3. **Artistic consolidation:** E03/E04, W08 and selected A-series studies. Gate: matched evidence across affected intentions and a refreshed robustness assessment. Promote only accepted models.
4. **Print workflow:** E05, P01–P06 as needed. Gate: generate, refine, save, reopen and export one artwork in multiple authored formats. Curate before expanding product scope.
5. **Optional extensions:** L01 pilot first, then decide whether L02–L04 add enough value given Nami's existing capabilities. P07/P08 and new styles are independent choices.

This order follows the assessment's silhouette → composition → engraving priorities; W03 can be explored in parallel with composition without making it a prerequisite for W02. No dates or effort commitments are implied.

## 7. Open decisions

- Should Ukiyo remain a research lab, become a standalone print studio, or eventually contribute generators to Nami? Keep options open until comparative artwork evidence exists.
- What makes two format variants the same artwork? Which composition elements may reflow, and which must remain locked?
- How long must old algorithm revisions remain renderable? Is a pinned source build plus archived proof sufficient?
- Which artistic families should be pursued independently? How much historical fidelity versus original stylization is desired?
- What is the minimum useful print export workflow and color-management standard? Which outputs merit physical proofing?
- Should Living Prints and full animation be developed here at all, or primarily in Nami?

## Sources and maintenance

- Ukiyo `docs/REPORT.md`: approaches A/B/C, pipeline, parameters, performance and future research (§§2–8).
- Ukiyo `docs/FOAM.md`: crown/carved experiments, verification and remaining limitations (Part II, §§8–14).
- Ukiyo `docs/ASSESSMENT.md`: current baseline, failure catalogue F1–F10, reference study, ranked next steps and related work (§§2–5).
- Nami product vision/roadmap and prior discussions: print-first workflow, adaptive framing, edition recipes, Living Prints, procedural sound, weather and curated collections. These are inspirations, not claims about Ukiyo implementation.

When completing an item, record the experiment/commit, evidence paths, commands, result (accepted/rejected/deferred), regressions and follow-up. Keep rejected approaches available when they are useful baselines. Update priorities based on observed artwork, not on the number of implemented features.
