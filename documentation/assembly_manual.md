# UGV A and UGV B assembly and commissioning manual

Engineering design edition, updated 1 October 2026. Supplier evidence dates are retained beside sources.

This manual describes the fresh design in this package. UGV A has two independently driven rear wheels and one front caster. UGV B uses the same drive system and two front casters. The intended payload is 10 kg. A payload rating, runtime rating, slope rating and printed-part fit have not been established by physical tests.

Use the current native assembly, part register, purchasing workbook, dimension report and electrical drawings together. A successful CAD check or slicer run does not clear a physical measurement or test requirement. Full printing and powered operation remain subject to the release gates below. Print the fit samples first.

## 1. Operating assumptions and release gates

**DESIGN REVIEW / NOT PRINT READY.** The user requested immediate completion. Native job14 reached3,603 timeline features and561 occurrences, but has two unused703sketch warnings and128 reported intersections:25 unintended clashes and103 classified thread/slot/same-component envelope intersections. Later electrical mounting, collar-fastener and service-lid repairs were prepared but **not executed**. The following assembly steps include intended repairs and are not proof that every detail exists in the exported assemblies. Do not print the full set, order final machining or power the robot from this review package.

Unfinished CAD work includes the713DIN support/relay/converter/IMU retention changes, planned horizontal-timer and raised-clamp layout, removal of interfering mast-collar washers, and sliding137lid retention/access. Resolve the actual clashes, rerun native health/interference checks, export changed meshes and regenerate affected plates before manufacturing release. All26 delivered review meshes now have matching slicer projects with no warnings or deposited-path violations; this does not resolve assembly clashes. Existing images and verified plate estimates are geometry snapshots; some predate those planned repairs. Physical testing remains entirely unperformed.

The user-confirmed targets are 0.5 m/s, two hours, a centered 280×240×150 mm payload and smooth indoor floors. Acceleration 0.3 m/s² and commanded deceleration 0.5 m/s² remain engineering assumptions. Slopes and sharp thresholds are analytical/test cases, not confirmed operating requirements. The component inventory estimates13.2–15.4 kg empty for A and13.5–16.0 kg for B, including Pi/camera mass. With10 kg payload, the corresponding ranges are23.2–25.4 kg and23.5–26.0 kg. These are planning ranges with estimated print, fastener and electronics contributions, not measured masses. The current calculations use30 kg gross as the controlling screen, with22/25 kg comparisons retained. Thirty kilograms is an analytical envelope, not an operating or payload rating. Weigh the completed vehicle before using torque, braking or energy estimates.

The deck is254 mm above the floor. A150 mm payload with mid-height mass center has CG329 mm above ground, but dimensions do not prove its mass distribution. The complete CG is assumed at x−10,y0,z230 mm. For a15 kg empty robot and10 kg payload, this implies an emptyCG near164 mm. Neither mass center has been measured. Higher or offset payloads require a new stability calculation; the engineering report retains the earlier22/25 kg comparisons.

**UGV B initially operates only on smooth, level, planar floors.** With every wheel touching, its support polygon is broad. If one front caster unloads, the worst swivel position reduces the calculated edge margin to 38.62 mm at the revised y±80 mm caster pivots and complete CG x−10, z230 mm. This is 10.76 mm better than the earlier y±110 layout, while full R70 caster sweeps retain 20 mm separation. A 5° slope combined with 0.5 m/s² braking leaves only 6.73 mm in this assumed case. At CG x0, the margin falls to 30.79 mm and the same combined case exceeds it by 1.10 mm. This is why four nominal wheel contacts cannot substitute for compliance and wheel-load tests. UGV A's corresponding combined-case residual is approximately 41.60 mm, but it also requires physical confirmation.

The vehicle has no power-off parking brake. E-stop removal of traction power may cause coasting. Do not use it as an unattended slope-holding system.

| Gate | Evidence required before proceeding |
|---|---|
| Fit-sample printing | Correct P1S material profile, dry filament, healthy exported samples, scale verified |
| Full printed set | Actual motor interfaces, donor caster, bearing/shaft/hub stack, battery/connector envelope and printed fits verified; current CAD and every plate checked |
| Metal machining | Finished interface drawing, dowel-center confirmation, screw depth and coupling concentricity verified; supplier quote and tolerances accepted |
| Battery connection | Wiring independently checked against terminal labels; regulated supply outputs, polarity, fuses and no unintended shorts verified |
| First drive | Regen clamp procured and tested, watchdog demonstrated, no unintended motion after ARM/reset/power restoration, wheel direction and encoder signs correct |
| 10 kg payload operation | Actual mass/CG, restrained load, braking, E-stop, thermal, traction and caster-contact tests passed |

## 2. Part identification and manufacturing separation

Every printed part carries its three-digit ID in modeled text. Match that ID with the STL, print plate and workbook row. Do not sand identification off a structural or mating surface. ABS parts and TPU tires are separately printed and mechanically joined.

| Printed ID | Part | Nominal count A / B | Role |
|---|---|---:|---|
| 101 | ABS drive core | 2 / 2 | Torque web, hub interface, keyed tire barrel and fixed flange |
| 102 | TPU95A HF drive tire | 2 / 2 | Replaceable rolling surface |
| 103 | ABS drive tire retainer | 2 / 2 | Removable axial retention |
| 111 | ABS caster core | 1 / 2 | Bearing seats, fixed retaining lip and keyed barrel |
| 112 | TPU95A HF caster tire | 1 / 2 | Replaceable caster rolling surface |
| 113 | ABS caster retainer | 1 / 2 | Removable tire flange and outer-bearing capture |
| 121 | ABS deck module | 4 / 4 | Removable covers supported by the metal deck |
| 124 | ABS battery cradle half | 2 / 2 | Battery location and strap passages |
| 125 | ABS battery end stop | 2 / 2 | Removable fore/aft retention |
| 131 | ABS Pi carrier | 1 / 1 | Through-bolted Pi 5 mounting |
| 133, 134 | ABS ESP carrier and insulating supports | 1+2 / 1+2 | Board supports with two separate nylon retaining ties |
| 135 | ABS IMU/sensor adapter | 1 / 1 | Aligned sensor mounting |
| 136, 137 | ABS power tray and vented cover | 1+1 / 1+1 | Removable service bay |
| 138 | ABS camera interface plate | 1 / 1 | Adjustable camera attachment |
| 139 | ABS OAK-D Lite VESA back bracket | 1 / 1 | Camera back attachment and optical alignment |
| 141 | TPU bumper half | 4 / 4 | Front and rear corner impact strips |
| 143, 144 | Cable saddle and raised clamp tray | 4+1 / 4+1 | Harness retention and regen-clamp service support |
| 151, 152, 153 | Mast base, UWB bracket and E-stop bezel | 1 each /1 each | Sensor and control mounting |
| 154, 155 | GNSS antenna top plate and receiver carrier | 1 each /1 each | Antenna and receiver retention |
| 161 | ABS caster spacer, 80×80×18 mm | 1 / 2 | Height and caster-plate interface; metal sleeves carry bolt clamp load |

Parts701/702 are outsourced3 mm aluminum plates;703/704/705 are CNC motor brackets, channel hangers and output adapters. Stiffeners709/710 are169×48×16 mm CNC6061 bars, and four712 strips raise the battery. Buy finished metal parts; no home CNC is required. Purchased rails, bearing blocks, shafts, hubs, couplings, caster forks, spacers, fasteners and electronics are listed separately in the workbook. Simplified vendor envelopes are identified in CAD; they are not printable substitutes.

## 3. Tools, materials and fit samples

The user can purchase aluminum parts but cannot machine them on a home CNC. Order every custom metal component as a finished outsourced part, including cut lengths, holes, counterbores, dowel bores, tapped holes, deburring and required tolerances. The quoted unit must include fabrication, not merely raw stock. The workbook uses unquoted fabrication allowances until suppliers review the final drawings. No CNC machine purchase or home machining capability is assumed.

