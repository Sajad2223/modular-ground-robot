# Fresh UGV materials and mechanical research

Research date: **2026-09-27**. This work was researched independently for this project. Earlier robot designs were not opened or reused. Manufacturer pages and drawings were preferred. Prices shown below are observed listings, not quotations or checkout verification.

Status: **engineering proposals, not a manufacturing release**. No printed assembly, wheel load capacity, fit, traction coefficient, fatigue life, or impact strength has been physically verified. Proposed dimensions below must agree with the final parameter table before being used in manufacturing files.

## Selected mechanical architecture update — 2026-09-27

This section supersedes the earlier illustrative packaging and REX shaft proposal below. The frozen drive uses **AK60-6 V3.0 KV80**, a separately supported **solid round 12 mm stainless shaft**, two purchased metal bearing housings per side, a commercial flexible jaw coupling, and one separately machined aluminum flange-to-stub adapter per side. It does not depend on a printed shaft or unknown actuator wheel-overhang allowance. The drivetrain report owns electrical ratings and control limits.

### Purchased support module

| Item | Per robot | Current listing | Exact dimensional evidence |
|---|---:|---:|---|
| goBILDA 1120-0003-0096 U-channel | 2 | $6.99 each | Vendor STEP: 48 mm outside square cross-section, 43 mm inner width, 2.5 mm walls, 96 mm length. |
| goBILDA 1622-0032-0012 heavy-duty flange bearing housing | 4 | $9.99 each | Vendor assembled STEP: 40 × 40 mm housing, 10.5 mm total thickness; four through mounting holes on 32 × 32 mm square. Bearing is 12 × 32 × 10 mm; center is 5.5 mm from the flat housing mounting face, with bearing faces 0.5 and 10.5 mm from that plane. |
| goBILDA 2100-0012-0100 stainless round shaft | 2 | $4.19 each | Vendor length 100 mm, diameter 12 mm; solid round shaft, not REX. Steel alloy, yield strength and diameter tolerance are not published on the page and must be confirmed/measured. |
| goBILDA 1310-0016-0012 Hyper Hub, round bore | 2 | $7.99 each | Vendor STEP: 26 mm body diameter, 20 mm body length plus 14 mm-diameter × 2 mm pilot; four M4 × 0.7 holes on 16 × 16 mm square. Two clamp screws are included. |
| Ruland MJC25-12-A coupling half | 4 | $37.15 each, DigiKey Marketplace listing | 12 mm round bore. Two halves plus the following spider make one complete coupling. |
| Ruland JD16/25-98R spider | 2 | $18.72 each, manufacturer | Complete coupling: diameter 25.4 mm, length 35.3 mm, nominal maximum shaft penetration 11.9 mm per end. |
| 12 mm ID / 15 mm OD metal shims | Actual stack | $2.99 per 12 for goBILDA 2807-1215-0500, 0.5 mm thickness | Fit only against inner races. Combine appropriate known-thickness shims and set measured shaft endplay; do not crush a bearing stack. |

These support parts total **$264.34 per robot before shims, bolts, metal mounting plates and the two machined adapters**. A complete Ruland coupling is $93.02 per wheel, not the price of one coupling half. The separately machined adapters require a quote; a preliminary $40–80 each allowance is an estimate, not a supplier offer. Two adapters therefore add a provisional $80–160 per robot. The budget must include this amount and assembly alignment tooling. Amazon commodity substitutes are acceptable only after verifying the same dimensions, materials and load/control fit; a generic flexible coupling with no torque data is not equivalent.

Ruland publishes 8.48 N·m nominal torque for the selected 98A spider, 0.8° angular and 0.08 mm parallel misalignment, and about 0.75 mm allowable axial motion. Its peak figure of 17 N·m corresponds to permanent spider deformation and is **not a normal operating target**. The shaft tolerance recommendation is 12.000 to 11.987 mm. Verify purchased shaft diameter before clamping. Ruland specifies 2.1 N·m for the coupling's M3 clamp screw; that guidance applies to the purchased metal coupling, not unrelated screws clamping printed material. No service axial load is to be transmitted through the spider. The shaft is restrained by its own bearing/hub interfaces, with measured small endplay. Full support and close alignment are still required; “flexible” does not permit large printed-mount error. [S17, S18]

### Frozen right-side axial stack

Coordinate y is distance from robot centerline toward the right. Mirror these intervals for the left. Wheel center y = 213 mm; track = 426 mm. Tire plus flanges spans y = 190…236 mm, so total outside width is **472 mm** before other parts. Every interval is nominal; final CAD must check actual purchased CAD and all hardware.

| Component or reference | y interval / coordinate, mm | Check |
|---|---:|---|
| AK60 body | 34…77 | Body length 43 mm; front/output plane 77. |
| Machined adapter flange | 77…83 | 6 mm thick. |
| Adapter round stub | 83…97 | Diameter 12 mm, extension 14 mm. |
| Ruland complete coupling | 85.1…120.4 | Adapter penetration 11.9 mm; exact hub separation follows Ruland assembly instructions. |
| 100 mm wheel shaft | 108.5…208.5 | Penetrates second coupling half by 11.9 mm. |
| U-channel transverse outer faces | 132 and 180 | Inner faces 134.5 and 177.5 mm. |
| Inner bearing block, outward-facing from channel | 121.5…132 | Bearing center 126.5 mm. |
| Outer bearing block | 180…190.5 | Bearing center 185.5 mm. |
| Bearing center spacing | 59 | Both housings mount outside channel walls. |
| Coupling-to-inner-block space | 1.1 | Inner-race shims plus measured endplay; housing and seal must remain clear. |
| Wheel hub body | 191.5…211.5 | 1 mm inner-race shim beyond outer bearing. |
| Wheel hub pilot | 211.5…213.5 | Diameter **14 mm**, not 26 mm. |
| Wheel web | 211.5…219.5 | 8 mm web with M4 fastener holes. |
| Drive wheel complete axial envelope | 190…236 | 40 mm tire plus two 3 mm retention flanges. |

The hub overlaps 17 mm of the shaft, leaving 3 mm of hub length beyond the shaft end. A dry assembly must verify adequate clamp engagement and access to both hub clamp screws. The hub's pilot pocket in the wheel should start at **14.3 mm diameter × 2.2 mm depth** as a fit-coupon value. A 26.3 mm pilot cut would remove the material around the 16 mm square bolt pattern and is incorrect. The 26 mm hub body instead needs an inward clearance cavity of about 27 mm diameter before the wheel web; the larger bearing housing needs open space until that web.

The inside retention flange at y = 190…193 is annular, with its inner radius about 55 mm. It is not a solid disk across the bearing housing. The 40 mm-square housing corners reach radius 28.3 mm from the shaft and fit inside the open wheel interior. The tire-core barrel spans radius 55…63 mm. Six local M3 retention bosses at approximately 50 mm radius lie outside the bearing body; their actual fillets, holes and screw access must be checked in CAD.

