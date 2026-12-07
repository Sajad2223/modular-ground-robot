"""New electrical mounting geometry. Call from Fusion; never reuse old projects.

Purchased components are explicitly simplified envelopes. Measured interfaces
are identified as gates, not invented vendor mounting patterns. All cuts name
their intended body. Dimensions are millimetres through build.py helpers.
"""
import adsk.fusion as F


def create_electrical_hardware(design, work, b):
    root = design.rootComponent
    group = b.add_component(root, 'Electrical hardware - protection, service and sensor mast').component
    printed = []
    parameters = {'sensor_mast_x': '-175 mm', 'sensor_mast_y': '0 mm',
                  'sensor_mast_top': '420 mm', 'sensor_mast_diameter': '20 mm',
                  'regen_tray_z': '173 mm'}
    for name, expression in parameters.items():
        if not design.userParameters.itemByName(name):
            design.userParameters.add(name, b.value(expression), 'mm', 'Electrical layout; physical validation required')

    def component(name, kind='purchased_simplified', note=''):
        comp = b.add_component(group, name).component
        comp.attributes.add('UGV', 'manufacturing', kind)
        if note:
            comp.attributes.add('UGV', 'interface_status', note)
        return comp

    def envelope(pid, name, size, xyz, note):
        comp = component(pid+' '+name, note=note)
        b.box(comp, '0 mm', '0 mm', '0 mm', *[f'{v} mm' for v in size], name)
        b.place_part(group, comp, *[f'{v} mm' for v in xyz])
        return comp

    def holes(comp, body, points, z, depth, radius=1.7, name='Mounting holes'):
        sk = b.sketch_at(comp, z)
        for x,y in points:
            b.circle(sk, f'{radius} mm', f'{x} mm', f'{y} mm')
        b.extrude(comp, sk, depth, b.CUT, body, name)

    # SD15 and Dold bodies already belong to build.create_electronics.
    envelope('B950', 'Klemsan Z1T-NDX upright timer', (67.5,18,90), (0,-142,128),
             'Vendor body dimensions; DIN latch and terminal wire bends require supplied part inspection.')
    converter = envelope('B951', 'Mean Well SD-50B-5 logic converter', (159,97,38), (10,55,128),
                         'Primary SD50 drawing: bottom M3 holes x24/102, y32 from lower edge; confirm view and screw intrusion on delivered unit.')
    holes(converter, converter.bRepBodies.item(0), [(24,32),(102,32)], '0 mm','3 mm',1.25,'Vendor bottom M3 interface pilot representation')
    supply_plate = b.plate(group,'708','FABRICATE logic converter carrier aluminum','169 mm','105 mm','2 mm',
                          [(29,36,1.7),(107,36,1.7),(5,5,2.2),(164,5,2.2),(5,100,2.2),(164,100,2.2)],(120,10))
    supply_plate.attributes.add('UGV','interface_status','2 mm metal carrier; four matching M4 floor holes and5 mm metal spacers. Do not use long screws into SD50 case.')
    b.place_part(group,supply_plate,'5 mm','51 mm','126 mm')

    # Contactors sit below the removable clamp tray. Their body envelopes do not
    # pretend to supply the missing feet/lug/coil-tab manufacturing detail.
    relay = envelope('B952','G9EJ-1-E-UVD DC24 main relay',(44,27,31),(86,-130,128),
                     'Observe DC power polarity. Mounting feet and terminals must be copied from delivered relay drawing; 24 V regulated coil only.')
    relay2 = envelope('B953','G9EJ-1-E-UVD DC24 precharge relay',(44,27,31),(86,-97,128),
                      'Same relay as main. Two separate power paths, both removed by E-stop. Foot pattern remains a measurement gate.')
    tray = b.plate(group,'144','Raised regeneration clamp tray ABS','82 mm','78 mm','4 mm',
                   [(6,6,1.7),(61,6,1.7),(6,72,1.7),(61,72,1.7),
                    (12,12,1.7),(72,12,1.7),(12,56,1.7),(72,56,1.7)],(24,62))
    printed.append(tray)
    b.place_part(group,tray,'78 mm','-140 mm','regen_tray_z')
    stand = component('B954 Purchased M3 metal spacer45 mm')
    b.annulus(stand,'3 mm','1.7 mm','0 mm','45 mm',name='45 mm compression spacer')
    tier_positions = [(84,-134),(139,-134),(84,-68),(139,-68)]
    for i,(x,y) in enumerate(tier_positions):
        b.place_part(group,stand,f'{x} mm',f'{y} mm','128 mm',reuse=i>0)
    small = component('B955 Purchased M3 nylon spacer6 mm')
    b.annulus(small,'3 mm','1.7 mm','0 mm','6 mm',name='Clamp PCB insulating spacer')
    for i,(x,y) in enumerate([(90,-128),(150,-128),(90,-84),(150,-84)]):
        b.place_part(group,small,f'{x} mm',f'{y} mm','regen_tray_z+4 mm',reuse=i>0)
    clamp = envelope('B956','ODrive Regen Clamp screw terminal envelope',(66,50,15.3),(87,-131,183),
                     'Documented PCB mounting60x44, fourM3. Terminal approach and zero-input operation require bench validation.')
    holes(clamp,clamp.bRepBodies.item(0),[(3,3),(63,3),(3,47),(63,47)],'0 mm','15.3 mm',1.7,'Documented clamp mounting pattern')
    # Match tray standoff anchors in the existing service carrier only.
    for occ in root.allOccurrences:
        if occ.component.name.startswith('136 '):
            carrier=occ.component
            holes(carrier,carrier.bRepBodies.item(0),[(x+5,y+176) for x,y in tier_positions],
                  '0 mm','4 mm',1.7,'Clamp tier standoff attachment')
            break

    heatplate = b.plate(group,'706','FABRICATE resistor heatsink aluminum','100 mm','57 mm','3 mm',
                       [(5,5,1.7),(95,5,1.7),(5,52,1.7),(95,52,1.7)],(5,23))
    heatplate.attributes.add('UGV','interface_status','Heatsink geometry is provisional; resistor feet must be transferred from TE drawing/delivered part. Thermal test mandatory.')
    for i,y in enumerate([-149,-89]):
        b.place_part(group,heatplate,'-184 mm',f'{y} mm','137 mm',reuse=i>0)
    envelope('B957','TE HSC1006R8J brake resistor',(87.5,47.5,26),(-180,-145,140),
             '100 W applies with specified heat sink, not free air. Physical mounting-hole template and thermal test required.')
    envelope('B958','TE HSC10010RJ precharge resistor',(87.5,47.5,26),(-180,-85,140),
             '10 ohm100 W; 2.92 A initial at29.2 V. Measure pulse energy and cadence.')
    guard = component('707 FABRICATE ventilated resistor guard sheet metal','fabricated_metal',
                      '1 mm sheet; rounded deburred edges. Two side legs with26 mm top air gap. Heat/clearance validation required.')
    f=b.box(guard,'0 mm','0 mm','0 mm','100 mm','57 mm','1 mm','Guard roof')
    body=f.bodies.item(0)
    for y in ('0 mm','56 mm'):
        b.box(guard,'0 mm',y,'-52 mm','100 mm','1 mm','52 mm','Guard side leg',b.JOIN)
    for y in range(7,53,9):
        b.cut_rect(guard,body,'8 mm',f'{y} mm','0 mm','84 mm','4 mm','1 mm','Guard convection opening')
    for i,y in enumerate([-149,-89]):
        b.place_part(group,guard,'-184 mm',f'{y} mm','192 mm',reuse=i>0)

    heatfeet=component('B967 Purchased M3 metal16 mm heatplate spacers',note='Six supports: first plate front row plus all four second-plate corners. Other first-plate row sits on16 mm chassis stiffener.')
    b.annulus(heatfeet,'3 mm','1.7 mm','0 mm','16 mm',name='Heatplate compression support')
    for i,(x,y) in enumerate([(x,y) for y in (-97,-84,-37) for x in (-179,-89)]):
        b.place_part(group,heatfeet,f'{x} mm',f'{y} mm','121 mm',reuse=i>0)

    # Six cable-tie saddles accept M3 through screws; ties remain replaceable.
    clip=b.plate(group,'143','Through-bolted cable tie saddle ABS','36 mm','28 mm','3 mm',
                 [(5,14,1.7),(31,14,1.7)],(10,10))
    for y in ('3 mm','22 mm'):
        b.cut_rect(clip,clip.bRepBodies.item(0),'10 mm',y,'0 mm','16 mm','3 mm','3 mm','Cable tie slot')
    printed.append(clip)
    clip_placements = [(-70,43,0),(-30,43,0),(203,5,90),(203,-35,90),(170,60,0),(170,95,0)]
    clip_holes = []
    for i,(x,y,angle) in enumerate(clip_placements):
        b.place_part(group,clip,f'{x} mm',f'{y} mm','124 mm',angle=f'{angle} deg',reuse=i>0)
        clip_holes.extend([(x+5,y+14),(x+31,y+14)] if angle == 0 else [(x-14,y+5),(x-14,y+31)])
    clip_spacers = component('B971 Purchased M3 metal3 mm cable saddle spacers')
    b.annulus(clip_spacers,'3 mm','1.7 mm','0 mm','3 mm',name='Cable saddle compression support')
    for i,(x,y) in enumerate(clip_holes):
        b.place_part(group,clip_spacers,f'{x} mm',f'{y} mm','121 mm',reuse=i>0)
    supply_holes = [(10,56),(169,56),(10,151),(169,151)]
    supply_spacers = component('B970 Purchased M4 metal5 mm converter carrier spacers')
    b.annulus(supply_spacers,'3.5 mm','2.2 mm','0 mm','5 mm',name='Converter carrier compression support')
    for i,(x,y) in enumerate(supply_holes):
        b.place_part(group,supply_spacers,f'{x} mm',f'{y} mm','121 mm',reuse=i>0)
    for occ in root.allOccurrences:
        if occ.component.name.startswith('701 '):
            floor = occ.component
            holes(floor,floor.bRepBodies.item(0),[(x+210,y+180) for x,y in clip_holes],
                  '0 mm','3 mm',1.7,'Cable saddle floor attachment holes')
            holes(floor,floor.bRepBodies.item(0),[(x+210,y+180) for x,y in supply_holes],
                  '0 mm','3 mm',2.2,'SD50 converter carrier floor attachment holes')
            break

    # E-stop is mounted behind the forward camera's optical plane, with clear
    # approach from above. Exact lower contact stack remains an explicit gate.
    stop=b.plate(group,'153','Emergency stop yellow legend bezel ABS','80 mm','65 mm','3 mm',
                 [(10,10,2.2),(70,10,2.2),(10,55,2.2),(70,55,2.2),(40,32.5,11.25)],(28,3))
    printed.append(stop);b.place_part(group,stop,'127.5 mm','90 mm','top_plate_z+22 mm')
    panel=b.plate(group,'711','FABRICATE emergency-stop metal panel','80 mm','65 mm','3 mm',
                  [(10,10,2.2),(70,10,2.2),(10,55,2.2),(70,55,2.2),(40,32.5,11.25)],(28,3))
    panel.attributes.add('UGV','interface_status','3 mm aluminum plus3 mm ABS bezel equals6 mm maximum GCX panel stack. Deburr22.5 mm hole and verify antirotation.')
    b.place_part(group,panel,'127.5 mm','90 mm','top_plate_z+19 mm')
    stopposts=component('B968 Purchased M4 metal12 mm emergency-stop panel spacers')
    b.annulus(stopposts,'3.5 mm','2.2 mm','0 mm','12 mm',name='Stop panel support')
    for i,(x,y) in enumerate([(137.5,100),(197.5,100),(137.5,145),(197.5,145)]):
        b.place_part(group,stopposts,f'{x} mm',f'{y} mm','top_plate_z+7 mm',reuse=i>0)
    mushroom=component('B959 GCX1131 red40 mm mushroom - envelope',note='Primary GCX panel1–6 mm,22.5 mm hole. DualNC blocks side-by-side, one depth45 mm. Verify actual latch/bracket/antirotation and screwdriver access.')
    b.annulus(mushroom,'11 mm','0 mm','-6 mm','6 mm',name='Operator neck through6 mm panel stack')
    b.box(mushroom,'-20 mm','-20 mm','-51 mm','40 mm','40 mm','45 mm','Conservative rear dual-contact envelope',b.JOIN)
    b.annulus(mushroom,'20 mm','0 mm','0 mm','18 mm',b.JOIN,name='Accessible mushroom actuator')
    b.place_part(group,mushroom,'167.5 mm','122.5 mm','top_plate_z+25 mm')
    arm=component('B969 GCX1102 green manual ARM - envelope',note='Mount to3 mm aluminum702 only; larger opening in ABS deck allows operator seating. Exact operator geometry provisional.')
    b.annulus(arm,'11 mm','0 mm','-3 mm','3 mm',name='ARM operator panel neck')
    b.box(arm,'-20 mm','-12.5 mm','-48 mm','40 mm','25 mm','45 mm','ARM contact block allowance',b.JOIN)
    b.annulus(arm,'15 mm','0 mm','0 mm','12 mm',b.JOIN,name='Green manual ARM actuator')
    b.place_part(group,arm,'110 mm','122.5 mm','top_plate_z+3 mm')

    # Replaceable mast clamp; no adhesive-only structural mounting. Four M4
    # screws pass through deck and metal plate. Hose clamp around split collar.
    mast=b.plate(group,'151','GNSS mast base ABS','70 mm','60 mm','6 mm',
                 [(40,8,2.2),(62,8,2.2),(40,52,2.2),(62,52,2.2)],(8,3))
    body=mast.bRepBodies.item(0)
    sk=b.sketch_at(mast,'6 mm');b.circle(sk,'15 mm','35 mm','30 mm');b.circle(sk,'sensor_mast_diameter/2+0.3 mm','35 mm','30 mm')
    profile=max([sk.profiles.item(i) for i in range(sk.profiles.count)],key=lambda p:p.profileLoops.count)
    inp=mast.features.extrudeFeatures.createInput(profile,b.JOIN);inp.setDistanceExtent(False,b.value('24 mm'))
    mast.features.extrudeFeatures.add(inp).name='Split mast clamping collar';sk.isVisible=False
    holes(mast,body,[(35,30)],'0 mm','6 mm',10.3,'Mast passes through base to deck')
    for x in ('19 mm','45 mm'):
        b.cut_rect(mast,body,x,'29 mm','8 mm','6 mm','2 mm','22 mm','Clamp compliance split')
    printed.append(mast);b.place_part(group,mast,'sensor_mast_x-35 mm','sensor_mast_y-30 mm','top_plate_z+7 mm')
    tube=component('B960 Purchased aluminum mast20x1 mm cut to166 mm',note='Cut length follows sensor_mast_top minus finished deck. Deburr, protect cable exits and verify clamp holding moment.')
    b.annulus(tube,'sensor_mast_diameter/2','sensor_mast_diameter/2-1 mm','0 mm','sensor_mast_top-top_plate_z-7 mm',name='Hollow aluminum sensor mast')
    b.place_part(group,tube,'sensor_mast_x','sensor_mast_y','top_plate_z+7 mm')
    band=component('B961 Purchased20-32 mm stainless hose clamp simplified')
    b.annulus(band,'16 mm','15 mm','0 mm','8 mm',name='Adjustable clamp band - housing omitted')
    b.place_part(group,band,'sensor_mast_x','sensor_mast_y','top_plate_z+22 mm')
    antenna=envelope('B962','Waveshare GPS antenna E bounding envelope',(108,76,27),(-229,-38,420),
                     'Primary outer dimensions; antenna base fastening and ground-plane detail must be verified. Do not attach only by coax.')
    cap=b.plate(group,'154','GNSS antenna top plate ABS','116 mm','84 mm','4 mm',
                [(8,8,2.2),(108,8,2.2),(8,76,2.2),(108,76,2.2),(58,42,10.3)],(10,38))
    # Central rod-clamp interface is intentionally a purchased compression cap.
    cap.attributes.add('UGV','interface_status','Top plate requires purchased20 mm tube cap with through-fastening; antenna pattern provisional. Measure cap and antenna before drilling.')
    printed.append(cap);b.place_part(group,cap,'sensor_mast_x-58 mm','sensor_mast_y-42 mm','sensor_mast_top-4 mm')
    uwb=b.plate(group,'152','UWB mast shelf ABS','70 mm','100 mm','4 mm',
                [(8,8,2.2),(62,8,2.2),(8,92,2.2),(62,92,2.2),(35,15,10.3)],(24,85))
    for x in ('5 mm','60 mm'):
        b.cut_rect(uwb,uwb.bRepBodies.item(0),x,'38 mm','0 mm','3 mm','34 mm','4 mm','Adjustable insulating board strap slot')
    uwb.attributes.add('UGV','interface_status','Slide over mast and support on purchased20 mm split collar; DWM1001DEV board holes/USB endpoint are measurement gates. Keep UWB antenna away from mast and GNSS metal.')
    printed.append(uwb);b.place_part(group,uwb,'sensor_mast_x-35 mm','sensor_mast_y-15 mm','340 mm')
    uwb_collar=component('B963 Purchased20 mm split shaft collar - envelope',note='Supports shelf; verify clamp screw access. Generic30 OD10 mm axial allowance, supplier selection required.')
    b.annulus(uwb_collar,'15 mm','10 mm','0 mm','10 mm',name='UWB shelf support collar')
    b.place_part(group,uwb_collar,'sensor_mast_x','sensor_mast_y','330 mm')
    b.place_part(group,uwb_collar,'sensor_mast_x','sensor_mast_y','sensor_mast_top-14 mm',reuse=True)
    envelope('B964','DWM1001DEV reserved board envelope',(65,45,15),(-207.5,22,344),
             'PROVISIONAL keepout only; do not use65x45 as verified board dimensions. Use straps outside antenna/connector region after measurement.')
    envelope('B965','LG290P receiver PCB envelope',(43.2,43.2,12),(-66.6,129.4,133),
             '43.2 mm board outline verified;12 mm height/connector approach provisional. USB/UART and antenna SMA access required.')
    receiver=b.plate(group,'155','GNSS receiver strap carrier ABS','60 mm','58 mm','3 mm',
                     [(5,5,1.7),(55,5,1.7),(5,53,1.7),(55,53,1.7)],(22,48))
    for x in ('3 mm','54 mm'):
        b.cut_rect(receiver,receiver.bRepBodies.item(0),x,'15 mm','0 mm','3 mm','28 mm','3 mm','Insulating board strap slot')
    for x in ('10 mm','46 mm'):
        for y in ('10 mm','44 mm'):
            b.box(receiver,x,y,'3 mm','4 mm','4 mm','6 mm','PCB insulating support pad',b.JOIN)
    receiver.attributes.add('UGV','interface_status','Edge straps retain PCB without assuming vendor holes. Verify underside component keepouts before using support pads.')
    printed.append(receiver);b.place_part(group,receiver,'-75 mm','122 mm','124 mm')
    envelope('B966','Covered six-fuse service-bank allowance',(68,32,22),(78,-115,206),
             'Provisional packaged fuse-holder arrangement above clamp; below vented cover. Individual FHAC holders and real bend radius must be measured.')
    # The common deck deliberately repeats the accessory patterns on every
    # quadrant; unused holes remain clearly visible and are not extra fasteners.
    # Cut each shared component only once, never the occurrence proxy bodies.
    seen=set()
    for occ in root.allOccurrences:
        comp=occ.component
        if comp.name in seen:
            continue
        seen.add(comp.name)
        if comp.name.startswith('121 '):
            b.cut_rect(comp,comp.bRepBodies.item(0),'144.5 mm','99.5 mm','0 mm','44 mm','44 mm','4 mm',
                       'Common deck emergency-stop rear bracket access')
            holes(comp,comp.bRepBodies.item(0),[(109,121.5)],'0 mm','4 mm',17,
                  'Common deck clearance lets ARM mount to metal only')
            holes(comp,comp.bRepBodies.item(0),[(136.5,99),(196.5,99),(136.5,144),(196.5,144),
                                               (39,157),(61,157),(39,21),(61,21)],
                  '0 mm','4 mm',2.2,'Common deck E-stop and mast clearance patterns')
        if comp.name.startswith('702 '):
            b.cut_rect(comp,comp.bRepBodies.item(0),'355.5 mm','280.5 mm','0 mm','44 mm','44 mm','3 mm',
                       'Emergency-stop rear bracket clearance through metal')
            holes(comp,comp.bRepBodies.item(0),[(320,302.5)],'0 mm','3 mm',11.25,
                  'Manual ARM22.5 mm panel mounting')
            holes(comp,comp.bRepBodies.item(0),[(347.5,280),(407.5,280),(347.5,325),(407.5,325),
                                               (40,158),(62,158),(40,202),(62,202)],
                  '0 mm','3 mm',2.2,'Matching raised stop panel and mast base through-bolts')
    return printed


