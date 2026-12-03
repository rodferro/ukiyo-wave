# Ukiyo Wave — procedural ocean waves in the spirit of Japanese woodblock prints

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

## Command line

```bash
python -m ukiyo.cli --comp monumental --seed 5 -W 3840 -H 2400 -o wave.png
python -m ukiyo.cli --comp ornamental --seed 3 -W 7200 -H 3086 --set energy=0.8 --set foam=1.0 -o print.png
python -m ukiyo.cli --params docs/img/curated/01_monumental_s5.json -W 2400 -H 1500 -o again.png
python -m ukiyo.cli --comp turbulent --seed 8 --mode silhouette -o proof.png --save-params p.json
```

`--mode` is `silhouette`, `foam`, `flat` or `finished`. The aspect ratio comes
from `-W/-H` and changes the composition itself, not only the crop.

## Reproduce the documentation images

```bash
python tools/approaches.py        # comparative proofs of approaches A, B, C
python tools/gallery.py contact   # contact sheets (12 seeds x 4 intentions, aspect studies)
python tools/gallery.py proofs    # silhouette / foam / flat / finished sheets
python tools/gallery.py sweeps    # one-parameter sweeps
python tools/gallery.py curated   # 16 curated finished artworks + their params
python tools/gallery.py hires     # 4 print-resolution images (up to 7680 px)
python tools/gallery.py timing    # timing table
python tools/foamlab.py sheet out.jpg --mode sil   # isolated foam diagnostics (sil / flat / full)
python tools/foamcompare.py out.jpg               # foam models side by side on full compositions
```

`--set foam_model=carved|crown|v1|peel|free` selects the crest-foam model (default `carved`; features can be combined as `crown+merge+impact+collide+cluster+lod`, see [docs/FOAM.md](docs/FOAM.md)).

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