Prepare metric hex keys and wrenches, a calibrated small torque driver, calipers, an appropriate micrometer for the 12 mm shaft, a dial indicator and rigid stand, a flat assembly surface, deburring tools, soft jaws, a bearing press/drift that contacts the correct race, wire stripper, correct terminal crimpers, insulated meter probes, current-limited bench supply and oscilloscope. Use lifting blocks, restraints, a load cell or scale, a temperature logger and measured ballast for commissioning. Shared equipment costs appear separately in the workbook.

Default rigid parts use Bambu ABS. Default tires and bumpers use Bambu TPU95A HF. Follow the actual spool's drying instructions and the supplied material-specific P1S projects. TPU95A HF uses an external spool path and is incompatible with AMS/AMS lite. Feed it through an unobstructed low-drag path. ABS benefits from the enclosed P1S and requires the appropriate bed surface/release treatment and ventilation. Do not substitute an unqualified generic TPU profile or assume all 95A filaments behave alike.

PLA is unsuitable for sustained warm clamping features in this build without separate creep validation. ASA-CF is optional, not selected by default: confirm grade-specific drying, hardened nozzle and hardened extruder requirements before changing materials. Fiber reinforcement does not remove layer-direction or joint-strength concerns.

Print one complete drive-wheel sample set (one each of 101, 102 and 103) and one complete caster-wheel sample set (one each of 111, 112 and 113) before repeating parts for either robot. Use the supplied one-part plates, intended nozzle, material grade and shrinkage settings. Fit the actual purchased HyperHub, 608 bearings, spacers and fasteners. Check the 12-key drive and 8-key caster interfaces, 22.2 mm nominal bearing seats, 14.3 mm hub-pilot recess, nut pockets and axial stacks. No separate coupon files are supplied. Record dimensions after cooling and conditioning. Start with the modeled 0.3 mm radial/side key clearances; do not globally scale an assembly to repair one fit. Change the controlling fit parameter and regenerate affected parts. Print the remaining set only after these sample fits and the delivered-hardware measurements pass.

## 4. Metal frame and deck

1. Lay out the TNUTZ EXM-2020 extrusion family: two 400 mm upper longitudinal rails, two 300 mm upper crossrails, one 360 mm upper center rail, three 340 mm lower crossrails and four 106 mm uprights per robot. Buy these as finished cut, drilled and tapped items. The 400 mm rails require Ø6.6 mm vertical holes at local x10/390, y10; every common 340 mm rail has holes at x10/330, y10. The middle 340 mm rail's two shared-pattern holes remain unused. Specify eight M6×1×25 mm end taps across the four uprights. The published 5.48±0.20 mm stock center bore cannot accept an M5 tap. Inspect square ends, deburring and usable full thread beyond the 15.4 mm nominal screw engagement.
2. Position the three lower crossrails at x−190, 0, +190 mm, spanning y−170..170. There are no lower longitudinal rails: they would collide with the drive hangers. Fit lower plate 701 at z118–121 and uprights at z121–227. Four M6×40 socket screws with 12 mm OD×1.6 mm washers pass upward through the lower rail and plate into the post ends. The 20 mm rail, 3 mm sheet and 1.6 mm washer leave 15.4 mm nominal thread engagement. Use the correct 5 mm hex key; confirm non-bottoming threads, washer seating and actual access.
3. Assemble the upper frame at z227–247 with two longitudinal rails, two crossrails and the center support. Install eight 80/20 14059 gussets: four perimeter inside corners and two at each center-rail T joint. Use sixteen TNUTZ COMBO-020-B M5×8 screw/drop-in-nut sets, two per gusset. The 3 mm gusset leg leaves 5 mm nominal screw entry into the matched TNUTZ slot/nut. The 80/20 bracket drawing defines its geometry; the nuts remain TNUTZ, because 80/20-brand nuts are not an assumed substitute. Confirm grip, slot depth, seating and tool access on delivered hardware.
4. Fit upper plate 702 at z247–250. Four further M6×40/1.6 mm washer sets pass down through the sheet and upper rails into the upright ends. Six M5×10/1 mm washer/T-nut sets attach the upper plate at x−120/0/120, y±160. Six identical M5 sets secure the lower plate at (−190,±120), (0,−25), (0,145), (190,−140) and (190,143) mm. M5 screws leave 6 mm nominal insertion beyond the sheet/washer; verify the slot/nut depth. Install lower fixings before battery and electronics; their head tops at z127 are 1 mm below the raised battery tray. Common cover 121 has Ø12.5 mm corner ports for M6 access, while the other M5 access ports remain Ø11.5 mm. Check frame diagonals, corner heights and planar sheet support before tightening.
5. Add stiffeners 709/710 above the lower plate, spanning x−179..−10 at y±132..180 and z121..137. The 3 mm plate alone is insufficiently stiff in the screening model. Verify bar anchorage, plate contact and the separate reinforced-plate assessment before payload operation.
6. Keep the motor-service reliefs and battery strap passages open. Deburr all holes and edges. Fit grommets wherever wires cross sheet metal. Do not route a strap over a sharp cut edge.
7. Install four 208×178×4 mm cover modules 121 after checking the service bays. Use sixteen DIN7991 M4×16 countersunk screws, sixteen 0.8 mm underside washers and sixteen M4 nylocks with a nominal 5 mm envelope. There are no top washers. The sixteen fastening centers use x±170/±40 and y±140/±40; superseded corner cover holes remain unused. The Ø8.4 mm, 90° countersinks run 2 mm deep to Ø4.4 mm bores. DIN7991 M4 heads are at most Ø8 mm and 2.3 mm high with 2.5 mm hex; do not substitute the larger ISO10642 head standard. Screw length includes the head. Nominal head tops are z253.8, 0.2 mm below the deck, tips z237.8 and nut bottoms z241.2, giving 3.4 mm projection past the nuts. Verify seating, locking engagement and underside tool/cable clearance. Tighten lightly and evenly; no polymer clamp torque has been validated.

Payload load travels from the ABS covers into the upper aluminum plate and rails, then through the metal uprights, lower plate and metal drive/caster supports. Do not suspend the payload from the ABS panel joints. Fit two NRS 1-inch HD 4-ft straps from pair SKU 60027.01.103 across Y, centered at x±75 mm. Thread each through the aligned slots in plate 702 and covers 121 at y−134..−130 and y130..134, then over the centered payload; keep buckles accessible and secure the tails. The nominal 1-inch webbing is 25.4 mm wide, so check the actual slot clearance after printing. The supplier WLL is 500 lb, but the deck, slot edge and printed cover have no equivalent tested rating. Deburr and protect every webbing-contact edge; tension just enough to restrain the payload without crushing it. The broad deck is not permission to place all 10 kg at an edge: a 160 mm payload offset shifts a 22 kg robot's complete CG by 72.7 mm, nearly A's worst static margin.

Stiffeners 709/710 each use four M5×25 through-anchor sets with a head washer, lower washer and locking nut, not T-nuts. The revised Ø9.5×6.2 mm counterbores require DIN433/ISO7092 M5 small-diameter steel head washers: 9 mm maximum OD, 5.3–5.48 mm ID and 0.9–1.1 mm thickness. The lower nut washers remain 10 mm OD. A 5 mm head and 1 mm washer give 0.2 mm nominal clearance below the bar top at z137; the maximum 1.1 mm washer reduces that nominal clearance to 0.1 mm before screw, pocket and surface tolerances. Measure the actual stack and confirm positive clearance to adjacent hardware. Do not substitute a 10 mm top washer in the smaller pocket. The 16 mm bar leaves 9.8 mm beneath the pocket before the 3 mm plate and lower hardware. Hanger top bolts remain M5×30 and must not be confused with these anchor bolts. Anchor centers are x−174/−20 and y±140/168. The rear hole is close to the bar end; local hole bearing, edge tear-out and the recess wall require review and physical testing in addition to the beam screen.

