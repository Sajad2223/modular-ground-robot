"""Independently inspect exported wheel STLs without modifying their geometry.

Run from the UGV project root. Mesh topology is checked after merging positions
to 0.00001 mm. Radial intersection scans are sampled geometry checks, not a
complete CAD interference proof, simulation, or physical fit/load test.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import struct
from collections import Counter
from pathlib import Path

import numpy as np


PROJECT = Path(__file__).resolve().parents[1]
DEFAULT_MESH_DIR = PROJECT / "cad" / "development_meshes"
DEFAULT_OUTPUT = PROJECT / "verification" / "wheel_audit.json"
MERGE_DECIMALS = 5
AREA_TOLERANCE_MM2 = 1e-10
ANGLE_STEP_DEG = 0.5
RAY_STATS = Counter()


def read_stl(path: Path) -> tuple[np.ndarray, np.ndarray]:
    """Read binary or ASCII STL as unmodified triangles and stored normals."""
    data = path.read_bytes()
    count = struct.unpack("<I", data[80:84])[0] if len(data) >= 84 else 0
    if len(data) == 84 + count * 50:
        dtype = np.dtype([("normal", "<f4", (3,)), ("v", "<f4", (3, 3)), ("attribute", "<u2")])
        records = np.frombuffer(data, dtype=dtype, count=count, offset=84)
        return records["v"].astype(float), records["normal"].astype(float)
    vertices, normals = [], []
    for line in data.decode("ascii").splitlines():
        terms = line.strip().split()
        if terms[:2] == ["facet", "normal"]:
            normals.append([float(x) for x in terms[2:]])
        if terms[:1] == ["vertex"]:
            vertices.append([float(x) for x in terms[1:]])
    return np.asarray(vertices).reshape(-1, 3, 3), np.asarray(normals)


def inspect_topology(path: Path, triangles: np.ndarray, stored_normals: np.ndarray) -> dict:
    """Check scale, edge incidence, connectedness, orientation and tiny facets."""
    merged, inverse = np.unique(np.round(triangles.reshape(-1, 3), MERGE_DECIMALS), axis=0, return_inverse=True)
    faces = inverse.reshape(-1, 3)
    cross = np.cross(triangles[:, 1] - triangles[:, 0], triangles[:, 2] - triangles[:, 0])
    areas = np.linalg.norm(cross, axis=1) / 2
    volume = float(np.einsum("ij,ij->i", triangles[:, 0], np.cross(triangles[:, 1], triangles[:, 2])).sum() / 6)
    directed = np.concatenate([faces[:, [0, 1]], faces[:, [1, 2]], faces[:, [2, 0]]])
    edges, counts = np.unique(np.sort(directed, axis=1), axis=0, return_counts=True)
    unique_directed, directed_counts = np.unique(directed, axis=0, return_counts=True)
    orientation_consistent = bool(np.all(counts == 2) and np.all(directed_counts == 1) and len(unique_directed) == 2 * len(edges))
    parent = np.arange(len(merged))

    def find(index: int) -> int:
        while parent[index] != index:
            parent[index] = parent[parent[index]]
            index = int(parent[index])
        return index

    for a, b in edges:
        root_a, root_b = find(int(a)), find(int(b))
        if root_a != root_b:
            parent[root_b] = root_a
    component_sizes = Counter(find(int(face[0])) for face in faces)
    _, face_counts = np.unique(np.sort(faces, axis=1), axis=0, return_counts=True)
    bounds = np.array([triangles.min(axis=(0, 1)), triangles.max(axis=(0, 1))])
    size = bounds[1] - bounds[0]
    # A centered 236 mm square leaves 10 mm around the 256 mm nominal plate.
    # This conservative box does not replace printer-profile exclusion checks.
    printer_fit = bool(size[0] <= 236 and size[1] <= 236 and size[2] <= 250)
    bad_normal = (np.einsum("ij,ij->i", cross, stored_normals) < -1e-9).sum()
    nonfinite = int((~np.isfinite(triangles)).sum())
    return {
        "file": str(path.relative_to(PROJECT)),
        "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        "triangle_count": len(triangles),
        "merged_vertex_count": len(merged),
        "merge_tolerance_decimal_places_mm": MERGE_DECIMALS,
        "bounds_mm": bounds.tolist(),
        "size_mm": size.tolist(),
        "surface_area_mm2": float(areas.sum()),
        "signed_volume_mm3": volume,
        "minimum_triangle_area_mm2": float(areas.min()),
        "degenerate_triangle_count": int((areas <= AREA_TOLERANCE_MM2).sum()),
        "duplicate_triangle_count": int((face_counts - 1).sum()),
        "nonfinite_coordinate_count": nonfinite,
        "boundary_edge_count": int((counts == 1).sum()),
        "nonmanifold_edge_count": int((counts > 2).sum()),
        "closed_two_manifold_edges": bool(np.all(counts == 2)),
        "consistent_winding": orientation_consistent,
        "outward_orientation": bool(volume > 0 and orientation_consistent),
        "stored_normal_disagreement_count": int(bad_normal),
        "connected_components": len(component_sizes),
        "component_triangle_counts": sorted(component_sizes.values(), reverse=True),
        "fits_236mm_square_with_10mm_nominal_brim_allowance": printer_fit,
        "slicer_build_profile_check": "NOT PERFORMED; exclusion areas and extrusion paths require native slicer check",
        "individual_print_translation_z_mm": float(-bounds[0, 2]),
        "basic_mesh_pass": bool(nonfinite == 0 and np.all(counts == 2) and orientation_consistent and volume > 0 and np.all(areas > AREA_TOLERANCE_MM2) and np.all(face_counts == 1) and len(component_sizes) == 1 and printer_fit),
    }


def radial_intervals(triangles: np.ndarray, z: float, angle: float) -> list[tuple[float, float]]:
    """Intersect a ray from the axis with triangles and pair sorted crossings."""
    # Only triangles spanning this axial slice can contribute.
    subset = triangles[(triangles[:, :, 2].min(axis=1) <= z) & (triangles[:, :, 2].max(axis=1) >= z)]
    if not len(subset):
        return []
    origin = np.array([0.0, 0.0, z])
    direction = np.array([math.cos(angle), math.sin(angle), 0.0])
    edge_1 = subset[:, 1] - subset[:, 0]
    edge_2 = subset[:, 2] - subset[:, 0]
    h = np.cross(direction, edge_2)
    det = np.einsum("ij,ij->i", edge_1, h)
    good = np.abs(det) > 1e-10
    inverse = np.zeros_like(det)
    inverse[good] = 1 / det[good]
    displacement = origin - subset[:, 0]
    u = inverse * np.einsum("ij,ij->i", displacement, h)
    q = np.cross(displacement, edge_1)
    v = inverse * np.einsum("j,ij->i", direction, q)
    distance = inverse * np.einsum("ij,ij->i", edge_2, q)
    valid = good & (u >= -1e-8) & (v >= -1e-8) & (u + v <= 1 + 1e-8) & (distance > 1e-7)
    hits = np.unique(np.round(distance[valid], 5))
    if len(hits) % 2:
        # Ray hits a vertex/tangent. Avoid claiming an interval from ambiguous parity.
        RAY_STATS["ambiguous_odd_crossings"] += 1
        return []
    RAY_STATS["even_crossings"] += 1
    return list(zip(hits[::2].tolist(), hits[1::2].tolist()))


def inspect_wheel_pair(meshes: dict[str, np.ndarray], core_id: str, tire_id: str,
                       flange_id: str, key_count: int, core_radius: float,
                       target_key_radius: float, target_groove_radius: float,
                       key_slice_z: float, probe_z: list[float]) -> dict:
    """Check visible key protrusion, matching voids, tread and sampled overlap."""
    core, tire, flange = meshes[core_id], meshes[tire_id], meshes[flange_id]
    RAY_STATS.clear()
    key_samples = []
    for index in range(key_count):
        angle = 2 * math.pi * index / key_count
        core_intervals = radial_intervals(core, key_slice_z, angle)
        tire_intervals = radial_intervals(tire, key_slice_z, angle)
        c = max((end for start, end in core_intervals), default=None)
        t = min((start for start, end in tire_intervals), default=None)
        key_samples.append({"angle_deg": math.degrees(angle), "core_outer_radius_mm": c,
                            "tire_inner_radius_mm": t,
                            "radial_clearance_mm": t - c if c is not None and t is not None else None})
    valley = math.pi / key_count
    core_valley = radial_intervals(core, key_slice_z, valley)
    tire_valley = radial_intervals(tire, key_slice_z, valley)
    samples = []
    min_clearance = math.inf
    min_tire_thickness = math.inf
    thickness_location = None
    for z in probe_z:
        for deg in np.arange(0.137, 360, ANGLE_STEP_DEG):
            angle = math.radians(float(deg))
            ci = radial_intervals(core, z, angle)
            ti = radial_intervals(tire, z, angle)
            fi = radial_intervals(flange, z, angle)
            if ti and z < float(tire[:, :, 2].max()) - 0.6:
                # Tire samples below modeled ID compare full annulus wall thickness.
                a, b = min(ti, key=lambda interval: interval[1] - interval[0])
                if b - a < min_tire_thickness:
                    min_tire_thickness = b - a
                    thickness_location = {"z_mm": z, "angle_deg": round(float(deg), 3),
                                          "inner_radius_mm": a, "outer_radius_mm": b}
            if ci and ti:
                min_clearance = min(min_clearance, min(a for a, b in ti) - max(b for a, b in ci))
            for label, first, second in (("core_tire", ci, ti), ("core_flange", ci, fi), ("tire_flange", ti, fi)):
                for a, b in first:
                    for c, d in second:
                        overlap = min(b, d) - max(a, c)
                        if overlap > 0.01:
                            samples.append({"pair": label, "z_mm": z, "angle_deg": round(float(deg), 3),
                                            "overlap_radial_mm": round(overlap, 5),
                                            "intersection_interval_mm": [max(a, c), min(b, d)]})
    grouped = Counter(row["pair"] for row in samples)
    max_overlap = {}
    for label in grouped:
        worst = max((row for row in samples if row["pair"] == label), key=lambda row: row["overlap_radial_mm"])
        max_overlap[label] = worst
    key_pass = all(row["core_outer_radius_mm"] is not None and abs(row["core_outer_radius_mm"] - target_key_radius) < 0.05
                   and row["tire_inner_radius_mm"] is not None and abs(row["tire_inner_radius_mm"] - target_groove_radius) < 0.05
                   and row["radial_clearance_mm"] > 0.20 for row in key_samples)
    return {
        "parts": [core_id, tire_id, flange_id],
        "section_z_mm": key_slice_z,
        "expected_core_base_radius_mm": core_radius,
        "key_center_samples": key_samples,
        "core_valley_outer_radius_mm": max((b for a, b in core_valley), default=None),
        "tire_valley_inner_radius_mm": min((a for a, b in tire_valley), default=None),
        "all_expected_keys_protrude_and_grooves_match_sampled": key_pass,
        "minimum_sampled_core_tire_radial_clearance_mm": min_clearance if math.isfinite(min_clearance) else None,
        "minimum_sampled_tire_radial_thickness_mm": min_tire_thickness if math.isfinite(min_tire_thickness) else None,
        "minimum_thickness_sample_location": thickness_location,
        "ray_crossing_statistics": dict(RAY_STATS),
        "sampled_positive_volume_overlap_found": bool(samples),
        "overlap_samples_by_pair": dict(grouped),
        "worst_overlap_sample_by_pair": max_overlap,
        "first_overlap_samples": samples[:12],
        "scan_z_mm": probe_z,
        "scan_angle_step_deg": ANGLE_STEP_DEG,
        "limits": "Sampled slices/rays can miss small interference, fillet minima and unsampled details. Mating surfaces at equal Z are intentionally not interpreted as volume overlap. Physical fits and torque capacity remain unverified.",
    }


def draw_sections(meshes: dict[str, np.ndarray], output: Path) -> None:
    """Draw actual triangulated STL sections, without replacing them by CAD ideals."""
    from PIL import Image, ImageDraw, ImageFont

    canvas = Image.new("RGB", (1800, 1280), "#f8fafc")
    draw = ImageDraw.Draw(canvas)
    title_font = ImageFont.load_default(size=35)
    label_font = ImageFont.load_default(size=24)
    small_font = ImageFont.load_default(size=20)
    draw.text((45, 25), "Exported wheel geometry: independent mesh sections", fill="#172033", font=title_font)
    draw.text((45, 78), "Section at local Z = 10.123 mm. Outlines come directly from the exported STL triangles.", fill="#44536b", font=label_font)

    def section_lines(triangles: np.ndarray) -> list[np.ndarray]:
        result = []
        for triangle in triangles:
            intersections = []
            for a, b in zip(triangle, np.roll(triangle, -1, axis=0)):
                if (a[2] - 10.123) * (b[2] - 10.123) < 0:
                    intersections.append(a[:2] + (10.123 - a[2]) / (b[2] - a[2]) * (b[:2] - a[:2]))
            if len(intersections) == 2:
                result.append(np.asarray(intersections))
        return result

    colors = {"core": "#225fb5", "tire": "#d67819"}
    for row, (name, ids, radius, zoom) in enumerate([
        ("Drive wheel", ("101", "102"), 80, (57, 77, -13, 13)),
        ("Caster wheel", ("111", "112"), 41, (26, 39, -8.5, 8.5)),
    ]):
        y0 = 145 + row * 515
        line_groups = [section_lines(meshes[pid]) for pid in ids]
        for column, extent in enumerate([(-radius, radius, -radius, radius), zoom]):
            x0 = 45 + column * 880
            draw.rounded_rectangle((x0, y0, x0 + 825, y0 + 475), radius=15, fill="white", outline="#ccd5e2", width=2)
            heading = name if column == 0 else name + ": key / groove detail"
            draw.text((x0 + 20, y0 + 13), heading, fill="#172033", font=label_font)
            xmin, xmax, ymin, ymax = extent
            scale = min(660 / (xmax - xmin), 320 / (ymax - ymin))
            cx, cy = x0 + 412, y0 + 247
            center_x, center_y = (xmin + xmax) / 2, (ymin + ymax) / 2
            def xy(point):
                return cx + (point[0] - center_x) * scale, cy - (point[1] - center_y) * scale
            for group, color in zip(line_groups, colors.values()):
                for segment in group:
                    midpoint = segment.mean(axis=0)
                    if xmin <= midpoint[0] <= xmax and ymin <= midpoint[1] <= ymax:
                        draw.line([xy(segment[0]), xy(segment[1])], fill=color, width=3)
            label = f"ABS {ids[0]}  |  TPU {ids[1]}" if column == 0 else "Nominal radial key clearance: 0.30 mm"
            draw.text((x0 + 20, y0 + 435), label, fill="#44536b", font=small_font)
    draw.text((45, 1195), "Blue = rigid core. Orange = TPU tire. Keys remain raised; grooves are matching voids.", fill="#172033", font=label_font)
    draw.text((45, 1230), "A sampled geometry check is not a load simulation, slicer check, or physical fit/traction test.", fill="#44536b", font=small_font)
    output.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(output)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mesh-dir", type=Path, default=DEFAULT_MESH_DIR)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--preview", type=Path, help="Optional actual-mesh section PNG")
    parser.add_argument("--date", default="2026-10-01", help="Audit date in YYYY-MM-DD form")
    args = parser.parse_args()
    meshes, checks = {}, {}
    for path in sorted(args.mesh_dir.rglob("*.stl")):
        if path.stem in meshes:
            raise ValueError(f"Duplicate printed ID {path.stem} under {args.mesh_dir}")
        triangles, normals = read_stl(path)
        meshes[path.stem] = triangles
        checks[path.stem] = inspect_topology(path, triangles, normals)
    if not meshes:
        raise SystemExit("No STL files found in the selected directory.")
    pairs = {}
    if all(pid in meshes for pid in ("101", "102", "103")):
        pairs["drive"] = inspect_wheel_pair(meshes, "101", "102", "103", 12, 63, 66, 66.3,
            10.123, [3.4, 10.123, 20.123, 25.123, 30.123, 35.123, 42.6, 43.05, 43.15, 43.25])
    if all(pid in meshes for pid in ("111", "112", "113")):
        pairs["caster"] = inspect_wheel_pair(meshes, "111", "112", "113", 8, 30, 32, 32.3,
            10.123, [2.4, 4.123, 10.123, 15.123, 22.123, 24.1, 24.55, 24.65, 25.9, 26.3, 26.55, 26.65, 26.8, 27.8])
        angle = math.radians(17)
        pairs["caster"]["bearing_retainer_inner_radii_mm"] = {
            "rear_lip_z0_5": min(a for a, b in radial_intervals(meshes["111"], 0.5, angle)),
            "barrel_z10_123": min(a for a, b in radial_intervals(meshes["111"], 10.123, angle)),
            "front_lip_z27_8": min(a for a, b in radial_intervals(meshes["113"], 27.8, angle)),
        }
        # Read the actual four conical head-seat rims, independent of native
        # feature names. The corrected outer diameter is7mm atZ28.5.
        vertices = np.unique(meshes["113"].reshape(-1, 3), axis=0)
        counterseats = []
        for x, y in [(19, 0), (0, 19), (-19, 0), (0, -19)]:
            radii = np.hypot(vertices[:, 0] - x, vertices[:, 1] - y)
            rim = radii[(np.abs(vertices[:, 2]-28.5)<1e-4) & (radii>2) & (radii<4)]
            throat = vertices[(np.abs(radii-1.7)<1e-4) & (vertices[:, 2]<28.4)]
            low_z = float(throat[:, 2].max()) if len(throat) else None
            counterseats.append({"center_xy_mm":[x,y],
                "measured_top_diameter_min_mm":float(2*rim.min()) if len(rim) else None,
                "measured_top_diameter_max_mm":float(2*rim.max()) if len(rim) else None,
                "measured_cone_lower_z_mm":low_z,
                "measured_counterseat_depth_mm":28.5-low_z if low_z is not None else None,
                "physical_head_fit":"NOT TESTED"})
        pairs["caster"]["actual_counterseat_mesh_dimensions"] = counterseats
    report = {
        "date": args.date,
        "purpose": "Independent read-only STL audit; no files normalized, repaired, or rescaled",
        "units_assumption": "millimeters, compared to explicit CAD design dimensions",
        "mesh_checks": checks,
        "wheel_section_checks": pairs,
        "all_basic_mesh_checks_pass": all(check["basic_mesh_pass"] for check in checks.values()),
        "any_sampled_component_interference": any(check["sampled_positive_volume_overlap_found"] for check in pairs.values()),
        "physical_validation": "NOT PERFORMED",
        "slicer_verification": "NOT PERFORMED BY THIS SCRIPT",
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2) + "\n")
    if args.preview:
        draw_sections(meshes, args.preview)
    print(json.dumps({"files": len(checks), "basic_mesh_pass": report["all_basic_mesh_checks_pass"],
                      "sampled_interference": report["any_sampled_component_interference"],
                      "results": str(args.output)}, indent=2))


if __name__ == "__main__":
    main()
