# Mandalab

A touch-first web app for designing radial geometric patterns (mandalas) in the style of a hand-inked compass-and-ruler drawing. It started as a Claude artifact and is used mainly on an iPhone. The owner is a mechanical design engineer who fabricates things (Bambu and FlashForge 3D printers, CNC, laser via LightBurn, Illustrator, Rhino), so exports for fabrication matter.

## Files

- `index.html`: the whole app. HTML, CSS and one script, no build step, no dependencies except the Jost font from Google Fonts.
- `tests/`: Playwright and Node checks (see Testing).

Run it by opening `index.html` in a browser, or serve the folder (`python3 -m http.server`) and open it on a phone on the same network.

## Features (all working)

- Symmetry 3 to 24, a center shape (cube, nested polygon, star, flower) and a stack of layers.
- 18 layer shapes: web fan, pyramid, chevron, diamond, petal, rays, circles, star lines, rings, lattice, gem, arch, leaf, spiral, scallops, zigzag, beads, braid. Plus `doodle` (kaleidoscope finger drawing).
- Per-layer modifiers: twist, wave (+ ripples), alternate, echo, jitter (seeded, symmetric), spin.
- Hand-drawn wobble done as vector geometry (smooth noise), not an SVG filter.
- Paint: tap-to-fill and auto colour (stained glass, rings, gradient, confetti; colour sets plus a Custom set of 2 to 8 colours; coverage; background), rainbow, repeat modes, eraser, reset.
- Motion: spin, sway or clockwork per layer, breathing, quick setups; paint spins with its layer.
- Mutate (breed six variations), Shuffle, presets, undo/redo (80 steps), gallery saved on the device.
- Gestures: one finger turns, two fingers pinch, pan and turn, double-tap re-centers, tap a ring to edit it.
- Mouse (PC): left-drag turns, wheel zooms about the cursor (trackpad pinch too), right, middle or Shift-drag pans, double-click re-centers. The header hint switches on `(hover:hover) and (pointer:fine)`.
- Export: 2048 px PNG; layered "cutting SVG" with real units (mm or in), hairlines, one colour per layer for LightBurn, outline and detail split, cut circle, Inkscape layer labels, and paint traced into vector shapes.

## Coordinate system and data model

- Design space is a 1040 x 1040 box centered on 0,0 (`viewBox="-520 -520 1040 1040"`). Radii (`r0`, `r1`) are in these units; the design reaches about 480.
- Each per-slice motif is drawn in a local frame: `u` points outward along the slice axis, `v` is tangential. `T(u,v)` rotates it into place for slice `i`.
- `S` is the whole design state (plain JSON, saved to localStorage `pc-current-v1`, undo stack in `hist`):
  - `N, rot (deg), scale, px, py, pal, pen, hand, guides, pulse, rainbow, prep`
  - `mo {style, speed, bs, ripple}` motion
  - `auto {on, scheme, set, seed, cov, bg, custom}` auto colour; `set:'custom'` uses `custom` (hex list, checked by `okHex`)
  - `center {type, size, depth, twist, fill, col, sp}`
  - `layers[] {type, r0, r1, w, n, m, bow, sk, off, flip, wt, col, fill, vis, tw, wv, wk, alt, ec, jt, seed, sp, mir, strokes?}`. The meaning of `n, m, bow, sk, w` depends on the type; the labels and ranges live in `TY[type].p`, and `TY[type].def` holds defaults applied on a type switch.
  - `fills[] {r, a, c, rp}` tap-paint seeds in design polar coords relative to `rot` (`c` '' means erase).
- `norm()` fills in defaults for anything loaded (old saves, gallery, presets). Add new fields there and to the `*DEF` objects.
- Other localStorage keys: `pc-gallery-v1`, `pc-export-v1`, `pc-custom-v1` (last custom set, used as the default `custom` for designs that have none).

## Script map (comment markers in index.html)

1. Constants: `PALS` palettes, `SETS` auto-colour sets, `TY` layer types, `MODS`, `LDEF`/`CDEF`/`BASE`/`MDEF`/`ADEF`, `PRE` presets.
2. `/* geometry */`: `mapPt` applies modifiers (`MOD`) then wobble (`HAND`, `wob`). `P(T,pts,closed,sm)` draws a polyline; with modifiers or wobble it subdivides and emits Catmull-Rom cubics (`emit`), with `sm` = 1 for all-smooth or an array of corner flags. `CIR` makes circles (true arcs when nothing warps them). `MO` holds per-slice motifs, `GL` the whole-circle ones (star, ring, braid). `layerG` runs echo copies; `centerG`; `build(S,o)` returns SVG markup. `MOD` and `HAND` are globals reset in `finally` blocks.
   - Curves must be sampled no more than about 30 units apart and passed with `sm`, or they show facets.
