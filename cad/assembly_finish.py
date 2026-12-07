"""Finish service interfaces and explicit fastener envelopes in native Fusion."""
import json
import math
import adsk.core as C

def find(design, prefix):
    return next(c for c in design.allComponents if c.name.startswith(prefix))

def hole_group(b,comp,points,depth='3 mm'):
    sk=b.sketch_at(comp)
    for x,y,r in points: b.circle(sk,f'{r} mm',f'{x} mm',f'{y} mm')
    b.extrude(comp,sk,depth,b.CUT,comp.bRepBodies.item(0),'Assembly aligned accessory holes')

def move_existing(comp,prefix,x,y,z):
    jo=next(j for j in comp.jointOrigins if j.name.startswith(prefix))
    jo.offsetX.expression=f'{x} mm';jo.offsetY.expression=f'{y} mm';jo.offsetZ.expression=f'{z} mm'

def create_fastener(b,parent,name,diameter,length,head_d,head_t):
    comp=b.add_component(parent,name).component
    b.annulus(comp,f'{diameter/2} mm','0 mm','0 mm',f'{length} mm',name='Smooth thread envelope - length under head')
    b.annulus(comp,f'{head_d/2} mm','0 mm',f'{-head_t} mm',f'{head_t} mm',b.JOIN,name='Head maximum envelope; socket not modeled')
    return comp

def finish_wheels(design,work,b):
    root=design.rootComponent
    for pid in ('101','102','103'):
        comp=find(design,pid)
        b.place_part(root,comp,'rear_axle_x','-75 mm','drive_inner_y',axis='Y')
        b.place_part(root,comp,'rear_axle_x','-75 mm','-drive_inner_y',axis='Y',flip=True,angle='180 deg',reuse=True)
    screw=create_fastener(b,root,'B850 Drive retaining M3x55 screw envelope',3,55,5.5,3)
    washer=b.add_component(root,'B851 Drive retaining M3 washer and nylock nut envelope').component
    b.annulus(washer,'3.5 mm','1.6 mm','46 mm','0.5 mm',name='M3 washer')
    b.annulus(washer,'3.2 mm','1.5 mm','46.5 mm','4 mm',name='M3 nylock bounding envelope')
    hubbolt=create_fastener(b,root,'B852 Hub M4x16 screw plus washer envelope',4,16,7,4)
    b.annulus(hubbolt,'4.5 mm','2.1 mm','0 mm','1 mm',b.JOIN,name='M4 washer under head')
    count=0
    for side in (1,-1):
        for i in range(6):
            theta=math.radians(i*60);x=-130+side*50*math.cos(theta);z=75-50*math.sin(theta)
            for comp in (screw,washer):
                b.place_part(root,comp,f'{x} mm',f'{-z} mm',f'{side*190} mm',axis='Y',flip=side<0,angle='180 deg' if side<0 else '0 deg',reuse=count>0)
            count+=1
    count=0
    for side in (1,-1):
        for x in (-8,8):
            for y in (-8,8):
                # Bolt goes inward from web outer face. Washer takes1mm of16mm grip.
                b.place_part(root,hubbolt,f'{-130+side*x} mm',f'{-(75-y)} mm',f'{side*220.5} mm',axis='Y',flip=side>0,angle='180 deg' if side>0 else '0 deg',reuse=count>0)
                count+=1
    return []