The revised154 mm support-span screen uses a conservative392.4 N one-hanger load for30 kg gross, extending the earlier327 N assumption by30/25. It predicts7.38 MPa maximum bar bending stress,0.0264 mm bar deflection and0.0437 mm conservative bar-plus-local-floor displacement bound. These are analytical subsystem estimates, not FEA or an alignment pass. Motor feet load a different plate region; relative motor-to-wheel-shaft motion remains unresolved against the coupling's 0.08 mm parallel limit. Check alignment under staged load with an indicator. If the measured budget is exceeded, use a direct common metal support or redesign the mounting before operation.

## 5. Drive module assembly

Use the corresponding assembly view to identify left/right placement. The left drive module is rotated as a whole, preserving the matched motor and adapter hole patterns.

### 5.1 Motor bracket and adapter

The AK60 output mounting face is 1.5 mm ahead of the fixed front housing face. In the right module, the output face is at y77 mm and the fixed front face at y75.5 mm. Bracket 703 occupies y75.5–81.5. Its central Ø52 mm clearance must remain clear of the moving output adapter. The old inferred y65 housing datum is invalid.

The housing uses six M3 holes on a Ø68 circle with 6 mm maximum drawing thread depth. A nominal M3×12 screw through the 6 mm bracket and 0.5 mm washer gives 5.5 mm engagement. Verify actual screw length and usable depth before tightening. Do not bottom a screw in the housing. The revised 140 mm foot has anchors at x−190 and x−70. Per motor, two rear M5×16 screws with 2 mm total washer thickness pass through the 6 mm foot and 3 mm plate into matching 2020 T-nuts, leaving 5 mm nominal thread entry; verify nut thickness and slot-bottom clearance. Two front M5×20 through-bolts retain washers and locking nuts. The 6 mm foot, 3 mm lower plate, two 1 mm washers and approximately 5 mm locking nut leave 4 mm thread projection at the front. Confirm actual dimensions and wrench access.

Adapter 705 is one piece of machined metal: Ø32×6 mm flange and Ø12×14 mm stub. Its six output M3 holes lie on Ø20. The current 2.2 mm deep low-head counterbores leave 3.8 mm under-head grip. DIN7984 M3×8 screws therefore provide approximately 4.2 mm motor thread engagement without washers in the pocket. Confirm head Ø5.5×2 mm against the Ø5.8×2.2 counterbore and verify supplier dimensions.

There is no Ø25 pilot projecting beyond the mounting face. Registration uses two proposed Ø3 m6×6 mm pins, 3 mm engagement per side. The vendor STEP's two locating centers are not exactly opposite; their relative coordinates after normalization are (−0.916914, −9.957875) and (+1.251075, +9.921432) mm. Do not drill a symmetric substitute pattern. Confirm delivered centers, depth, pin fit and assembly clearance before machining. Pins must not hydraulically or mechanically bottom in blind holes. Verify adapter stub concentricity and assembled runout with a dial indicator; the 0.08 mm coupling parallel-misalignment allowance is not a manufacturing target.

### 5.2 Independent wheel support

1. Attach the two goBILDA 1622-0032-0012 bearing blocks to opposite walls of one 96 mm 1120 channel. Each uses four M4×12 socket screws, four 1 mm washers and four DIN934 M4 plain nuts, eight sets per module. The 40 mm square housings have holes on a 32 mm square and hex nut pockets. The verified flange/pocket floor is 2.5 mm thick; washer 1 mm + channel wall 2.5 mm + flange 2.5 mm + nut 3.2 mm leaves 2.8 mm nominal thread projection. Confirm the delivered nut flats fit the pockets and the driver reaches each screw. Use removable medium-strength threadlocker on these metal threads, keeping it off plastic and bearing seals. The selected bearings are 12×32×10 mm.
2. Install the two machined hangers 704 around the channel. Each has a 48.4 mm wide, 18 mm deep slot, an M4 cross-bolt and an M5 top fixing. Use nominal M4×65 cross-bolts with two washers and locking nuts. The revised M5×30 top screws pass through the 16 mm stiffener bar, 3 mm plate and 1 mm washer, leaving 10 mm engagement in the hanger. The earlier M5×14 is too short for this revision. Verify 10 mm usable thread and 12 mm drill depth. Fit one12×48 mm aluminum shim pad at each hanger roof (four total), nominal2 mm thick but selected from the actual measured crown-to-roof gap. The compressed metal shim transfers vertical load; the cross-bolt retains the channel. Small removableRTV dabs only hold the shim during assembly and carry no credited load. Check full seating, free shaft rotation and alignment; an oversized shim can distort the assembly. The channel opens upward: the shim bridges its two2.5 mm wall edges. At the conservative392.4 N one-hanger screen, nominal upper-roof pressure is0.681 MPa over576 mm², while the two wall-edge contacts total only60 mm² and average6.54 MPa. Require continuous flat contact on both wall edges and the hanger roof. Shim bending/bridging and local compliance remain unresolved; these average pressures are not capacity proof.
3. Pass the solid round 12×100 mm shaft through the bearings. Do not substitute the REX shaft: the Ruland hubs require a round shaft. Measure the actual shaft against the published 11.987–12.000 mm preferred fit. Remove burrs without reducing the grip diameter.
4. Fit the correct inner-race shims and the outer HyperHub. The frozen bearing centers are |y|126.5 and 185.5 mm; wheel load plane |y|213.0 gives 27.5 mm overhang. Shaft spans |y|108.5–208.5. The HyperHub body spans 191.5–211.5, with its Ø14×2 locating pilot extending to 213.5. Nominal 1 mm shim stacks use two 0.5 mm shims each, at the inner and outer retention locations. Adjust from actual parts to avoid end preload and seal rubbing.
5. Assemble each Ruland coupling from two MJC25-12-A halves and one JD16/25-98R spider. One complete coupling is Ø25.4×35.3 mm. Maximum shaft penetration is 11.9 mm from either end. The nominal right-side coupling spans y85.1–120.4: adapter stub ends y97, shaft starts y108.5. Preserve the internal gap. Do not use the spider to transmit axial clamping load.
6. Align the motor and bearing-supported shaft before clamping. Published coupling limits include 0.08 mm parallel, 0.8° angular and 0.75 mm axial misalignment. Aim substantially below these limits using the machined interfaces and indicator measurements. Tighten the purchased Ruland M3 clamp screws to its specified 2.1 N·m only after confirming the exact part revision. That value does not apply to ABS or other M3 fasteners.

The two external bearings carry wheel weight and side loads into the metal channel. The motor supplies torque through the coupling. Do not remove a bearing or rigidly force a misaligned motor flange to serve as an additional shaft support.

## 6. Drive wheels and replaceable tires

The wheel has a nominal Ø150 mm rolling diameter and 46 mm overall rigid axial envelope. Core 101 has a continuous 8 mm web, six lightening openings, a barrel and twelve axial keys. The keys protrude from radius 63 to 66 mm. Tire 102's matching grooves extend to approximately 66.3 mm. Under the 1 mm shoulder sipes, the intended radial material remaining above a key groove is approximately 7.7 mm before the rounded-shoulder correction. The independent wheel7 mesh audit measured a sampled minimum of 7.142 mm including the shoulder geometry. These are geometric thicknesses, not a strength rating; rerun the audit if geometry changes.

The tire's39.4 mm axial band leaves nominal 0.3 mm clearance at each flange. Rounded 2 mm shoulders reduce abrupt edge loading and aid differential turning. Shallow shoulder sipes provide a visible traction feature while retaining a continuous center rolling land. This favors lower vibration and smooth-floor turning over deep-lug obstacle grip. TPU friction, noise, wear, compression set and slip remain test properties.

1. Inspect core 101 for incomplete layers, cracks, missing keys and thin material around web openings. Reject a part with discontinuous keys or damaged hub holes.
2. Leave retainer 103 off. Align all twelve tire grooves and slide tire 102 axially over the free end. Work evenly around the circumference. Do not glue the tire or cut the keys to force an incorrect fit. Use a measured fit correction if installation force is excessive.
3. Seat the tire between the fixed flange and removable retainer 103. Fit six M3 through-fastener sets per wheel through the compression columns. The current nominal M3×55 length is a stack-selection starting point; confirm washers, nut grip and thread protrusion. Tighten evenly only enough to seat the retainer without crushing ABS or binding TPU.
4. Bolt the core web to the HyperHub using four M4×16 screws and approximately 1 mm broad washers. The 8 mm web leaves approximately 7 mm engagement. Confirm the hub's actual usable blind thread depth and the seating of its Ø14 pilot in the 14.3 mm printed recess.
5. Turn the wheel by hand through a full revolution. Check radial/axial runout, bearing-block clearance, bolt-head clearance, tire movement and rear bumper gap. Retainer fasteners count in the complete footprint; the nominal tire envelope 472 mm wide is not the final hardware width until these are measured.

