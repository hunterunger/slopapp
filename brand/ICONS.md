# Slopapp app icons: Nordic herbarium

Each icon is a small object made in Blender. The drawing, palette and botanical plate come from
`apps/<Name>/Icon.py`. The front of the object faces the camera, with the light falling from the
upper left. Use the material to explain the object. Awake has a glazed cup with a ring of crema,
Snapper has a machined lens, and Tidy catches an app and its files in an enamel bin.

Keep the action legible in silhouette. One botanical engraving belongs on the largest clear surface.
The launcher keeps the owner's stacked sheets in birch and ochre over moss with a linden impression.

## Anatomy

| Layer | What | Rules |
|---|---|---|
| Tile | The app's own Nordic colour on dyed leather | One `TILES` colour per app |
| Back (depth 2) | Case, body, sheet or supporting surface | Let the shape fill the tile |
| Middle (depth 1) | Secondary parts, cards, lines, rims | Use a narrow bevel on thin parts |
| Front (depth 0) | The part that acts | Usually one accent per icon |
| Print | One Köhler plate | Pressed into hide or printed on the object |

Keep at most three drawing depths. The first part in the list sits in front. The relief recipe sets
the height of each part above the leather and the width of its bevel. Blender supplies reflections,
grain and contact shadows. Disable extra glass, shadows and specular effects in Icon Composer.

Use separate Blender meshes for objects with an underside, an opening or a working tip. For
example, Paper's `tools=(Tool("fountain_pen", 384, 576, 135),)` puts the nib at the end of
the ink stroke. Coordinates start at the top left. Angles run clockwise from north along
the tool's local +Y axis. Place each object once and set its height in the model so it sits
on the surface underneath. Use an empty part list and `relief={}` for a fully modeled
foreground, as in Devkit. Snapper pairs a leather band in the relief with a separate
camera assembly. The launcher uses the original path coordinates for its modeled layers
and the same paths to mask the linden print. Moving a model invalidates both photographs.

## Construction

The canvas is 1024 × 1024. Give macOS the full square so it can cut its own continuous corners.
The leather rolls over the last 49 units. The two tooling lines follow the mask at perpendicular
distances of 46 and 60 units. `tile_edge` uses a spline fitted to a 2048 px macOS export, averaged
over the eight reflected half-corners. Check the distance at the diagonal as well as the sides.

| Token | Value | Use |
|---|---|---|
| Grid | 32 (anchors), 64 (layout) | Use 32-unit anchors for the drawing primitives |
| W1 | 128 | Bodies, tracks, handles, tubes |
| W2 | 64 | Text lines, rims, rings |
| H | 32 | Cuts, slits, small corners |
| Gap | 64 | Between neighbouring parts |
| Padding | 96 or 128 | Inside a surface, to its contents |
| Corners | 256 − inset | Starting radius for interior parts. The outer tooling follows the measured mask |
| Free corners | pill (r = h/2), or r = 32 on polygons (16 on tiny ones) | |
| Bends | r = 256 | Every curve in a route; transit-map style (straight, 45°, straight) |
| Angles | 0°, 45°, 90° | Use radial divisions for a dial and natural tilts for loose pieces |
| Bleed | −64 / 1088 | Shapes that leave the tile |
| Clear zone | 32 | Unprinted margin around anything sitting on a print |

Check alignment with the construction overlay (`herbarium.py render` writes
`build/icons/<App>-construction.svg`). It shows the 64 grid, the centre axes, the 64 and 128 inset keylines,
and the 256/384 circles.

## Colour

Use warm birch for light objects and charcoal for ink. Keep the tile colours muted.

| Token | Light | Dark | Use |
|---|---|---|---|
| birch | `#F5F0E8` | `#3B3833` (surface), `#E8E1D5` (base) | Sheets and light objects |
| charcoal | `#2F2D2A` | `#171614` | Ink: lens glass, nibs, collars |
| night | `#24231F` | | What dark mode mixes toward |

Each spec names six colours:

| Role | Rule of thumb |
|---|---|
| `tile` | An unclaimed `TILES` colour: `herbarium.py tiles` lists who has which. When none are left, add a muted, natural colour to `TILES` |
| `main` | Usually the tile colour, or a strong colour for the hero part |
| `main2` | Lighter: about `mix(tile, birch, 0.5)` |
| `main3` | Deeper: about `mix(tile, charcoal, 0.3)` |
| `accent` | One of lingonberry `#B9473B`, ochre `#E0B054`, clay `#C4704F`, spruce `#4F7A72`. Pick one that contrasts with the tile |
| `muted` | A quiet tint for secondary parts, at least 1.35:1 against what it sits on |

