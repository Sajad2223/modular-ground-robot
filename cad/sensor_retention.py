"""Native resistor, guard and sensor retainers for the fresh UGV only.

Root owns Fusion execution/export. Published resistor interfaces are distinct
from adjustable sensor restraints; no unverified PCB hole pattern is invented.
"""
from __future__ import annotations
import json
from pathlib import Path
import adsk.core as C
import adsk.fusion as F


TE_DRAWING = 'https://www.te.com/commerce/DocumentDelivery/DDEController?Action=srchrtrv&DocFormat=pdf&DocLang=English&DocNm=1625999&DocType=Customer+Drawing&PartCntxt=4-1625999-8'


def finish_sensor_retention(design, work, b):
    """Close modeled mounting paths; actual thermal/contact interfaces remain gates."""
    root = design.rootComponent
    group = next(c for c in design.allComponents if c.name.startswith('Electrical hardware -'))
    output = Path(work)/'verification/sensor_retention.json'
    if root.attributes.itemByName('UGV', 'sensor_retention_complete'):
        return json.loads(output.read_text())
    if any(c.name.startswith('B1000 ') for c in design.allComponents):
        raise RuntimeError('Sensor retention was partially constructed. Inspect before recovery; do not duplicate hardware.')

    def comp(prefix):
        return next(c for c in design.allComponents if c.name.startswith(prefix+' '))

    def purchased(pid, title, note):
        c = b.add_component(group, pid+' '+title).component
        c.attributes.add('UGV','manufacturing_kind','purchased_nominal_envelope')
        c.attributes.add('UGV','interface_evidence',note)
        return c

    def holes(c, points, radius, z, depth, title):
        sk=b.sketch_at(c,f'{z} mm')
        for x,y in points:
            b.circle(sk,f'{radius} mm',f'{x} mm',f'{y} mm')
        return b.extrude(c,sk,f'{depth} mm',b.CUT,c.bRepBodies.item(0),title)

    def bolt(pid, diameter, length, head_radius, head_height, washer_radius, washer_thickness):
        c=purchased(pid,f'M{diameter}x{length} screw and upper washer',
                    'Nominal purchased fastener envelope; verify delivered head, washer and engagement before assembly.')
        body=b.annulus(c,f'{diameter/2} mm','0 mm','0 mm',f'{length} mm',name='Nominal thread envelope').bodies.item(0)
        b.annulus(c,f'{head_radius} mm','0 mm',f'{-head_height} mm',f'{head_height} mm',b.JOIN,body,name='Socket head envelope')
        if washer_radius>0:
            b.annulus(c,f'{washer_radius} mm',f'{diameter/2+0.2} mm','0 mm',f'{washer_thickness} mm',name='Upper plain washer')
        return c

    def nut_set(pid, diameter, height, radius, washer_radius, washer_thickness):
        c=purchased(pid,f'M{diameter} nylock and underside washer',
                    'Unthreaded clearance proxy: washer upper face is the placement datum. Nut height is a procurement envelope.')
        b.annulus(c,f'{radius} mm',f'{diameter/2} mm',f'{-height-washer_thickness} mm',f'{height} mm',name='Nylock nut envelope')
        b.annulus(c,f'{washer_radius} mm',f'{diameter/2+0.2} mm',f'{-washer_thickness} mm',f'{washer_thickness} mm',name='Underside washer')
        return c

    # TE drawing 1625999 AH2: 35x37 pattern, four diameter4.4 holes;
    # 65.5 body length,87.5 including terminals,47.5 width,26 height.
    # Flange clearance R>=5 permits a9mm washer. Housing fins/lugs simplified.
    resistor_points=[(26.25,5.25),(61.25,5.25),(26.25,42.25),(61.25,42.25)]
    for pid in ('B957','B958'):
        c=comp(pid)
        old=next(f for f in c.features.extrudeFeatures if f.operation==b.NEW)
        old.deleteMe()
        body=b.box(c,'11 mm','0 mm','0 mm','65.5 mm','47.5 mm','3.5 mm','TE maximum mounting flange').bodies.item(0)
        b.box(c,'11 mm','10.25 mm','3.5 mm','65.5 mm','27 mm','22.5 mm','Conservative central housing envelope',b.JOIN,body)
        for x in (0,76.5):
            b.box(c,f'{x} mm','21.25 mm','11 mm','11 mm','5 mm','1 mm','Solder lug envelope',b.JOIN,body)
        holes(c,resistor_points,2.2,0,3.5,'TE four mounting holes on verified35x37 pattern')
        c.attributes.add('UGV','interface_evidence','TE1625999AH2 drawing accessed2026-10-01. Four4.4mm holes on35x37mm,3.5mm maximum flange. Simplified fins/lugs; actual mounting flange thickness, terminal routing and thermal contact must be inspected. '+TE_DRAWING)
    plate=comp('706')
    plate_points=[(x+4,y+4) for x,y in resistor_points]
    holes(plate,plate_points,2.25,0,3,'TE resistor mounting clearance holes')
    for origin in group.jointOrigins:
        if origin.name.startswith('706 '):origin.offsetZ.expression='147 mm'
        elif origin.name.startswith('707 '):origin.offsetZ.expression='202 mm'
        elif origin.name.startswith(('B957 ','B958 ')):origin.offsetZ.expression='150 mm'
    resistor_screw=bolt('B1000',4,16,3.5,4,4.5,.8)
    resistor_nut=nut_set('B1001',4,4,4.05,4.5,.8)
    n=0
    for y0 in (-145,-85):
        for x,y in resistor_points:
            b.place_part(group,resistor_screw,f'{-196+x} mm',f'{y0+y} mm','154.3 mm',flip=True,reuse=n>0)
            b.place_part(group,resistor_nut,f'{-196+x} mm',f'{y0+y} mm','147 mm',reuse=n>0)
            n+=1
    plate.attributes.add('UGV','interface_status','Two TE HSC100 resistors use verified35x37 four-hole patterns.100x57x3 plate is a thermally unqualified mounting plate, not the manufacturer standard100W heatsink. Apply compatible thin thermal compound; bench-test maximum duty and guard temperature.')

    # Local bottom tabs stay outside the maximum resistor flange. They use the
    # existing heatplate/post anchors, so removing the guard exposes all screws.
    guard=comp('707');body=guard.bRepBodies.item(0)
    for x,width in ((4,10),(81.5,11)):
        for y in (0,47):
            b.box(guard,f'{x} mm',f'{y} mm','-52 mm',f'{width} mm','10 mm','1 mm','Folded bottom fastening tab',b.JOIN,body)
    holes(guard,[(x,y) for x in (10,85) for y in (5,52)],1.7,-52,1,'Guard four tab clearance holes')
    guard.attributes.add('UGV','interface_status','Fabricate1mm5052-H32 aluminum guard with four folded/welded tabs,deburr edges. Tab areasX4..14/81.5..92.5,Y0..10/47..57,localZ-52..-51. Rerender STEP; sheet-metal bend allowance and tab corner relief require supplier detail. Thermal touch safety is unverified.')
    guard_screw=bolt('B1002',3,40,2.75,3,3.5,.5)
    guard_nut=nut_set('B1003',3,4,3.2,3.5,.5)
    heat_points=[(x,y) for y in (-144,-97,-84,-37) for x in (-190,-115)]
    lift=purchased('B1017','M3metal10mm heatplate lift spacers','Eight10mmspacers stack above existing7x16mmspacers andone16mm710bar support. This raises both hot assemblies10mm and leaves1.3mm minimum nominalM4thread-tip clearance overbar137.')
    b.annulus(lift,'3 mm','1.7 mm','0 mm','10 mm',name='10mmheatplate compression spacer')
    for i,(x,y) in enumerate(heat_points):
        b.place_part(group,lift,f'{x} mm',f'{y} mm','137 mm',reuse=i>0)
    n=0;m=0
    for x,y in heat_points:
        b.place_part(group,guard_screw,f'{x} mm',f'{y} mm','151.5 mm',flip=True,reuse=n>0);n+=1
        if x==-115:
            b.place_part(group,guard_nut,f'{x} mm',f'{y} mm','118 mm',reuse=m>0);m+=1
    # The four rear anchors enter the purchased 2020 slot, whose proprietary
    # nut outline is deliberately not fabricated from an invented dimension.
    slotnut=purchased('B1004','Matched2020 M3 heatplate Tnut thread proxy',
                      'Four matchedTNUTZ6mm-slotM3 nuts already budgeted. Outer nut geometry and thread location must be measured; displayed annulus is only a nominal thread-interface zone, not engagement proof.')
    b.annulus(slotnut,'2 mm','1.25 mm','-6 mm','3 mm',name='Provisional slot-nut thread interface')
    for i,y in enumerate((-144,-97,-84,-37)):
        b.place_part(group,slotnut,'-190 mm',f'{y} mm','118 mm',reuse=i>0)

    def loop(pid, title, length, width, height, note):
        """Rectangular purchased tie envelope in XZ; width lies along Y."""
        c=purchased(pid,title,note)
        body=b.box(c,'0 mm','0 mm','0 mm',f'{length} mm',f'{width} mm','.8 mm','Tie lower run').bodies.item(0)
        b.box(c,'0 mm','0 mm','.8 mm','.8 mm',f'{width} mm',f'{height-.8} mm','Tie first side',b.JOIN,body)
        b.box(c,f'{length-.8} mm','0 mm','.8 mm','.8 mm',f'{width} mm',f'{height-.8} mm','Tie second side',b.JOIN,body)
        b.box(c,'0 mm','0 mm',f'{height} mm',f'{length} mm',f'{width} mm','.8 mm','Tie upper run',b.JOIN,body)
        # Locking-head clearance envelope, intentionally outside the PCB.
        b.box(c,f'{length} mm','0 mm',f'{height-4} mm','4 mm',f'{width+1.5} mm','4.8 mm','Tie ratchet head allowance',b.JOIN,body)
        return c

    receiver=comp('155')
    receiver_tie=loop('B1005','200x2.5mm nylon receiver tie',51.8,2.5,22.8,
                      'Two200x2.5mm ties pass through existing3mm-wide155slots; move along slots to avoid measured board components/connectors.1mm insulating strips beneath upper tie runs. No fake PCB holes.')
    for i,y in enumerate((145,156)):
        b.place_part(group,receiver_tie,'-71.6 mm',f'{y} mm','140.2 mm',reuse=i>0)
    pad=purchased('B1008','Receiver insulating tie contact strips',
                  'Two43.2x2.5x1mm EPDM/silicone strips, cut from insulating sheet. Position only on safe structural/contact zones after PCB inspection; do not compress components or bow PCB.')
    b.box(pad,'0 mm','0 mm','0 mm','43.2 mm','2.5 mm','1 mm','Insulating contact strip')
    for i,y in enumerate((145,156)):
        b.place_part(group,pad,'-66.6 mm',f'{y} mm','162 mm',reuse=i>0)

    shelf=comp('152')
    for y in (45,68):
        for x in (0,68.8):
            b.cut_rect(shelf,shelf.bRepBodies.item(0),f'{x} mm',f'{y} mm','0 mm','1.2 mm','3 mm','4 mm','Side notch locating adjustable UWB tie')
    uwb_tie=loop('B1006','200x2.5mm nylon UWB tie',70,2.5,20.8,
                'Two adjustable200x2.5mm ties wrap shelf through four1.2mm edge notches, clearing the provisional65mm board outline. Move contact zones away from USB/header/antenna after measuring actual board. No board mounting holes assumed.')
    for i,y in enumerate((30.25,53.25)):
        b.place_part(group,uwb_tie,'sensor_mast_x+35 mm',f'{y+2.5} mm','339.2 mm',angle='180 deg',reuse=i>0)
    uwbpad=purchased('B1009','UWB insulating tie contact strips',
                     'Two65x2.5x1mm insulating strips. Provisional outline; trim/contact only measured safe PCB zones. Keep RF antenna clear and verify link performance.')
    b.box(uwbpad,'0 mm','0 mm','0 mm','65 mm','2.5 mm','1 mm','Insulating contact strip')
    for i,y in enumerate((30.25,53.25)):
        b.place_part(group,uwbpad,'sensor_mast_x-32.5 mm',f'{y} mm','359 mm',reuse=i>0)

    cap=comp('154')
    # Longitudinal antenna straps run along Y. Slots lie outside108x76 casing.
    for x in (29,82):
        for y in (1,81.5):
            b.cut_rect(cap,cap.bRepBodies.item(0),f'{x} mm',f'{y} mm','0 mm','5.5 mm','1.5 mm','4 mm','Antenna nylon strap passage')
    antenna_tie=loop('B1007','300x4.8mm UV stabilized nylon antenna tie',81.3,4.8,40.8,
                     'Two300x4.8mm UV-stabilizedPA66 ties around108x76x27 magnetic antenna and154plate. No reliance on magnet adhesion to ABS or coax. Radiused actual tie bends/ratchet geometry simplified; inspect cable exit and RF performance.')
    for i,x in enumerate((-203.8,-150.8)):
        # Rotate XZ loop90deg aboutZ: Xlength becomes +Y; local Ywidth becomes -X.
        b.place_part(group,antenna_tie,f'{x} mm','-40.6 mm','415.2 mm',angle='90 deg',reuse=i>0)
    cap.attributes.add('UGV','antenna_retention','Two300x4.8mmUV nylon ties through four5.5x1.5mm slots. Antenna cable outlet and strap contact zones remain measurements; rerender/reslice154.')

    # Verified face-mount collars replace the two unfastened plain collars.
    # Their axial M6 pattern bolts each shelf down. Full47.4mm circular clearance
    # envelopes conservatively include unspecified clamp-screw azimuth.
    old_collar=comp('B963')
    for feature in reversed(list(old_collar.features.extrudeFeatures)):
        feature.deleteMe()
    body=b.annulus(old_collar,'23.7 mm','10 mm','0 mm','15 mm',name='Ruland47.4mm maximum radial clearance envelope').bodies.item(0)
    holes(old_collar,[(-15.255,0),(15.255,0)],2.5,0,15,'Ruland axialM6 nominal minor-diameter interfaces')
    old_collar.attributes.add('UGV','interface_evidence','RulandFHT-MCL-20-AN:20bore,40bodyOD,15width,47.4maximumclearancediameter,twoM6axialholes30.51apart. CAD usesfull47.4radialclearanceenvelope;notexactcasting/screws. Sourcehttps://www.ruland.com/shaft-collars/mountable-shaft-collar/shaft-collars-with-face-holes/shaft-collars-with-threaded-face-holes.html?p=5 andRulandPDFhttps://docs.rs-online.com/0edf/A700000014020736.pdf accessed2026-10-01. Threaddepthphysicalgate.')
    old_collar.name='B963 RulandFHT-MCL-20-AN face-mount collar clearance envelope'
    origins=[o for o in group.jointOrigins if o.name.startswith('B963 ')]
    if len(origins)!=2:raise RuntimeError('Expected two collar placement origins')
    for origin in origins:
        oldz=origin.offsetZ.value*10
        origin.offsetZ.expression='325 mm' if oldz<380 else '401 mm'
    for c,cx,cy in ((shelf,35,15),(cap,58,42)):
        holes(c,[(cx-15.255,cy),(cx+15.255,cy)],3.3,0,4,'M6face-collar shelf attachment')
    collarbolts=bolt('B1011',6,10,5,6,0,0)
    n=0
    for z in (344,420):
        for dx in (-15.255,15.255):
            b.place_part(group,collarbolts,f'sensor_mast_x+({dx} mm)','0 mm',f'{z} mm',flip=True,reuse=n>0);n+=1
    # Raised contact pads leave3mm over the tallest nominalM6head. Pads are
    # part154 and must be checked against actual antenna underside/magnet shape.
    for x in (18,90):
        for y in (10,62):
            b.box(cap,f'{x} mm',f'{y} mm','4 mm','8 mm','12 mm','9 mm','Raised antenna contact pad above collar fasteners',b.JOIN,cap.bRepBodies.item(0))
    for origin in group.jointOrigins:
        if origin.name.startswith('B962 '):origin.offsetZ.expression='429 mm'
    # A solid accurately finished shaft permits clamping without crushing the
    # earlier1mm-wall tube. Route sensor cables externally with service loops.
    mastshaft=comp('B960')
    for feature in reversed(list(mastshaft.features.extrudeFeatures)):
        feature.deleteMe()
    b.annulus(mastshaft,'10 mm','0 mm','0 mm','166 mm',name='Outsource20h6solid6061mast166long')
    mastshaft.name='B960 FABRICATE solid6061mast20h6x166 with3.4crosshole'
    mastshaft.attributes.add('UGV','interface_evidence','Outsource6061solidroundbar166mm,finishedOD19.987..20.000mm forRulandpublishedshafttolerance. Crossdrill3.4mm at10mmfromlowerend alongY,deburr. Replacesunqualified20x1tube; routecablesexternally. Priceunquoted.')
    base=comp('151')
    def crosshole(c,x,z):
        sketch=c.sketches.add(c.xZConstructionPlane)
        p=sketch.modelToSketchSpace(b.point(x,0,z))
        b.circle(sketch,'1.7 mm',f'{p.x*10} mm',f'{p.y*10} mm')
        inp=c.features.extrudeFeatures.createInput(sketch.profiles.item(0),b.CUT)
        inp.setSymmetricExtent(b.value('120 mm'),True);inp.participantBodies=[c.bRepBodies.item(0)]
        c.features.extrudeFeatures.add(inp).name='Positive mast retention crosspin bore';sketch.isVisible=False
    crosshole(mastshaft,0,10);crosshole(base,35,10)
    pin=bolt('B1012',3,40,2.75,3,3.5,.5)
    pinnuts=nut_set('B1013',3,4,3.2,3.5,.5)
    b.place_part(group,pin,'sensor_mast_x','-264 mm','-15.5 mm',axis='Y')
    b.place_part(group,pinnuts,'sensor_mast_x','-264 mm','15 mm',axis='Y',flip=True)
    housing=purchased('B1014','Hose clamp screw housing clearance allowance','Purchased20-32mmclamp exacthousing/driveraccessmeasurementgate.9x10x10mmreservedspace; positiveM3mastpinprovidesanti-lift/rotationifABSrelaxes.')
    b.box(housing,'0 mm','0 mm','0 mm','9 mm','10 mm','10 mm','Provisional worm housing clearance')
    b.place_part(group,housing,'sensor_mast_x+15 mm','-5 mm','268 mm')
    basebolts=bolt('B1015',4,25,3.5,4,4.5,.8)
    basenuts=nut_set('B1016',4,5,4.05,4.5,.8)
    for i,(dx,y) in enumerate((d,y) for d in (5,27) for y in (-22,22)):
        b.place_part(group,basebolts,f'sensor_mast_x+({dx} mm)',f'{y} mm','260.8 mm',flip=True,reuse=i>0)
        b.place_part(group,basenuts,f'sensor_mast_x+({dx} mm)',f'{y} mm','247 mm',reuse=i>0)

    # Measured shim contact closes the nominal2mm vertical gap. RTV merely
    # retains the loose pad during assembly and is not credited structurally.
    shim=purchased('B1010','Fitted aluminum channel roof shim nominal2mm',
                   'Four12x48mm shims cut from aluminum sheet/laminated stock. Nominal2mm; measure assembled gap and obtain continuous contact on both2.5mm channel-wall edges and hangerroof without forcing alignment. Tiny removableRTV dabs retain during assembly only; adhesive carries no credited load.')
    b.box(shim,'0 mm','0 mm','0 mm','12 mm','48 mm','2 mm','Nominal fitted compression pad')
    i=0
    for x in (-168,-104):
        for y in (-180,132):
            b.place_part(group,shim,f'{x} mm',f'{y} mm','99 mm',reuse=i>0);i+=1
    comp('704').attributes.add('UGV','interface_evidence','Nominal2mm gap above purchasedchannel is filled by four fitted12x48mm aluminumB1010 compression pads. Measure actualgap and use fittedthickness; do not distortshaftalignment. M4crossbolts retainchannel; no adhesive capacity credited. Verify contact, jointslip andalignment during stagedloadtest.')
    design.computeAll()
    result={'date':'2026-10-01','status':'Native retention geometry added; independent interference, mesh/slicer and physical fit/thermal tests required',
            'printed_parts_changed':['151','152','154'],'fabricated_parts_changed':['706','707','B960','B1010'],
            'TE_primary_drawing':TE_DRAWING,'TE_dimensions_mm':{'hole_pattern':[35,37],'hole_diameter':4.4,'max_flange':3.5,'body_length':65.5,'overall_length':87.5,'overall_width':47.5,'overall_height':26},
            'TE_holes_global_mm':[[-196+x,y0+y] for y0 in (-145,-85) for x,y in resistor_points],
            'TE_mounting':'EightM4x16 socketheads,eight0.8mm upperwashers,eight0.8mm lowerwashers,eight4mm-envelopeM4nylocks. Nominal3.9mm protrusion below nut withmaximum3.5mmflange; shorten ifactualflange thinner andclearance requires.',
            'guard_and_heatplate_mounting':'EightM3x40socketheads+eight0.5mmupperwashers. FourX-115anchors havefour0.5mmundersidewashers+four4mmM3nylocks,2mmnominalprotrusion. FourX-190anchors usepreviouslybudgetedmatched2020M3Tnuts,6.5mmnominalrailpenetration,physicalslotdepthgate.',
            'heatplate_lift':'Eight10mmM3metalspacers atZ137..147 stackaboveexisting7x16mmsupportsandone710bar.706now147..150,TEcase150..176,707roof202..203. LowestM4tip138.3 clears137barby1.3mm; twoM4lowernutsnowabovebar. Guardtop203has25mmclearance to228gussetbottom.',
            'guard_material':'1mm5052-H32 aluminum; supplier to finalize bends/reliefs and deburr all exposed edges. Guard touch temperature and heatsink pulse duty unverified.',
            'PCB_retention':'Four200x2.5mmnylon ties,2receiver+2UWB; four1mminsulating contact strips. Boardconnector/antenna/contactzones require actualmeasurements; do not bowPCBs.',
            'antenna_retention':'Two300x4.8mmUVnylon ties through154. Magneticbase contributes no creditedattachment toABS. Cablestrainrelief separate fromcoaxconnector.',
            'shim_count':4,'shim_nominal_mm':[12,48,2],'shim_load_path':'Wheelbearing→channelcrown→fittedaluminumshim→704roof→M5hangerbolt→701floor→709/710bar→crossrails. M4crossboltsretainchannel; assemblyRTV hasno structuralcredit.',
            'assembly_order':['Fitshaft/channel/bearing andmotoralignment; measureeachroofgap, fitcompressionpads andthenretainingcrossbolts withoutdistortingchannel.',
                              'Boltresistors flatto706usingthincompatiblethermalcompound. Tighten evenly toTE/supplierinstructions; no unsupportedtorque invented.',
                              'Routeinsulatedresistorleads throughopenguardends andstrainrelief awayfromhotcase. Fit707tabswith8heatplatebolts; inspectnut/Tnutengagement frombelow.',
                              'Installreceiver/UWBcontactstrips andties onlyatinspected safecontactzones. KeepUSB,SMA,header andRFantennaaccessible. Cutandreplace tiesforservice.',
                              'Threadtwoantenna tiesbeforeplacingantenna; positionclearofcoaxexit andtighten byhandwithoutshell distortion.'],
            'mast_retention':'TwoRulandFHT-MCL-20-ANfacecollars,twoM6x10socketheadspershelfwithoutwashers,6mmnominalthreadengagement.154antennaisraised9mmtoZ429..456. Solid6061mast20h6x166replacestube;151basehaspositiveM3x40crosspinatZ264andfourM4x25bolts,twowashers+nylockeach.',
            'remaining_interfaces':['DeliveredRulandaxialfullthreaddepthmustexceed6mm; inspectshafttolerance/clampfit andsupplierinstallationtorque. Nominalmaximum47.4mmcollarclearanceenvelopesmodeled; supplierhardwareazimuthnotexactCAD.',
                                    'ActualPCBunderside/headerheight andtiecontact/antenna zones; nominalboundingboxes arenot finishedvendorCAD.',
                                    'HeatplatemountTnutdepth,guardfabricationbendrelief,allthermalandloadtests.']}
    refresh_fabricated_mass(design,work)
    output.write_text(json.dumps(result,indent=2)+'\n')
    root.attributes.add('UGV','sensor_retention_complete','true')
    return result


