# Part specs

Made by `python tools/specs.py report`. Sources: measured > manual > catalogue > photo > olx > estimate.

## battery

Battery sits under the cargo floor (manual p168 item 11, p176). Two versions: cover over the whole battery, or cover on the positive terminal only. Which one this car has: from the battery photos.

| Part | Part numbers | Where | Sizes (cm) | Facts | Status |
|---|---|---|---|---|---|
| battery | 0 092 S5A 080 (aftermarket, Bosch, AGM 70 Ah 760 A, 278x175x190, positive right); 0 092 S50 080 (aftermarket, Bosch, 77 Ah 780 A, positive right); 0 092 S40 080 (aftermarket, Bosch, 74 Ah 680 A, positive right); 0 092 S40 130 (aftermarket, Bosch, 95 Ah 800 A, 353x175x190 (larger case; 800 A matches the manual's diesel with parking heater)); 0 092 S5A 130 (aftermarket, Bosch, AGM 95 Ah 850 A, 353x175x190) | under the cargo floor hatch, held by a lock brace screwed over it and a lower console | length 27.8 (catalogue); width 17.5 (catalogue); height 19.0 (catalogue) | cold cranking / reserve: 520 A/100 min, 600 A/120 min or 800 A/170 min; 800 A for diesel with parking heater (manual owners-manual-my06-web.pdf p244); removal order: ignition off, key out, wait 5 min; brace off, negative off first, lower console off, positive off (manual owners-manual-my06-web.pdf p176) | todo |
| battery_clamps |  | on the battery posts; positive under a red plastic cover |  | positive cover: plastic cover over the positive terminal, bent aside to disconnect (manual owners-manual-my06-web.pdf p176); clamp torque: 2.5 Nm (petrol XC70, same body) (manual lemon-petrol-reference battery pages) | todo |
| battery_lock_brace |  | across the top of the battery, screwed down |  | hold-down screw torque: 25 Nm (petrol XC70, same body) (manual lemon-petrol-reference battery pages) | todo |
| battery_lower_console |  | holds the battery at its base, screwed to the floor |  |  | todo |
| battery_vent_hose |  | from the battery to an outlet in the body |  | fitting: must be connected at the battery and at the body outlet (manual owners-manual-my06-web.pdf p176) | todo |
| fuse_box_cargo |  | cargo area |  | contents: reversing lamp 10 A, position/fog/plate/brake LEDs 20 A, tow bar 15 A among others (manual owners-manual-my06-web.pdf p190) | todo |

## engine

Engine block and the parts bolted to it (D5244T). Shapes from breakers' ad photos, positions still to come from the owner's photos.

| Part | Part numbers | Where | Sizes (cm) | Facts | Status |
|---|---|---|---|---|---|
| fuel_pump_hp | 0445010111 (aftermarket, Bosch, CP3, D5 2.4); 30756125 (OE, Volvo) | high-pressure diesel pump, driven by the timing belt at the engine's right end (estimate until a photo) |  |  | todo |
| starter_motor | 0001109264 (aftermarket, Bosch, D5 2.4 2001-2010); 30724473 (OE, Volvo) | on the gearbox bell housing, below the intake side (estimate until a photo) |  |  | built |
| engine_block | 5900813 (OE, Volvo, complete engine D5244T) | engine across the car, crankshaft along x, gearbox end at +x (car's left), intake side forward; not yet placed in the car (old placeholder still there) | length 56.8 (estimate); deck height above crank 24.2 (photo); width at gearbox flange 41.0 (estimate) | cylinders, bore, stroke: 5, 81 mm, 93.2 mm (manual owners-manual-my06-web.pdf p235); crankcase: open under the bores between six main bulkheads, saddles for the 65 mm mains with shells, bores run on through the bulkheads to clear the skirts at bottom dead centre; checked with crank_drive turned through a full turn, no clashes (photo olx 1102765611, 1102766443 (bare blocks with crank)) | built |
| crankshaft | 9465781 (OE, Volvo, D5244T, T2, T3, T4, T5, T8); 8631505 (OE, Volvo, D5244T) | in engine_block, on its crank axis (model/lib/crank_drive.py, same origin as the block); shown with cylinder 1 at top dead centre | main journal diameter 6.5 (catalogue); crank pin diameter 5.0 (catalogue); rear seal diameter on the flange 9.8 (catalogue); stroke 9.32 (manual); connecting rod centres 14.7 (photo); gudgeon pin centre to crown 4.8 (photo); piston length 7.8 (photo); gudgeon pin outside diameter 2.9 (photo); rod cap bolt spacing 6.0 (photo); main journal length 2.4 (estimate); crank pin length 2.6 (estimate); web thickness 2.0 (estimate); counterweight radius 6.6 (estimate) | crank: 6 mains, 5 throws 72 degrees apart, counterweights on all 10 webs, splined and threaded nose, flange with 8 bolt holes and a dowel (photo olx 1088634581, 1088042840, 822194302, 875941465); connecting rods: I-beam, cap fractured across the big end centre, 2 bolts with 12 point heads (photo olx 925315926/01, 920748668/01); pistons: re-entrant bowl with centre pip, 4 shallow valve pockets, 3 rings, windows in the skirt over the pin bosses, pin held by 2 clips; piston casting mark 81L118 (photo olx 925315926/02, 920748668/04-05, 1106040610); firing order: 1-2-4-5-3 (estimate Volvo five cylinder (model/lib/engine_block.py)) | built |
| lower_crankcase | 30777886 (OE, Volvo, listed for D5244T4/T5; same casting on D5244T is an estimate) | under engine_block, joint at 2.5 cm below the crank axis (model/lib/lower_crankcase.py) | height 6.5 (estimate); main bearing saddle radius 3.4 (catalogue) | shape: ladder frame: 5 open bays, 6 webs with 2 main bolts and an oil slot each, bolted rim, triangular ribs inside the long walls (photo olx 1121006345/01-07); bolt counts: 22 rim bolts and 12 main bolts (estimate rim bolts follow the block's lip bosses; 2 main bolts per web seen in olx 1121006345/02) | built |

## engine_bay

Layout list from the manual (p168): same positions for every engine. Sides from the owner's photos (engine/).

| Part | Part numbers | Where | Sizes (cm) | Facts | Status |
|---|---|---|---|---|---|
| coolant_expansion_tank |  | front right corner by the strut tower (photos) |  | listed in engine bay overview: item 1 (manual owners-manual-my06-web.pdf p168) | built |
| power_steering_reservoir |  | by the coolant tank (photos) |  | listed in engine bay overview: item 2 (manual owners-manual-my06-web.pdf p168) | built |
| washer_filler |  | front corner, filler neck only visible |  | listed in engine bay overview: item 3 (manual owners-manual-my06-web.pdf p168) | built |
| radiator |  | front, behind the bumper and condenser |  | listed in engine bay overview: item 5 (manual owners-manual-my06-web.pdf p168) | built |
| cooling_fan |  | behind the radiator |  | listed in engine bay overview: item 6 (manual owners-manual-my06-web.pdf p168) | built |
| oil_filler |  | on the cam cover |  | listed in engine bay overview: item 7 (manual owners-manual-my06-web.pdf p168) | built |
| fuse_box_engine |  | engine bay, relay/fuse box (photos) |  | listed in engine bay overview: item 9 (manual owners-manual-my06-web.pdf p168) | built |
| air_filter_box |  | engine bay, beside the engine (photos) |  | listed in engine bay overview: item 10 (manual owners-manual-my06-web.pdf p168) | built |
| ecm_box |  | front right (photos); not the battery |  | listed in engine bay overview: item - (manual owners-manual-my06-web.pdf p168) | built |

## engine_cover

Sculpted plastic engine cover (D5244T Euro 3): model/areas/engine_cover.py. Photos engine/IMG_20261228_135623..135637 (no tape, sizes estimated).

| Part | Part numbers | Where | Sizes (cm) | Facts | Status |
|---|---|---|---|---|---|
| engine_cover |  | snapped over engine_head on 3 ball studs, spanning right timing_belt_cover to left intake elbow | width 54.9 (estimate); depth 33.0 (estimate); height 10.9 (estimate) | moulded text: VOLVO / COMMON RAIL DIESEL (no D5 badge on this 2004 Euro 3 cover) (photo IMG_20261228_135625814_HDR.jpg); mounting: 3 rubber grommets on head ball studs (engine_cover_grommet_1..3) (photo IMG_20261228_135721721.jpg) | built |
| engine_cover_grommet |  | underside of engine_cover, snapping onto cover_mount_stud_1..3 | outer diameter 3.3 (estimate) | count: 3 (photo IMG_20261228_135657440.jpg) | built |

## engine_extras

Accessory belt, pulleys and heat shields: model/areas/engine_extras.py. Photos engine/IMG_20261228_135631, 135633, 135652, 135654, 135721, 135727 (no tape, sizes estimated).

| Part | Part numbers | Where | Sizes (cm) | Facts | Status |
|---|---|---|---|---|---|
| power_steering_pump | 30741122 (OE, Volvo, P2 2.4D / D5); 7613955147 (aftermarket, ZF, P2 2.4D / D5) | front-right top of engine block, right behind power_steering_pulley | length 10.0 (estimate) | suction hose part number: VOLVO 30645081 Denmark (printed on hose over PS pump) (photo IMG_20261228_135727662.jpg) | built |
| power_steering_pulley | 9485757 (OE, Volvo, P2 2.4D / D5) | right face of power_steering_pump (x -36.7..-34.2, groove centre x -35.4), largest visible spoked black 6PK pulley | diameter 13.6 (estimate) |  | built |
| accessory_belt |  | right end of engine (x -35.4), wrapping crank, PS pump, idler, alternator and A/C compressor pulleys | width 2.1 (estimate) | ribs: 6-rib serpentine (6PK) (photo IMG_20261228_135727662.jpg) | built |
| accessory_belt_idler_pulley |  | between power_steering_pulley and A/C compressor pulley, smooth steel face | diameter 5.5 (estimate) |  | built |
| ac_compressor_pulley |  | lower-front right face of engine below alternator | pulley diameter 10.0 (estimate) |  | built |
| crankshaft_pulley |  | lower-rear right end of engine crankshaft | diameter 12.6 (estimate) |  | built |
| turbo_heat_shield |  | curved dimpled aluminium shield behind rear of cylinder_head over exhaust manifold / turbo | width 39.5 (estimate) |  | built |
| bulkhead_heat_shield |  | foil-faced thermal mat on scuttle_wall directly behind engine under strut_brace | width 42.0 (estimate) |  | built |
| brake_fluid_reservoir | 30714320 (OE, Volvo, P2 V70 / XC70 / S60 / S80 (servo + master cylinder + reservoir assembly)); 03.7859-6001.4 (aftermarket, ATE, P2 V70 / XC70 / S60 / S80) | left side behind strut_brace and fuse_box, inboard of left strut_tower, mounted on master cylinder at scuttle_wall | tank width 11.2 (estimate); tank depth 7.2 (estimate); total height with boss 14.3 (estimate); cap diameter 5.2 (estimate) | listed in engine bay overview: item 8a: Clutch/brake fluid reservoir (left-hand drive car) (manual owners-manual-my06-web.pdf p168); shared reservoir and fluid spec: common brake/clutch reservoir, 0.6 litres DOT 4+ (manual owners-manual-my06-web.pdf p173, p239); cap label: black fluted cap with yellow-green/olive DOT 4+ top ring (USE ONLY DOT 4+ FLUID FROM A SEALED CONTAINER) (photo IMG_20261228_135712754_HDR.jpg) | built |
| power_steering_suction_hose | 30645081 (OE, Volvo, 2.4 D5 D5244T, printed VOLVO 30645081 Denmark) | exits front face of power_steering_reservoir (-Y), passes between ecm_box and timing_belt_cover, through C-clip on power_steering_pump_bracket above power_steering_pump_pulley, and J-sweeps onto power_steering_pump suction stub | hose OD 2.2 (estimate) | hose markings: VOLVO 30645081 Denmark (photo IMG_20261228_135727662.jpg) | built |
| engine_lifting_eye_front |  | front-right corner of engine block behind power_steering_pump_bracket beside timing_belt_cover, cast aluminium lug with circular lifting hole | lug height 6.0 (estimate) |  | built |
| power_steering_pressure_pipe |  | steel high-pressure line from front-inboard union on power_steering_pump, sweeping +X in front of oil_filter_housing_cap with rubber damper bracket and down toward steering rack | pipe OD 1.0 (estimate) | mountings: hex union nut at pump, rubber-cushioned support clip in front of oil filter, crimped hose section (photo IMG_20261228_135727662.jpg) | built |
| alternator | 0124525060 (aftermarket, Bosch, P2 2.4 D5); 30658085 (OE, Volvo, P2 2.4 D5); 30667787 (OE, Volvo, P2 2.4 D5, same Bosch number) | front right of the engine, pulley in the accessory belt plane; turn about the shaft and bracket side are estimates | length 16.6 (estimate); housing diameter 11.6 (estimate) | max current: 140 A (manual owners-manual-my06-web.pdf p244) | built |

## engine_head

Engine under the cover (D5244T 2.4 D5 163 hp Euro 3): model/areas/engine_head.py. Positions and sizes from owner's photos engine/IMG_20261228_135652..135727 against engine.py neighbours (no tape in shots, so sizes are estimates).

| Part | Part numbers | Where | Sizes (cm) | Facts | Status |
|---|---|---|---|---|---|
| cylinder_head | 08692974002 (OE, Volvo, 2.4 D5 163 hp Euro 3) | on top of engine_block, transverse between timing_belt_cover (-x) and gearbox (+x) | width 43.6 (estimate); depth 26.9 (estimate); height 6.2 (estimate) | cylinders: 5 inline transverse, 2401 cc (manual owners-manual-my06-web.pdf p235) | built |
| cam_cover_intake_manifold |  | integrated cast aluminium cam cover and intake plenum on top of cylinder_head with VOLVO cast on middle-left deck | width 44.0 (estimate); depth 23.7 (estimate) | bolt count: 7 front flange bolts and 6 rear bolts (estimate from photos 135654, 135721) (photo IMG_20261228_135654760_HDR.jpg) | built |
| oil_filler_neck |  | cast at right end (-x) of cam_cover next to timing_belt_cover, rising to oil_filler_cap | height 4.7 (estimate) | oil capacity: about 6.2 L incl. filter (check 2004 D5244T manual; MY06 D5244T4 lists 6.2 L) (manual owners-manual-my06-web.pdf p238) | built |
| fuel_injector | 0445110078 (aftermarket, Bosch, 2.4 D5 163 hp Euro 3 (most common)); 0445110251 (aftermarket, Bosch, 2.4 D5 Euro 3/4 variant; confirm on injector top cap) | 5 common-rail injectors along rear trough of cam_cover (y -2.6, tilted 22 deg rearward), with clamps and leak-off hose | overall height 18.5 (estimate) | count: 5 (one per cylinder, each with forked clamp and Torx bolt) (photo IMG_20261228_135654760_HDR.jpg); cylinder pitch: 8.6 cm in model (trimmed ~5% from 9.1 cm published whiteblock pitch to fit engine_block) (estimate from photo IMG_20261228_135654760_HDR.jpg) | built |
| fuel_rail |  | forged common rail along front face of cylinder_head (y -22.6, z 71.7), sensor on right end, regulator on left | length 38.4 (estimate) |  | built |
| fuel_pipe |  | 5 bent 6 mm steel high-pressure pipes arching over intake_manifold from fuel_rail back to injector_cyl_1..5 | pipe OD 0.6 (estimate) | count: 5 (photo IMG_20261228_135654760_HDR.jpg) | built |
| glow_plug |  | 5 glow plugs tucked along front face of cylinder_head below fuel_rail, linked by glow_plug_harness | exposed height 3.8 (estimate) | count: 5 (estimate from 5-cylinder D5244T layout) | built |
| intake_charge_elbow |  | curved rubber charge-air elbow from intake_manifold_snout front-left into cast aluminium EGR/mixer pipe | hose OD 5.6 (estimate) |  | built |
| oil_filter_housing_cap |  | front-right of engine block ahead of fuel_rail, black cylindrical cap with hex boss | diameter 7.6 (estimate) |  | built |
| oil_dipstick |  | front of engine ahead of intake_charge_elbow; bright red pull ring peeks under engine_cover front edge | ring width 3.1 (estimate) |  | built |
| engine_torque_mount_upper |  | rear-left corner of cylinder_head/cam_cover behind engine_cover, ribbed cast aluminium arm rising to rubber bushing clamped by dark steel U-saddle under strut_brace | bracket span 13.4 (estimate); bushing eye outer size 5.8 (estimate); cross bolt diameter 1.2 (estimate) | bracket ribs: 4 vertical cast stiffening ribs between head mounting foot and bushing eye (photo IMG_20261228_135657440.jpg); bushing style: updated P2 rounded-square upper torque bushing clamped in U-saddle under strut_brace (photo IMG_20261228_135721721.jpg) | built |
| high_pressure_fuel_pump | 0445010111 (aftermarket, Bosch, 2.4 D5 D5244T CP3S3); 8692521 (OE, Volvo, 2.4 D5 D5244T); 30756125 (OE, Volvo, 2.4 D5 D5244T) | bolted to left (+X) end of cylinder_head between cam_cover and fuse_box, ahead of engine_torque_mount_upper and behind air_intake_hose, with 6 mm steel HP feed pipe to fuel_rail | pump length 11.4 (estimate); pump body height 16.2 (estimate); hp feed pipe OD 0.6 (estimate) | pump architecture: Bosch CP3S3 3-lobe radial-piston high-pressure common-rail pump with triangular 3-bolt alu flange, MPROP metering unit and green 2-pin fuel temp sensor (photo olx 1107148247 01.jpg) | built |
| vacuum_pump | 30731825 (OE, Volvo, 2.4 D5 D5244T) | rear-left (+X, +Y) corner of cylinder_head / engine_block behind fuel_pump_hp and directly under engine_torque_mount_upper, driven off the exhaust camshaft | overall depth 7.5 (estimate); overall height 14.4 (estimate); housing width 12.5 (estimate) | manufacturer: Ixetic Germany (cast on 4-rib outer cover plate) (olx oto6151304173 06.jpg); features: cast alu vane-pump drum with 4-rib outer cover, 4 perimeter Torx screws, rubber-capped upper port boss, 2 bolted mounting ears + alignment boss, and tangential stepped brake-booster spigot (olx oto6151304173 01.jpg, 02.jpg, 05.jpg) | built |
| vacuum_pump_hose |  | moulded black rubber brake-booster vacuum hose from vacuum_pump tangential spigot rearward-left under strut_brace with inline black/white one-way check valve to scuttle_wall inboard of brake_fluid_reservoir | hose OD 1.4 (estimate) | check valve: inline cylindrical black/white plastic one-way check valve mid-run (estimate from Volvo P2 brake booster vacuum line layout) | built |

## front_suspension

Front suspension, McPherson, left side (right side mirrored). Positions are estimates fitted to the measured wheel centre, the wheels area and the engine area strut tower; shapes from breakers' ad photos.

| Part | Part numbers | Where | Sizes (cm) | Facts | Status |
|---|---|---|---|---|---|
| knuckle |  | steering knuckle (hub carrier), cast aluminium, inboard of the brake disc; strut tube clamped in its top, ball joint in its bottom boss, steering arm to the rear | outer face x 78.55 (estimate); hub bore diameter 8.6 (estimate); height 28.5 (estimate); strut clamp length 7.0 (estimate); caliper bolt radius from the wheel centre 12.0 (estimate) | material: cast aluminium (olx 1030696624); bolts: 4 hub unit bolts, 2 caliper carrier bolts, 1 strut pinch bolt with nut (olx 1030696624/02, 900700502/06); steering arm: to the rear, tapered eye for the track rod end, stud from below (olx 1030696624/05) | built |
| hub |  | hub bearing unit bolted to the knuckle's outer face with 4 bolts from the inside, hub under the brake disc hat | wheel bolt circle 10.8 (estimate); hub flange diameter 13.2 (estimate); bearing flange square 13.6 (estimate); spigot diameter 6.24 (estimate) | wheel bolts: 5 threaded holes in the hub (bolts, not studs) (olx 1086374465/02); hub unit bolts: 4, heads on the knuckle inner face (olx 1030696624/02) | built |
| abs_sensor |  | in a hole on the knuckle's inner face above and behind the hub bore, one bolt | body diameter 1.8 (estimate) | bolts: 1 (olx 1030696624/05) | built |
| strut | 30645640 (OE, Volvo, label on an XC70 I strut); JGM877T (aftermarket, TRW); 357520070000 (aftermarket, Magneti Marelli); C2503S (aftermarket, Monroe); 526 623 0003 (aftermarket, Meyle); 2000275 (aftermarket, Kamoka); 807 238 (aftermarket, Hart) | McPherson damper, tube clamped in the knuckle, rod up to the top mount under the strut tower; leans inboard about 16 deg and back about 8 deg | tube diameter 5.2 (catalogue); rod diameter 2.2 (catalogue); length extended 52.9 (catalogue); length extended 55.9 (catalogue); length compressed 35.5 (catalogue); length compressed 38.3 (catalogue); tube length 31.0 (estimate) | type: twin tube gas, top stem, lower end held in the knuckle clamp (catalogue motostacja ktypenr 16845 TRW JGM877T, Magneti Marelli 357520070000); label: VOLVO 30645640A, SACHS, blue band (olx 983769232/03); link bracket: on the tube under the lower spring seat (olx 983769232/04) | built |
| spring | 30639173 (OE, Volvo); R10902 (aftermarket, Eibach); RC3463 (aftermarket, KYB); 450 085 (aftermarket, Hart) | coil spring on the strut between the lower seat and the top mount, off-centre inboard | wire diameter 1.32 (catalogue); wire diameter 1.35 (catalogue); outside diameter 16.5 (catalogue); free length 50.2 (catalogue); free length 47.5 (catalogue); installed length 21.5 (estimate) | coils: 6 (catalogue motostacja ktypenr 16845 Eibach R10902); mounting: off-centre on the strut (manual xc70-brochure-my06.pdf p38) | built |
| strut_mount | 30714968 (OE, Volvo); 8634457 (OE, Volvo); 814 0001 10 (aftermarket, FAG); 80001613 (aftermarket, Corteco); 55 91 8481 (aftermarket, SWAG) | under the strut tower top, three studs up through the tower into the engine area's nuts | flange diameter 14.6 (estimate); stud circle radius 5.6 (estimate) | bearing: ball bearing in the mount (catalogue motostacja ktypenr 16845 FAG 814 0001 10); studs: 3 (estimate engine area: three tower nuts) | built |
| strut_boot | 30647076 (OE, Volvo); 181759 (aftermarket, Febi); 8672087 (OE, Volvo, bump stop); 22641 (aftermarket, Febi, bump stop) | bellows over the piston rod inside the spring, bump stop on the rod | boot diameter 7.2 (estimate); bump stop length 4.9 (estimate) |  | built |
| lower_arm | 30635231 (OE, Volvo, left); 8649545 (OE, Volvo, left); 30635232 (OE, Volvo, right); 8649546 (OE, Volvo, right); JTC2251 (aftermarket, TRW, left); JTC2299 (aftermarket, TRW, right); ZWD-VV-018 (aftermarket, NTY); 32511 (aftermarket, Febi); M-S2151 (aftermarket, Mertz); 30635229 (OE, Volvo, left, in the ad title) | cast aluminium L-arm: ball joint at the knuckle, front bush in line with it on the subframe, rear bush behind | ball joint to front bush 37.0 (estimate); rear bush behind the front bush 26.5 (estimate) | material: aluminium (catalogue motostacja ktypenr 16845 TRW JTC2251); bushes: 2 (catalogue motostacja ktypenr 16845 TRW JTC2251); weight: 2.87 kg (catalogue motostacja ktypenr 16845 Febi 32511) | built |
| arm_bushes | 30645252 (OE, Volvo); 3546238 (OE, Volvo); 31387 (aftermarket, Febi); JSB100 (aftermarket, TRW) | front bush axis fore-aft with a blade pin bolted (2 bolts) to the subframe; rear bush upright, one bolt up into the subframe | bore 1.6 (catalogue); rear housing diameter 8.0 (estimate) | bolts: front bush 2, rear bush 1 (olx 1002189252/01) | built |
| ball_joint | 31007 01 (aftermarket, Lemfoerder) | housing in the knuckle's bottom boss, stud down through the arm's tapered eye, nut underneath | housing diameter 5.0 (estimate); stud thread 1.2 (estimate) | nut: 1, under the arm (olx 1002189252/01) | built |
| antiroll_bar | 31262887 (OE, Volvo, label on a V70 bar) | one piece across the car on top of the subframe's rear crossmember, ends cranked forward to the drop links | bar diameter 2.3 (manual); bar diameter 2.3 (olx); end to end 127.2 (estimate); clamp spacing 74.0 (estimate) | rear bar: 19 mm (manual xc70-brochure-my06.pdf p38); tag: 3450403 (olx 1114493655/06); label: P31262887 (olx 951279648/07) | built |
| antiroll_clamp |  | rubber bush and steel clamp on top of the subframe's rear crossmember, one bolt each side of the bar | bush bore 2.3 (manual); flange length 12.0 (estimate); bush width 4.0 (estimate) | bolts: 2 per clamp (olx 1114493655/01) | built |
| antiroll_link |  | upright from the bar end to the bracket on the strut tube under the lower spring seat | ball centre to ball centre 23.3 (estimate); rod diameter 1.1 (estimate) | nuts: 2 (olx 1114493655/01) | built |
| tie_rod_end |  | outer track rod end: ball under the knuckle's steering arm eye, stud up with a nut on top, body inboard to the inner rod with a lock nut | ball centre to lock nut 18.5 (estimate); ball housing diameter 3.4 (estimate) | nut: 1 on the stud, 1 lock nut on the inner rod (olx 1114493895/02) | built |

## interior

Cabin. Shapes from breakers' ad photos until the owner's interior photos come.

| Part | Part numbers | Where | Sizes (cm) | Facts | Status |
|---|---|---|---|---|---|
| dashboard |  | across the cabin under the windscreen, cluster in front of the driver (left) | width 146 (estimate) |  | built |
| steering_wheel | 30698664 (OE, Volvo, facelift wheel); 30741504 (OE, Volvo, 2006 XC70, grey, sold without airbag) | on the steering column in front of the driver (left), in front of the instrument cluster |  | airbag fixing: spring clips, no screws; released through two holes in the rear of the wheel, reached by turning the wheel a quarter turn each way (manual lemon-manuals 2004 XC70, steering wheel and driver airbag removal (2001-2004)); airbag connectors: 2 (the manual says there may be more or fewer) (manual lemon-manuals 2004 XC70, steering wheel and driver airbag removal (2001-2004)); wheel fixing: one screw into the column; fit a new one; contact reel locked with a screw before the wheel comes off (manual lemon-manuals 2004 XC70, steering wheel and driver airbag removal (2001-2004)); before work: ignition off, battery negative off; never put a meter on a disconnected airbag (manual lemon-manuals 2004 XC70, steering wheel and driver airbag removal (2001-2004)) | todo |

## lights

Bulb types from the manual table (p245). The owner says the headlamps are HID with a lens; the MY06 manual lists D2R (reflector xenon). Check the bulb on the car.

| Part | Part numbers | Where | Sizes (cm) | Facts | Status |
|---|---|---|---|---|---|
| headlamp_xenon |  | headlamp |  | bulb: 35 W D2R (MY06 table); owner: HID projector (manual owners-manual-my06-web.pdf p245); optics: reflector, no projector lens visible; agrees with D2R (photo DSC03641) | todo |
| headlamp_halogen_low |  | headlamp, halogen cars |  | bulb: 55 W H7 (manual owners-manual-my06-web.pdf p245) | todo |
| headlamp_main_beam |  | headlamp |  | bulb: 65 W H9 (manual owners-manual-my06-web.pdf p245) | todo |
| front_fog |  | bumper |  | bulb: 55 W H1 (manual owners-manual-my06-web.pdf p245) | todo |
| position_front |  | headlamp |  | bulb: 5 W W2.1x9.5d (W5W) (manual owners-manual-my06-web.pdf p245) | todo |
| indicator_front_rear |  | headlamp, tail lamp |  | bulb: 21 W BAU15s (PY21W) (manual owners-manual-my06-web.pdf p245) | todo |
| indicator_side |  | mirror/wing |  | bulb: 5 W W2.1x9.5d (manual owners-manual-my06-web.pdf p245) | todo |
| brake_reverse |  | tail lamp |  | bulb: 21 W BA15s (P21W) (manual owners-manual-my06-web.pdf p245) | todo |
| rear_fog |  | tail lamp |  | bulb: 4 W BAZ15d as printed (manual owners-manual-my06-web.pdf p245) | todo |
| position_rear |  | tail lamp |  | bulb: 5 W BA15s (manual owners-manual-my06-web.pdf p245) | todo |
| plate_lamp |  | tailgate |  | bulb: 5 W SV8.5 (manual owners-manual-my06-web.pdf p245) | todo |
| headlamp_lens |  | glass of the headlamp, ribbed in front of the indicator, held by three spring clips | length across the car 45.9 (estimate) | clips: 3: top, bottom, outer end (olx 921201439/04) | built |
| headlamp_inner |  | bezel, reflectors and bulbs behind the glass | main beam opening diameter 7.3 (photo); dipped beam opening width 16.0 (photo) | dipped beam: faceted reflector with a xenon burner in a metal shield, no projector lens (photo DSC03641, DSC03635) | built |
| headlamp_housing | 8693547 (OE, Volvo, left; which bulb type not proven); 8693568 (OE, Volvo, right; which bulb type not proven); 8620686 (OE, Volvo, left, older, halogen); 8620687 (OE, Volvo, right, older, halogen) | black plastic shell behind the glass, with the mounting points | wall thickness 0.25 (estimate) | mounting: 2 clip nuts on top, 1 underneath, 2 hanging ears, 1 ear at the inner end (olx 1109606716/04, 921201439/03, 921201439/04, otomoto 6147380389/05 (positions solved from the four together, 0.5 to 1 cm)); variant: ads show halogen lamps; the owner's xenon shell is taken to be the same (estimate); hook and lug at the outer end: shortened about 1.5 cm to clear the wing (estimate) | built |
| headlamp_covers |  | round caps on the back, over the dipped (outer) and main beam (inner) bulbs | diameter 10.0 (olx) |  | built |
| headlamp_extras |  | on the back: levelling motor between the caps, indicator bulb holder with lead and plug, two adjusters | levelling motor height 6.1 (estimate) | xenon control unit: not modelled: no photo of one (estimate) | built |

## rear

Rear end and rear extras: model/areas/rear_end.py and model/areas/rear_extras.py. Exterior shapes from owner's photos (exterior/DSC03439..3464, 3572..3600) and photo scan; exhaust and CHMSL interior housing estimated.

| Part | Part numbers | Where | Sizes (cm) | Facts | Status |
|---|---|---|---|---|---|
| rear_bumper | 30744648 (OE, Volvo, rear bumper slide mounting clips) | rear lower body, dark unpainted XC70 cladding with central cover panel and 4 parking sensors | width 178.5 (photo); cover width 88.9 (photo) | parking sensors: 4 total: outer x +-69.8 cm, inner x +-22.1 cm, z 49.1 cm (photo DSC03572.JPG) | built |
| towing_eye_cover |  | rear bumper right side (x -54.3 to -62.1, top z 46.5) | width 7.9 (photo) |  | built |
| tail_lamp_assembly |  | left and right rear D-pillars (mirrored _r), split into upper and lower lamp units | total height 69.5 (photo) | lamp layout: indicator, brake, position/parking, rear fog (left only), reversing lamp (manual owners-manual-my06-web.pdf p182) | built |
| tow_bar |  | under centre of rear bumper, ball at (1.7, 402.1, 39.3), 13-pin socket to right of neck | ball diameter 5.0 (manual) | fuse: 15 A in cargo fuse box (manual owners-manual-my06-web.pdf p190) | built |
| rear_wiper |  | base centre of tailgate glass, resting to right (tip x -44, z 102.5) | blade length 39.5 (photo) |  | built |
| boot_handle | 30699743 (OE, Volvo, tailgate handle strip / microswitch); 31253018 (OE, Volvo, superseded OE number) | under upper lip of tailgate number-plate recess, flanked by two plate lamps | width 19.0 (estimate) |  | built |
| third_brake_light |  | inside top-centre arch of tailgate_glass (z 140.8..142.8), frosted clear LED strip in black interior housing | lens width 33.0 (photo); lens height 2.0 (photo) | type: high-level LED brake light, 20 A fuse in cargo box (manual owners-manual-my06-web.pdf p177, p190) | built |
| exhaust_muffler_rear |  | horizontal oval silencer tucked behind left rear axle/wheel well (x 45..65, y 314..348, z 31..41) | body height 11.1 (estimate) |  | built |
| exhaust_tip |  | car's left (+x 58.0), down-turned ~34 deg slash-cut diesel tailpipe tucked under outer-left rear bumper roll | outer diameter 6.4 (estimate) | diesel style: single down-turned soot-lined steel tip on car's left (photo DSC03572.JPG) | built |

## wheels

Published sizes in measurements.txt.

| Part | Part numbers | Where | Sizes (cm) | Facts | Status |
|---|---|---|---|---|---|
| brake_disc_front |  | front hubs | diameter 30.5 (manual) |  | built |
| brake_disc_rear |  | rear hubs | diameter 28.8 (manual) |  | built |
| wheel_bolt |  | 5 per wheel |  | torque: 140 Nm (manual owners-manual-my06-web.pdf p156); count: 5 per wheel (catalogue: 5 holes) (catalogue motostacja brake discs, ktypenr 16845) | todo |
| tyre |  | 4 corners | diameter 66 (photo) | make: Yokohama Geolandar A/T G015 (photo DSC03632) | built |
