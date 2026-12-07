#!/usr/bin/env python3
"""Create and audit native Bambu Studio P1S projects from a plate manifest.

Run from the UGV workspace root. Inputs are new project STLs only. The manifest
contains plates with name, material (ABS or TPU), supports, and parts containing
file, quantity, and optional rotation_deg [X,Y,Z]. File paths are relative to
the manifest. Output paths and scratch paths are explicit command arguments.
"""

import argparse
from collections import Counter
import hashlib
import json
import math
from pathlib import Path
import re
import shlex
import shutil
import struct
import subprocess
import xml.etree.ElementTree as ET
from zipfile import ZipFile


APP = Path('/Applications/BambuStudio.app/Contents/MacOS/BambuStudio')
PROFILES = APP.parent.parent / 'Resources/profiles/BBL'
MACHINE = 'Bambu Lab P1S 0.4 nozzle'
PROCESS = '0.20mm Standard @BBL X1C'  # Bundled compatibility includes P1S.
MATERIALS = {
    'ABS': {'profile': 'Bambu ABS @BBL P1S 0.4 nozzle', 'brim': 8,
            'fill': '50%', 'pattern': 'gyroid', 'density': 1.04},
    'TPU': {'profile': 'Bambu TPU 95A HF @BBL P1S', 'brim': 2,
            'fill': '100%', 'pattern': 'zig-zag', 'density': 1.22},
}


def flattened_profile(name: str, index: dict, ancestors=()) -> dict:
    """Resolve system inheritance and included G-code templates explicitly."""
    if name in ancestors:
        raise ValueError(f'Profile inheritance cycle: {ancestors + (name,)}')
    data = json.loads(index[name].read_text())
    result = {}
    if data.get('inherits'):
        result.update(flattened_profile(data['inherits'], index, ancestors + (name,)))
    for included in data.get('include', []):
        result.update(flattened_profile(included, index, ancestors + (name,)))
    result.update(data)
    for key in ('inherits', 'include'):
        result.pop(key, None)
    return result


def oriented_stl(source: Path, destination: Path, angles: list) -> dict:
    """Rotate a binary or ASCII STL without scaling; move its minimum Z to zero."""
    raw = source.read_bytes()
    count = struct.unpack_from('<I', raw, 80)[0] if len(raw) >= 84 else 0
    if len(raw) == 84 + 50 * count:
        triangles = [list(struct.unpack_from('<12fH', raw, 84 + 50*i)[3:12])
                     for i in range(count)]
    else:
        vertices = re.findall(rb'\bvertex\s+([-+\deE.]+)\s+([-+\deE.]+)\s+([-+\deE.]+)', raw)
        if not vertices or len(vertices) % 3:
            raise ValueError(f'Cannot read STL triangles: {source}')
        triangles = [[float(c) for v in vertices[i:i+3] for c in v]
                     for i in range(0, len(vertices), 3)]
    if len(angles) != 3:
        raise ValueError('rotation_deg must have three angles')
    c = [math.cos(math.radians(a)) for a in angles]
    s = [math.sin(math.radians(a)) for a in angles]
    for tri in triangles:
        for i in (0, 3, 6):
            x, y, z = tri[i:i+3]
            y, z = c[0]*y-s[0]*z, s[0]*y+c[0]*z
            x, z = c[1]*x+s[1]*z, -s[1]*x+c[1]*z
            x, y = c[2]*x-s[2]*y, s[2]*x+c[2]*y
            tri[i:i+3] = [x, y, z]
    lo = [min(t[i] for t in triangles for i in range(a, 9, 3)) for a in range(3)]
    hi = [max(t[i] for t in triangles for i in range(a, 9, 3)) for a in range(3)]
    with destination.open('wb') as out:
        out.write(b'UGV print orientation only; units mm'.ljust(80, b'\0'))
        out.write(struct.pack('<I', len(triangles)))
        for t in triangles:
            for i in (2, 5, 8):
                t[i] -= lo[2]
            u = [t[i+3]-t[i] for i in range(3)]
            v = [t[i+6]-t[i] for i in range(3)]
            normal = [u[1]*v[2]-u[2]*v[1], u[2]*v[0]-u[0]*v[2], u[0]*v[1]-u[1]*v[0]]
            length = math.sqrt(sum(x*x for x in normal))
            if length <= 1e-12:
                raise ValueError(f'Degenerate STL facet in {source}')
            out.write(struct.pack('<12fH', *[x/length for x in normal], *t, 0))
    return {'file': str(source), 'sha256': hashlib.sha256(raw).hexdigest(),
            'rotation_deg': angles, 'triangle_count': len(triangles),
            'oriented_size_mm': [hi[a]-lo[a] for a in range(3)]}