def finish_service_mounts(design,work,b):
    root=design.rootComponent;floor=find(design,'701');top=find(design,'702');electronics=find(design,'Electronics -')
    move_existing(electronics,'135 ',-180,-10,124)
    move_existing(electronics,'B837',-171,-5,130)
    # Existing models predate the frozen safety-bay layout.
    move_existing(electronics,'B834',8,-166,128)
    move_existing(electronics,'B835',0,-118,128)
    floor_points=[]
    # Motor bracket feet, globally atx-178/-82,y+/-55,+/-70.
    for x in (-178,-82):
        for y in (-70,-55,55,70): floor_points.append((x+210,y+180,2.75))
    # Battery tray and removable stop holes.
    for ox in (-78,40):
        for dx in (8,110):
            for dy in (8,92): floor_points.append((ox+dx+210,-50+dy+180,2.2))
    for x in (164,-84):
        for y in (-40,40): floor_points.append((x+210,y+180,2.2))
    # M5 bumper feet, clear of every fork rotation belowz100.
    for x in (-205,205):
        for y in (-159,-21,21,159): floor_points.append((x+210,y+180,2.75))
    # Trays stand3mm above the base plate on purchased metal spacers.
    mounts=[(-180,60,[(5,5),(95,5),(5,67),(95,67)]),(-75,73,[(5,5),(77,5),(5,43),(77,43)]),(-180,-10,[(5,5),(55,5),(5,35),(55,35)]),(-5,-176,[(6,6),(144,6),(6,110),(144,110)])]
    spacer=b.add_component(root,'B853 Purchased M4 spacer3mm tray clearance').component
    b.annulus(spacer,'4 mm','2.2 mm','0 mm','3 mm',name='Metal3mm tray standoff')
    index=0
    for ox,oy,holes in mounts:
        for dx,dy in holes:
            x,y=ox+dx,oy+dy
            floor_points.append((x+210,y+180,2.2))
            b.place_part(root,spacer,f'{x} mm',f'{y} mm','121 mm',reuse=index>0);index+=1
    # IMU adapter has M3 clearance. Enlarge its corner holes for common M4 posts.
    sensor=find(design,'135');hole_group(b,sensor,[(5,5,2.2),(55,5,2.2),(5,35,2.2),(55,35,2.2)])
    hole_group(b,floor,floor_points)
    # Cover posts retain a removable lid. Posts must not load printed material in bending.
    post=b.add_component(root,'B854 Purchased M4 female-female110mm power cover standoff').component
    b.annulus(post,'3.5 mm','1.65 mm','0 mm','110 mm',name='Metal power cover standoff')
    for i,(x,y) in enumerate([(1,-170),(139,-170),(1,-66),(139,-66)]): b.place_part(root,post,f'{x} mm',f'{y} mm','128 mm',reuse=i>0)
    # Camera fixing through topplate and printed deck, with commonM4 anchors.
    # Printed plate is rotated90deg: local(8,8),(104,8) -> global(196,-48),(196,48).
    hole_group(b,top,[(406,132,2.2),(406,228,2.2)])
    deck=find(design,'121')
    # Four deck instances share geometry; spare symmetric holes are intentional.
    hole_group(b,deck,[(195,49,2.2),(195,131,2.2)],'4 mm')
    # Printed halves stay below payload; battery pad is a separately cut rubber sheet.
    pad=b.add_component(root,'B855 Cut silicone battery pad214x84x0.5mm').component
    b.box(pad,'0 mm','0 mm','0 mm','214 mm','84 mm','0.5 mm','Cushion pad - cut purchased sheet')
    b.place_part(root,pad,'-70 mm','-42 mm','122.5 mm')
    (work/'verification'/'accessory_hole_manifest.json').write_text(json.dumps({'floor_holes_local_mm':floor_points,'tray_spacers':16,'cover_posts':4,'note':'Nominal CAD alignment. Fastener thread/socket/access and battery retention require prototype checks.'},indent=2))
    return []

def repair_lower_frame(design,work,b):
    group=find(design,'Chassis -')
    # The original lower longitudinal rails interfered with the bearing hangers.
    # The revised base sheet spans three full-width crossrails; no hidden rail
    # remains in a hanger or channel. Upper frame is unchanged.
    removed=[]
    for occ in list(group.occurrences):
        if occ.component.name.startswith(('B820','B821')) and occ.boundingBox.minPoint.z<12:
            removed.append(occ.name);occ.deleteMe()
    cross=b.add_component(group,'B824 TNUTZ2020 lower crossrail340mm - slot envelope').component
    b.box(cross,'0 mm','0 mm','0 mm','340 mm','20 mm','20 mm','Lower full-width crossrail')
    for i,x in enumerate((-180,10,200)):
        b.place_part(group,cross,f'{x} mm','-170 mm','98 mm',angle='90 deg',reuse=i>0)
    # Plate fasteners connect all three rails. End-rail points share purchased
    # T-nuts; upright end fixing and corner brackets are separately specified.
    floor=find(design,'701');top=find(design,'702')
    points=[(x+210,y+180,2.75) for x in (-190,0,190) for y in (-120,120)]
    hole_group(b,floor,points)
    hole_group(b,top,[(x+210,y+180,2.75) for x in (-120,0,120) for y in (-160,160)])
    (work/'verification'/'frame_revision.json').write_text(json.dumps({'removed_occurrences':removed,'final_cutlist_mm':{'400':2,'300':2,'360':1,'340':3,'106':4},'status':'Three lower crossrails support3mm aluminum base; stiffness is a calculation/prototype hold, not a physical rating.'},indent=2))
    return []

