# Requirements and decision log

Updated 2026-10-01. This project was developed independently; previous similar project files were not used. Manufacturer data establish purchased component specifications. Analytical checks, CAD checks, slicer results and physical tests are tracked separately. Access date for linked web sources is 2026-09-27 unless stated otherwise.

## Requirements register

| ID | Requirement or open question | Current interpretation | Evidence/status | Release action |
|---|---|---|---|---|
| R01 | Two rear wheels driven independently | Same two actuator/shaft modules on A and B | Selected architecture | Check polarity, encoder direction and independent current control |
| R02 | A has one front caster | Pivot x140, y0 mm | Provisional layout | Verify caster fork and full sweep |
| R03 | B has two front casters | Pivots x140, y±80 mm | Revised to improve stability with one front caster unloaded | Verify planarity/compliance and all wheel loads |
| R04 | Complete footprint ≤508×508 mm | Analytical complete-envelope allowance 458×490 mm after5 mm rearward mast shift, including antenna plate and wheel-retainer hardware | 50 mm length and18 mm total width reserve; final native sweep still required | Include fasteners, wiring, guards, caster sweep and deformation |
| R05 | 10 kg payload | A23.2–25.4kg/B23.5–26.0kg loaded estimate;30kg checking mass | Component range with estimated remaining hardware;22/25kg retained comparisons | Weigh parts and perform progressive static payload tests |
| R06 | Payload dimensions and attachment | Centered 280×240×150 mm payload | User confirmed dimensions and centered placement | Verify physical envelope and secure its attachment |
| R07 | Payload CG | Nominal 329 mm above ground if mass center is halfway up 150 mm payload on 254 mm deck | CG distribution unmeasured; complete CG assumed(-10,0,230) mm regardless of analytical mass case | Measure unloaded and loaded CG and actual payload mass distribution |
| R08 | Maximum speed | 0.5 m/s | User confirmed target | Enforce after staged control/braking tests |
| R09 | Acceleration and braking | 0.3 m/s² acceleration; 0.5 m/s² controlled deceleration | Engineering assumptions | Measure stops under load on actual floor |
| R10 | Runtime and duty cycle | Two-hour target;172.8 Wh planning energy | User confirmed target; duty cycle still unmeasured | Log representative average and peak power |
| R11 | Terrain | Smooth indoor floors | User confirmed | Measure floor friction, seams and caster scrub |
| R12 | Slope and thresholds | A: 5° analytical checking case; 3/5/10 mm lips are test cases | Operating ratings not established | Confirm terrain requirement; use ramps until tested |
| R13 | B contact stability | Smooth planar floors only until compliance verified | Three-contact margin38.62 mm atCGx−10;30.79 mm atCGx0 sensitivity | Measure four wheel contact/reaction and rocking |
| R14 | Budget | Original US$1,500 target is now a preference; user said limit is not important | Scope retained; complete totals in workbook | Obtain quotes, tax, freight and missing commodity prices |
| R15 | Budget exclusions | Pi and camera body excluded; mounts, wiring, cooling and power included | User requirement | Keep exclusions visibly separate |
| R16 | Shared costs | Chargers, tools, UWB anchors, optional RTK base separately reported | Workbook cost groups | Do not allocate shared equipment twice |
| R17 | P1S manufacture | Parts fit 256 mm build cube with actual brim/support/exclusion clearance | Six wheel plates sliced and checked; remaining plates in progress | Verify every final plate in P1S profile |
| R18 | Rigid/flexible wheels | ABS cores with removable TPU 95A HF tires | Material decision | Print one drive/caster sample set101–103/111–113 and test with actual hubs/bearings before repeats |
| R19 | TPU feed | External spool and dry filament | Manufacturer guidance; ordinary TPU excluded from AMS | Verify actual P1S feed path and profile |
| R20 | ASA-CF option | Optional covers only; requires hardened gears/hotend, preferably 0.6 mm | Not selected for current production parts | Do not substitute without new process/fit validation |
| R21 | Encoder feedback | AK60-6 V3.0 motor encoder, 21-bit magnetic | Manufacturer specification | Confirm actual revision, feedback scale and odometry |
| R22 | Motor current measured | Actuator current feedback plus separate battery INA260 | Manufacturer protocol | Calibrate polarity and compare measurements |
| R23 | Genuine torque/current loop | Command Iq using actuator servo current mode | Verified protocol; wheel torque remains estimated | Restrain wheel and calibrate current-to-torque both directions |
| R24 | Wheel torque relationship | T_output≈0.5994 Iq N·m; direct wheel torque minus losses | Vendor output coefficient | Do not multiply coefficient by six again |
| R25 | Preferred battery | Zeee 4S 10 Ah reference independently checked | Rejected for selected motor: 16.8 V full below 18 V minimum | Use protected 24 V alternative; confirm physical pack |
| R26 | Preferred ESP32-S3 | Referenced N16R8 clone retained provisionally | Board identity checked; clone drawing/schematic incomplete | Measure board, headers, USB access and pins |
| R27 | Battery protection | Protected Bioenno BLF-2410A plus fuses, disconnect and monitored bus | Component selection; system validation pending | Test sag, undervoltage, wiring temperature and BMS behavior |
| R28 | Emergency stop | Accessible dual-channel mushroom and monitored manual ARM control precharge/main relays | Architecture selected | Confirm no restart on release; measure power-off coast distance |
| R29 | Regeneration | Active clamp, external resistor and thermal monitoring | Selected clamp availability unresolved | Verify clamp when battery/BMS/contactor opens |
| R30 | Raspberry Pi 5 | Dedicated 5 V supply, PD advertisement, active cooler and service access | Components selected | Verify 5 A capability, ventilation and loaded voltage |
| R31 | ESP32-S3 control | Watchdog, CAN transceiver and hardwired stop supervision | Architecture selected | Firmware and restrained commissioning required |
| R32 | IMU | BNO085 with rigid alignment; SPI/UART preferred | Selected | Calibrate axes; assess motor magnetic interference |
| R33 | Outdoor RTK | LG290P receiver and multiband antenna | Selected | Verify corrections, sky view and antenna bias |
| R34 | Indoor localization | DWM1001-DEV tag plus four separate anchors | Selected | Survey anchors; measure coverage and error |
| R35 | Obstacle camera | OAK-D Lite fixed-focus reference | Camera cost excluded | Verify field of view, cable and stopping envelope |
| R36 | Mechanical load path | Metal chassis plates, purchased bearing supports and shaft | Selected | Do not transfer wheel load into motor flange |
| R37 | Printed part IDs | Modeled number equals filenames/workbook/manual IDs | CAD work in progress | Audit every exported part and plate manifest |
| R38 | Native editable Fusion | New Fusion project and parameter-driven assemblies | In progress | Save native projects and editable local archives |
| R39 | Export checks | Closed, oriented, nondegenerate, scaled meshes | Six wheel meshes audited; full-set audit in progress | Inspect every final mesh and compare to CAD |
| R40 | Wheel key geometry | Protruding ABS keys and matching TPU grooves; intended-body cuts | Six wheel meshes independently checked; final revision hashes must match | Independently section/export-check remaining material |
| R41 | Native Bambu projects | P1S plate layout and material profiles | Six wheel native projects checked; remaining plates in progress | Verify all extrusion paths, supports and exclusion zones |
| R42 | Service access | Removable battery, cooling, connectors, tool access | Layout requirement | Check removal and assembly order in CAD and on the physical assembly |
| R43 | Assembly tools | Metric assembly, alignment, measurement, crimping and electrical commissioning tools | Custom metalwork outsourced; hand-tool inventory unconfirmed | Separate purchased tools from robot hardware |
| R44 | Documentation | Workbook, illustrated manual, dimension/verification report | In progress | Cross-check quantities, IDs and verification wording |

