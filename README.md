# Volvo XC70 D5 (2004), built by script

A 3D model of a 2004 Volvo XC70 D5 AWD (P2, European, left-hand drive) for repair guides, made in Blender 5.2 entirely from
Python scripts. Every part that comes off or turns is its own named object. Meant for https://github.com/iprotsiuk/garage.

This repo holds the scripts and notes only: no meshes, no .blend files, no photos.

## Build

Needs Blender 5.2, `scipy` and `shapely` in `model/_libs` (`pip install --target model/_libs scipy==1.18.1 shapely==2.2.0`),
and the base mesh below in `base-models/dennis_andersson/source/`.

    blender -b --factory-startup -P tools/build_check.py

It builds the car from nothing and saves `model/xc70_work.blend`.

## How it is organised

- `model/xc.py` builds the car up to the areas, then runs `model/areas/` in the order of `AREAS` in `model/areas/__init__.py`.
- One file per area of the car (`engine.py`, `bonnet.py`, `wheels.py`...). Each has `REPLACES` and `build()`, and lists at the top
  which photos it is based on and which sizes are estimates.
- Coordinates in cm: x to the car's left, y to the rear, z up, zero on the ground under the middle of the front axle.
- In Blender the objects of each area go into their own collection under "XC70 car".

## Contributing

Contributions are 3D only, as scripts: no photos, no meshes, no .blend files. One area, or one fix to an area, per pull request.

- Add or change a file in `model/areas/` and add it to `AREAS`; reuse the helpers in `model/areas/haldex.py` and `model/kit.py`.
- Every part that comes off or turns is its own named object; of a mirrored pair the right one ends in `_r`; bolt counts must be right.
- Parts meet their neighbours at the positions in `model/anchors.json`. If you move a meeting point, change it there and say so.
- Say at the top of the file which sizes are measured and which are estimates.
- Before opening the PR, run the clean build and the rules check, and paste the last lines of both into the PR:

      blender -b --factory-startup -P tools/build_check.py
      blender -b --factory-startup -Y model/xc70_work.blend -P tools/rules.py -- YOUR_AREA

  The rules check fails on misnamed pairs, parts that float, copies (`.001`) and anything below the ground.
- GitHub runs the file checks on every PR (scripts compile, only allowed file types). It can't run Blender: the base mesh isn't in the repo.

## Credits

Body base mesh: "volvo v70" by Dennis Andersson (@bigslavehd), CC-BY,
https://sketchfab.com/3d-models/volvo-v70-6a1aed1ffa8741e292d5b9043fdaaf9c. Not included here; download it from that page.
Volvo is a trademark of Volvo Car Corporation; this project is not connected to it.

## Licence

Scripts: MIT, see `LICENSE`. The body base mesh keeps its own CC-BY licence and credit above.