def repair_final_mounts(design, work, b):
    """Replace temporary SD50 carrier and align cable clips to final crossrails."""
    import json
    root = design.rootComponent
    group = next(c for c in design.allComponents if c.name.startswith('Electrical hardware -'))
    electronics = next(c for c in design.allComponents if c.name.startswith('Electronics -'))
    floor = next(c for c in design.allComponents if c.name.startswith('701 '))
    if group.attributes.itemByName('UGV', 'final_mounts_repaired'):
        return []
    for occ in list(group.occurrences):
        if occ.component.name.startswith(('708 ', 'B970 ')):
            occ.deleteMe()
    origins = [j for j in group.jointOrigins if j.name.startswith('B951 ')]
    if len(origins) != 1:
        raise RuntimeError('Expected one SD50 converter placement')
    origins[0].offsetZ.expression = '127 mm'
    converter = next(c for c in design.allComponents if c.name.startswith('B951 '))
    converter.attributes.add('UGV', 'interface_status',
        'Vendor bottom2xM3 at(24,32)/(102,32); six-mm spacers. M3x12 with0.5 washer and3mm floor gives2.5mm nominal penetration. Maximum permitted penetration is not published in inspected SD50 drawing/manual: verify delivered depth before tightening.')
    esp_origins = [j for j in electronics.jointOrigins if j.name.startswith('134 ')]
    if len(esp_origins) != 2:
        raise RuntimeError('Expected two adjustable ESP edge clamps')
    esp_origins[1].offsetX.expression = '-10 mm'

    placements = [(-70,43,0),(-30,43,0),(204,5,90),(204,-35,90),(204,55,90),(204,100,90)]
    clip_origins = [j for j in group.jointOrigins if j.name.startswith('143 ')]
    clip_joints = [j for j in group.joints if j.name.startswith('143 ')]
    if len(clip_origins) != 6 or len(clip_joints) != 6:
        raise RuntimeError('Expected six cable saddle placements and rigid joints')
    clip_holes = []
    for origin, joint, (x,y,angle) in zip(clip_origins,clip_joints,placements):
        origin.offsetX.expression = f'{x} mm'
        origin.offsetY.expression = f'{y} mm'
        joint.angle.expression = f'{angle} deg'
        clip_holes.extend([(x+5,y+14),(x+31,y+14)] if angle == 0 else [(x-14,y+5),(x-14,y+31)])
    # The earlier native helper may predate these spacers. Replace the
    # purchased instances rather than assuming that twelve already exist.
    for occ in list(group.occurrences):
        if occ.component.name.startswith(('B971 ', 'B972 ', 'B973 ', 'B974 ')):
            occ.deleteMe()
    for origin in list(group.jointOrigins):
        if origin.name.startswith(('B971 ', 'B972 ', 'B973 ', 'B974 ')):
            origin.deleteMe()
    cable_spacers = b.add_component(group,'B971 Purchased M3 metal3mm cable saddle spacers').component
    b.annulus(cable_spacers,'3 mm','1.7 mm','0 mm','3 mm',name='Cable saddle compression support')
    for i,(x,y) in enumerate(clip_holes):
        b.place_part(group,cable_spacers,f'{x} mm',f'{y} mm','121 mm',reuse=i>0)
    # Include all twelve clip points: the earlier helper may have no left
    # clip holes either. Existing holes remove no extra material.
    points = clip_holes + [(34,87),(112,87)]
    if not any(f.name.startswith('Final clip and direct SD50 mounting holes') for f in floor.features):
        sk = b.sketch_at(floor)
        for x,y in points:
            b.circle(sk,'1.7 mm',f'{x+210} mm',f'{y+180} mm')
        b.extrude(floor,sk,'3 mm',b.CUT,floor.bRepBodies.item(0),'Final clip and direct SD50 mounting holes')
    spacers = b.add_component(group,'B972 Purchased M3 metal6mm SD50 support spacers').component
    b.annulus(spacers,'3 mm','1.7 mm','0 mm','6 mm',name='Direct converter compression spacer')
    bolts = b.add_component(group,'B973 SD50 M3x12 mounting screw envelope').component
    b.annulus(bolts,'1.5 mm','0 mm','0 mm','12 mm',name='12 mm under-head thread envelope')
    b.annulus(bolts,'2.75 mm','0 mm','-3 mm','3 mm',b.JOIN,name='Socket head envelope')
    washers = b.add_component(group,'B974 SD50 M3 washer0.5mm').component
    b.annulus(washers,'3.5 mm','1.6 mm','0 mm','0.5 mm',name='Mounting washer')
    for i,(x,y) in enumerate([(34,87),(112,87)]):
        b.place_part(group,spacers,f'{x} mm',f'{y} mm','121 mm',reuse=i>0)
        b.place_part(group,bolts,f'{x} mm',f'{y} mm','117.5 mm',reuse=i>0)
        b.place_part(group,washers,f'{x} mm',f'{y} mm','117.5 mm',reuse=i>0)
    heat_points = repair_resistor_distance(design,work,b)
    report = {'converter_case_bottom_z_mm':127,'converter_bottom_mount_holes_global_mm':[(34,87),(112,87)],
              'screw_stack':'M3x12,0.5mm washer,3mm floor,6mm metal spacer; nominal2.5mm case intrusion',
              'screw_depth_status':'Vendor maximum not found; delivered hardware measurement required before tightening',
              'clip_placements_xy_angle_deg':placements,'clip_floor_holes_global_mm':clip_holes,
              'clip_right_fasteners':'Eight M3x14 provisional screws with0.5mm washers,3mm clip,3mm spacer,3mm floor into matching2020M3 T-nuts atX190;4.5mm nominal insertion below floor. Measure slot recess/thread depth and select final length before tightening.',
              'removed':'708 converter carrier,four B9705mmM4 spacers,old six B967 heat spacers. Earlier unused floor/heatplate holes remain intentionally.',
              'heatplate_origins_global_mm':[(-200,-149,137),(-200,-89,137)],
              'heatplate_mount_holes_global_mm':heat_points,'heatplate16mm_spacers':7,
              'heat_mount_note':'FourX-190 anchors use matching2020M3 T-nuts; otherfour throughfloor+nylock, one passes16mm710 stiffener. Final screw lengths depend on actual slot recess. Guard/bracket mounting remains measurement gate.',
              'heat_clearance_mm':'Nearest guard edgeX-100 toSD15X0 gives100mm; actual resistorcaseX-108.5 gives108.5mm. Confirm airflow and temperature physically.',
              'status':'Nominal modeled alignment; hardware dimensions, nut/tool access and torque require physical inspection.'}
    (work/'verification'/'electrical_mount_revision.json').write_text(json.dumps(report,indent=2)+'\n')
    group.attributes.add('UGV','final_mounts_repaired','yes')
    return []


