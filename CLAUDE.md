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
7. Run the clean build check and the spec checks, update "State" and "To do" here, commit and push.
8. Tell the owner what is done and which photos are missing.

Anything not measured or not visible in a photo is an estimate: write it down as one.

## Parts pipeline (specs first, then shapes)
Every part gets an entry in `specs/<area>.json` before or while it is built: where it sits, sizes, OE and aftermarket
part numbers, and a source for every number. `tools/specs.py` holds the format.
1. **Manual**: `python tools/specs.py manual WORDS` finds the page (location drawings: p168 engine bay, p176 battery,
   p186/188/190 fuse boxes, p155 jacking points, p178-183 bulbs). Facts go in our own words with the page.
2. **Catalogue**: motostacja.com, type `ktypenr=16845` (XC70 I 295, D5 AWD, D5244T). Cloudflare: use Chrome. Take sizes
   and OE numbers from the part listing; where it lists several versions, note each with `fits` and let a photo of
   the part's number settle it.
3. **Ads**: `python olx-parts/fetch.py` (OLX) and `python olx-parts/otomoto.py` (otomoto parts by donor car XC70/V70,
   with the manufacturer's part number and often the donor's year, engine and paint), both resumable.
   `python tools/specs.py olx AREA|WORDS|NUMBER` finds ads and photo folders. Breakers' ads with a part number are the
   best: the number goes into `partno` (source `otomoto <ad id>`), the photos are shape reference only and never leave this PC.
   **Drawings**: `python tools/partsouq.py WORDS` searches the genuine catalogue's axonometric drawings (local only, never in git).
   Confirm every model against its drawing: which parts there are, their order, bolt counts, overall shape. No sizes in them.
   The site blocks after about 40 requests: wait a day, then slowly; never work round the block.
4. **Owner's photos and tape**: the position (`where`, `pos_cm`) and anything measured beat every other source.
5. Build the part on its own in `model/lib/<part>.py` (rules in `model/lib/__init__.py`), check and render it with
   `blender -b --factory-startup -P tools/part.py -- NAME` (PNGs in parts-out/NAME/), show it live with `lib.bench('NAME')`.
   Parts can be given to helper agents one each. Then place it in the car from its area script, set `status` to built.
6. `python tools/specs.py check` (also runs on GitHub), `blender ... -P tools/specs.py -- fit` (model against spec
   sizes), `python tools/specs.py todo` (what is missing and where to look), `python tools/specs.py report` (specs/README.md).
Trust order when sources disagree: measured > manual > catalogue > photo > olx > estimate.

## Folders
In git: `model/*.py`, `tools/`, the notes. Everything else stays on the PC only (see `.gitignore`, which is an allow list).

| Folder | What |
|---|---|
| `photos-inbox/` | new photos, unsorted |
| `exterior/` | 413 originals of the outside, 3 GB |
| `battery/`, `engine/` | empty, waiting for photos |
| `model/` | scripts; `xc70_work.blend` is a saved build, `xc70_base.blend` the car before the areas (the tools need it) |
| `model/areas/` | one script per area of the car, `model/anchors.json` lists where everything sits |
| `specs/` | one file per area: where each part sits, sizes, part numbers, sources |
| `olx-parts/` | OLX ad photos by area, `index.md`; others' photos, never in git |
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

    blender -b --factory-startup -P tools/build_check.py                       # clean build, saves both .blend files in model/
    blender -b --factory-startup -Y model/xc70_work.blend -P tools/ov.py -- OUT "XC70,V70"   # side, front, rear renders
    blender -b --factory-startup -Y model/xc70_work.blend -P tools/area.py -- AREA OUT "name:cam>target,lens"   # try one area; clay, zebra, only=
    blender -b --factory-startup -Y model/xc70_work.blend -P tools/anchors.py                                     # re-measure model/anchors.json
    python tools/comp.py OUT                                                   # outlines over the photo views in preview/