def extrusion_preview(gcode: str, output: Path) -> dict:
    """Audit deposited paths and render actual first-layer XY lines as an SVG.

    Machine purge, wipe and parking sequences are excluded. Arcs are disabled
    in the project so every model extrusion can be checked as a line segment.
    """
    position = {'X': 0., 'Y': 0., 'Z': 0., 'E': 0.}
    relative_e = False
    feature = 'Custom'
    first_height = None
    layer_height = None
    segments = []
    violations = []
    counts = Counter()
    z_range = [float('inf'), float('-inf')]
    for line in gcode.splitlines():
        if line.startswith('; Z_HEIGHT:'):
            layer_height = float(line.split(':')[1])
            if first_height is None:
                first_height = layer_height
        if line.startswith('; FEATURE:'):
            feature = line.split(':', 1)[1].strip()
        words = line.split(';', 1)[0].split()
        if not words:
            continue
        if words[0] == 'M83': relative_e = True
        if words[0] == 'M82': relative_e = False
        values = {w[0]: float(w[1:]) for w in words[1:]
                  if re.fullmatch(r'[XYZE][-+0-9.]+', w)}
        if words[0] == 'G92':
            position.update(values)
        if words[0] not in ('G0', 'G1', 'G2', 'G3'):
            continue
        old = position.copy()
        position.update(values)
        extrusion = values.get('E', 0) if relative_e else values.get('E', old['E']) - old['E']
        if extrusion <= 0 or layer_height is None or feature in ('Custom', 'Flush', 'Undefined'):
            continue
        if not any(k in values for k in ('X', 'Y')):
            continue
        if words[0] in ('G2', 'G3'):
            raise ValueError('Unexpected model extrusion arc; linear path audit required')
        counts[feature] += 1
        for point in (old, position):
            if not (0.3 <= point['X'] <= 255.7 and 0.3 <= point['Y'] <= 255.7):
                violations.append('Model extrusion outside256mm bed with0.3mm half-bead margin')
            if not (0 <= point['Z'] <= 250):
                violations.append('Model extrusion outside configured250mm printable height')
            z_range[0] = min(z_range[0],point['Z'])
            z_range[1] = max(z_range[1],point['Z'])
        # Segment/rectangle clipping checks paths that cross the forbidden
        # corner even when neither endpoint falls inside it. Expand0.3mm for
        # a conservative half-bead allowance on the standard0.4mm profile.
        enter, leave = 0., 1.
        intersects = True
        for axis,lower,upper in (('X',-0.3,18.3),('Y',-0.3,28.3)):
            delta = position[axis]-old[axis]
            if abs(delta) < 1e-12:
                if not lower <= old[axis] <= upper: intersects = False; break
            else:
                t0,t1 = sorted(((lower-old[axis])/delta,(upper-old[axis])/delta))
                enter,leave = max(enter,t0),min(leave,t1)
                if enter > leave: intersects = False; break
        if intersects:
            violations.append('Model extrusion intersects P1S front-left exclusion area plus0.3mm margin')
        if layer_height == first_height:
            segments.append((old['X'], old['Y'], position['X'], position['Y'], feature))
    colors = {'Brim': '#e69500', 'Outer wall': '#176ab0', 'Inner wall': '#48a0da',
              'Bottom surface': '#30804c', 'Support': '#af3f96', 'Support interface': '#df73c5'}
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="-8 -15 272 291">',
           '<rect x="0" y="0" width="256" height="256" fill="white" stroke="#333"/>',
           '<g transform="translate(0 256) scale(1 -1)">',
           '<rect x="0" y="0" width="18" height="28" fill="#edc7c7"/>']
    for x1, y1, x2, y2, kind in segments:
        color = colors.get(kind, '#555')
        svg.append(f'<path d="M{x1:.3f},{y1:.3f}L{x2:.3f},{y2:.3f}" fill="none" stroke="{color}" stroke-width="0.35"/>')
    svg += ['</g>', '<text x="0" y="-5" font-size="5">Actual first-layer extrusion paths; P1S 256 mm bed</text>',
            '<text x="0" y="265" font-size="4">Orange: brim; blue: walls; green: bottom fill; pink: excluded region</text>', '</svg>']
    output.write_text('\n'.join(svg))
    if not counts:
        raise ValueError('No deposited model extrusion paths found')
    return {'deposited_line_segments_by_feature': dict(counts),
            'first_layer_height_mm': first_height, 'first_layer_segment_count': len(segments),
            'model_extrusion_z_range_mm': z_range, 'exclusion_half_bead_margin_mm':0.3,
            'path_violations': sorted(set(violations))}


