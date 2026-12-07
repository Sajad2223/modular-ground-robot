# Fresh drivetrain decision — 2026-09-27

All research below was conducted independently for this project. No previous project design or selection was used. Access date for all sources: 2026-09-27. Prices are displayed USD prices before tax, shipping, duties, and accessories; inventory must be rechecked before ordering.

## Decision and unresolved requirements

Select two **CubeMars AK60-6 V3.0 KV80 actuators with driver board**, one per rear wheel, for the primary concept. Use separately supported wheel shafts and a torque-only coupling; do not put robot weight directly on their output flanges. This choice satisfies documented voltage range, encoder feedback, and a commandable closed motor-current loop with fewer integration parts than separate BLDC controllers. It costs more than the provisional AK45 alternative but avoids its undocumented supply envelope.

The current calculations use30 kg gross as the controlling analytical case, retaining22/25 kg comparisons,150 mm drive-wheel diameter,0.5 m/s maximum,0.3 m/s² acceleration, rolling-resistance coefficient0.02–0.04, and 5° checking slope. The user confirmed the 0.5 m/s target, two-hour target, centered 280×240×150 mm payload and smooth indoor floors. Mass, acceleration, rolling resistance and the 5° screening case remain engineering assumptions, not measured properties. The reproducible engineering report controls the final geometry and sensitivity cases. Its component mass range is approximately13.2–15.4 kg emptyA and13.5–16.0 kg emptyB, superseding the initial12 kg assumption. Thirty kilograms is not an operating rating. Threshold size, floor friction, caster turning resistance, runtime duty, payload center of gravity, and allowed stopping distance remain essential inputs.

## Compared practical systems

| System, two wheels | Published capability | Encoder/current control | Budget and integration | Decision |
|---|---|---|---|---|
| Pololu 4693 24 V 50:1 + external 2:1 belt + Basicmicro MCP236 | Gearmotor no-load 200 rpm; extrapolated stall 2.26 N·m at 3 A. Gearbox recommended continuous ≤0.981 N·m, instantaneous ≤2.45 N·m. At 25%-stall-current guidance, estimated geared torque ≈0.51 N·m, or ≈0.96 N·m after a 95%-efficient 2:1 belt. | 64 counts/motor revolution, 3,200/output revolution before belt; MCP236 genuine torque mode and measured current. | Motors 2×$60.95 + dual controller $299.95 = $421.85; add belts, hubs, shafts/bearings. Motor page allows backorders; MCP in stock. | Adequate for light level-floor motion; limited continuous margin for 25 kg, slope, caster scrub. |
| ODrive S1 + D5312s 330KV + 5:1 timing-belt reduction, two sets | Motor Kt 0.025 N·m/A; approximate free-air continuous 30 A, 60 A for 3 seconds. Thus estimated wheel torque 3.56 N·m continuous, 7.13 N·m peak at 95% belt efficiency, subject to controller and thermal limits. | Add AMT212B absolute encoder or mechanically aligned S1 magnetic encoder; genuine FOC current/torque mode, measured Iq. | Motors 2×$59 + controllers 2×$149 = $416 before encoders, heat spreaders, pulleys, belts, support shafts. Budget $600–750 complete drive estimate. | Technically good; 4S battery compatible; more alignment, guards, tuning, and cooling than integrated actuator. |
| CubeMars AK45-10 V3.0 KV75 integrated actuator | 10:1, 2.5 N·m rated, 7 N·m peak, 120 rpm rated/180 no-load; Ø53×45.2 mm, 262 g. | Dual 16-bit magnetic encoders; FOC/servo/MIT. | $155.90 each; compact and inexpensive. | Not selected: exact AK48-2405-2D-A 2 minimum/maximum bus voltage absent from linked manual. Neither 4S LiPo nor 29.2 V full-charge LiFePO4 compatibility verified. |
| **CubeMars AK60-6 V3.0 KV80 with driver** | 6:1, 3 N·m rated, 9 N·m peak; 233 rpm rated/320 no-load at 24 V; Ø79×43 mm, 380 g. | 21-bit magnetic motor encoder; closed Iq control with current feedback. | **2×$298.90 = $597.80**, plus supported shafts/couplings and bus protection. Live store variant available; SKU AJD03010082. | **Primary selection.** Documented 18–52 V driver supports a 24 V LiFePO4 pack including 29.2 V full charge. |