def repair_resistor_distance(design, work, b):
    """Move guarded resistors clear of converter thermal clearance; safe to call once or after power repair."""
    import json
    group = next(c for c in design.allComponents if c.name.startswith('Electrical hardware -'))
    floor = next(c for c in design.allComponents if c.name.startswith('701 '))
    if group.attributes.itemByName('UGV','resistor_distance_repaired'):
        return [(x,y) for y in (-144,-97,-84,-37) for x in (-190,-115)]
    # Shift guarded heat sources left to preserve100mm horizontal separation
    # from the SD15 case. The rear lower crossrail receives the left anchors.
    for origin in group.jointOrigins:
        if origin.name.startswith(('706 ', '707 ')):
            origin.offsetX.expression = '-200 mm'
        elif origin.name.startswith(('B957 ', 'B958 ')):
            origin.offsetX.expression = '-196 mm'
    heatplate = next(c for c in design.allComponents if c.name.startswith('706 '))
    if not any(f.name.startswith('Revised heatplate anchors clear rear corner post') for f in heatplate.features):
        sk = b.sketch_at(heatplate)
        for x in (10,85):
            for y in (5,52):
                b.circle(sk,'1.7 mm',f'{x} mm',f'{y} mm')
        b.extrude(heatplate,sk,'3 mm',b.CUT,heatplate.bRepBodies.item(0),'Revised heatplate anchors clear rear corner post')
    heat_points = [(x,y) for y in (-144,-97,-84,-37) for x in (-190,-115)]
    for occ in list(group.occurrences):
        if occ.component.name.startswith(('B967 ', 'B975 ')):
            occ.deleteMe()
    for origin in list(group.jointOrigins):
        if origin.name.startswith(('B967 ', 'B975 ')):
            origin.deleteMe()
    heat_spacers = b.add_component(group,'B975 Purchased M3 metal16mm revised heatplate spacers').component
    b.annulus(heat_spacers,'3 mm','1.7 mm','0 mm','16 mm',name='Raised heatplate compression support')
    spacer_points = [p for p in heat_points if p != (-115,-144)]
    for i,(x,y) in enumerate(spacer_points):
        b.place_part(group,heat_spacers,f'{x} mm',f'{y} mm','121 mm',reuse=i>0)
    if not any(f.name.startswith('Revised guarded resistor floor anchors') for f in floor.features):
        sk = b.sketch_at(floor)
        for x,y in heat_points:
            b.circle(sk,'1.7 mm',f'{x+210} mm',f'{y+180} mm')
        b.extrude(floor,sk,'3 mm',b.CUT,floor.bRepBodies.item(0),'Revised guarded resistor floor anchors')
    stiffener = next(c for c in design.allComponents if c.name.startswith('710 '))
    if not any(f.name.startswith('Heatplate anchor through negativeY stiffener') for f in stiffener.features):
        sk = b.sketch_at(stiffener)
        b.circle(sk,'1.7 mm','64 mm','36 mm')
        b.extrude(stiffener,sk,'16 mm',b.CUT,stiffener.bRepBodies.item(0),'Heatplate anchor through negativeY stiffener')
    report={'heatplate_origins_mm':[(-200,-149,137),(-200,-89,137)],
            'resistor_case_x_mm':[-196,-108.5],'guard_x_mm':[-200,-100],
            'nearest_SD15_gap_mm':100,'nearest_SD50_gap_mm':110,
            'anchor_points_global_mm':heat_points,'metal16mm_spacers':7,
            'status':'CAD geometric spacing only; actual thermal duty, guard fastening and final bolt engagement remain physical test gates.'}
    (work/'verification'/'resistor_clearance_revision.json').write_text(json.dumps(report,indent=2)+'\n')
    group.attributes.add('UGV','resistor_distance_repaired','yes')
    return heat_points