The light and dark role palettes are the starting point for the construction and contrast checks.
Every part that sits on another declares it (`on=`). The check requires at least 1.35:1 in each
palette. Check the actual renders as well. The dark photograph lowers the midtones in linear
light while keeping pale inlays and polished highlights bright.

## The print

1. **One plate per app**, from *Köhler's Medizinal-Pflanzen* only, so every print shares one
   engraving style. The index of all 289 BHL-scanned plates is in
   `brand/plates/commons-koehler-meta.json`. Each must be marked public domain, and its source is
   logged in `brand/plates/sources.json` and `brand/plates/SOURCES.md` (generated). The spec names
   the plant (`Print(plant=(botanical, common))`) for the credits and the website.
2. **Pick a plant with a reason** when one exists: coffee for Awake, flax (linen paper) for Paper,
   or hops for Switchboard, a climbing bine that branches as it grows. Otherwise choose
   for the leaves: big, clear leaf shapes print best. Avoid plates that are mostly roots, dissection
   figures or thin stems.
3. **Crop** a square around the densest leaves. **Erase** family labels and stray figures.
4. **Placement:** print the icon's largest uninterrupted surface. That's the ground (tile) when it
   shows, or the object's big surface when the object covers the tile (Clips' sheet, Paper's sheet,
   Awake's saucer, the face of Zones’ clock). Never print thin parts.
5. **Tone.** Plate alpha controls pigment and depth. Use a deeper impression on the hide and
   a shallower one on a sheet or saucer. A white SVG mask can isolate the subject.
6. **Clear zones.** Give foreground details on a printed surface a 32-unit margin with `clear=[...]`.
   Keep the impressions clear of the edge tooling. Use one plate per app.

## Drawing a new icon

1. **Find the object.** What would this app be if it were a physical thing you could put on a
   desk? The tile becomes that thing, seen straight on or from above. Prefer the object over a
   symbol (a clipboard, not a clipboard icon).
2. **Block it in on the grid.** Use the weights and gap above. Bleed the main surface off one or
   more edges. Keep it to 3–9 parts.
3. **Choose the part that acts** (the clip, the pen, the switch, the bulb) and give it the accent.
4. **Assign depth:** back = the tile thing, front = the actor.
5. **Pick a tile colour** nobody uses (`new` already did), then the other roles.
6. **Pick and fetch the plate**, set the crop, choose where it prints and which parts get clear
   zones.
7. **Assign materials.** Give each part a `(material, height, bevel)` tuple in `relief`. See
   `apps/Clips/Icon.py` for an example. Register a freestanding model in `objects.py` or
   `instruments.py` and place it with `Tool`. Use `ART` in `relief.py` for a custom base
   such as Awake's saucer. An omitted recipe keeps the older vector workflow.
8. **Render on the art machine.** Review the draft, then make the full photographs and check
   the compiled appearances. Only the art machine needs Blender and the Python art packages.

The following setup was tested with Blender 5.2 and Python 3.12 on Apple silicon. Cycles uses
Metal when available. The renderer runs headlessly and leaves the foreground Blender session alone.

```sh
uv venv --python 3.12 build/icon-env
uv pip install --python build/icon-env/bin/python numpy==2.5.5 scipy==1.18.1 pillow==13.0.0 resvg-py==0.5.0
export BLENDER=/Applications/Blender.app/Contents/MacOS/Blender
```

```sh
python3 scripts/icons/herbarium.py new <App>        # apps/<App>/Icon.py from the template (new-app.sh does this)
python3 scripts/icons/herbarium.py tiles            # which tile colours are taken
python3 scripts/icons/herbarium.py plates farn      # search the plate index (German/Latin names)
python3 scripts/icons/herbarium.py fetch <App> "File:Köhler's Medizinal-Pflanzen … (Plate 81) (….jpg"
build/icon-env/bin/python scripts/icons/relief.py --draft <App>  # 768 px in build/icons/relief/
build/icon-env/bin/python scripts/icons/relief.py <App>          # 2048 px master and AppIcon.icon
python3 scripts/icons/herbarium.py check <App>
build/icon-env/bin/python scripts/icons/test_relief.py          # macOS contour and asset checks
python3 scripts/icons/herbarium.py render <App>     # apps/<App>/AppIcon.icon, then build/icons/: 6 looks, 16/32 pt, construction
python3 scripts/icons/export_web.py <App>           # the website's icon and print (web/public/icons, prints)
```

