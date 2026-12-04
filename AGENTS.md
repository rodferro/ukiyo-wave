# AGENTS.md — Ukiyo Wave

## Mission

Ukiyo Wave is a procedural printmaking research project inspired by Japanese depictions of water, including Hokusai, Hiroshige, Kōrin, Sekka, Hasui and Konen. Its primary output is a compelling standalone artwork, not a physically accurate ocean simulation or a reproduction of a famous print.

Every mark must be generated algorithmically from a seed and explicit parameters. References may inform artistic principles, but must not be traced, sampled as textures, embedded in output, or passed to an image-generation model to create artwork assets. AI-assisted programming is welcome; the artwork itself remains procedural. Preserve original compositions and respect third-party licenses and attribution.

Prioritize composition, silhouette, spatial depth, coherent water structure, and then fine detail. A beautiful flat proof is more important than a sophisticated finish hiding weak geometry. Static-only techniques are encouraged. Animation and sound are optional future research, not constraints on still images.

## Before changing anything

- Read `README.md`, `docs/REPORT.md`, `docs/FOAM.md`, `docs/ASSESSMENT.md` and `docs/BACKLOG.md`. Locate their actual paths if the checkout differs.
- Treat `ASSESSMENT.md` as the latest documented artistic baseline, `FOAM.md` Part II as the current foam design, and older report sections as historical evidence where superseded. Verify against the current source and recent commits.
- Inspect relevant code, existing proofs and known failure cases. Do not assume a documented experiment is present or that an old limitation is still unresolved.
- Select a bounded task and state its hypothesis, baseline, affected modules, validation plan and expected trade-offs. Do not implement the entire backlog in one pass. Ask before major architecture changes, new dependencies, default changes with compatibility consequences, or destructive gallery regeneration.
- Respect existing user changes. Do not reset unrelated work or silently change the scope.

## Architecture and boundaries

| Area | Documented responsibility |
|---|---|
| `ukiyo/geom.py` | Curves, generalized Euler spirals, offsets, ribbons and tapers |
| `ukiyo/wave.py` | Explicit spine-and-lip construction (A), tip solver, validity and sampling |
| `ukiyo/waveart.py` | Wave body, pigment bands, engraving, foam orchestration |
| `ukiyo/foam.py`, `ukiyo/carve.py` | Geometry-driven foam, hooked fingers, union and carving, impact, spray, LOD |
| `ukiyo/marbling.py` | Vortex-advected material lines (C), ornamental water |
| `ukiyo/sea.py` | Sea rows, sky, land, rain, mist, celestial bodies and reflections |
| `ukiyo/compose.py`, `ukiyo/palettes.py` | Artistic intentions, scene placement, parameters and palettes |
| `ukiyo/scene.py`, `ukiyo/rng.py` | Resolution-independent semantic drawing operations and keyed randomness |
| `ukiyo/render.py` | Cairo rasterization, proof modes, separate key block and procedural print finish |
| `ukiyo/cli.py`, `ukiyo/server.py`, `static/index.html` | CLI, browser server and studio |
| `prototypes/`, `tools/` | Alternative approaches, diagnostics, gallery and evaluation |

This map is based on the documented project; verify signatures and paths before editing. Keep geometry, composition, mark generation and raster finishing separate. Do not replace the Python/Cairo pipeline or port Nami's application architecture without a demonstrated need. Keep experimental generators isolated from the default path until accepted.

## Artistic rules

- Water should have weight, asymmetry, a convincing trough and a freely hanging lip, not a bridge, tube, scroll or repeated arch (unless intentionally ornamental).
- Use a coherent cross-section and variable curvature/thickness. A valid polygon alone is not artistic acceptance.
- Foam should grow from the water, with connected masses, intentional cuts, tapered outlines, hierarchical hooks and scale-appropriate detail. Avoid eye-like holes, petals, hairline knots and uniform fractal decoration.
- The current documented default is `carved` (`crown` plus merge, impact, collide, cluster and LOD). Preserve `v1`, `crown`, `free`, `peel` and supported flag combinations as comparison baselines. Do not restart foam research merely to increase complexity.
- Pigment bands and engraving must describe the same water volume and flow. Avoid curtain stripes, arbitrary intersections and uniform noise.
- Use depth-aware occlusion, irregular spacing, focal hierarchy and negative space. Avoid tangencies, unintended slivers, pasted-on riders and repeated scallop lattices. Preserve the intentional distinctions between monumental, turbulent, ornamental and atmospheric compositions.
- Keep stylistic families coherent: Rimpa-inspired water need not use Hokusai-style claws. Do not force one solution on every intention.
- Treat aspect ratio as a composition input, not just cropping or stretching. Preserve visual identity when rendering at different pixel dimensions of the same ratio.

## Determinism and compatibility

