"""Reproduce provisional UGV geometry, stability, drivetrain and energy checks.

Run from the repository root: python3 UGV_Fresh_2026-09-27/engineering/main.py
Standard library only. All dimensions below are provisional unless noted.
Changing the frozen layout also requires review of the report narrative.
"""

from __future__ import annotations

import json
import math
from pathlib import Path


OUTPUT_DIR = Path(__file__).resolve().parent
P = {
    "date": "2026-10-01",
    "mass_kg": 22.0,
    "checking_mass_kg": 30.0,
    "comparison_masses_kg": [22.0, 25.0, 30.0],
    "payload_kg": 10.0,
    "unloaded_mass_kg": 12.0,
    "cg_mm": [-10.0, 0.0, 230.0],
    "payload_cg_height_assumed_mm": 329.0,
    "payload_dimensions_mm": [280.0, 240.0, 150.0],
    "drive_x_mm": -130.0,
    "drive_y_mm": 213.0,
    "drive_diameter_mm": 150.0,
    "drive_width_mm": 46.0,
    "caster_x_mm": 140.0,
    "caster_b_y_mm": 80.0,
    "caster_trail_mm": 29.0,
    "caster_diameter_mm": 75.0,
    "caster_width_mm": 28.5,
    "caster_sweep_radius_mm": 70.0,
    "caster_mount_height_mm": 100.0,
    "body_length_mm": 420.0,
    "body_width_mm": 360.0,
    "end_bumper_outer_x_mm": 220.0,
    "end_bumper_inner_x_mm": 210.0,
    "end_bumper_half_width_mm": 180.0,
    "rear_antenna_extent_mm": 238.0,
    "wheel_hardware_half_width_mm": 245.0,
    "rail_bottom_height_mm": 98.0,
    "deck_height_mm": 254.0,
    "lower_plate_bottom_mm": 118.0,
    "lower_plate_top_mm": 121.0,
    "upper_plate_bottom_mm": 247.0,
    "upper_plate_top_mm": 250.0,
    "battery_floor_mm": 130.0,
    "battery_top_mm": 219.0,
    "battery_strap_top_mm": 222.0,
    "upper_rail_bottom_mm": 227.0,
    "motor_diameter_mm": 79.0,
    "motor_bracket_bottom_mm": 35.0,
    "aluminum_youngs_modulus_gpa": 69.0,
    "extrusion_second_moment_cm4": 0.67,
    "extrusion_kg_per_m": 0.454,
    "speed_m_s": 0.5,
    "acceleration_m_s2": 0.3,
    "braking_m_s2": 0.5,
    "control_delay_s": 0.1,
    "slope_deg": 5.0,
    "rolling_coefficients": [0.02, 0.03, 0.04],
    "torque_allowance": 1.3,
    "output_torque_constant_nm_a": 0.5994,
    "bearing_inner_y_mm": 126.5,
    "bearing_outer_y_mm": 185.5,
    "shaft_diameter_mm": 12.0,
    "shaft_length_mm": 100.0,
    "shaft_assumed_youngs_modulus_gpa": 200.0,
    "shock_multiplier": 3.0,
    "shaft_check_torque_nm": 3.0,
    "battery_nominal_wh": 240.0,
    "battery_usable_fraction": 0.8,
    "energy_planning_fraction": 0.9,
    "runtime_target_h": 2.0,
    "support_normal_samples": 36000,
    "caster_angle_samples": 36000,
}
G = 9.81


def robust_support_margin(pivots: list[tuple[float, float]], cg: tuple[float, float, float] | None = None) -> dict:
    """Find a conservative support margin over every independent caster angle.

    Each contact is pivot + a vector of length trail. For a unit normal n,
    its minimum projected coordinate is n·pivot - trail. Minimizations over
    caster orientations and support-line direction commute. A derivative
    bound accounts for the finite normal-angle grid.
    """
    rear = [(P["drive_x_mm"], P["drive_y_mm"]),
            (P["drive_x_mm"], -P["drive_y_mm"])]
    cgx, cgy, h = cg if cg is not None else P["cg_mm"]
    trail = P["caster_trail_mm"]
    samples = P["support_normal_samples"]
    minimum = math.inf
    best_normal = (0.0, 0.0)
    for i in range(samples):
        angle = 2 * math.pi * i / samples
        nx, ny = math.cos(angle), math.sin(angle)
        support = max(
            [x * nx + y * ny for x, y in rear]
            + [x * nx + y * ny - trail for x, y in pivots]
        )
        margin = support - cgx * nx - cgy * ny
        if margin < minimum:
            minimum, best_normal = margin, (nx, ny)
    lipschitz = max(math.hypot(x - cgx, y - cgy) for x, y in rear + pivots)
    grid_bound = lipschitz * math.pi / samples
    lower = minimum - grid_bound
    nx, ny = best_normal
    contacts = rear + [(x - trail * nx, y - trail * ny) for x, y in pivots]
    direct_margin = polygon_margin(contacts, (cgx, cgy))
    assert abs(direct_margin - minimum) <= 2 * grid_bound
    theta = math.radians(P["slope_deg"])
    shifts = {}
    for name, acceleration in [("acceleration", P["acceleration_m_s2"]),
                               ("braking", P["braking_m_s2"])]:
        shift = h * (math.tan(theta) + acceleration / (G * math.cos(theta)))
        shifts[name] = {"worst_projection_shift_mm": shift,
                        "remaining_margin_mm": lower - shift}
    return {
        "sampled_margin_mm": minimum,
        "conservative_margin_mm": lower,
        "angular_grid_error_bound_mm": grid_bound,
        "critical_outward_normal_deg": math.degrees(math.atan2(ny, nx)) % 360,
        "critical_contacts_mm": contacts,
        "independent_polygon_check_mm": direct_margin,
        "static_tipping_angle_deg": math.degrees(math.atan2(lower, h)),
        "horizontal_acceleration_limit_m_s2": G * lower / h,
        "combined_slope_checks": shifts,
        "height_300mm_tipping_angle_deg": math.degrees(math.atan2(lower, 300)),
    }