def refresh_fabricated_mass(design, work):
    """Refresh exact placed metal volumes after all fabrication edits."""
    rows=[]
    for occurrence in design.rootComponent.allOccurrences:
        component=occurrence.component;pid=component.name.split(' ',1)[0]
        if not ((pid.isdigit() and 700<=int(pid)<800) or pid in ('B960','B1010')):
            continue
        volume=sum(body.volume*1000 for body in component.bRepBodies if body.isSolid)
        rows.append({'id':pid,'component':component.name,'occurrence':occurrence.fullPathName,
                     'volume_mm3':volume,'mass_if_aluminum_2700kg_m3_kg':volume*2.7e-6,
                     'mass_if_steel_7850kg_m3_kg':None})
    result={'date':'2026-10-01','source':'Current native exact solid volumes after fabrication edits; one row per placed occurrence',
            'parts':rows,'aluminum_case_total_kg':sum(r['mass_if_aluminum_2700kg_m3_kg'] for r in rows),
            'limits':['707 now specifies1mm5052-H32 aluminum; shop bend reliefs and actual sheet thickness affect final mass.',
                      'B960 solid mast andB1010 nominal fitted shims are included. Do not also count the old hollow tube.',
                      'Purchased rail/collar envelopes are simplified and excluded; use vendor linear mass/part mass.',
                      'All printed parts, motors,battery,sensors,purchased shafts/bearings/couplings andfasteners are excluded.',
                      'Geometric estimate only; weigh the finished robot before setting operating limits.']}
    (Path(work)/'verification/fabricated_metal_mass.json').write_text(json.dumps(result,indent=2)+'\n')
    return result