3. `/* state */`: `commit()` pushes history and saves; `setK('L.w', v)` style keys (groups: `L` selected layer, `LS.i` layer i spin, `C` center, `A` auto, `M` motion, `S` root).
4. `/* paint */`: the paint pipeline renders the design to a 1024 px canvas (`doPaint`), then `paintCore` runs auto colour, tap-fill floods and soft edges, and the result is shown as an `<image>` over the drawing. Keyed and cached by `pkey()`. `autoColour` skips small or thin regions (the grey anti-aliased fringe along lines, blended in by the soft-edge pass) but keeps any region of plain background colour however small, so corner slivers between frames get coloured. While playing, `splitPaint` gives each piece to the layer whose lines surround it (using an ID-colour render, `idc`) so it rotates with that layer.
5. `traceColours` + `growIntoLines`: re-renders at 2048 px for the cutting SVG and traces each colour into vector loops (crack-edge tracing + RDP), with neighbouring colours meeting mid-line.
6. `/* render */` and panels: `render()` rebuilds the SVG; `panelR()` draws the active tab (layers, center, paint, motion, style). Everything is event-delegated through `data-*` attributes (`data-k` sliders, `data-set` segmented buttons, `data-act` actions, `data-ex` export options).
7. `/* motion */`: one rAF loop (`tick`, guarded by a loop id) sets transforms on `g[data-i]` groups.
8. `/* random and mutate */`, `/* export */` (`exportSVG`, `save`, `exR`), `/* gestures */` (pointer events; `fast()`/`moveView()` move the existing SVG during drags and wheel zoom, and rebuild on release; `g0.pan` marks a mouse pan), `/* boot */`.

## Artifact-only hooks (safe to keep, harmless outside claude.ai)

- `window.claude.hot` snapshot/ready keeps state across live reloads in claude.ai.
- `window.claude.use('downloads')` gives real downloads inside the artifact (the sandbox blocks normal ones). Outside claude.ai (no `window.claude`), `dlSave` falls back to a Blob link with `download` (`blobSave`), which saves to Files on iPhone. Inside an artifact without the API, Download buttons hide and Copy is offered (`canDl()`).

## Conventions

- Phone first (iPhone): 44 px touch targets, 16 px inputs, sticky drawing on top with sticky tabs under it, no hover-only UI, works with Reduce Motion.
- The drawing box (`.sq`) is sized with container units on `.artw` so it stays square in any window shape; the paint image only covers the square.
- Light and dark themes via `light-dark()` tokens; the drawing palettes are separate from the app chrome.
- Keep it one file unless there's a good reason; flat CSS; values loaded from storage are never inserted as markup.
- After changes, run the tests and look at renders; geometry bugs are visual.

## Testing

Needs Python Playwright with Chromium, Node, and `rsvg-convert` + ImageMagick for the geometry sheet.

- `python3 tests/ui_test.py`: clicks through every feature on an iPhone-sized viewport and reports page errors (should print `ERRORS: 0`).
- `python3 tests/paint_test.py`: exercises every Paint control and saves screenshots to /tmp.
- `python3 tests/export_test.py`: checks the cutting SVG is well formed with the right size and layers.
- `python3 tests/trace_test.py`: auto colour + traced paint in the export.
- `python3 tests/shapes.py && node /tmp/shp.js`: renders every shape with every modifier at 3, 5 and 24-fold and flags NaN output; SVGs go to /tmp.

## Ideas not built yet

1. 3D print export: lines as raised ridges, paint colours at different heights, multi-colour 3MF per paint colour for an AMS.
2. Shadow box layers: each ring as its own sheet for laser or CNC, with connecting tabs and alignment holes.
3. Frame shapes: clip to hexagon, square or coaster shapes, with the frame as the cut line.
4. Text ring: lettering around a band, exported as paths.
5. Tiling mode: repeat in square or hex grids.
6. Motion GIF or video export; dashed, double or tapered line styles.

## Known limits

- Paint is computed on a raster (1024 px on screen, 2048 px for the traced export), so it recomputes after edits (about 0.2 s; tracing about 1 s on desktop).
- The PNG export captures the current view (zoom and pan); the cutting SVG always exports the whole design centered.
- `splitPaint` ID colours support up to 60 layers.
