"""Create editable caster wheels, provisional donor forks, and load-path hardware.

The supplied wheel components must already exist, unplaced, at the design root.
Purchased donor fork shape and axle are explicitly provisional. The manufacturer
plate, height, trail and published wheel interfaces are used; physical fork and
axle measurements remain mandatory before releasing these parts for printing.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import adsk.core as C
import adsk.fusion as F


def _tag(component, kind, notes):
    component.attributes.add('UGV', 'manufacturing_kind', kind)
    component.attributes.add('UGV', 'interface_evidence', notes)


def _polygon(b, sketch, points):
    for start, end in zip(points, points[1:] + points[:1]):
        sketch.sketchCurves.sketchLines.addByTwoPoints(b.point(*start), b.point(*end))


def repair_existing_caster_flange(design, b):
    """Update existing113 counterseats for the6.72mm ISO10642 head maximum.

    The change is restricted to the four6.6mm sketch diameter dimensions and
    their four caster_width-1.6mm construction planes in component113. It is
    idempotent. An unexpected feature count raises rather than releasing an
    incompletely repaired part.
    """
    components = [comp for comp in design.allComponents if comp.name.startswith('113 ')]
    if len(components) != 1:
        raise RuntimeError(f'Expected one caster flange113 component, found{len(components)}')
    comp = components[0]
    diameters_changed = planes_changed = 0
    final_diameters = final_planes = 0
    for sketch in comp.sketches:
        for dimension in sketch.sketchDimensions:
            diameter = F.SketchDiameterDimension.cast(dimension)
            if diameter is None:
                continue
            mm = diameter.parameter.value * 10
            if abs(mm - 6.6) < 1e-5:
                diameter.parameter.expression = '7 mm'
                diameters_changed += 1
            if abs(diameter.parameter.value * 10 - 7) < 1e-5:
                final_diameters += 1
    for plane in comp.constructionPlanes:
        definition = F.ConstructionPlaneOffsetDefinition.cast(plane.definition)
        if definition is None:
            continue
        expression = definition.offset.expression.replace(' ', '')
        if expression == 'caster_width-1.6mm':
            definition.offset.expression = 'caster_width-1.8 mm'
            planes_changed += 1
        if definition.offset.expression.replace(' ', '') == 'caster_width-1.8mm':
            final_planes += 1
    design.computeAll()
    if final_diameters != 4 or final_planes != 4:
        raise RuntimeError(f'Caster113 repair incomplete:7mm diameters={final_diameters},1.8mm depth planes={final_planes}')
    return {'component':comp.name,'diameters_changed':diameters_changed,'planes_changed':planes_changed,
            'final_counterseat_diameter_mm':7.0,'final_counterseat_depth_mm':1.8,
            'remaining_flange_below_counterseat_mm':2.2,
            'release_status':'Geometry corrected; mesh,slicer and purchased-head fit checks still required'}


def create_casters(design, work, b, wheel_parts, variant='A'):
    """Create one A or two B caster modules; return printed spacer component161."""
    variant = variant.upper()
    if variant not in ('A','B'):
        raise ValueError('Caster variant must be A or B')
    root = design.rootComponent
    work = Path(work)
    parameters = {
        'caster_pivot_x':'140 mm',
        'caster_trail':'29 mm',
        'caster_axle_z':'37.5 mm',
        'caster_b_offset':'110 mm',
        'caster_mount_z':'100 mm',
    }
    for name, expression in parameters.items():
        if not design.userParameters.itemByName(name):
            design.userParameters.add(name,b.value(expression),'mm','Caster interface; verify donor fork and full swivel sweep')
    centers = ['0 mm'] if variant=='A' else ['-caster_b_offset','caster_b_offset']
    created = []

    def new(name,kind='purchased_simplified',notes='Nominal envelope only; verify purchased interface'):
        comp = b.add_component(root,name).component
        _tag(comp,kind,notes)
        created.append(comp)
        return comp

    def axial(comp, x, y, z='caster_axle_z', reuse=False):
        return b.place_part(root,comp,x,f'-({z})',y,axis='Y',reuse=reuse)

    spacer = b.plate(root,'161','Caster mounting spacer ABS','80 mm','80 mm','18 mm',
                     [(x,y,4.15) for x in (16,64) for y in (16,64)],(30,6))
    _tag(spacer,'printed_ABS','80x80x18mm; four8.3mm clearances on48mm square; steel compression tubes carry bolt preload')
    created.append(spacer)
    for i,cy in enumerate(centers):
        b.place_part(root,spacer,'caster_pivot_x-40 mm',f'({cy})-40 mm','caster_mount_z',reuse=i>0)

    # Plate slots span the two manufacturer bolt patterns,38 and48mm square.
    plate = new('B901 BlickleLPA-VPA75G mounting plate - provisional thickness',
                notes='Manufacturer60x60mm plate; 38/48mm square mounting pattern;6.2mm slot width. Thickness2.5mm assumed; actual measurement required.')
    feature=b.box(plate,'-30 mm','-30 mm','0 mm','60 mm','60 mm','2.5 mm','Donor mounting plate envelope')
    body=feature.bodies.item(0)
    sketch=b.sketch_at(plate)
    for sx in (-1,1):
        for sy in (-1,1):
            a=(19*sx,19*sy); c=(24*sx,24*sy)
            b.circle(sketch,'3.1 mm',f'{a[0]} mm',f'{a[1]} mm')
            b.circle(sketch,'3.1 mm',f'{c[0]} mm',f'{c[1]} mm')
            nx,ny=-sy*3.1/math.sqrt(2),sx*3.1/math.sqrt(2)
            _polygon(b,sketch,[(a[0]+nx,a[1]+ny),(c[0]+nx,c[1]+ny),(c[0]-nx,c[1]-ny),(a[0]-nx,a[1]-ny)])
    b.extrude(plate,sketch,'2.5 mm',b.CUT,body,'Four diagonal slots for38/48mm mounting pattern')
    for i,cy in enumerate(centers):
        b.place_part(root,plate,'caster_pivot_x',cy,'caster_mount_z-2.5 mm',reuse=i>0)

    swivel = new('B902 Blickle swivel head envelope - provisional',
                 notes='20mm radial envelope,10mm height is provisional. Manufacturer total caster height100mm and trail29mm are verified. Swivel internals omitted.')
    b.annulus(swivel,'20 mm','7 mm','0 mm','10 mm',name='Swivel bearing and kingpin envelope')
    for i,cy in enumerate(centers):
        b.place_part(root,swivel,'caster_pivot_x',cy,'caster_mount_z-12.5 mm',reuse=i>0)

    fork = new('B903 Blickle donor fork arms - PROVISIONAL measured interface required',
               notes='29.5mm nominal internal axle stack,2mm arm thickness and polygonal shape are provisional. Actual donor axle/fork dimensions must replace this envelope before release.')
    arm_outline=[(-8,8),(8,8),(39,-44),(39,-50),(18,-50),(-8,-5)]
    arm_bodies=[]
    for zz in ('-16.75 mm','14.75 mm'):
        sketch=b.sketch_at(fork,zz);_polygon(b,sketch,arm_outline)
        feature=b.extrude(fork,sketch,'2 mm',name='Provisional pressed-steel fork arm')
        arm_bodies.append(feature.bodies.item(0))
    for index,(zz,arm) in enumerate(zip(('-16.75 mm','14.75 mm'),arm_bodies)):
        sketch=b.sketch_at(fork,zz);b.circle(sketch,'4.1 mm')
        b.extrude(fork,sketch,'2 mm',b.CUT,arm,'Provisional8mm axle clearance')
    b.box(fork,'18 mm','-50 mm','-16.75 mm','21 mm','2 mm','33.5 mm','Fork crown envelope',b.JOIN)
    for i,cy in enumerate(centers):
        axial(fork,'caster_pivot_x-caster_trail',cy,reuse=i>0)

    wheels={str(comp.name)[:3]:comp for comp in wheel_parts}
    required=('111','112','113')
    if not all(pid in wheels for pid in required):
        raise ValueError('wheel_parts must contain111 core,112 tire and113 flange')
    for pid in required:
        comp=wheels[pid];created.append(comp)
        for i,cy in enumerate(centers):
            axial(comp,'caster_pivot_x-caster_trail',f'({cy})-14.25 mm',reuse=i>0)

    retaining_screw=new('B915 ISO10642M3x25 countersunk retaining screw envelope',
                        notes='Head maximum6.72mm diameter x1.86mm axial height; fits corrected1137.0mm counterseat. Length25mm includes head. Threads/socket omitted.')
    b.annulus(retaining_screw,'1.5 mm','0 mm','0 mm','23.14 mm',name='M3x25 retaining screw shaft')
    low=b.sketch_at(retaining_screw,'23.14 mm');b.circle(low,'1.5 mm')
    high=b.sketch_at(retaining_screw,'25 mm');b.circle(high,'3.36 mm')
    loft=retaining_screw.features.loftFeatures.createInput(b.JOIN)
    loft.loftSections.add(low.profiles.item(0));loft.loftSections.add(high.profiles.item(0))
    retaining_screw.features.loftFeatures.add(loft).name='90degree ISO10642 head envelope'
    low.isVisible=False;high.isVisible=False
    square_nut=new('B916 DIN562M3 square nut5.5x5.5x2 envelope',
                   notes='Fits5.8mm square rear pocket. Nut atlocalwheelZ4..6; screw tip3.5 provides0.5mm internal projection. Threads omitted.')
    feature=b.box(square_nut,'-2.75 mm','-2.75 mm','0 mm','5.5 mm','5.5 mm','2 mm','DIN562 square nut envelope')
    sketch=b.sketch_at(square_nut);b.circle(sketch,'1.5 mm')
    b.extrude(square_nut,sketch,'2 mm',b.CUT,feature.bodies.item(0),'M3 nominal threaded bore envelope')
    count=0
    for cy in centers:
        for dx,local_y in [(19,0),(0,19),(-19,0),(0,-19)]:
            x=f'caster_pivot_x-caster_trail+({dx} mm)'
            z=f'caster_axle_z-({local_y} mm)'
            axial(retaining_screw,x,f'({cy})-10.75 mm',z,reuse=count>0)
            axial(square_nut,x,f'({cy})-10.25 mm',z,reuse=count>0)
            count+=1

    bearing=new('B904 SKF608 sealed bearing envelope8x22x7',notes='Actual nominal bearing dimensions8x22x7mm; ring and seal detail simplified. Printed fit/retention requires coupons.')
    b.annulus(bearing,'11 mm','4 mm','0 mm','7 mm',name='608 sealed bearing envelope')
    inner=new('B905 MACHINED caster inner-race spacer12OD8.2IDx12.5', 'machined_not_printed',
              'Face square and parallel; match outer spacer length and actual bearing free play. Nominal12.5mm length is not a tolerance release.')
    b.annulus(inner,'6 mm','4.1 mm','0 mm','12.5 mm',name='Inner-race spacer')
    outer=new('B906 MACHINED caster outer-race spacer22OD18IDx12.5','machined_not_printed',
              'Match inner spacer length; contact outer race faces without rubbing seals; actual fit and bearing preload unverified.')
    b.annulus(outer,'11 mm','9 mm','0 mm','12.5 mm',name='Outer-race spacer')
    side=new('B907 caster inner-race side spacer12OD8.2IDx1.5','machined_not_printed',
             'Extends through20mm retaining lip; two1.5mm spacers give nominal29.5mm clamped axle stack.')
    b.annulus(side,'6 mm','4.1 mm','0 mm','1.5 mm',name='Inner-race fork clearance spacer')
    for i,cy in enumerate(centers):
        for j,offset in enumerate((-13.25,6.25)):
            axial(bearing,'caster_pivot_x-caster_trail',f'({cy})+({offset} mm)',reuse=i>0 or j>0)
        axial(inner,'caster_pivot_x-caster_trail',f'({cy})-6.25 mm',reuse=i>0)
        axial(outer,'caster_pivot_x-caster_trail',f'({cy})-6.25 mm',reuse=i>0)
        for j,offset in enumerate((-14.75,13.25)):
            axial(side,'caster_pivot_x-caster_trail',f'({cy})+({offset} mm)',reuse=i>0 or j>0)

    axle=new('B908 retained donor axle and head - PROVISIONAL smooth8mm grip',
              notes='Modeled8mm axle45mm long plus13mm head envelope. Actual donor bolt shoulder/grip/thread must be measured; no generic partially threadedM8 substitution assumed.')
    b.annulus(axle,'4 mm','0 mm','0 mm','45 mm',name='Donor axle shank and thread envelope')
    b.annulus(axle,'6.5 mm','0 mm','-5.3 mm','5.3 mm',b.JOIN,name='Axle head envelope')
    axle_nut=new('B909 axle locknut envelope - donor size provisional',
                  notes='15.1mm corner envelope diameter for13mm flats and8mm axial thickness; verify actual donor retention and full swivel clearance.')
    b.annulus(axle_nut,'7.55 mm','4 mm','0 mm','8 mm',name='Axle locknut corner envelope')
    axle_washer=new('B910 axle washer envelope16OD8.2IDx1',notes='Washers outside fork; dimensions provisional to supplied donor axle.')
    b.annulus(axle_washer,'8 mm','4.1 mm','0 mm','1 mm',name='Axle washer')
    for i,cy in enumerate(centers):
        axial(axle,'caster_pivot_x-caster_trail',f'({cy})-17.75 mm',reuse=i>0)
        axial(axle_nut,'caster_pivot_x-caster_trail',f'({cy})+17.75 mm',reuse=i>0)
        for j,offset in enumerate((-17.75,16.75)):
            axial(axle_washer,'caster_pivot_x-caster_trail',f'({cy})+({offset} mm)',reuse=i>0 or j>0)

    sleeve=new('B911 steel compression tube8OD6.2IDx18','fabricated_metal_tube',
                'Four sleeves per caster spacer; length18mm must match actual spacer stack. Metal sleeve carries M6 bolt preload; face ends square.')
    b.annulus(sleeve,'4 mm','3.1 mm','0 mm','18 mm',name='M6 compression sleeve')
    fastener=new('B912 M6x35 mounting screw envelope',notes='M6x35 beneath head,12mm head envelope. Washers and locknut below plate. Grip/locking engagement to verify.')
    b.annulus(fastener,'3 mm','0 mm','0 mm','35 mm',name='M6 mounting screw shank')
    b.annulus(fastener,'6 mm','0 mm','35 mm','4 mm',b.JOIN,name='M6 head envelope')
    nut=new('B913 M6 locknut envelope10mm flats x6','purchased_simplified','Hex flats omitted;11.55mm corner envelope diameter for10mm flats and6mm height.')
    b.annulus(nut,'5.775 mm','3 mm','0 mm','6 mm',name='M6 locknut corner envelope')
    washer=new('B914 M6 washer12OD6.4IDx1',notes='Metal washers above baseplate and below donor mounting plate.')
    b.annulus(washer,'6 mm','3.2 mm','0 mm','1 mm',name='M6 mounting washer')
    count=0
    for cy in centers:
        for dx in (-24,24):
            for dy in (-24,24):
                x=f'caster_pivot_x+({dx} mm)';y=f'({cy})+({dy} mm)'
                b.place_part(root,sleeve,x,y,'caster_mount_z',reuse=count>0)
                # Under-head plane122=3mm baseplate+1mm washer above spacer.
                b.place_part(root,fastener,x,y,'caster_mount_z-13 mm',reuse=count>0)
                b.place_part(root,nut,x,y,'caster_mount_z-9.5 mm',reuse=count>0)
                for j,z in enumerate(('caster_mount_z-3.5 mm','caster_mount_z+21 mm')):
                    b.place_part(root,washer,x,y,z,reuse=count>0 or j>0)
                count+=1

    design.computeAll()
    manifest=[]
    for comp in created:
        for occurrence in root.occurrences:
            if occurrence.component != comp:
                continue
            bounds=occurrence.boundingBox
            center_y=b.evaluate(design,centers[0])
            if variant=='B':
                center_y=min([b.evaluate(design,c) for c in centers],key=lambda yy:abs((bounds.minPoint.y+bounds.maxPoint.y)*5-yy))
            pivot_x=b.evaluate(design,'caster_pivot_x')
            radius=max(math.hypot(x-pivot_x,y-center_y)
                       for x in (bounds.minPoint.x*10,bounds.maxPoint.x*10)
                       for y in (bounds.minPoint.y*10,bounds.maxPoint.y*10))
            kind=comp.attributes.itemByName('UGV','manufacturing_kind')
            manifest.append({'name':comp.name,'occurrence':occurrence.name,
                             'kind':kind.value if kind else 'printed_wheel',
                             'bounds_mm':[[bounds.minPoint.x*10,bounds.minPoint.y*10,bounds.minPoint.z*10],
                                          [bounds.maxPoint.x*10,bounds.maxPoint.y*10,bounds.maxPoint.z*10]],
                             'conservative_xy_box_corner_sweep_radius_mm':radius,
                             'swivels_with_fork':comp.name.startswith(('B903','B904','B905','B906','B907','B908','B909','B910','B915','B916','111','112','113'))})
    output=work/f'verification/caster_{variant}_hardware_manifest.json'
    output.parent.mkdir(parents=True,exist_ok=True)
    output.write_text(json.dumps({'variant':variant,'status':'Native nominal/provisional geometry; actual fork and axle measurements required',
                                  'radius_method':'XY bounding-box corner distance about each caster pivot; conservative for shown orientation, then used as full rotational sweep bound',
                                  'components':manifest},indent=2)+'\n')
    refresh_caster_manifest(design,work,b,variant)
    return spacer


def refresh_caster_manifest(design,work,b,variant='A'):
    """Read exact root-context B-Rep boxes; cached/display bounds can be zero."""
    centers=[0.0] if variant.upper()=='A' else [-b.evaluate(design,'caster_b_offset'),b.evaluate(design,'caster_b_offset')]
    pivot_x=b.evaluate(design,'caster_pivot_x')
    rows=[]
    for occurrence in design.rootComponent.allOccurrences:
        comp=occurrence.component
        if not comp.name.startswith(('161 ','111 ','112 ','113 ','B90','B91')):
            continue
        box=occurrence.preciseBoundingBox
        bounds=[[box.minPoint.x*10,box.minPoint.y*10,box.minPoint.z*10],
                [box.maxPoint.x*10,box.maxPoint.y*10,box.maxPoint.z*10]]
        cy=min(centers,key=lambda y:abs((bounds[0][1]+bounds[1][1])/2-y))
        radius=max(math.hypot(x-pivot_x,y-cy) for x in (bounds[0][0],bounds[1][0]) for y in (bounds[0][1],bounds[1][1]))
        kind=comp.attributes.itemByName('UGV','manufacturing_kind')
        rows.append({'name':comp.name,'occurrence':occurrence.fullPathName,
                     'kind':kind.value if kind else 'printed_wheel','bounds_mm':bounds,
                     'transform_cm':occurrence.transform2.asArray(),
                     'nonzero_bounds':any(abs(bounds[1][i]-bounds[0][i])>1e-5 for i in range(3)),
                     'pivot_mm':[pivot_x,cy],
                     'conservative_xy_box_corner_sweep_radius_mm':radius,
                     'swivels_with_fork':comp.name.startswith(('B903','B904','B905','B906','B907','B908','B909','B910','B915','B916','111','112','113'))})
    result={'variant':variant,'status':'Exact native B-Rep bounds of nominal/provisional model; physical fork and axle measurements required',
            'all_boxes_nonzero':bool(rows) and all(r['nonzero_bounds'] for r in rows),
            'radius_method':'XY box-corner distance about actual pivot; conservative rotational sweep bound',
            'maximum_fork_sweep_radius_mm':max((r['conservative_xy_box_corner_sweep_radius_mm'] for r in rows if r['swivels_with_fork']),default=None),
            'components':rows}
    output=Path(work)/f'verification/caster_{variant}_hardware_manifest.json'
    output.parent.mkdir(parents=True,exist_ok=True)
    output.write_text(json.dumps(result,indent=2)+'\n')
    return result