def lower_power_cover(design, work, b):
    """Lower the removable lid below upper frame rails without changing printed137."""
    import json
    electronics = next(c for c in design.allComponents if c.name.startswith('Electronics -'))
    post = next(c for c in design.allComponents if c.name.startswith('B854 '))
    feature = post.features.extrudeFeatures.item(0)
    extent = F.DistanceExtentDefinition.cast(feature.extentOne)
    if not extent:
        raise RuntimeError('B854 first extrusion is not the expected distance extent')
    extent.distance.expression = '94 mm'
    post.name = 'B854 Purchased or machined M4 female-female94mm power cover standoff'
    post.attributes.add('UGV','interface_status',
        'Four94mm standoffs fromZ128 to222. If made from longer metal stock, face to length and restore adequateM4 threaded engagement. Top cable exits require physical inspection.')
    origins = [j for j in electronics.jointOrigins if j.name.startswith('137 ')]
    if len(origins) != 1:
        raise RuntimeError('Expected one power cover placement')
    origins[0].offsetZ.expression = '222 mm'
    group = next(c for c in design.allComponents if c.name.startswith('Electrical hardware -'))
    fuse_origins = [j for j in group.jointOrigins if j.name.startswith('B966 ')]
    if len(fuse_origins) != 1:
        raise RuntimeError('Expected one provisional fuse-holder arrangement')
    fuse_origins[0].offsetX.expression = '5 mm'
    fuse_origins[0].offsetY.expression = '-116 mm'
    fuse_origins[0].offsetZ.expression = '199 mm'
    fuse = next(c for c in design.allComponents if c.name.startswith('B966 '))
    fuse.attributes.add('UGV','interface_status',
        'PROVISIONAL arrangement of individual covered fuse holders, not a verified68x32mm purchased bank. Retained below removable137 by two200x3.6mm cable ties through existing vents, with1mm insulating pad. Fit all actual holders, wire bends and accessible caps before printing full set; resize/remount if this envelope is insufficient.')
    if not group.attributes.itemByName('UGV','fuse_retention_modeled'):
        tie = b.add_component(group,'B977 Purchased200x3.6mm nylon cable tie - retention envelope').component
        b.box(tie,'0 mm','0 mm','0 mm','3.6 mm','40.8 mm','0.8 mm','Cable tie below fuse holders')
        b.box(tie,'0 mm','0 mm','0.8 mm','3.6 mm','0.8 mm','26 mm','Cable tie first vent leg',b.JOIN)
        b.box(tie,'0 mm','40 mm','0.8 mm','3.6 mm','0.8 mm','26 mm','Cable tie second vent leg',b.JOIN)
        b.box(tie,'0 mm','0 mm','26.8 mm','3.6 mm','40.8 mm','0.8 mm','Cable tie over vented lid',b.JOIN)
        for i,x in enumerate((18.2,58.2)):
            b.place_part(group,tie,f'{x} mm','-122.4 mm','198.2 mm',reuse=i>0)
        pad = b.add_component(group,'B978 Purchased1mm insulating EPDM fuse-holder pad').component
        b.box(pad,'0 mm','0 mm','0 mm','68 mm','32 mm','1 mm','Insulating pad between holders and lid')
        b.place_part(group,pad,'5 mm','-116 mm','221 mm')
        group.attributes.add('UGV','fuse_retention_modeled','yes')
    report={'printed_part_137_changed':False,'cover_lower_z_mm':222,'cover_upper_z_mm':225,
            'upper_rail_lower_z_mm':227,'nominal_cover_to_rail_gap_mm':2,
            'post_id':'B854','post_quantity':4,'post_length_mm':94,
            'dold_timer_top_clearance_mm':4,
            'cable_exit_status':'Unverified. Dold drawing shows upper/lower terminal rows; it does not establish X-only cable routing. Measure real connector, wire bend and tool access.',
            'fuse_bank_origin_mm':[5,-116,199],'fuse_bank_upper_z_mm':221,
            'fuse_retention':'Two purchased200x3.6mm cable ties centeredX20/60, legs through137ventrowsY-122/-82,1mm EPDMpadZ221..222. Remove cover to service; use strain-relieved harness service loop.',
            'fuse_bank_status':'Provisional individual-holder arrangement68x32x22mm, not verified purchased bank dimensions. Must dry-fit all holders/caps/wire bends; resize or remount before full printing if insufficient. Rearm only after lid and harness retained.',
            'status':'Lid/rail nominal CAD clearance corrected; routing and fuse retention remain explicit gates.'}
    (work/'verification'/'power_cover_revision.json').write_text(json.dumps(report,indent=2)+'\n')
    return []


def raise_gnss_carrier(design, work, b):
    """Raise receiver above the positiveY stiffener, with aligned metal spacer stacks."""
    import json
    group = next(c for c in design.allComponents if c.name.startswith('Electrical hardware -'))
    if group.attributes.itemByName('UGV','gnss_carrier_raised'):
        return []
    floor = next(c for c in design.allComponents if c.name.startswith('701 '))
    bar = next(c for c in design.allComponents if c.name.startswith('709 '))
    for origin in group.jointOrigins:
        if origin.name.startswith('155 '):
            origin.offsetZ.expression = '141 mm'
        elif origin.name.startswith('B965 '):
            origin.offsetZ.expression = '150 mm'
    points = [(x,y) for y in (137,170) for x in (-55,-35)]
    carrier = next(c for c in design.allComponents if c.name.startswith('155 '))
    sk = b.sketch_at(carrier)
    for x,y in ((20,15),(40,15),(20,48),(40,48)):
        b.circle(sk,'1.7 mm',f'{x} mm',f'{y} mm')
    b.extrude(carrier,sk,'3 mm',b.CUT,carrier.bRepBodies.item(0),'GNSS four support anchors clear ESP tray and bar anchors')
    if not any(f.name.startswith('Raised GNSS carrier floor anchors') for f in floor.features):
        sk = b.sketch_at(floor)
        for x,y in points:
            b.circle(sk,'1.7 mm',f'{x+210} mm',f'{y+180} mm')
        b.extrude(floor,sk,'3 mm',b.CUT,floor.bRepBodies.item(0),'Raised GNSS carrier floor anchors')
    if not any(f.name.startswith('GNSS rear anchors through positiveY stiffener') for f in bar.features):
        sk = b.sketch_at(bar)
        for x,y in ((124,5),(144,5),(124,38),(144,38)):
            b.circle(sk,'1.7 mm',f'{x} mm',f'{y} mm')
        b.extrude(bar,sk,'16 mm',b.CUT,bar.bRepBodies.item(0),'GNSS rear anchors through positiveY stiffener')
    for occ in list(group.occurrences):
        if occ.component.name.startswith(('B979 ','B980 ','B981 ','B982 ','B983 ')):
            occ.deleteMe()
    for origin in list(group.jointOrigins):
        if origin.name.startswith(('B979 ','B980 ','B981 ','B982 ','B983 ')):
            origin.deleteMe()
    rear = b.add_component(group,'B980 Purchased M3 metal4mm GNSS support spacers').component
    b.annulus(rear,'3 mm','1.7 mm','0 mm','4 mm',name='GNSS stiffener-to-carrier support')
    screw = b.add_component(group,'B981 Purchased M3x35 GNSS carrier screw envelope').component
    b.annulus(screw,'1.5 mm','0 mm','0 mm','35 mm',name='GNSS bolt thread envelope')
    b.annulus(screw,'2.75 mm','0 mm','-3 mm','3 mm',b.JOIN,name='GNSS socket head envelope')
    washer = b.add_component(group,'B982 Purchased M3 washer0.5mm GNSS mounts').component
    b.annulus(washer,'3.5 mm','1.6 mm','0 mm','0.5 mm',name='GNSS load-spreading washer')
    nut = b.add_component(group,'B983 Purchased M3 nylock nut GNSS mounts').component
    b.annulus(nut,'3.2 mm','1.5 mm','0 mm','4 mm',name='GNSS nylock nut envelope')
    for i,(x,y) in enumerate(points):
        b.place_part(group,rear,f'{x} mm',f'{y} mm','137 mm',reuse=i>0)
    for i,(x,y) in enumerate(points):
        b.place_part(group,screw,f'{x} mm',f'{y} mm','144.5 mm',flip=True,reuse=i>0)
        b.place_part(group,washer,f'{x} mm',f'{y} mm','144 mm',reuse=i>0)
        b.place_part(group,washer,f'{x} mm',f'{y} mm','117.5 mm',reuse=True)
        b.place_part(group,nut,f'{x} mm',f'{y} mm','113.5 mm',reuse=i>0)
    report={'printed155_geometry_changed':True,'carrier_bottom_z_mm':141,'pcb_bottom_z_mm':150,
            'floor_holes_global_mm':points,'positiveY709_holes_local_mm':[(124,5),(144,5),(124,38),(144,38)],
            'support':'Four4mmM3 metal spacers frombar137 to141 atX-55/-35,Y137/170. Original155corner holes remain unused; avoids ESPcarrier and recessed bar anchors.',
            'fasteners':'FourM3x35, eight0.5mm washers, four4mm-envelopeM3nylocks. Both stacks give4mm nominal thread beyondnut; verify actual nut and washer dimensions.',
            'status':'Nominal CAD load path and hole alignment; PCB pads, straps, SMA/USB access and tightening require physical inspection.'}
    (work/'verification'/'gnss_mount_revision.json').write_text(json.dumps(report,indent=2)+'\n')
    group.attributes.add('UGV','gnss_carrier_raised','yes')
    return []


