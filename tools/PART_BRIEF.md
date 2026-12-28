# Brief for a part agent

You build ONE part of a 2004 Volvo XC70 D5 (engine D5244T, 163 bhp) by Python script, from photos of that real part.
Project: `C:\Users\wkumi\Documents\03_-Claude sandbox\xc70-scan`. Shell: Git Bash on Windows.

## Model only what the photos show
- Your photos are a breaker's ad: the real part on a plain background, from several sides. Look at every photo
  (Read tool) before writing code, then pick the ones that show each side.
- Build what you can see. Hidden or unclear areas stay plain; never invent detail. List them under LEFT OUT.
- Scale: the photos have no ruler. Get sizes from what has a known size: bolt heads (M6 = 10 mm hex, M8 = 13 mm,
  M10 = 16 mm; Torx T30 head about 9 mm), electrical connectors, pipe unions (M12 or M14 nuts = 14 or 17 mm
  across flats), shaft and pulley sizes you are given. Then measure everything else in pixels against those. Every size
  that is not given below is an ESTIMATE: say what it was scaled from.

## Files
- Write only `model/lib/<NAME>.py` and renders in `parts-out/<NAME>/`. Don't edit any other file, specs, git, or the open
  Blender (no MCP Blender tools). No internet.
- Read first: `model/lib/__init__.py` (rules), `tools/part.py` (check and render), shape helpers in `model/areas/haldex.py`
  (prism, rev, cyl, ring, sweep, spline, rr, hexbolt, put, X, Y, Z), `model/kit.py` (materials; add your own with
  `kit.MAT.setdefault('name',((r,g,b),metallic,roughness,alpha))`). Docstring style: `model/areas/bonnet.py`
  (SOURCES with photo file names, SEEN IN THE PHOTOS, ESTIMATES, LEFT OUT).
- Module: NAME, SPEC (given), ORIGIN (words), build() returning the objects. Units cm, axes x = car's left, y = rear,
  z = up. Origin at the part's mounting face or shaft centre, as given.
- Separate objects for parts that come off or turn (pulley, sensor, connector-carrying valve), named NAME_<bit>.
  Nothing floats. Bolt counts as in the photos.

## Loop (at least 3 rounds; good edges and details matter most)
1. `"C:/Program Files/Blender Foundation/Blender 5.2/blender.exe" -b --factory-startup -P tools/part.py -- NAME`
   prints sizes, open edges, inside-out objects; writes front, side, top, three_quarter, back_low PNGs.
2. Read your renders next to the photos showing the same side. Fix shape, proportions, edges, details. Repeat.
   Run once with `clay` after the name to check the surface.
3. Keep it under about 40,000 triangles.

## Report (short)
Objects with sizes, triangle count, open edges, which photo showed what, the scale references, the estimates,
what was left out, and the path of the three_quarter render.