def repair_labels(design,work,b,force_ids=()):
    changes=[]
    for pid,x,y,z,h in [('161',28,5,18,5),('704',1,39,35,3),('710',50,7,16,4)]:
        comp=find(design,pid)
        if pid not in force_ids and not any(f.name.startswith('Modeled part ID '+pid) and f.healthState!=0 for f in comp.features): continue
        for feat in list(comp.features):
            if feat.name.startswith('Modeled part ID '+pid): feat.deleteMe()
        # Closed rectangular stroke geometry avoids a transient Fusion text
        # reference failure observed during full-timeline recomputation.
        sk=b.sketch_at(comp,f'{z} mm');t=h/9;w=h*.5
        segments={'a':(t,h-t,w-2*t,t),'g':(t,h/2-t/2,w-2*t,t),'d':(t,0,w-2*t,t),'f':(0,h/2+t/2,t,h/2-1.5*t),'b':(w-t,h/2+t/2,t,h/2-1.5*t),'e':(0,t,t,h/2-1.5*t),'c':(w-t,t,t,h/2-1.5*t)}
        digits={'0':'ab cdef'.replace(' ',''),'1':'bc','2':'abged','3':'abgcd','4':'fgbc','5':'afgcd','6':'afgecd','7':'abc','8':'abcdefg','9':'abfgcd'}
        for i,digit in enumerate(pid):
            for letter in digits[digit]:
                xx,yy,ww,hh=segments[letter]
                x0=x+i*(w+t*2)+xx;y0=y+yy
                lines=sk.sketchCurves.sketchLines.addTwoPointRectangle(b.point(x0+0.025,y0+0.025),b.point(x0+ww-0.025,y0+hh-0.025))
                for line in lines: line.isFixed=True
        b.extrude(comp,sk,'-0.4 mm',b.CUT,comp.bRepBodies.item(0),'Modeled part ID '+pid+' closed strokes')
        changes.append(pid)
    return changes

def finish_camera(design,work,b):
    root=design.rootComponent;electronics=find(design,'Electronics -')
    camera=find(design,'B836')
    # Replace conservative box by the selected published OAK-D Lite envelope.
    for f in list(camera.features): f.deleteMe()
    b.box(camera,'0 mm','0 mm','0 mm','17.5 mm','91 mm','28 mm','OAK-D Lite nominal enclosure; optics simplified')
    camera.name='B836 Luxonis OAK-D Lite fixed-focus envelope'
    move_existing(electronics,'B836',187,-45.5,276)
    mount=b.plate(root,'139','OAK-D Lite VESA back bracket ABS','100 mm','35 mm','5 mm',[(20,25,2.2),(80,25,2.2)],(36,20))
    b.box(mount,'0 mm','0 mm','5 mm','100 mm','5 mm','45 mm','Camera vertical back mounting web',b.JOIN)
    for x in ('0 mm','95 mm'):
        b.box(mount,x,'5 mm','5 mm','5 mm','15 mm','10 mm','Back plate root reinforcing rib',b.JOIN)
    # Back mounting is75mm wide. The18.5mm height comes from the
    # manufacturer's mechanical drawing; verify purchasedrevision beforeprint.
    b.load_helper(work,'drive_hardware')._face_holes(b,mount,mount.bRepBodies.item(0),1,0,[(12.5,0,35.5),(87.5,0,35.5)],2.2,5,'OAK75mm M4 back mounting pattern')
    b.place_part(root,mount,'187 mm','-50 mm','259 mm',angle='90 deg')
    hole_group(b,find(design,'138'),[(26,42,2.2),(86,42,2.2)],'5 mm')
    hole_group(b,find(design,'702'),[(372,150,2.2),(372,210,2.2)])
    hole_group(b,find(design,'121'),[(161,149,2.2),(161,29,2.2)],'4 mm')
    (work/'research'/'camera_mount.md').write_text('''# Camera interface decision -2026-09-27\n\nSelected OAK-D Lite fixed focus. Manufacturer enclosure91x28x17.5mm, backM4mount75mm spacing,6.5mm maximum depth,18.5mm height from published drawing. Currentshop confirms75mmM4VESA. Source:https://checkout.luxonis.com/products/oak-d-lite-1 and manufacturerdatasheet hostedathttps://www.mouser.com/datasheet/2/1139/Luxonis_4_13_2022_OAK_D_Lite_AF_Datasheet_4_12_22-2939243.pdf (accessed2026-09-27).\n\n139Lbracket mounts selectedcamera withtwoM4x10 screws through5mmweb and1mmwashers (4mm nominal engagement). Verify holedepthanddrawingorientation ondeliveredfixed-focus revision. TwoM4x25 baseboltsthrough139,138,deck121,and702withwashers/nylock. CameraenvelopeX187..204.5,Y+/-45.5,Z276..304;bottom12mmoverbracketbaseforconnectorapproach but USBplug/cablebend remainsmeasurementgate. Frontopticalnormal+X, keepalllensesunobstructed. Noextrinsiccalibrationorobstacledetectiontestyet.\n''')
    return [mount]