def repair_collar_fastener_clearance(design, work, b):
    """Remove overlarge shelf washers from an already executed older helper."""
    c=next(c for c in design.allComponents if c.name.startswith('B1011 '))
    for feature in list(c.features.extrudeFeatures):
        if feature.name=='Upper plain washer':feature.deleteMe()
    shaft=next(f for f in c.features.extrudeFeatures if f.name=='Nominal thread envelope')
    F.DistanceExtentDefinition.cast(shaft.extentOne).distance.expression='10 mm'
    c.name='B1011 M6x10 sockethead shelf screw without washer'
    c.attributes.add('UGV','interface_evidence','FourM6x10socketheads,10mmmaximumheadOD,no12/11mmwashers(whichwouldintersect20mmmast).4mmABSgripgives6mmnominalcollarengagement. Head-to-mastnominalradialgap0.255mm; inspectdeliveredheadOD/clearance andABSseating/creep.6mmthreaddepthmustbeverified.')
    group=next(c for c in design.allComponents if c.name.startswith('Electrical hardware -'))
    origins=[o for o in group.jointOrigins if o.name.startswith('B1011 ')]
    if len(origins)!=4:raise RuntimeError(f'Expectedfourcollarboltorigins,found{len(origins)}')
    for origin in origins:
        origin.offsetZ.expression='420 mm' if origin.offsetZ.value*10>380 else '344 mm'
    design.computeAll()
    path=Path(work)/'verification/sensor_retention.json'
    if path.exists():
        report=json.loads(path.read_text())
        report['mast_retention']=report['mast_retention'].replace('twoM6x12+1.6mmwasherspershelf,6.4mmnominalthreadengagement','twoM6x10socketheadspershelfwithoutwashers,6mmnominalthreadengagement')
        report['remaining_interfaces']=[s.replace('6.4mm','6mm') for s in report['remaining_interfaces']]
        report['collar_fastener_clearance']='M6x10sockethead10mmOD,nooversizewashers;0.255mmnominalradialmastgap,6mmengagement,44.3mm²nominalheadbearingareaonABS. Inspectactualhead/shaftcontact andcreep.'
        path.write_text(json.dumps(report,indent=2)+'\n')
    return {'changed':'B1011fourM6x10washerlessshelfscrews','minimum_head_mast_nominal_gap_mm':.255,'nominal_thread_engagement_mm':6}