## Decision log

| ID/date | Decision | Reason and evidence | Alternative/tradeoff | Remaining gate |
|---|---|---|---|---|
| D01 / 2026-09-27 | Start a new independent design in `UGV_Fresh_2026-09-27` | Explicit user requirement | No inheritance of previous designs | Preserve previous files |
| D02 / 2026-09-27 | Use AK60-6 V3.0 KV80 with integrated driver | True current loop and 18–52 V board range documented; motor torque/speed sufficient for assumptions | Pololu+MCP has lower thermal margin; ODrive+belt requires more parts; AK45 supply limits unresolved | Delivered revision, current calibration, thermal tests |
| D03 / 2026-09-27 | Replace preferred 4S pack with protected 24 V LiFePO4 | Preferred pack never reaches selected controller's 18 V minimum | Higher battery weight/cost | Pack dimensions, BMS and charging tests |
| D04 / 2026-09-27 | Carry wheel load on a separate 12 mm solid round stainless shaft | No permissible assembled actuator overhung load found | Added bearings, coupling and adapter fabrication | Shaft tolerance, alignment and axial restraint |
| D05 / 2026-09-27 | Round goBILDA shaft and round Hyper Hub; Ruland coupling | Fits published 12 mm round coupling interface | Earlier REX candidate not compatible with round coupling | Check 12.000–11.987 mm shaft tolerance |
| D06 / 2026-09-27 | Metal motor flange adapter and metal chassis load path | Avoid long-term ABS creep in motor/shaft alignment and payload path | Machining/fabrication quote needed | Verify locating holes, screw depth and adapter runout |
| D07 / 2026-09-27 | ABS structural wheel core, separate TPU 95A HF tire | Known P1S grades; replaceable tread and mechanical torque transfer | No co-print bond assumed; TPU rolling properties unknown | Fit, retention, creep, wear and traction tests |
| D08 / 2026-09-27 | Purchase metal caster fork/swivel and replace its wheel | Proven purchased swivel construction, fewer critical printed bearing interfaces | Purchased caster rating does not transfer to printed wheel | Fork gap, axle removability/stack and tire fit |
| D09 / 2026-09-27 | Keep B restricted to planar smooth floors initially | Revised y±80 caster pivots yield38.62 mm edge margin atCGx−10,z230; atCGx0 the5°+0.5 braking check still has−1.10 mm residual | Four-contact ideal margin is larger but not guaranteed by a rigid frame | Demonstrate compliance/contact or redesign suspension |
| D10 / 2026-09-27 | Raise payload deck to 254 mm for upright electronics and ventilation | Lower plate z118–121, upper plate 247–250+cover4; uprights 106 mm. Battery subsequently raised by D23 | Raises payload and complete CG; revised stability uses totalCGz230 | Reweigh/measure CG and verify battery removal |
| D11 / 2026-09-27 | Use end bumper strips only | Full side bumper at y190 would touch drive tire inner face | Rear tire-to-bumper gap only 5 mm | Verify actual tire/fastener tolerance and deflection |
| D12 / 2026-09-27 | Retain full hardware despite exceeding original target | User clarified budget limit is not important | No hidden omission of sensors, safety or fabrication | Report robot/shared/excluded totals and allowances separately |
| D13 / 2026-09-27 | Treat E-stop as traction isolation, not a specified brake | Power removal can coast; no fail-safe holding brake selected | Commanded deceleration needs functioning electronics | Measure both controlled stop and E-stop coast |
| D14 / 2026-09-27 | Release files with explicit verification status | Analytical or CAD success cannot establish physical load capacity | Full-set printing follows one complete drive/caster sample set and delivered-hardware measurements | Resolve blockers before operation |
| D15 /2026-09-27 | Correct actuator fixed-face datum and reject assumed projecting pilot | Analytic vendor STEP audit puts output at rawZ−15.5 and fixed frontZ−14,1.5 mm apart; Ø25 geometry does not project beyond mounting face | Adapter uses two locating holes that are178.074° apart in supplied STEP | Measure both centers and bore depth before machining |
| D16 /2026-09-27 | Remove lower longitudinal rails and reinforce lower plate with 709/710 bars | Native hanger interference and unfavorable 3 mm plate-only bending screen | Three 340 mm crossrails plus two 169×48×16 mm CNC6061 bars add fabrication and mass | Verify bar anchors, lower-plate stiffness and complete load path |
| D17 /2026-09-27 | Regulated 24 V controls with monitored manual reset and two precharge/main relays | Full battery 29.2 V unsuitable for continuous 24 V coil supply; basic latch does not reject held ARM | Dold relay, timer, regulator and second power relay increase cost; no welded-contact feedback | Verify exact terminal wiring, precharge, no-restart and relay-fault response |
| D18 /2026-09-27 | Separate stop-panel711 from printed bezel153 | Selected GCX controls permit 6 mm maximum panel thickness | Use 3 mm metal panel plus 3 mm ABS bezel and 12 mm posts | Confirm delivered control mounting range and nut engagement |
| D19 /2026-09-27 | Confirm speed, runtime and payload envelope; outsource all custom metalwork | User confirmed 0.5 m/s, two hours, centered 280×240×150 mm payload and smooth floors; can buy aluminum but cannot CNC at home | Custom parts must be quoted as finished outsourced pieces, with no CNC equipment charged | Obtain final drawings/quotes, inspect finished parts and measure actual CG |

