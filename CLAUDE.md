# XC70 for the 3D garage

A 3D model of a 2004 Volvo XC70 D5 AWD (P2, European, left-hand drive) with repair guides, to be contributed to
https://github.com/iprotsiuk/garage. First job: battery replacement.

This is an ongoing project. The owner comes back every few weeks with photos of another area of the car.

## Working with the owner
- Short, direct answers. No long explanations, no "want me to...?" at the end.
- Build live in the open Blender window, in small steps, so they can watch. Good edges and details matter most.
- They won't take the wheels off. No LiDAR phone; photos come from a Sony A6400.

## What to do when new photos arrive
1. Look in `photos-inbox/`. Make a contact sheet, see which area it is.
2. Move them to a folder for that area (`battery/`, `engine/`, `underside/`, `interior/`...). Never edit the originals.
3. Pick the few sharpest photos per part. Note their numbers under "Best photos" below.
4. Work out positions first: where each part sits and meets its neighbours, in cm. Then the shapes.
5. Build a small group of parts at a time in Blender. Scale from known sizes (wheelbase, wheels, battery case, bolt heads).
6. Render from the same angle as the photo, put them side by side, fix what differs. At least three rounds.
7. Run the clean build check, update "State" and "To do" here, commit and push.
8. Tell the owner what is done and which photos are missing.

Anything not measured or not visible in a photo is an estimate: write it down as one.

## Folders
In git: `model/*.py`, `tools/`, the notes. Everything else stays on the PC only (see `.gitignore`, which is an allow list).

| Folder | What |
|---|---|
| `photos-inbox/` | new photos, unsorted |
| `exterior/` | 413 originals of the outside, 3 GB |
| `battery/`, `engine/` | empty, waiting for photos |
| `model/` | scripts; `xc70_work.blend` is a saved build |
| `tools/` | checks and renders |
| `base-models/` | downloaded V70 meshes |
| `manuals/` | owner's manual, specs, price list, petrol workshop pages |
| `preview/`, `work/` | scan pictures and 14 GB of scan data |

- `references.md`: photo links for engine, underside, battery
- `measurements.txt`: published sizes
- `battery-job-notes.md`: facts for the first job

## Building
Needs Blender 5.2, `scipy` and `shapely` in `model/_libs` (`pip install --target model/_libs scipy==1.18.1 shapely==2.2.0`, Python 3.13),
and the base mesh in `base-models/dennis_andersson/source/`.

    blender -b --factory-startup -P tools/build_check.py                       # clean build, saves model/xc70_work.blend
    blender -b --factory-startup -Y model/xc70_work.blend -P tools/ov.py -- OUT "XC70,V70"   # side, front, rear renders
    python tools/comp.py OUT                                                   # outlines over the photo views in preview/

Live in the open Blender: put `model/` and `model/_libs` on `sys.path`, `importlib.reload(xc)`, then `xc.build()` or one step from
`xc.STEPS`. To redo a part, delete its objects from the collection "XC70 car" and call its function.

- `model/xc.py`: the car. `kit.py`: helpers and materials. `shape.py`, `parts.py`: outlines still in use.
- Coordinates in the scripts: cm, x left, y rear, z up, zero on the ground under the middle of the front axle. 1 Blender unit = 10 cm.
- In the garage app: 1 unit = 10 cm, [car's left, up, forward].
- Never reset the owner's Blender to factory settings. Use `--factory-startup` only for separate background runs.
- Open downloaded .blend files with scripts off (`-Y`).

## Method
The body is the "volvo v70" mesh by Dennis Andersson, turned into an XC70: lifted, with cladding, arches, grille, lamps, wheels and
tyres made by script and checked against photos.

Tried and dropped: body from the photo scan (broken surfaces), body sculpted from formulas (looked crashed). Don't go back to these.
The scan is still good for positions and outlines.

Engine, underside and interior: made from scratch by script, one small group of parts at a time, the way the garage's own Mazda was.

## Facts about this car
- D5, 2401 cc, 163 bhp, 340 Nm, 5-speed Geartronic. Engine code should be D5244T (to confirm on the label).
- Tyres: Yokohama Geolandar A/T G015. Size marking not readable in the photos; radius measured at about 33 cm.
- Values for the petrol XC70 count only for what the body shares. Never use them for engine jobs.

## Garage repo rules that matter
- One issue first (https://github.com/iprotsiuk/garage/issues/16), then wait for the label `accepted`. No pull request before that.
- Car key: `volvo-xc70-2004`. Start with `node scripts/new-car.mjs`, add the model with `node scripts/put-model.mjs`,
  check with `node scripts/check-data.mjs cars/KEY` and `./update.py check`.
- Up to 24 MB a file, 40 MB a car. No .blend files.
- Every part that comes off or turns is its own named object, right side ends in `_r`. Bolt counts must be right. Nothing floats.
- `car-src/KEY/README.md` lists sources, which shapes are estimates and what was never tried.
- Text from manuals in our own words only.

## Never goes into any repo, this one included
- Photos, scan data and previews: the number plate is readable in them. Plates in the model stay blank.
- VIN, address, keys. Other people's photos and manuals.

## Base mesh licence
"volvo v70", Dennis Andersson (@bigslavehd), CC-BY: https://sketchfab.com/3d-models/volvo-v70-6a1aed1ffa8741e292d5b9043fdaaf9c
Credit goes in the car README, `THIRD-PARTY.md` and the pull request. Where that mesh first came from isn't proven, so the garage owner
may refuse it. Don't use the Merc_TV model (from a BeamNG mod).

## State (2026-12-27)
Outside done to a first version: body, cladding, arches, wheels, tyres, grille, lamps, fog lamps, blank plates.
170 objects, 334,000 triangles. Clean build passes. Side outline follows the photo closely.
Issue #16 is open with no answer yet.

## To do
- [ ] Headlamps: clear cover, dark housing, round high beam inboard, wide low beam, ribbed indicator with amber bulb
- [ ] Lower front bumper: slanted struts beside the intake, scooped fog lamp recesses, lower panel; beige strip under the intake
- [ ] Dark liner so the cabin and tail lamp insides don't show
- [ ] Wheels: spoke tips meet the rim, larger centre cap
- [ ] Split doors, bonnet and tailgate into named parts
- [ ] Check the seam between bumper and arch
- [ ] Wheel centre height into `measurements.txt` (about 32.8 cm from the scan)
- [ ] Battery area: needs photos
- [ ] Likely second job: Haldex pump and filter (owner thinks the pump is broken; test before buying). Needs underside photos
- [ ] GLB export, data files, battery guide, README with credit

## Photos wanted
Overlap the shots, even light, no flash, a ruler or tape in some of them. One wide shot, then closer.
1. **Battery** (first): boot floor open and closed; tray out; battery with cover on and off; both clamps; hold-down and its nuts;
   vent hose at the battery and where it leaves the body; the label.
2. **Engine bay**: from the front, both sides and above; cover on and off; close-ups of each corner; the engine label.
3. **Underside**: only on a proper lift or stands. Front to back, then angle gear, propshaft, Haldex, rear subframe, exhaust.
4. **Interior**: dashboard, seats, doors, boot.

## Best photos
In `exterior/`: DSC03628 front left wheel; 3632, 3635 tread; 3635, 3638, 3641 front, headlamp, fog lamp, bumper; 3390 front left view;
3572 to 3600 rear, tow bar, wheels; 3698.