def run_plate(plate: dict, manifest: Path, output_root: Path, scratch_root: Path, index: dict) -> dict:
    material = plate['material']
    settings = MATERIALS[material]
    name = plate['name']
    if not re.fullmatch(r'[A-Za-z0-9_-]+', name):
        raise ValueError('Plate names may contain letters, numbers, underscores and hyphens')
    output = output_root / name
    scratch = scratch_root / name
    output.mkdir(parents=True, exist_ok=True)
    scratch.mkdir(parents=True, exist_ok=True)
    if (output / f'{name}.3mf').exists():
        raise FileExistsError(f'Refusing to overwrite existing project: {output}')
    machine = flattened_profile(MACHINE, index)
    process = flattened_profile(PROCESS, index)
    filament = flattened_profile(settings['profile'], index)
    if material == 'TPU' and plate.get('supports', False):
        raise ValueError('TPU support removal requires a specific review; this workflow prohibits automatic TPU supports')
    process.update({'wall_loops': '6', 'sparse_infill_density': settings['fill'],
                    'sparse_infill_pattern': settings['pattern'], 'brim_type': 'outer_only',
                    'brim_width': str(settings['brim']), 'brim_object_gap': '0.1',
                    'enable_support': '1' if plate.get('supports', False) else '0',
                    'support_type': 'normal(auto)', 'support_on_build_plate_only': '1',
                    'curr_bed_type': 'Textured PEI Plate', 'print_sequence': 'by layer',
                    'enable_arc_fitting': '0'})
    for kind, data in [('machine', machine), ('process', process), ('filament', filament)]:
        (output / f'{kind}.json').write_text(json.dumps(data, indent=2)+'\n')
    inputs, quantities, input_info = [], [], []
    for part in plate['parts']:
        source = (manifest.parent / part['file']).resolve()
        quantity = part.get('quantity', 1)
        if not isinstance(quantity, int) or quantity < 1:
            raise ValueError('Every part quantity must be a positive integer')
        oriented = scratch / f'{len(inputs)+1:02d}_{source.name}'
        detail = oriented_stl(source, oriented, part.get('rotation_deg', [0, 0, 0]))
        if max(detail['oriented_size_mm'][:2]) + 2*settings['brim'] > 252:
            raise ValueError(f'Insufficient bed/brim margin: {source.name}')
        if detail['oriented_size_mm'][2] > 250:
            raise ValueError(f'Part exceeds P1S profile height: {source.name}')
        detail['quantity'] = quantity
        input_info.append(detail)
        inputs.append(str(oriented))
        quantities.append(str(quantity))
    cache = output / 'slicedata'
    cache.mkdir(exist_ok=True)
    command = [str(APP), '--debug', '3', '--load-settings',
               f'{output / "machine.json"};{output / "process.json"}',
               '--load-filaments', str(output / 'filament.json'),
               '--clone-objects', ','.join(quantities), '--arrange', '1', '--orient', '0',
               '--avoid-extrusion-cali-region', '--export-slicedata', str(cache),
               '--slice', '0', '--export-3mf', f'{name}.3mf', '--outputdir', str(output), *inputs]
    (output / 'command.txt').write_text(shlex.join(command)+'\n')
    with (output / 'slicer.log').open('w') as log:
        run = subprocess.run(command, stdout=log, stderr=subprocess.STDOUT)
    if run.returncode != 0:
        raise RuntimeError(f'Bambu Studio returned {run.returncode}; see {output / "slicer.log"}')
    result = json.loads((output / 'result.json').read_text())
    if result['return_code'] != 0 or len(result['sliced_plates']) != 1:
        raise ValueError(f'Expected one successful plate; inspect {output / "result.json"}')
    with ZipFile(output / f'{name}.3mf') as archive:
        if archive.testzip(): raise ValueError('Native 3MF ZIP checksum failure')
        project = json.loads(archive.read('Metadata/project_settings.config'))
        footprint = json.loads(archive.read('Metadata/plate_1.json'))
        gcode = archive.read('Metadata/plate_1.gcode').decode()
        model_settings = ET.fromstring(archive.read('Metadata/model_settings.config'))
        instance_count = len(model_settings.findall('plate/model_instance'))
        if instance_count != sum(int(q) for q in quantities):
            raise ValueError(f'Quantity mismatch: expected {quantities}, exported {instance_count} instances')
        for field, expected in [('printer_model', 'Bambu Lab P1S'), ('brim_width', str(settings['brim'])),
                                ('wall_loops', '6'), ('sparse_infill_density', settings['fill']),
                                ('sparse_infill_pattern', settings['pattern']),
                                ('curr_bed_type', 'Textured PEI Plate')]:
            if project.get(field) != expected:
                raise ValueError(f'Native project setting mismatch: {field}={project.get(field)}')
        if float(project['filament_density'][0]) != settings['density']:
            raise ValueError('Filament inheritance/density mismatch')
        if project['bed_exclude_area'] != ['0x0', '18x0', '18x28', '0x28']:
            raise ValueError('P1S exclusion area changed')
        for file in ('plate_1.png', 'top_1.png', 'slice_info.config'):
            (output / file).write_bytes(archive.read('Metadata/'+file))
    x0, y0, x1, y1 = footprint['bbox_all']
    if not (0 <= x0 < x1 <= 256 and 0 <= y0 < y1 <= 256):
        raise ValueError('Extrusion footprint including brim exceeds bed')
    if x0 < 18 and y0 < 28:
        raise ValueError('Conservative extrusion envelope intersects P1S exclusion rectangle')
    paths = extrusion_preview(gcode, output / 'first_layer_paths.svg')
    if paths['path_violations']:
        raise ValueError(paths['path_violations'])
    cache_files = [str(p.relative_to(output)) for p in cache.rglob('*') if p.is_file()]
    if not cache_files:
        raise ValueError('Native slicedata cache missing')
    sliced = result['sliced_plates'][0]
    summary = {'name': name, 'material': material, 'native_project': str(output / f'{name}.3mf'),
               'inputs': input_info, 'printer': MACHINE, 'slicer_version': '02.07.01.62',
               'instance_count': instance_count,
               'estimated_time_s': sliced['total_predication'],
               'estimated_filament_g': sum(f['total_used_g'] for f in sliced['filaments']),
               'warnings': sliced.get('warning_message', ''), 'extrusion_envelope_xy_mm': footprint['bbox_all'],
               'support_enabled': plate.get('supports', False),
               'feature_time_s': sliced['feature_type_times'], 'path_audit': paths,
               'native_slicedata_files': cache_files,
               'physical_print_validated': False,
               'release_status': 'Sliced and computationally checked; physical fit, material and strength tests pending'}
    (output / 'verification.json').write_text(json.dumps(summary, indent=2)+'\n')
    return summary