The hub STEP contains modeled M4 threads to approximately 8.45 mm from its mounting face, with the drill continuing deeper. **M4 × 16 through an 8 mm printed web plus a 1 mm steel washer gives 7 mm nominal engagement**, which fits this geometry. Confirm the actual hub's blind-hole usable depth before tightening. A longer screw must not bottom and falsely appear tight. Large washers or a metal spreader are needed to protect the printed web, and acceptable tightening torque is a physical joint-test result.

### Separately fabricated part

The adapter is a **machined one-piece aluminum flange and 12 mm stub**, preliminary flange outside diameter 32 mm, flange thickness 6 mm, stub length 14 mm, six M3 clearance holes on a 20 mm PCD. Its motor-side register/recess matches the AK60 output pilot. The actuator drawing gives a 25 mm output pilot; exact protrusion and hole orientation must be confirmed against vendor STEP and an actual unit before issuing a machining drawing. Include countersunk/counterbored screw access without cutting into the stub root and keep engagement within the actuator's stated 6 mm output thread depth. The 12 mm stub diameter, concentricity and motor mounting plate alignment need machining and measurement appropriate to the coupling's 0.08 mm parallel misalignment limit. This part is explicitly **not printed**. No claim of a production-ready machining tolerance stack is made until the final drawing is checked.

### Purchased-CAD audit method and limits

Vendor ZIP/STEP models and PDF spec sheets were saved under `research/vendor/`. The goBILDA PDF spec sheets contain views and material/weight labels but no dimensional callouts; they were rendered and visually inspected. Dimensions above were independently obtained from the vendor STEP solid boundaries, cylinders and assembly placements. Separate component coordinate origins must be transformed before summing extents: the bearing and housing origins differ by 5.5 mm. An earlier scratch estimate of 15.5 mm total bearing-block thickness was rejected after this check; the assembled result is 10.5 mm. No CAD kernel interference check of the complete robot is claimed by this source audit.

Primary sources added for this selected system:

- **S17 — Ruland coupling dimensions and hub installation:** https://www.ruland.com/mjc25-12-a-jd16-25-92y.html (same MJC25-12-A hubs and envelope); selected spider performance: https://www.ruland.com/jd16-25-98r.html
- **S18 — Ruland MJC25-12-A current supplier price:** https://www.digikey.com/en/products/detail/ruland-manufacturing/MJC25-12-A/13610058
- **S19 — goBILDA U-channel model and price:** https://www.gobilda.com/1120-series-u-channel-3-hole-96mm-length/ ; actual vendor ZIP: https://www.gobilda.com/content/step_files/1120-0003-0096.zip
- **S20 — goBILDA round Hyper Hub model and price:** https://www.gobilda.com/1310-series-hyper-hub-12mm-bore/ ; actual vendor ZIP: https://www.gobilda.com/content/step_files/1310-0016-0012.zip
- **S21 — goBILDA bearing block actual vendor ZIP:** https://www.gobilda.com/content/step_files/1622-0032-0012.zip
- **S22 — goBILDA solid round shaft listings:** https://www.gobilda.com/stainless-steel-round-shafting
- **S23 — goBILDA inner-race shim:** https://www.gobilda.com/2807-series-stainless-steel-shim-12mm-id-x-15mm-od-0-50mm-thickness-12-pack/

## Material decision

| Item | Proposed grade | Reason and limit |
|---|---|---|
| Drive and caster rigid cores | Bambu ABS | Tough, inexpensive, compatible with the existing enclosed P1S. Print flat with wheel axis vertical to keep circumferential/radial load paths in the XY layers. Axial flange fasteners still load layer interfaces. Through bolts and broad washers are preferred. |
| Replaceable tires and bumper pads | Bambu TPU 95A HF | Defined, manufacturer-supported grade; use mechanical keys and removable retention. Its Shore hardness does not establish tire friction, abrasion life, rolling resistance, or load capacity. Measure those on the actual floor. |
| Structural trays, covers and mounts | Bambu ABS | Use many perimeter paths and ribs rather than relying on sparse infill for screw/bearing loads. Continuous payload load should pass through purchased metal members where practical. |
| Sun-exposed non-impact covers | ASA or optionally Bambu ASA-CF | ASA offers UV resistance. ASA-CF improves stiffness/dimensional stability but is less impact tolerant; additional printer hardware and validation are required. Do not substitute it automatically for ABS hubs or impact-loaded mounts. |
| Fit coupons and non-load-bearing mockups | Existing PLA, exact grade recorded | Useful for preliminary checks. A PLA fit does not prove the final ABS fit. Avoid PLA for warm motor mounts, battery restraints, or long-term loaded structural joints without temperature and creep testing. |

The P1S has a published 256 × 256 × 256 mm build volume, a stock 0.4 mm stainless nozzle, 300°C maximum hot end and 100°C bed. Bambu explicitly requires an extruder/hotend upgrade before fiber-filled materials. The usable sliced region includes the active printer profile's exclusions and process settings; the nominal cube is not a promise that a 256 mm part can be printed with a brim. [S1, S2]

Recommended first-build part envelope is **220 × 220 mm or smaller** in XY, with 8–10 mm brim allowance for large ABS parts. A 150 mm wheel or 75 mm caster fits comfortably. The final slicer must verify actual exclusion regions, brim separation and plate occupancy; no such slicer verification is asserted here.

### Grade-specific starting settings

| Grade | Manufacturer range / preparation | Proposed initial process, requiring coupon calibration |
|---|---|---|
| Bambu ABS | Nozzle 240–270°C; bed 80–100°C; dry 80°C for 8 h; sealed storage below 20% RH. Manufacturer warns about large-part warping. [S3] | Installed Bambu ABS/P1S profile, textured or smooth PEI with suitable release/adhesion layer, 0.4 mm nozzle, 0.20 mm layers, enclosed printer. Use 6 walls and local solid screw bosses for cores; slower outer walls. Do not use maximum advertised speed as a structural process specification. |
| Bambu TPU 95A HF | Nozzle 220–240°C; bed 30–35°C with glue; dry 70°C for 8 h; below 20% RH. Manufacturer supports 0.4 mm stainless and 0.4/0.6/0.8 mm hardened nozzles, and excludes AMS/AMS lite. [S4] | External spool or compatible dry-box feed bypassing AMS. Installed grade-specific TPU profile, 0.4 mm nozzle, 0.20 mm layers; start at the profile's volumetric limit and reduce if feed slips or surface flow is inconsistent. Tire annulus should use continuous perimeters/solid load paths rather than unvalidated sparse lattice. |
| Bambu ASA-CF, optional | Nozzle 250–280°C; bed 80–100°C; dry 80°C for 8 h; hardened 0.4/0.6/0.8 mm nozzle, **0.6 mm recommended**; stainless nozzles not recommended. [S5] | Fit hardened extruder gears plus P1-series hardened hot end. Select the matching 0.6 mm printer and ASA-CF profiles. Recalibrate dimensions, flow and strength; do not reuse ABS shrinkage compensation. |

