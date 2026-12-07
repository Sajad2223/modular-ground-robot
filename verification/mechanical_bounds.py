"""Independently check exported native occurrence bounds and caster sweep.

Run from the workspace root. Bounding cylinders are conservative analytical
envelopes, not exact swept B-Rep intersections or a physical clearance test.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
from pathlib import Path


SWIVEL_PREFIXES = ('111 ', '112 ', '113 ', 'B903 ', 'B904 ', 'B905 ', 'B906 ',
                   'B907 ', 'B908 ', 'B909 ', 'B910 ', 'B915 ', 'B916 ')
REQUIRED_PER_CASTER = {'111 ': 1, '112 ': 1, '113 ': 1, '161 ': 1,
                       'B903 ': 1, 'B904 ': 2, 'B905 ': 1, 'B906 ': 1,
                       'B907 ': 2, 'B908 ': 1, 'B909 ': 1, 'B910 ': 2,
                       'B911 ': 4, 'B912 ': 4, 'B913 ': 4, 'B914 ': 8,
                       'B915 ': 4, 'B916 ': 4}


def inspect(path: Path, variant: str, offset_mm: float) -> dict:
    """Read native precise bounds without altering the CAD or source report."""
    data = json.loads(path.read_text())
    rows = [o for o in data['occurrences'] if o.get('bodies') and o.get('bounds')]
    centers = [0.0] if variant == 'A' else [-offset_mm, offset_mm]
    pivot_x = 140.0
    static_bounds = [[min(o['bounds'][0][i] for o in rows) for i in range(3)],
                     [max(o['bounds'][1][i] for o in rows) for i in range(3)]]
    modules = []
    for center_y in centers:
        rotating = [o for o in rows if o['component'].startswith(SWIVEL_PREFIXES)
                    and min(centers, key=lambda y: abs(sum(p[1] for p in o['bounds']) / 2 - y)) == center_y]
        if not rotating:
            raise ValueError(f'No rotating caster bodies found at Y={center_y} mm')
        radii = [(max(math.hypot(x-pivot_x, y-center_y)
                      for x in (o['bounds'][0][0], o['bounds'][1][0])
                      for y in (o['bounds'][0][1], o['bounds'][1][1])), o['component'])
                 for o in rotating]
        radius, governing = max(radii)
        zmin = min(o['bounds'][0][2] for o in rotating)
        zmax = max(o['bounds'][1][2] for o in rotating)
        candidates = []
        for other in rows:
            if other['component'].startswith(SWIVEL_PREFIXES):
                continue
            box = other['bounds']
            vertical_overlap = min(zmax, box[1][2])-max(zmin, box[0][2])
            dx = max(box[0][0]-pivot_x, 0, pivot_x-box[1][0])
            dy = max(box[0][1]-center_y, 0, center_y-box[1][1])
            if vertical_overlap > 1e-5 and math.hypot(dx, dy) < radius-1e-5:
                candidate = {'component':other['component'], 'occurrence':other['name'],
                             'bounds_mm':box, 'disposition':'unresolved_conservative_candidate'}
                # The broad cylinder includes the wheel's radius at the crown height.
                # In this upper 0.5 mm band only the narrow fork crown is present.
                # Match the expected native envelope before using its source polygon.
                fork = next((o for o in rotating if o['component'].startswith('B903 ')), None)
                expected_fork = [[103.0,center_y-16.75,29.5],[150.0,center_y+16.75,87.5]]
                matched_fork = fork and all(abs(fork['bounds'][j][i]-expected_fork[j][i]) < 1e-5
                                           for j in (0,1) for i in (0,1,2))
                screw_xy = [(box[0][i]+box[1][i])/2 for i in (0,1)]
                matched_screw = (other['component'].startswith('B912 ') and
                                 abs(box[0][2]-87.0) < 1e-5 and abs(box[1][2]-126.0) < 1e-5 and
                                 abs(abs(screw_xy[0]-pivot_x)-24.0) < 1e-5 and
                                 abs(abs(screw_xy[1]-center_y)-24.0) < 1e-5)
                if matched_fork and matched_screw:
                    crown_radius = math.hypot(11.0,16.75)
                    shank_near_radius = math.hypot(24.0,24.0)-3.0
                    candidate.update(disposition='nominal_sweep_clear_by_upper_fork_band',
                                     vertical_overlap_band_mm=[87.0,87.5],
                                     upper_fork_radius_bound_mm=crown_radius,
                                     screw_shank_nearest_radial_surface_mm=shank_near_radius,
                                     minimum_radial_clearance_bound_mm=shank_near_radius-crown_radius,
                                     evidence='caster_hardware.py fork polygon and crown: world X129..150, local Y±16.75 at Z87..87.5; B912 nominal Ø6 shank. Native envelopes matched before applying this analytic section bound.')
                candidates.append(candidate)
        modules.append({'pivot_xy_mm':[pivot_x,center_y], 'radius_bound_mm':radius,
                        'governing_component':governing, 'rotating_z_range_mm':[zmin,zmax],
                        'sweep_candidates':candidates})
    complete = [static_bounds[0][:], static_bounds[1][:]]
    for module in modules:
        for i in (0, 1):
            complete[0][i] = min(complete[0][i], module['pivot_xy_mm'][i]-module['radius_bound_mm'])
            complete[1][i] = max(complete[1][i], module['pivot_xy_mm'][i]+module['radius_bound_mm'])
    dimensions = [complete[1][i]-complete[0][i] for i in (0,1)]
    counts = {prefix.strip():{'actual':sum(o['component'].startswith(prefix) for o in rows),
                              'expected':quantity*len(centers)}
              for prefix,quantity in REQUIRED_PER_CASTER.items()}
    return {'date':'2026-10-01', 'variant':variant, 'source':str(path),
            'source_sha256':hashlib.sha256(path.read_bytes()).hexdigest(),
            'native_timeline_issues':data['issues'], 'static_bounds_mm':static_bounds,
            'complete_swept_bounds_mm':complete, 'complete_footprint_mm':dimensions,
            'footprint_margin_to_508_mm':[508-d for d in dimensions],
            'footprint_pass':all(d <= 508 for d in dimensions), 'caster_modules':modules,
            'sweep_candidates_resolved':all(c['disposition'] != 'unresolved_conservative_candidate'
                                            for m in modules for c in m['sweep_candidates']),
            'fork_geometry_source_sha256':hashlib.sha256((path.parent.parent/'cad/caster_hardware.py').read_bytes()).hexdigest(),
            'caster_count_checks':counts, 'caster_counts_pass':all(c['actual']==c['expected'] for c in counts.values()),
            'between_caster_sweep_bounds_mm':(2*offset_mm-sum(m['radius_bound_mm'] for m in modules)) if variant=='B' else None,
            'between_70mm_reserve_cylinders_mm':2*offset_mm-140 if variant=='B' else None,
            'status':'Analytical bounds audit of nominal CAD geometry; provisional fork, cables and purchased envelopes require measurement',
            'limits':['Uses exact exported occurrence boxes, then conservative corner-distance cylinders.',
                      'Does not substitute for the native positive-volume interference report.',
                      'Cables, real connector bends and tool/removal paths are not fully represented.',
                      'Caster donor fork and axle dimensions are provisional; recheck full swivel sweep with delivered hardware.',
                      'No physical ground-clearance, fit, payload or dynamic stability test has occurred.']}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('inspection', type=Path)
    parser.add_argument('--variant', choices=['A','B'], required=True)
    parser.add_argument('--caster-offset-mm', type=float, default=80.0)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    result = inspect(args.inspection, args.variant, args.caster_offset_mm)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2)+'\n')
    print(json.dumps({key:result[key] for key in ('variant','complete_footprint_mm','footprint_pass','caster_counts_pass')}, indent=2))


if __name__ == '__main__':
    main()