## Review checklist

- [ ] `check` passes: grid, weights, roles, depth ≤ 3, unique tile colour, contrast, plate licence.
- [ ] The object and its action make the app identifiable at a glance.
- [ ] Recognisable at 32 pt; distinct from its neighbours at 16 pt (Finder list), light and dark.
- [ ] One part clearly acts, and it's the accent (or has a reason not to be, like Awake's coffee).
- [ ] Construction overlay: edges sit on keylines; corners near the edge are concentric; spacing is the gap.
- [ ] The print sits on one surface with crisp edges; clear zones around everything on it; labels erased.
- [ ] Dark, Clear and Tinted renditions hold up (nothing vanishes, nothing glows).
- [ ] It looks like it belongs next to the existing icons: put it in the review sheet with them.

## How it's built

| Path | What |
|---|---|
| `apps/<Name>/Icon.py` | Drawing, colours, plate, crop and relief recipe |
| `apps/<Name>/AppIcon.icon` | The generated Icon Composer document. Committed, so CI never needs the plate pipeline; Icon Composer can open it |
| `scripts/icons/relief.py` | Makes the height and material fields, then downsamples the Cycles render and derives Dark |
| `scripts/icons/studio.py` | Builds the mesh, procedural materials, softboxes and overhead camera inside Blender |
| `scripts/icons/workbench.py` | Shared materials, turned profiles, cutouts, bevels and mesh construction |
| `scripts/icons/objects.py` | Models the launcher, desk objects, dials, type block and mechanical assemblies |
| `scripts/icons/instruments.py` | Models the pencil, fountain pen, pipette, wrench, screwdriver, sliding ruler, camera, microphone and hourglass |
| `scripts/icons/herbarium.py` | The generator and style check (`build`, `check`, `render`, `new`, `tiles`, `plates`, `fetch`) |
| `scripts/icons/_template.py` | What `new` copies |
| `scripts/icons/export_web.py` | The website's icons (`web/public/icons/`), prints (`web/public/prints/`) and `web/src/generated/herbarium.json` |
| `brand/plates/prints/<Name>.png` | The processed one-colour print (committed), with a `.key` recording the crop/erase it was made with |
| `brand/plates/` | The Köhler index, `sources.json`, `SOURCES.md`. `raw/` holds the downloaded plates and isn't committed |
| `brand/icon-lab/` | The exploration history. Not the spec |

1. **Artwork.** Commit `Icon.py`, the print and its key, and `AppIcon.icon` including
   `Assets/Day.png` and `Assets/Dark.png`. The two 1024 px photographs share one layer.
   macOS derives the tinted and clear appearances. Keep the masters in ignored `build/icons/relief/`.
2. **Build and gate.** `herbarium.py build` reuses the photographs and assembles the document.
   `check` verifies the spec and the input fingerprint embedded in each PNG. Missing or stale
   photos require a new Blender render. Changes to shared geometry or shaders require an explicit
   rerender of the affected apps. Ordinary builds and CI never invoke Blender.
3. **Prints.** Changing a crop or erase list requires the raw plate on the art machine. Use
   `fetch` if necessary. The next relief render updates the print and its key.
4. **Scaffold:** `scripts/new-app.sh` runs `herbarium.py new <Name>`: the template on the first
   unclaimed `TILES` colour. The app builds without an icon until the spec is drawn and its plate
   fetched.
5. **Website and launcher:** `export_web.py` renders each app's committed `AppIcon.icon` (Default
   and Dark), so the website shows the icon the app ships with. The launcher shows installed apps'
   own icons, and the release's `<Name>-icon.png` (the `bundle.sh` preview) for the rest.

The launcher preserves the owner’s isometric artwork, including its off-grid coordinates.

Requirements: Xcode 26+ (`ictool`, `actool`) and Python 3 (the macOS one is fine). ImageMagick
only to re-process a print or export the website's WebP files.