For tire replacement, isolate and discharge the vehicle, support the frame, remove the outer retainer fasteners and slide the tire off without prying against a bearing or motor. Replace torn grooves, cracked cores or worn-retainer holes rather than compensating by overtightening.

The wheel structural screen uses the modeled 8 mm web and four M4 holes on a 16 mm square. At 3 N·m, equal four-bolt sharing gives 2.07 MPa nominal hole-bearing pressure from torque alone. Including the347.5 N radial checking load from the30 kg case gives4.79 MPa by conservative addition, or9.57 MPa if only two bolts share load. The nearest pilot-to-hole ligament is just 1.964 mm; stress concentrations, shrinkage, print defects and uneven contact are omitted. A single drive key carrying all 3 N·m has 0.379 MPa average TPU side pressure and 0.142 MPa average root shear. These values are screening demands, not material allowables or proof of capacity. The actuator's 9 N·m peak is not a permitted wheel command. Qualify torque slip, axial retention, radial dwell, warm creep and turning side load with actual printed assemblies; see `verification/wheel_strength_screen.md`.

## 7. Caster wheel, bearing stack and mounting

Use the specified Blickle LPA-VPA75G donor with removable bolted axle. Its OEM wheel has a 75 mm diameter, nominal 25 mm tread, 29.5 mm hub width, 100 mm mounting height and 29 mm trail. Measure the actual fork gap, axle shank, plate thickness and full swivel envelope. A similarly named riveted or differently dimensioned caster is not an equivalent donor. The OEM60 kg caster rating does not transfer to a printed replacement wheel.

The printed assembly 111/112/113 is 28.5 mm wide with a nominal Ø75 tire. Two 608 sealed bearings are 8×22×7 mm. Bearing seats are nominal 22.2 mm; retention is mechanical rather than an assumed interference press fit. The rear outer-race lip is integral to 111 and the front lip to 113. Neither lip may touch the inner race or seal. At three times the146.54 N front checking reaction from the30 kg case, equal sharing between two outer races gives1.43 MPa nominal projected seat pressure. The 1 mm axial lip has no validated thrust rating. Matched metal spacers and axle hardware must keep bearing clamp load out of the printed barrel.

| Axial element, from core rear datum | Nominal location or length |
|---|---:|
| Rear bearing | z1–8 mm |
| Inner-race spacer | 8.2 mm ID,≤12 mm OD, 12.5 mm long |
| Outer-race spacer | 22 mm OD, 18 mm ID, 12.5 mm long |
| Front bearing | z20.5–27.5 mm |
| Outward inner-race shims | 8.2 mm ID,≤12 mm OD, 1.5 mm per side |
| Effective inner-race fork stack | 29.5 mm |

1. Fit tire 112 over the eight keys on 111. Inspect matching grooves before assembly. The independent wheel7 audit measured a sampled minimum of 4.101 mm of TPU above the grooves including rounded shoulders; rerun after geometry changes. The shallow 0.7 mm shoulder tread and rounded 1.5 mm shoulders favor low caster vibration and steering effort.
2. Seat the rear bearing against its outer-race lip using pressure only on its outer race. Install both metal spacers. Ensure the inner spacer faces are square and its length matches the seated inner-race separation; the outer spacer supports outer-race spacing without contacting seals.
3. Install the front bearing and flange 113. Fit four DIN562 M3 square nuts in the recessed pockets and four M3×25 countersunk screws. Heads and nuts must remain within the 28.5 mm wheel envelope. The final exported113 mesh was independently measured at the counterseat rim and confirms Ø7.0 mm, replacing the earlier Ø6.6 mm seat. ISO10642 M3 heads can reach Ø6.72 mm; confirm the selected screw and physical fit sample, including depth and cone seating. Geometry evidence does not establish assembled fit. Countersunk screw length is measured over the head. Confirm full nut engagement and no projection toward the fork.
4. Place the outward inner-race shims, then the wheel in the donor fork. Use a smooth 8 mm axle shank through both bearings. Tighten the axle so the fork clamps the inner races and inner spacer, while the wheel spins freely. Binding indicates a wrong spacer/shim stack, crooked bearing or seal contact, not a need to loosen the axle to an unreliable setting.
5. Fit spacer 161 between donor plate and lower chassis plate. Insert four 18 mm steel compression sleeves, 8 mm OD/6.2 mm ID. Their ends must carry clamp load without crushing ABS. Use four M6×35 bolts, two washers and a locking nut per caster on a 48 mm square pattern; check donor plate thickness and full locking-thread engagement.
6. For A, use pivot x140, y0. For B, use x140, y±80. Check 360° caster rotation under unloaded and restrained loaded conditions. The assumed complete fork sweep is radius 70 mm. The spacer reaches the inner rail plane nominally, so final CAD and physical clearance must resolve that boundary.

## 8. Battery retention, access and electronics

**Planned assembly instructions:** electrical retention, collar fastener and sliding-lid changes described here were not executed in the deadline export. Use these as the repair specification, then recheck the saved CAD; do not assume these interfaces are ready to manufacture.

| Interface | Deadline CAD state | Intended correction described below |
|---|---|---|
| DIN/timer | Prior upright timer;713support absent | Horizontal timer and positive DIN support/end stops |
| Relay/converter/IMU | Envelope representations; proposed final retention absent | Exact fastener and support stacks |
| Clamp tray144 |45mm support posts |65mm compression spacers and through-fasteners |
| SD15 | Prior orientation | Turn terminals away from resistor guards and add case fixation |
| Mast shelves | Interfering collar washer stack remains |M6×10 without washers; verify head-to-mast clearance |
| Lid137 | Planned retaining screws/access not executed | Rear locators and sliding service sequence with front screws |

Fit cradle halves 124 on four outsourced 6061 strips 712, each 118×6×7 mm with two M4 clearance holes at 8 and 110 mm along the centerline. Raise end stops 125 on four 7 mm M4 metal spacers. Use twelve M4×25 through-fastener sets with washers and nylock nuts, checking full locking engagement and access. The strips lift the cradle base to z128, avoiding the motor foot and caster fasteners; the nominal strip-to-foot gap is only 0.5 mm and requires a fit check before loading.

The selected Bioenno BLF-2410A envelope is 214×84×89 mm and approximately 2.4 kg. A 0.5 mm silicone pad starts at z129.5; battery bottom is z130 and top is z219, leaving 8 mm to the upper center rail at z227. Allowing 3 mm for webbing leaves 5 mm. Use two Strapworks STB-CAS-CSA-034 metal cam straps, each 3/4-inch (19.05 mm) wide and 2 ft long, configured with utility-polyester webbing and a protective buckle pad. Pass them through the 24 mm slots. Put each padded buckle against the battery long side, below the upper center rail; a buckle on top of the pack would use or exceed the 8 mm roof clearance. Keep buckles and connectors accessible, protect the pack from metal edges and secure the tails. The complete strap WLL and buckle envelope require supplier confirmation; raw-webbing strength does not establish the sewn assembly rating. The cradle locates the battery while straps and end stops prevent movement. Do not compress or puncture its enclosure.

Prove the following front-removal sequence with the delivered battery and cables before fitting the payload. Use the matching hex keys and nut wrenches for the M4 end-stop and bumper fasteners, a meter, insulated terminal covers and a stable support surface.