Live in the open Blender: put `model/` and `model/_libs` on `sys.path`, `importlib.reload(xc)`, then `xc.build()` or one step from
`xc.STEPS`. To redo a part, delete its objects from the collection "XC70 car" and call its function.

To redo one area live: `importlib.reload(areas); areas.live('rear_end')`.

- `model/xc.py`: the car up to the areas, then `model/areas/` in the order of `AREAS` (`body` last). `kit.py`: helpers and materials. `shape.py`, `parts.py`: outlines still in use.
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

## State (2026-12-29)
879 objects, 1,333,000 triangles. The outliner has one collection per area; the build files objects there. Clean build passes, and redoing one area gives the same car.

| Area | State |
|---|---|
| `front_bumper` | done: struts, intake, fog lamp recesses |
| `wheels` | done: rims, tyres with tread, brake discs |
| `front_suspension` | in the car, **first version, not finished**: 14 parts in `model/lib/front_*.py`, shared positions in `front_points.py`, mirrored to `_r`; mostly estimates. Known faults: ball joint and arm end go through the rim; knuckle touches the brake carrier; hub crosses the disc; strut and spring cut the wheel well liner; bar ends and arm too far off (see To do); no subframe, so arms and bar are bolted to nothing; the plate `underbody` hides most of it |
| `headlamps` | in the car: 5 parts in `model/lib/headlamp_*.py` (glass and clips, bezel with reflectors and bulbs, housing with its mounts, caps, motor and plugs), shared positions in `headlamp_points.py`, mirrored to `_r`. Glass and reflectors from the owner's photos, housing from four ads' photos (0.5 to 1 cm). Reflector xenon, no projector. **Estimates**: the ads show halogen lamps, so the xenon housing is taken to be the same and its control unit is missing; hook and lug at the outer end shortened to clear the wing. To fit it, the inner wing starts 6.5 cm further back and the lock carrier ends beside the lamps: **wrong**, photo 135631 shows it running over them to the inner wings |
| `rear_end` | done: lamps, bumper, tow bar, badges, wiper |
| `body` | done: doors, bonnet, tailgate, glass, mirrors, rails split into named parts |
| `haldex` | first version, **all sizes are estimates**: subframe, final drive, Haldex, pump, filter, propshaft, drive shafts |
| `engine` | first version from 19 phone photos, **no tape in any shot, sizes estimated** from strut towers and known neighbours: strut towers and brace, lock carrier, cover, coolant and steering tanks, ECM box (front right, not the battery), timing belt cover, fuse box, air box, intake ducts; alternator from `model/lib` (Bosch 0 124 525 060, breakers' photos, scaled from the 6PK pulley; turn on the engine estimated) |
| engine parts in `model/lib` | block, lower crankcase, crankshaft, rods, pistons, placed by `ENGINE_AT` in `engine.py` (crank axis under the injectors of cylinder 3); belt drive, gearbox, ECM box, tanks moved to fit. **Position is an estimate.** Known faults: starter pinion meets no ring gear, dipstick floats in front of the block, head 9 cm shorter than the block, ECM box too narrow |
| `engine_head` | first version by Gemini: head, cam cover, intake, 5 injectors, fuel rail and pipes, glow plugs, harness; also estimates |
| `engine_cover`, `engine_extras` | by Gemini: cover with VOLVO lettering; belt, pulleys, heat shields; estimates |
| `cooling` | radiator, A/C condenser, intercooler, fan and shroud, hoses; made by a helper; **all estimates**, none of it visible in the photos |
| `rear_extras` | by Gemini, runs after `body`: exhaust (muffler, tail pipe, tip), third brake light, tailgate glass edge and position fixes; estimates |
| `bonnet` | open at 55 degrees (`OPEN_DEG`, 0 closes it): frame, pad, clips, striker, hinges, gas struts; estimates, frame under the pad invented. Runs after `body`; `areas.live` always rebuilds `body` and then `bonnet` and `rear_extras` |
| `interior` | **out of the build** (not in `AREAS`): two scripted dashboards from ad photos were rejected as bad. Wait for the owner's interior photos, then one smooth surface fitted to them. `model/lib/steering_wheel.py` half done (stopped) |
| battery | not started, need photos |

Issue #16 accepted; PR https://github.com/iprotsiuk/garage/pull/28 merged 2026-12-28 (the car, no jobs). Garage folder: ../garage (fork wkumik/garage).

## To do
- [ ] Battery area, then its guide
- [ ] Front suspension: fix the faults listed under State, then compare every part with its partsouq drawing (none saved yet)
- [ ] Front subframe (`model/lib/front_subframe.py`, not started). Plan solved from ad photos 549773813/04, /10 and 1088011948/01 (camera fit, about 3 px,
      scale from the 23 mm bar; 1041289045 is another type). Half width x, and y from the arm's rear bush bolt, cm: front mount 58.6, -56.4;
      arm front bolts (horizontal, tubes on the rail's outside) 49.8, -25.4 and 48.8, -16.6; arm rear bolt 49.8, 0; bar clamp bolts 39, 14.3 and 22.3;
      rear mount 48.1, 29.2. So in `front_points.py` the arm's bushes belong about 6 to 15 cm further out and the bar about 12 cm further back.
      Heights are not known. Open the liner and `underbody` round the strut, arms and engine when it goes in
- [ ] Headlamps: photo of the back of the owner's lamp and its label (xenon number, control unit); `model/areas/lights.py` (draft, not in `AREAS`) still puts a projector in the dipped beam: change to the reflector
- [ ] Lock carrier: bring back its ends over the lamps to the inner wings (photos 135623, 135631); the lamp housing's top (z 75) is above the carrier (z 69.5), so settle the heights first
- [ ] Engine: engine label for the code; a shot with a tape for scale; cowl seal shows as a bare rod with the bonnet open; closed bonnet frame touches the headlamps at the front corners
- [ ] Correct the Haldex area from underside photos; find out if it is generation 2 or 3 (label on the control unit)
- [x] Rear lamp tabs, tailgate glass edge and position, slot, lamp red, exhaust tip, third brake light (Gemini, 2026-12-28)
- [ ] Rear arch should run down to the bumper's lower edge; kink at the bumper corner; claddings 2 cm apart at the sill
- [ ] Front: grille and plate corners should be round; front plate 0.9 cm too far back; fog lamp glass is plain
- [ ] Wheels: no hub behind the disc; thin bright ring between disc and rim; drive shafts pass through the wheel wells
- [ ] Mesh checks before export: 1 to 3 % of body faces point the wrong way; open edges on tyres and subframe
- [ ] Badge lettering isn't Volvo's own typeface
- [ ] GLB export, data files, README with credit
- [ ] Interior: owner's photos first (wide from each front door, from the back seat, tape across the dash); finish the steering wheel (manual facts and part numbers in `specs/interior.json`)
- [ ] Never run two agents on the same part

## Photos wanted
Overlap the shots, even light, no flash, a ruler or tape in some of them. One wide shot, then closer.
1. **Battery** (first): boot floor open and closed; tray out; battery with cover on and off; both clamps; hold-down and its nuts;
   vent hose at the battery and where it leaves the body; the label.
2. **Engine bay**: from the front, both sides and above; cover on and off; close-ups of each corner; the engine label.
3. **Underside**: only on a proper lift or stands. Haldex first: pump, filter cover, control unit label, plugs, propshaft flange.
   Then front to back: angle gear, propshaft, rear subframe, exhaust.
4. **Interior**: dashboard, seats, doors, boot.

## Best photos
In `exterior/`: DSC03628 front left wheel; 3632, 3635 tread; 3635, 3638, 3641 front, headlamp, fog lamp, bumper; 3390 front left view;
3572 to 3600 rear, tow bar, wheels; 3698.
In `engine/`: IMG_20261228_135623 whole bay from front left; 135631 front right; 135652, 135654, 135721 head and injectors; 135727 timing belt cover.