def repair_electrical_clashes(design, work, b):
    """Resolve final bay clashes without hiding real bodies from verification."""
    import json
    root = design.rootComponent
    group = next(c for c in design.allComponents if c.name.startswith('Electrical hardware -'))
    electronics = next(c for c in design.allComponents if c.name.startswith('Electronics -'))
    if group.attributes.itemByName('UGV', 'electrical_clashes_repaired'):
        return []

    def comp(prefix):
        return next(c for c in design.allComponents if c.name.startswith(prefix+' '))

    def cut_holes(component, points, depth, title):
        sk = b.sketch_at(component)
        for x,y,radius in points:
            b.circle(sk,f'{radius} mm',f'{x} mm',f'{y} mm')
        b.extrude(component,sk,f'{depth} mm',b.CUT,component.bRepBodies.item(0),title)

    # The provisional full-height board keepout must not intersect its support.
    # No unknown PCB holes are invented: two replaceable ties retain the board.
    for origin in electronics.jointOrigins:
        if origin.name.startswith(('133 ','134 ','B832 ')):
            origin.offsetY.expression = f'{origin.offsetY.value*10+10} mm'
        if origin.name.startswith('B832 '):
            origin.offsetZ.expression = '132 mm'
    esp = comp('133')
    for x in (9,69):
        for y in (3,42):
            b.cut_rect(esp,esp.bRepBodies.item(0),f'{x} mm',f'{y} mm','0 mm','4 mm','4 mm','3 mm','ESP insulating tie passage')
    support = comp('134')
    support.name = '134 ESP32 insulating support ABS'
    support.attributes.add('UGV','interface_status','Two support blocks below PCB. Board is retained by two nylon cable ties through133, not by assuming a vendor hole pattern. Measure underside/header keepouts before fit samples.')
    comp('B832').attributes.add('UGV','interface_status','Provisional70x30x12mm envelope atZ132 on134 supports. Actual clone PCB/header/USB dimensions and strap contact zones must be measured before printing this mounting set.')
    esp_mounts = [(-70,88),(2,88),(-70,126),(2,126)]
    for origin in root.jointOrigins:
        if origin.name.startswith('B853 '):
            x,y = origin.offsetX.value*10,origin.offsetY.value*10
            if any(abs(x-a)<0.01 and abs(y-c)<0.01 for a,c in [(-70,78),(2,78),(-70,116),(2,116)]):
                origin.offsetY.expression = f'{y+10} mm'
    cut_holes(comp('701'),[(x+210,y+180,2.2) for x,y in esp_mounts],3,'Relocated ESP tray floor anchors')
    ties = b.add_component(group,'B984 Purchased200x3.6mm nylon ESP retaining ties - envelope').component
    b.box(ties,'0 mm','0 mm','0 mm','3.6 mm','42.8 mm','0.8 mm','Tie under carrier')
    b.box(ties,'0 mm','0 mm','0.8 mm','3.6 mm','0.8 mm','20.2 mm','Tie first leg',b.JOIN)
    b.box(ties,'0 mm','42 mm','0.8 mm','3.6 mm','0.8 mm','20.2 mm','Tie second leg',b.JOIN)
    b.box(ties,'0 mm','0 mm','21 mm','3.6 mm','42.8 mm','0.8 mm','Tie above provisional board',b.JOIN)
    for i,x in enumerate((-65.8,-5.8)):
        b.place_part(group,ties,f'{x} mm','86.1 mm','123.2 mm',reuse=i>0)

    clear_esp_tie_under_gnss(design, work, b)

    # Reposition one cover support through a relieved tray corner. Shift SD15
    # four millimetres to retain a gap from the opposite cover support.
    for origin in electronics.jointOrigins:
        if origin.name.startswith('B835 '):
            origin.offsetY.expression = '-122 mm'
    for origin in group.jointOrigins:
        if origin.name.startswith('B953 '):
            origin.offsetX.expression = '88 mm'
    moved_posts = 0
    for origin in root.jointOrigins:
        x,y = origin.offsetX.value*10,origin.offsetY.value*10
        if abs(x-139)<0.01 and abs(y+66)<0.01:
            if origin.name.startswith(('B854 ','B853 ')):
                origin.offsetX.expression = '130 mm'
                if origin.name.startswith('B854 '): moved_posts += 1
    if moved_posts != 1:
        raise RuntimeError(f'Expected one right-front cover support, moved {moved_posts}')
    for pid,depth in (('136',4),('137',3)):
        cut_holes(comp(pid),[(135,110,2.2)],depth,'Right front relocated power cover support')
    cut_holes(comp('701'),[(340,114,2.2)],3,'Relocated power cover support floor anchor')
    cut_holes(comp('144'),[(52,74,4.2)],4,'Clearance notch for independent power cover post')

    # A clear service corridor exists along the front crossrail. Four clips
    # suffice; delete the two rear clips that collided with motor feet.
    occurrences = [o for o in group.occurrences if o.component.name.startswith('143 ')]
    origins = [o for o in group.jointOrigins if o.name.startswith('143 ')]
    original_joints = [j for j in group.joints if j.name.startswith('143 ')]
    if len(occurrences) != 6 or len(origins) != 6 or len(original_joints) != 6:
        raise RuntimeError('Expected six original cable clip instances before repair')
    for joint in original_joints[:2]: joint.deleteMe()
    for occurrence in occurrences[:2]: occurrence.deleteMe()
    for origin in origins[:2]: origin.deleteMe()
    origins = [o for o in group.jointOrigins if o.name.startswith('143 ')]
    joints = [j for j in group.joints if j.name.startswith('143 ')]
    if len(origins) != 4 or len(joints) != 4:
        raise RuntimeError('Cable saddle deletion did not retain exactly four placements')
    placements = [(204,-120,90),(204,-70,90),(204,34,90),(204,84,90)]
    clip_holes=[]
    for origin,joint,(x,y,angle) in zip(origins,joints,placements):
        origin.offsetX.expression=f'{x} mm';origin.offsetY.expression=f'{y} mm'
        origin.offsetZ.expression='126 mm';joint.angle.expression=f'{angle} deg'
        clip_holes.extend([(x-14,y+5),(x-14,y+31)])
    for joint in list(group.joints):
        if joint.name.startswith('B971 '): joint.deleteMe()
    for occurrence in list(group.occurrences):
        if occurrence.component.name.startswith('B971 '): occurrence.deleteMe()
    for origin in list(group.jointOrigins):
        if origin.name.startswith('B971 '): origin.deleteMe()
    spacers=b.add_component(group,'B971 Purchased M3 metal5mm cable saddle spacers').component
    b.annulus(spacers,'3 mm','1.7 mm','0 mm','5 mm',name='Cable saddle compression support')
    for i,(x,y) in enumerate(clip_holes):
        b.place_part(group,spacers,f'{x} mm',f'{y} mm','121 mm',reuse=i>0)
    cut_holes(comp('701'),[(x+210,y+180,1.7) for x,y in clip_holes],3,'Final four cable saddle floor anchors')

    report = {'date':'2026-10-01','printed_parts_changed':['133','136','137','144','155'],
              'printed_part_134_description':'ESP32 insulating board support; two pieces',
              'printed_part_143_quantity_per_robot':4,
              'ESP_carrier_origin_mm':[-75,83,124],'ESP_board_origin_mm':[-69,92,132],
              'ESP_tie_GNSS_clearance_slot_local_mm':[8.5,5,5,4,3],
              'ESP_retention':'Two200x3.6mm nylon ties through four4x4mm133slots, supported by134. Board envelope is provisional; underside components, header and USB contact zones require measurement.',
              'cover_post_origins_mm':[(1,-170,128),(139,-170,128),(1,-66,128),(130,-66,128)],
              'cover_post_length_mm':94,'SD15_origin_mm':[0,-122,128],
              'SD15_to_timer_gap_mm':2,'SD15_to_cover_post_gap_mm':1.5,
              'precharge_relay_origin_mm':[88,-97,128],
              'cover_post_clearance_144_local_mm':[52,74,4.2],
              'clips':placements,'clip_bottom_z_mm':126,'clip_spacers_mm':5,
              'clip_floor_holes_global_mm':clip_holes,
              'clip_hardware':'EightM3x16 provisional screws with0.5mmwasher,3mmprintedclip,5mmmetalspacer,3mmfloor,matchingM3Tnuts. Nominal4.5mm insertion belowfloor; measure actualslot/threaddepth.',
              'status':'Implemented native geometry; rerun body interference and mesh/slicer checks. All physical fit/load/thermal/routing checks remain open.'}
    (work/'verification'/'electrical_clash_revision.json').write_text(json.dumps(report,indent=2)+'\n')
    group.attributes.add('UGV','electrical_clashes_repaired','yes')
    return []