1. Park on a level surface, command stop, switch off the service disconnect and unplug the battery. Verify the motor bus has discharged; protect exposed battery terminals.
2. Release both battery straps and secure loose leads so they cannot snag or short.
3. Remove the front end stop 125, retaining its two M4 fastener/spacer sets together.
4. Remove both front bumper halves 141 and their four fixing sets. Their top at z145 obstructs a battery whose bottom is z130; removing only the end stop is insufficient.
5. Support the pack and slide it horizontally forward through the opening. Battery top z219 passes below the upper front rail at z227 with 8 mm nominal clearance. Keep connectors and strap buckles alongside the pack, never use wires as handles, and do not force a snagged pack.
6. After replacement, restore the end stop, both bumpers and straps; inspect wire routing and verify all retention before reconnecting.

The user already owns the Amazon Zeee4S pack, ASIN B0B58BRGL8. Its16.8 V full-charge maximum is below the selected AK actuator's18 V minimum, and documented integral discharge protection was not found. It cannot power this selected drivetrain. The protected24 V Bioenno replacement remains a required purchase and is included in the workbook; no other parts have yet been purchased.

Mount Pi 5 on carrier 131 using four purchased 6 mm M2.5 board spacers and through-fasteners, on the 58×49 mm board pattern. The carrier is raised 7 mm from the earlier position to clear bracket hardware. Its four M4×25 floor fixings use a washer on both sides and plain M4 nuts: two 4 mm metal spacers seat over motor bracket 703 and two 10 mm spacers seat on the floor. Confirm this mixed stack keeps the carrier level and the bolts clear of electronics; use the documented metal-thread locking method. Verify connector clearance and active-cooler airflow.

Carrier 133 is at x−75, y83, z124. Two insulating supports 134 sit beneath the ESP32 board. Four integral Ø3×2 mm carrier pins locate them through their Ø3.4 mm holes; the pins are at carrier-local x13/19/73/79, y24, and support holes at support-local x5/11, y5. There are no screws through the supports and no screw heads beneath the PCB. The provisional board envelope starts at x−69, y92, z132. Two 200×3.6 mm nylon ties through the four 4×4 mm carrier slots retain the complete carrier/support/PCB sandwich. Use only measured component-free contact zones, protect solder joints, keep both USB connectors reachable and preserve the antenna keepout. Its exact dimensions and header arrangement must be checked against the delivered QIQIAZI N16R8 board. Do not treat a marketplace title as a mounting drawing.

GNSS receiver carrier 155 sits at z141 on four 4 mm M3 metal spacers above stiffener 709 at z137. Its revised anchor centers are x−55/−35 and y137/170. Use four M3×35 bolts, eight 0.5 mm washers and four M3 locking nuts. The nominal stack leaves 4 mm of thread beyond the nut; check actual hardware and nearby cable clearance. The original carrier corner holes remain unused. Preserve the small underside clearance slot for the separate ESP retaining tie. The receiver PCB starts at z150; verify its pads, connector access and antenna cable strain relief before installing the board.

Place IMU carrier 135 at the corrected x−180, y−10 location, away from the battery clash. Record the sensor axes relative to robot +x forward, +y left, +z up. Mount it rigidly enough for repeatable alignment and route its cable away from motor and battery wiring. Separate its mounting from a flexible cosmetic panel.

For ordinary 3 mm accessory carriers on 3 mm metal spacers and the 3 mm base plate, use M4×16 through-fasteners with washers and locking nuts only after checking the actual stack. The raised Pi carrier uses the different M4×25 arrangement above. Cover 137 uses four 94 mm M4 metal standoffs from z128 to 222. The 3 mm lid ends at z225, leaving 2 mm to the upper rail at z227. This also leaves only 4 mm above the Dold relay body. Keep its vents open and its fasteners accessible. The power tray's universal grid does not establish a component mounting-hole pattern: measure or use vendor CAD before fixing DIN rail, terminal strips and converters.

The right-front cover post is at x130, y−66; the other posts remain at (1,−170), (139,−170) and (1,−66) mm. Keep the dedicated clearance notch in raised tray 144 open around the relocated post. Do not force the post through the regen-clamp tray or substitute the previous x139 location.

Lid137 uses two rear M4×6 set screws projecting1 mm above the rear posts and two front M4×10 screws with1 mm washers, giving6 mm nominal front-post engagement. Rear U-slots open toward the back. For service, remove the payload, isolate/unplug the battery and verify discharge. Use a3 mm hex driver through the Ø7 access ports in121/702 at(1,−66) and(130,−66) to remove the two front screws. Support the fuse bundle, slide the lid9 mm toward+y to disengage the rear slots, then lift it. Provide at least15 mm of retained harness slack and confirm the moving bundle clears the timer, clamp and other wiring. Refit both slots over the rear pins before fastening the front. Do not pull on the fuse leads to move the lid.

The fuse-holder group below the lid is a provisional 68×32×22 mm arrangement at x5, y−116, z199, with a 1 mm EPDM pad from z221 to 222. Two 200×3.6 mm cable ties centered at x20 and x60 pass through the lid vents at y−122 and y−82. Remove the lid to service fuses and provide a retained harness service loop. Dry-fit the actual individual holders, caps and wire bends before printing the full set. The Dold drawing does not establish a cable exit direction that avoids the lid; verify its upper/lower terminal rows, wire bend radii and screwdriver access. If the available space is insufficient, revise this bay before applying power.

Mount the Dold relay upright and Klemsan timer on its horizontal DIN support713, with positive end stops and accessible terminals. The timer body ends atz197.15,24.85 mm below the lid; Dold ends atz218, only4 mm below it. These are body clearances; verify the real wire bends and screwdriver approach.

The SD-15B-24 converter is mounted horizontally atx0,y−122,z128, with its terminals facing away from the resistor guards towardx78–92. Its two bottom fixings are at(10.5,−96.4) and(65.5,−96.4) mm. Use twoM3×8 screws and1.5 mm total washer/shim thickness below the3 mmtray, giving2.5 mm nominal entry against its3 mm published maximum. Verify the delivered pattern and actual screw length before tightening.

The SD-50B-5 mounts directly above the lower plate using two 6 mm M3 spacers, M3×12 screws and 0.5 mm washers at floor coordinates (34, 87) and (112, 87) mm. Its case bottom is z127 mm. Nominal case screw intrusion is 2.5 mm, but the manufacturer maximum was not found: measure the delivered unit before tightening. Fabricated carrier708 was removed and is not required.

The four cable saddles 143 use eight 5 mm M3 spacers; their frame fasteners require matched M3 T-nuts and verified engagement.

Mount the brake and precharge resistors on metal heat-spreading surfaces under a metal touch guard. The two resistor heatplates706 sit atz147–150. Eight additional10 mm M3 metal spacers raise them above the existing seven16 mm spacers and the eighth anchor through stiffener710 at(−115,−144) mm. Use eightM3×40 screws, eightupper0.5 mmwashers, fourlower0.5 mmwashers andfourM3nylocks; the fourcrossrail anchors use the separately specified matchedM3Tnuts. Both resistor cases occupy z150–176, and guard707roofs z202–203. Each resistor uses fourM4×16 bolts on the verified35×37 mm pattern, withtwo0.8 mmwashers and a nominal4 mmnylock perbolt. Their nominal tips reachz138.3, only1.3 mm above the137 mmbar; measure actual stack and protrusion. No holes are tapped into710 for resistor retention. Check thermal-interface installation, all eight nuts and guard access. Their leftward position provides 100 mm nominal guard-to-SD15 clearance. Verify that space, wiring and thermal behavior in the completed assembly. Keep ABS, TPU, battery and wires outside the tested hot zone. Install the selected Pi active cooler and preserve airflow through the service bay.

Mount both the E-stop and ARM controls through the 110×65×3 mm metal panel 711 and matching 3 mm printed bezel 153. The total 6 mm panel stack is the selected controls' maximum; verify delivered nut/clip engagement. The console starts at x25, y123, with metal bottom z304 and ABS bottom z307. Four 50 mm M4 metal posts support it above the deck, retained by four M4×75 through-bolts, washers and locking nuts. Confirm actual engagement and post seating. The rear contact-block envelopes end at z259, 5 mm above the z254 deck. Keep a tool path to both NC E-stop contact blocks and the ARM terminals, provide supported service loops, and check that the mushroom can be reached without crossing the payload or hot resistors.