No brand-independent “ABS shrinkage factor” is selected. Print a keyed tire coupon, bearing-seat coupon, hole ladder and insert coupon using the real spool and process. Record the measured deviations before adjusting CAD. The manufacturer mechanical coupon data do not directly establish a printed wheel's strength. Bambu reports ABS HDT 87°C and XY flexural modulus about 1.88 GPa, while ASA-CF is about 3.74 GPa with substantially lower XY impact strength than unfilled ASA. These are comparison data, not allowable design stresses or safe service temperatures. [S3, S5]

ABS/ASA printing requires the manufacturer's ventilation precautions. The P1S enclosure and carbon filter do not justify placing the printer in occupied unventilated space. This is a manufacturing requirement of the selected materials. [S2, S3, S5]

## Chassis architecture proposal

A small hybrid chassis avoids making untested printed joints carry the entire persistent 10 kg payload. Use two continuous 20 × 20 mm aluminum longitudinal members plus crossmembers, with purchased metal corner brackets and T-nuts. Printed quarter-deck panels, battery cradle, cable channels, covers and bumper pieces can remain individually replaceable and printable. Both robots share the rear drive modules, rails, electronics and payload deck; only the front caster plate arrangement changes.

MISUMI HFS5/NFS5-2020 is one documented option. The manufacturer's section/load guide lists a 20 × 20 mm section with second moment of area 0.74 × 10^4 mm^4 and defines its listed load guideline by deflection equal to span/1000 under a simply supported center load. Do not apply that section value to arbitrary Amazon “2020” extrusion: geometry and alloy differ. [S6]

For a conservative preliminary beam check, using that section, aluminum E = 69,000 N/mm² as an engineering assumption, two 400 mm simply supported members sharing a 196.2 N robot load would each see 98.1 N. The center-load deflection formula PL³/(48EI) gives about 0.256 mm per member. Maximum nominal bending stress PL/(4Z), with Z = I/10 = 740 mm³, is about 13.3 MPa. This calculation excludes joint slip, local slot failure, torsion, actual load distribution and impact; it is not a payload certification. Purchased metal joints and a static proof test remain necessary.

Bolted construction should use metal-to-metal joints for drive reaction, caster brackets and payload support. For printed accessory joints, use captive nuts or through bolts with large washers and, where preload could crush plastic, metal compression sleeves. Heat-set inserts are suitable for removable covers if tested for the actual hole geometry and grade. They are not the default primary wheel or caster load path. Avoid tightening a metal fastener to a generic steel-joint torque when the clamped stack contains unsupported ABS. Set the commissioning torque from the tested stack, then use witness marks and recheck after thermal cycling.

## Packaging and support geometry — proposal only

For feasibility, one packaging proposal uses rear drive wheel centers at x = 80 mm, y = ±200 mm; 150 mm diameter, 40 mm tire width; front caster pivot x = 400 mm, y = 0 for A and y = ±140 mm for B. The front caster wheel below has 29 mm trail. A 490 × 460 mm bumper envelope could contain the wheels and caster sweep, but the actual CAD must establish all extents including bolts and bumpers. Do not combine this illustrative coordinate convention with the final model without translating it.

The rear wheel tires would span x = 5…155 mm and y = ±180…±220 mm. The caster wheel's full horizontal sweep radius is **sqrt((trail + wheel radius)² + (width/2)²)**; it is not just the wheel radius or the pivot-to-axle trail. For 75 × 25 mm wheels and 29 mm trail, the bounding-circle radius is 67.665 mm. Provisionally reserve 70 mm; independently check the fork, axle ends, bolt heads and any brake lever. A caster pivot at x = 400 mm therefore sweeps approximately x = 332.335…467.665 mm before the provisional clearance allowance.

The caster support point also moves by the trail. Swept footprint and stability are different checks: stability uses the instantaneous floor contact points, not the full swept circles. Both must be checked over 0–360° caster orientations.

UGV A is statically determinate on its three wheel contacts but has a triangular support polygon. Its lateral margin reduces rapidly as the payload moves forward toward the single caster. UGV B has a broader nominal front support polygon, but rigid four-point contact is sensitive to floor/chassis non-planarity; equal caster loads cannot simply be assumed. Measure all wheel loads, set caster height with shims and verify neither drive wheel unloads. On imperfect floors, use deliberately designed small compliance with travel stops or restrict the route. A free rocker changes the force path and cannot automatically claim the full four-corner rigid support-polygon margin.

For a contact polygon with rear axle at x = 0, half-track a, front center at x = L and combined CG (x,y,h), nominal A side-edge distance at y = 0 is a(L-x)/sqrt(L²+a²). Any horizontal acceleration causes the effective gravity projection to move by h*a_horizontal/g; a slope contributes h*tan(theta). Require that shifted point to remain inside the actual polygon with a stated margin. Payload-only CG is insufficient: battery, motors and structure must be included. These formulas do not cover curb impact or sliding. Run the final calculation using the frozen geometry and measured mass/CG.

## Purchased caster interface

**Candidate donor: Blickle LPA-VPA 75G**, without brake. Published interface: [S7]

| Parameter | Verified vendor value |
|---|---:|
| OEM wheel diameter | 75 mm |
| OEM tread width | 25 mm |
| Overall caster height | 100 mm |
| Trail/offset | 29 mm |
| Top plate | 60 × 60 mm |
| Plate hole spacing | 38 × 38 / 48 × 48 mm |
| Mounting hole diameter | 6.2 mm |
| OEM VPA 75/8G axle bore | 8 mm |
| OEM VPA 75/8G hub length | 29.5 mm |
| Original complete caster rating | 60 kg at 3 km/h, original wheel only |

The steel swivel head uses double ball bearings. [S8] The original caster's 60 kg rating **does not transfer to the modified printed wheel**. Confirm availability and price with a US supplier. Before finalizing the replacement wheel, physically verify that its axle is removable without destroying the fork, the true fork gap, axle shank/shoulder diameter, bearing shoulder length and clearances. These are unresolved measurements, not verified drawing dimensions.

A replacement core could accept two SKF 608-2RSH bearings, **8 × 22 × 7 mm**. SKF publishes basic dynamic/static ratings of 3450/1370 N for this bearing family. [S9] Those numbers cover the bearing under its defined conditions; the printed bearing seat, fork, axle and spacer remain separate limits. Set the two outer-ring shoulders and a metal inner-ring spacer to agree dimensionally. Clamping the axle must preload the metal inner rings/spacer and must not squeeze the rolling seals or lock the wheel. Use steel washers/spacers sized to touch inner rings only. Any generic “608” substitution must retain the required dimensions and adequate known quality.

One feasible geometry is a 25 mm-wide tire and a 29.5 mm hub stack; two 7 mm bearings then leave a nominal 15.5 mm between inner rings if the bearing outer faces are flush with that stack. This is **not a purchased spacer specification until actual fork and bearing shoulders are measured**.

## Drive wheel load path and purchased shaft hardware

Do not infer a motor's allowed overhung wheel load from its torque rating. A torque-only drive can use an independent steel wheel shaft with two bearings tied to metal structure; a compliant shaft coupling then transmits torque while accommodating assembly misalignment. Rigidly adding two bearings to a gearbox output with a rigid coupler may create an overconstrained shaft assembly. A belt alternative separates the wheel radial load but puts its own tension load into the motor bearings.