def polygon_margin(points: list[tuple[float, float]], cg: tuple[float, float]) -> float:
    """Independently calculate signed distance to edges of a convex support hull."""
    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    pts = sorted(set(points))
    lower, upper = [], []
    for point in pts:
        while len(lower) >= 2 and cross(lower[-2], lower[-1], point) <= 0:
            lower.pop()
        lower.append(point)
    for point in reversed(pts):
        while len(upper) >= 2 and cross(upper[-2], upper[-1], point) <= 0:
            upper.pop()
        upper.append(point)
    hull = lower[:-1] + upper[:-1]
    return min(cross(a, b, cg) / math.dist(a, b)
               for a, b in zip(hull, hull[1:] + hull[:1]))


def three_contact_loads(mass: float, pivot_y: float, cgx: float | None = None) -> dict:
    """Sample statically determinate rear pair + one caster load reactions."""
    cgx = P["cg_mm"][0] if cgx is None else cgx
    cgy = P["cg_mm"][1]
    weight = mass * G
    extrema = {name: [math.inf, -math.inf] for name in ["front", "rear_positive_y", "rear_negative_y"]}
    for i in range(P["caster_angle_samples"]):
        angle = 2 * math.pi * i / P["caster_angle_samples"]
        x = P["caster_x_mm"] + P["caster_trail_mm"] * math.cos(angle)
        y = pivot_y + P["caster_trail_mm"] * math.sin(angle)
        front = weight * (cgx - P["drive_x_mm"]) / (x - P["drive_x_mm"])
        rear_total = weight - front
        positive = (rear_total + (weight * cgy - front * y) / P["drive_y_mm"]) / 2
        reactions = [front, positive, rear_total - positive]
        assert abs(sum(reactions) - weight) < 1e-8
        for name, value in zip(extrema, reactions):
            extrema[name][0] = min(extrema[name][0], value)
            extrema[name][1] = max(extrema[name][1], value)
    return {name + "_min_max_n": values for name, values in extrema.items()}


def required_torque(mass: float, crr: float, slope_deg: float, acceleration: float) -> dict:
    theta = math.radians(slope_deg)
    force = mass * (acceleration + G * (crr * math.cos(theta) + math.sin(theta)))
    torque = force * (P["drive_diameter_mm"] / 2000) / 2
    return {"mass_kg": mass, "crr": crr, "slope_deg": slope_deg,
            "acceleration_m_s2": acceleration, "force_n": force,
            "torque_each_nm": torque,
            "torque_each_with_allowance_nm": torque * P["torque_allowance"],
            "iq_each_with_allowance_a": torque * P["torque_allowance"] / P["output_torque_constant_nm_a"],
            "mechanical_power_total_w": force * P["speed_m_s"]}


def shaft_check(wheel_load_n: float) -> dict:
    """Solid circular steel shaft estimate; material strength remains unverified."""
    load = P["shock_multiplier"] * wheel_load_n
    diameter = P["shaft_diameter_mm"] / 1000
    span = (P["bearing_outer_y_mm"] - P["bearing_inner_y_mm"]) / 1000
    overhang = (P["drive_y_mm"] - P["bearing_outer_y_mm"]) / 1000
    moment = load * overhang
    bending = 32 * moment / (math.pi * diameter ** 3)
    shear = 16 * P["shaft_check_torque_nm"] / (math.pi * diameter ** 3)
    inertia = math.pi * diameter ** 4 / 64
    deflection = load * overhang ** 2 * (span + overhang) / (
        3 * P["shaft_assumed_youngs_modulus_gpa"] * 1e9 * inertia)
    return {"static_wheel_load_n": wheel_load_n, "shock_wheel_load_n": load,
            "bearing_span_mm": span * 1000, "wheel_overhang_mm": overhang * 1000,
            "outer_bearing_reaction_n": load * (1 + overhang / span),
            "inner_bearing_reaction_n": -load * overhang / span,
            "bending_moment_nm": moment, "bending_stress_mpa": bending / 1e6,
            "torsional_shear_mpa": shear / 1e6,
            "von_mises_stress_mpa": math.sqrt(bending ** 2 + 3 * shear ** 2) / 1e6,
            "wheel_plane_deflection_mm": deflection * 1000}


def estimated_mass_inventory(rail_mass_kg: float) -> dict:
    """Combine current native metal volumes with supplier masses and labeled ranges."""
    source = OUTPUT_DIR.parent / "verification/fabricated_metal_mass.json"
    native = json.loads(source.read_text())
    metal = native["aluminum_case_total_kg"]
    steel_delta = sum((row.get("mass_if_steel_7850kg_m3_kg") or row["mass_if_aluminum_2700kg_m3_kg"])
                      - row["mass_if_aluminum_2700kg_m3_kg"] for row in native["parts"])
    # Ranges below are planning estimates, not vendor ratings or confidence intervals.
    rows = [
        ["Fabricated metal from current native volume", metal, metal + steel_delta, metal, metal + steel_delta,
         "verification/fabricated_metal_mass.json; aluminum2700kg/m³, optional steel707guards7850kg/m³"],
        ["TNUTZ extrusion cut list", rail_mass_kg, rail_mass_kg, rail_mass_kg, rail_mass_kg,
         "3.204m × supplier0.454kg/m; https://www.tnutz.com/product/exm-2020/"],
        ["Battery", 2.4, 2.4, 2.4, 2.4,
         "Manufacturer BLF-2410A specification, research/power_sensors.md"],
        ["Two AK60 actuators", .760, .760, .760, .760,
         "Two×0.380kg nominal from AK60 manufacturer specification"],
        ["Purchased drive channels, bearing blocks, shafts and hubs", .558, .558, .558, .558,
         "Official goBILDA pages rechecked2026-10-01:2×66g channel,4×50g bearingblock,2×88g shaft,2×25g hub"],
        ["GNSS antenna and supplied cable", .219, .219, .219, .219,
         "Waveshare GPS External Antenna(E), SKU25482 official listed weight, checked2026-10-01"],
        ["Installed ABS/TPU parts", 1.9, 2.5, 2.0, 2.65,
         "Provisional range pending all final plates; existing24plate consumption1.642kgA/1.734kgB excludes121/161 and includes waste"],
        ["Caster metal fork, bearings, axle and spacers", .20, .45, .40, .90,
         "Estimate excluding separately counted printed wheel/spacer; no exact delivered fork mass"],
        ["Two complete couplings", .06, .14, .06, .14,
         "Estimate; four aluminum halves and two spiders, delivered mass not verified"],
        ["Other electronics, converters, relays, resistors, Pi/camera and cables", 1.3, 2.0, 1.3, 2.0,
         "Aggregate estimate excluding battery/motors/GNSSantenna already counted; includes Pi and camera despite budget exclusions"],
        ["Fasteners, standoffs, mast, collars, gussets and remaining retention", .55, 1.0, .55, 1.0,
         "Aggregate estimate excluding drive/caster hardware above; includes small final retention plates and shims not in current native mass snapshot"],
    ]
    bounds = {variant: [sum(row[start] for row in rows), sum(row[start+1] for row in rows)]
              for variant, start in [("A", 1), ("B", 3)]}
    return {"date": P["date"], "rows": rows, "empty_mass_range_kg": bounds,
            "loaded_mass_range_kg": {v: [x + P["payload_kg"] for x in values] for v, values in bounds.items()},
            "status": "Component planning range, not a measured mass;22kg is a lower comparison case,30kg is the current controlling calculation case, retaining25kg comparison.30kg is an analytical screening envelope, not a validated rating. Recalculate load/torque/braking checks if measured complete mass exceeds30kg."}