Fit camera plate 138 and bracket 139. The selected OAK-D Lite back mount uses two M4 screws on 75 mm spacing. Use two M4×10 screws through the 5 mm bracket and 1 mm washers for 4 mm nominal engagement, below the published 6.5 mm maximum hole depth; confirm the delivered fixed-focus revision. Two M4×25 base bolts pass through bracket 139, plate 138, deck cover 121 and aluminum plate 702 with washers and locking nuts. Verify full lock engagement and the actual stack. The camera envelope is x187..204.5, y±45.5, z276..304 mm, pointing +x. Check optical axis, bumper occlusion, USB strain relief and near-field visibility. Fit the UWB tag and RTK antenna on the sensor mast. Use the finished solid6061 rod, Ø20 h6(19.987–20.000 mm)×166 mm, with its Ø3.4 cross-hole10 mm above the lower end; do not substitute the earlier thin-wall tube. FourM4×25 through-fastener sets retain base151 and oneM3×40 withtwo washers/nylock passes through its mast cross-hole. TwoRulandFHT-MCL-20-AN face-mount collars retain shelves152/154. The lower collar occupiesz325–340 and shelf152z340–344; the upper collar occupiesz401–416 and cap154z416–420. Each shelf uses twoM6×10 socket screws without washers on30.51 mm centers atx−180±15.255,y0, giving6 mm nominal face-thread engagement through4 mmABS. Do not add standardM6 washers: they interfere with the mast. The maximumØ10 mm screw head leaves only0.255 mm nominal mast clearance; verify actual screws and collar placement. Approximate ABS head-bearing area is44.3 mm² perhead, and seating/creep require a low-clamp-load test. Verify the actual collar face-hole depth, clamp instructions, driver access and resistance to axial/rotational slip. The mast is shifted5 mm rearward, to x−180. Its antenna plate reaches x−238, making the analytical complete footprint allowance 458×490 mm. Final native swept bounds and physical cable clearances must confirm this. Route excess antenna cable inside the verified footprint with a gentle bend radius, avoiding a tight coil immediately around the IMU.

The magnetic-base antenna is retained on ABS154 with two300×4.8 mm UV-resistant nylon ties; no magnetic holding force is credited on ABS. Four8×12×9 mm support pads lift the antenna toz429–456, with the ties reaching approximately456.8 mm. Tie slots are at cap-localx29–34.5 and82–87.5, y1–2.5 and81.5–83. Pass both ties around the antenna without damaging the radome or obstructing the cable, and test lateral/vertical retention. Its old four corner holes remain unused. Four200×2.5 mm ties and four1 mm insulating strips secure the UWB and GNSS boards at measured component-free zones; confirm antenna keepouts and connector service access before tightening. These smaller ties are additional to the separate ESP/fuse ties.

## 9. Power wiring and hardwired controls

![Power distribution diagram](electrical_power.svg)

![Manual-arm and precharge control diagram](electrical_control.svg)

Use the revision 2 drawings. Confirm every terminal against the exact delivered manual before applying power. The circuit is an engineering design and no system-level PL, SIL or safety category is claimed.

The 24 V battery feeds the service disconnect and fused distribution. Separate branches supply the 5 V logic converter, regulated 24 V controls and switched motor bus. Initial fuse values are main 10 A, logic input 3 A, control input 1 A, Pi 5 V5 A, camera 5 V2 A and auxiliary 5 V1 A. These require coordination with wiring, inrush and BMS behavior. A10 A fuse does not impose a 10 A instantaneous electronic current limit. Use the specified 32 V fuse products only on their qualified upstream circuits.

Starting short-harness wire sizes are 14 AWG main/motor pairs, 18 AWG converter inputs, 16 AWG Pi 5 V, 20 AWG camera/auxiliary and 22 AWG controls. Confirm connector ratings, bundling, temperature and actual current. Crimp with the correct tooling; perform pull checks. Use ferrules only where accepted by the terminal. Fit covers, strain relief, grommets and accessible disconnects. Route CAN as a twisted pair with exactly two 120 Ω terminations across the complete bus, not one at every device.

Set the Mean Well SD-50B-5 output with a meter before connecting Pi or sensors, then verify voltage at the Pi inlet under load. The Geekworm PD dongle advertises the required 5 V/5 A source capability; it does not increase converter capacity. The OAK-D Lite uses its dedicated compatible Y adapter with the correct supply polarity and USB3 data path. Prevent unintended backfeeding through peripheral power paths. INA260 measures battery-side current; actuator telemetry supplies each motor's measured current.

The Mean Well SD-15B-24 provides regulated 24.0 V controls. Do not supply 24 V relay coils continuously from the fully charged 29.2 V battery; the G9EJ's 130% allowance is time limited. Wire the Dold LG5925-48-61-24 as follows:

| Connection | Terminal path |
|---|---|
| Regulated control supply | +24 V to A1; control 0 V to A2 |
| E-stop channel 1 | S11 → first normally closed contact → S12 |
| E-stop channel 2 | S21 → second normally closed contact → S22 |
| Monitored manual ARM | S33 → green momentary normally open button → S34 |
| Enable output | +24 V to 13; 14 becomes EN |
| Timer supply and common | EN to Klemsan A1 and 15; control 0 V to A2 |
| Initial precharge coil | Timer 16 to Kpre positive; coil negative to control 0 V |
| Delayed main coil | Timer 18 to Kmain positive; coil negative to control 0 V |

The reset terminals S33/S34 are distinct from safety output 33/34. Do not install an automatic-restart jumper or inject external 24 V into the S terminals. Configure dual-channel cross-fault detection and monitored manual start according to the supplied Dold instructions.

Kpre closes the battery path through the 10 Ω100 W precharge resistor. After the initial 2 s delay, the timer removes Kpre and energizes Kmain, which bypasses the resistor. E-stop removes EN from both timer supply and common so neither branch can bypass the disconnect. Use the documented diode-plus 24 V zener coil suppression, not a plain flyback diode; verify polarity and measured release time. A1N4007 and 1N5359B have their cathodes joined, diode anode at coil return and zener anode at coil positive.

Measure the actual motor-bus charging trace. Before Kmain closes, bus voltage must reach at least 95% of battery voltage and residual inrush must remain compatible with the BMS and relays. A fixed 2 s timer does not prove completion. If idle controller draw prevents adequate charging, stop and redesign precharge or add a voltage-qualified interlock.

The ODrive Regen Clamp and 6.8 Ω100 W brake resistor stay on the motor side of the switching path. Both the US and worldwide manufacturer stores listed the $89 clamp as sold out on 1 October 2026. No powered release is permitted without this clamp or a fully verified replacement. The clamp's 10–58 V input specification does not prove operation with its input disconnected; test full-pack braking, BMS-open conditions and E-stop interruption using controlled restrained equipment. A TVS is not a substitute for a correctly sized energy dump.

The two G9EJ power relays lack force-guided auxiliary feedback. A welded main contact is not detected by this circuit. Include contact-fault response in the restrained assessment and do not claim single-fault stopping performance. Before service, open the manual disconnect, unplug the battery, verify bus discharge with a meter and use an insulated discharge tool if needed. Never short a capacitor with a screwdriver.

## 10. ESP32 control and torque interpretation

Pi 5 performs navigation, mapping and camera processing. ESP32-S3 handles deterministic motor commands, encoder/current acquisition, command age checking and a drive-enable state machine. The hardware E-stop circuit remains independent of the Pi and ESP32. ARM authorizes electrical readiness; it must not itself command motion.

Use distinct actuator CAN IDs. For the selected AK60 V3 firmware's servo current mode, extended identifier `(1 << 8) | node_id` carries signed 32-bit big-endian current in milliamps. Status identifier `(0x29 << 8) | node_id` includes current at 0.01 A/count and speed at 10 electrical rpm/count. Output rpm is electrical rpm divided by 14 pole pairs and 6:1 reduction. Use the documented longer position message 0x2A when needed to avoid the shorter field's wrap range. Confirm the delivered firmware's protocol and units on the bench before sending a nonzero command.