Current documented goBILDA candidates:

| Part | Observed price | Interface / reason | Remaining limit |
|---|---:|---|---|
| 1622-0032-0012 heavy-duty 12 mm flange bearing block | $9.99 each | Aluminum housing, sealed steel bearing, 32 mm mounting-hole separation, M4 hardware; 50 g; STEP and PDF available. [S10] | Published page does not give a numerical permissible assembled load. Verify full drawing and mounting substrate; do not substitute a catalog adjective for a rating. |
| 1310-0016-4012 Hyper Hub, 12 mm REX bore | $7.99 each | Positive-profile drive on matching REX shaft; dual pinch bolts; 25 g; STEP/drawing available. [S11] | Pinch torque and exact bolt pattern must follow its drawing/assembly guidance. It is not interchangeable with a 12 mm round shaft. |
| 2102-0012-0100 stainless REX shaft | $4.99 each | 100 mm length; 81 g; vendor STEP. [S12] | Some older shaft lengths are being replaced; confirm stock and use actual stack length. |
| 1301-0016-0012 round 12 mm clamping hub | $6.99 each | 16 mm square pattern, M4 pinch bolt, aluminum, 10 g; STEP/drawing. [S13] | Friction grip requires torque/slip verification. Use with round shaft only unless vendor specifically permits otherwise. |

The REX profile is a clipped hex that can pass through a round bearing while providing positive drive to profile-matched hubs. [S14] Use the native STEP for the profile; a generic regular 12 mm hex is not equivalent.

As a scale check, a 100 N wheel reaction acting 35 mm outside the nearest bearing on a 12 mm solid round steel shaft creates a 3.5 N·m bending moment. The elementary bending stress 32M/(pi*d³) is 20.6 MPa; with two bearing centers 40 mm apart, static bearing reactions would be +187.5 N at the outer bearing and -87.5 N at the inner bearing. This is only a preliminary rigid shaft calculation. It excludes stress concentrations, fatigue, braking side loads, shaft flats and impact. REX is not a solid round section, so its exact section properties must be used for final strength claims.

### AK45-10 V3.0 assessment

The drivetrain researcher independently selected this actuator as a candidate. The current manufacturer page confirms 53 mm diameter, 45.2 mm body length, and dual encoders; the older AK45-10 has a different 43 mm length and single encoder, so the drawings cannot be interchanged. [S15, S16]

Manufacturer data list bearing basic dynamic/static values Cr = 2810 N and Cor = 2760 N. No permissible complete-actuator overhung moment or combined axial/radial loading envelope was found. These bearing catalog values are **not an allowable wheel cantilever load**. A direct wheel flange therefore requires written vendor load confirmation and physical testing at the actual tire contact offset. Independent support remains the conservative design alternative.

The drivetrain researcher visually inspected the current drawing: output register Ø37 × 1 mm, output mounting described as 3 × M2.5 × 6 on Ø27 mm PCD, housing/front 6 × M2.5 × 5 on Ø47.5 mm PCD and rear 4 × M2.5 × 5 on Ø47 mm PCD. The output drawing shows multiple circles with ambiguous angular interpretation; use the vendor STEP and confirm the actual tapped-hole positions. These reported dimensions are coordination notes pending direct CAD verification here. Threads must not be bottomed by an overlength screw. A small printed M2.5 flange must spread load into the wheel web and needs heat/creep testing.

## Printed wheel construction proposal

### Drive wheel — candidate parameter set

| Dimension | Starting value | Status |
|---|---:|---|
| Tire outside diameter | 150 mm | Design proposal |
| Tire axial width | 40 mm | Design proposal; retainers add to total wheel width |
| ABS barrel radius | 63 mm | Design proposal |
| Axial key count | 12 | Design proposal |
| ABS key height / tip radius | 3 mm / 66 mm | Must be actual protruding geometry |
| Key tangential width | 8 mm | Check key root fillets and tire groove clearance |
| TPU nominal bore radius | 63.3 mm | Provisional 0.3 mm radial clearance |
| Groove depth endpoint | 66.3 mm radius | Provisional radial clearance |
| Tire tread cuts | 1 mm deep maximum | Minimum root radius 74 mm |
| TPU under deepest groove to tread root | 7.7 mm minimum | Pure nominal-geometry result |
| Retention flange outside diameter | 138 mm | Design proposal |
| Key-root fillet | ~1 mm | Preserve engagement width |

Use one integral rigid flange and a removable bolted flange. Straight axial keys permit sliding the tire on and off after removing the flange; no adhesive bond between ABS and TPU is assumed. Leave a slight measured axial clearance so the flanges retain the tire without excessive permanent squeeze. Tire retention fasteners should clamp the rigid core stack, not depend on TPU compression. Use captive/through metal nuts where practical. Keep the bolt circle sufficiently far from the motor/shaft hub holes and reserve tool access.

A broad web with six or eight rounded triangular openings is easier to inspect than many thin spokes. Use substantial hub-to-rim ribs and smooth load-path transitions. Avoid sharp spoke roots. Final thicknesses should be selected from wheel load calculations and tested; visual appearance alone is not proof of strength. A printed hub should bolt to a purchased metal hub or actuator flange rather than grip a motor shaft with a printed set screw.

For the caster, a starting wheel is Ø75 × 25 mm with ABS barrel radius29 mm, keys2 mm tall, TPU bore radius29.25 mm, groove radius31.25 mm and ≤0.6 mm tread depth. Nominal remaining TPU at the deepest key is 36.9−31.25 = 5.65 mm. Keep flange/body surfaces within the measured fork and hub stack. The rolling tread can have a mild crown/rounded shoulders to reduce swivel scrub. Do not put aggressive axial tire flanges against fork legs.

### Tread tradeoffs

Indoor tires benefit from a large continuous rolling contact area. Proposed tread uses shallow, separated diagonal sipes or staggered chevrons with broad lands, rounded shoulders, no tall blocks and no full-width repeated transverse bars. The shallow channels make the surface geometry purposeful and may help tolerate small dust films, but they do not establish a known traction coefficient. Deep lugs reduce smooth-floor contact area, create repeated impacts and noise, add steering drag and can tear where their roots cross print layers. A wider drive tire distributes load but increases turning scrub. Caster tread should be narrower/crowned to turn readily; its smaller diameter remains the limiting threshold wheel.

All traction and rolling resistance values must be treated as estimates until a loaded pull-force test and restrained torque test are performed on the intended floor. Test seams, wheel roundness, tire slip, contact patches and wear. TPU creep can create a flat spot during long storage; relieve wheel load if the loaded storage test shows unacceptable set.

### Identification and print orientation

Model a small raised or recessed part number on each printed part, on a non-mating flat face. Starting text height 4–5 mm, stroke ≥0.8 mm, relief/depth 0.4–0.6 mm; verify actual toolpaths with the selected nozzle. Keep marks off bearing seats, tire tread, shaft registers, washer seats and thin structural webs. Use the same ID in CAD component names, exported mesh names, Bambu plate labels and workbook.