def round_bumpers(design,work,b):
    import adsk.fusion as F
    comp=find(design,'141');body=comp.bRepBodies.item(0)
    edges=[]
    for e in body.edges:
        a,c=e.startVertex.geometry,e.endVertex.geometry
        if abs(a.x-c.x)<1e-7 and abs(a.y-c.y)<1e-7 and abs(a.z-c.z)>1.9:edges.append(e)
    if edges:
        inp=comp.features.filletFeatures.createInput();inp.addConstantRadiusEdgeSet(b.collection(edges),b.value('3 mm'),False)
        comp.features.filletFeatures.add(inp).name='Rounded soft bumper vertical corners'
    return []

def add_payload_strap_slots(design,work,b):
    top=find(design,'702');deck=find(design,'121')
    # Two25mm straps cross the payload inY atX+/-75. Rounded strap contact
    # edges are hand-deburred in the purchased metal; do not use a sharp slot.
    for x in (-88.5,61.5):
        for y in (-134,130):
            b.cut_rect(top,top.bRepBodies.item(0),f'{x+210} mm',f'{y+180} mm','0 mm','27 mm','4 mm','3 mm','Payload25.4mm strap passage')
    # Repeated common panels intentionally carry both relativeX/Y variants.
    for x in (60.5,120.5):
        for y in (45,129):
            b.cut_rect(deck,deck.bRepBodies.item(0),f'{x} mm',f'{y} mm','0 mm','27 mm','4 mm','4 mm','Payload strap passage through common cover')
    (work/'verification'/'payload_retention.json').write_text(json.dumps({'payload_mm':[280,240,150],'center_xy_mm':[0,0],'deck_top_z_mm':254,'nominal_payload_cg_z_mm':329,'straps':2,'strap_width_mm':25,'strap_centers_x_mm':[-75,75],'slot_y_ranges_mm':[[-134,-130],[130,134]],'status':'Geometry and alignment only. Choose rated cam straps, deburr metal contact edges and prove retention under braking.'},indent=2))
    return []

def raise_pi_carrier(design,work,b):
    root=design.rootComponent;electronics=find(design,'Electronics -')
    if root.attributes.itemByName('UGV','pi_raised'):return []
    for prefix,z in [('131 ',131),('B830',140),('B831',141.6)]:
        origin=next(j for j in electronics.jointOrigins if j.name.startswith(prefix))
        origin.offsetZ.expression=f'{z} mm'
    for origin in electronics.jointOrigins:
        if origin.name.startswith('B842 '):origin.offsetZ.expression='134 mm'
    for occurrence in list(root.occurrences):
        if occurrence.component.name.startswith('B853 '):
            bb=occurrence.preciseBoundingBox
            if bb.minPoint.x*10 < -80 and bb.minPoint.y*10 > 50:occurrence.deleteMe()
    for height,y,z in [(4,65,127),(10,127,121)]:
        spacer=b.add_component(root,f'B856 Pi carrier metal spacer{height}mm').component
        b.annulus(spacer,'4 mm','2.2 mm','0 mm',f'{height} mm',name='Pi metal compression support')
        for i,x in enumerate((-175,-85)):b.place_part(root,spacer,f'{x} mm',f'{y} mm',f'{z} mm',reuse=i>0)
    root.attributes.add('UGV','pi_raised','yes')
    (work/'verification'/'pi_mount_revision.json').write_text(json.dumps({'carrier_z_mm':131,'board_z_mm':140,'cooler_top_z_mm':166.6,'supports':[{'height_mm':4,'base_z_mm':127,'xy_mm':[[-175,65],[-85,65]]},{'height_mm':10,'base_z_mm':121,'xy_mm':[[-175,127],[-85,127]]}],'fasteners':'4 M4x25, washers both sides and plain nuts. Two fasteners pass703 foot. Physical access and engagement must be checked.'},indent=2))
    return []