The manufacturer manual's AK60-6 KV80 output coefficient is 0.5994 N·m/A. Thus commanded output torque is approximately `0.5994 × Iq`. The 6:1 gearbox is already represented in this output coefficient; multiplying by six again is incorrect. With the direct 1:1 coupling, delivered wheel torque is actuator output less mechanical losses and torque accelerating rotating parts. Motor current is measured; wheel torque is estimated until calibrated.

Initial commissioning limits are no more than 1.5 N·m per wheel, approximately 2.50 A of commanded Iq, with much lower commands for first direction tests. The30 kg, Crr0.04,5°+0.3 m/s² screening case with1.3 allowance requires approximately2.261 N·m or3.772 A Iq per wheel; the retained25 kg comparison requires1.884 N·m or3.14 A. That analytical request is not an initial operating permission. Published 3 N·m rated and 9 N·m peak motor values, driver current limits and firmware numeric range are different quantities. Do not use the firmware's representable maximum as a continuous limit.

The coupling spider's published nominal torque is 8.48 N·m. Its17 N·m peak figure marks permanent deformation and is not an operating target. The actuator's9 N·m peak therefore does not establish a 9 N·m wheel-assembly rating. Printed hubs, tire keys, adapter screws and clamps may impose lower limits. Establish the permitted command from the weakest tested element.

Battery current is not the sum of Iq. At low speed, phase current can be substantial while bus power is modest. Use INA260 and bus voltage for electrical energy and pack limits, actuator telemetry for current-loop behavior, and a restrained torque arm for delivered torque. Tune an outer wheel-speed loop on ESP32 around the actuator current loop, with acceleration and current limits, anti-windup and explicit zero-command behavior. Navigation must not override these limits.

A provisional command timeout of 100 ms should clear stale motion commands and request zero torque. Validate the actual communications timing before adopting it. After any watchdog event, E-stop, bus fault, undervoltage or restart, require a fresh intentional command and the proper re-arm sequence. Test startup and reconnect with a stale nonzero command in the Pi; the robot must remain stationary. This package supplies mounting, wiring interfaces and a commissioning plan; it does not supply complete autonomy or motor-control firmware. Implement and test the control/watchdog behavior before powered operation.

## 11. Calibration and staged physical test plan

Record robot variant, native model revision, printed material batch, nozzle/profile, measured mass, payload placement, firmware revision, ambient temperature and floor condition in every test. Keep a person at the accessible E-stop and keep people clear of wheels and coupling pinch points. Use mechanical restraints and a current-limited source for early tests.

| Stage | Procedure | Pass evidence |
|---|---|---|
| 1. One drive/caster sample set | Print one each101–103 and111–113. Fit actual hubs/bearings and measure keys/grooves, seats, recess, nut pockets and axial stacks after cooling | Repeatable fit without cutting functional geometry or damaging bearings; pass before printing the remaining set |
| 2. Bench subassemblies | Hand-spin each supported shaft and caster; check runout, endplay, fastener engagement and tool access | No binding, seal contact, loose clamp, rubbing tire or protruding caster hardware |
| 3. Static empty chassis | Check diagonal dimensions, rail joints, battery removal, full caster sweep and cable bend space | Measured complete footprint within 508×508 mm; no unintended contact |
| 4. Progressive payload | Add restrained centered ballast in 2.5 kg steps to 10 kg on blocks, then on the floor. Record deflection and wheel loads; hold at 10 kg for an initial 1 hour dwell | No cracking, joint slip, progressive creep or unacceptable permanent set after unloading; define limits before the test |
| 5. Contact/CG | Weigh every wheel in multiple caster directions, repeat on representative floor irregularities, and determine loaded CG | Assumed CG and positive support/contact behavior confirmed; B rocking resolved before expanding its operating envelope |
| 6. Unpowered electrical checks | Verify wiring, fuse values, polarity, insulation, terminal guards, supply settings and coil-suppressor orientation | Independent checklist complete; no shorts or swapped terminals |
| 7. ARM/precharge without motion | Record bus voltage/current, held-ARM behavior, E-stop release and loss/restoration of control supply |≥95% precharge before main closure, no automatic restart, no motion caused by ARM |
| 8. Restrained lifted wheels | Command small positive/negative currents one wheel at a time; compare signs and feedback | Correct direction, encoder polarity, current scaling and watchdog behavior |
| 9. Torque calibration | Apply known tangential load at a measured radius in both directions and several current steps | Record delivered torque versusIq, offset/friction and hysteresis; no slipping hub/tire or overheating |
| 10. Low-speed floor motion | Start unloaded at 0.1 m/s, then increase after traction and caster reversal checks | Stable starts, stops and turns without tip tendency, wheel lift or tire slip |
| 11. Braking and E-stop | Measure commanded-stop and power-removal coast distances separately at staged speed/payload; capture motor-bus peak | Clearance distance established, no overvoltage, no unexpected re-enable or unsafe resistor/relay temperature |
| 12. Thermal and runtime | Repeat realistic starts, turns and dwell. Log pack/bus current, voltage, motor/driver/converter/resistor temperatures and runtime | Measured component limits respected, acceptable temperature plateau and no ongoing creep |
| 13. Thresholds | On restraints, approach 3 mm test lip first, then 5 and 10 mm only if earlier force/traction behavior is acceptable | Establish measured operating limit; analytical test sizes are not certified obstacle heights |
| 14. Navigation | Calibrate wheel radius/track, IMU axes, UWB anchor map, GNSS lever arm and camera extrinsics | Repeatable measured pose and obstacle behavior with documented failure handling |

For torque calibration, use `T = F × r` with force perpendicular to a rigid torque arm and a measured moment arm. Restrain the module so no person carries reaction load. Do not infer torque accuracy from agreement between commanded and reported current alone. Use short holds and temperature limits during initial work.

Calibrate effective rolling circumference by measured straight travel under the intended load, then calibrate track width using measured turns. Printed-tire compression and scrub make CAD diameter an initial estimate. Verify encoder wrap handling and missing-message behavior. Align the BNO085 axes and verify gyro/accelerometer behavior according to its integration guide. Magnetometer yaw near the motors, steel shafts and fasteners remains unverified. Survey yaw bias with each motor current off and on, both wheel directions and representative loads; repeat after changing the harness or steel hardware. Prefer gyro/accelerometer fusion with wheel odometry and RTK/UWB constraints until magnetic calibration and interference behavior are demonstrated. Do not treat a reported magnetic heading as validated vehicle yaw. RTK requires a valid correction source and antenna sky view; a GNSS fix is not automatically an RTK-fixed solution. Survey indoor UWB anchors and test line-of-sight coverage and non-line-of-sight errors. Confirm the depth camera's near blind region and behavior on dark, reflective, transparent and low-texture obstacles before relying on it for stopping.

Planning battery energy is 240 Wh×0.8×0.9=172.8 Wh. A two-hour target permits 86.4 W average total electrical draw. At 60 W the planning estimate is 2.88 h, at 80 W2.16 h, and at 100 W1.73 h. These values are not measured runtime. Use logged watt-hours and low-state-of-charge voltage sag to set a return/stop threshold before the BMS abruptly disconnects.

## 12. Tightening, inspection and service

Use the following values only on the named purchased interface and supplied revision. Ruland specifies 2.1 N·m for the MJC25-12-A coupling's M3 clamp screws. The [Mean Well DC-DC installation manual](https://www.meanwell.com/Upload/PDF/DC-DC_EN.pdf) gives 1.35 N·m for the SD50 M3.5 terminal screws and 0.90 N·m for the SD15 M3 terminal screws. The [GCX contact-block specification, printed page tPIL44](https://cdn.automationdirect.com/static/specs/cents22mmmush.pdf) limits ECX1030/ECX1040 terminal screws to 0.8 N·m maximum and contact-block mounting screws to 0.5 N·m maximum. These electrical values do not apply to converter case mounting, control-panel retention or console bolts.