| D20 /2026-09-27 | Mount SD50 directly to the lower plate and remove fabricated carrier 708 | Revised native layout uses two 6 mm M3 spacers; nominal screw intrusion 2.5 mm | Fewer fabricated parts; delivered converter maximum screw depth remains unknown | Measure mounting depth and verify isolation, airflow and cable access |

| D21 /2026-09-27 | Separate rated payload straps and narrower battery straps | NRS 60027.01.103 supplies two25.4 mm x4 ft straps, $15.95/pair, WLL500 lb; battery uses two19.05 mm x2 ft Strapworks STB-CAS-CSA-034 straps with padded side buckles | Payload slot width and battery buckle envelope need measurement; battery assembly WLL and configured price unavailable | Verify slot clearance, edge protection, buckle position and restrained pull tests |

| D22 /2026-09-27 | Move B front pivots inward from y±110 to y±80 mm | One-front-unloaded worst swivel margin improves27.86 to38.62 mm atCGx−10,z230, while four-contact margin changes119.98 to117.95 mm | Full R70 sweep cylinders retain20 mm separation; actual fork envelope and contact still unverified | Retain level/planar restriction and measureCG; atCGx0 combined5°+0.5 braking residual is−1.10 mm |
| D23 /2026-10-01 | Raise battery cradle and end stops7 mm | Native battery support revision adds four118×6×7 mm metal strips712 and four7 mm M4 spacers; battery is z130–219 | Only8 mm remains to center rail, about5 mm with assumed3 mm webbing; side buckles required | Check0.5 mm support-strip/foot gap, actual strap/connector size, loaded tray behavior and removal |
| D24 /2026-10-01 | Lower power cover onto94 mm posts | Lid z222–225 clears upper rail z227 by2 mm | Dold body headroom is only4 mm; fuse-holder bundle and wire-bend envelopes remain provisional | Dry-fit actual terminal routing, tools, fuse caps and lid harness before full printing or power |
| D25 /2026-10-01 | Raise a shared E-stop/ARM console on50 mm metal posts | Both controls pass3 mm metal711 plus3 mm printed153;110×65 mm panel, rear contacts end5 mm above deck | FourM4×75 through-bolts and service loops; metalworking outsourced | Verify screw engagement, reachable stop, contact-block tool approach and wire bends |
| D26 /2026-10-01 | Shift sensor mast5 mm rearward and define battery front-service sequence | Antenna plate now reachesx−238; removing front125 and both front141bumper halves opens horizontal battery path | Complete envelope allowance458×490 mm; service requires six fixing sets removed and reinstated | Verify actual cable-free withdrawal under upper front rail with8 mm nominal roof clearance |