The [Pololu motor page](https://www.pololu.com/product/4693) distinguishes extrapolated stall torque from safe load limits. [MCP236](https://www.basicmicro.com/MCP236-Dual-30A-60VDC-Advanced-Motor-Controller_p_31.html) is a dual 30 A, 60 V brushed controller with torque mode, regenerative operation, encoders, and conduction cooling; its dimensions are 87.5×72×25 mm. [ODrive S1](https://shop.odriverobotics.com/products/odrive-s1) supports 12–48 V operation, 50.5 V maximum, 40 A continuous with heat spreader, and includes a brake chopper/resistor. [ODrive motor characteristics](https://docs.odriverobotics.com/v/latest/hardware/odrive-motors.html) label their numbers approximate and define current as phase amplitude. [D5312s purchase page](https://shop.odriverobotics.com/products/dual-shaft-motor-d5212s-300kv) supplies motor price and thermistor details.

The lower $229.90 visible on the AK60 manufacturer site is variant dependent; use the [complete actuator store listing](https://store.cubemars.com/products/ak60-6-v3-0-kv80) price. Its live product data at `/products/ak60-6-v3-0-kv80.js` returned 29890 cents, available=true, SKU AJD03010082. [AK45 V3 specifications](https://www.cubemars.com/product/ak45-10-v3-0-kv75-robotic-actuator.html) and the [driver board compatibility table](https://www.cubemars.com/product/driver-board.html) identify its different board; do not borrow the AK60 voltage limit for it.

RoboClaw, Sabertooth, and ordinary PWM drivers are not interchangeable with a commandable current controller. [Basicmicro's current Motion Studio description](https://resources.basicmicro.com/layout-and-common-operations-in-motion-studio/) identifies the torque-related parameters as MCP-specific. RoboClaw supplies current feedback/limiting and velocity/position regulation, which does not by itself demonstrate commanded closed-loop torque. [Sabertooth documentation](https://www.dimensionengineering.com/datasheets/Sabertooth2x32.pdf) describes a soft current limit, also insufficient evidence for a commanded bidirectional current loop.

## Torque, speed, traction, braking calculations

For rolling motion, per-wheel torque is estimated by

`T_wheel = [m*a + m*g*(Crr*cos(theta) + sin(theta))] * r / 2`.

With r = 0.075 m, wheel speed at 0.5 m/s is **63.66 rpm**. The selected actuator therefore runs well below its rated 24 V output speed; voltage is not the limiting quantity in these cases.

| Condition |22kg comparison|25kg comparison|30kg controlling screen|
|---|---:|---:|---:|
|Level steady,Crr0.03|6.47N /0.243N·m each|7.36N /0.276N·m each|8.83N /0.331N·m each|
|Level +0.3m/s² acceleration|13.07N /0.490N·m each|14.86N /0.557N·m each|17.83N /0.669N·m each|
|5° +acceleration|31.86N /1.195N·m each|36.20N /1.358N·m each|43.45N /1.629N·m each|
|Previous case×1.3 allowance|1.553N·m each|1.765N·m each|2.118N·m each|

The controlling30 kg,Crr0.04 case requires46.38 N total,1.739 N·m per wheel, or**2.261 N·m with1.3 allowance**. Three N·m nominal actuator rating exceeds these estimates, but no allowance certifies obstacle climbing, pivoting with misaligned casters, or a jam. Printed tires and floor friction require measurement. Comparing the checking force with A's minimum level rear-axle normal force147.76 N gives μ≈0.314, or0.408 with the allowance; grade/inertial load transfer still requires measurement. B can severely unload one drive wheel when a front caster lifts, so summed axle traction is insufficient. A 3 N·m command on each wheel implies80 N total force and can exceed available traction.

At 0.5 m/s and 0.5 m/s² deceleration, ideal stopping travel is 0.25 m. A 100 ms command/detection delay adds0.05 m, before floor/slip uncertainty. Translational kinetic energy is2.75 J at22 kg,3.125 J at25 kg or3.75 J at30 kg; wheel/rotor energy adds to this. A continuous5° descent at30 kg and0.5 m/s releases about12.825 W gravitational power before rolling losses. These support resistor sizing but do not constitute a braking test. Opening the E-stop can instead produce coasting and must be tested separately.

## Current command versus wheel torque

The [AK V3.2.0 manufacturer manual](https://www.cubemars.com/data/cms/202602/ak-series-prodcut-manual-v3-2-0-for-ak-3-0-robotic-actuator.pdf), pages 35, 42, 46–47, specifies current-loop control and feedback. For AK60-6 KV80, its output torque coefficient is **0.5994 N·m/A**: `T_output ≈ 0.5994*Iq`. Use this output coefficient once; do not multiply it by six again. The product page's motor Kt=0.135 has a different scope/convention and cannot substitute uncritically.

For a direct1:1 coupling, `T_wheel ≈ T_output − coupling/bearing losses`. More generally, `T_wheel ≈ N_external*eta_external*T_output`. At steady positive rotation,1.5 N·m output requires approximately 2.50 A Iq; the controlling2.261 N·m screening value requires3.772 A. The former1.884 N·m/3.14 A value remains the25 kg comparison. Friction, efficiency, backlash, acceleration of the drivetrain, and temperature affect delivered torque. Feedback measures motor current, **not wheel torque**. Calibrate both directions using a restrained torque arm and load cell/scale.

CAN command: extended ID `(1<<8)|node_id`, signed big-endian int32 current in milliamps. Real-time status uses `(0x29<<8)|node_id`; current scale 0.01 A/count; speed scale 10 electrical rpm/count. Output rpm = ERPM/(14 pole pairs×6). Optional 0x2A position feedback avoids the shorter position field's limited range. Current-control numeric range is not a safe motor rating. Keep initial commissioning below 1.5 N·m and tune velocity/acceleration limits on the ESP32-S3. Add an independent command watchdog and hardware contactor.

The manual's 18–52 V rating applies to **AK54-4810-1C-A 2**. The selected motor uses this board. It lists 10 A RMS rated driver output and 30 A amplitude maximum; these are driver capabilities, not a license to apply that current continuously to the motor. Product rated/peak current labels are not unambiguously phase-versus-bus conventions; use torque limits and thermal measurements, and request clarification before aggressive operation.

## Electrical and thermal integration

The preferred Zeee 4S pack is below the selected driver's documented 18 V minimum throughout its normal range; do not use a boost converter as a substitute for a bidirectional traction bus. Select the separately researched protected 24 V battery. Its battery-side continuous current must cover both actuators and electronics, with acceleration and bus current constrained accordingly. Iq is not battery current: estimate battery demand from mechanical power plus losses, then verify using a battery current sensor.

A150 mm wheel at2.261 N·m and0.5 m/s requires15.07 W mechanical power per wheel. For preliminary runtime sizing only, assume combined drive efficiency50–80% at these low speeds; two-wheel electrical drive demand then spans38–60 W at this allowance load, plus electronics. Efficiency is not verified and degrades during prolonged high-current near-zero-speed holding.

Do not rely on a full or disconnected BMS battery to absorb braking energy. Provide a properly sized active bus clamp and external dump resistor on the motor side of the traction contactor. Power-agent selection must include its continuous and pulse-energy ratings, physical heatsinking, guarded hot surfaces, and suitable thresholds below 52 V. A TVS alone is not an energy dump. This requirement is an engineering inference from regenerative operation and the independent disconnect, not a quoted CubeMars braking-energy certification.

Bolt the motor fixed housing through metal brackets that also spread heat; leave cooling ribs exposed. The [AK60 product data](https://www.cubemars.com/product/ak60-6-v3-0-kv80-robotic-actuator.html) specifies −20 to 50°C ambient. Continuous output is not proven inside an enclosed printed pod. Log winding/driver temperature and derate before limits; establish actual thresholds during staged restrained tests. Manufacturer power figures conflict: 3 N·m×233 rpm gives 73.2 W, while its electrical-spec table says 60 W at 24 V and another comparison table says 74 W. Do not use the 60/74 W figures as independently certified electrical input or thermal rating.

## Verified mechanical interfaces and load isolation

The downloaded [AK60 V3 drawing](https://www.cubemars.com/data/cms/202602/ak60-6-v3-0-robotic-actuator-2d-drawing.pdf) was rendered and visually inspected. The [vendor STEP](https://www.cubemars.com/data/cms/202602/ak60-6-v3-0-robotic-actuator-3d-drawing.zip) was saved separately for direct import.

| Interface | Drawing value | Design treatment |
|---|---|---|
| Maximum body envelope | Ø79 mm; 43 mm axial overall | Add connector, bend-radius and assembly clearance. |
| Fixed front housing attachment | 6×M3, 6 mm depth, Ø68 mm bolt circle | Fastener must not bottom; verify actual usable threads. |
| Fixed rear housing attachment | 6×M3, 3.5 mm depth, Ø68 mm bolt circle | Front/rear thread depth differs. |
| Output fasteners | 6×M3, 6 mm depth, Ø20 mm bolt circle | Use metal output adapter and screw engagement stop. |
| Output locating holes | 2×Ø3 mm, +0.02/0 tolerance, 3 mm depth | Optional dowels; verify hole orientation in STEP/hardware. |
| Output Ø25 mm region | Output face is 0.5 mm ahead of adjacent Ø49 disc and 1.5 mm ahead of housing face | No pilot projects forward beyond the output mounting face. Use the locating holes; do not cut an unsupported presumed pilot recess. |

### STEP interface correction and exact coordinates

An independent analytic-surface audit of the supplied STEP confirms that the output lies on the **negative Z end**, not the driver end. The raw motor axis is X=−65.86838355104834, Y=27.16385513505124. Output mounting face and six Ø20 bolt-circle holes begin at Z=−15.5 mm. Fixed front housing holes begin at Z=−14.0 mm and have 6 mm drawing thread depth. Fixed rear housing holes begin at Z=+15.5 mm with 3.5 mm depth; the driver extends to approximately +27.5 mm. Therefore, with the output face placed at world Y=77 mm, the fixed front housing face is at world Y=75.5 mm. The earlier inferred Y=65 mm datum is rejected.

Output M3 hole centers are at angles 5.260921°+n×60° on radius 10 mm in raw STEP XY. The rotor orientation is arbitrary relative to the housing. Fixed front housing holes are at −3.55°+n×60° on radius 34 mm. The two Ø3 locating-hole centers relative to the raw axis are (−0.916914237,+9.957874687) and (+1.251075199,−9.921431895) mm. Their axes begin at Z=−15.5 and end at −12.5 mm. These holes are 178.074° apart in this vendor STEP, **not exactly diametrically opposite**. Physical center measurement or a supplier clarification is required before machining two close-fitting dowel bores. A 3 mm diameter ×6 mm dowel concept provides 3 mm engagement per side, but blind-hole depth, insertion clearance and dowel fit remain manufacturing hold points.

The Ø25 cylinder starts at Z=−15.0 after a leading chamfer to the −15.5 mounting face. An ordinary recess cut into an adapter beginning at the output face would have no protruding pilot to engage. The revised metal adapter seats against the output face and uses verified dowel locations; shaft concentricity/runout must be measured. The analytic STEP audit is geometry evidence, not a measurement of delivered hardware.

No assembled actuator allowable radial load, axial load, overturning moment, bearing-life curve, or permitted cantilever distance was found. Therefore a direct printed wheel on its flange is **not verified**. Use a metal wheel shaft supported by two spaced purchased bearings and a coupling that does not overconstrain alignment. Bearing blocks carry vertical/side loads into metal chassis reinforcement. A flexible coupling or intentional compliant torque link handles alignment; bearings on a rigidly connected motor shaft can otherwise introduce damaging preload. A belt transmission still imposes belt radial load on the motor, so it is not automatically a complete solution.

The frozen shaft has59 mm bearing spacing and 27.5 mm wheel overhang. At 25 kg, worst sampled static rear-wheel load is 77.0 N for A and 96.5 N for B with one front caster unloaded at the final y±80 mm pivots. A provisional3× load gives231.0/289.6 N respectively. Outer/inner bearing reactions are 338.7/−107.7 N for A and 424.6/−135.0 N for B. Negative inner reaction must be carried through the block's fasteners. These replace earlier illustrative shaft dimensions; lateral loads, fatigue, actual alloy properties and joint capacity remain unverified.

## Release gates and records

Completed: primary manufacturer-source comparison; true current-control verification; specific motor/driver voltage mapping; vendor STEP and PDF download; visual drawing inspection; analytical torque/speed/traction and braking-energy checks.

Not completed: supplier radial-load confirmation; coupling/adapter final tolerance stack; torque calibration; thermal or endurance validation; actual braking/dump-resistor test; wheel friction and caster scrub measurements; physical fit checks. No physical payload rating is claimed.

Required before full manufacturing: confirm delivered motor revision/driver SKU, pilot depths and connector projection, screw engagement and bolt-circle orientation, adapter runout, shaft/bearing alignment and retention. Required before operation: restrained polarity/encoder/current calibration; battery sag and bus-overvoltage logging; watchdog and E-stop tests; progressive load and thermal tests; measured stopping distance and traction in both caster orientations.

Files saved: `drivetrain.md`, `vendor/AK60-6-V3-drawing.pdf`, `vendor/AK60-6-V3-CAD.zip`, `vendor/AK60-6-V3-vendor.step`, and `vendor/AK-Series-Manual-V3.2.0.pdf`. Intermediate researched AK45 files and drawing renders are under repository `tmp/drivetrain_research/` only. Root coordinator owns the end-of-task PROJECT_STATE update to avoid concurrent edits.

## 2026-10-01 mass-screen extension

The detailed engineering report now retains22/25kg comparison cases and controls at30kg gross. AtCrr0.04,5° and0.3m/s², total force46.377N gives1.739N·m perwheel,2.261N·m with1.3allowance, or3.772AIq using0.5994N·m/A. This exceeds the initial1.5N·m commissioning limit and is not an initial motion permission. Worst30kgB one-front-contact static rear load115.832N gives347.495N at3×; supported-shaft outer/inner reactions509.464/−161.968N, nominal vonMises58.375MPa and wheel-plane deflection0.03722mm. Material/joint allowables and physical alignment remain unverified. The separate [printed-wheel screen](../verification/wheel_strength_screen.md) uses these30kg radial loads and gives4.79MPa nominal combined four-bolt hub pressure or9.57MPa with two effective bolts; no printed allowable or capacity is established. Translational stop energy is3.75J at0.5m/s plusrotation;5°descent releases12.825W before rolling. Earlier25kg figures remain comparisons, not the controlling design case.