Obtain the actuator, HyperHub, bearing-block and extrusion-hardware tightening instructions for the supplied revisions. There is no validated universal torque value for printed ABS joints. Establish clamp force with samples, broad washers and compression stops; avoid making a nominal screw torque the definition of adequate polymer strength.

Use the specified locking arrangement and a witness mark after checking engagement. Do not apply threadlocker to plastics without a documented compatibility check. Retorque polymer joints only after investigating creep or embedment; repeated tightening can conceal a failing joint. Replace damaged locknuts and fasteners according to their manufacturer guidance.

Before each operating session inspect tires and keys, wheel runout, caster freedom, shaft/hub retention, motor-mount witness marks, battery straps, connector latches, chafed wires, resistor guards and E-stop accessibility. Test a restrained E-stop and re-arm sequence at the start of a new configuration. After changing payload, material, tire fit, wheel geometry, battery, motor firmware or control limits, repeat the affected calculations and staged tests.

For battery service, disconnect and verify discharge first. For wheel service, support the metal frame rather than a printed bumper or cover. Reinstall the exact spacer/shim order and verify free rotation. Store the vehicle with a suitable battery state of charge according to the battery supplier, dry tires, and no unnecessary sustained deformation of printed parts.

## 13. Evidence and remaining issues

The engineering report provides analytical stability, shaft, force, energy and frame-beam screening. The manufacturer drawing and vendor STEP support purchased interfaces, with the actuator locator discrepancy explicitly recorded. Native CAD checks, mesh checks, slicer verification and physical tests are separate records. None can be inferred merely from a realistic illustration.

Remaining release measurements include actual payload CG and allowed offsets, complete robot mass, actuator locator coordinates and screw depths, shaft diameter/runout, coupling alignment, HyperHub thread depth, donor-caster fork/axle/plate dimensions and full swivel sweep, battery terminal bend space, ESP32 and camera mounting interfaces, final fastener engagement and all metal-fabrication tolerances. Remaining electrical holds include regeneration-clamp procurement and behavior with disconnected input, precharge completion, fuse coordination, contact-fault response, software watchdog behavior and loaded thermal limits.

### Purchasing scope and recurring costs

The workbook separates per-robot hardware from shared tools, charger and four indoor-positioning anchors. It excludes the user-supplied Raspberry Pi and camera body as requested; camera power accessories remain included. All custom machining, fabrication and commodity hardware allowances require quotes. The 10% tax/freight and 15% design-contingency lines are planning allowances, not capped procurement totals.

Outdoor RTK requires either the optional self-hosted base (currently $487.94 before allowances) or a compatible external correction service. An external NTRIP subscription has an unknown rate and billing period until a provider and operating region are selected. Paid cellular/network service, and any modem/router required for it, are also unresolved costs. These are disclosed separately and are not counted as zero in the one-time hardware totals. Existing printer and host computer costs are excluded. Confirm correction coverage, internet connectivity, fees and permissions before purchasing or relying on outdoor RTK.

### Measurements before the full print set

Record the delivered component model/revision, measured value, instrument and resulting CAD parameter. A nominal dimension is a comparison target; it is not an instruction to force a mismatched part into the assembly.

| Interface | Nominal comparison and required measurement |
|---|---|
| Motor and adapter 703/705 | Verify fixed face is 1.5 mm behind output face; six M3 housing holes on Ø68 and six output holes on Ø20; measure both locating centers, their bore depth and usable screw threads. Confirm 5.5 mm housing and 4.2 mm output screw entry do not bottom. |
| Shaft, coupling and hub | Measure round shaft diameter against 11.987–12.000 mm, runout, 11.9 mm maximum coupling penetration, hub pilot Ø14 and actual blind-hole depth. Prove free shaft rotation before and after bolting the frame. |
| Donor caster | Verify bolted removable axle, smooth Ø8 shank, fork grip, plate thickness, 48 mm mounting square, 100 mm height and 29 mm trail. Confirm the 29.5 mm assembled inner-race stack and full fork/hardware sweep fit the R70 allowance. |
| Printed wheel sample sets | Use one each101–103 and111–113 with purchased hubs/bearings. Measure 22.2 mm bearing seats, 14.3 mm hub recess, M3 nut pockets, key protrusion and grooves after cooling. Check nominal 0.3 mm key/groove clearance with the intended grades/profile; record installation force and retained movement. |
| Battery and restraints | Verify 214×84×89 mm pack and all lead/connector projections. Check 8 mm body-to-center-rail gap, webbing thickness, side buckle envelope, 24 mm cradle slots and removal with the front stop and both front bumper halves detached. Verify payload webbing clearance in 27 mm slots. |
| Electronics service bay | Measure actual ESP32 board/header/USB dimensions, fuse-holder group, lid wire bends and terminal-tool access. The lid has only 4 mm nominal clearance above the Dold body and 2 mm below the upper rail. Resolve any conflict by revising the bay. |
| SD50 and camera threads | Verify converter bottom mounting pattern and maximum safe case penetration; 2.5 mm is a proposed screw entry, not a published limit. Verify camera M4 spacing of 75 mm and permitted depth against the supplied revision; the proposed 4 mm entry must fit within the documented 6.5 mm maximum. |
| Metal/fastener stacks | Check plate flatness, bar recesses, washer OD/thickness, every sleeve/spacer length, T-slot nut compatibility, screw engagement and screwdriver/hex-key approach. The 0.25 mm rear stiffener recess lip is not credited structurally. |

Before operation, additionally measure complete mass and CG, individual wheel loads throughout caster reversal, loaded coupling alignment, floor traction, current-to-wheel-torque response, motor-bus overshoot, BMS/relay behavior, controlled and E-stop stopping distances, temperatures and representative-duty watt-hours. The 10 kg payload and two-hour runtime remain targets until those records pass the staged test plan.

Primary source records, exact supplier links, access dates and price uncertainty are in the research documents and purchasing workbook. The supplied files are a design-review snapshot with known unresolved CAD clashes. They are not released for full printing, assembly or operation.

### Primary installation references

All references below were accessed 27 September 2026. Check the supplied hardware revision against its current manual before assembly.

- [CubeMars AK series V3.2.0 motor/driver manual](https://www.cubemars.com/data/cms/202602/ak-series-prodcut-manual-v3-2-0-for-ak-3-0-robotic-actuator.pdf): current-loop protocol, feedback units and board limits.
- [CubeMars AK60-6 V3 drawing](https://www.cubemars.com/data/cms/202602/ak60-6-v3-0-robotic-actuator-2d-drawing.pdf): motor housing and output interfaces.
- [Ruland MJC25-12-A](https://www.ruland.com/mjc25-12-a.html) and [JD16/25-98R](https://www.ruland.com/jd16-25-98r.html): coupling assembly, fit and service limits.
- [Dold LG5925/LH5925 installation manual](https://cdn.automationdirect.com/static/manuals/safetyrelays/lg5925_lh5925.pdf): monitored manual reset and channel wiring.
- [Klemsan timer data](https://cdn.automationdirect.com/static/manuals/klemsan/040156_single%20function%20timer%20relays_tds.pdf): terminal numbering and timing configuration.
- [G9EJ primary relay data](https://omronfs.omron.com/en_US/ecb/products/pdf/en-g9ej-1-e.pdf): coil voltage, suppression and contact limitations.
- [DIN7991 socket-countersunk dimensions](https://www.aanddfasteners.co.uk/uploads/media/gbMcC5-media-Din7991Socketcountersunkspecification.pdf), checked2026-10-01: exact deck head envelope; not ISO10642.
- [NRS 1-inch HD straps](https://www.nrs.com/nrs-1-hd-tie-down-straps/p4yc) and [Strapworks 3/4-inch metal cam straps](https://www.strapworks.com/34-inch-metal-cam-only-strap): payload and battery restraint selection.
- [Bambu ABS](https://us.store.bambulab.com/collections/all-filaments/products/abs-filament) and [Bambu TPU95A HF](https://us.store.bambulab.com/products/tpu-95a-hf): selected material grades, drying and feed requirements.