def clear_esp_tie_under_gnss(design, work, b):
    """Relieve the GNSS carrier where the separate ESP tie leg crosses below it."""
    carrier = next(c for c in design.allComponents if c.name.startswith('155 '))
    if carrier.attributes.itemByName('UGV','esp_tie_clearance'):
        return []
    b.cut_rect(carrier,carrier.bRepBodies.item(0),'8.5 mm','5 mm','0 mm','5 mm','4 mm','3 mm','Clearance for separate ESP retaining tie')
    carrier.attributes.add('UGV','esp_tie_clearance','yes')
    return []


def complete_electrical_mounting(design, work, b):
    """Close DIN, relay, SD15 and IMU retention using documented interfaces."""
    import json
    import math
    import adsk.core as C
    root = design.rootComponent
    group = next(c for c in design.allComponents if c.name.startswith('Electrical hardware -'))
    electronics = next(c for c in design.allComponents if c.name.startswith('Electronics -'))
    floor = next(c for c in design.allComponents if c.name.startswith('701 '))
    carrier = next(c for c in design.allComponents if c.name.startswith('136 '))
    drive = b.load_helper(work, 'drive_hardware')
    state_path = work/'verification'/'electrical_retention_progress.json'
    def progress(stage):
        state_path.write_text(json.dumps({'stage':stage,'status':'native execution in progress'},indent=2)+'\n')
    def find(prefix):
        return next(c for c in design.allComponents if c.name.startswith(prefix+' '))
    def holes(comp, points, z, depth, radius, name):
        sk=b.sketch_at(comp,f'{z} mm')
        for x,y in points: b.circle(sk,f'{radius} mm',f'{x} mm',f'{y} mm')
        return b.extrude(comp,sk,f'{depth} mm',b.CUT,comp.bRepBodies.item(0),name)
    def component(name,kind='purchased_simplified',note=''):
        comp=b.add_component(group,name).component
        comp.attributes.add('UGV','manufacturing',kind)
        if note: comp.attributes.add('UGV','interface_status',note)
        return comp
    def place(comp, points, z, **kwargs):
        for i,(x,y) in enumerate(points):
            b.place_part(group,comp,f'{x} mm',f'{y} mm',f'{z} mm',reuse=i>0,**kwargs)
    def bolt(pid,diameter,length,head_radius,head_height,down=False,axis_x=False):
        comp=component(pid)
        b.annulus(comp,f'{diameter/2} mm','0 mm',f'{-length if down else 0} mm',f'{length} mm',name='Nominal screw shank')
        b.annulus(comp,f'{head_radius} mm','0 mm',f'{0 if down else -head_height} mm',f'{head_height} mm',b.JOIN,name='Screw head envelope')
        if axis_x:
            transform=C.Matrix3D.create();transform.setToRotation(math.pi/2,C.Vector3D.create(0,1,0),C.Point3D.create())
            inp=comp.features.moveFeatures.createInput2(b.collection(list(comp.bRepBodies)))
            inp.defineAsFreeMove(transform);comp.features.moveFeatures.add(inp).name='Screw axis alongX'
        return comp
    def ring(pid,outer,inner,height,axis_x=False):
        comp=component(pid)
        b.annulus(comp,f'{outer} mm',f'{inner} mm','0 mm',f'{height} mm',name='Mounting hardware')
        if axis_x:
            transform=C.Matrix3D.create();transform.setToRotation(math.pi/2,C.Vector3D.create(0,1,0),C.Point3D.create())
            inp=comp.features.moveFeatures.createInput2(b.collection(list(comp.bRepBodies)))
            inp.defineAsFreeMove(transform);comp.features.moveFeatures.add(inp).name='Hardware axis alongX'
        return comp
    def remove(prefix):
        for parent in (group,electronics):
            for j in list(parent.joints):
                if j.name.startswith(prefix+' '): j.deleteMe()
            for j in list(parent.jointOrigins):
                if j.name.startswith(prefix+' '): j.deleteMe()
            for occ in list(parent.occurrences):
                if occ.component.name.startswith(prefix+' '): occ.deleteMe()
    if not group.attributes.itemByName('UGV','retention_din_done'):
        progress('DIN support and vendor timer')
        bracket=component('713 FABRICATE machined aluminum DIN support with positive end stops','fabricated_metal',
            'Outsource6061T6;3mm foot/back, local integrated end stops. TwoM4 through710+floor, threeM3 rail bolts. Deburr all edges. Rail supports native DIN clips; release requires removing module before rear screw access.')
        body=b.box(bracket,'-44 mm','-173 mm','137 mm','52 mm','30 mm','3 mm','DIN support foot').bodies.item(0)
        b.box(bracket,'2 mm','-166 mm','140 mm','3 mm','23 mm','58 mm','Dold DIN support upright',b.JOIN)
        b.box(bracket,'5 mm','-169 mm','159 mm','3 mm','4 mm','26 mm','Rear end stop bridge',b.JOIN)
        b.box(bracket,'5 mm','-169 mm','159 mm','15 mm','2 mm','26 mm','Rear positive Dold end stop',b.JOIN)
        b.box(bracket,'5 mm','-143.25 mm','159 mm','15 mm','0.75 mm','26 mm','Front positive Dold end stop',b.JOIN)
        # The timer DIN back lies horizontal. Keep its body outside the foot,
        # using an outboard arm and leg to reach a low metal shelf.
        b.box(bracket,'-44 mm','-143 mm','137 mm','22 mm','20 mm','3 mm','Outboard timer support arm',b.JOIN)
        b.box(bracket,'-25 mm','-143 mm','122 mm','3 mm','20 mm','15 mm','Timer shelf outboard leg',b.JOIN)
        b.box(bracket,'-25 mm','-143 mm','122 mm','73 mm','20 mm','3 mm','Timer DIN shelf',b.JOIN)
        b.box(bracket,'15 mm','-143 mm','125 mm','25 mm','0.75 mm','20 mm','Timer rear positive end stop',b.JOIN)
        b.box(bracket,'15 mm','-123.75 mm','125 mm','25 mm','0.75 mm','20 mm','Timer front positive end stop',b.JOIN)
        holes(bracket,[(-35,-159),(-35,-149)],137,3,2.2,'DIN support foot M4 through holes')
        holes(bracket,[(1,-170)],137,3,4.3,'Clear existing power-cover post')
        holes(bracket,[(28.03317473,-133)],122,3,1.7,'Horizontal timer rail M3 attachment')
        drive._face_holes(b,bracket,body,0,5,[(5,-162,173),(5,-151,173)],1.7,3,'Dold DIN rail M3 attachment')
        b.place_part(group,bracket,'0 mm','0 mm','0 mm')
        bar=find('710');holes(bar,[(144,21),(144,31)],0,16,2.2,'DIN support through710')
        holes(floor,[(175,21),(175,31)],0,3,2.2,'DIN support floor fasteners')
        holes(floor,[(238.03317473,47)],0,3,3.6,'Timer DIN rail nut clearance port')
        rail=component('B990 DN-R35S1-2 Dold steel DIN rail cut26.5mm',note='Primary35x7.5mm profile,1mm steel,27mm web. Cut26.5mm around one6.3x18mm slot; both screws fit in that slot at11mm pitch. Deburr; bends simplified square and continuous slot represented by two conservative circular clearances.')
        rb=b.box(rail,'5 mm','-170 mm','159.5 mm','1 mm','26.5 mm','27 mm','DIN rail web').bodies.item(0)
        for z in (159.5,185.5): b.box(rail,'6 mm','-170 mm',f'{z} mm','6.5 mm','26.5 mm','1 mm','DIN sidewall',b.JOIN)
        for z in (155.5,185.5): b.box(rail,'11.5 mm','-170 mm',f'{z} mm','1 mm','26.5 mm','5 mm','DIN mating lip',b.JOIN)
        drive._face_holes(b,rail,rb,0,6,[(6,-162,173),(6,-151,173)],3.15,1,'DIN rail slot screw clearances')
        b.place_part(group,rail,'0 mm','0 mm','0 mm')
        flat=component('B997 DN-R35S1-2 timer steel DIN rail cut18mm',note='35x7.5mm rail on horizontal713 shelf;18mm cut centered on slot, oneM3 clamp screw plus integrated shelf end stops. Deburr cut ends.')
        b.box(flat,'14.53317473 mm','-142 mm','125 mm','27 mm','18 mm','1 mm','Horizontal rail web')
        for x in (14.53317473,40.53317473): b.box(flat,f'{x} mm','-142 mm','126 mm','1 mm','18 mm','6.5 mm','Horizontal rail sidewall',b.JOIN)
        for x in (10.53317473,40.53317473): b.box(flat,f'{x} mm','-142 mm','131.5 mm','5 mm','18 mm','1 mm','Horizontal DIN mating lip',b.JOIN)
        holes(flat,[(28.03317473,-133)],125,1,3.15,'Horizontal rail slot screw clearance')
        b.place_part(group,flat,'0 mm','0 mm','0 mm')
        anchor=bolt('B991 DIN support M4x35 socket screw',4,35,3.5,4,down=True)
        washer=ring('B992 DIN support M4 washer1mm',4.5,2.2,1)
        nut=ring('B993 DIN support M4 nylock nut envelope',4.05,2.0,5)
        anchor_points=[(-35,-159),(-35,-149)]
        place(anchor,anchor_points,141);place(washer,anchor_points,140)
        for x,y in anchor_points:
            b.place_part(group,washer,f'{x} mm',f'{y} mm','117 mm',reuse=True)
        place(nut,anchor_points,112)
        rs=bolt('B994 Dold DIN rail M3x10 screw',3,10,2.75,3,down=True,axis_x=True)
        rw=ring('B995 Dold DIN rail M3 washer0.5mm',3.5,1.6,.5,axis_x=True)
        rn=ring('B996 Dold DIN rail M3 nylock envelope',3.2,1.5,4,axis_x=True)
        for i,y in enumerate((-162,-151)):
            b.place_part(group,rs,'6.5 mm',f'{y} mm','173 mm',reuse=i>0)
            b.place_part(group,rw,'6 mm',f'{y} mm','173 mm',reuse=i>0)
            b.place_part(group,rw,'1.5 mm',f'{y} mm','173 mm',reuse=True)
            b.place_part(group,rn,'-2.5 mm',f'{y} mm','173 mm',reuse=i>0)
        fs=bolt('B998 Timer DIN rail M3x10 screw',3,10,2.75,3,down=True)
        fw=ring('B999 Timer DIN rail M3 washer0.5mm',3.5,1.6,.5)
        fn=ring('B1029 Timer DIN rail M3 nylock envelope',3.2,1.5,4)
        place(fs,[(28.03317473,-133)],126.5);place(fw,[(28.03317473,-133)],126)
        b.place_part(group,fw,'28.03317473 mm','-133 mm','121.5 mm',reuse=True)
        place(fn,[(28.03317473,-133)],117.5)
        dold=find('B834')
        # This is an explicit interface allowance in a conservative body envelope,
        # not a claim that the undocumented latch recess shape is vendor CAD.
        b.cut_rect(dold,dold.bRepBodies.item(0),'0 mm','0 mm','27.3 mm','7.6 mm','22.5 mm','35.4 mm','35mm DIN mating allowance in simplified envelope')
        dold.attributes.add('UGV','interface_status','121x22.5x90mm primary envelope;35mm DIN support. Rear mating allowance35.4x7.6mm is nominal interface representation, not vendor latch shape. Check delivered clip seating; supplierSTEP internally labels110V and disagrees with current drawing, so not used as exact24V CAD.')
        # The shelf passes through the carrier; it has an independent metal
        # load path to710. Retain1mm floor clearance below shelf122.
        b.cut_rect(carrier,carrier.bRepBodies.item(0),'0 mm','32.5 mm','0 mm','54 mm','21 mm','4 mm','Horizontal timer DIN shelf clearance window')
        remove('B950')
        timer=component('B950 Klemsan Z1T-NDX vendor STEP horizontal DIN','purchased_vendor_STEP','Current supplier STEP rotated onto horizontalDIN back.18mm width,69mm nominal depth,96.1mm length. Expected bodytop197.15 provides24.85mm lid clearance. Native mounted-bounds and delivered terminal wire bends require checking.')
        importer=C.Application.get().importManager
        options=importer.createSTEPImportOptions(str(work/'research/vendor/Z1T-NDX-vendor.step'));options.isViewFit=False
        if not importer.importToTarget(options,timer): raise RuntimeError('Timer vendorSTEP import failed')
        # AxisY frame maps localX toworldX,localY to-worldZ,localZ toworldY.
        # Rotate180 aboutlocalX so X staysX,Y becomesworldZ,Z becomes-worldY.
        transform=C.Matrix3D.create();transform.setToRotation(math.pi,C.Vector3D.create(1,0,0),C.Point3D.create())
        drive._normalize_leaf_bodies(b,timer,transform)
        b.place_part(group,timer,'-5.238253840413 mm','-137.492857142858 mm','-124 mm',axis='Y')
        group.attributes.add('UGV','retention_din_done','yes')
    if not group.attributes.itemByName('UGV','retention_relays_done'):
        progress('Relay feet, tabs and raised clamp tier')
        relay_points=[(98,-116.5),(138,-116.5),(100,-83.5),(140,-83.5)]
        for pid,origin in [('B952',(96,-130)),('B953',(98,-97))]:
            remove(pid)
            comp=component(pid+' G9EJ-1-E-UVD documented case feet and tabs',note='PrimaryOmron drawing44x27mm including feet;case31mmhigh plus11mmtabs. Two3.5mm mounting slots40mm apart; electrical terminals#2506.3x0.8mm. Rounded foot profile simplified inside conservative envelope.')
            body=b.box(comp,'6.5 mm','0 mm','1 mm','31 mm','27 mm','30 mm','Relay case').bodies.item(0)
            b.box(comp,'0 mm','9.5 mm','0 mm','44 mm','8 mm','2 mm','Relay mounting flange',b.JOIN)
            holes(comp,[(2,13.5),(42,13.5)],0,2,1.75,'Documented40mm mounting pattern')
            for y in (5.8,21.2):
                b.box(comp,'9.2 mm',f'{y-3.15} mm','31 mm','0.8 mm','6.3 mm','11 mm','Coil tab',b.JOIN)
                b.box(comp,'27.35 mm',f'{y-.4} mm','31 mm','6.3 mm','0.8 mm','11 mm','Power tab',b.JOIN)
            b.place_part(group,comp,f'{origin[0]} mm',f'{origin[1]} mm','128 mm')
        holes(carrier,[(x+5,y+176) for x,y in relay_points],0,4,1.75,'Relay feet M3 fasteners')
        holes(floor,[(x+210,y+180) for x,y in relay_points],0,3,3.6,'Relay nut clearance and service ports')
        relay_screw=bolt('B1020 Relay mounting M3x12 screw',3,12,2.75,3,down=True)
        relay_washer=ring('B1021 Relay M3 washer0.5mm',3.5,1.6,.5)
        relay_nut=ring('B1022 Relay M3 nylock envelope',3.2,1.5,4)
        place(relay_screw,relay_points,130.5);place(relay_washer,relay_points,130)
        for x,y in relay_points:b.place_part(group,relay_washer,f'{x} mm',f'{y} mm','123.5 mm',reuse=True)
        place(relay_nut,relay_points,119.5)
        design.userParameters.itemByName('regen_tray_z').expression='193 mm'
        stand=find('B954');F.DistanceExtentDefinition.cast(stand.features.extrudeFeatures.item(0).extentOne).distance.expression='65 mm'
        stand.name='B954 Purchased M3 metal spacer65mm clamp tier'
        for origin in group.jointOrigins:
            if origin.name.startswith('B956 '):origin.offsetZ.expression='203 mm'
        tier_points=[(84,-134),(139,-134),(84,-68),(139,-68)]
        holes(floor,[(x+210,y+180) for x,y in tier_points],0,3,3.6,'Clamp tier lower nut clearance ports')
        tier_screw=bolt('B1030 Clamp tier M3x80 through screw',3,80,2.75,3,down=True)
        tier_washer=ring('B1031 Clamp tier M3 washer0.5mm',3.5,1.6,.5)
        tier_nut=ring('B1032 Clamp tier M3 nylock envelope',3.2,1.5,4)
        place(tier_screw,tier_points,197.5);place(tier_washer,tier_points,197)
        for x,y in tier_points:b.place_part(group,tier_washer,f'{x} mm',f'{y} mm','123.5 mm',reuse=True)
        place(tier_nut,tier_points,119.5)
        group.attributes.add('UGV','retention_relays_done','yes')
    if not group.attributes.itemByName('UGV','retention_sd15_done'):
        progress('SD15 documented bottom mounting')
        supply=find('B835');points=[(10.5,-96.4),(65.5,-96.4)]
        for origin in electronics.jointOrigins:
            if origin.name.startswith('B835 '):
                origin.offsetX.expression='78 mm';origin.offsetY.expression='-71 mm'
        for joint in electronics.joints:
            if joint.name.startswith('B835 '):joint.angle.expression='180 deg'
        holes(supply,[(12.5,25.4),(67.5,25.4)],0,3,1.25,'Vendor SD15 bottom M3 depth3mm')
        b.box(supply,'-14 mm','0 mm','0 mm','14 mm','51 mm','28 mm','Conservative maximum SD15 terminal projection envelope',b.JOIN)
        holes(carrier,[(x+5,y+176) for x,y in points],0,4,1.7,'SD15 bottom attachment')
        holes(floor,[(x+210,y+180) for x,y in points],0,3,3.3,'SD15 screw head clearance ports')
        screw=bolt('B1023 SD15 M3x8 socket screw',3,8,2.75,3)
        shim=ring('B1024 SD15 M3 washer and shim1.5mm total',3.5,1.6,1.5)
        place(screw,points,122.5);place(shim,points,122.5)
        supply.attributes.add('UGV','interface_status','PrimarySD15 bottomM3 centers(12.5,25.4)/(67.5,25.4),maximum3mm intrusion. M3x8 minus4mmtray minus1.5mm washer/shim gives2.5mm nominal intrusion. Preassemble supply to136 outside chassis; floor ports clear heads, not guaranteed in-situ driver access. Terminal projections and routing require real fit check.')
        group.attributes.add('UGV','retention_sd15_done','yes')
    if not group.attributes.itemByName('UGV','retention_imu_done'):
        progress('BNO085 documented plated holes and nonmagnetic supports')
        imu=find('B837');remove('B837')
        pcb=component('B837 Adafruit BNO085 revC PCB documented outline and holes',note='Official Eagle revC outline25.4x22.86mm;holes2.5mm plated at2.54/22.86x2.54/20.32. Board1.6mm thickness is nominal. Component positions/connector envelope must be checked on delivered board; do not drill the plated holes larger.')
        b.box(pcb,'0 mm','0 mm','0 mm','25.4 mm','22.86 mm','1.6 mm','PCB substrate')
        local=[(x,y) for x in (2.54,22.86) for y in (2.54,20.32)]
        holes(pcb,local,0,1.6,1.25,'Eagle documented plated mounting holes')
        b.place_part(group,pcb,'-171 mm','-5 mm','130 mm')
        points=[(-171+x,-5+y) for x,y in local]
        tray=find('135');holes(tray,[(x+180,y+10) for x,y in points],0,3,1.1,'BNO085 M2 carrier holes')
        holes(floor,[(x+210,y+180) for x,y in points],0,3,1.2,'BNO085 screw-tip floor clearance')
        spacer=ring('B1025 BNO085 M2 nylon spacer3mm',2.5,1.1,3)
        screw=bolt('B1026 BNO085 brass M2x12 screw',2,12,1.9,2,down=True)
        washer=ring('B1027 BNO085 M2 insulating washer0.5mm',2.5,1.1,.5)
        nut=ring('B1028 BNO085 brass M2 nut envelope1.6mm',2.3,1,1.6)
        place(spacer,points,127);place(screw,points,132.1);place(washer,points,131.6)
        for x,y in points:b.place_part(group,washer,f'{x} mm',f'{y} mm','123.5 mm',reuse=True)
        place(nut,points,121.9)
        group.attributes.add('UGV','retention_imu_done','yes')
    design.computeAll()
    report={'status':'Native retention geometry created; full intersection review and physical checks pending',
        'DIN_support':'713 machined aluminum,3mm foot and upright;twoM4x35 through710+701 withwashers/nylocks;threeM3x10 rail bolts;positive integrated end stops',
        'DIN_rail':'DN-R35S1-2 cuts26.5mmupright and18mmhorizontal;35x7.5x1mmsteel;corner bends/slots simplified;DoldDINcenterZ173,timerDINcenterX28.033',
        'Dold_mating':'35.4x7.6mm rear allowance is simplified, not measured latch geometry; actual clip engagement must be checked',
        'timer_carrier_window_global_mm':[-5,-143.5,49,-122.5],'timer_shelf_floor_gap_mm':1,'timer_lid_gap_mm':24.85,
        'timer':'Supplier STEP rotated onto horizontalDIN back. Expected boundsX-20..76.06635,Y-142..-124,Z128..197.15; precise native check required',
        'relay_feet_global_xy_mm':relay_points if 'relay_points' in locals() else [(98,-116.5),(138,-116.5),(100,-83.5),(140,-83.5)],
        'relay_hardware':'FourM3x12 with8washers0.5mm and4nylocks4mm;preassemble136 before chassis mounting',
        'DIN_floor_anchor_xy_mm':[[-35,-159],[-35,-149]],'timer_rail_anchor_xy_mm':[28.03317473,-133],
        'tier_hardware':'FourM3x80through65mmcompression spacers,8washers0.5mm and4nylocks4mm;underhead197.5,tip117.5,nutbottom119.5;floorports clear nuts.',
        'relay_top_z_mm':170,'regen_tray_bottom_z_mm':193,'regen_board_top_z_mm':218.3,'relay_tab_to_tray_mm':23,
        'relay_connectors':'Use insulated6.3x0.8mm flag receptacles; vendor-specific insulation envelope and bend radius still require dryfit.23mm nominal height is a space reservation, not a verified connector fit.',
        'sd15_mount':'TwoM3x8 with1.5mm total washer/shim underhead,4mmcarrier gives2.5mm nominal intrusion versusprimary3mmmaximum;holesglobal(10.5,-96.4),(65.5,-96.4).Supplyrotated180deg,terminalsface+X78..92,awayfromguardX-100.Preassembleoutsidechassis.',
        'imu_mount':'FourM2x12 brass screws,4nylon3mmspacers,8insulating0.5mmwashers,4brassM2nuts1.6mm;boardZ130..131.6,headtop134.1,nutbottom121.9,screwtip120.1 through floor clearance.',
        'physical_status':'Unverified clip latching, real connector/bend/terminal-tool access, tolerances, load retention and thermal operation.'}
    (work/'verification'/'electrical_retention_revision.json').write_text(json.dumps(report,indent=2)+'\n')
    state_path.write_text(json.dumps({'stage':'all retention stages complete','status':'native complete; inspect report and intersections'},indent=2)+'\n')
    return []