def raise_battery_bay(design,work,b):
    """Clear the caster bolts and motor feet without loading the battery on them."""
    root=design.rootComponent;chassis=find(design,'Chassis -');electronics=find(design,'Electronics -')
    if root.attributes.itemByName('UGV','battery_raised'):return []
    for origin in chassis.jointOrigins:
        if origin.name.startswith(('124 ','125 ')):origin.offsetZ.expression='128 mm'
    move_existing(electronics,'B833',-70,-42,130)
    move_existing(root,'B855',-70,-42,129.5)
    rail=b.plate(root,'712','FABRICATE6061 battery cradle support strip','118 mm','6 mm','7 mm',[(8,3,2.2),(110,3,2.2)],(35,0.5))
    # Four narrow edge supports span each cradle.0.5mm nominal lateral
    # clearance from the widened703 foot requires actual tolerance checking.
    i=0
    for x in (-78,40):
        for y in (-45,39):
            b.place_part(root,rail,f'{x} mm',f'{y} mm','121 mm',reuse=i>0);i+=1
    spacer=b.add_component(root,'B857 Purchased M4 metal7mm battery end-stop spacer').component
    b.annulus(spacer,'3.5 mm','2.2 mm','0 mm','7 mm',name='End-stop compression support')
    i=0
    for x in (-84,164):
        for y in (-40,40):
            b.place_part(root,spacer,f'{x} mm',f'{y} mm','121 mm',reuse=i>0);i+=1
    root.attributes.add('UGV','battery_raised','yes')
    (work/'verification'/'battery_mount_revision.json').write_text(json.dumps({'battery_bottom_top_z_mm':[130,219],'cradle_and_stop_base_z_mm':128,'pad_z_mm':129.5,'upper_center_rail_bottom_z_mm':227,'nominal_roof_clearance_mm':8,'support_strips':'Four6061 strips712118x6x7mm; M4holes8/110x3. Outsourced, no in-house CNC.','stops':'Four7mm M4 metal spacers','fasteners':'TwelveM4x25 withwashers andnylocks; verify threadprojection andtoolaccess','physical_gates':['Battery buckle and connector envelopes','Tray deflection/creep andretention','0.5mm supportstrip-to-foot nominalgap','Battery removal withstrapsloose/frontstopremoved']},indent=2))
    return []

def clear_payload_and_controls(design,work,b):
    """Keep the confirmed payload clear of the mast and both operator controls."""
    import adsk.fusion as F
    root=design.rootComponent;group=find(design,'Electrical hardware -')
    if root.attributes.itemByName('UGV','payload_controls_cleared'):return []
    for pid in ('153','711'):
        comp=find(design,pid)
        for feature in reversed(list(comp.features)):
            if feature.isValid:feature.deleteMe()
        body=b.box(comp,'0 mm','0 mm','0 mm','110 mm','65 mm','3 mm','Raised operator console panel').bodies.item(0)
        edges=[e for e in body.edges if abs(e.startVertex.geometry.z-e.endVertex.geometry.z)>0.29]
        fillet=comp.features.filletFeatures.createInput();fillet.addConstantRadiusEdgeSet(b.collection(edges),b.value('3 mm'),False)
        comp.features.filletFeatures.add(fillet).name='Rounded exposed console corners'
        hole_group(b,comp,[(10,10,2.2),(100,10,2.2),(10,51,2.2),(100,51,2.2),(40,32.5,11.25),(85,32.5,11.25)])
        b.label(comp,body,pid,44,5,'3 mm',4)
    move_existing(group,'711 ',25,123,304)
    move_existing(group,'153 ',25,123,307)
    move_existing(group,'B959 ',65,155.5,310)
    arm=find(design,'B969 ')
    for feature in reversed(list(arm.features)):
        if feature.isValid:feature.deleteMe()
    b.annulus(arm,'11 mm','0 mm','-6 mm','6 mm',name='ARM neck through common6mm panel')
    b.box(arm,'-20 mm','-12.5 mm','-51 mm','40 mm','25 mm','45 mm','ARM rear contact envelope',b.JOIN)
    b.annulus(arm,'15 mm','0 mm','0 mm','12 mm',b.JOIN,name='Green ARM button envelope')
    arm.attributes.add('UGV','interface_status','Primary GCX family1-6mm panel range supports6mm console stack; actual rear contact and terminal approach must be measured.')
    move_existing(group,'B969 ',110,155.5,310)
    posts=find(design,'B968 ')
    extent=F.DistanceExtentDefinition.cast(posts.features.extrudeFeatures.item(0).extentOne)
    extent.distance.expression='50 mm'
    posts.name='B968 Purchased M4 metal50mm operator console spacers'
    mounts=[(35,133),(125,133),(35,174),(125,174)]
    origins=[j for j in group.jointOrigins if j.name.startswith('B968 ')]
    if len(origins)!=4:raise RuntimeError('Expected four operator console supports')
    for origin,(x,y) in zip(origins,mounts):
        origin.offsetX.expression=f'{x} mm';origin.offsetY.expression=f'{y} mm';origin.offsetZ.expression='254 mm'
    # Close superseded large operator cutouts so the payload platform is whole.
    for pid,names in [('121',('Common deck emergency-stop rear bracket access','Common deck clearance lets ARM mount to metal only')),
                      ('702',('Emergency-stop rear bracket clearance through metal','Manual ARM22.5 mm panel mounting'))]:
        comp=find(design,pid)
        for feature in list(comp.features):
            if feature.name in names:feature.deleteMe()
    design.userParameters.itemByName('sensor_mast_x').expression='-180 mm'
    move_existing(group,'B962 ',-234,-38,420)
    move_existing(group,'B964 ',-212.5,22,344)
    top=find(design,'702');deck=find(design,'121')
    allholes=mounts+[(x,y) for x in (-175,-153) for y in (-22,22)]
    hole_group(b,top,[(x+210,y+180,2.2) for x,y in allholes])
    local=set()
    for ox,oy in [(-209,-179),(1,-179),(-209,1),(1,1)]:
        for x,y in allholes:
            if 0<x-ox<208 and 0<y-oy<178:local.add((x-ox,y-oy,2.2))
    hole_group(b,deck,sorted(local),'4 mm')
    payload=b.add_component(root,'REFERENCE Confirmed280x240x150mm payload - not a robot part').component
    b.box(payload,'-140 mm','-120 mm','0 mm','280 mm','240 mm','150 mm','Payload interference-check envelope')
    occurrence=b.place_part(root,payload,'0 mm','0 mm','254 mm');occurrence.isLightBulbOn=False
    payload.attributes.add('UGV','manufacturing_kind','reference_keepout_not_manufactured')
    root.attributes.add('UGV','payload_controls_cleared','yes')
    (work/'verification'/'payload_control_clearance.json').write_text(json.dumps({'console_origin_xyz_mm':[25,123,304],'console_size_mm':[110,65,6],'operator_xy_mm':[[65,155.5],[110,155.5]],'operator_contact_bottom_mm':259,'deck_clearance_mm':5,'payload_to_console_y_gap_mm':3,'posts':'Four50mm M4 metal spacers;4M4x75 through-bolts, washers and locknuts. Verify real grip/thread and rear terminal access.','post_xy_mm':mounts,'mast_x_mm':-180,'payload_to_mast_base_gap_mm':5,'antenna_rear_x_mm':-238,'reference_payload_bounds_mm':[[-140,-120,254],[140,120,404]],'source':'GCX/ECX manufacturer cents22mmmush.pdf panel1-6mm range, checked2026-10-01.','physical_gates':['Actual switch terminal/wire bend clearance under removable console','Payload and strap tolerances','Console bending and bolt preload under operator force']},indent=2))
    return []