Print wheel cores with axis vertical so bores and tire keys have continuous perimeters. Print tire rings flat and separately; split the rigid retention geometry to avoid trapped supports. Flat deck quadrants can carry downward ribs, with support-free slopes where possible. Bearing seats should be oriented for roundness and inspected; do not hammer bearings into a brittle or undersized printed seat. A split bearing carrier or vendor metal housing makes replacement and preload control easier.

## Verification and release gates

1. Compare purchased-interface CAD against drawings: mounting PCD/angles, screw thread depth, hub/register diameter, bearing widths and shaft profile.
2. Check each wheel's ABS core and TPU tire independently. Section them at key and valley angles. Confirm ABS keys have positive protrusion volume, TPU grooves remove the corresponding space, and minimum tread-root thickness remains above the deepest groove. Scope every CAD cut to its intended body. A subtract operation must not silently cut the wheel core or another occurrence.
3. Check paired core/tire in assembly with the intended fit clearance. Interference is only expected where a deliberately specified compliant fit requires it, and that fit must be proven by a coupon.
4. Inspect every STL for manifold closure, winding, duplicate/degenerate triangles, unit scale, disconnected islands and real build-volume fit. Mesh checks cannot prove fit or load capacity.
5. Sweep casters fully, including bolt heads and fork corners. Check cable loops and bumper flex space. Run stability against moving contact points separately.
6. Confirm complete bearing/axle stack dimensions, bearing shoulder support, spacer length, retained fastener engagement and access for tools. Tighten the axle and confirm free rolling.
7. Run slicer verification on each saved native P1S plate. Inspect brim/support regions, exclusion zones, thin walls, all toolpaths and color/part labels. Material/time values are not available until successfully sliced.
8. Physically test fit coupons, an individual drive wheel, an individual caster and one structural joint before the full set. Then conduct staged static load, restrained drive, braking, E-stop, thermal and endurance tests under the final operating limits.

## Source register

All accessed **2026-09-27**. Text summaries distinguish manufacturer specifications from proposed design values. Web availability does not guarantee stock or shipment.

- **S1 — Bambu P1S current quick-start technical specifications:** https://cdn1.bambulab.com/documentation/quick-start-59b0cefdc0fc4/P1S/English%20version-Quick%20Start%20Guide%20for%20P1S.pdf
- **S2 — Bambu P1 series manufacturer page; enclosure and upgrade guidance:** https://bambulab.com/en-us/p1p
- **S3 — Bambu ABS manufacturer US listing, starting price $19.99/kg shown:** https://us.store.bambulab.com/collections/all-filaments/products/abs-filament
- **S4 — Bambu TPU 95A HF manufacturer grade and settings; US price not verified:** https://eu.store.bambulab.com/en-dk/products/tpu-95a-hf
- **S5 — Bambu ASA-CF manufacturer settings and comparison:** https://uk.store.bambulab.com/collections/asa/products/asa-cf ; manufacturer TDS https://store.bblcdn.eu/s8/default/13e1f0d45aba4c329dd1172bb9d223f2/Bambus_ASA-CF_Technical_Data_Sheet.pdf
- **S6 — MISUMI extrusion load guideline and section values:** https://th.misumi-ec.com/en/pdf/fa/2014/p2_513_519_521_523_525.pdf ; US material/section catalog https://us.misumi-ec.com/pdf/fa/2019/2019_US_2884.pdf
- **S7 — Blickle light-duty caster/wheel dimensional catalog:** https://www.blickle.com/-/media/project/blickle/global-web/service/mediathek/katalogkapitel/pdf-dokumente/en/g16-chapter-1.pdf?fh=3af1ecb077faa56c2542d989f07edc02 ; current manufacturer series page https://www.blickle.com/wheels-castors/standard-range/light-duty-castors/light-duty-castors-vpa-series
- **S8 — Blickle swivel bracket construction:** https://www.blickle.com/guide/bracket-types
- **S9 — SKF bearing dimensions and basic ratings:** https://cdn.skfmediahub.skf.com/api/public/09468794f5d8f85a/pdf_preview_medium/09468794f5d8f85a_pdf_preview_medium.pdf ; English catalog https://www.skf.com/binaries/pub12/Images/0901d196807026e8-100-700_SKF_bearings_and_mounted_products_2018_tcm_12-314117.pdf
- **S10 — goBILDA heavy-duty flange block:** https://www.gobilda.com/12mm-bore-heavy-duty-flange-mount-bearing-pillow-block/ ; drawing https://www.gobilda.com/content/spec_sheets/1622-0032-0012_spec-sheet.pdf
- **S11 — goBILDA 12 mm REX Hyper Hub:** https://www.gobilda.com/1310-series-hyper-hub-12mm-rex-bore/
- **S12 — goBILDA stainless REX 100 mm shaft:** https://www.gobilda.com/12mm-rex-shaft-stainless-steel-100mm-length/
- **S13 — goBILDA round 12 mm clamping hub:** https://www.gobilda.com/1301-series-clamping-hub-12mm-bore/ ; drawing https://www.gobilda.com/content/spec_sheets/1301-0016-0012_spec-sheet.pdf
- **S14 — goBILDA REX profile explanation:** https://www.gobilda.com/stainless-steel-rex-shafting/
- **S15 — CubeMars AK45-10 V3.0 current manufacturer page:** https://www.cubemars.com/product/ak45-10-v3-0-kv75-robotic-actuator.html
- **S16 — CubeMars older AK45-10 manufacturer page, for revision distinction only:** https://www.cubemars.com/product/AK45-10-robotic-actuatuor.html

## Work record

- Working directory checked with `pwd`; it is the user-supplied UGV project root.
- `git rev-parse --show-toplevel` and `git status --short` both reported that this root is not a Git repository. No Git initialization or use of an older repository was performed.
- Read current `PROJECT_STATE.md`, searched fresh-folder paths, researched primary manufacturer documentation with web tools.
- File created: `UGV_Fresh_2026-09-27/research/materials_mechanics.md`.
- Checks: arithmetic and interface consistency reviewed; no CAD, mesh, slicer or physical test completed by this research subtask.
- Next: freeze geometry and operating envelope; verify current actuator CAD; choose direct-flange vs independently supported shaft with explicit load-path justification; calculate both stability polygons and exact swept extents; resolve caster sample measurements; generate and inspect fit coupons before full printing.

## Independent wheel mesh audit — development export, 2026-09-27

The six exported wheel components (101–103 and 111–113) were independently read as STL triangle data. `verification/audit_wheels.py` records the SHA-256 of each input in `verification/wheel_audit.json`; rerun it after any geometry change. It does not repair, rescale, move or otherwise alter these meshes.

The inspected versions each have one connected component, two incident faces per merged edge, consistent triangle winding, positive signed volume, and no duplicate or degenerate triangles. All fit a conservative 236 mm XY square with a 10 mm nominal brim allowance on the P1S's 256 mm plate. That box check does not replace the actual printer-profile exclusion or brim/path check in Bambu Studio.

