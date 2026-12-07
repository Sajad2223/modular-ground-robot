"""Native editable drive hardware for the fresh UGV assemblies.

Called by build.py in Fusion. Purchased simplified components state that status
in their names/attributes. All subtraction features name their participant body.
The caller owns the document, UI, saving, export and job dispatch.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import adsk.core as C
import adsk.fusion as F


OUTPUT_PHASE_DEG = -5.260921
HOUSING_PHASE_DEG = 3.55
DOWELS_MM = [(-0.916914237, -9.957874687), (1.251075199, 9.921431895)]


def _set_attributes(component, kind: str, evidence: str) -> None:
    component.attributes.add('UGV', 'manufacturing_kind', kind)
    component.attributes.add('UGV', 'interface_evidence', evidence)


def _hole_group(b, component, body, positions, radius, z, depth, name):
    sketch = b.sketch_at(component, z)
    for x, y in positions:
        b.circle(sketch, radius, f'{x} mm', f'{y} mm')
    return b.extrude(component, sketch, depth, b.CUT, body, name)


def _face_holes(b, component, body, normal_axis, coordinate_mm, points_mm, radius_mm, depth_mm, name):
    """Cut from a planar side face toward the solid, using model-space points."""
    target = coordinate_mm / 10
    candidates = []
    for face in body.faces:
        plane = C.Plane.cast(face.geometry)
        if plane is None:
            continue
        point = face.pointOnFace
        coords = [point.x, point.y, point.z]
        normal = [plane.normal.x, plane.normal.y, plane.normal.z]
        if abs(coords[normal_axis] - target) < 1e-5 and abs(normal[normal_axis]) > 0.99:
            candidates.append(face)
    if not candidates:
        raise RuntimeError(f'No planar face for {name} at axis {normal_axis}={coordinate_mm}')
    face = max(candidates, key=lambda f: f.area)
    sketch = component.sketches.add(face)
    circles=[]
    for xyz in points_mm:
        local = sketch.modelToSketchSpace(b.point(*xyz))
        circles.append(b.circle(sketch, f'{radius_mm} mm', f'{local.x * 10} mm', f'{local.y * 10} mm'))
    # A sketch can use either face sense. Determine its actual normal rather
    # than assuming that all XZ sketches extrude toward the same side.
    normal = C.Vector3D.create(0, 0, 1)
    normal.transformBy(sketch.transform)
    direction = [normal.x, normal.y, normal.z][normal_axis]
    bound = body.boundingBox
    center = ([bound.minPoint.x, bound.minPoint.y, bound.minPoint.z][normal_axis]
              + [bound.maxPoint.x, bound.maxPoint.y, bound.maxPoint.z][normal_axis]) / 2
    inward = 1 if center > target else -1
    signed_depth = depth_mm if direction * inward > 0 else -depth_mm
    # A face sketch auto-projects its perimeter. Selecting all profiles would
    # erase the complete face. Select ONLY the new circular hole interiors.
    profiles=[]
    for profile in sketch.profiles:
        if profile.profileLoops.count != 1:
            continue
        curves=profile.profileLoops.item(0).profileCurves
        if curves.count==1 and any(curves.item(0).sketchEntity==circle for circle in circles):
            profiles.append(profile)
    if len(profiles)!=len(circles):
        raise RuntimeError(f'{name}: expected{len(circles)} hole profiles, found{len(profiles)}')
    inp=component.features.extrudeFeatures.createInput(b.collection(profiles),b.CUT)
    inp.setDistanceExtent(False,b.value(f'{signed_depth} mm'))
    inp.participantBodies=[body]
    feature=component.features.extrudeFeatures.add(inp)
    feature.name=name;sketch.isVisible=False
    return feature


def _normalize_vendor_motor(b, component, work: Path) -> None:
    """Import the actual vendor STEP and normalize rear=0/output=43 mm."""
    importer = C.Application.get().importManager
    options = importer.createSTEPImportOptions(str(work / 'research/vendor/AK60-6-V3-vendor.step'))
    options.isViewFit = False
    if not importer.importToTarget(options, component):
        raise RuntimeError('AK60 vendor STEP import failed; no silent envelope substitution made')
    transform = C.Matrix3D.create()
    transform.setToRotation(math.pi, C.Vector3D.create(1, 0, 0), C.Point3D.create())
    transform.translation = C.Vector3D.create(6.586838355104834, 2.716385513505124, 2.75)
    _normalize_leaf_bodies(b,component,transform)
    _set_attributes(component, 'purchased_vendor_STEP',
                    'CubeMars AK60-6 V3.0 KV80 vendor STEP. Raw axis(-65.868383551,27.163855135); flip180 aboutX; rear0, fixedfront41.5, output43mm. No projecting25mm pilot.')


def _normalize_leaf_bodies(b, component, transform):
    """Normalize vendor bodies with a persistent move in design coordinates.

    Fusion free moves interpret their matrix in design space even when native
    entities belong to a placed child component. Conjugate the desired local
    move by its root-context occurrence transform. This also works before
    placement, where that occurrence transform is the identity.
    """
    marker = component.attributes.itemByName('UGV', 'motor_leaf_normalized_v2')
    if marker:
        return
    design = F.Design.cast(C.Application.get().activeProduct)
    if component.bRepBodies.count:
        old = [feature for feature in component.features.moveFeatures
               if feature.name == 'Persistent vendor motor normalization']
        for feature in reversed(old):
            feature.deleteMe()
        if old:
            design.computeAll()
        occurrence = next((o for o in design.rootComponent.allOccurrences
                           if o.component == component), None)
        if occurrence is None:
            raise RuntimeError('Missing root-context vendor leaf occurrence')
        placement = occurrence.transform2
        inverse = placement.copy()
        if not inverse.invert():
            raise RuntimeError('Cannot invert vendor leaf placement')
        # Explicit row-major products avoid ambiguity about transformBy order.
        def product(left, right):
            a, c = left.asArray(), right.asArray()
            result = C.Matrix3D.create()
            result.setWithArray([sum(a[4*r+k]*c[4*k+col] for k in range(4))
                                 for r in range(4) for col in range(4)])
            return result
        world_move = product(product(placement, transform), inverse)
        objects = b.collection([body for body in component.bRepBodies])
        move = component.features.moveFeatures.createInput2(objects)
        move.defineAsFreeMove(world_move)
        component.features.moveFeatures.add(move).name = 'Persistent vendor motor normalization v2'
    seen = set()
    for occurrence in component.occurrences:
        child = occurrence.component
        if child.entityToken not in seen:
            _normalize_leaf_bodies(b, child, transform)
            seen.add(child.entityToken)
    component.attributes.add('UGV', 'motor_leaf_normalized_v2', 'true')


def create_drive_hardware(design, work, b) -> list:
    """Create both supported drive modules and return fabricated components."""
    work = Path(work)
    root = design.rootComponent
    group = b.add_component(root, 'Drive system - bearing supported metal load path').component
    parameters = {
        'rear_axle_x': '-130 mm',
        'drive_axle_z': '75 mm',
        'drive_track': '426 mm',
        'drive_output_y': 'drive_track/2-136 mm',
        'drive_channel_y': 'drive_output_y+55 mm',
        'drive_shaft_d': '12 mm',
        'drive_shaft_length': '100 mm',
        'drive_channel_length': '96 mm',
    }
    for name, expression in parameters.items():
        if not design.userParameters.itemByName(name):
            design.userParameters.add(name, b.value(expression), 'mm', 'Drive module datum; recheck full assembly if changed')
    fabricated, created = [], []

    def component(name, kind='purchased_simplified', evidence='Verified nominal interface envelope; not complete vendor geometry'):
        comp = b.add_component(group, name).component
        _set_attributes(comp, kind, evidence)
        created.append(comp)
        return comp

    def drive_place(comp, y, side, reuse=False, inward=False):
        # A left module is rotated180 about worldZ: localX reverses while its
        # vertical orientation stays unchanged. This also mirrors hole phase
        # consistently between the motor and its fabricated mating interfaces.
        normal_positive = (side > 0) != inward
        flip = not normal_positive
        angle = '180 deg' if side < 0 else '0 deg'
        # Inner blocks face inward; their symmetric XY pattern permits a
        # half-turn without changing their physical mounting pattern.
        if inward and side > 0:
            angle = '180 deg'
        if inward and side < 0:
            angle = '0 deg'
        signed_y = f'({y})' if side > 0 else f'-({y})'
        return b.place_part(group, comp, 'rear_axle_x', '-drive_axle_z', signed_y,
                            axis='Y', flip=flip, angle=angle, reuse=reuse)

    # Purchased support channel: exact used interface holes, unused grid omitted.
    channel = component('B801 goBILDA1120-0003-0096 channel - simplified used interfaces')
    feature = b.box(channel, '-drive_channel_length/2', '-24 mm', '0 mm',
                    'drive_channel_length', '48 mm', '48 mm', '96mm channel blank')
    body = feature.bodies.item(0)
    b.cut_rect(channel, body, '-drive_channel_length/2-0.01 mm', '-24.01 mm', '2.5 mm',
               'drive_channel_length+0.02 mm', '45.51 mm', '43 mm', 'Open U channel with2.5mm walls')
    used_holes = [(x, y) for x in (-16, 16) for y in (-16, 16)] + [(-32, -16), (32, -16)]
    _hole_group(b, channel, body, used_holes, '2.2 mm', '0 mm', '48 mm', 'Bearing and hanger M4 interface holes')
    _hole_group(b, channel, body, [(0, 0)], '16 mm', '0 mm', '48 mm', '32mm shaft and bearing clearance through side walls')
    drive_place(channel, 'drive_channel_y', 1)
    drive_place(channel, 'drive_channel_y', -1, reuse=True)

    bearing = component('B802 goBILDA1622-0032-0012 bearing block - simplified')
    feature = b.box(bearing, '-20 mm', '-20 mm', '0 mm', '40 mm', '40 mm', '10 mm', 'Aluminum bearing housing envelope')
    body = feature.bodies.item(0)
    _hole_group(b, bearing, body, [(0, 0)], '16 mm', '0 mm', '10 mm', '32mm bearing seat')
    _hole_group(b, bearing, body, [(x,y) for x in (-16,16) for y in (-16,16)], '2.1 mm', '0 mm', '10 mm', 'M4 holes on32mm square')
    b.annulus(bearing, '16 mm', 'drive_shaft_d/2', '0.5 mm', '10 mm', name='Purchased sealed12x32x10 bearing envelope')
    for index, (side, y, inward) in enumerate([(1,'drive_channel_y',True),(1,'drive_channel_y+48 mm',False),(-1,'drive_channel_y',True),(-1,'drive_channel_y+48 mm',False)]):
        drive_place(bearing, y, side, reuse=index>0, inward=inward)

    shaft = component('B803 goBILDA2100-0012-0100 solid round stainless shaft')
    b.annulus(shaft, 'drive_shaft_d/2', '0 mm', '0 mm', 'drive_shaft_length', name='12x100mm solid shaft')
    drive_place(shaft, 'drive_output_y+31.5 mm', 1)
    drive_place(shaft, 'drive_output_y+31.5 mm', -1, reuse=True)

    hub = component('B804 goBILDA1310-0016-0012 round HyperHub - simplified')
    feature = b.annulus(hub, '13 mm', 'drive_shaft_d/2', '0 mm', '20 mm', name='26mm clamping hub body')
    body = feature.bodies.item(0)
    b.annulus(hub, '7 mm', 'drive_shaft_d/2', '20 mm', '2 mm', b.JOIN, name='Correct14mm locating pilot')
    _hole_group(b, hub, body, [(x,y) for x in (-8,8) for y in (-8,8)], '1.65 mm', '11.55 mm', '8.45 mm', 'M4 tapped hole minor-diameter envelopes')
    b.cut_rect(hub, body, '6 mm', '-0.4 mm', '0 mm', '7.1 mm', '0.8 mm', '19 mm', 'Simplified clamp split; screws supplied with hub')
    drive_place(hub, 'drive_output_y+114.5 mm', 1)
    drive_place(hub, 'drive_output_y+114.5 mm', -1, reuse=True)

    coupling = component('B805 Ruland2xMJC25-12-A plusJD16-25-98R - simplified complete coupling',
                         evidence='OD25.4 x35.3mm, 11.9mm maximum shaft penetration at each end. Jaw and clamp detail simplified; shaft alignment0.08mm maximum parallel.')
    for z in ('0 mm','23.4 mm'):
        feature = b.annulus(coupling, '12.7 mm', '6 mm', z, '11.9 mm', name='Purchased coupling half envelope')
        b.cut_rect(coupling, feature.bodies.item(0), '6 mm', '-0.4 mm', z, '6.8 mm', '0.8 mm', '11.9 mm', 'Clamp split access indication')
    b.annulus(coupling, '12.7 mm', '6 mm', '11.9 mm', '11.5 mm', name='98A spider and interleaved jaws envelope')
    drive_place(coupling, 'drive_output_y+8.1 mm', 1)
    drive_place(coupling, 'drive_output_y+8.1 mm', -1, reuse=True)

    shim = component('B806 two stacked0.5mm inner-race shims -1mm total')
    b.annulus(shim, '7.5 mm', '6 mm', '0 mm', '1 mm', name='12ID15OD inner-race shim stack')
    for index, (side,y) in enumerate([(1,'drive_output_y+43.4 mm'),(1,'drive_output_y+113.5 mm'),(-1,'drive_output_y+43.4 mm'),(-1,'drive_output_y+113.5 mm')]):
        drive_place(shim, y, side, reuse=index>0)

    motor = component('B807 CubeMarsAK60-6V3KV80 actual vendor STEP', 'purchased_vendor_STEP')
    _normalize_vendor_motor(b, motor, work)
    drive_place(motor, 'drive_output_y-43 mm', 1)
    drive_place(motor, 'drive_output_y-43 mm', -1, reuse=True)

    adapter = component('705 FABRICATE CNC6061 motor flange to12mm stub', 'machined_not_printed',
                        'Asymmetric3mm dowel centers and output M3 phase from actual vendor STEP. Low-head screws required. Machining dimensions remain physical-measurement hold points.')
    feature = b.annulus(adapter, '16 mm', '0 mm', '0 mm', '6 mm', name='One-piece aluminum output flange')
    body = feature.bodies.item(0)
    b.annulus(adapter, '6 mm', '0 mm', '6 mm', '14 mm', b.JOIN, name='Machined12mm concentric stub')
    bolt_points = [(10*math.cos(math.radians(OUTPUT_PHASE_DEG+i*60)), 10*math.sin(math.radians(OUTPUT_PHASE_DEG+i*60))) for i in range(6)]
    _hole_group(b, adapter, body, bolt_points, '1.7 mm', '0 mm', '6 mm', 'SixM3 clearance holes on20mm PCD')
    _hole_group(b, adapter, body, bolt_points, '2.9 mm', '3.8 mm', '2.2 mm', 'DIN7984 low-head screw counterbores')
    _hole_group(b, adapter, body, DOWELS_MM, '1.5 mm', '0 mm', '3 mm', 'Actual non-diametric3mm locating holes - tolerance provisional')
    b.label(adapter, body, '705', -4, 12, '6 mm', 1.5)
    fabricated.append(adapter)
    drive_place(adapter, 'drive_output_y', 1)
    drive_place(adapter, 'drive_output_y', -1, reuse=True)

    pin = component('B808 proposed3m6x6mm locating pin - fit depth provisional')
    b.annulus(pin, '1.5 mm', '0 mm', '0 mm', '6 mm', name='3mm dowel with3mm engagement each side')
    # Pin positions use local axial mating coordinates so the asymmetric source
    # pattern is preserved on the left as a rigidly rotated whole module.
    for index,(side,xy) in enumerate([(side,xy) for side in (1,-1) for xy in DOWELS_MM]):
        x,y = xy
        global_x = f'rear_axle_x+({x if side>0 else -x} mm)'
        global_z = f'drive_axle_z-({y} mm)'
        axial = 'drive_output_y-3 mm' if side>0 else '-drive_output_y+3 mm'
        b.place_part(group,pin,global_x,f'-({global_z})',axial,axis='Y',flip=side<0,angle='180 deg' if side<0 else '0 deg',reuse=index>0)

    bracket = component('703 FABRICATE CNC6061 motor L bracket', 'machined_not_printed',
                        'Fixed front housing datum is1.5mm behind output face. SixM3 on68mm PCD with normalized phase3.55deg. Plate6mm;6mm foot. Strength unverified.')
    feature = b.box(bracket, '-45 mm', '-46 mm', '0 mm', '90 mm', '86 mm', '6 mm', 'Vertical motor plate')
    body = feature.bodies.item(0)
    b.box(bracket, '-55 mm', '-52 mm', '-30 mm', '110 mm', '6 mm', '36 mm', 'Top mounting foot', b.JOIN)
    _hole_group(b, bracket, body, [(0,0)], '26 mm', '0 mm', '6 mm', '52mm moving output and fixed disc clearance')
    mounting = [(34*math.cos(math.radians(HOUSING_PHASE_DEG+i*60)),34*math.sin(math.radians(HOUSING_PHASE_DEG+i*60))) for i in range(6)]
    _hole_group(b, bracket, body, mounting, '1.7 mm', '0 mm', '6 mm', 'Six housingM3 clearances on68mm PCD')
    _face_holes(b, bracket, body, 1, -52, [(x,-52,z) for x in (-48,48) for z in (-20.5,-5.5)], 2.75, 6, 'FourM5 top-foot through holes')
    fabricated.append(bracket)
    drive_place(bracket, 'drive_output_y-1.5 mm', 1)
    drive_place(bracket, 'drive_output_y-1.5 mm', -1, reuse=True)

    hanger = component('704 FABRICATE CNC6061 channel hanger', 'machined_not_printed',
                       '12x56x35mm;48.4mm slot18deep; M4crossbolt; M5top10mm usable thread,12mm drill. Channel top gap2mm requires shim/load-path validation.')
    feature = b.box(hanger, '0 mm','0 mm','0 mm','12 mm','56 mm','35 mm','Channel hanger blank')
    body = feature.bodies.item(0)
    b.cut_rect(hanger,body,'-0.01 mm','3.8 mm','0 mm','12.02 mm','48.4 mm','18 mm','Channel side and top clearance slot')
    _hole_group(b,hanger,body,[(6,28)],'2.1 mm','23 mm','12 mm','M5top tap-drill10mm usable thread')
    _face_holes(b,hanger,body,1,0,[(6,0,8)],2.2,56,'M4crossbolt through both hanger legs')
    b.label(hanger,body,'704',1,39,'35 mm',2)
    fabricated.append(hanger)
    for index,(side,dx) in enumerate([(side,dx) for side in (1,-1) for dx in (-32,32)]):
        y = 'drive_output_y+51 mm' if side>0 else '-drive_output_y-107 mm'
        b.place_part(group,hanger,f'rear_axle_x+({dx-6} mm)',y,'drive_axle_z+8 mm',reuse=index>0)

    design.computeAll()
    manifest = []
    for occurrence in group.occurrences:
        comp = occurrence.component
        box = occurrence.boundingBox
        kind = comp.attributes.itemByName('UGV','manufacturing_kind')
        manifest.append({'name':comp.name,'occurrence':occurrence.name,
                         'kind':kind.value if kind else 'unclassified',
                         'transform_cm':occurrence.transform2.asArray(),
                         'bounds_mm':[[box.minPoint.x*10,box.minPoint.y*10,box.minPoint.z*10],
                                      [box.maxPoint.x*10,box.maxPoint.y*10,box.maxPoint.z*10]],
                         'body_count':comp.bRepBodies.count})
    output = work/'verification/drive_hardware_manifest.json'
    output.parent.mkdir(parents=True,exist_ok=True)
    output.write_text(json.dumps({'status':'Native geometry; machining and physical fit unverified',
                                  'components':manifest},indent=2)+'\n')
    return fabricated


def refresh_drive_manifest(design, work):
    """Use root-context proxies and exact B-Rep boxes, including hidden bodies."""
    names = ('B801','B802','B803','B804','B805','B806','B807','B808','B88','B89','703 ','704 ','705 ','709 ','710 ')
    rows=[]
    for occurrence in design.rootComponent.allOccurrences:
        comp=occurrence.component
        if not comp.name.startswith(names):
            continue
        box=occurrence.preciseBoundingBox
        bounds=[[box.minPoint.x*10,box.minPoint.y*10,box.minPoint.z*10],
                [box.maxPoint.x*10,box.maxPoint.y*10,box.maxPoint.z*10]]
        kind=comp.attributes.itemByName('UGV','manufacturing_kind')
        rows.append({'name':comp.name,'occurrence':occurrence.fullPathName,
                     'kind':kind.value if kind else 'unclassified','transform_cm':occurrence.transform2.asArray(),
                     'bounds_mm':bounds,'body_count':comp.bRepBodies.count,
                     'nonzero_bounds':any(abs(bounds[1][i]-bounds[0][i])>1e-5 for i in range(3))})
    result={'status':'Native root-context precise B-Rep bounds; physical fit unverified',
            'all_boxes_nonzero':bool(rows) and all(r['nonzero_bounds'] for r in rows),'components':rows}
    output=Path(work)/'verification/drive_hardware_manifest.json'
    output.parent.mkdir(parents=True,exist_ok=True)
    output.write_text(json.dumps(result,indent=2)+'\n')
    return result


def create_stiffeners(design, work, b):
    """Add two709 bars above the lower plate, clear of the rear corner posts.

    Bars169x48x16 spanX-179..-10. All four anchors per bar use through bolts
    and locknuts; the front/rear anchors sit10mm from a crossrail support edge.
    This modifies only the new bars and matching holes in lower plate701.
    """
    root=design.rootComponent
    if any(comp.name.startswith('709 ') for comp in design.allComponents):
        raise RuntimeError('709 stiffeners already exist; do not create a duplicate')
    holes=[(x,y,2.75) for x in (9,159) for y in (8,36)]
    holes += [(17,24,2.75),(81,24,2.75)]
    bar=b.plate(root,'709','FABRICATE6061 drive load stiffener','169 mm','48 mm','16 mm',holes,(50,7))
    _set_attributes(bar,'machined_not_printed',
                    '169x48x16mm atX-179..-10,Z121..137. AnchorsX-170/-20,Y140/168. Four hanger pointsX-162/-98,Y156. No certification of plate/joint stiffness.')
    b.place_part(root,bar,'-179 mm','132 mm','121 mm')
    # Rotate180 inplan to mirror the asymmetric anchorY offsets8/36 toleft.
    # ReversingX changes localhanger locations, so use a separate left component
    # with mirroredY hole centers while retaining its X coordinates.
    left=b.plate(root,'710','FABRICATE6061 left drive load stiffener','169 mm','48 mm','16 mm',
                 [(x,48-y,r) for x,y,r in holes],(50,7))
    _set_attributes(left,'machined_not_printed','Left mirror of709; throughholes mirrored only inY. Same blank and machining allowance.')
    b.place_part(root,left,'-179 mm','-180 mm','121 mm')
    lower=next((comp for comp in design.allComponents if comp.name.startswith('701 ')),None)
    if lower is None or lower.bRepBodies.count != 1:
        raise RuntimeError('Expected one-body lower plate701 for stiffener anchor holes')
    sketch=b.sketch_at(lower)
    for x in (-170,-20):
        for y in (140,168,-140,-168):
            # Plate701 localXY begins atworld(-210,-180).
            b.circle(sketch,'2.75 mm',f'{x+210} mm',f'{y+180} mm')
    b.extrude(lower,sketch,'3 mm',b.CUT,lower.bRepBodies.item(0),'709stiffener M5anchor holes throughlowerplate')
    design.computeAll()
    return [bar,left]


def cleanup_unused_motor_foot_sketches(design, work, b):
    """Remove only the two orphan face sketches left by replaced foot features.

    Fail closed if any surviving extrusion uses either sketch, if an unexpected
    feature type prevents a complete consumer check, or if body geometry changes.
    """
    bracket=next(c for c in design.allComponents if c.name.startswith('703 '))
    if not bracket.attributes.itemByName('UGV','wide_foot_repaired'):
        raise RuntimeError('703 foot replacement must be complete before orphan cleanup')
    targets=[bracket.sketches.itemByName(name) for name in ('Sketch5','Sketch8')]
    targets=[sketch for sketch in targets if sketch]
    if not targets:
        return {'status':'The two known orphan sketches are already absent'}
    for sketch in targets:
        if 'missing' not in sketch.errorOrWarningMessage.lower():
            raise RuntimeError(f'Refusing to remove healthy or unexpected {sketch.name}')
    allowed={'adsk::fusion::ExtrudeFeature','adsk::fusion::FilletFeature'}
    for feature in bracket.features:
        if feature.objectType not in allowed:
            raise RuntimeError(f'Cannot prove orphan with unexpected703 feature {feature.objectType}: {feature.name}')
    examined=[]
    for comp in design.allComponents:
        for feature in comp.features.extrudeFeatures:
            value=feature.profile
            profiles=[value.item(i) for i in range(value.count)] if isinstance(value,C.ObjectCollection) else [value]
            for profile in profiles:
                parent=getattr(profile,'parentSketch',None)
                if parent and any(parent==sketch for sketch in targets):
                    raise RuntimeError(f'{feature.name} still consumes {parent.name}; refusing deletion')
            examined.append(comp.name+' / '+feature.name)
    # Only extrusions and edge fillets exist in703. Its replaced face sketches
    # were never assembly datums; enforce that known name and feature scope.
    def snapshot():
        result=[]
        for body in bracket.bRepBodies:
            box=body.preciseBoundingBox
            result.append({'name':body.name,'volume_cm3':body.volume,
                           'bounds_cm':[box.minPoint.asArray(),box.maxPoint.asArray()]})
        return result
    before=snapshot();feature_count=bracket.features.count
    removed=[sketch.name for sketch in targets]
    for sketch in sorted(targets,key=lambda item:item.timelineObject.index,reverse=True):
        sketch.deleteMe()
    design.computeAll()
    after=snapshot()
    if bracket.features.count!=feature_count or len(before)!=len(after):
        raise RuntimeError('Orphan cleanup unexpectedly changed surviving feature/body count')
    for old,new in zip(before,after):
        if abs(old['volume_cm3']-new['volume_cm3'])>1e-8 or any(
            abs(old['bounds_cm'][j][i]-new['bounds_cm'][j][i])>1e-8
            for j in (0,1) for i in (0,1,2)):
            raise RuntimeError('Orphan cleanup changed703 solid geometry')
    result={'date':'2026-10-01','removed':removed,'checked_extrusion_count':len(examined),
            'consumer_check':'All surviving design extrusion profiles inspected;703 contains only extrusions and edge fillets; known superseded face-hole sketches are not assembly datums.',
            'geometry_unchanged':True,'before':before,'after':after,
            'source':'https://help.autodesk.com/cloudhelp/ENU/Fusion-360-API/files/fusion_Sketch.htm'}
    (Path(work)/'verification/orphan_sketch_cleanup.json').write_text(json.dumps(result,indent=2)+'\n')
    return result


def repair_existing_drive_features(design, work, b):
    """Restore erased face features and normalize existing vendor motor bodies."""
    design.computeAll()
    fixed=[]
    for prefix,name,axis,coordinate,points,radius,depth in [
        ('703 ','FourM5 top-foot through holes',1,-52,[(x,-52,z) for x in (-48,48) for z in (-20.5,-5.5)],2.75,6),
        ('704 ','M4crossbolt through both hanger legs',1,0,[(6,0,8)],2.2,56),
    ]:
        comp=next((c for c in design.allComponents if c.name.startswith(prefix)),None)
        if comp is None:
            raise RuntimeError(f'Missing component{prefix} during drive repair')
        marker=comp.attributes.itemByName('UGV','face_holes_repaired')
        if marker:
            continue
        faulty=next((f for f in comp.features.extrudeFeatures if f.name==name),None)
        if faulty is None:
            raise RuntimeError(f'Missing faulty feature{name}; refusing blind repair')
        faulty.deleteMe()
        design.computeAll()
        if comp.bRepBodies.count!=1:
            raise RuntimeError(f'{prefix} after deletion has{comp.bRepBodies.count} bodies; expectedone')
        _face_holes(b,comp,comp.bRepBodies.item(0),axis,coordinate,points,radius,depth,name)
        comp.attributes.add('UGV','face_holes_repaired','true')
        fixed.append(comp.name)
    motor=next((c for c in design.allComponents if c.name.startswith('B807 ')),None)
    if motor is None:
        raise RuntimeError('MissingB807 motor')
    transform=C.Matrix3D.create()
    transform.setToRotation(math.pi,C.Vector3D.create(1,0,0),C.Point3D.create())
    transform.translation=C.Vector3D.create(6.586838355104834,2.716385513505124,2.75)
    _normalize_leaf_bodies(b,motor,transform)
    design.computeAll()
    return {'repaired':fixed,'motor':'Persistent native leaf-body MoveFeatures',
            'manifest':refresh_drive_manifest(design,work)}


def create_drive_fastener_envelopes(design, work, b):
    """Add nominal hardware for clearance/engagement inspection, without threads.

    These are purchased screw/head/nut/washer envelopes, not manufacturing
    models. Nominal shanks intentionally overlap minor-diameter tapped holes.
    Bearing-block captive-nut pockets and proprietary hub/coupling clamp screws
    remain vendor-controlled and are explicitly excluded from this model.
    """
    root = design.rootComponent
    if any(c.name.startswith('B880 ') for c in design.allComponents):
        raise RuntimeError('Drive fastener envelopes already exist')
    records = []

    def screw(name, diameter, length, head_diameter, head_height, washer=0):
        comp = b.add_component(root, name).component
        _set_attributes(comp, 'purchased_nominal_envelope',
                        'Nominal unthreaded shank and cylindrical head envelope; purchased hardware dimensions and tool engagement must be confirmed.')
        body = b.annulus(comp, f'{diameter/2} mm', '0 mm', '0 mm', f'{length} mm', name='Nominal screw shank').bodies.item(0)
        b.annulus(comp, f'{head_diameter/2} mm', '0 mm', f'{-head_height} mm', f'{head_height} mm', b.JOIN, body, name='Head clearance envelope')
        if washer:
            b.annulus(comp, f'{ {3:3.5,4:4.5,5:5}[diameter]} mm', f'{diameter/2+.2} mm', '0 mm', f'{washer} mm', name='Plain washer envelope')
        return comp

    def nut(name, diameter, height, corner_diameter, washer=1):
        comp = b.add_component(root, name).component
        _set_attributes(comp, 'purchased_nominal_envelope', 'Nut corner-diameter cylinder and washer; nominal locknut height pending exact supplier.')
        b.annulus(comp, f'{corner_diameter/2} mm', f'{diameter/2} mm', f'{washer} mm', f'{height} mm', name='Nut corner clearance envelope')
        b.annulus(comp, f'{ {3:3.5,4:4.5,5:5}[diameter]} mm', f'{diameter/2+.2} mm', '0 mm', f'{washer} mm', name='Plain washer envelope')
        return comp

    def place_y(comp, x, z, y, positive, reuse):
        b.place_part(root, comp, f'{x} mm', f'{-z} mm', f'{y} mm', axis='Y', flip=not positive, reuse=reuse)

    cross = screw('B880 M4x65 channel hanger screw and washer - nominal', 4, 65, 7, 4, 1)
    cross_nut = nut('B881 M4 channel hanger locknut and washer - nominal', 4, 4.8, 8.1)
    index = 0
    for side in (1, -1):
        for x in (-162, -98):
            place_y(cross, x, 91, side*127, side > 0, index > 0)
            place_y(cross_nut, x, 91, side*184, side > 0, index > 0)
            index += 1
    records.append({'hardware':'B880/B881','quantity':4,'stack':'56mm hanger+two1mm washers+4.8mm locknut=62.8mm;65mm screw leaves2.2mm nominal projection'})

    housing = screw('B882 M3x12 housing screw and0.5 washer - nominal', 3, 12, 5.5, 3, .5)
    output = screw('B883 DIN7984 M3x8 output screw - nominal', 3, 8, 5.5, 2)
    for comp, radius, phase, underhead in ((housing,34,HOUSING_PHASE_DEG,82), (output,10,OUTPUT_PHASE_DEG,80.8)):
        index = 0
        for side in (1, -1):
            for k in range(6):
                theta = math.radians(phase + 60*k)
                x = -130 + side*radius*math.cos(theta)
                z = 75 - radius*math.sin(theta)
                place_y(comp, x, z, side*underhead, side < 0, index > 0)
                index += 1
    records.extend([
        {'hardware':'B882','quantity':12,'stack':'12mm−6mm plate−0.5mm washer=5.5mm thread engagement; motor drawing6mm thread depth'},
        {'hardware':'B883','quantity':12,'stack':'8mm−3.8mm counterbore-floor grip=4.2mm thread engagement;2mm head below6mm flange face by0.2mm'}])

    hanger = screw('B887 M5x30 hanger mounting screw and washer - nominal', 5, 30, 8.5, 5, 1)
    anchors = screw('B888 M5x30 stiffener through-anchor screw and washer - nominal', 5, 30, 8.5, 5, 1)
    anchor_nut = nut('B889 M5 stiffener locknut and washer - nominal', 5, 5, 9.3)
    index = 0
    for y in (-156,156):
        for x in (-162,-98):
            b.place_part(root,hanger,f'{x} mm',f'{y} mm','138 mm',flip=True,reuse=index>0)
            index += 1
    index = 0
    for y in (-168,-140,140,168):
        for x in (-170,-20):
            b.place_part(root,anchors,f'{x} mm',f'{y} mm','138 mm',flip=True,reuse=index>0)
            b.place_part(root,anchor_nut,f'{x} mm',f'{y} mm','118 mm',flip=True,reuse=index>0)
            index += 1
    foot = screw('B890 M5x20 motor foot screw and washer - nominal',5,20,8.5,5,1)
    foot_nut = nut('B891 M5 motor foot locknut and washer - nominal',5,5,9.3)
    index = 0
    for y in (-70,-55,55,70):
        for x in (-178,-82):
            b.place_part(root,foot,f'{x} mm',f'{y} mm','128 mm',flip=True,reuse=index>0)
            b.place_part(root,foot_nut,f'{x} mm',f'{y} mm','118 mm',flip=True,reuse=index>0)
            index += 1
    records.extend([
        {'hardware':'B887','quantity':4,'stack':'30mm−16mm bar−3mm floor−1mm washer=10mm hanger thread engagement'},
        {'hardware':'B888/B889','quantity':8,'stack':'30mm−16mm bar−3mm floor−two1mm washers−5mm locknut=4mm projection'},
        {'hardware':'B890/B891','quantity':8,'stack':'20mm−6mm foot−3mm floor−two1mm washers−5mm locknut=4mm projection'}])
    design.computeAll()
    result = {'status':'Nominal purchased fastener envelopes; tool/socket geometry and thread engagement require physical verification',
              'records':records,
              'wheel_hardware_owner':'assembly_finish.py B850/B851/B852 already model tire retainers and hub screws; no duplicates created here',
              'unmodeled':['Bearing-block hardware is created separately by repair_bearing_pockets_and_fasteners; inspect bearing_fastener_manifest.json for its verified nominal stack.',
                           'Four proprietary Ruland clamp screws and supplied Hyper Hub clamp screws: access zones are indicated by model splits; vendor screw geometry not reconstructed.',
                           'Helical threads, drive recesses, real nut flats, thread runout and tolerances are omitted from these clearance envelopes.']}
    (Path(work)/'verification/drive_fastener_manifest.json').write_text(json.dumps(result,indent=2)+'\n')
    return result


def repair_bearing_pockets_and_fasteners(design, work, b):
    """Represent captive-nut clearance and the verified flange grip stack.

    Vendor STEP establishes2.5mm flange thickness and nut-pocket floor. The
    simplified housing keeps a conservative rectangular exterior but circular
    pocket relief contains the purchased hex nut's complete corner envelope.
    Actual pocket shape, nut antirotation and driver access need physical fit.
    """
    root = design.rootComponent
    bearing = next(c for c in design.allComponents if c.name.startswith('B802 '))
    marker = bearing.attributes.itemByName('UGV','nut_pockets_represented')
    if marker:
        raise RuntimeError('Bearing pocket/fastener correction already completed')
    housing = max(bearing.bRepBodies, key=lambda body: body.boundingBox.maxPoint.x-body.boundingBox.minPoint.x)
    _hole_group(b,bearing,housing,[(x,y) for x in (-16,16) for y in (-16,16)],
                '4.25 mm','2.5 mm','7.5 mm','Simplified hex-nut pocket clearance; verified2.5mm floor')
    bearing.attributes.add('UGV','nut_pockets_represented','true')
    screw = b.add_component(root,'B892 M4x12 bearing flange screw and washer - nominal').component
    _set_attributes(screw,'purchased_nominal_envelope','M4x12 with1mm9OD washer,2.5mm channel and2.5mm bearing flange; head accessible from open channel.')
    body=b.annulus(screw,'2 mm','0 mm','0 mm','12 mm',name='M4x12 nominal shank').bodies.item(0)
    b.annulus(screw,'3.5 mm','0 mm','-4 mm','4 mm',b.JOIN,body,name='M4 socket head envelope')
    b.annulus(screw,'4.5 mm','2.2 mm','0 mm','1 mm',name='M4 plain washer')
    nut=b.add_component(root,'B893 DIN934 M4 plain bearing nut - nominal').component
    _set_attributes(nut,'purchased_nominal_envelope','3.2mm plain nut in vendor hex recess; removable medium-strength threadlocker on metal threads. Cylindrical corner envelope omits flats.')
    b.annulus(nut,'4.05 mm','2 mm','0 mm','3.2 mm',name='M4 hex-nut corner envelope')
    index=0
    for side in (1,-1):
        for outer,underhead,nut_face in ((False,135.5,129.5),(True,176.5,182.5)):
            positive = (side>0)==outer
            for dx in (-16,16):
                for dz in (-16,16):
                    for comp,y in ((screw,underhead),(nut,nut_face)):
                        b.place_part(root,comp,f'{-130+side*dx} mm',f'{-(75-dz)} mm',f'{side*y} mm',
                                     axis='Y',flip=not positive,reuse=index>0)
                    index+=1
    design.computeAll()
    result={'status':'Native simplified pockets and nominal hardware; physical antirotation/tool fit pending',
            'source':'https://www.gobilda.com/12mm-bore-heavy-duty-flange-mount-bearing-pillow-block/',
            'saved_vendor_source':'research/vendor/1622-0032-0012-vendor.step',
            'verified_STEP_mm':{'mounting_plane':0,'through_hole_un_chamfered_range':[.125,2.375],
                                'pocket_floor':2.5,'pocket_outer_wall_top':6.375,'mounting_hole_radius':2.025},
            'selected_fastener':'16xM4x12, sixteen1mm washers, sixteen DIN934 M4 plain nuts3.2mm; removable medium-strength threadlocker',
            'stack_mm':{'screw':12,'washer':1,'channel':2.5,'flange':2.5,'nut':3.2,'projection':2.8},
            'unverified':['Exact nut pocket flats/tolerance versus delivered nuts','Driver access and tightening sequence','Fastener preload and channel/housing distortion']}
    (Path(work)/'verification/bearing_fastener_manifest.json').write_text(json.dumps(result,indent=2)+'\n')
    return result


def repair_motor_foot_mounting(design, work, b):
    """Widen703 feet, clear701 locally, and attach rear feet to rear crossrail.

    Creates no Pi carrier changes; the assembly owner raises that carrier and
    provides its two4mm/two10mm metal spacers. Rear Tnut engagement remains a
    delivered-profile measurement gate, explicitly recorded in the report.
    """
    root=design.rootComponent
    bracket=next(c for c in design.allComponents if c.name.startswith('703 '))
    if bracket.attributes.itemByName('UGV','wide_foot_repaired'):
        raise RuntimeError('Motor foot mounting repair already completed')
    for name in ('FourM5 top-foot through holes','Top mounting foot'):
        feature=next((f for f in bracket.features.extrudeFeatures if f.name==name),None)
        if feature is None:
            raise RuntimeError(f'Missing703 feature {name}')
        feature.deleteMe()
        design.computeAll()
    body=bracket.bRepBodies.item(0)
    b.box(bracket,'-70 mm','-52 mm','-30 mm','140 mm','6 mm','36 mm',
          'Widened140mm mounting foot',b.JOIN,body)
    _face_holes(b,bracket,body,1,-52,[(x,-52,z) for x in (-60,60) for z in (-20.5,-5.5)],
                2.75,6,'Four revisedM5 foot anchors into crossrail and floor')
    _face_holes(b,bracket,body,1,-52,[(x,-52,-10.5) for x in (-45,45)],
                2.2,6,'TwoPi carrier M4 clearance holes through foot')
    floor=next(c for c in design.allComponents if c.name.startswith('701 '))
    body=floor.bRepBodies.item(0)
    # Undo the eight superseded motor holes without disturbing the combined
    # accessory-hole feature, which also defines battery and bumper fixings.
    sketch=b.sketch_at(floor)
    for x in (-178,-82):
        for y in (-70,-55,55,70):
            b.circle(sketch,'2.8 mm',f'{x+210} mm',f'{y+180} mm')
    b.extrude(floor,sketch,'3 mm',b.JOIN,body,'Close superseded motor foot holes')
    for y in (75.3,-81.7):
        b.cut_rect(floor,body,'34.8 mm',f'{y+180} mm','0 mm','90.4 mm','6.4 mm','3 mm',
                   'Local clearance around90mm motor vertical plate')
    _hole_group(b,floor,body,[(x+210,y+180) for x in (-190,-70) for y in (-70,-55,55,70)],
                '2.75 mm','0 mm','3 mm','New motor foot anchors at rear crossrail and forward floor')

    def remove_root_part(prefix):
        comps=[c for c in design.allComponents if c.name.startswith(prefix)]
        for comp in comps:
            comp.name='Superseded '+comp.name
            for occurrence in list(root.occurrences):
                if occurrence.component==comp:
                    occurrence.deleteMe()

    remove_root_part('B890 ')
    remove_root_part('B891 ')
    def screw(name,length,washer):
        comp=b.add_component(root,name).component
        _set_attributes(comp,'purchased_nominal_envelope','Unthreaded clearance envelope; exact hardware and usable thread engagement require physical inspection.')
        body=b.annulus(comp,'2.5 mm','0 mm','0 mm',f'{length} mm',name='NominalM5 screw shank').bodies.item(0)
        b.annulus(comp,'4.25 mm','0 mm','-5 mm','5 mm',b.JOIN,body,name='M5 socket head')
        b.annulus(comp,'5 mm','2.7 mm','0 mm',f'{washer} mm',name='Plain washer stack')
        return comp
    front=screw('B890 M5x20 front motor foot screw - nominal',20,1)
    rear=screw('B894 M5x16 rear motor foot screw with2mm washers - provisionalTnut stack',16,2)
    nut=b.add_component(root,'B891 M5 front motor foot locknut and washer - nominal').component
    b.annulus(nut,'4.65 mm','2.5 mm','1 mm','5 mm',name='M5 locknut corner envelope')
    b.annulus(nut,'5 mm','2.7 mm','0 mm','1 mm',name='Underfloor washer')
    for i,y in enumerate((-70,-55,55,70)):
        b.place_part(root,front,'-70 mm',f'{y} mm','128 mm',flip=True,reuse=i>0)
        b.place_part(root,nut,'-70 mm',f'{y} mm','118 mm',flip=True,reuse=i>0)
        b.place_part(root,rear,'-190 mm',f'{y} mm','129 mm',flip=True,reuse=i>0)
    bracket.attributes.add('UGV','wide_foot_repaired','true')
    _set_attributes(bracket,'machined_not_printed',
                    'Outsource6061 bracket:90x86x6mm vertical plate,140x36x6mm foot. Rearanchors atx-190 into2020crossrail; frontx-70 throughfloor. SixM3 fixedfront datum unchanged.')
    design.computeAll()
    result={'status':'Native mounting geometry corrected; purchased Tnut seating/depth and structural stiffness unverified',
            'foot_global_bounds_right_mm':[[-200,45.5,121],[-60,81.5,127]],
            'motor_vertical_relief_right_mm':[[-175.2,75.3,118],[-84.8,81.7,121]],
            'rear_stack':'FourM5x16;6mm foot+3mm floor+2mm washers leaves5mm screw intrusion below rail top118mm. Matched2020M5Tnut and slot depth must be measured; do not bottom screw or accept incomplete thread engagement.',
            'front_stack':'FourM5x20;6mm foot+3mm floor+two1mm washers+5mm locknut leaves4mm nominal projection.',
            'pi_carrier':'Assembly owner must raise131 from124to131mm:two4mm spacers onfoot atY65,two10mm spacers onfloor atY127. TwoM4 foot clearances atX-175/-85,Y+/-65.',
            'unmodeled':'Exact rear M5Tnut geometry is supplier-controlled; no fictitious nut dimensions are inserted into the vendor slot.',
            'fabrication':'Outsourced CNC; widened foot changes blank/quote. No user-owned CNC required.'}
    (Path(work)/'verification/motor_foot_repair.json').write_text(json.dumps(result,indent=2)+'\n')
    return result


def repair_bar_anchors(design, work, b):
    """Recess eight bar anchor heads to clear the resistor heat spreader."""
    root=design.rootComponent
    for prefix,positions in [('709 ',[(x,y) for x in (9,159) for y in (8,36)]),
                             ('710 ',[(x,48-y) for x in (9,159) for y in (8,36)])]:
        comp=next(c for c in design.allComponents if c.name.startswith(prefix))
        if comp.attributes.itemByName('UGV','anchor_counterbores'):
            raise RuntimeError(f'{prefix} anchor correction already completed')
        _hole_group(b,comp,comp.bRepBodies.item(0),positions,'5.25 mm','10 mm','6 mm',
                    '10.5mm anchor head counterbores6mm deep')
        comp.attributes.add('UGV','anchor_counterbores','true')
    old=next(c for c in design.allComponents if c.name.startswith('B888 '))
    old.name='Superseded '+old.name
    for occurrence in list(root.occurrences):
        if occurrence.component==old:
            occurrence.deleteMe()
    screw=b.add_component(root,'B888 M5x25 recessed stiffener anchor screw and washer - nominal').component
    body=b.annulus(screw,'2.5 mm','0 mm','0 mm','25 mm',name='M5x25 shank').bodies.item(0)
    b.annulus(screw,'4.25 mm','0 mm','-5 mm','5 mm',b.JOIN,body,name='M5 socket head flush with stiffener')
    b.annulus(screw,'5 mm','2.7 mm','0 mm','1 mm',name='1mm washer within counterbore')
    _set_attributes(screw,'purchased_nominal_envelope','5mm head+1mm washer fits6mm counterbore. Head flush at137mm; shank25mm ends107mm. Confirm delivered head/washer heights.')
    i=0
    for y in (-168,-140,140,168):
        for x in (-170,-20):
            b.place_part(root,screw,f'{x} mm',f'{y} mm','132 mm',flip=True,reuse=i>0)
            i+=1
    design.computeAll()
    result={'status':'Native nominal head clearance; actual head and washer heights require inspection',
            'counterbore_mm':{'diameter':10.5,'depth':6,'remaining_bar_thickness':10},
            'anchor_screws':'EightM5x25;fourM5x30 hanger bolts unchanged',
            'world_head_top_mm':137,'world_thread_tip_mm':107,
            'lower_stack':'10mm residual bar+3mm floor+two1mm washers+5mm nut=20mm;25mm screw gives5mm nominal projection',
            'screen':'Counterbores occur at supports. Conservative remaining10mm full-width rectangular section under327N rear-hanger case sees approximately2.03MPa at5.25mm from rear support. Not a local stress or prying analysis; original uniform-bar deflection screen does not model this detail.',
            'mass_change_estimate_kg':-8*math.pi*(5.25**2-2.75**2)*6*2.7e-6}
    (Path(work)/'verification/bar_anchor_repair.json').write_text(json.dumps(result,indent=2)+'\n')
    return result


def finish_deck_access(design, work, b):
    """Provide shared deck access to ten structural M5 heads above plate702."""
    root=design.rootComponent
    deck=next(c for c in design.allComponents if c.name.startswith('121 '))
    if deck.attributes.itemByName('UGV','structural_bolt_access'):
        raise RuntimeError('Deck structural access already completed')
    origins=[(-209,-179),(1,-179),(-209,1),(1,1)]
    anchors=[(x,y) for x in (-190,-120,0,120,190) for y in (-160,160)]
    radius=5.75
    positions=set()
    for ox,oy in origins:
        for x,y in anchors:
            local=(x-ox,y-oy)
            if -radius<local[0]<208+radius and -radius<local[1]<178+radius:
                positions.add(local)
    # Actual inverse transforms yieldX=-1,19,89,119,189,209 andY=19,159.
    # X=-1/209 create open notches beside the2mm seam, not disconnected holes.
    for feature in list(deck.features):
        if feature.name.startswith('Modeled part ID 121'):
            feature.deleteMe()
    _hole_group(b,deck,deck.bRepBodies.item(0),sorted(positions),'5.75 mm','0 mm','4 mm',
                '11.5mm access ports and seam notches for structuralM5 bolts')
    # Closed separated strokes avoid text-reference failures and zero-width
    # contacts, and keep the number clear of the nearby port centered89,19.
    sketch=b.sketch_at(deck,'4 mm')
    height=5;t=height/9;width=height*.5
    segments={'a':(t,height-t,width-2*t,t),'g':(t,height/2-t/2,width-2*t,t),
              'd':(t,0,width-2*t,t),'b':(width-t,height/2+t/2,t,height/2-1.5*t),
              'e':(0,t,t,height/2-1.5*t),'c':(width-t,t,t,height/2-1.5*t)}
    for i,digit in enumerate('121'):
        for letter in ('bc' if digit=='1' else 'abged'):
            x,y,w,h=segments[letter]
            x+=70+i*(width+2*t);y+=20
            lines=sketch.sketchCurves.sketchLines.addTwoPointRectangle(
                b.point(x+.025,y+.025),b.point(x+w-.025,y+h-.025))
            for line in lines:line.isFixed=True
    b.extrude(deck,sketch,'-0.4 mm',b.CUT,deck.bRepBodies.item(0),'Modeled part ID 121 closed separated strokes')
    bolt=b.add_component(root,'B896 M5x10 upper structural screw and washer - provisionalTnut stack').component
    _set_attributes(bolt,'purchased_nominal_envelope','M5x10 passes1mmwasher+3mmplate into20seriesTnut/post interface. Exact nut/slot/end-tap engagement must be verified before tightening.')
    body=b.annulus(bolt,'2.5 mm','0 mm','0 mm','10 mm',name='M5x10 nominal shank').bodies.item(0)
    b.annulus(bolt,'4.25 mm','0 mm','-5 mm','5 mm',b.JOIN,body,name='M5 socket head access envelope')
    b.annulus(bolt,'5 mm','2.7 mm','0 mm','1 mm',name='Plain washer below head')
    for i,(x,y) in enumerate(anchors):
        b.place_part(root,bolt,f'{x} mm',f'{y} mm','251 mm',flip=True,reuse=i>0)
    deck.attributes.add('UGV','structural_bolt_access','true')
    design.computeAll()
    result={'status':'Native access holes; exact purchased Tnut/post engagement remains physical gate',
            'world_anchors_mm':anchors,'common_part_ports_local_mm':sorted(positions),
            'port_diameter_mm':11.5,'panel_origins_mm':origins,'panel_size_mm':[208,178,4],
            'seam_notches':'LocalX-1/209 create ports at the2mm center seam. Shared part includes extra symmetric ports.',
            'label':'121 moved to local70,20;5mm high separated modeled strokes',
            'hardware':'TenM5x10 plus1mm washers;underhead251,tip241,headtop256.3mm aluminumplate247..250 gives6mm nominal intrusion belowrail/post top247.',
            'limitations':['Supplier-matched Tnuts and post end-taps require measured depth and engagement; neither is a certified connection here.',
                           'Heads stand2mm above deck254 and remain outside centered240mm-wide payload becauseY=+/-160.',
                           'Allen-key access is represented by11.5mm port; actual tool/recess and manufacturing tolerances require fit check.']}
    (Path(work)/'verification/deck_access_manifest.json').write_text(json.dumps(result,indent=2)+'\n')
    return result


def restore_upper_frame(design, work, b):
    """Restore the four upper rails using precise root-context bounds.

    The earlier lower-rail deletion used cached display bounds and deleted
    these upper rails too. This function is idempotent for the expected four
    positions and refuses unexpected extras rather than hiding them.
    """
    root=design.rootComponent
    group=next(c for c in design.allComponents if c.name.startswith('Chassis -'))
    specifications=[('B820','2020 rail400mm - purchased solid envelope',400,
                     [(-200,-170,227,0,((-200,-170,227),(200,-150,247))),
                      (-200,150,227,0,((-200,150,227),(200,170,247)))]),
                    ('B821','2020 rail300mm - purchased solid envelope',300,
                     [(-180,-150,227,90,((-200,-150,227),(-180,150,247))),
                      (200,-150,227,90,((180,-150,227),(200,150,247)))])]
    added=[]
    def bounds(occ):
        box=occ.preciseBoundingBox
        return [[box.minPoint.x*10,box.minPoint.y*10,box.minPoint.z*10],
                [box.maxPoint.x*10,box.maxPoint.y*10,box.maxPoint.z*10]]
    def matches(actual,expected):
        return all(abs(actual[i][j]-expected[i][j])<.001 for i in range(2) for j in range(3))
    for pid,name,length,placements in specifications:
        comp=next((c for c in design.allComponents if c.name.startswith(pid+' ')),None)
        existing=[o for o in root.allOccurrences if o.component.name.startswith(pid+' ')]
        missing=[]
        for x,y,z,angle,expected in placements:
            if not any(matches(bounds(o),expected) for o in existing):
                missing.append((x,y,z,angle))
        if len(existing)+len(missing)!=2:
            raise RuntimeError(f'{pid}: unexpected existing rail position/count; refusing blind addition')
        new_component=False
        if comp is None:
            comp=b.add_component(group,pid+' '+name).component
            b.box(comp,'0 mm','0 mm','0 mm',f'{length} mm','20 mm','20 mm','Purchased extrusion outer envelope')
            _set_attributes(comp,'purchased_simplified',
                            '20x20 extrusion exterior and cut length verified by selected family. Slots/internal cavities omitted; matched fasteners and end-joint hardware require supplier dimensions.')
            new_component=True
        for index,(x,y,z,angle) in enumerate(missing):
            b.place_part(group,comp,f'{x} mm',f'{y} mm',f'{z} mm',angle=f'{angle} deg',
                         reuse=not(new_component and index==0))
            added.append({'id':pid,'position_mm':[x,y,z],'angle_deg':angle})
    design.computeAll()
    rows=[]
    for pid,name,length,placements in specifications:
        actual=[o for o in root.allOccurrences if o.component.name.startswith(pid+' ')]
        if len(actual)!=2 or not all(any(matches(bounds(o),p[4]) for o in actual) for p in placements):
            raise RuntimeError(f'{pid}: upper-frame precise-bound verification failed')
        rows.extend({'name':o.component.name,'occurrence':o.fullPathName,'bounds_mm':bounds(o)} for o in actual)
    result={'status':'Restored four upper purchased rail envelopes and verified exact placement; slot and connection geometry remain simplified',
            'added':added,'components':rows,'expected_counts':{'B820':2,'B821':2},
            'next_check':'Repeat full native interference inspection with upper rails present, especially power cover and access hardware.'}
    (Path(work)/'verification/upper_frame_restoration.json').write_text(json.dumps(result,indent=2)+'\n')
    return result


def repair_rear_bar_anchor_clearance(design, work, b):
    """Clear hangers while keeping closed pockets and fully supported washers.

    Rear anchors move to X=-174 mm. DIN433 M5 small steel washers replace
    the upper anchor washers. Recesses are9.5 mm diameter and6.2 mm deep,
    allowing the published1.1 mm washer maximum under the nominal5 mm head.
    """
    root=design.rootComponent
    already_complete=bool(root.attributes.itemByName('UGV','rear_bar_anchor_clearance'))
    edits=[]
    for prefix in ('709 ','710 '):
        comp=next(c for c in design.allComponents if c.name.startswith(prefix))
        old_recess=next((f for f in comp.features.extrudeFeatures
                         if f.name=='10.5mm anchor head counterbores6mm deep'),None)
        if old_recess is not None:
            old_recess.deleteMe()
            design.computeAll()
        count=0
        for sketch in comp.sketches:
            for circle in sketch.sketchCurves.sketchCircles:
                center=circle.centerSketchPoint
                if abs(circle.radius*10-2.75)<1e-5:
                    if abs(center.geometry.x*10-9)<1e-5:
                        center.isFixed=False
                        if not center.move(C.Vector3D.create(-.4,0,0)):
                            raise RuntimeError(f'Cannot relocate {prefix} anchor circle')
                        center.isFixed=True
                    if abs(center.geometry.x*10-5)<1e-5:
                        count+=1
        if count!=2:
            raise RuntimeError(f'{prefix}: expected two rear through-hole circles, found{count}')
        positions=[(x,y) for x in (5,159) for y in ((8,36) if prefix=='709 ' else (12,40))]
        recess_name='DIN433 small washer closed counterbores9.5mm diameter6.2mm deep'
        if not any(f.name==recess_name for f in comp.features.extrudeFeatures):
            _hole_group(b,comp,comp.bRepBodies.item(0),positions,'4.75 mm','9.8 mm','6.2 mm',recess_name)
        edits.append({'component':comp.name,'moved_circles':count})
    floor=next(c for c in design.allComponents if c.name.startswith('701 '))
    count=0
    for sketch in floor.sketches:
        for circle in sketch.sketchCurves.sketchCircles:
            center=circle.centerSketchPoint
            if any(abs(center.geometry.y*10-y)<1e-5 for y in (12,40,320,348)) and abs(circle.radius*10-2.75)<1e-5:
                if abs(center.geometry.x*10-40)<1e-5:
                    center.isFixed=False
                    if not center.move(C.Vector3D.create(-.4,0,0)):
                        raise RuntimeError('Cannot relocate701 rear anchor circle')
                    center.isFixed=True
                if abs(center.geometry.x*10-36)<1e-5:
                    count+=1
    if count!=4:
        raise RuntimeError(f'701: expectedfour rear anchor holes, found{count}')
    upper=next(c for c in design.allComponents if c.name.startswith('B888 '))
    lower=next(c for c in design.allComponents if c.name.startswith('B889 '))
    active_origin_names=(upper.name+' location',lower.name+' location')
    moved_origins=0
    for origin in root.jointOrigins:
        if origin.name.startswith(active_origin_names):
            if abs(origin.offsetX.value*10+170)<1e-5:
                origin.offsetX.expression='-174 mm'
            if abs(origin.offsetX.value*10+174)<1e-5:
                moved_origins+=1
    if moved_origins!=8:
        raise RuntimeError(f'Expected8 rear screw/nut origins, found{moved_origins}')
    changed=0
    for sketch in upper.sketches:
        for dimension in sketch.sketchDimensions:
            diameter=F.SketchDiameterDimension.cast(dimension)
            if diameter is not None and abs(diameter.parameter.value*10-10)<1e-5:
                diameter.parameter.expression='9 mm'
            if diameter is not None and abs(diameter.parameter.value*10-9)<1e-5:
                changed+=1
    if changed!=1:
        raise RuntimeError(f'Expected one upper washer OD dimension, found{changed}')
    lowered=0
    for origin in root.jointOrigins:
        if origin.name.startswith(upper.name+' location'):
            origin.offsetZ.expression='131.8 mm'
            lowered+=1
    if lowered!=8:
        raise RuntimeError(f'Expected8 upper anchor screw origins, found{lowered}')
    _set_attributes(upper,'purchased_nominal_envelope',
                    'M5x25 socket screw with DIN433/ISO7092 steel washer9OD5.3IDx1mm nominal, washer maximum1.1mm. Underhead131.8; nominal headtop136.8, below heatplate137. Confirm actual stack.')
    if not already_complete:
        root.attributes.add('UGV','rear_bar_anchor_clearance','true')
    design.computeAll()
    result={'status':'Native coordinates revised; final interference and outsourced drawing check required',
            'rear_anchor_x_mm':-174,'front_anchor_x_mm':-20,'support_span_mm':154,
            'rear_anchor_y_mm':[-168,-140,140,168],
            'rear_washer_to_hanger_x_gap_mm':1,
            'closed_counterbore_mm':{'diameter':9.5,'depth':6.2,'remaining_bar_thickness':9.8},
            'minimum_counterbore_to_bar_rear_ligament_mm':0.25,
            'minimum_upper_washer_to_bar_rear_margin_mm':0.5,
            'minimum_through_hole_to_bar_rear_ligament_mm':2.25,
            'upper_washers':'Eight DIN433/ISO7092 M5 steel washers, OD9 maximum, ID5.3..5.48, thickness0.9..1.1mm. Lower nut washers remain nominalOD10.',
            'washer_source':'https://www.aspenfasteners.com/m5-din-433-iso-7092-metric-flat-washers-small-outside-diameter-steel-zinc-plated/',
            'source_access_date':'2026-10-01',
            'nominal_head_top_z_mm':136.8,'head_top_with_maximum_washer_z_mm':136.9,
            'assembly_gate':'Inspect closed pocket edge, actual screw head and washer heights, machined edge/bore tolerances and load spreading. Do not replace with ordinary10mmOD washers.',
            'rear_floor_transfer_length_mm':6,'front_floor_transfer_length_mm':10,
            'edits':edits,'floor_holes_moved':count,'fastener_origins_moved':moved_origins,
            'upper_washer_dimensions_changed':changed,'upper_screws_lowered':lowered}
    (Path(work)/'verification/rear_bar_anchor_clearance.json').write_text(json.dumps(result,indent=2)+'\n')
    return result


def finish_frame_connections(design, work, b):
    """Connect every frame member with modeled, serviceable metal hardware.

    Gusset envelope/interfaces use the published80/20 14059 drawing. TNUTZ
    EXM2020 rails retain their matched TNUTZ nuts; unseen nut geometry is a
    clearly named thread-interface proxy, not fabricated vendor CAD.
    """
    root=design.rootComponent
    if root.attributes.itemByName('UGV','frame_connections_completed'):
        return json.loads((Path(work)/'verification/frame_connections.json').read_text())
    if any(c.name.startswith('B825 ') for c in design.allComponents):
        raise RuntimeError('Frame connection construction partially exists; inspect before recovery')
    by_prefix=lambda prefix:next(c for c in design.allComponents if c.name.startswith(prefix))
    post=by_prefix('B823 ')
    _hole_group(b,post,post.bRepBodies.item(0),[(10,10)],'2.74 mm','0 mm','106 mm',
                'Verified5.48mm core bore - outsourceM6x1 end taps25mm bothends')
    _set_attributes(post,'purchased_machined_extrusion',
                    'TNUTZEXM2020 published5.48+/-0.20mm centerbore; supplier offersM6x1x25mm endtaps. NeverM5. Lobedcore/slots omitted. Orderfour106mm posts tappedbothends andcheck15.4mm screwengagement.')
    for prefix in ('701 ','702 '):
        plate=by_prefix(prefix)
        _hole_group(b,plate,plate.bRepBodies.item(0),[(x,y) for x in (20,400) for y in (20,340)],
                    '3.3 mm','0 mm','3 mm','M6upright endbolt cornerclearances6.6mm')
    deck=by_prefix('121 ')
    _hole_group(b,deck,deck.bRepBodies.item(0),[(x,y) for x in (19,189) for y in (19,159)],
                '6.25 mm','0 mm','4 mm','12.5mm cornerports clearM6upright washers')
    upperrail=by_prefix('B820 ')
    _hole_group(b,upperrail,upperrail.bRepBodies.item(0),[(10,10),(390,10)],'3.3 mm','0 mm','20 mm',
                'Upright end screw access bores through upper20mm rail')
    lowerrail=by_prefix('B824 ')
    _hole_group(b,lowerrail,lowerrail.bRepBodies.item(0),[(10,10),(330,10)],'3.3 mm','0 mm','20 mm',
                'Upright end screw bores in shared lower340mm rail')
    # Move four floor-to-slot anchors clear of the finalized electronics.
    moves={(0,-120):(0,-25),(0,120):(0,145),(190,-120):(190,-140),(190,120):(190,143)}
    floor=by_prefix('701 ')
    moved=[]
    for old,new in moves.items():
        matches=[]
        for sketch in floor.sketches:
            for circle in sketch.sketchCurves.sketchCircles:
                p=circle.centerSketchPoint.geometry
                if abs(p.x*10-(old[0]+210))<1e-5 and abs(p.y*10-(old[1]+180))<1e-5 and abs(circle.radius*10-2.75)<1e-5:
                    matches.append(circle)
        if len(matches)!=1:
            raise RuntimeError(f'Expected one structural floor hole at{old}, found{len(matches)}')
        center=matches[0].centerSketchPoint;center.isFixed=False
        if not center.move(C.Vector3D.create((new[0]-old[0])/10,(new[1]-old[1])/10,0)):
            raise RuntimeError('Failed to move structural floor hole')
        center.isFixed=True;moved.append({'old_xy_mm':old,'new_xy_mm':new})
    # Existing short upper corner screws only reached the rail slot, not the post.
    old=by_prefix('B896 ')
    corners=[]
    for occurrence in list(root.occurrences):
        if occurrence.component!=old:
            continue
        box=occurrence.preciseBoundingBox
        x=(box.minPoint.x+box.maxPoint.x)*5
        if abs(abs(x)-190)<1e-5:
            corners.append(occurrence)
    if len(corners)!=4:
        raise RuntimeError(f'Expected four short upper corner screws, found{len(corners)}')
    old_connections=[]
    for joint in root.joints:
        origin=F.JointOrigin.cast(joint.geometryOrOriginTwo)
        if origin is None or not origin.name.startswith(old.name+' location'):
            continue
        if (abs(abs(origin.offsetX.value*10)-190)<1e-5
                and abs(abs(origin.offsetY.value*10)-160)<1e-5
                and abs(origin.offsetZ.value*10-251)<1e-5):
            old_connections.append((joint,origin))
    if len(old_connections)!=4:
        raise RuntimeError(f'Expected four short-screw placement joints, found{len(old_connections)}')
    for joint,origin in old_connections:
        joint.deleteMe();origin.deleteMe()
    removed=[o.name for o in corners]
    for occurrence in corners:
        occurrence.deleteMe()

    longbolt=b.add_component(root,'B897 M6x40 upright end screw and washer').component
    shaft=b.annulus(longbolt,'3 mm','0 mm','0 mm','40 mm',name='M6x40 nominal shank').bodies.item(0)
    b.annulus(longbolt,'5 mm','0 mm','-6 mm','6 mm',b.JOIN,shaft,name='Socket head')
    b.annulus(longbolt,'6 mm','3.2 mm','0 mm','1.6 mm',name='ISO7089M6 washer')
    _set_attributes(longbolt,'purchased_nominal_envelope',
                    'EightM6x40+1.6mmwashers, fourtop/fourbottom.3mmsheet+20mmrail+washer gives15.4mm nominalpost-end engagement. TNUTZ offersM6x1x25mm tap. Verify effective fullthreaddepth andnonbottomingfit.')
    number=0
    for x in (-190,190):
        for y in (-160,160):
            b.place_part(root,longbolt,f'{x} mm',f'{y} mm','251.6 mm',flip=True,reuse=number>0);number+=1
            b.place_part(root,longbolt,f'{x} mm',f'{y} mm','96.4 mm',reuse=True);number+=1
    lowerpoints=[(-190,-120),(-190,120),(0,-25),(0,145),(190,-140),(190,143)]
    for x,y in lowerpoints:
        b.place_part(root,old,f'{x} mm',f'{y} mm','122 mm',flip=True,reuse=True)

    group=b.add_component(root,'B825 80-20 14059 gusset and matched TNUTZ mounting set').component
    bracket=b.add_component(group,'B826 80-20 14059 inside gusset - verified interface envelope').component
    _set_attributes(bracket,'purchased_simplified',
                    'Primary14059 drawing:A/B/K18mm,F3mm,H2mm,J5.3mm,G7mm,D10.5mm,E9mm. Circular5.3mm holes inscribe actual5.3x7mm slots at selectedcenters. Small castingfillets omitted. Sourcehttps://8020.net/14059.html accessed2026-10-01.')
    body=b.box(bracket,'0 mm','0 mm','0 mm','3 mm','18 mm','18 mm','Gusset first3mm leg').bodies.item(0)
    b.box(bracket,'0 mm','0 mm','0 mm','18 mm','3 mm','18 mm','Gusset second3mm leg',b.JOIN,body)
    for z in (0,16):
        sketch=b.sketch_at(bracket,f'{z} mm')
        points=[(3,3),(18,3),(3,18)]
        for a,c in zip(points,points[1:]+points[:1]):
            line=sketch.sketchCurves.sketchLines.addByTwoPoints(b.point(*a),b.point(*c));line.isFixed=True
        b.extrude(bracket,sketch,'2 mm',b.JOIN,body,'Two2mm reinforcing webs')
    _face_holes(b,bracket,body,0,0,[(0,10.5,9)],2.65,3,'Inscribed clearance within first manufacturer slot')
    _face_holes(b,bracket,body,1,0,[(10.5,0,9)],2.65,3,'Inscribed clearance within second manufacturer slot')
    b.place_part(group,bracket,'0 mm','0 mm','0 mm')
    screw=b.add_component(group,'B827 TNUTZ COMBO020B M5x8 button-head screw envelope').component
    shaft=b.annulus(screw,'2.5 mm','0 mm','0 mm','8 mm',name='M5x8 nominal shank').bodies.item(0)
    b.annulus(screw,'4.75 mm','0 mm','-2.75 mm','2.75 mm',b.JOIN,shaft,name='Maximum button-head clearance envelope')
    _set_attributes(screw,'purchased_nominal_envelope',
                    'TNUTZ COMBO020B M5x8 screw with its matchednut.3mm gusset grip leaves5mm penetration fromrailface. Button-head envelope9.5x2.75; inspect deliveredhead and3mmhexdriver access.')
    nut=b.add_component(group,'B828 TNUTZ matched Tnut - M5 thread-interface proxy only').component
    b.annulus(nut,'2.75 mm','2.1 mm','4 mm','3 mm',name='Provisional tapped interface zone - outer nut shape omitted')
    _set_attributes(nut,'purchased_interface_proxy',
                    'KnownM5 thread only; outerTnut body/ball/rail cavity omitted because TNUTZ doesnotpublish theirdimensions.3mm displayedzone isprovisional and isnot athread-engagement claim. Retain matchedEXM2020/COMBO020B; measure slot andnut beforeloadtest.')

    def along_x(component,underhead,other,vertical,reuse=False):
        occurrence=group.occurrences.addExistingComponent(component,C.Matrix3D.create()) if reuse else b.first_occ(group,component)
        try:occurrence.isGrounded=False
        except RuntimeError:pass
        if hasattr(occurrence,'isGroundToParent'):
            try:occurrence.isGroundToParent=False
            except RuntimeError:pass
        datum=group.sketches.itemByName('Assembly datum')
        geometry=F.JointGeometry.createByPoint(datum.originPoint)
        origin_input=group.jointOrigins.createInput(geometry)
        origin_input.xAxisEntity=group.yConstructionAxis;origin_input.zAxisEntity=group.xConstructionAxis
        origin_input.offsetX=b.value(f'{other} mm');origin_input.offsetY=b.value(f'{vertical} mm');origin_input.offsetZ=b.value(f'{underhead} mm')
        origin=group.jointOrigins.add(origin_input);origin.name=component.name+' X axis location';origin.isLightBulbOn=False
        sketch=component.sketches.add(component.xYConstructionPlane);sketch.name='Frame fastener datum';sketch.isVisible=False
        child=sketch.originPoint.createForAssemblyContext(occurrence)
        joint_input=group.joints.createInput(F.JointGeometry.createByPoint(child),origin)
        joint_input.setAsRigidJointMotion();joint_input.isFlipped=True
        joint=group.joints.add(joint_input);joint.name=component.name+' fixed X interface';joint.isLightBulbOn=False
    along_x(screw,3,10.5,9)
    along_x(nut,3,10.5,9)
    b.place_part(group,screw,'10.5 mm','-9 mm','3 mm',axis='Y',flip=True,reuse=True)
    b.place_part(group,nut,'10.5 mm','-9 mm','3 mm',axis='Y',flip=True,reuse=True)
    placements=[(-180,-150,0,'rear left upper corner'),(180,-150,90,'front left upper corner'),
                (180,150,180,'front right upper corner'),(-180,150,270,'rear right upper corner'),
                (-180,-10,270,'rear center T lower side'),(-180,10,0,'rear center T upper side'),
                (180,-10,180,'front center T lower side'),(180,10,90,'front center T upper side')]
    for index,(x,y,angle,description) in enumerate(placements):
        b.place_part(root,group,f'{x} mm',f'{y} mm','228 mm',angle=f'{angle} deg',reuse=index>0)
    design.computeAll()
    root.attributes.add('UGV','frame_connections_completed','true')
    result={'date':'2026-10-01','status':'Native joints and nominal interfaces modeled; repeat native interference and fit checks before fabrication',
            'gusset_model':'80/20 14059,18mm, no locatingtabs','gusset_source':'https://8020.net/14059.html',
            'drawing_source':'https://8020.net/media/catalog/product/1/4/14059_dimensional.png',
            'gusset_unit_price_usd':1.31,'gusset_price_date':'2026-10-01',
            'nut_screw_model':'TNUTZ COMBO-020-B,matched to TNUTZ EXM2020 rails, not80/20rail',
            'nut_screw_source':'https://www.tnutz.com/product/combo-020-b/','combo_unit_price_usd':0.60,
            'cross_supplier_inference':'14059uses3mmlegs and manufacturer recommendsM5x8 hardware. TNUTZcombo isrecommended forTNUTZ20seriesgussets/rails. Confirm purchased3mmgrip/nutdepth; no interchangeability ofTNUTZnuts with80/20rails isclaimed.',
            'installed_counts':{'gussets':8,'gusset_M5x8_and_matched_Tnuts':16,'upright_M6x40_and_1p6mmwashers':8,
                                'upper_M5x10_and_1mmwashers_and_Tnuts':6,'lower_M5x10_and_1mmwashers_and_Tnuts':6},
            'upper_and_lower_endbolt_xy_mm':[(x,y) for x in (-190,190) for y in (-160,160)],
            'upper_endbolt_underhead_z_mm':251.6,'lower_endbolt_underhead_z_mm':96.4,
            'post_thread_engagement_nominal_mm':15.4,'post_vendor_offered_tap_depth_mm':25,'post_stock_core_diameter_mm':5.48,
            'upper_short_bolts_removed':removed,'floor_anchors_xy_mm':lowerpoints,'floor_holes_moved':moved,
            'gusset_placements':[{'inside_corner_xy_mm':[x,y],'rotation_deg':a,'description':desc,'bounds_z_mm':[228,246]} for x,y,a,desc in placements],
            'fabrication':['Order four106mm TNUTZposts withsupplier-offeredM6x1x25mm endtaps bothends. Confirm usablefullthread depth exceeds15.4mm screwengagement. M5tapping isnotpossible inpublished5.48mm core.',
                           'OutsourceØ6.6mm throughholes in two400mm rails atlocalX10/390,Y10 and three340mm rails atlocalX10/330,Y10. Middlelowerrail has two unused standardized holes.',
                           'Move four floor-anchor holes to the listed coordinates; preserve existing corner and accessory patterns.'],
            'assembly_sequence':['Assemble upperrail rectangle andcenterrail usingeightgussets; leave topplate off forhorizontal3mmhexdriver access.',
                                 'Install fourposts to upperrails withfourlongscrews, thenlowerplate andthreecrossrails withfourbottomlongscrews.',
                                 'Install six lowerfloor-to-Tnut screws before electronics andbatterycradles. The(0,-25)head is beneath raised batterytray.',
                                 'Fit topplate/deck andsixshortupperrail screws; tighten frame square using suppliersjointinstructions, thenrecheck afterstagedloading.'],
            'service_clearances':['GussetlowZ228 gives3mm nominalclearance abovepowerlid225; upperplate247 is1mm abovegussettop246.',
                                  'Enlarged12.5mm cornerdeckports clear12mmM6washers and10mmheads. OtherM5ports remain11.5mm. Actual5mmhexdriver andwasherfit mustbeverified.',
                                  'Remaininglowerboltheadclearances are nominal; batterytray bottom128 gives1mm toheadtop127.'],
            'measurement_gates':['TNUTZ nutexternalshape/ball, slotdepth, effectivefullthreadengagement andnonbottoming screwfit.',
                                 'Outsourcedpost fullthreadlength, raildrill coaxiality anddeliveredgusset/driver clearances.',
                                 'Completeframeracking, bolt-slip andmotoralignment under the stagedpayload test.']}
    (Path(work)/'verification/frame_connections.json').write_text(json.dumps(result,indent=2)+'\n')
    masses=[]
    for occurrence in root.allOccurrences:
        comp=occurrence.component;pid=comp.name.split(' ',1)[0]
        if not(pid.isdigit() and 700<=int(pid)<800):
            continue
        volume=sum(body.volume*1000 for body in comp.bRepBodies if body.isSolid)
        masses.append({'id':pid,'component':comp.name,'occurrence':occurrence.fullPathName,
                       'volume_mm3':volume,'mass_if_aluminum_2700kg_m3_kg':volume*2.7e-6,
                       'mass_if_steel_7850kg_m3_kg':volume*7.85e-6 if pid=='707' else None})
    mass_report={'date':'2026-10-01','source':'Current native exact solid volume, each placed fabricated occurrence counted once',
                 'parts':masses,'aluminum_case_total_kg':sum(r['mass_if_aluminum_2700kg_m3_kg'] for r in masses),
                 'limits':['707 guard alloy is unresolved; steel alternative mass is reported separately.',
                           'Purchased rail envelopes are solid simplifications and excluded; use vendor linear mass.',
                           'Motors, battery, sensors, purchased shafts/bearings/couplings, fasteners and all printed parts are excluded.',
                           'These are geometric mass estimates, not a measured robot mass.']}
    (Path(work)/'verification/fabricated_metal_mass.json').write_text(json.dumps(mass_report,indent=2)+'\n')
    return result
