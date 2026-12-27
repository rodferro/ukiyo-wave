# Ukiyo Wave — procedural ocean waves in the spirit of Japanese woodblock prints

[![Monumental wave, seed 5: a breaking wave with clawed foam over a red sun](docs/img/readme/top.jpg)](https://rodferro.github.io/ukiyo-wave/#p01)

Woodblock-style seascapes generated entirely from a seed and a few parameters. **[Open the gallery](https://rodferro.github.io/ukiyo-wave/)**

<p>
<a href="https://rodferro.github.io/ukiyo-wave/#p01"><img src="docs/img/readme/tile_01.jpg" width="24%" alt="Monumental, seed 5"></a>
<a href="https://rodferro.github.io/ukiyo-wave/#p07"><img src="docs/img/readme/tile_07.jpg" width="24%" alt="Turbulent, seed 3"></a>
<a href="https://rodferro.github.io/ukiyo-wave/#p10"><img src="docs/img/readme/tile_10.jpg" width="24%" alt="Ornamental, seed 14"></a>
<a href="https://rodferro.github.io/ukiyo-wave/#p13"><img src="docs/img/readme/tile_13.jpg" width="24%" alt="Atmospheric, seed 2"></a>
</p>

**Gallery: <https://rodferro.github.io/ukiyo-wave/>**. The site is built on every push to `main`
by `.github/workflows/pages.yml`, which runs `python tools/site.py`. That script only resizes the
images already in `docs/img` and reads their params JSON, so nothing is rendered in CI.

Everything in the images is constructed algorithmically from a seed and a
small set of parameters: no textures, photographs, traced artwork or generative
image models. Geometry is generated in resolution-independent canvas units and
rasterised separately, so the same artwork can be rendered at any size.

See **[docs/REPORT.md](docs/REPORT.md)** for the research summary, the three
experimental approaches, evaluations, timings and the critical assessment.
[docs/FOAM.md](docs/FOAM.md) covers the foam study (the `crown` and `carved` models), and
[docs/ASSESSMENT.md](docs/ASSESSMENT.md) is the current visual baseline and the ranked next steps.

## Install

Python 3.10+ with:

```bash
pip install numpy scipy pillow pycairo shapely
```

(`pycairo` needs the system cairo library; on Debian/Ubuntu `apt install libcairo2-dev` if pip cannot find a wheel.)

## Run the studio (browser UI)

```bash
cd ukiyo-wave
python -m ukiyo.server
```

Open <http://localhost:8765>. You can pick an intention, palette, seed and frame
format, move the artistic sliders, switch between proof modes (silhouette /
foam / flat / finished), browse variations (the next 8 seeds), export a PNG at
any width, and save/load parameter JSON. The last parameters are also kept in
the browser's local storage.

**Models** shows the switches for the current intention. **Default** leaves a
key unset so the water preset can supply it. For instance, selecting water
v1 and leaving Layout at Default gives the classic layout. Select **auto**
explicitly to use the seeded layout picker with that water model.

Under **Safe area**, pick a [wallpaper device](#wallpapers) to set its frame,
native export width and placement zones. **Show zones on preview** marks
the areas to avoid in red and outlines the iPad keep-inside square. The
overlay stays out of exported PNGs. The preview shows the full layout retry path
and warns if a focal element could not be cleared. **Save params** records
the active overrides and device settings. **Load params** also accepts
older files without these keys. See [studio screenshots and checks](docs/STUDIO.md).

## Command line

```bash
python -m ukiyo.cli --comp monumental --seed 5 -W 3840 -H 2400 -o wave.png
python -m ukiyo.cli --comp ornamental --seed 3 -W 7200 -H 3086 --set energy=0.8 --set foam=1.0 -o print.png
python -m ukiyo.cli --params docs/img/curated/01_monumental_s5.json -W 2400 -H 1500 -o again.png
python -m ukiyo.cli --comp turbulent --seed 8 --mode silhouette -o proof.png --save-params p.json
```

`--mode` is `silhouette`, `foam`, `flat` or `finished`. The aspect ratio comes
from `-W/-H` and changes the composition itself, not only the crop.

## Water models and the 2026-12-03 seed break

The default water model is **`water=v2`** (since 2026-12-03). It changes how
breaking waves are built and marked: a lowered trough with a free-hanging lip,
pigment bands and engraving laid out in a shared cross-section chart of each
wave, tone that deepens under the lip, bands that end partway, a banded swell
over the hero's foot in solo compositions, no "eye" windows in the foam caps,
and a sun/moon kept clear of the hero and its spray. See
[docs/ASSESSMENT.md](docs/ASSESSMENT.md) §7–§12.

**Seeds and parameter files made before that date render differently under
v2.** To reproduce them exactly, add `water=v1`:

```bash
python -m ukiyo.cli --comp monumental --seed 5 --set water=v1 -o old_seed5.png
python -m ukiyo.cli --params old.json --set water=v1 -o old.png
```

`water=v1` is digest-tested against the pre-v2 revision (`436a4cf`) in
`tests/test_chart.py`. Parameter JSON saved since the change records `water`
and the flags it expanded to. New preset keys apply to older files unless
you set them explicitly. Individual
flags (`bands_model`, `section`, `band_tone`, `chart_iso`, `band_ends`,
`solo_bands`, `chart_join`, `cap_windows`, `sun_clear`, `sun_hero`) still
override the preset, for example `--set water=v2 --set band_tone=0`. The
previous curated set is tagged `gallery-v1` (see Earlier galleries). The
studio offers both versions under **Models → Water**.

**2026-12-04 revision of v2 (v2-fixes).** Three settings were added to the v2
preset: `hole_rel=0.05` (enclosed holes in carved foam thinner than 5% of the
wave's lip thickness are filled; `hole_min`, in line widths, stays the floor),
`tip_view=0.8` (the hero's lip ends at least 80% of the way from its waterline
to the horizon on screen) and `foot_cover=1` (a low swell covers a hero foot
that would otherwise end on a sea row). They change most monumental v2 seeds,
some turbulent and a few ornamental ones. Parameter JSON saved on 2026-12-03
records `"water": "v2"` without these keys, so it now picks them up from the
preset; to reproduce a 2026-12-03 v2 image exactly, add
`--set hole_rel=0 --set tip_view=0 --set foot_cover=0 --set lip_join=0`. See
ASSESSMENT §13.

**2026-12-04 lip-join revision of v2.** `lip_join=1` was added to the v2
preset: the corner where the hero's lip underside meets the hollow is rounded.
This changes the hero of every monumental v2 seed. To reproduce a v2 image made
before it (with v2-fixes) exactly, add `--set lip_join=0`. See ASSESSMENT §14.

**2026-12-04 layout archetypes (layout=auto in v2).** `layout="auto"` was
added to the v2 preset: each monumental seed picks an arrangement of the
picture from its own keyed stream, with weights by aspect class:

| aspect | classic | close | framed | far |
|---|---|---|---|---|
| portrait (< 0.95) | 0.55 | 0 | 0.45 | 0 |
| landscape | 0.4 | 0.3 | 0.3 | 0 |
| ultrawide (≥ 2.2) | 0.4 | 0.2 | 0.4 | 0 |

- `classic`: the previous monumental layout;
- `close`: a close-up of the hero, cut by the frame, low horizon;
- `framed`: the hero, low, behind a dark banded swell rising toward a corner;
- `far`: a small hero under a high horizon (not drawn by `auto`; it waits for
  the sea-row rework, BACKLOG W04).

This changes every monumental v2 seed whose pick is not `classic` (46–62% of
seeds 1–300, by aspect); the other compositions are unaffected. Parameter JSON saved before
records `"water": "v2"` without `layout`, so it now picks up `auto`; to
reproduce a monumental v2 image made before it exactly, add
`--set layout=classic` (digest-tested against `43c17e8` in
`tests/test_layouts.py`). `--set layout=close|framed|far` forces an
archetype. Gallery JSON records the pick as `layout_resolved`. Choose
**Models → Layout** in the studio with the monumental intention. The
pre-layout curated set is tagged `gallery-classic`. See
docs/COMPOSITION.md §8–§10, including the known issues (§10.4).

**2026-12-11 non-breaking water (`sea=v2`) and `far` in `auto`.** The water=v2
preset gains `sea="v2"`. Monumental draws its sea as a planned field:

- swell groups;
- marks scaled by depth, with fine middle-ground lines;
- restrained crest accents;
- a trough at the hero and shoulders over distant breakers;
- swell bands that run along the swell.

`layout="auto"` can now pick `far` (landscape 0.1, ultrawide 0.15, portrait
0, taken from classic only; close and framed picks are unchanged). The other
compositions are unaffected.

**This changes every monumental v2 seed.** To reproduce a monumental v2
image made before it, add `--set sea=v1`. If the seed's pick moved to far,
also add `--set layout=<layout_resolved from its JSON>`. This is
digest-tested against `6f3a090` in `tests/test_sea.py`. `water=v1` is
unchanged. The previous curated set is tagged `gallery-pre-sea`. See
docs/SEA.md §12.

**2026-12-11 distant breakers without a slab (`slab_fix`).** The water=v2
preset gains `slab_fix=1`. In monumental `sea=v2`, a distant breaker's
lower body now fades into the row behind it and its tails taper away,
instead of standing on a flat slab of its own lighter body below the
waterline. Where it stands in front of another wave, the row in front rises
in a broad swell. Its crest, foam and outline above the sea line are
unchanged, and no random draws are added.

**This changes every monumental v2 seed with a distant breaker** (every
monumental curated entry). `sea=v1` and `water=v1` are unchanged, and the
other compositions are unaffected. The previous curated set is tagged
`gallery-pre-slab`. See docs/SEA.md §13.

`--set slab_fix=0` reproduced those images (digest-tested against
`940cfd8`) until the 2026-12-13 cleanup removed the light patches' drawing
code (see Polish below). Those images draw light patches, so they now come
from the tag (see Earlier galleries).

**2026-12-12 the turbulent storm (`storm=v2`).** The water=v2 preset gains
`storm="v2"`. Turbulent draws a planned storm instead of an even field of
equal breakers:

- a leading breaker on a third, near or in the middle ground, at least
  1.45x the next, sometimes with a companion;
- a crowd in clusters with open troughs between them, and small cresting
  breakers in the middle ground, each wave from its own keyed stream;
- an agitated sea: one wind, rounder irregular rows that keep their tone
  until the far haze, and whitecaps drawn as the crest breaking (white
  along the row line, ink on its lower edge only), with spent-wave foam
  behind some breakers;
- breakers sit in their rows and fade with them.

**This changes every turbulent v2 seed.** To reproduce a turbulent v2 image
made before it, add `--set storm=v1`. This is digest-tested against
`d4f0d5a` in `tests/test_storm.py` (the turbulent generator was unchanged
from then until the promotion; `storm=v1` does not draw the sea=v2 field,
so the later polish changes do not touch it). `water=v1` is unchanged, and
the other compositions are unaffected (they ignore `storm`). `--set storm_sea=v1`
draws the storm over the earlier sea rows (round 2). The previous curated
set is tagged `gallery-pre-storm`. See docs/TURBULENT.md §12-§17.

**Polish (2026-12-12).** `water=v2` adds three small fixes:
- `curl_clip=1` (turbulent): no whitecap or spent-wave patch of a row behind
  a breaker shows through the opening under its curl.
- `fringe_root=1` (`sea=v2`): the hooked crest fringe's root tapers into the
  crest line instead of reading as a white wedge.
- no light bokashi patches (`sea=v2`): promoted as `patch_light=0`. The
  setting and the light patches' drawing code were removed in the
  2026-12-13 cleanup. They are still planned, with the same random draws,
  and still steer the crest marks of the rows they cover, so current output
  is unchanged.

This changes turbulent v2 seeds with a mark in a curl opening, and
monumental and turbulent v2 seeds with a light patch or a crest fringe.
`--set curl_clip=0` and `--set fringe_root=0` turn those two fixes off, but
the light patches cannot be brought back by a setting. **To reproduce a
monumental or turbulent image made before the polish round, render it from
the tag `gallery-pre-polish` in a worktree:**

```bash
git worktree add /tmp/pre-polish gallery-pre-polish
cd /tmp/pre-polish && python -m ukiyo.cli --params <old.json> -W 2400 -H 1500 -o old.png
```

Ornamental and atmospheric are unaffected; `tests/test_polish.py` checks
them against `da03628`. See docs/TURBULENT.md §18, docs/SEA.md §14 and
docs/ASSESSMENT.md §15.

**2026-12-13 foam holes inked along their lower edge (`hole_edge`).** The
water=v2 preset gains `hole_edge=1`. A reopened hole in carved foam used to
be lined with a closed ink rim, which could read as a window. It is now
inked along its lower edge only, tapering to nothing at both ends. The holes
themselves are unchanged. This changes v2 seeds with a reopened foam hole
(monumental, turbulent and ornamental; atmospheric is unaffected). To
reproduce an image made before it, add
`--set hole_edge=0`. The previous gallery is tagged `gallery-pre-holerim`.
See docs/ASSESSMENT.md §15-§16.

**2026-12-22 ornamental scrolls (F7).** `water=v2` now includes
`ornament=v2`. A broad open turn can lift the existing bands into a
crest with two pale lines. Tight turns stay as they were. The field keeps
its dot chains and loses the small claws and separate foreground breaker.
`--set ornament_dots=1` adds a group of five dots where it fits (off by default).

**This changes ornamental seeds only.** For the previous gallery or a saved
`water=v2` recipe without an ornament key, use `--set ornament=v1`.
`water=v1` still selects the historical model. Explicit settings override
either preset. See [the comparison and timings](docs/ORNAMENTAL.md#promotion).

```bash
python -m ukiyo.cli --comp ornamental --seed 20 -W 960 -H 1536 -o scroll.png
python -m ukiyo.cli --comp ornamental --seed 5 --set ornament=v1 -W 2400 -H 1500 -o old10.png
```

## Wallpapers

`tools/wallpaper.py` renders wallpaper candidates for a device in two passes:
small previews of every seed (one contact sheet per composition), then the
picks at full size as JPEG (quality 92; `--png` for lossless) with their
params JSON, named `ukiyo_<device>_<comp>_s<seed>.jpg`. Output goes to
`wallpapers/` (git-ignored) unless `--out` is given.

```bash
# previews: 24 seeds of two compositions, zones drawn on the sheets (--overlay is a debug aid)
python tools/wallpaper.py --device ipad-pro-13 --comp monumental,ornamental --seeds 1-24 --overlay
# finals: only the picks, at 2752x2752
python tools/wallpaper.py --device ipad-pro-13 --pick monumental:12,ornamental:3
```

Devices: `ipad-pro-13`, `ipad-pro-11` (square, sized to the long edge, so the
image fills the screen in either orientation), `iphone-pro-max`,
`iphone-pro`, `galaxy-s25`, `galaxy-s25-plus` (portrait, native size),
`mac-5k`, `4k`, `ultrawide` (landscape, the screen's own ratio). `--size WxH`
overrides the size; `--palette` and `--set` work as in the CLI.

Each preset also lists the parts of the screen the system UI covers (phones and
iPads: lock-screen clock and date, dock, home indicator; on Galaxy the
fingerprint area and lock shortcuts; desktops: the menu bar and the dock or
taskbar only). The tool passes them as **`safe_area`**, so the focal elements
are placed clear of them; `--no-safe-area` turns that off. For square iPad
images the focal elements also stay inside the central square that stays
visible in both orientations. The contact sheets mark seeds where a focal
element could not be cleared ("not clear" and a red corner); `--only-clear`
leaves them out. For monumental with `layout=auto`, a blocked layout advances
along **close → classic → framed** until one clears. Framed and far have no
successor. If none clears, the original layout and its warning stay. The tile
label shows a successful path (e.g. `s5 close>classic>framed` on iPad Pro 13).
The params JSON records each attempt in `safe_area_report.layout_retry.steps`.
Pin a layout to keep it even if a focal element overlaps a zone.

`safe_area` is an ordinary composition input (off by default; without it
output is unchanged) and also works from the CLI or a params JSON:

```bash
python -m ukiyo.cli --comp monumental --seed 12 -W 1320 -H 2868 \
  --set 'safe_area=[[0,0,1,0.3],[0,0.86,1,1]]' -o phone.png --save-params phone.json
```

Rectangles are `[x0, y0, x1, y1]` in frame fractions, origin top-left;
`{"avoid": [...], "inside": [x0, y0, x1, y1]}` adds a region to stay inside.
The hero's lip, tip and crest and the sun or moon (monumental), the leader's
lip, tip and crest (turbulent), the spiral centres (ornamental) and the
sun or moon (atmospheric) are moved within their composition's own ranges,
with no new random draws. Sea, sky, bands, background waves and spray may cross
the zones. When nothing fits, the closest placement is used and a
warning is logged. The params JSON records `safe_area` and `safe_area_report`
(whether each focal element ended clear, and what moved). See
docs/COMPOSITION.md §12 for the method, counts and limits.

## Reproduce the documentation images

```bash
python tools/approaches.py        # comparative proofs of approaches A, B, C
python tools/gallery.py contact   # contact sheets (12 seeds x 4 intentions, aspect studies)
python tools/gallery.py proofs    # silhouette / foam / flat / finished sheets
python tools/gallery.py sweeps    # one-parameter sweeps
python tools/gallery.py curated   # 17 curated works and recipes with current water=v2 defaults
python tools/ornamentlab.py out   # compare ornament=v1, field alone and ornament=v2
python tools/gallery.py hires     # 4 print-resolution images (up to 7680 px)
python tools/gallery.py timing    # timing table
python tools/site.py              # the gallery site into site/ (Pillow only; resizes docs/img, renders nothing)
python tools/foamlab.py sheet out.jpg --mode sil   # isolated foam diagnostics (sil / flat / full)
python tools/foamcompare.py out.jpg               # foam models side by side on full compositions
```

`--set foam_model=carved|crown|v1|peel|free` selects the crest-foam model (default `carved`; features can be combined as `crown+merge+impact+collide+cluster+lod`, see [docs/FOAM.md](docs/FOAM.md)).

## Earlier galleries

Each annotated tag preserves the curated set in `docs/img/` before a
seed break. Historical proofs and print previews can be older than the
curated set.

| tag | gallery state | reproduce on today's code (seed-break notes above) |
|---|---|---|
| `gallery-v1` | `water=v1`, before `water=v2` | `--set water=v1` |
| `gallery-classic` | `water=v2`, before `layout=auto` | monumental: `--set layout=classic --set sea=v1`; turbulent: `--set storm=v1`; ornamental `--set ornament=v1`, atmospheric unchanged |
| `gallery-pre-sea` | `layout=auto`, before `sea=v2` | monumental: `--set sea=v1 --set layout=<layout_resolved>`; turbulent: `--set storm=v1`; ornamental `--set ornament=v1`, atmospheric unchanged |
| `gallery-pre-slab` | `sea=v2`, before `slab_fix` | monumental: from the tag only (light patches); turbulent: `--set storm=v1`; ornamental `--set ornament=v1`, atmospheric unchanged |
| `gallery-pre-storm` | `slab_fix`, before `storm=v2` (turbulent) | monumental: from the tag only (light patches); turbulent: `--set storm=v1`; ornamental `--set ornament=v1`, atmospheric unchanged |
| `gallery-pre-polish` | `storm=v2`, before the polish round | monumental and turbulent: from the tag only (light patches); ornamental `--set ornament=v1`, atmospheric unchanged |
| `gallery-pre-holerim` | the cleanup, before `hole_edge` | `--set hole_edge=0`, also `--set ornament=v1` for ornamental |
| `gallery-pre-ornament` | `hole_edge=1`, before `ornament=v2` | `--set ornament=v1` for ornamental |

For `gallery-classic` through `gallery-pre-polish`, also pass
`--set hole_edge=0` when replaying monumental, turbulent or ornamental
images on current code.

For images available from the tag only, use `git worktree add <dir> <tag>`
and render there with the image's params JSON. Earlier tags can already
contain the following default. Check `git tag -n20 <tag>` for the
render revision. `gallery-pre-ornament` preserves both the generator and
gallery at `274d321`. `main` is the current gallery.

```bash
git tag -l 'gallery-*' -n3                                   # list them
git show gallery-classic:docs/img/curated/01_monumental_s5.jpg > old.jpg
git worktree add ../ukiyo-classic gallery-classic             # browse a whole set
git worktree remove ../ukiyo-classic
```

Before regenerating the curated set for a new seed break, tag the last
commit that still holds the old one (`git tag -a gallery-pre-<change>`)
instead of copying it into a folder.

## Code map

| module | role |
|---|---|
| `ukiyo/geom.py` | curve utilities: generalised Euler spirals, offsets, ribbons, tapers |
| `ukiyo/wave.py` | **approach A**: spine-and-lip wave construction, tip-position solver, samplers |
| `ukiyo/foam.py` | crest foam (carved model: crown cap and talons merged into one carved mass, hook resolution, scale-aware detail), landing splash; see [docs/FOAM.md](docs/FOAM.md) |
| `ukiyo/waveart.py` | emits a wave: bokashi body, two engraved contour families, key lines, foam |
| `ukiyo/sea.py` | sky, kasumi mist bands, sun/moon, land, trochoidal swell rows, rain, reflections |
| `ukiyo/marbling.py` | **approach C**: vortex-advected material lines (used by the ornamental intention) |
| `ukiyo/compose.py` | the four composition programs and the parameter set |
| `ukiyo/render.py` | cairo rasterisation, proof modes, procedural woodblock finishing |
| `ukiyo/palettes.py` | eight restrained pigment palettes |
| `prototypes/` | approach B (implicit field) and the comparison experiments |