Independent section rays verify twelve drive keys reaching radius 66.00 mm from the nominal 63 mm barrel, with matching TPU groove boundaries at radius 66.30 mm. The caster has eight keys reaching radius 32.00 mm from the 30 mm barrel and matching groove boundaries at radius 32.30 mm. Actual sampled minimum core/tire radial clearances are approximately 0.268 mm drive and 0.285 mm caster, influenced by triangulation and key-corner geometry. Rounded shoulders reduce the sampled minimum radial TPU thickness to approximately 7.142 mm for the drive tire and 4.101 mm for the caster tire; the earlier 7.7 mm drive figure applies only to an unrounded nominal tread section. No sampled positive-volume overlap was found between core, tire and flange. These are sampled checks, not an exhaustive solid-body collision proof or a strength result.

`verification/wheel_mesh_sections.png` shows sections drawn from the actual STL triangles at local Z = 10.123 mm. The purpose is to expose protruding rigid keys and matching flexible grooves independently of the Fusion feature tree. Axial translations required to place individual parts on the build plate are recorded in the audit report; retaining assembled-coordinate STL positions is intentional for the inspection step.

Remaining wheel hardware gates:

- The caster's 28.5 mm printed width is 1 mm narrower than the donor's published 29.5 mm OEM hub width. Begin with 0.5 mm inner-race shims each side only after measuring actual fork gap and axle stack.
- Caster tire-retaining screw heads and nuts must be recessed inside the allowed wheel width; ordinary external hardware can collide with the fork. Exact pockets and screw lengths must follow the final CAD revision.
- Bearing seats at nominal diameter 22.2 mm are provisional coupon values. They do not establish a retained outer-race fit. Use a physically validated interference fit or positive outer-race retainers that clear the rotating inner race and seals. The axle clamps inner races and an accurately faced spacer; it must not squeeze the printed wheel or apply uncontrolled bearing preload.
- Drive retaining fastener heads, nuts and protruding threads increase the nominal 472 mm width. Their actual ends must be included in the final swept footprint.
- The same meshes have not been physically printed, load tested, thermally cycled, or evaluated for tire slip, traction, balance or fatigue.

## Caster axle evidence

Blickle's manufacturer-authored catalog describes the LPA/BPA and LKPA/BKPA VPA family as having a bolted wheel axle (catalog page 96, hosted by its supplier at <https://www.douglasequipment.com/PDFs/Blickle.pdf>). The current manufacturer range table confirms the selected LPA-VPA 75G dimensions at <https://www.blickle.us/en-us/wheels-casters/standard-range/small-caster-wheels/small-caster-wheels-vpa-series>. This supports a removable donor-axle concept rather than drilling out a rivet. The older catalog is family evidence, not confirmation of the exact delivered axle grip or fastener revision. Measure the supplied G variant's smooth shank diameter, internal fork gap, shoulder length, bearing-spacer stack and bolt/nut envelope before releasing the full caster wheel set.

## Final support-mount proposal and procurement input

`research/mechanical_BOM.json` contains only the selected round-shaft architecture and explicit allowances; it excludes the superseded REX option. It separates robot quantities A/B from shared equipment and records observed prices versus estimates. It includes two machined adapters, two motor L brackets (703), four channel hangers (704), purchased supports/couplings, caster donors, bearing/spacer hardware, filament spool allowances and assembly tools. Final structural baseplate and caster mounting/backing plates remain the assembly author's separate entries. Fabrication allowances are not supplier quotes.

The 704 hanger proposal is machined 6061-T6 aluminum, 12 mm along X, 56 mm along Y and 35 mm high, with a 48.4 mm-wide bottom slot 18 mm deep. Two per side sit 32 mm before/after the axle center, leaving 6 mm nominal X clearance to the 40 mm bearing housings. An M4 crossbolt passes through the channel's upper hole row. The slot has a nominal 2 mm gap above the channel, so the fastener carries vertical load unless a measured metal shim establishes top contact. For the vertical M5 mounting hole, 10 mm usable thread with a 12 mm drill depth is preferable to a 15 mm blind thread that leaves little material over the slot and can be breached by a drill point. Confirm this in the actual machining drawing.

The 703 motor bracket proposal has a 90 mm-wide, 6 mm-thick vertical plate 86 mm high and a 110 × 36 × 6 mm top foot. Six M3 clearance holes on a 68 mm PCD fit around a 52 mm central clearance hole. The 6 mm bracket plus a 0.5 mm washer with an M3 × 12 screw gives 5.5 mm nominal engagement in the actuator's stated 6 mm housing thread depth. This requires the correct housing face and exact vendor STEP placement. Foot mounting-hole centers 48 mm from the X centerline have 7 mm outer-edge distance and 6 mm distance to the proposed base relief edge; local plate bending and edge ligaments need inspection and proof testing. The predicted ground clearance to this bracket is 35 mm.

### Caster wheel7 correction — positive bearing retention

The latest wheel7 design supersedes the earlier open bearing seats and external fastener proposal. The rigid core has a 1 mm rear retaining lip with 20 mm inside diameter at Z = 0…1 mm; its main bearing bore is nominally 22.2 mm diameter. The removable flange spans Z = 24.5…28.5 mm and has a matching 20 mm inside-diameter front lip at Z = 27.5…28.5 mm. Each lip overlaps a 22 mm bearing outer race by 1 mm radially. Verify it contacts the outer race face and clears the seal.

Two 608 bearings occupy Z = 1…8 and 20.5…27.5 mm. A separately fabricated metal outer-race sleeve, 22 mm OD × 18 mm ID × 12.5 mm long, and an inner-race spacer, 12 mm OD × 8.2 mm ID × 12.5 mm long, establish the spacing. Both require square, parallel ends and matched lengths; actual bearing free play and the printed capture distance must be measured to avoid unwanted preload. The continuous core bore allows insertion of both bearings and spacers from the removable-flange side. Outside the bearing inner races, 1.5 mm-long spacers on each side extend through the lips to give a nominal 29.5 mm clamped axle stack. These replace the former 0.5 mm shim proposal.

Four M3 × 25 countersunk screws enter from the front, flush at Z = 28.5 mm. Four DIN 562 M3 square nuts, nominally 2 mm thick, sit inside accessible 5.8 mm square rear pockets at Z = 4…6 mm; each screw tip reaches Z = 3.5 mm, providing full nut engagement and 0.5 mm internal projection. The 6.6 mm countersink has 1.6 mm depth in a 4 mm flange, leaving 2.4 mm beneath it. Confirm actual purchased screw head and nut dimensions. Fasteners stay inside the printed 28.5 mm wheel width. Tire width is reduced to 21.9 mm (Z = 2.3…24.2 mm), with rounded shoulders and eight keys retained. Physical contact patch, rolling resistance, shim fit and fork movement still require testing.

### Critical actuator STEP correction — mounting datum and adapter registration