def write_report(result: dict) -> None:
    """Write the calculation results with limits and release gates."""
    stability = result["stability"]
    lines = [
        f"# Independent provisional engineering verification — {P['date']}", "",
        "These are reproducible analytical checks of the frozen layout, not CAD interference checks, simulation, slicer verification, or physical validation. Run `python3 UGV_Fresh_2026-09-27/engineering/main.py` from the repository root. Standard library only. Results are saved beside this script.", "",
        "## Assumptions and disposition", "",
        f"The {P['mass_kg']:g} kg case ({P['unloaded_mass_kg']:g} kg unloaded plus {P['payload_kg']:g} kg payload) is retained as a lower comparison, not the final mass estimate. The {P['checking_mass_kg']:g} kg case controls the current numerical screens. Complete CG is assumed x={P['cg_mm'][0]:g}, y={P['cg_mm'][1]:g}, z={P['cg_mm'][2]:g} mm. The user confirmed a centered 280×240×150 mm payload,0.5 m/s target, two-hour runtime and smooth floors. Assuming its mass center is at half height on the 254 mm deck gives payload CG {P['payload_cg_height_assumed_mm']:g} mm above ground; in the22kg comparison this produces the assumed total CG only if the unloaded robot CG is at {(P['mass_kg']*P['cg_mm'][2]-P['payload_kg']*P['payload_cg_height_assumed_mm'])/P['unloaded_mass_kg']:.1f} mm. Dimensions do not prove mass distribution. Actual mass and both CGs must be measured. Acceleration, braking,5° slope and lips remain analytical/test assumptions. Custom CNC parts are outsourced as finished items.", "",
        "A has analytical stability margin for the assumed centered CG, including worst swivel plus combined 5° slope and acceleration/braking. B's larger four-contact support polygon depends on all four wheels maintaining contact. **B is restricted to smooth planar floors until suspension/compliance or equalization and wheel loads are physically verified.** Do not infer a 5° operating certification for B.", "",
        "## Swept footprint and clearances", "",
        "Rear wheel centers are (-130, ±213) mm; wheels are Ø150×46. Front caster pivots are (140,0) for A and (140,±80) for B. Their contact trails are 29 mm. The assumed complete fork/wheel sweep radius is 70 mm, not diameter. Front/rear bumper strips occupy x=±210…220, |y|≤180; there are no side bumper strips alongside the wheels.", "",
        f"Analytical complete-envelope allowance: **{result['geometry']['footprint_length_mm']:.0f}×{result['geometry']['footprint_width_mm']:.0f} mm**, both variants. It includes the rear antenna plate to x−238 after the mast's 5 mm rearward shift, front bumper to x220 and wheel-retention hardware to y±245. Margins to 508 mm are {result['geometry']['length_margin_mm']:.0f} mm longitudinally and {result['geometry']['width_margin_mm']:.0f} mm laterally. The rigid wheel envelope alone is {result['geometry']['wheel_only_width_mm']:.0f} mm wide. Final native bounds, a complete swivel sweep and physical measurements must confirm the allowance; cables and connectors may not project beyond it.", "",
        "| Check | Calculated value | Limit |", "|---|---:|---|",
        f"| Bare caster wheel minimum sweep radius | {result['geometry']['bare_caster_sweep_radius_mm']:.2f} mm | Fork/enclosure still must fit R70 |",
        f"| Drive tire to 360 mm body side | {result['geometry']['drive_to_body_gap_mm']:.1f} mm | Deflection/runout not included |",
        f"| Drive wheel rear to rear bumper front | {result['geometry']['rear_bumper_gap_mm']:.1f} mm | Small gap; verify tire swelling and fasteners |",
        f"| Drive wheel front to caster sweep rear | {result['geometry']['drive_caster_x_gap_mm']:.1f} mm | Plan-projection separation |",
        f"| Motor lower envelope at axle z75 | {result['geometry']['motor_ground_clearance_mm']:.1f} mm | Connector/cable/bracket may be lower |",
        f"| Motor bracket nominal ground clearance | {P['motor_bracket_bottom_mm']:.1f} mm | Provisional minimum under rigid hardware; check fasteners/cables |",
        f"| Chassis rail / deck nominal height | {P['rail_bottom_height_mm']:.0f} / {P['deck_height_mm']:.0f} mm | Local fasteners excluded |", "",
        f"Lower aluminum plate: z118–121 mm; upper plate: z247–250 mm plus 4 mm ABS cover, total deck z254 mm. Upper 2020 rails span z227–247 and uprights z121–227. Motor top at z114.5 leaves **{result['geometry']['motor_to_lower_plate_mm']:.1f} mm** nominal clearance to the lower plate. The battery bay is raised 7 mm on four machined strips 712 and four metal end-stop spacers. Battery floor z130, body top z219 and assumed webbing top z222 leave **{result['geometry']['battery_to_upper_rail_mm']:.1f} mm** and **{result['geometry']['battery_strap_to_upper_rail_mm']:.1f} mm** to the lower face of the center rail. The plate itself is higher; it does not control this clearance. Keep buckles beside the pack. Actual connector bend, strap thickness, removal and thermal spaces remain physical checks.", "",
        "The R70 caster cylinder reaches x=210, equal to the front bumper inner plane. This is not proof of collision because caster radial extent varies with height; verify actual fork swept solids against the bumper/rail at z≈100. A clearance allowance must remain after tolerances. The revised B pivots at y±80 make their R70 sweeps reach |y|=150, with20 mm between the two complete sweep cylinders; both stay within the tire envelope |y|≤236. The 80 mm square caster spacers reach x=180, nominally touching the front lower crossrail inner plane; physical clearance or an intentional mating interface must be resolved in CAD. Lower longitudinal rails have been removed to avoid drive-hanger interference. Three340 mm lower crossrails now support the connecting3 mm plate at x−190,0,+190 mm.", "",
        "The frozen bearing centers are |y|=126.5/185.5 mm (59 mm separation), with wheel load plane at 213 mm (27.5 mm overhang). The 10 mm bearing at 185.5 reaches 190.5 axially, while the tire inner face is 190. This projected overlap is acceptable only if the actual annular tire/retainer and hub/web geometry clear the bearing housing. Verify the exact CAD stack, washers, collars, and tool access.", "",
        "## Stability through every caster swivel direction", "",
        "For each unit outward normal n, support is max(n·rear contacts, n·caster pivots − trail). This minimizes each independent caster contact over its full circle. Minimizing the resulting support distance over n gives the worst possible swivel support margin. A 0.01° normal grid is bounded conservatively by a Lipschitz error, and the reported worst contact configuration is independently checked using a convex hull and signed edge distances. Width of tire contact patches is not credited.", "",
        f"| Contact configuration | Conservative minimum edge margin | Static tip angle at z{P['cg_mm'][2]:g} | Residual after 5° + 0.3 m/s² | Residual after 5° + 0.5 m/s² |",
        "|---|---:|---:|---:|---:|",
    ]
    for name, item in stability.items():
        lines.append(f"| {name} | {item['conservative_margin_mm']:.2f} mm | {item['static_tipping_angle_deg']:.2f}° | {item['combined_slope_checks']['acceleration']['remaining_margin_mm']:.2f} mm | {item['combined_slope_checks']['braking']['remaining_margin_mm']:.2f} mm |")
    lines += ["", "Combined checks allow slope and inertial acceleration to align with the weakest edge: projection shift = h[tan(θ)+a/(g cos θ)]. They therefore cover adverse direction, not just forward climbing. Negative residual means the assumed support state can tip; it is not a prediction that every B configuration tips. A rigid four-wheel chassis can rock and transfer load between three-contact states. Front-caster unloading may also change drive-wheel traction strongly. Moving B pivots from±110 to±80 improves the one-caster margin from27.86 to38.62 mm atCGx−10,z230. WithCGx0 the margin is30.79 mm and5°+0.5 braking residual is−1.10 mm; B remains restricted to smooth level planar floors until actual contact and CG are tested.", "",
              "The confirmed280×240 mm payload footprint is centered. Its dimensions do not authorize offset placement elsewhere on the deck. For illustration, a140 mm payload offset would shift the complete22 kg robot CG by63.6 mm, consuming most of A's worst static margin and exceeding some dynamic residual margins. Secure the payload near center and measure its mass center. Tall sensor masts and battery relocation also affect this check.", "",
              "## Wheel reactions", "",
              "A's three-contact reactions are statically determinate. B's four reactions are indeterminate without compliance/stiffness data. The B table below deliberately evaluates both rear wheels plus one front caster, not an assumed equal four-way division. Ranges cover caster swivel and are numerical extrema; extrema in different columns do not necessarily occur simultaneously.", "",
              "| Mass/contact case | Caster load range | Rear +y range | Rear −y range |", "|---|---:|---:|---:|"]
    for name, item in result["loads"].items():
        front = item["front_min_max_n"]
        positive = item["rear_positive_y_min_max_n"]
        rear = item["rear_negative_y_min_max_n"]
        lines.append(f"| {name} | {front[0]:.1f}–{front[1]:.1f} N | {positive[0]:.1f}–{positive[1]:.1f} N | {rear[0]:.1f}–{rear[1]:.1f} N |")
    weak_b_load = result['loads']['22kg_B_one_caster']['rear_positive_y_min_max_n'][0]
    lines += ["", f"For B's mirror case the two rear loads exchange sides. These are level static loads; slope, acceleration, threshold forces and unequal chassis stiffness alter them. Three times the largest 30 kg rear reaction is used for the shaft screening below. In B with one front caster unloaded, the weak rear wheel can carry only {weak_b_load:.1f} N at 22 kg; at assumed friction 0.4 this permits only about {weak_b_load*0.4*0.075:.2f} N·m before slip. Summed axle traction alone therefore overstates balanced differential-drive traction in this state.", "",
              "## Traction and torque", "",
              "F=m[a+g(Crr cos θ+sin θ)]; torque per wheel=F r/2. Differential turning/caster scrub and impact are excluded. Rolling resistance 0.02–0.04 is an assumption to measure, not a TPU material property.", "",
              f"At 0.5 m/s the Ø150 mm wheel rotates at {result['motion']['wheel_rpm']:.2f} rpm; the selected 6:1 actuator motor rotates at {6*result['motion']['wheel_rpm']:.1f} rpm. The 24 V actuator rated output speed of 233 rpm exceeds this requirement.", "",
              "| Mass | Crr | 5°+0.3 m/s² force | Torque/wheel | ×1.3 allowance | Iq/wheel for allowance |", "|---|---:|---:|---:|---:|---:|"]
    for row in result["torque"]["slope_acceleration"]:
        lines.append(f"| {row['mass_kg']:.0f} kg | {row['crr']:.2f} | {row['force_n']:.2f} N | {row['torque_each_nm']:.3f} N·m | {row['torque_each_with_allowance_nm']:.3f} N·m | {row['iq_each_with_allowance_a']:.3f} A |")
    lines += ["", f"At 30 kg and Crr=0.04, the checking force is {result['torque']['slope_acceleration'][-1]['force_n']:.2f} N. Dividing by A's smallest level rear-axle normal load gives required μ≈{result['traction']['mu_using_level_minimum_rear_load']:.3f} (with 1.3 allowance: {result['traction']['mu_with_allowance']:.3f}). This is a screening comparison: actual slope/inertial load transfer depends on travel direction. Measure pull force and slip on the actual floor, including dust and caster reversal.", "",
              "[CubeMars V3.2.0 manual](https://www.cubemars.com/data/cms/202602/ak-series-prodcut-manual-v3-2-0-for-ak-3-0-robotic-actuator.pdf), accessed 2026-09-27, gives AK60-6 KV80 output coefficient 0.5994 N·m/A. Thus T_output≈0.5994 Iq; do not multiply again by six. Direct wheel torque is this output less coupling/bearing losses and inertial torque. Current is measured; wheel torque is estimated until calibrated. The firmware's representable torque/current range is not the permitted physical rating.", "",
              "Phase Iq is not battery current. Battery current is approximately total electrical input power divided by bus voltage; electrical input includes winding/driver losses and electronics. Near zero speed a loaded actuator dissipates winding heat even when mechanical power is nearly zero. A current setpoint cannot be summed as though it were battery amperage.", "",
              "## Braking and thresholds", "",
              f"Ideal stop from 0.5 m/s at 0.5 m/s²: {result['motion']['ideal_stop_distance_m']:.3f} m in {result['motion']['stop_time_s']:.1f} s. Including the assumed 100 ms delay: {result['motion']['stop_with_delay_m']:.3f} m. This omits slip, grade, caster transient forces, controller delay variation and tire deformation. Measured stopping distance determines the operating limit. This is a controlled-stop calculation. Opening the E-stop contactor can produce coasting when motor control loses power; its actual stop distance must be measured separately, and no power-off holding brake is provided.", "",
              f"Translational energy at 30 kg is {result['motion']['kinetic_energy_30kg_j']:.3f} J, plus rotational energy. Continuous 5° downhill travel releases {result['motion']['downhill_gravity_power_30kg_w']:.2f} W before rolling losses. Dump-resistor pulse and continuous ratings must cover the actual stop/grade regime even if the BMS or E-stop disconnects the battery.", "",
              "For a caster of radius r climbing a sharp step h, fixed-axle-load quasistatic push estimate is P=N√(2rh−h²)/(r−h). It is valid only for h<r and does not model tire compliance, load transfer, momentum, caster yaw or simultaneous drive-wheel contact. Use the worst 30 kg A caster load for this screening:", "",
              "| Step | Push/load ratio | Caster push | Drive torque each, before rolling losses |", "|---|---:|---:|---:|"]
    for row in result["thresholds"]:
        lines.append(f"| {row['height_mm']:.0f} mm | {row['push_to_vertical_load_ratio']:.3f} | {row['push_n']:.1f} N | {row['drive_torque_each_nm']:.2f} N·m |")
    lines += ["", "Even a 3 mm sharp lip is a material load case. Two B casters hitting together can require comparable total push to A; dividing front load in half is not a universal benefit. Treat 3/5/10 mm as test cases, not allowed obstacle ratings. Use ramps where practical; commissioning torque and available friction may prevent climbing before nominal motor torque is reached.", "",
              "## Shaft and bearing screening", "",
              "These stresses use an equivalent solid circular Ø12 mm steel shaft, E=200 GPa, and 3 N·m torsion. The selected goBILDA 2100-0012-0100 is a solid round stainless-steel shaft, so the circular section applies. Alloy/yield strength is unspecified; fatigue, couplings, surface damage and manufacturer limits must be checked separately. Confirm shaft diameter against the Ruland coupling tolerance (12.000 to 11.987 mm). Bearing-block and support-joint stiffness and screw pullout are not included; no safety factor or certified load capacity is claimed.", "",
              "| Load basis (30 kg) | 3× wheel load | Outer / inner bearing reaction | Bending stress | von Mises | Tip deflection |", "|---|---:|---:|---:|---:|---:|"]
    for name, row in result["shaft"].items():
        lines.append(f"| {name} | {row['shock_wheel_load_n']:.1f} N | {row['outer_bearing_reaction_n']:.1f} / {row['inner_bearing_reaction_n']:.1f} N | {row['bending_stress_mpa']:.1f} MPa | {row['von_mises_stress_mpa']:.1f} MPa | {row['wheel_plane_deflection_mm']:.3f} mm |")
    lines += ["", "The negative inner reaction means its support/fasteners must carry reversed load; it does not mean the bearing is unloaded. Mechanical alignment must not force the motor flange to act as a third rigid shaft support. Use the specified flexible torque connection and independently retain shaft axial position.", "",
              "## Chassis load path and elastic screening", "",
              f"The specified2020 cut list totals{result['structure']['extrusion_length_m']:.3f} m and approximately{result['structure']['extrusion_mass_kg']:.2f} kg. Two420×360×3 mm aluminum plates weigh{result['structure']['gross_plate_mass_kg']:.2f} kg before cutouts. Two169×48×16 mm stiffener bars add{result['structure']['stiffener_pair_mass_kg']:.2f} kg. These parts alone account for{result['structure']['extrusion_mass_kg']+result['structure']['gross_plate_mass_kg']+result['structure']['stiffener_pair_mass_kg']:.2f} kg of the12 kg unloaded assumption. The component mass inventory below supersedes the early12kg estimate. The30kg case is an analytical screen, not an approved operating rating.", "",
              "Payload force passes through the removable ABS covers into the upper aluminum plate, center/side 2020 rails, four metal uprights, lower plate and the purchased/machined drive supports or metal caster sleeves. ABS covers and caster spacers are not the primary sustained clamping load path. Metal sleeves must match spacer height so caster-bolt tension bypasses polymer creep. The drive cores remain structural printed parts and need separate radial, hub-torque, fatigue and warm-creep tests.", "",
              "Using [the TNUTZ EXM-2020 section](https://www.tnutz.com/product/exm-2020/) (accessed 2026-09-27), Ix=0.67 cm⁴ and an assumed aluminum modulus 69 GPa, a simply supported 400 mm rail with a center point load gives the following screening. δ=PL³/(48EI); σ=(PL/4)c/I with c=10 mm. Corner-joint compliance, slot stress concentrations, plate bending, machining cutouts and bolt-slip are omitted.", "",
              "| Illustrative beam load | Force | Bending stress | Deflection |", "|---|---:|---:|---:|"]
    for row in result['structure']['beam_cases']:
        lines.append(f"| {row['description']} | {row['force_n']:.1f} N | {row['stress_mpa']:.2f} MPa | {row['deflection_mm']:.3f} mm |")
    lines += ["", "These small elastic upper-rail beam deflections do not prove chassis stiffness or capacity. The lower frame has no longitudinal rails. An unfavorable plate-only screen led to two169×48×16 mm CNC6061 stiffener bars709/710 above the3 mm lower plate, connecting the drive hangers to transverse-frame anchors. The separate reinforced-plate assessment, anchor bearing area/edge distance, bracket connections, hanger crossbolts and printed wheel hubs remain test points. Hanger top screws are revised to M5×30 through16 mm bar+3 mm plate+1 mm washer for10 mm engagement. The final frame uses eight14059gussets with sixteenM5×8/Tnut sets, eightM6×40upright-end sets and twelveM5×10plate/Tnut sets; verify actual nut depth and outsourced M6 threads. Use washers on polymer, metal-to-metal compression stops where possible, locking nuts on through-bolts, and conservative measured clamp loads. Do not transfer a purchased metal coupling's tightening torque to ABS joints. Recheck looseness and permanent set after dwell and warm-load testing.", "",
              "The separate `verification/stiffener_screen.md`, revised 2026-10-01, evaluates the 169 mm bars with rear anchors at x−174 and front anchors at x−20, a 154 mm support span. At the conservative392.4 N one-hanger case for30kg gross, maximum nominal bar bending is7.38 MPa, deflection0.0264 mm and combined local-floor translation bound0.0437 mm for the narrower 24 mm effective plate strip. The revised Ø9.5×6.2 mm top recess leaves 9.8 mm thickness. The Ø5.5 through-hole leaves 2.25 mm to the rear edge, while the recess leaves only 0.25 mm; that thin recess lip is excluded from the load path. Assigning all392.4 N to one anchor gives nominal two-plane edge shear8.90 MPa and mean washer contact pressure11.20 MPa. This scales the prior327Nscreen by30/25; it is a conservative one-hanger assumption, not an exact wheel-to-hanger reaction. These checks omit prying, stress concentrations, washer bending and uncertain clamp preload. Preload sensitivities in the detailed report are not tightening instructions. Four12×48 mm fitted nominal2 mm roof shims close the hanger gap. At392.4N, upper576 mm² contact averages0.681MPa; the upward-open channel has only two2.5 mm wall-edge contacts totaling60 mm², averaging6.54MPa. Shim bridging/bending and actual flat contact remain unresolved. No material safety factor or local joint capacity is claimed. This does not close the coupling's 0.08 mm alignment budget: the motor feet load another plate region, and relative motion, thermal shift, joint slip and assembly errors remain unresolved. Verify with an indicator under staged load and redesign to a common motor/bearing support if needed.", "",
              "## Energy, runtime and voltage sag", "",
              f"Planning energy = 240 Wh×0.8×0.9 = **{result['energy']['planning_wh']:.1f} Wh**. The 0.9 factor is an additional system/reserve allowance, not a measured conversion efficiency. A two-hour target therefore permits {result['energy']['power_for_two_hours_w']:.1f} W average total draw. Start/stop/pivot duty and computing load remain unknown.", "",
              "| Average total electrical load | Planned runtime | Approximate current at 24 V |", "|---|---:|---:|"]
    for row in result["energy"]["runtime_cases"]:
        lines.append(f"| {row['power_w']:.0f} W | {row['runtime_h']:.2f} h | {row['nominal_bus_current_a']:.2f} A |")
    lines += ["", "Illustrative load estimates using 35 W electronics and 50–80% drivetrain efficiency appear in JSON. These assumptions are not measured efficiencies, and steady-force equations cannot predict near-stall or repeated-pivot heating. Ensure total current remains within the selected battery/BMS and connector ratings.", "",
              "Illustrative total battery+BMS+wiring resistance of 0.05–0.15 Ω gives 0.25–0.75 V sag at 5 A and 0.5–1.5 V at 10 A. These are sensitivity cases, not pack specifications. Measure voltage at the battery and motor bus during current steps, including low state of charge. The selected AK60 driver documents 18–52 V; the preferred 4S battery never reaches its minimum. Verify brake clamp operation with a full pack and during contactor opening.", "",
              "## Checks executed and physical release gates", "",
              "Automated checks passed: support-function minima agree with independently constructed convex-hull distances; support grid error is bounded; three-contact reactions sum to weight; no-load/zero-resistance force is zero; footprint dimensions and support results are finite; expected JSON/report files are generated. These checks validate the calculation implementation, not the manufactured robots.", "",
              "Before full printing: freeze payload dimensions/offset and CG limits; verify physical actuator pilot/bolt depth, battery/connector envelope, bearing/hub axial stack, caster sweep/height, tire fit samples and full current CAD clearances. Before payload operation: weigh and locate CG; measure each wheel load in caster reversal and on floor irregularities; test B contact compliance/rocking; measure tire friction and rolling resistance; calibrate current versus restrained wheel torque; test lips progressively; log current, voltage sag, temperature and braking bus energy; verify hardware E-stop and watchdog; measure actual stopping distance. No physical 10 kg capacity, threshold rating, runtime, or slope rating has been established.", ""]
    brake = [row for row in result["controlled_braking_cases"] if row["mass_kg"] == P["checking_mass_kg"]]
    brake_text = (f"At{P['checking_mass_kg']:g}kg gross, a0.5m/s² controlled deceleration requires{brake[0]['force_n']:.2f}N total and{brake[0]['torque_each_nm']:.3f}N·m braking magnitude perwheel on level ground without credit for rolling resistance. On a5° descent, the same deceleration requires{brake[1]['force_n']:.2f}N and{brake[1]['torque_each_nm']:.3f}N·m perwheel ({brake[1]['iq_each_with_allowance_a']:.3f}AIq magnitude after1.3allowance). These omit rotating inertia and wheel slip; actual sign depends on direction. At0.5m/s the descending case initially extracts{brake[1]['mechanical_power_total_w']:.2f}W mechanical power before losses. B is not approved for that slope; it is a sizing case.")
    insert_at = lines.index("## Braking and thresholds") + 2
    lines[insert_at:insert_at] = [brake_text, ""]
    inventory = result["mass_inventory"]
    mass_lines = ["## Component mass estimate", "", "This planning range uses current native solid volumes for fabricated metal, supplier masses where available, and explicit estimates for the remaining assemblies. It is not a statistical confidence interval or a measured mass. Pi/camera mass is included even though their purchase prices are excluded. Final print consumption includes removable supports/brims and must not be confused with installed mass.", "", "| Group | A range kg | B range kg | Basis |", "|---|---:|---:|---|"]
    for name, alow, ahigh, blow, bhigh, basis in inventory["rows"]:
        mass_lines.append(f"| {name} | {alow:.3f}–{ahigh:.3f} | {blow:.3f}–{bhigh:.3f} | {basis} |")
    for variant in ("A", "B"):
        empty = inventory["empty_mass_range_kg"][variant]
        loaded = inventory["loaded_mass_range_kg"][variant]
        mass_lines += ["", f"UGV {variant}: approximately **{empty[0]:.1f}–{empty[1]:.1f}kg empty**, **{loaded[0]:.1f}–{loaded[1]:.1f}kg with10kg payload**. Weigh the completed robot and measure CG before operation."]
    mass_lines += ["", "The30kg gross case covers this provisional mass range for force, wheel reaction, shaft and braking-energy calculations. It does not certify10kg payload capacity, printed strength, frame stiffness, stopping performance or operation at30kg. The22kg/25kg cases remain comparisons. Final plate and purchased-hardware masses may narrow or change this range.", "", "Purchased mass sources rechecked2026-10-01: [goBILDA channel](https://www.gobilda.com/1120-series-u-channel-3-hole-96mm-length/), [bearing block](https://www.gobilda.com/12mm-bore-heavy-duty-flange-mount-bearing-pillow-block/), [shaft](https://www.gobilda.com/2100-series-stainless-steel-round-shaft-12mm-diameter-100mm-length/), [hub](https://www.gobilda.com/1310-series-hyper-hub-12mm-bore/), and [Waveshare antenna](https://www.waveshare.com/product/iot-communication/long-range-wireless/gnss-gps/gps-external-antenna-e.htm).", ""]
    insertion = lines.index("## Swept footprint and clearances")
    lines[insertion:insertion] = mass_lines
    (OUTPUT_DIR / "engineering_report.md").write_text("\n".join(lines))