Use stable, independently keyed random streams for composition, wave identities, geometry, foam, engraving, spray, palette and material effects. Derive keys from stable semantic identifiers, not traversal order or Python's process-randomized hash. A change to foam must not reshape later waves; finishing controls must not change geometry. Preserve unaffected streams even when components are disabled. Test these invariants rather than assuming isolation.

Keep scene geometry resolution-independent. If tessellation needs to increase at print resolution, refine deterministically without consuming additional artistic random draws. Distinguish composition ratio from output pixel dimensions.

Preserve existing CLI and studio parameter semantics where possible. Record resolved parameters, seed, intention, aspect, algorithm revision and render settings with approved outputs. A formal versioned recipe system is a backlog proposal, not an assumed current feature. Until implemented, retain baseline source revisions, parameter JSON and representative proofs. Never claim old seeds reproduce the same art after a generator change unless tested; document migrations or explicit incompatibility. Do not silently overwrite approved artwork or historic evidence.

## Experiment workflow

1. Define the visual problem using references and actual renders. Record a fixed baseline and representative/problem seeds before editing.
2. Prototype alternatives in isolation, with explicit model switches or flags where practical. Keep unrelated parameters and random streams fixed. Avoid changing multiple artistic factors at once unless testing their interaction.
3. Compare silhouette, foam (when relevant), flat and finished proofs. Use identical seeds, dimensions, palette and framing for controlled comparisons; separately test deliberately different compositions.
4. Inspect thumbnail readability, full composition and native-resolution crops. Include default and extreme parameters, all affected intentions, portrait and landscape, and unusual aspect ratios when relevant. Evaluate failures as well as favorites.
5. Measure geometry validity, determinism, parameter isolation, relevant visual proxies and generation/raster cost. Use same-machine, same-backend benchmarks; report environment and resolution. Do not confuse draw-operation count with wall-clock performance or visual inspection with a formal proof.
6. Decide whether to retain, reject or promote the experiment. State what looks better, what regressed, and what remains uncertain. Promotion requires evidence, not just passing tests. Preserve the previous model and before/after proofs.

For broad artistic changes, repeat the documented 120-case robustness protocol (30 seeds per intention, including parameter variations) or justify a different sample. Do not describe a contact-sheet inspection as exhaustive geometric validation. Use targeted tests during iteration and larger sweeps before promotion. Do not regenerate the entire gallery for every small experiment.

## Running and validating

From the repository root, verify current README instructions. The documented setup uses Python 3.10+ and NumPy, SciPy, Pillow, PyCairo and Shapely; Cairo may need a system library. Prefer an isolated environment. Examples (check current tool availability and flags):

```bash
python -m ukiyo.server
python -m ukiyo.cli --comp monumental --seed 5 -W 1200 -H 750 -o proof.png
python -m ukiyo.cli --comp monumental --seed 12 --mode silhouette -o silhouette.png
python prototypes/stability_check.py
python tools/foamlab.py sheet foam.jpg --mode sil --seeds 1,3,5,8 --set foam_model=carved
python tools/hookstats.py --models crown,carved --n 20
python tools/robustness.py
```

Run existing tests and diagnostics relevant to the task. Add focused automated regression tests for new invariants and bugs; do not invent a test suite or report unrun commands as passing. Verify CLI/UI parity when editing controls. Test parameter save/load, finite geometry, valid polygons, reproducible pixels on the same backend, and export dimensions where applicable. Use tolerances for cross-platform raster differences. For geometry changes, compare unchanged model fixtures rather than requiring the intentionally changed model to match its old silhouette.

Gallery tools (`tools/gallery.py` with `contact`, `proofs`, `sweeps`, `curated`, `hires`, `timing`; `tools/crops.py`) may write documentation outputs. Preserve prior evidence before regeneration. Keep large native renders outside version control unless explicitly requested; store recipes and lightweight previews with reproducible commands.

## Documentation and handoff

Update the relevant research document with hypothesis, alternatives, algorithm, parameter changes, seeds, commands, proof locations, metrics, failures, and decision. Use `REPORT.md` for architecture, `FOAM.md` for foam-specific research, `ASSESSMENT.md` for current visual baseline and `BACKLOG.md` for planned work. Add a dated experiment record when appropriate; preserve historical results and mark superseded sections rather than rewriting history.

Final handoff: summarize changes, list affected files, provide actual proof paths and reproducible commands, report tests/measurements actually run, and disclose failures, untested areas and decisions made without guidance. Separate observed facts from artistic judgments. Never claim to have viewed images, heard audio or verified external references that were not inspected.

## Scope discipline

Ukiyo Wave can remain an independent laboratory even if Nami adopts some of its methods. Prefer small portable algorithms and documented experiments over product infrastructure. The backlog is a menu of hypotheses and possible features, not authorization to build them all. Do not prioritize accounts, cloud services, monetization, a new UI framework, full fluid simulation or long-form video ahead of the current artistic bottlenecks unless the user explicitly changes direction.