A subsequent independent analysis by the drivetrain researcher resolved the actual AK60 vendor STEP surfaces: output mounting face Z = −15.5 mm; fixed housing front mounting face Z = −14 mm; fixed rear mounting face Z = +15.5 mm; driver rear Z = +27.5 mm. Translating the output face to world Y = 77 mm places the fixed front housing mounting face at **Y = 75.5 mm**, not the earlier proposed 65 mm. The motor bracket and foot must be relocated using this corrected datum before a machining release. The bracket's 52 mm central opening clears the approximately 49 mm fixed disc nominally, but the full bracket/adapter envelope must be checked in the revised assembly.

The nominal 25 mm output cylinder does **not** project beyond the output mounting face as a conventional locating pilot: its cylindrical surface begins behind the leading chamfer, near STEP Z = −15 mm. Consequently, an ordinary 25 mm recess in the adapter's motor-facing plane at world Y = 77 mm cannot engage a projecting pilot. The adapter must instead use the manufacturer's 3 mm locating holes with their exact coordinates/depth and suitable fitted pins, or an independently checked shallow locating skirt. Only about 0.5 mm lies between the output face and adjacent fixed disc, so a skirt cannot be assumed safe. The earlier 25 mm recess proposal is rejected. `mechanical_BOM.json` marks the adapter and bracket as revised machining hold points; no precise adapter drawing is released on the basis of the earlier interpretation.

### Wheel torque-transfer screening

At 3 N·m output and nominal 63 mm key-root radius, total tangential force is 47.6 N. If one drive key temporarily takes all torque because of clearance, an 8 mm tangential width over 39.4 mm axial engagement gives nominal root shear of 0.151 MPa. Its approximately 3 × 39.4 mm side-contact area gives nominal TPU contact pressure of 0.403 MPa. These are average stresses from ideal geometry, without root concentration, print defects, flexible contact, impact, temperature or creep; no allowable stress or safety factor is inferred. Test a single-key coupon and assembled tire slip in both directions before increasing current.

At the metal hub, four M4 fasteners lie on a 16 mm square, or 11.314 mm radius. A 3 N·m torque equally shared gives about 66.3 N tangential force per fastener. Nominal projected bearing area of a 4 mm bolt against an 8 mm web gives about 2.07 MPa in the ABS, increasing to 8.29 MPa if clearance initially puts the entire load on one fastener. Metal-hub friction and pilot contact change that distribution. The 14.3 mm pilot pocket leaves a minimum approximately 1.96 mm ligament beside a 4.4 mm bolt clearance hole over the first 2.2 mm depth; the remaining 5.8 mm web has a 12.6 mm bore and about 2.81 mm ligament. These dimensions require a load-spreading washer arrangement and restrained torque/creep testing. They are not permission to tighten the joint to the bolt's generic metal-joint torque.

### Final support revision and outsourced fabrication — 2026-09-27

The user has confirmed 0.5 m/s, a two-hour runtime target, a centered 280 × 240 × 150 mm payload, and smooth floors. The user can purchase aluminum components but does not own a CNC machine. Parts 703, 704, 705, 709 and 710 must therefore be purchased from an outside machining supplier. Their allowances are not quotations. Xometry currently offers aluminum 6061 CNC machining and accepts STEP with supporting drawings for quotes: <https://www.xometry.com/capabilities/cnc-machining-service/cnc-aluminum/> and <https://www.xometry.com/capabilities/cnc-machining-service/precision-cnc-machining/>. Accessed 2026-09-27. No file was submitted to a supplier and no order was placed. The precision adapter requires a drawing specifying concentricity, face runout, dowel position, fit and usable threads; a general machining tolerance alone is inadequate for the coupling's alignment requirement.

The original two lower longitudinal 2020 members collided with the channel hangers and were removed. Three lower crossmembers now span 340 mm. The 3 mm lower aluminum sheet alone was screened as a 56 mm-wide strip over a 190 mm support span: a 327 N hanger load gave 2.36–5.37 mm calculated maximum deflection, so that design was rejected. Final purchased stiffeners 709 and 710 are 169 × 48 × 16 mm 6061 bars above the floor, located at X = −179…−10 mm, Y = 132…180 mm and −180…−132 mm, Z = 121…137 mm. Each has four through anchors at X = −170/−20 mm and Y = ±140/±168 mm. These avoid the corner posts and support the two hanger mount points per side at X = −162/−98 mm, Y = ±156 mm.

The revised beam-strip calculation in `verification/stiffener_screen.md` uses a 150 mm support span, E = 69 GPa and 327 N applied at one hanger. The largest bar-only bending stress is 5.98 MPa and maximum deflection 0.0203 mm. A sensitivity calculation adds local support settlement through 10 mm of the 3 mm floor, using effective widths 48 and 24 mm; the resulting bar-plus-support displacement bound is 0.017–0.036 mm. This excludes holes, bolt slip, prying, frame compliance and differential movement of the motor feet. It does not prove the Ruland coupling's 0.08 mm parallel alignment limit. Verify relative motor/bearing alignment with a dial indicator under staged load; a direct common metal support is needed if the measured relative movement exceeds the manufacturer's limit. Gross bar-pair mass is 0.701 kg, approximately 0.688 kg after nominal holes and corner fillets. The $70 pair fabrication allowance is unquoted.

### Verified bearing flange and fastening stack

The goBILDA 1622-0032-0012 page explicitly identifies through holes and hex nut counterbores: <https://www.gobilda.com/12mm-bore-heavy-duty-flange-mount-bearing-pillow-block/>. Analytic surfaces in the saved manufacturer STEP establish mounting-hole radius 2.025 mm, unchamfered axial limits 0.125–2.375 mm, a 2.5 mm flange/pocket floor, and a 6.375 mm outer pocket-wall height from the mounting plane. The native purchased envelope was revised to provide pocket clearance; the actual hex pocket profile is simplified and must not be used to manufacture a substitute housing.

Choose sixteen M4 × 12 socket screws, sixteen 1 mm washers and sixteen DIN 934 M4 plain nuts of nominal height 3.2 mm. The stack is 1 + 2.5 + 2.5 + 3.2 = 9.2 mm, leaving 2.8 mm nominal thread projection. Insert the screws from the open channel and seat the nuts in the vendor's hex recesses. Use removable medium-strength threadlocker on the metal threads, subject to the manufacturer's fastening instructions. Measure the delivered nut flats, pocket engagement and driver access. The former M4 × 16 allowance is superseded.

Other frozen nominal fastener stacks are M3 × 12 plus 0.5 mm washer at the motor housing (5.5 mm engagement), DIN 7984 low-head M3 × 8 at adapter 705 (4.2 mm engagement, no washer), M4 × 65 across each 56 mm hanger, M5 × 30 through the 16 mm stiffener and 3 mm floor into each hanger (10 mm engagement), M5 × 30 through-anchor sets for the bars, and M5 × 20 for each 6 mm motor-bracket foot through the 3 mm floor. These are geometric engagement calculations, not tightening specifications. The purchased hardware dimensions, usable thread depths, thread runout and tool access remain physical inspection points.

### Native CAD corrections and verification boundary