def main() -> None:
    """Calculate and save the independent engineering screening package."""
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    radius = P["drive_diameter_mm"] / 2
    geometry = {
        "footprint_length_mm": P["end_bumper_outer_x_mm"] + max(P["rear_antenna_extent_mm"], P["end_bumper_outer_x_mm"]),
        "footprint_width_mm": max(2 * P["wheel_hardware_half_width_mm"], 2 * (P["caster_b_y_mm"] + P["caster_sweep_radius_mm"])),
        "wheel_only_width_mm": 2 * P["drive_y_mm"] + P["drive_width_mm"],
        "bare_caster_sweep_radius_mm": math.hypot(P["caster_trail_mm"] + P["caster_diameter_mm"] / 2, P["caster_width_mm"] / 2),
        "drive_to_body_gap_mm": P["drive_y_mm"] - P["drive_width_mm"] / 2 - P["body_width_mm"] / 2,
        "rear_bumper_gap_mm": P["drive_x_mm"] - radius + P["end_bumper_inner_x_mm"],
        "drive_caster_x_gap_mm": P["caster_x_mm"] - P["caster_sweep_radius_mm"] - (P["drive_x_mm"] + radius),
        "motor_ground_clearance_mm": radius - P["motor_diameter_mm"] / 2,
        "motor_to_lower_plate_mm": P["lower_plate_bottom_mm"] - radius - P["motor_diameter_mm"] / 2,
        "battery_to_upper_plate_mm": P["upper_plate_bottom_mm"] - P["battery_top_mm"],
        "battery_strap_to_upper_plate_mm": P["upper_plate_bottom_mm"] - P["battery_strap_top_mm"],
        "battery_to_upper_rail_mm": P["upper_rail_bottom_mm"] - P["battery_top_mm"],
        "battery_strap_to_upper_rail_mm": P["upper_rail_bottom_mm"] - P["battery_strap_top_mm"],
    }
    geometry["length_margin_mm"] = 508 - geometry["footprint_length_mm"]
    geometry["width_margin_mm"] = 508 - geometry["footprint_width_mm"]
    support = {
        "A, rear pair + centered caster": robust_support_margin([(P["caster_x_mm"], 0)]),
        "B, all four contacts": robust_support_margin([(P["caster_x_mm"], P["caster_b_y_mm"]), (P["caster_x_mm"], -P["caster_b_y_mm"])]),
        "B, rear pair + one caster": robust_support_margin([(P["caster_x_mm"], P["caster_b_y_mm"])]),
        "B, one caster, CG x0 sensitivity": robust_support_margin([(P["caster_x_mm"], P["caster_b_y_mm"])], (0, 0, P["cg_mm"][2])),
    }
    loads = {f"{mass:g}kg_{variant}": three_contact_loads(mass, y)
             for mass in P["comparison_masses_kg"]
             for variant, y in [("A", 0), ("B_one_caster", P["caster_b_y_mm"]) ]}
    torque = {
        "level_steady": [required_torque(m, crr, 0, 0) for m in P["comparison_masses_kg"] for crr in P["rolling_coefficients"]],
        "level_acceleration": [required_torque(m, crr, 0, P["acceleration_m_s2"]) for m in P["comparison_masses_kg"] for crr in P["rolling_coefficients"]],
        "slope_acceleration": [required_torque(m, crr, P["slope_deg"], P["acceleration_m_s2"]) for m in P["comparison_masses_kg"] for crr in P["rolling_coefficients"]],
    }
    front_load = loads[f"{P['checking_mass_kg']:g}kg_A"]["front_min_max_n"][1]
    caster_radius = P["caster_diameter_mm"] / 2
    thresholds = []
    for height in [3, 5, 10]:
        assert 0 < height < caster_radius
        ratio = math.sqrt(2 * caster_radius * height - height ** 2) / (caster_radius - height)
        push = front_load * ratio
        thresholds.append({"height_mm": height, "push_to_vertical_load_ratio": ratio,
                           "push_n": push, "drive_torque_each_nm": push * radius / 2000})
    shaft = {variant: shaft_check(max(loads[f"{P['checking_mass_kg']:g}kg_" + variant]["rear_positive_y_min_max_n"][1],
                                          loads[f"{P['checking_mass_kg']:g}kg_" + variant]["rear_negative_y_min_max_n"][1]))
             for variant in ["A", "B_one_caster"]}
    usable_wh = P["battery_nominal_wh"] * P["battery_usable_fraction"] * P["energy_planning_fraction"]
    energy = {"planning_wh": usable_wh, "power_for_two_hours_w": usable_wh / P["runtime_target_h"],
              "runtime_cases": [{"power_w": power, "runtime_h": usable_wh / power, "nominal_bus_current_a": power / 24}
                                for power in [30, 45, 60, 80, 100, 120]]}
    energy["illustrative_drive_load_cases"] = []
    for case, rows in torque.items():
        for load in [row for row in rows if row["crr"] == 0.03]:
            for efficiency in [0.5, 0.8]:
                watts = 35 + load["mechanical_power_total_w"] / efficiency
                energy["illustrative_drive_load_cases"].append({"case": case, "mass_kg": load["mass_kg"],
                    "crr": 0.03, "drive_efficiency_assumption": efficiency,
                    "electronics_assumption_w": 35, "total_w": watts, "runtime_h": usable_wh / watts})
    max_force = torque["slope_acceleration"][-1]["force_n"]
    min_rear = P["checking_mass_kg"] * G - loads[f"{P['checking_mass_kg']:g}kg_A"]["front_min_max_n"][1]
    extrusion_length = (2 * 400 + 2 * 300 + 360 + 4 * 106 + 3 * 340) / 1000
    inertia = P["extrusion_second_moment_cm4"] * 1e-8
    modulus = P["aluminum_youngs_modulus_gpa"] * 1e9
    beam_cases = []
    for description, load_kg in [("Half payload on one rail", P["payload_kg"] / 2),
                                 ("All checking mass on one rail", P["checking_mass_kg"])]:
        force = load_kg * G
        beam_cases.append({"description": description, "force_n": force,
                           "stress_mpa": force * 0.4 / 4 * 0.01 / inertia / 1e6,
                           "deflection_mm": force * 0.4**3 / (48 * modulus * inertia) * 1000})
    structure = {"extrusion_length_m": extrusion_length,
                 "extrusion_mass_kg": extrusion_length * P["extrusion_kg_per_m"],
                 "gross_plate_mass_kg": 2 * 0.420 * 0.360 * 0.003 * 2700,
                 "stiffener_pair_mass_kg": 2 * 0.169 * 0.048 * 0.016 * 2700,
                 "beam_cases": beam_cases}
    result = {"parameters": P, "geometry": geometry, "stability": support,
              "loads": loads, "torque": torque, "thresholds": thresholds, "shaft": shaft,
              "structure": structure,
              "mass_inventory": estimated_mass_inventory(structure["extrusion_mass_kg"]),
              "controlled_braking_cases": [required_torque(m, 0, slope, P["braking_m_s2"]) for m in P["comparison_masses_kg"] for slope in [0, P["slope_deg"]]],
              "shaft_comparison_by_mass": {f"{mass:g}kg_{variant}": shaft_check(max(loads[f"{mass:g}kg_{variant}"]["rear_positive_y_min_max_n"][1], loads[f"{mass:g}kg_{variant}"]["rear_negative_y_min_max_n"][1])) for mass in P["comparison_masses_kg"] for variant in ["A", "B_one_caster"]},
              "energy": energy,
              "traction": {"minimum_level_rear_axle_load_n": min_rear,
                           "mu_using_level_minimum_rear_load": max_force / min_rear,
                           "mu_with_allowance": P["torque_allowance"] * max_force / min_rear},
              "motion": {"wheel_rpm": P["speed_m_s"] * 60 / (math.pi * P["drive_diameter_mm"] / 1000),
                         "ideal_stop_distance_m": P["speed_m_s"] ** 2 / (2 * P["braking_m_s2"]),
                         "stop_with_delay_m": P["speed_m_s"] ** 2 / (2 * P["braking_m_s2"]) + P["speed_m_s"] * P["control_delay_s"],
                         "stop_time_s": P["speed_m_s"] / P["braking_m_s2"],
                         "kinetic_energy_25kg_j": 0.5 * 25.0 * P["speed_m_s"] ** 2,
                         "kinetic_energy_30kg_j": 0.5 * P["checking_mass_kg"] * P["speed_m_s"] ** 2,
                         "downhill_gravity_power_30kg_w": P["checking_mass_kg"] * G * math.sin(math.radians(P["slope_deg"])) * P["speed_m_s"],
                         "downhill_gravity_power_25kg_w": 25.0 * G * math.sin(math.radians(P["slope_deg"])) * P["speed_m_s"]}}
    assert required_torque(22, 0, 0, 0)["force_n"] == 0
    assert geometry["footprint_length_mm"] <= 508 and geometry["footprint_width_mm"] <= 508
    assert support["A, rear pair + centered caster"]["conservative_margin_mm"] > 0
    (OUTPUT_DIR / "engineering_calculations.json").write_text(json.dumps(result, indent=2, allow_nan=False) + "\n")
    write_report(result)
    print("Saved engineering_calculations.json and engineering_report.md; calculation checks passed.")


if __name__ == "__main__":
    main()