def create_preview_sheets(summary_path: Path) -> None:
    """Render contact sheets of actual native thumbnails and deposited paths."""
    from PIL import Image, ImageDraw, ImageFont
    rows = sorted(json.loads(summary_path.read_text()), key=lambda r: Path(r['inputs'][0]['file']).stem)
    columns, tile_w, tile_h = 6, 280, 330
    height = 56 + math.ceil(len(rows)/columns)*tile_h
    sheets = {name: Image.new('RGB',(columns*tile_w,height),'#f3f5f7') for name in ('geometry','first_layers')}
    try:
        font = ImageFont.truetype('/System/Library/Fonts/Helvetica.ttc',14)
        heading = ImageFont.truetype('/System/Library/Fonts/Helvetica.ttc',23)
    except OSError:
        font = heading = ImageFont.load_default()
    ImageDraw.Draw(sheets['geometry']).text((16,14),'Current native Bambu plate geometry — one part per project',fill='#17304d',font=heading)
    ImageDraw.Draw(sheets['first_layers']).text((16,14),'Actual first-layer extrusion paths — brim, supports and exclusions',fill='#17304d',font=heading)
    for index,row in enumerate(rows):
        x,y = (index%columns)*tile_w,56+(index//columns)*tile_h
        native=Path(row['native_project'])
        with ZipFile(native) as z:
            import io
            im=Image.open(io.BytesIO(z.read('Metadata/plate_1.png'))).convert('RGB')
            im.thumbnail((260,260))
            sheets['geometry'].paste(im,(x+(tile_w-im.width)//2,y+30))
        paths = Image.new('RGB',(256,256),'white')
        draw=ImageDraw.Draw(paths)
        draw.rectangle((0,228,18,255),fill='#edc7c7')
        svg=ET.parse(native.parent/'first_layer_paths.svg').getroot()
        for node in svg.iter():
            if node.tag.endswith('path'):
                match=re.fullmatch(r'M([-+0-9.]+),([-+0-9.]+)L([-+0-9.]+),([-+0-9.]+)',node.attrib.get('d',''))
                if match:
                    a,b,c,d=[float(v) for v in match.groups()]
                    draw.line((a,256-b,c,256-d),fill=node.attrib.get('stroke','#555555'),width=1)
        draw.rectangle((0,0,255,255),outline='#263a50')
        sheets['first_layers'].paste(paths,(x+12,y+35))
        pid=Path(row['inputs'][0]['file']).stem
        title=f'{pid}  {row["material"]}  {row["estimated_filament_g"]:.1f}g  {row["estimated_time_s"]/3600:.2f}h'
        for sheet in sheets.values():
            d=ImageDraw.Draw(sheet);d.text((x+10,y+8),title,fill='#17304d',font=font)
            d.text((x+10,y+300),'Supports: '+('build plate' if row['support_enabled'] else 'none'),fill='#485b6d',font=font)
    for name,sheet in sheets.items():
        filename='current_plate_geometry.png' if name=='geometry' else 'current_first_layers.png'
        sheet.save(summary_path.parent/filename,dpi=(180,180))


def package_reviewed_projects(summary_path: Path, quantities_path: Path) -> dict:
    """Copy verified native projects into per-robot material folders and plans.

    The digital hash gate is strict. Physical validation remains false; the
    package is a reviewed manufacturing candidate, not a payload certification.
    """
    root = summary_path.parent
    rows = json.loads(summary_path.read_text())
    quantities = json.loads(quantities_path.read_text())
    by_id = {}
    for row in rows:
        if len(row['inputs']) != 1 or row['instance_count'] != 1:
            raise ValueError('Repeat-plan packaging requires one printed part per native plate')
        detail = row['inputs'][0]
        source = Path(detail['file'])
        if hashlib.sha256(source.read_bytes()).hexdigest() != detail['sha256']:
            raise ValueError(f'Stale slice: {source}')
        if row['warnings'] or row['path_audit']['path_violations']:
            raise ValueError(f'Unresolved slicer warning or path violation: {row["name"]}')
        native = Path(row['native_project'])
        with ZipFile(native) as z:
            if 'Metadata/plate_1.gcode' not in z.namelist():
                raise ValueError(f'Native project lacks reviewed toolpaths: {native}')
        by_id[source.stem] = row
    expected = {part['id'] for robot in quantities['robots'].values() for part in robot['parts']}
    if set(by_id) != expected:
        raise ValueError(f'Missing/extra plates: {expected-set(by_id)} / {set(by_id)-expected}')
    results = {}
    for robot_name, robot in quantities['robots'].items():
        folder = root / robot_name
        plan = {'robot': robot_name, 'printer': MACHINE,
                'status': 'DESIGN REVIEW — NOT FULL PRINT RELEASE. Job14 geometry sliced; electrical device mounting and service-lid retention helpers were not executed. Assembly conflicts and physical tests remain open.',
                'date': '2026-10-01', 'one_piece_per_plate': True, 'parts': [],
                'estimated_material_g': {'ABS': 0., 'TPU': 0.}, 'estimated_print_time_h': 0.}
        for part in robot['parts']:
            row = by_id[part['id']]
            material = part['material']
            destination = folder / material
            destination.mkdir(parents=True, exist_ok=True)
            filename = f'{robot_name}_{material}_{part["id"]}.3mf'
            native = Path(row['native_project'])
            shutil.copy2(native, destination / filename)
            with ZipFile(native) as z:
                (destination / f'{part["id"]}_plate_preview.png').write_bytes(z.read('Metadata/plate_1.png'))
            source_preview = native.parent / 'first_layer_paths.svg'
            if source_preview.exists():
                shutil.copy2(source_preview, destination / f'{part["id"]}_first_layer.svg')
            quantity = part['quantity']
            plan['parts'].append({'id': part['id'], 'material': material, 'quantity': quantity,
                                  'project': str(Path(material)/filename),
                                  'instructions': f'Print this one-piece plate {quantity} time(s)',
                                  'source_stl_sha256': row['inputs'][0]['sha256'],
                                  'native_project_sha256': hashlib.sha256(native.read_bytes()).hexdigest(),
                                  'supports': row['support_enabled'],
                                  'estimated_g_per_plate': row['estimated_filament_g'],
                                  'estimated_h_per_plate': row['estimated_time_s']/3600})
            plan['estimated_material_g'][material] += row['estimated_filament_g'] * quantity
            plan['estimated_print_time_h'] += row['estimated_time_s']/3600 * quantity
        plan['total_printed_pieces'] = sum(p['quantity'] for p in plan['parts'])
        (folder / 'PRINT_PLAN.json').write_text(json.dumps(plan, indent=2)+'\n')
        lines = [f'# {robot_name} P1S print plan', '', plan['status']+'.', '',
                 'Each native Bambu Studio project contains one part. Repeat each plate by the quantity below. Inspect the original plate supports, brims and material profile after opening it; do not change machine or material silently.', '',
                 '| ID | Material | Repeat plate | Supports | Estimated g each | Estimated hours each |',
                 '|---|---|---:|---|---:|---:|']
        for part in plan['parts']:
            lines.append(f'| [{part["id"]}]({part["project"]}) | {part["material"]} | {part["quantity"]} | {"Build plate" if part["supports"] else "None"} | {part["estimated_g_per_plate"]:.1f} | {part["estimated_h_per_plate"]:.2f} |')
        lines += ['', f'Total: {plan["total_printed_pieces"]} pieces; approximately {plan["estimated_print_time_h"]:.1f} printer hours. ABS {plan["estimated_material_g"]["ABS"]:.0f} g; TPU {plan["estimated_material_g"]["TPU"]:.0f} g. Estimates include slicer brim/support material, but not calibration, drying, failed prints or maintenance.', '',
                  'TPU95A HF uses the external spool and bypasses AMS. Use Bambu ABS and Bambu TPU95A HF profiles only for those grades. Dry and calibrate the actual filament; begin with wheel, bearing, shaft, insert and mating-fit samples.']
        (folder/'PRINT_PLAN.md').write_text('\n'.join(lines)+'\n')
        results[robot_name] = plan
    return results


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('manifest', type=Path)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--scratch', type=Path, required=True)
    args = parser.parse_args()
    manifest = args.manifest.resolve()
    output, scratch = args.output.resolve(), args.scratch.resolve()
    index = {p.stem: p for p in PROFILES.rglob('*.json')}
    data = json.loads(manifest.read_text())
    summary_path = output / 'plate_summary.json'
    summaries = json.loads(summary_path.read_text()) if summary_path.exists() else []
    for plate in data['plates']:
        summary = run_plate(plate, manifest, output, scratch, index)
        summaries.append(summary)
        summary_path.write_text(json.dumps(summaries, indent=2)+'\n')
        print(f'{summary["name"]}: {summary["estimated_filament_g"]:.2f} g, '
              f'{summary["estimated_time_s"]/60:.1f} min; native project and paths verified', flush=True)
    (output / 'plate_summary.json').write_text(json.dumps(summaries, indent=2)+'\n')


if __name__ == '__main__':
    main()