| D27 /2026-10-01 | Complete metal frame with M6 end joints and eight purchased gussets | TNUTZ coreØ5.48±0.20 rules out M5 end taps; use supplier M6×1×25 end taps, eightM6×40/1.6mmwashers, eight80/20 14059 gussets with sixteenTNUTZ matchedM5×8 sets | Adds outsourced rail drilling/tapping; vendor exact-slot grip requires fit confirmation | Verify15.4mm nominal M6 engagement, slot-nut depth, diagonals and joint slip under load |
| D28 /2026-10-01 | Specify sixteen flush deck fastenings and capture ESP insulating supports on pins | DIN7991M4×16 heads fitØ8.4×2mm countersinks; underside washers/nylocks retain121. FourØ3×2mm pins and ties retain134/PCB stack without proud screw heads | Exact commodity allowances included; no ISO10642 substitution; ESP clone envelope still provisional | Check deck head seating, locking-thread engagement, USB/header access and ties clear all PCB components |
| D29 /2026-10-01 | Disclose unknown recurring correction/network fees separately | Optional self-hostedRTKbase$487.94 is one-time hardware; externalNTRIP subscription and cellular connectivity depend on region/provider | No unquoted service is treated as zero or included silently in hardware contingency | Select operating site/provider, verify coverage and document rates/billing periods before outdoorRTK |

## Source and evidence map