def prepare_b_caster_spacing(design,work,b):
    root=design.rootComponent
    if root.attributes.itemByName('UGV','caster_B_spacing80'):return []
    floor=find(design,'701');changed=0
    for sketch in floor.sketches:
        for circle in sketch.sketchCurves.sketchCircles:
            center=circle.centerSketchPoint;x,y=center.geometry.x*10,center.geometry.y*10
            if abs(circle.radius*10-3.3)>1e-5 or not any(abs(x-t)<1e-5 for t in (326,374)):continue
            shift=30 if any(abs(y-t)<1e-5 for t in (46,94)) else (-30 if any(abs(y-t)<1e-5 for t in (266,314)) else 0)
            if shift:
                center.isFixed=False
                if not center.move(C.Vector3D.create(0,shift/10,0)):raise RuntimeError('Cannot relocate B caster plate mounting hole')
                center.isFixed=True;changed+=1
    if changed!=8:raise RuntimeError(f'Expected8 B caster mounting holes, changed{changed}')
    design.userParameters.itemByName('caster_b_offset').expression='80 mm'
    root.attributes.add('UGV','caster_B_spacing80','yes')
    return {'B_pivot_y_mm':[-80,80],'holes_repositioned':changed}


def finish_console_bolts(design, work, b):
    """Add the complete nominal stack of the raised operator-panel through bolts."""
    root=design.rootComponent
    if root.attributes.itemByName('UGV','console_bolts_finished'):return
    bolt=create_fastener(b,root,'B985 Operator console M4x75 socket screw',4,75,7,4)
    b.annulus(bolt,'4.5 mm','2.2 mm','0 mm','0.8 mm',name='Top plain washer')
    nut=b.add_component(root,'B986 Operator console M4 washer and nylock envelope').component
    b.annulus(nut,'4.5 mm','2.2 mm','0 mm','0.8 mm',name='Bottom plain washer')
    b.annulus(nut,'4.1 mm','2.0 mm','-5 mm','5 mm',name='Nylock maximum envelope')
    for i,(x,y) in enumerate([(35,133),(125,133),(35,174),(125,174)]):
        b.place_part(root,bolt,f'{x} mm',f'{y} mm','310.8 mm',flip=True,reuse=i>0)
        b.place_part(root,nut,f'{x} mm',f'{y} mm','246.2 mm',reuse=i>0)
    root.attributes.add('UGV','console_bolts_finished','yes')