def complete_power_lid_retention(design, work, b):
    """Retain the service lid with rear locating pins and two accessible screws."""
    import json
    group=next(c for c in design.allComponents if c.name.startswith('Electrical hardware -'))
    cover=next(c for c in design.allComponents if c.name.startswith('137 '))
    if not group.attributes.itemByName('UGV','power_lid_retention_done'):
        for prefix,points,depth in [('702',[(211,114),(340,114)],3),('121',[(210,113),(0,113),(129,113)],4)]:
            comp=next(c for c in design.allComponents if c.name.startswith(prefix+' '))
            sk=b.sketch_at(comp)
            for x,y in points:b.circle(sk,'3.5 mm',f'{x} mm',f'{y} mm')
            b.extrude(comp,sk,f'{depth} mm',b.CUT,comp.bRepBodies.item(0),'Power lid vertical hex-driver access ports')
        for x in (3.8,141.8):
            b.cut_rect(cover,cover.bRepBodies.item(0),f'{x} mm','0 mm','0 mm','4.4 mm','6 mm','3 mm','Rear open locating-pin service slot')
        pin=b.add_component(group,'B1033 Rear lid M4x6 setscrew locating pin').component
        b.annulus(pin,'2 mm','0 mm','0 mm','6 mm',name='M4 setscrew nominal thread envelope')
        pin.attributes.add('UGV','interface_status','Set5mm into rear94mm female standoff;1mm projection above222mm support plane. Secure with removable threadlocker suitable for metal; keep liquid away from ABS. Setscrew hex drive represented by envelope.')
        for i,x in enumerate((1,139)):
            b.place_part(group,pin,f'{x} mm','-170 mm','217 mm',reuse=i>0)
        screw=b.add_component(group,'B1034 Front lid M4x10 socket screw').component
        b.annulus(screw,'2 mm','0 mm','-10 mm','10 mm',name='M4 under-head length10mm')
        b.annulus(screw,'3.5 mm','0 mm','0 mm','4 mm',b.JOIN,name='M4 socket-head envelope')
        washer=b.add_component(group,'B1035 Front lid M4 washer1mm').component
        b.annulus(washer,'4.5 mm','2.2 mm','0 mm','1 mm',name='M4 load spreader')
        for i,x in enumerate((1,130)):
            b.place_part(group,screw,f'{x} mm','-66 mm','226 mm',reuse=i>0)
            b.place_part(group,washer,f'{x} mm','-66 mm','225 mm',reuse=i>0)
        cover.attributes.add('UGV','interface_status','TwofrontM4x10 screws with1mm washers engage94mmposts6mm nominally;two rearM4x6setscrews project1mm intoopenbackUslots. Removefrontscrews,slide137+Y9mm,thenlift. Supportfusebankanddisconnectbatteryfirst. Remove payload;use3mmhexdriverthrough7mmports in702/121.Provideatleast15mmservice slack before sliding;do not force wires.')
        group.attributes.add('UGV','power_lid_retention_done','yes')
    report={'rear_post_xy_mm':[[1,-170],[139,-170]],'rear_pin':'TwoM4x6setscrews,5mm thread into post,1mm projection;topZ223',
        'rear_slots':'4.4mm wide,open to rear edgeY-176;retain existing4.4mm circle ends centeredY-170',
        'front_screw_xy_mm':[[1,-66],[130,-66]],'front_fasteners':'TwoM4x10 socket screws andtwo1mm washers;underhead226,tip216,6mm nominal post thread engagement;headtop230',
        'service':'Poweroffanddisconnectbattery;supportfusebank;removefrontscrews;slide lid+Y9mm untilrear pins exitUslots,then lift. Provideatleast15mmfusebankharness service slack before sliding;remove payload and use3mmhexdriverthrough7mmportsin702/121. No702removal needed.',
        'driver_ports':'702local(211,114),(340,114) andshared121local(210,113),(0,113),(129,113),all7mmdiameter;210/0formopen seamnotches.Extra repeated121ports are unused.',
        'slide_envelope_mm':{'lid_min':[-5,-167,222],'lid_max':[145,-51,225]},
        'status':'Native retention modeled; full motion/driver-port/connector cable clearance and physical retention checks pending'}
    (work/'verification'/'power_lid_retention.json').write_text(json.dumps(report,indent=2)+'\n')
    return [cover]