Independent precise B-Rep inspection exposed an erroneous face-cut profile selection that removed the entire motor-bracket foot and hanger material while Fusion still reported healthy features. It was corrected by selecting only the newly drawn circular hole profiles and explicitly setting the participant body. Purchased vendor motor placement also required a persistent body move and explicit conversion from component coordinates to design coordinates; final precise bounds must be checked after every repair. Cached display bounding boxes are unsuitable for this audit because hidden bodies returned zero bounds. The audit uses root-context `preciseBoundingBox` values.

These corrections show why a healthy timeline is necessary but insufficient. Native geometry, mesh topology, slicer extrusion paths and physical performance are separate release checks. The final assembly owner must refresh manifests after the final native build and rerun the independent mesh audit on the final exports, preserving hashes. All outsourced parts and wheels remain unverified for actual load capacity and fit until their specified tests pass.

## 2026-10-01 finishing decisions and superseded interfaces

This entry supersedes earlier provisional frame-connector counts, plain mast collars, hollow mast, unsupported channel roof gap and resistor/guard fastening notes. Native execution is confirmed only by the corresponding revision manifests; prepared helper code alone is not execution evidence.

- **Frame:** eight [80/20 14059 gussets](https://8020.net/14059.html), observed $1.31 each. The [manufacturer drawing](https://8020.net/media/catalog/product/1/4/14059_dimensional.png) specifies18×18×18 mm,3 mm legs,2 mm ribs and5.3×7 mm slots centered10.5 mm from the heel. Sixteen [TNUTZ COMBO-020-B](https://www.tnutz.com/product/combo-020-b/) M5×8/nut sets, observed $0.60 each, match the selected TNUTZ6 mm slots. Combining the3 mm14059 grip with the matched TNUTZ screw/nut is a documented engineering inference; inspect actual depth. TNUTZ explicitly does not promise its nuts fit80/20 rails. Drawing-backed circular inscribed holes and hardware clearance envelopes are modeled; casting fillets and actual proprietary slot/nut shapes are omitted.
- **Post end joints:** the [TNUTZ EXM-2020 cross-section](https://www.tnutz.com/product/exm-2020/) has a5.48±0.20 mm center bore and the supplier offers M6×1×25 mm end taps. The previous M5-end-tap idea is rejected. Four106 mm posts receive both end taps, eight M6×40 screws/1.6 mm washers and nominal15.4 mm engagement. Two400 mm and three340 mm rails require ten outsourcedØ6.6 through-bores. Six upper and six lower M5×10/Tnut sets complete the floor/deck-to-rail connections. The manufacturing shop must confirm useful full thread length and nonbottoming fit.
- **Rear stiffener anchors:** retain the bar outline X−179…−10 because the rear posts begin at X−180. Rear bolts move to X−174. Eight closedØ9.5×6.2 recesses use [DIN433/ISO7092 small M5 washers](https://www.aspenfasteners.com/m5-din-433-iso-7092-metric-flat-washers-small-outside-diameter-steel-zinc-plated/) with OD8.64…9, ID5.3…5.48 and thickness0.9…1.1 mm. The0.25 mm pocket lip is not credited structurally. Remaining9.8 mm plate section and2.25 mm through-hole edge ligament have explicit nominal bearing/shear/preload sensitivity, not a certified joint rating.
- **Channel roof:** four separately cut12×48 mm aluminum shim pads fill the nominal2 mm gap. Measure each actual gap and fit without distorting shaft alignment. The upward-open channel supports each pad along two2.5 mm edges; nominal lower bearing area is60 mm². Tiny removable RTV dabs serve assembly retention only. The cross-bolts retain the channels. Neither adhesive strength nor a full48 mm lower contact face is assumed.
- **Resistors and guards:** [TE HSC100 drawing1625999 AH2](https://www.te.com/commerce/DocumentDelivery/DDEController?Action=srchrtrv&DocFormat=pdf&DocLang=English&DocNm=1625999&DocType=Customer+Drawing&PartCntxt=4-1625999-8) confirms fourØ4.4 holes on35×37 mm, maximum3.5 mm flange,65.5 mm housing length,87.5 mm terminal envelope and47.5×26 mm cross-section. The diagram was visually checked in a saved [TE series datasheet reproduced by its supplier](https://www.marutsu.co.jp/contents/shop/marutsu/datasheet/HSC10010RJ.pdf), with current critical dimensions cross-checked against the official drawing. Eight M4×16 bolts, paired0.8 mm washers and nylocks retain the two resistors. Four tabs per707 guard share eight heatplate anchors. To clear710 and the resistor nuts, eight10 mm metal spacers raise both assemblies:706 at147…150 mm, resistor at150…176 mm, guard roof202…203 mm. Existing seven16 mm spacers and one16 mm bar support remain; anchor bolts become M3×40. Lowest M4 tip138.3 mm clears the137 mm bar by1.3 mm nominally. The100×57×3 plate is **not** TE's specified standard100 W heatsink; pulse duty and all temperatures must be tested.
- **Mast/shelves:** two [Ruland FHT-MCL-20-AN face-mount collars](https://www.ruland.com/shaft-collars/mountable-shaft-collar/shaft-collars-with-face-holes/shaft-collars-with-threaded-face-holes.html?p=5), observed $55.06 each, replace the unfastened plain collars. The [manufacturer specification](https://docs.rs-online.com/0edf/A700000014020736.pdf) gives20 mm bore,40 mm body OD,15 mm width,47.4 mm maximum hardware clearance and two M6 face holes30.51 mm apart. Each shelf uses two M6×10 sockethead screws without washers,6 mm nominal engagement;10 mm maximum head OD clears the20 mm mast by0.255 mm nominally. Standard11/12 mm washers would intersect the mast and are explicitly excluded; actual full thread depth remains to inspect. To avoid applying the specified metal-collar torque to an unsupported1 mm wall tube, use an outsourced166 mm solid6061 mast finished to19.987…20.000 mm OD, matching Ruland's published recommended shaft tolerance. Add aØ3.4 cross-hole10 mm from the bottom and an M3×40 pin through151; the hose clamp does not provide the sole anti-lift/rotation path. Four M4×25 bolts attach151 through the deck and metal plate.
- **Sensor retention:** four200×2.5 mm nylon ties retain the UWB and LG290P boards with insulating contact strips; real connector, underside component and antenna contact zones must be measured before printing. Two300×4.8 mm UV-stabilized nylon ties secure the [Waveshare magnetic antenna](https://www.waveshare.com/product/gps-external-antenna-e.htm) to154 without crediting magnet attraction to ABS. Four integral9 mm pads clear the shelf bolt heads, raising the antenna to Z429…456 mm; tie top456.8 mm. The current [Qorvo datasheet](https://store.qorvo.com/datasheets/qorvo/dwm1001-devdatasheet-1.2.pdf) was inspected; the CAD65×45×15 board box remains a provisional keepout, not a newly verified outline or hole pattern.

All linked finishing sources were accessed2026-10-01. Costs for cut shims, drilled/finished mast, new metal tabs and commodity hardware are explicit allowances pending quotation, not current exact purchase prices. The separate structural BOM/workbook is authoritative for totals. The controlling structural sensitivity is30 kg gross and392.4 N on one hanger;10 kg payload remains unchanged and no physical capacity is claimed.