def finish_deck_and_esp_retention(design, work, b):
    """Provide flush deck fixings and captured, head-free ESP support blocks."""
    import adsk.fusion as F
    root=design.rootComponent
    if root.attributes.itemByName('UGV','deck_esp_retention_finished'):return
    deck=find(design,'121');top=find(design,'702')
    local_points=[(x,y) for x in (39,169) for y in (39,139)]
    world_points=[(ox+x,oy+y) for ox,oy in [(-209,-179),(1,-179),(-209,1),(1,1)] for x,y in local_points]
    hole_group(b,deck,[(x,y,2.2) for x,y in local_points],'4 mm')
    hole_group(b,top,[(x+210,y+180,2.2) for x,y in world_points],'3 mm')
    for x,y in local_points:
        low=b.sketch_at(deck,'2 mm');b.circle(low,'2.2 mm',f'{x} mm',f'{y} mm')
        high=b.sketch_at(deck,'4 mm');b.circle(high,'4.2 mm',f'{x} mm',f'{y} mm')
        loft=deck.features.loftFeatures.createInput(b.CUT)
        loft.loftSections.add(low.profiles.item(0));loft.loftSections.add(high.profiles.item(0))
        loft.participantBodies=[deck.bRepBodies.item(0)]
        deck.features.loftFeatures.add(loft).name='90 degree flush M4 cover screw seat'
        low.isVisible=False;high.isVisible=False
    bolt=b.add_component(root,'B987 DIN7991 M4x16 flush payload cover screw').component
    body=b.annulus(bolt,'2 mm','0 mm','-16 mm','14 mm',name='M4 shank;16mm overall length includes head').bodies.item(0)
    low=b.sketch_at(bolt,'-2 mm');b.circle(low,'2 mm')
    high=b.sketch_at(bolt,'0 mm');b.circle(high,'4 mm')
    loft=bolt.features.loftFeatures.createInput(b.JOIN)
    loft.loftSections.add(low.profiles.item(0));loft.loftSections.add(high.profiles.item(0))
    bolt.features.loftFeatures.add(loft).name='DIN7991 nominal90 degree8mm head envelope'
    low.isVisible=False;high.isVisible=False
    nut=b.add_component(root,'B988 Payload cover M4 washer and nylock envelope').component
    b.annulus(nut,'4.5 mm','2.2 mm','0 mm','0.8 mm',name='M4 plain washer')
    b.annulus(nut,'4.1 mm','2 mm','-5 mm','5 mm',name='M4 nylock maximum circular envelope')
    for i,(x,y) in enumerate(world_points):
        b.place_part(root,bolt,f'{x} mm',f'{y} mm','253.8 mm',reuse=i>0)
        b.place_part(root,nut,f'{x} mm',f'{y} mm','246.2 mm',reuse=i>0)
    # Filling the obsolete clamp slots restores continuous support beneath pins.
    carrier=find(design,'133');support=find(design,'134')
    for feature in list(carrier.features):
        if feature.name=='M3 sliding edge clamp slot':feature.deleteMe()
    hole_group(b,support,[(11,5,1.7)],'5 mm')
    for feature in list(support.features):
        if feature.name.startswith('Modeled part ID 134'):feature.deleteMe()
    b.label(support,support.bRepBodies.item(0),'134',8,0.2,'5 mm',3)
    sketch=b.sketch_at(carrier,'3 mm')
    for x in (13,19,73,79):b.circle(sketch,'1.5 mm',f'{x} mm','24 mm')
    b.extrude(carrier,sketch,'2 mm',b.JOIN,carrier.bRepBodies.item(0),'Four locating pins capture ESP insulating blocks')
    support.attributes.add('UGV','interface_status','Two3.4mm bores engage carrier3mm pins2mm deep. PCB ties capture the entire sandwich. No screwhead projects into the PCB underside; measure electronics contact zones.')
    root.attributes.add('UGV','deck_esp_retention_finished','yes')
    report={'date':'2026-10-01','deck_local_xy_mm':local_points,'deck_world_xy_mm':world_points,
            'cover_fasteners':'16 DIN7991 M4x16 overall-length countersunk screws,16M4 plain washers0.8mm,16M4 nylocks5mm envelope. No top washers.',
            'cover_screw_head_max_mm':8,'cover_head_top_z_mm':253.8,'cover_screw_tip_z_mm':237.8,
            'cover_nut_bottom_z_mm':241.2,'cover_countersink_mm':'4.4 bore;8.4 top diameter;90deg;2mm deep in4mm cover',
            'source':'https://www.aanddfasteners.co.uk/uploads/media/gbMcC5-media-Din7991Socketcountersunkspecification.pdf',
            'source_access_date':'2026-10-01','source_limits':'DIN7991 M4 head8mm,maxheight2.3mm,2.5mmhex. Do not substitute larger ISO10642 heads without rechecking.',
            'service_order':'Remove payload straps/payload, then camera or mast attachments overlapping panel fasteners as needed; hold underside nuts before removing covers. Old corner clearance holes remain unused.',
            'ESP_pins_mm':{'carrier_local_x':[13,19,73,79],'carrier_local_y':24,'diameter':3,'height':2,'support_bores':3.4},
            'ESP_retention':'Two keyed support blocks located by two pins each, captured under PCB by two nylon ties around carrier/board. No support screws.',
            'physical_gates':['Actual countersunk head and washer/nut dimensions, flush seating and thread locking engagement','Wrench approach with electronics and camera installed','ESP underside contact zones, tie force and pin fit','ABS cover creep and fastener pullthrough; no tightening capacity inferred from geometry']}
    (work/'verification'/'deck_esp_retention.json').write_text(json.dumps(report,indent=2)+'\n')


