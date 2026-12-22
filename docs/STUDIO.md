# Studio model and wallpaper controls

22 December 2026 · `studio-controls` from `ac6230d`

The old form saved only the settings it drew. Loading a recipe could silently lose its model overrides and placement zones. The updated [studio](../static/index.html) keeps the user's selections separate from the resolved settings returned by the [server](../ukiyo/server.py). It remains a single HTML page with no build step. The server stores no session.

## Models

**Default** omits the key from the render request and from saved settings. This matters when changing water models. For example, `water=v1` with Layout left at Default gives classic, while choosing **auto** explicitly runs the layout picker. Switching intention hides and disables unrelated controls. Hidden values stay out of the request and saved recipe.

| Panel screenshot | Visible switches | Example |
|---|---|---|
| [Monumental](img/studio/monumental.jpg) | Water, Sea, Layout | s5, v2 water and sea, classic |
| [Turbulent](img/studio/turbulent.jpg) | Water, Storm | s8, default water, v2 storm |
| [Ornamental](img/studio/ornamental.jpg) | Water, Ornament, Crest dots | s14, v2 water and ornament, dots on |
| [Atmospheric](img/studio/atmospheric.jpg) | Water | s2, default water |

`GET /meta` returns `models` (values by key), `model_keys` (keys by composition) and `devices` alongside the existing defaults, compositions and palettes. The sources are the [caption mapping](../tools/site.py), [water presets](../ukiyo/compose.py), [layout archetypes](../ukiyo/layouts.py) and [wallpaper presets](../tools/wallpaper.py). Each new water preset contributes its own component versions. The implicit v1 baseline and auto layout are additional choices. Crest dots is the numeric flag `ornament_dots`. Off writes 0 and On writes 1.

## Safe area

A device sets the format, native export width and `safe_area`. Selecting **None** removes the zones and unlocks the format. The nine current device ratios fit the preview exactly. For example, [iPhone Pro](img/studio/phone.jpg) previews 1206 × 2622 at 402 × 874. An imported area without a known preset displays as **From JSON**.

**Show zones on preview** draws SVG rectangles over the image. Red marks each avoid region. The dashed iPad square outlines the area visible in both orientations. The check concerns focal elements, so other water or sky marks can cross the rectangles.

![Monumental seed 17 on iPad Pro 13 with the overlay and a successful retry from classic to framed.](img/studio/safe.jpg)

On iPad Pro 13 with Layout set to auto, seed 17 clears after a retry from classic to framed. Turbulent with storm v1 reports that placement is unavailable.

### Retry chain

The banner shows the original layout and each attempt in order. On iPad Pro 13, seed 5 used to [stop with a warning](img/studio/warning.jpg) after trying classic. It now [clears with framed](img/studio/retry-cleared.jpg). On iPad Pro 11, [seed 13](img/studio/retry-kept.jpg) fails both retries. The studio keeps close and lists the blocked lip, tip and crest for that original layout.

`POST /render` still returns a PNG. `X-Layout` gives the actual monumental layout. When placement was requested, `X-Safe-Area` carries the scene report including any `layout_retry`. The saved input can therefore keep `layout=auto` even after a retry. Only the latest preview request can update the displayed image and report.

## JSON round trip

[Exported JSON](img/studio/ornamental-21.json) · [Restored studio](img/studio/roundtrip.jpg)

1. Select ornamental, s21, Flat colour, water v2, ornament v2 and Crest dots On. Choose `ipad-pro-13` and enable the overlay. Wait for the placement report, then choose **Save params**.
2. Load an older JSON such as `{"composition":"monumental","seed":1,"palette":"auto","finish":{}}`. The switches return to Default and the device, overlay and report clear.
3. Load the first file, wait for the preview and save again. Refresh the page to check local storage. Toggle the overlay and compare the two native PNG exports.

The Chrome check captured the JSON download, passed its bytes back through the file input and repeated the save. Both JSON exports matched byte for byte. The 900 × 900 flat preview PNG matched before and after loading and after a page reload. The 2752 × 2752 exports with the overlay on and off were byte-identical. Local storage holds the input settings. The JSON download includes `safe_area_report` when the preview has returned one. Placement is recomputed on load.

## Repeat the checks

Run from the repository root with the project environment active. The HTTP tests start a temporary loopback listener. The last command starts the interactive studio at <http://localhost:8765>.

```bash
python -m pytest -q tests/test_studio.py tests/test_site.py
git diff --exit-code ac6230d -- tests/fixtures
python -m ukiyo.server
```

The screenshots are 1350 × 850 Chromium captures of the local studio with the example settings. The original PNGs and browser check log are in `experiments/studio-controls/` locally.

On `studio-controls`, 34 studio and site tests passed in 37.37 seconds. All ten digest fixture files matched `ac6230d`. No generator modules changed in that round. See [Composition §14](COMPOSITION.md#14-safe-area-retry-chain-2026-12-22-retry-chain) for the later retry results.