Procurement refresh on 2026-10-01: the official AK60 store's product data still lists SKU AJD03010082 at $298.90 with `available=true`; the rendered page includes conflicting generic sold-out text, so checkout stock and lead time remain to confirm. The RUBIK LINK V3.0 page still lists $21.90. The currently downloaded V3.2.0 manual is byte-identical to the saved research copy (SHA-256 `ab1b62b94c3c00693259a6acc00df5a44040d748a702918f4562986d420ea225`), despite a newer date shown in the download table. No motor specification was changed by this refresh.

- **Motor, controller and torque protocol:** [AK60 product](https://www.cubemars.com/product/ak60-6-v3-0-kv80-robotic-actuator.html), [complete actuator store listing](https://store.cubemars.com/products/ak60-6-v3-0-kv80), [AK V3.2.0 manual](https://www.cubemars.com/data/cms/202602/ak-series-prodcut-manual-v3-2-0-for-ak-3-0-robotic-actuator.pdf). See `drivetrain.md` for alternatives and specification conflicts.
- **Mechanical purchased interfaces/materials:** `materials_mechanics.md` and saved manufacturer STEP/PDF files. Selected round shaft: [goBILDA stainless round shafting](https://www.gobilda.com/stainless-steel-round-shafting/). No steel yield strength or assembled bearing load rating is assumed.
- **Battery and electrical/sensors:** [Bioenno BLF-2410A](https://www.bioennopower.com/products/24v-10ah-lfp-battery-black-a-pvc-pack), [preferred ESP32-S3](https://www.amazon.com/dp/B0GVSD9LJB), `power_sensors.md` and `power_sensors_bom.json` preserve model-level sources and price uncertainty.
- **Manufacturing grades:** [Bambu ABS](https://us.store.bambulab.com/collections/all-filaments/products/abs-filament), [Bambu TPU 95A HF](https://eu.store.bambulab.com/en-dk/products/tpu-95a-hf), plus the manufacturer references in `materials_mechanics.md`. No material datasheet coupon strength is treated as printed-assembly allowable load.
- **Retention:** [NRS HD straps](https://www.nrs.com/nrs-1-hd-tie-down-straps/p4yc), accessed2026-09-27; official variant60027.01.103 price$15.95 and in-stock flag were read from page product data. [Strapworks STB-CAS-CSA-034](https://www.strapworks.com/34-inch-metal-cam-only-strap) offers utility-polyester and buckle-pad options; $10/strap is an allowance, not its configured quoted price. Manufacturer3/4-inch buckle page has no assembly WLL.
- **Calculations:** `engineering/main.py`, `engineering_calculations.json`, and `engineering_report.md`. Conservative support margins include full independent caster swivel and finite angular-grid error. Shaft stresses use actual round section geometry but unverified material allowables.

## Open measurements and decisions

1. Confirmed by user:0.5 m/s target, two hours, centered 280×240×150 mm payload and smooth floors. Still to measure/resolve: actual CG/duty cycle, payload attachment, floor seams/thresholds, any outdoor/slope use and owned hand/measurement tools. All custom CNC work is outsourced as finished parts.
2. Purchased hardware: battery and connector envelope; ESP32 board/header dimensions; caster fork gap/removable axle/bearing stack; motor locating-hole centers/depth, screw engagement and connector projection; round shaft tolerance and coupling engagement.
3. Fabrication: adapter and metal plate supplier quote, material and flatness; bolt/washer/spacer stacks and tool reach.
4. System tests: unloaded/loaded mass and CG, all wheel reactions, B rocking/compliance, tire/floor friction and rolling resistance, current-to-wheel-torque calibration, voltage sag, regeneration clamp and resistor temperatures, battery protection, E-stop and watchdog, stopping distance and endurance.

No row in this register certifies the requested 10 kg payload, slope, threshold, runtime or safe operation. Specific final CAD/export/slicer results must be appended from their actual reports; they must not be inferred from this requirements table.

## User inventory and completion priority — 2026-10-01

The user owns the Amazon Zeee4S pack B0B58BRGL8; other parts have not been purchased. Its16.8 V maximum is below the selected AK controller18 V minimum, so the protected24 V replacement remains required and budgeted. The user requested faster completion with less polish. Freeze the current design architecture, finish the digital package and retain explicit purchased-interface/physical-test gates; do not restart the design around the incompatible pack.