def remove_superseded_spacer_joint(design,work,b):
    """Remove the diagnosed joint whose original heatplate spacer was deleted."""
    import adsk.fusion as F
    removed=[]
    for comp in design.allComponents:
        for joint in list(comp.joints):
            if not joint.name.startswith('B967 '):continue
            if joint.healthState==F.FeatureHealthStates.HealthyFeatureHealthState:continue
            if joint.occurrenceOne is not None:
                raise RuntimeError('Refuse to remove a heatplate joint that still owns an occurrence')
            if 'Missing joint origin' not in joint.errorOrWarningMessage:
                raise RuntimeError('Unexpected B967 health issue; inspect before changing it')
            removed.append({'component':comp.name,'joint':joint.name,'reason':'Diagnosed missing first occurrence and deleted second origin; seven current spacer instances remain separately constrained'})
            joint.deleteMe()
    (work/'verification'/'orphan_joint_cleanup.json').write_text(json.dumps(removed,indent=2)+'\n')


def clear_console_rear_washers(design,work,b):
    """Keep rear console nuts/washers clear of the upper side rail."""
    root=design.rootComponent
    if root.attributes.itemByName('UGV','console_rear_washer_clearance'):return
    changes=[]
    targets={'153':[(10,51),(100,51)],'711':[(10,51),(100,51)],
             '702':[(245,354),(335,354)],'121':[(34,173),(124,173)]}
    for pid,points in targets.items():
        component=find(design,pid);count=0
        for sketch in component.sketches:
            for circle in sketch.sketchCurves.sketchCircles:
                center=circle.centerSketchPoint;p=center.geometry
                if abs(circle.radius*10-2.2)>1e-5:continue
                if not any(abs(p.x*10-x)<1e-5 and abs(p.y*10-y)<1e-5 for x,y in points):continue
                center.isFixed=False
                if not center.move(C.Vector3D.create(0,.1,0)):raise RuntimeError('Cannot move console rear mounting hole')
                center.isFixed=True;count+=1
        if count!=2:raise RuntimeError(f'Expected two rear console holes in{pid}, found{count}')
        changes.append({'part':pid,'holes_moved':count})
    for component in design.allComponents:
        for origin in component.jointOrigins:
            if origin.name.startswith(('B968 ','B985 ','B986 ')) and abs(origin.offsetY.value*10-174)<1e-5:
                origin.offsetY.expression='175 mm'
    report=json.loads((work/'verification'/'payload_control_clearance.json').read_text())
    report['post_xy_mm']=[[35,133],[125,133],[35,175],[125,175]]
    report['rear_washer_to_rail_min_nominal_mm']=0.5
    report['rear_hole_update']='Rear holes moved1mm outward to clear9mm underside washers from rail outerfaceY170.'
    (work/'verification'/'payload_control_clearance.json').write_text(json.dumps(report,indent=2)+'\n')
    root.attributes.add('UGV','console_rear_washer_clearance','yes')
    return changes
